"""The plainest summary (Zach, 24 Dec: "one chart that is simple and immediately obvious about what it is showing / how the 5.6
models compare", then "Make it like the log percentage above / below opus 5.5, with opus 5.5 being the zero point"): one bar a
model, the person-days its societies lived by day 98-99 against Opus 5.5's, pooled over the three worlds with each world equal
(summary_table1.py's pooled value), drawn on a log scale labelled in percent.

    python3 docs/review/39_monoculture/summary_simple.py      (writes summary_simple.png)
"""
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import mono_bi_2x2 as M  # noqa: E402
import summary_table1 as T  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
ORDER = ("Opus 5.6", "Opus 5.5", "Sonnet 5.6", "Sonnet 5.5", "Haiku 5.5")
TICKS = (-60, -50, -25, 0, 25, 50)


def main():
    P = T.pooled_values()
    fig, ax = plt.subplots(figsize=(9, 4.8))
    xs = [0, 1, 2.5, 3.5, 5]
    for x, m in zip(xs, ORDER):
        v = math.log(P[m] / 100)
        pct = P[m] - 100
        if m == "Opus 5.5":
            ax.plot(x, 0, "o", ms=9, color=M.COL[m], zorder=3)
            ax.text(x, 0.04, "0 (baseline)", ha="center", va="bottom", fontsize=10, color=INK)
            continue
        new = "5.6" in m
        ax.bar(x, v, width=0.8, color=M.COL[m], zorder=2)
        ax.text(x, v + (0.03 if v >= 0 else -0.03), f"{pct:+.0f}%", ha="center", va="bottom" if v >= 0 else "top",
                fontsize=13 if new else 11, fontweight="bold" if new else "normal", color=INK)
    ax.axhline(0, color=M.COL["Opus 5.5"], lw=1.6, zorder=2)
    ax.set_yticks([math.log(1 + t / 100) for t in TICKS])
    ax.set_yticklabels([f"{t:+d}%" if t else "0" for t in TICKS])
    ax.set_ylim(math.log(0.36), math.log(1.62))
    ax.set_ylabel("person-days lived, against Opus 5.5 (log scale)", fontsize=9, color=MUTED)
    ax.set_xticks(xs)
    ax.set_xticklabels(ORDER, fontsize=10.5, color=INK)
    ax.tick_params(axis="x", length=0, pad=8)
    ax.yaxis.grid(True, color=GRID, zorder=0)
    for s in ("top", "right", "left", "bottom"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=MUTED, left=False, labelsize=9)
    for lab in ax.get_xticklabels():
        lab.set_color(INK)
    g_opus = 100 * (P["Opus 5.6"] / P["Opus 5.5"] - 1)
    g_son = 100 * (P["Sonnet 5.6"] / P["Sonnet 5.5"] - 1)
    fig.suptitle("Person-days lived by day 99, above or below Opus 5.5", x=0.01, ha="left", fontsize=13, color=INK)
    fig.text(0.01, 0.905, f"Each 5.6 model against its 5.5 version: Opus {g_opus:+.0f}%, Sonnet {g_son:+.0f}%.  Pooled over three "
             "worlds, each world equal; one run per model per world.", fontsize=9, color=MUTED)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    out = os.path.join(HERE, "summary_simple.png")
    fig.savefig(out, dpi=200)
    print(out)


if __name__ == "__main__":
    main()
