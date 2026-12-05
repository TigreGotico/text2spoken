"""Write the figures of docs/img/, or check that the committed files are current.

Usage:
    python scripts/docs_figures.py            run each docs/img/plot_*.py and write the tables of docs/coverage.md and
                                              docs/performance.md
    python scripts/docs_figures.py --check    exit 1 when the data of a committed figure or a table differs from a fresh read
    python scripts/docs_figures.py --check --rows   the same, and include the rows-per-language figure and the
                                                    row columns of the support table
    python scripts/docs_figures.py --measure  run the timing again, write docs/img/timing.json, then write each figure

Each docs/img/plot_<name>.py writes <name>.json, the values it draws, then <name>.svg and <name>-dark.svg. The check
compares the JSON only and needs no matplotlib, because the SVG bytes move between matplotlib versions.

The check leaves out the rows-per-language figure and the row columns of the support table unless `--rows` is
given, because each added test row changes them. The workflow .github/workflows/docs-figures.yml writes the
figure again after each push to dev.
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "docs" / "img"
TIMING = IMG / "timing.json"
COVERAGE = ROOT / "docs" / "coverage.md"
PERFORMANCE = ROOT / "docs" / "performance.md"
PERFORMANCE_RESULT = ROOT / "benchmarks" / "results" / "performance.json"
ROWS = IMG / "rows-per-language.json"
sys.path.insert(0, str(IMG))

TIMING_SENTENCE = "Dr Smith paid £3.50 for 2 tickets on 14 March 2024 at 7:30 pm. "
TIMING_REPEATS = (1, 2, 4, 8, 16, 32, 64, 128, 256)
TIMING_TAG = "en-GB"


def measure() -> dict:
    from text2spoken import normalize

    normalize(TIMING_SENTENCE, TIMING_TAG)
    points = []
    for repeats in TIMING_REPEATS:
        sample = TIMING_SENTENCE * repeats
        seconds = []
        for _ in range(5):
            start = time.perf_counter()
            normalize(sample, TIMING_TAG)
            seconds.append(time.perf_counter() - start)
        points.append({"characters": len(sample), "milliseconds": round(min(seconds) * 1000, 1)})
    return {"tag": TIMING_TAG, "sentence": TIMING_SENTENCE, "cpu": cpu(), "points": points}


def cpu() -> str:
    """The CPU model name from /proc/cpuinfo, or the platform processor string."""
    import platform
    try:
        with open("/proc/cpuinfo", encoding="utf-8") as info:
            return next(line.split(":", 1)[1].strip() for line in info if line.startswith("model name"))
    except (OSError, StopIteration):
        return platform.processor() or platform.machine()


def no_file_table() -> str:
    """The table of the leader tags with no language file, from supports(tag).forms."""
    from leaders import NO_FILE_TAGS
    from text2spoken import supports

    forms = {tag: sorted(form.value for form in supports(tag).forms) for tag in NO_FILE_TAGS}
    count = len(NO_FILE_TAGS)
    sentence = (f"{'One leader language has' if count == 1 else f'{count} leader languages have'} no language file. "
                + " ".join(f"`{tag}` reads {', '.join(f'`{form}`' for form in forms[tag])}." for tag in NO_FILE_TAGS))
    rows = [sentence, "", "| Tag | Forms |", "| --- | --- |"]
    rows += [f"| `{tag}` | {', '.join(f'`{form}`' for form in forms[tag])} |" for tag in NO_FILE_TAGS]
    return "\n".join(rows) + "\n"


def share(count: int, total: int) -> str:
    return f"{count} ({count / total * 100:.1f} %)" if total else "0"


def support_table() -> str:
    """One row per leader tag, then one row per other language file, from supports(tag).forms and tests/data. The
    row columns count the whole file of the tag."""
    from leaders import LANGUAGE_NAMES, LEADER_TAGS, leaders_in_order
    from rows import checked, codes, policy, read_rows, silver
    from text2spoken import supports

    files = codes()
    led = {tag.split("-")[0] for tag in LEADER_TAGS}
    entries = [(tag, tag) for tag in LEADER_TAGS] + [(code, code) for code in leaders_in_order(files) if code not in led]
    lines = ["| Language | Tag | File | Forms | Rows | Rows of the tag | Cited | Policy | Silver | Checked |",
             "| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for tag, shown in entries:
        support = supports(tag)
        code = support.code
        pool = read_rows(code) if code in files else []
        of_tag = str(sum(row["tag"] == tag for row in pool)) if "-" in tag else "-"
        name = f"[{LANGUAGE_NAMES[code]}](languages/{code}.md)" if code in files else LANGUAGE_NAMES[code]
        forms = sorted(form.value for form in support.forms)
        listed = f"{len(forms)}: " + ", ".join(f"`{form}`" for form in forms)
        source = f"`{code}.tsv`" if code in files else "none"
        silvered = sum(map(silver, pool))
        policed = sum(map(policy, pool))
        lines.append(f"| {name} | `{shown}` | {source} | {listed} | {len(pool)} | {of_tag} | "
                     f"{len(pool) - silvered - policed} | {policed} | {silvered} | "
                     f"{share(sum(map(checked, pool)), len(pool))} |")
    every = [row for code in files for row in read_rows(code)]
    files_with = [code for code in files if any(map(silver, read_rows(code)))]
    files_without = [code for code in files if code not in files_with]
    names = lambda listed: ", ".join(f"`{code}`" for code in listed)
    sentence = (f"The {len(files)} files hold {len(every):,} test rows. "
                f"{sum(map(policy, every))} rows are policy rows. {sum(map(silver, every))} rows are silver, in "
                f"{len(files_with)} files: {names(files_with)}. The other {len(files_without)} files hold only cited rows: "
                f"{names(files_without)}. {sum(map(checked, every))} of {len(every):,} rows ("
                f"{sum(map(checked, every)) / len(every) * 100:.1f} %) have a `checked_by` value other than `unchecked`; every other "
                "row says `unchecked`.")
    return sentence + "\n\n" + "\n".join(lines) + "\n"


def performance_table() -> str:
    """The tables of docs/performance.md, from benchmarks/results/performance.json."""
    import statistics

    result = json.loads(PERFORMANCE_RESULT.read_text(encoding="utf-8"))
    tags = result["tags"]
    imported = round(statistics.median(entry["import_ms"] for entry in tags))
    lines = [f"`import text2spoken` takes {imported} ms of process time.", "",
             "| Tag | Sentence | First call, in a fresh process (ms) | First call after another tag (ms) | Later call (ms) |",
             "| --- | --- | ---: | ---: | ---: |"]
    for entry in tags:
        later = round(statistics.median(other["later_first_call_ms"][entry["tag"]] for other in tags if other is not entry))
        lines.append(f"| `{entry['tag']}` | {entry['sentence']} | {entry['first_call_ms']} | {later} | {entry['warm_call_ms']} |")
    lines += ["", "| Characters | Time of one call (ms) | Microseconds for each character |", "| ---: | ---: | ---: |"]
    for point in result["lengths"]:
        lines.append(f"| {point['characters']:,} | {point['milliseconds']:,} | {point['milliseconds'] / point['characters'] * 1000:.0f} |")
    lines += ["", f"The numbers come from {result['cpu']}, Python {result['python']}. A later call is the mean of "
                  f"{result['warm_calls']} calls. A text of `{result['length_tag']}` takes the mean of {result['length_calls']} calls."]
    return "\n".join(lines) + "\n"


BLOCKS = {
    COVERAGE: [("no-file-table", no_file_table), ("support-table", support_table)],
    PERFORMANCE: [("performance-table", performance_table)],
}
KEPT_CELLS = 4
"""The leading cells of the support table that no added test row changes: language, tag, file and forms."""


def with_blocks(page: str, builders: list) -> str:
    for name, build in builders:
        start, end = f"<!-- {name} -->\n", f"<!-- /{name} -->"
        head, rest = page.split(start, 1)
        page = head + start + build() + end + rest.split(end, 1)[1]
    return page


def without_rows(page: str) -> str:
    """The page with the row columns and the sentence of the support table removed."""
    start, end = "<!-- support-table -->\n", "<!-- /support-table -->"
    head, rest = page.split(start, 1)
    block, tail = rest.split(end, 1)
    kept = ["|".join(line.split("|")[:KEPT_CELLS + 1]) for line in block.splitlines() if line.startswith("|")]
    return head + start + "\n".join(kept) + end + tail


def main(argv: list[str]) -> int:
    if "--measure" in argv:
        TIMING.write_text(json.dumps(measure(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    check = "--check" in argv
    rows = "--rows" in argv or not check
    skipped = {TIMING} if rows else {TIMING, ROWS}
    before = {path: path.read_bytes() for path in IMG.glob("*.json") if path not in skipped}
    env = {**os.environ, "DOCS_FIGURES_DATA_ONLY": "1"} if check else None
    for script in sorted(IMG.glob("plot_*.py")):
        if script.name != "plot_style.py" and (rows or script.name != "plot_rows_per_language.py"):
            subprocess.run([sys.executable, str(script)], cwd=ROOT, check=True, env=env)
    for path, builders in BLOCKS.items():
        page = path.read_text(encoding="utf-8")
        fresh = with_blocks(page, builders)
        same = fresh == page or (check and not rows and path is COVERAGE and without_rows(fresh) == without_rows(page))
        if not same and check:
            print(f"stale: a table of {path.relative_to(ROOT)}; run python scripts/docs_figures.py", file=sys.stderr)
            return 1
        if not same:
            path.write_text(fresh, encoding="utf-8")
    if check:
        stale = [path.name for path in sorted(IMG.glob("*.json"))
                 if path not in skipped and before.get(path) != path.read_bytes()]
        if stale:
            print(f"stale: {', '.join(stale)}; run python scripts/docs_figures.py", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
