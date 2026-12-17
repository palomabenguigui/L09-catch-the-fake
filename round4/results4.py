# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib"]
# ///
"""Round 4 chart: score per detective model on each text, read from round4/scoreboard.csv."""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from plots import GRID, INK, MUTED  # noqa: E402

COLORS = {"Sonnet 5.5": "#257de0", "Haiku 5.5": "#f47230"}
NAME = {"claude-sonnet-5-5": "Sonnet 5.5", "claude-haiku-5-5": "Haiku 5.5"}


def main():
    rows = list(csv.DictReader(open(HERE / "scoreboard.csv")))
    texts = ["Sonnet 5.5", "Haiku 5.5"]
    fig, ax = plt.subplots(figsize=(8.6, 5.6), dpi=150)
    w = 0.36
    for k, det in enumerate(["Sonnet 5.5", "Haiku 5.5"]):
        xs, vals, labs = [], [], []
        for i, t in enumerate(texts):
            r = next(r for r in rows if NAME[r["detector"]] == det and NAME[r["faker"]] == t)
            xs.append(i + (k - 0.5) * w)
            vals.append(float(r["score"]))
            labs.append(f"{float(r['score']):.1f}\n{r['caught']} of {r['N']} caught\n{r['fp']} false pos.")
        bars = ax.bar(xs, vals, w - 0.03, color=COLORS[det], label=det, edgecolor="white", linewidth=1.5)
        for b, lab in zip(bars, labs):
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.15, lab, ha="center", va="bottom",
                    color=INK, fontsize=9.5, linespacing=1.3)
    ax.set_xticks(range(2), [f"Text written by {t}" for t in texts], fontsize=10.5)
    ax.set_ylim(0, 10)
    ax.set_yticks(range(0, 11, 2))
    ax.set_ylabel("Score (0 to 10; 5 fakes per text)", color=INK)
    ax.set_xlabel("Each text has 5 fakes and 3 true 'trap' sentences. One run per bar.", color=MUTED, labelpad=10)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    ax.yaxis.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=INK, length=0)
    fig.suptitle("Round 4: Sonnet 5.5 and Haiku 5.5 as detectives, on both texts", fontsize=13, color=INK, y=0.985)
    ax.legend(title="Detective model", loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=2, frameon=False,
              labelcolor=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(HERE / "results.png")
    print("wrote results.png")


if __name__ == "__main__":
    main()
