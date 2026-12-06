"""Measure the cost of `normalize` in process time and write benchmarks/results/performance.json.

Usage:
    python scripts/bench_performance.py

Each cold number is the median of COLD_RUNS fresh processes. A warm number is the mean of WARM_CALLS calls after
the first call. Process time counts the CPU time of the process, so a busy machine moves it less than wall time.
docs/performance.md and docs/img/performance.json are written from the result file.
"""
import json
import platform
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULT = ROOT / "benchmarks" / "results" / "performance.json"

SENTENCES = {
    "pt-PT": "O Dr. Silva pagou 3,50 € por 2 bilhetes a 14 de março de 2024 às 19:30. ",
    "en-GB": "Dr Smith paid £3.50 for 2 tickets on 14 March 2024 at 7:30 pm. ",
    "fr-FR": "Le Dr Martin a payé 3,50 € pour 2 billets le 14 mars 2024 à 19 h 30. ",
    "de-DE": "Dr. Schmidt zahlte 3,50 € für 2 Karten am 14. März 2024 um 19:30 Uhr. ",
    "es-ES": "El Dr. García pagó 3,50 € por 2 entradas el 14 de marzo de 2024 a las 19:30. ",
}
LENGTH_TAG = "en-GB"
LENGTHS = (1000, 4000, 16000)
COLD_RUNS = 3
WARM_CALLS = 200
LENGTH_CALLS = 5


def text_of(tag: str, length: int) -> str:
    """The sentence of the tag repeated, cut after the last whole sentence that fits in `length` characters."""
    sentence = SENTENCES[tag]
    return sentence * (length // len(sentence))


def mean_ms(call, count: int) -> float:
    start = time.process_time()
    for _ in range(count):
        call()
    return (time.process_time() - start) / count * 1000


def child(mode: str) -> dict:
    """Run in a fresh process: `cold TAG` or `lengths`."""
    start = time.process_time()
    from text2spoken import normalize
    imported = (time.process_time() - start) * 1000
    if mode == "lengths":
        normalize(SENTENCES[LENGTH_TAG], LENGTH_TAG)
        points = []
        for length in LENGTHS:
            text = text_of(LENGTH_TAG, length)
            points.append({"characters": len(text), "milliseconds": round(mean_ms(lambda: normalize(text, LENGTH_TAG), LENGTH_CALLS), 1)})
        return {"points": points}
    tag = mode
    first = mean_ms(lambda: normalize(SENTENCES[tag], tag), 1)
    warm = mean_ms(lambda: normalize(SENTENCES[tag], tag), WARM_CALLS)
    later = {}
    for other in SENTENCES:
        if other != tag:
            later[other] = mean_ms(lambda: normalize(SENTENCES[other], other), 1)
    return {"import_ms": imported, "first_ms": first, "warm_ms": warm, "later_first_ms": later}


def run_child(mode: str) -> dict:
    run = subprocess.run([sys.executable, str(Path(__file__)), "--child", mode], cwd=ROOT, capture_output=True,
                         text=True, check=True)
    return json.loads(run.stdout.splitlines()[-1])


def cpu() -> str:
    try:
        with open("/proc/cpuinfo", encoding="utf-8") as info:
            return next(line.split(":", 1)[1].strip() for line in info if line.startswith("model name"))
    except (OSError, StopIteration):
        return platform.processor() or platform.machine()


def measure() -> dict:
    tags = []
    for tag in SENTENCES:
        runs = [run_child(tag) for _ in range(COLD_RUNS)]
        tags.append({
            "tag": tag, "sentence": SENTENCES[tag].strip(),
            "import_ms": round(statistics.median(run["import_ms"] for run in runs)),
            "first_call_ms": round(statistics.median(run["first_ms"] for run in runs)),
            "warm_call_ms": round(statistics.median(run["warm_ms"] for run in runs), 1),
            "later_first_call_ms": {other: round(statistics.median(run["later_first_ms"][other] for run in runs))
                                    for other in SENTENCES if other != tag},
        })
    return {"unit": "milliseconds of process time", "cold_runs": COLD_RUNS, "warm_calls": WARM_CALLS,
            "length_tag": LENGTH_TAG, "length_calls": LENGTH_CALLS, "cpu": cpu(), "python": platform.python_version(),
            "tags": tags, "lengths": run_child("lengths")["points"]}


if __name__ == "__main__":
    if sys.argv[1:2] == ["--child"]:
        print(json.dumps(child(sys.argv[2])))
    else:
        RESULT.write_text(json.dumps(measure(), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
