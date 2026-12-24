"""The core pooled value as a bar chart (Zach, 23 Dec: "Give a clear bar chart of this core pooled value across the models").

theta_m = the mean over the three worlds (Fallowmere, the Scattering, Wealdmarch; Wealdmarch = the mean of its two starting
positions, the Ashfolk and the Reedfolk) of ln(person-days of m / person-days of Opus 5.5) in the same position, at the last day
every panel has for every model (combine_panels.json, H). Read as exp(theta) - 1: the ratio of geometric means. No error bars
(Zach, 24 Dec: "we don't really have a good variance estimate because that was just some models so really we should probably
just remove those"); they were 95% of the seed noise of the pooled value, var = sum over worlds of (1/3)^2 * 2 sigma_w^2 (one run of the model and one of the baseline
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


def share_logs(day=99):
    """{model: {world: ln(person-days to day 99 / the ceiling's median)}}: Fallowmere and the Scattering with night 99 counted
    (scattering_ceiling.runs), Wealdmarch the mean of its two peoples (mono_bi_2x2.series)"""
    import mono_bi_2x2 as MB
    import scattering_ceiling as SC
    CJ, S = json.load(open(os.path.join(HERE, "ceiling.json"))), MB.series()
    out = {m: {} for m in MODELS}
    for w, prefix in (("Fallowmere", "m1b"), ("the Scattering", "m5")):
        for m, pd_, _, _ in SC.runs(prefix):
            if m in out:
                out[m][w] = math.log(pd_ / CJ[w]["pdays"]["median"][day])
    for m in MODELS:
        out[m]["Wealdmarch"] = sum(math.log(S[p][m][day][1] / CJ[p]["pdays"]["median"][day]) for p in ("Ashfolk", "Reedfolk")) / 2
    return out


def dots(ax, pts, y, near, col):
    """the per-world markers above a bar; a marker that would sit on another is lifted, so none is hidden"""
    placed = []
    for w, x in sorted(pts.items(), key=lambda t: t[1]):
        lift = 0.36
        while any(abs(x - px) < near and abs(lift - pl) < 0.1 for px, pl in placed):
            lift += 0.15
        placed.append((x, lift))
        ax.plot(x, y + lift, MK[w], color=col, mec=INK, ms=7, mew=0.8, zorder=4)


def draw(base, out):
    L, H, sig = logs()
    if base == "ceiling":                                               # day 99, the runs' last day (scattering_ceiling.py)
        W = share_logs()
    else:
        W = {m: {w: L[m][w] - L[base][w] for w in WORLDS} for m in MODELS}
    rows = sorted(((m, sum(W[m].values()) / 3, W[m]) for m in MODELS), key=lambda r: -r[1])
    fig, ax = plt.subplots(figsize=(10, 5.2))
    share = base == "ceiling"
    for i, (m, v, worlds) in enumerate(rows):
        y = -i
        own = m == base
        if share:                                                       # linear: the share of the ceiling, bar from 0
            ax.barh(y, 100 * math.exp(v), height=0.56, color=COL[m], zorder=2)
            dots(ax, {w: 100 * math.exp(x) for w, x in worlds.items()}, y, 1.0, COL[m])
            ax.text(100 * math.exp(v) + 0.8, y, f"{100 * math.exp(v):.0f}%", va="center", ha="left", fontsize=14, color=INK)
            continue
        ax.barh(y, v, height=0.56, color=COL[m], zorder=2)
        if not own:
            dots(ax, worlds, y, 0.03, COL[m])
        lab = pct(v) if not own else "baseline (0)"
        ax.text(v + (0.03 if v >= 0 else -0.03), y, lab,
                va="center", ha="left" if v >= 0 else "right", fontsize=10, color=INK)
    ax.set_yticks([-i for i in range(len(rows))], [r[0] for r in rows], fontsize=13.5 if share else 10.5)
    if share:
        ax.set_xlim(0, 40)
        ax.set_xticks(range(0, 41, 10), [f"{t}%" for t in range(0, 41, 10)])
        title = "Cumulative person-days lived after 100 days as percentage of maximum\npossible unconstrained population growth (geometric mean of 3 worlds)"
    else:
        xs = [0.0] + [x for r in rows if r[0] != base for x in [r[1]] + list(r[2].values())]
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
    ax.tick_params(colors=MUTED, labelsize=12 if share else 9)
    ax.tick_params(axis="y", colors=INK, length=0)
    ax.legend(handles=[Line2D([], [], marker=MK[w], ls="", color="#bbbbbb", mec=INK, label=w) for w in MK],
              fontsize=11.5 if share else 8.5, frameon=False, loc="lower right",
              title="3 distinct worlds (each run once)", title_fontsize=11.5 if share else 8.5, alignment="left")
    ax.set_title(title, loc="left", fontsize=16 if share else 12, fontweight="bold" if share else "normal", color=INK,
                 pad=14 if share else 6)
    note = ("Ceiling: the engine's birth and death rules from each world's day-0 people, every adult paired, never hungry; the same "
            "for every model, so the gaps between models are as in the other charts."
            if share else f"Each marker is one run of the model against one run of {base}.")
    if not share:
        fig.text(0.01, 0.01, "Fallowmere and the Scattering: every person plays the model. Wealdmarch: only the heads (Haiku 5.5: the "
                 "all-Haiku run). No noise interval (run-to-run noise measured only on Haiku 5.5 and Sonnet 5.5).\n" + note, fontsize=8, color=MUTED, wrap=True)
    fig.tight_layout(rect=(0, 0 if share else 0.07, 1, 1))
    path = os.path.join(HERE, out)
    fig.savefig(path, dpi=200)
    print(path, {r[0]: (f"{100 * math.exp(r[1]):.1f}%" if share else pct(r[1])) for r in rows})


def main():
    draw("Opus 5.5", "pooled_bar.png")
    draw("Sonnet 5.5", "pooled_bar_sonnet55.png")
    draw("Haiku 5.5", "pooled_bar_haiku55.png")
    draw("ceiling", "pooled_bar_ceiling.png")


if __name__ == "__main__":
    main()
