"""docs/img/performance.svg: the process time of `normalize` against the length of the text.

    python docs/img/plot_performance.py

The points come from benchmarks/results/performance.json, which `python scripts/bench_performance.py` writes.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from plot_style import save  # noqa: E402

RESULT = Path(__file__).resolve().parents[2] / "benchmarks" / "results" / "performance.json"


def points() -> dict:
    result = json.loads(RESULT.read_text(encoding="utf-8"))
    return {"tag": result["length_tag"], "cpu": result["cpu"], "points": result["lengths"]}


def draw(fig, theme, data):
    xs = [p["characters"] for p in data["points"]]
    ys = [p["milliseconds"] for p in data["points"]]
    ax = fig.subplots()
    ax.plot(xs, ys, color=theme["series"][0], marker="o")
    for x, y in zip(xs, ys):
        ax.annotate(f"{y:,} ms", (x, y), textcoords="offset points", xytext=(-6, 8), ha="right", color=theme["text"],
                    fontsize=9)
    ax.set_xlabel("Characters in the text")
    ax.set_ylabel("Milliseconds of process time")
    ax.set_xlim(0)
    ax.set_ylim(0, max(ys) * 1.15)
    ax.set_title(f"Cost of one normalize call against the length of the text, {data['tag']}")


if __name__ == "__main__":
    save("docs/img/performance", draw, points())
