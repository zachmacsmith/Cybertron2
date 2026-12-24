"""One chart of the day-99 results by world and model (Zach, 24 Dec: "Can you turn that 1. Table into a clear single summary
chart?"): each bar is a model's person-days lived to the last common day (98 monocultural, 99 Wealdmarch), as a percentage of
Opus 5.5's in the same panel; the number on each bar is the people alive at that day. Data: mono_bi_2x2.series().

    python3 docs/review/39_monoculture/summary_table1.py      (writes summary_table1.png)
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

import mono_bi_2x2 as M  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
PANELS = (("Fallowmere", "Fallowmere\nmonocultural"), ("the Scattering", "the Scattering\nmonocultural"),
          ("Ashfolk", "Wealdmarch: Ashfolk\nheads only"), ("Reedfolk", "Wealdmarch: Reedfolk\nheads only"))


def main():
    S = M.series()
    fig, ax = plt.subplots(figsize=(11, 5.6))
    w = 0.16
    for i, (key, _) in enumerate(PANELS):
        runs = S[key]
        d = min(max(runs[m]) for m in M.MODELS)
        base = runs["Opus 5.5"][d][1]
        for j, m in enumerate(M.MODELS):
            alive, pd = runs[m][d][0], runs[m][d][1]
            x = i + (j - 2) * (w + 0.02)
            y = 100 * pd / base
            ax.bar(x, y, width=w, color=M.COL[m], edgecolor="white", linewidth=2, zorder=2)
            ax.text(x, y + 2, f"{alive:.0f}", ha="center", va="bottom", fontsize=8.5, color=INK)
    ax.axhline(100, color=MUTED, lw=1, ls=(0, (4, 3)), zorder=1)
    ax.text(3.55, 101, "Opus 5.5", fontsize=8, color=MUTED, va="bottom", ha="right")
    ax.set_xticks(range(len(PANELS)))
    ax.set_xticklabels([t for _, t in PANELS], fontsize=9.5, color=INK)
    ax.set_ylabel("person-days lived, % of Opus 5.5 in the same panel", fontsize=9, color=MUTED)
    ax.set_ylim(0, 200)
    ax.yaxis.grid(True, color=GRID, zorder=0)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color(MUTED)
    ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=8.5)
    ax.legend(handles=[Patch(color=M.COL[m], label=m) for m in M.MODELS], loc="upper center", ncol=5, frameon=False,
              fontsize=9, bbox_to_anchor=(0.5, 1.07))
    fig.suptitle("Each model's society by day 98-99: person-days lived (bar) and people alive at the end (number)",
                 x=0.01, ha="left", fontsize=12, color=INK)
    fig.text(0.01, 0.01, "Monocultural: every person plays the model (one run each, days 0-98). Wealdmarch: only household heads play "
             "it, everyone else Haiku 5.5, days 0-99; Opus and Sonnet heads from the swapped runs 10-13, Haiku 5.5 from the "
             "all-Haiku run 6.", fontsize=8, color=MUTED, wrap=True)
    fig.tight_layout(rect=(0, 0.05, 1, 0.97))
    out = os.path.join(HERE, "summary_table1.png")
    fig.savefig(out, dpi=200)
    print(out)


if __name__ == "__main__":
    main()
