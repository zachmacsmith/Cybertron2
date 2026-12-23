"""The core pooled value as a bar chart (Zach, 23 Dec: "Give a clear bar chart of this core pooled value across the models").

theta_m = the mean over the three worlds (Fallowmere, the Scattering, Wealdmarch; Wealdmarch = the mean of its two starting
positions, the Ashfolk and the Reedfolk) of ln(person-days of m / person-days of Opus 5.5) in the same position, at the last day
every panel has for every model (combine_panels.json, H). Read as exp(theta) - 1: the ratio of geometric means. Error bars: 95% of
the seed noise of the pooled value, var = sum over worlds of (1/3)^2 * 2 sigma_w^2 (one run of the model and one of the baseline
in each world; the two Wealdmarch positions are taken as moving together, as runs 6 and 6b did). Dots: each world's own value.

    python3 docs/review/39_monoculture/combine_panels.py    (first, to refresh combine_panels.json)
    python3 docs/review/39_monoculture/pooled_bar.py
"""
import json
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
COL = {"Opus 5.6": "#0d6e4c", "Sonnet 5.6": "#8a2f0c", "Opus 5.5": "#1baf7a", "Sonnet 5.5": "#eb6834", "Haiku 5.5": "#3a6fb0"}
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
MK = {"Fallowmere": "o", "the Scattering": "s", "Wealdmarch": "D"}


def pct(x):
    return f"{100 * (math.exp(x) - 1):+.0f}%"


def main():
    R = json.load(open(os.path.join(HERE, "combine_panels.json")))
    H, sig = R["H"], R["seed sigma at H"]
    var = sum((1 / 3) ** 2 * 2 * sig[w] ** 2 for w in ("Fallowmere", "the Scattering", "Wealdmarch"))
    half = 1.96 * math.sqrt(var)
    rows = []
    for m, r in R["models"].items():
        L = r["log ratio"]
        worlds = {"Fallowmere": L["Fallowmere"], "the Scattering": L["the Scattering"], "Wealdmarch": (L["Ashfolk"] + L["Reedfolk"]) / 2}
        rows.append((m, sum(worlds.values()) / 3, worlds))
    rows.append(("Opus 5.5", 0.0, None))
    rows.sort(key=lambda r: -r[1])
    fig, ax = plt.subplots(figsize=(10, 5.2))
    for i, (m, v, worlds) in enumerate(rows):
        y = -i
        ax.barh(y, v, height=0.56, color=COL[m], zorder=2)
        if worlds:
            ax.errorbar(v, y, xerr=half, color=INK, lw=1.2, capsize=4, zorder=3)
            for k, (w, x) in enumerate(worlds.items()):
                ax.plot(x, y + 0.36, MK[w], color="white", mec=INK, ms=6, mew=1, zorder=4)
        lab = pct(v) if worlds else "baseline (0)"
        ax.text(v + (half + 0.03 if v >= 0 and worlds else 0.03 if v >= 0 else -half - 0.03), y, lab,
                va="center", ha="left" if v >= 0 else "right", fontsize=10, color=INK)
    ax.set_yticks([-i for i in range(len(rows))], [r[0] for r in rows], fontsize=10.5)
    ax.axvline(0, color=INK, lw=1)
    t = [math.log(r) for r in (0.25, 0.5, 0.75, 1, 1.5, 2)]
    ax.set_xticks(t, [pct(x) for x in t])
    ax.set_xlim(math.log(0.22), math.log(2.3))
    ax.set_xlabel(f"person-days against Opus 5.5 in the same starting position, day {H} (log scale; geometric mean over the three worlds)",
                  fontsize=9, color=MUTED)
    ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.tick_params(axis="y", colors=INK, length=0)
    ax.legend(handles=[Line2D([], [], marker=MK[w], ls="", color="white", mec=INK, label=w) for w in MK] +
              [Line2D([], [], color=INK, lw=1.2, label="95% from run-to-run noise")],
              fontsize=8.5, frameon=False, loc="lower right")
    ax.set_title("Each model against Opus 5.5, pooled with each world equal", loc="left", fontsize=12, color=INK)
    fig.text(0.01, 0.01, "Fallowmere and the Scattering: every person plays the model. Wealdmarch: only the heads (Haiku 5.5: the "
             "all-Haiku run).\nThe noise bars are wide mainly because Fallowmere's run-to-run noise (measured on Haiku 5.5 and "
             "Sonnet 5.5) is large; it is likely smaller for strong models.", fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    out = os.path.join(HERE, "pooled_bar.png")
    fig.savefig(out, dpi=200)
    print(out, {r[0]: pct(r[1]) for r in rows}, "95% half-width", round(half, 3))


if __name__ == "__main__":
    main()
