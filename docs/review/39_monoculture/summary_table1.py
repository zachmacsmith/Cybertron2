"""Person-days lived by day 98-99, each model against Opus 5.5 in the same panel (Zach, 24 Dec: "Can you turn that 1. Table into
a clear single summary chart?", then "we can just do person days since it's a better measure anyway"). One row a model; a marker
for each panel; the bar is the pooled value, each world equal (Wealdmarch the geometric mean of its two peoples), as pooled_bar.py.
Data: mono_bi_2x2.series(); days 0-98 monocultural, 0-99 Wealdmarch.

    python3 docs/review/39_monoculture/summary_table1.py      (writes summary_table1.png)
"""
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

import mono_bi_2x2 as M  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
PANELS = (("Fallowmere", "Fallowmere (all one model)", "o"), ("the Scattering", "the Scattering (all one model)", "s"),
          ("Ashfolk", "Wealdmarch Ashfolk (heads only)", "^"), ("Reedfolk", "Wealdmarch Reedfolk (heads only)", "v"))
WORLD = {"Fallowmere": "F", "the Scattering": "S", "Ashfolk": "W", "Reedfolk": "W"}


def values():
    S = M.series()
    pct = {}
    for key, _, _ in PANELS:
        runs = S[key]
        d = min(max(runs[m]) for m in M.MODELS)
        base = runs["Opus 5.5"][d][1]
        for m in M.MODELS:
            pct[(m, key)] = 100 * runs[m][d][1] / base
    pooled = {}
    for m in M.MODELS:
        w = {"F": [], "S": [], "W": []}
        for key, _, _ in PANELS:
            w[WORLD[key]].append(math.log(pct[(m, key)] / 100))
        pooled[m] = 100 * math.exp(sum(sum(v) / len(v) for v in w.values()) / 3)
    return pct, pooled


def pooled_values():
    return values()[1]


def main():
    pct, pooled = values()
    order = sorted(M.MODELS, key=lambda m: pooled[m])
    fig, ax = plt.subplots(figsize=(10, 4.8))
    for y, m in enumerate(order):
        ax.barh(y, pooled[m], height=0.55, color=M.COL[m], alpha=0.30, zorder=1)
        for key, _, mk in PANELS:
            ax.plot(pct[(m, key)], y, mk, ms=8, color=M.COL[m], mec="white", mew=1.2, zorder=3)
        ax.text(max(max(pct[(m, k)] for k, _, _ in PANELS), pooled[m]) + 4, y, f"{pooled[m]:.0f}%", va="center",
                fontsize=10, color=INK)
    ax.axvline(100, color=MUTED, lw=1, ls=(0, (4, 3)), zorder=2)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels(order, fontsize=10, color=INK)
    ax.set_xlim(0, 200)
    ax.set_xlabel("person-days lived, % of Opus 5.5 in the same panel", fontsize=9, color=MUTED)
    ax.xaxis.grid(True, color=GRID, zorder=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=9, left=False)
    h = [Line2D([], [], marker=mk, ls="", color=MUTED, mec="white", ms=8, label=t) for _, t, mk in PANELS]
    h.append(Line2D([], [], lw=8, color=MUTED, alpha=0.3, label="pooled, each world equal (number at right)"))
    ax.legend(handles=h, loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=3, frameon=False, fontsize=8.5)
    fig.suptitle("Person-days lived by day 98-99, against Opus 5.5", x=0.01, ha="left", fontsize=12, color=INK)
    fig.text(0.01, 0.01, "One run per model per panel. Wealdmarch: only household heads play the model, everyone else Haiku 5.5 "
             "(runs 10-13; Haiku 5.5 from the all-Haiku run 6).", fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 1.0))
    out = os.path.join(HERE, "summary_table1.png")
    fig.savefig(out, dpi=200)
    print(out, {m: round(pooled[m]) for m in order})


if __name__ == "__main__":
    main()
