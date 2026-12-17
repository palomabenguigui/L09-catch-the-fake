"""Charts for analyze.py. Static images: blue/orange categorical slots 1-2."""
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

COLORS = {"agent-a": "#257de0", "agent-b": "#f47230"}  # validated slots 1 and 2
INK, MUTED, GRID = "#191919", "#666666", "#e3e3e3"


def _style(ax):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    ax.yaxis.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=INK, length=0)


def grouped(labels, series, ylim, ticks, fmt, title, ylabel, xlabel, path, note=""):
    """series: {agent: [values]}; one group per label, one bar per agent."""
    fig, ax = plt.subplots(figsize=(9, 5.6), dpi=150)
    w = 0.36
    for k, (agent, vals) in enumerate(series.items()):
        xs = [i + (k - 0.5) * w for i in range(len(labels))]
        bars = ax.bar(xs, vals, w - 0.03, color=COLORS[agent], label=agent,
                      edgecolor="white", linewidth=1.5)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + ylim[1] * 0.015, fmt(v),
                    ha="center", va="bottom", color=INK, fontsize=11, clip_on=False)
    ax.set_xticks(range(len(labels)), labels, fontsize=10)
    ax.set_ylim(*ylim)
    ax.set_yticks(ticks)
    ax.set_ylabel(ylabel, color=INK)
    ax.set_xlabel(xlabel, color=INK, labelpad=10)
    _style(ax)
    fig.suptitle(title, fontsize=13, color=INK, x=0.5, y=0.985)
    ax.legend(title="Detective", loc="upper center", bbox_to_anchor=(0.5, 1.22),
              ncol=2, frameon=False, labelcolor=INK)
    if note:
        fig.text(0.5, 0.01, note, ha="center", fontsize=9, color=MUTED)
    fig.subplots_adjust(top=0.76, bottom=0.2 if note else 0.14, left=0.09, right=0.97)
    fig.savefig(path)
    plt.close(fig)


def wrap(s: str, width: int = 14) -> str:
    return "\n".join(textwrap.wrap(s, width))
