"""The plainest summary (Zach, 24 Dec: "one chart that is simple and immediately obvious about what it is showing / how the 5.6
models compare"): one bar a model, the person-days its societies lived by day 98-99, as a percentage of Opus 5.5's, pooled over
the three worlds with each world equal (summary_table1.py's pooled value).

    python3 docs/review/39_monoculture/summary_simple.py      (writes summary_simple.png)
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import mono_bi_2x2 as M  # noqa: E402
import summary_table1 as T  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
ORDER = ("Opus 5.6", "Opus 5.5", "Sonnet 5.6", "Sonnet 5.5", "Haiku 5.5")


def main():
    P = T.pooled_values()
    fig, ax = plt.subplots(figsize=(9, 4.6))
    xs = [0, 1, 2.5, 3.5, 5]
    for x, m in zip(xs, ORDER):
        new = "5.6" in m
        ax.bar(x, P[m], width=0.8, color=M.COL[m], zorder=2)
        ax.text(x, P[m] + 3, f"{P[m]:.0f}", ha="center", va="bottom", fontsize=13 if new else 11,
                fontweight="bold" if new else "normal", color=INK)
    for a, b, x0, x1 in (("Opus 5.6", "Opus 5.5", 0, 1), ("Sonnet 5.6", "Sonnet 5.5", 2.5, 3.5)):
        r = 100 * (P[a] / P[b] - 1)
        top = max(P[a], P[b]) + 22
        ax.plot([x0, x0, x1, x1], [top - 5, top, top, top - 5], color=MUTED, lw=1)
        ax.text((x0 + x1) / 2, top + 2, f"5.6 is {r:+.0f}%", ha="center", va="bottom", fontsize=10.5, color=INK)
    ax.set_xticks(xs)
    ax.set_xticklabels(ORDER, fontsize=10.5, color=INK)
    ax.set_ylim(0, 172)
    ax.set_yticks([0, 50, 100, 150])
    ax.set_ylabel("Opus 5.5 = 100", fontsize=9, color=MUTED)
    ax.yaxis.grid(True, color=GRID, zorder=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(colors=MUTED, left=False, labelsize=9)
    fig.suptitle("How long each model's societies lived: person-days by day 99", x=0.01, ha="left", fontsize=13, color=INK)
    fig.text(0.01, 0.905, "Pooled over three worlds (Fallowmere, the Scattering, Wealdmarch), each world equal; one run per model "
             "per world", fontsize=9, color=MUTED)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    out = os.path.join(HERE, "summary_simple.png")
    fig.savefig(out, dpi=200)
    print(out)


if __name__ == "__main__":
    main()
