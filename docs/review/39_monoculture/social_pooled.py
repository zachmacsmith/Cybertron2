"""The pooled ceiling-share chart for a LinkedIn / X post (Zach, 24 Dec: "Make the format version that fits. Add the cybertron 2 logo
but change the name to society eval v0.1"). 4:5 portrait, 1080 x 1350 px (LinkedIn's best feed size; X shows 4:5 whole on mobile).
The mark is the Cybertron 2 one (c2viz/site/web/favicon.svg: harvest #d9a25e over field #7cb444 and river #4e94a8), the name beside
it "Society Eval v0.1". Values: pooled_bar.share_logs() (day 100, counted from 1).

    python3 docs/review/39_monoculture/social_pooled.py      (writes social_pooled.png)
"""
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

import pooled_bar as P  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
W_IN, H_IN, DPI = 7.2, 9.0, 150


def logo(fig, x, y, s):
    """the mark at (x, y) bottom-left in figure inches, s = one square's side in inches (favicon.svg's 20 x 18 grid)"""
    u = s / 10
    for (gx, gy, c) in ((5, 8, "#d9a25e"), (0, 0, "#7cb444"), (10, 0, "#4e94a8")):
        fig.patches.append(Rectangle(((x + gx * u) / W_IN, (y + gy * u) / H_IN), s / W_IN, s / H_IN, transform=fig.transFigure,
                                     color=c, lw=0))


def main():
    L = P.share_logs()
    rows = sorted(((m, sum(L[m].values()) / 3, L[m]) for m in P.MODELS), key=lambda r: -r[1])
    fig = plt.figure(figsize=(W_IN, H_IN))
    logo(fig, 0.45, H_IN - 0.62, 0.17)
    fig.text(0.45 + 0.17 * 2 + 0.16, H_IN - 0.52, "Society Eval v0.1", transform=fig.dpi_scale_trans, fontsize=15, fontweight="bold",
             color=INK, va="center")
    fig.text(0.45 / W_IN, 1 - 1.0 / H_IN, "Cumulative person-days lived as\npercentage of maximum possible\nunconstrained "
             "population growth", fontsize=19.5, fontweight="bold", color=INK, va="top", linespacing=1.15)
    fig.text(0.45 / W_IN, 1 - 2.42 / H_IN, "AI models run simulated villages for 100 days. 100% is the most\nthe founders could have "
             "lived: never hungry, every adult paired,\nonly the deaths no one can prevent. Geometric mean of 3 worlds.",
             fontsize=10.5, color=MUTED, va="top", linespacing=1.35)
    ax = fig.add_axes((1.55 / W_IN, 1.3 / H_IN, (W_IN - 2.0) / W_IN, (H_IN - 4.7) / H_IN))
    for i, (m, v, worlds) in enumerate(rows):
        y = -i
        ax.barh(y, 100 * math.exp(v), height=0.56, color=P.COL[m], zorder=2)
        P.dots(ax, {w: 100 * math.exp(x) for w, x in worlds.items()}, y, 1.0, P.COL[m])
        ax.text(100 * math.exp(v) + 0.8, y, f"{100 * math.exp(v):.0f}%", va="center", ha="left", fontsize=15, color=INK)
    ax.set_yticks([-i for i in range(len(rows))], [r[0] for r in rows], fontsize=14)
    ax.set_xlim(0, 40)
    ax.set_xticks(range(0, 41, 10), [f"{t}%" for t in range(0, 41, 10)])
    ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=11.5)
    ax.tick_params(axis="y", colors=INK, length=0)
    lab = {"Fallowmere": "Fallowmere", "the Scattering": "the Scattering", "Wealdmarch": "Wealdmarch (heads only)"}
    ax.legend(handles=[Line2D([], [], marker=P.MK[w], ls="", color="#bbbbbb", mec=INK, label=lab[w]) for w in P.MK],
              fontsize=10.5, frameon=False, loc="lower right", title="3 distinct worlds (each run once)", title_fontsize=10.5,
              alignment="left")
    fig.text(0.45 / W_IN, 0.32 / H_IN, "Fallowmere and the Scattering: every villager is the model. Wealdmarch: household heads "
             "are\nthe model, everyone else Haiku 5.5. Day 100 of 100.", fontsize=9, color=MUTED, linespacing=1.35)
    out = os.path.join(HERE, "social_pooled.png")
    fig.savefig(out, dpi=DPI)
    print(out, fig.get_size_inches() * DPI)


if __name__ == "__main__":
    main()
