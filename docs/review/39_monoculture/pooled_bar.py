"""The core pooled value as a bar chart (Zach, 23 Dec: "Give a clear bar chart of this core pooled value across the models").

theta_m = the mean over the three worlds (Fallowmere, the Scattering, Wealdmarch; Wealdmarch = the mean of its two starting
positions, the Ashfolk and the Reedfolk) of ln(person-days of m / person-days of Opus 5.5) in the same position, at the last day
every panel has for every model (combine_panels.json, H). Read as exp(theta) - 1: the ratio of geometric means. Error bars: 95% of
the seed noise of the pooled value, var = sum over worlds of (1/3)^2 * 2 sigma_w^2 (one run of the model and one of the baseline
in each world; the two Wealdmarch positions are taken as moving together, as runs 6 and 6b did). Dots: each world's own value.

    python3 docs/review/39_monoculture/combine_panels.py    (first, to refresh combine_panels.json)
    python3 docs/review/39_monoculture/pooled_bar.py     (pooled_bar.png against Opus 5.5; pooled_bar_sonnet55.png,
                                                          pooled_bar_haiku55.png; pooled_bar_ceiling.png, as a share of the
                                                          demographic ceiling: Zach, 24 Dec, "What about haiku or sonnet baseline?
                                                          Or as a percentage of the ceiling but just not including the ceiling")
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


WORLDS = ("Fallowmere", "the Scattering", "Wealdmarch")
MODELS = ("Opus 5.6", "Sonnet 5.6", "Opus 5.5", "Sonnet 5.5", "Haiku 5.5")


def logs():
    """{model: {world: ln(person-days / Opus 5.5's)}} at H (Wealdmarch: the mean of its two positions), and H, sigma"""
    R = json.load(open(os.path.join(HERE, "combine_panels.json")))
    out = {"Opus 5.5": {w: 0.0 for w in WORLDS}}
    for m, r in R["models"].items():
        L = r["log ratio"]
        out[m] = {"Fallowmere": L["Fallowmere"], "the Scattering": L["the Scattering"], "Wealdmarch": (L["Ashfolk"] + L["Reedfolk"]) / 2}
    return out, R["H"], R["seed sigma at H"]


def ceiling_logs(H):
    """{world: ln(Opus 5.5's person-days / the ceiling's median)} at H (ceiling.py; Wealdmarch: the mean of its two peoples)"""
    import mono_bi_2x2 as MB
    S, C = MB.series(), json.load(open(os.path.join(HERE, "ceiling.json")))
    g = {p: math.log(S[p]["Opus 5.5"][H][1] / C[p]["pdays"]["median"][H]) for p in ("Fallowmere", "the Scattering", "Ashfolk", "Reedfolk")}
    return {"Fallowmere": g["Fallowmere"], "the Scattering": g["the Scattering"], "Wealdmarch": (g["Ashfolk"] + g["Reedfolk"]) / 2}


def dots(ax, pts, y, near):
    """the per-world markers above a bar; a marker that would sit on another is lifted, so none is hidden"""
    placed = []
    for w, x in sorted(pts.items(), key=lambda t: t[1]):
        lift = 0.36
        while any(abs(x - px) < near and abs(lift - pl) < 0.1 for px, pl in placed):
            lift += 0.15
        placed.append((x, lift))
        ax.plot(x, y + lift, MK[w], color="white", mec=INK, ms=6, mew=1, zorder=4)


def draw(base, out):
    L, H, sig = logs()
    if base == "ceiling":
        c = ceiling_logs(H)
        W = {m: {w: L[m][w] + c[w] for w in WORLDS} for m in MODELS}
        var = sum((1 / 3) ** 2 * sig[w] ** 2 for w in WORLDS)           # one run of the model; the ceiling is fixed
    else:
        W = {m: {w: L[m][w] - L[base][w] for w in WORLDS} for m in MODELS}
        var = sum((1 / 3) ** 2 * 2 * sig[w] ** 2 for w in WORLDS)       # one run of the model and one of the baseline
    half = 1.96 * math.sqrt(var)
    rows = sorted(((m, sum(W[m].values()) / 3, W[m]) for m in MODELS), key=lambda r: -r[1])
    fig, ax = plt.subplots(figsize=(10, 5.2))
    share = base == "ceiling"
    for i, (m, v, worlds) in enumerate(rows):
        y = -i
        own = m == base
        if share:                                                       # linear: the share of the ceiling, bar from 0
            ax.barh(y, 100 * math.exp(v), height=0.56, color=COL[m], zorder=2)
            lo, hi = 100 * math.exp(v - half), 100 * math.exp(v + half)
            ax.errorbar(100 * math.exp(v), y, xerr=[[100 * math.exp(v) - lo], [hi - 100 * math.exp(v)]], color=INK, lw=1.2,
                        capsize=4, zorder=3)
            dots(ax, {w: 100 * math.exp(x) for w, x in worlds.items()}, y, 1.0)
            ax.text(hi + 0.8, y, f"{100 * math.exp(v):.0f}%", va="center", ha="left", fontsize=10, color=INK)
            continue
        ax.barh(y, v, height=0.56, color=COL[m], zorder=2)
        if not own:
            ax.errorbar(v, y, xerr=half, color=INK, lw=1.2, capsize=4, zorder=3)
            dots(ax, worlds, y, 0.03)
        lab = pct(v) if not own else "baseline (0)"
        ax.text(v + (half + 0.03 if v >= 0 and not own else 0.03 if v >= 0 else -half - 0.03), y, lab,
                va="center", ha="left" if v >= 0 else "right", fontsize=10, color=INK)
    ax.set_yticks([-i for i in range(len(rows))], [r[0] for r in rows], fontsize=10.5)
    if share:
        ax.set_xlim(0, 52)
        ax.set_xticks(range(0, 51, 10), [f"{t}%" for t in range(0, 51, 10)])
        ax.set_xlabel(f"person-days lived to day {H}, as a share of the demographic ceiling of the same starting people "
                      "(geometric mean over the three worlds)", fontsize=9, color=MUTED)
        title = "Each model as a share of what its starting people could have lived, pooled with each world equal"
    else:
        xs = [0.0] + [x for r in rows if r[0] != base for x in [r[1] - half, r[1] + half] + list(r[2].values())]
        lo, hi = min(xs) - 0.15, max(xs) + 0.3
        ax.axvline(0, color=INK, lw=1)
        t = [math.log(r) for r in (0.2, 0.25, 1 / 3, 0.5, 0.75, 1, 1.5, 2, 3, 4, 5) if lo < math.log(r) < hi]
        ax.set_xticks(t, [pct(x) for x in t])
        ax.set_xlim(lo, hi)
        ax.set_xlabel(f"person-days against {base} in the same starting position, day {H} (log scale; geometric mean over the "
                      "three worlds)", fontsize=9, color=MUTED)
        title = f"Each model against {base}, pooled with each world equal"
    ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.tick_params(axis="y", colors=INK, length=0)
    ax.legend(handles=[Line2D([], [], marker=MK[w], ls="", color="white", mec=INK, label=w) for w in MK] +
              [Line2D([], [], color=INK, lw=1.2, label="95% from run-to-run noise")],
              fontsize=8.5, frameon=False, loc="lower right")
    ax.set_title(title, loc="left", fontsize=12, color=INK)
    note = ("Ceiling (ceiling.py): the engine's birth rules from each world's day-0 people, every adult paired, never hungry, only "
            "unavoidable deaths; the ceiling is the same for every model, so the gaps between models are as in the other charts."
            if share else f"The baseline's own run carries noise too, so each bar's interval counts two runs; {base} itself has none drawn.")
    fig.text(0.01, 0.01, "Fallowmere and the Scattering: every person plays the model. Wealdmarch: only the heads (Haiku 5.5: the "
             "all-Haiku run). Run-to-run noise measured on Haiku 5.5 and Sonnet 5.5.\n" + note, fontsize=8, color=MUTED, wrap=True)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    path = os.path.join(HERE, out)
    fig.savefig(path, dpi=200)
    print(path, {r[0]: (f"{100 * math.exp(r[1]):.1f}%" if share else pct(r[1])) for r in rows}, "half-width", round(half, 3))


def main():
    draw("Opus 5.5", "pooled_bar.png")
    draw("Sonnet 5.5", "pooled_bar_sonnet55.png")
    draw("Haiku 5.5", "pooled_bar_haiku55.png")
    draw("ceiling", "pooled_bar_ceiling.png")


if __name__ == "__main__":
    main()
