# Threads and servers

<!-- agent-hint
covers: which calls are safe from several threads, which are not, how to warm up a server, and how to read text in batches.
source: text2spoken/core/language.py:resolve, text2spoken/core/language.py:Request, text2spoken/core/language.py:_registry, text2spoken/params.py:FrozenMap
generated: no
verify: `python scripts/check_doc_page.py docs/threads-and-servers.md`
see: performance.md, troubleshooting.md
-->

This page says what is safe to call from several threads, what is not, how to warm up a server, and how to read many texts. Read it before you put `normalize` behind a web server or a worker pool.

## Example

A pool of threads reads the same texts as a loop does, with the same output. The first call of the process happens inside the pool, so this example also covers a cold start:

```python
>>> from concurrent.futures import ThreadPoolExecutor
>>> from text2spoken import normalize
>>> jobs = [("Dr Smith paid £3.50 for 2 tickets.", "en-GB"), ("O Dr. Silva pagou 3,50 € às 19:30.", "pt-PT")] * 4
>>> with ThreadPoolExecutor(max_workers=4) as pool:
...     spoken = list(pool.map(lambda job: normalize(*job), jobs))
>>> spoken == [normalize(*job) for job in jobs]
True
>>> spoken[:2]
['Doctor Smith paid three pounds and fifty pence for two tickets.', 'O Doutor Silva pagou três euros e cinquenta cêntimos às dezanove e trinta.']
```

## What is safe

`normalize`, `supports` and `effective_params` are safe to call from several threads, with these exceptions. A test with 16 threads started together in a fresh process, each reading texts of 13 tags in a loop, gave the output of the serial run every time, with no error.

The reasons, from the code:

- Each call builds its own `Request`. Its `memo` dict holds the results of that call only, so no two calls share it.
- `NormalizationParams`, `FrozenMap`, the language files and their data are frozen. No call changes them.
- The caches (`functools.cache` and `lru_cache`) are safe to use from threads. Two threads that miss the same key at the same moment can both compute the value. The two values are equal, so the only cost is the repeated work.
- The registry of language files (`_registry`) imports the file of a code on the first call that reads it. Python locks each import, so two threads that read the same code at once get the same module object.

## What is not safe

1. **A `say_as` that changes the params of the call.** `resolve` wraps one step in `warnings.catch_warnings()`. That context manager changes the global list `warnings.filters`, and two threads that enter and leave it in an overlapping order leave an extra `ignore` filter at the head of the list. After that, the whole process drops every warning, `ParameterNotHonouredWarning` included. Many threads that read such a `say_as` in a loop leave extra filters in the list. The cases are `interpret_as="time"` with `format="hms24"`, and `interpret_as="cardinal"` with a `format` or `detail` that names a decimal mark. A call with no `say_as`, and a `say_as` that leaves the params as they are, never enters it.
2. **One `Analysis` in two threads.** `analyze` returns an `Analysis` that holds the `Request` of its call, and so its `memo` dict. Call `render` on an `Analysis` from one thread at a time. Two `analyze` calls never share one.
3. **Your own tokenizer and lexicon.** A tokenizer that you give is your code, and the library calls it from the thread of the call. Make it safe, or give each thread its own.

While one thread is inside that context manager, the filter list also drops the warnings of other threads: a `ParameterNotHonouredWarning` that a plain `normalize` call in another thread raises is lost. So the lock must wrap every call into the library, not only the `say_as` calls. The safe pattern for a server that uses `say_as` is one lock around all calls:

```python
import threading

from text2spoken import normalize

say_as_lock = threading.Lock()


def read(text, tag, say_as=None):
    with say_as_lock:
        return normalize(text, tag, say_as=say_as)
```

The lock costs nothing that threads would have given: `normalize` is Python code, and a Python build with the global interpreter lock runs one thread of Python code at a time. Threads help while one thread waits for the network or the disk. For more throughput, use processes.

## Warm up

The first call of a tag imports the language file of that tag and fills the caches of that tag. [Performance](performance.md) gives the cost. A server that serves its first request from a cold library makes that request slow, and starts the import in a request thread. Call `normalize` once for each tag at start, with a text that holds the forms that you use:

```python
from text2spoken import normalize

WARM = {
    "en-GB": "Dr Smith paid £3.50 for 2 tickets on 14 March 2024 at 7:30 pm.",
    "pt-PT": "O Dr. Silva pagou 3,50 € por 2 bilhetes a 14 de março de 2024 às 19:30.",
}


def warm_up():
    for tag, text in WARM.items():
        normalize(text, tag)
```

A warm-up with a short text, such as `12`, leaves part of the first-call cost for the first full sentence. A representative sentence, such as the ones above, warms more. [Performance](performance.md) gives the first-call and later-call times.

## Batches and processes

Give `normalize` one text at a time. It keeps no state between calls, so a loop over a list needs no setup. A call reads a whole paragraph, and the cost grows in proportion to the length, so join short texts only when they belong together.

To use more than one core, run a pool of processes, and call `warm_up` in the initializer of each worker. Each process has its own caches, so each worker pays the first-call cost once:

```python
from concurrent.futures import ProcessPoolExecutor

with ProcessPoolExecutor(max_workers=4, initializer=warm_up) as pool:
    spoken = list(pool.map(read_one, jobs))
```

`read_one` is a function at the top level of a module that calls `normalize`, so that the pool can send it to a worker. A test with a pool of two workers returned the output of the serial loop. In a process pool, the `warnings` problem above stays inside each worker, so a `say_as` needs no lock between workers. Inside one worker that uses threads, it still does.

---
[← Performance](performance.md) · [Home](index.md) · [API →](api.md)
