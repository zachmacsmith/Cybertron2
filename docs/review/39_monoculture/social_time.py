"""People alive and food held over the 100 days, for a LinkedIn / X post beside the person-days bar charts (Zach, 24 Dec: "make
versions that match the charts for posting that is (a) all the population over time charts and (b) all the food over time charts";
"Split the 2 families as world 2a and world 2b. Format these so they work to be viewed alongside the other ones"). The frame, mark,
colours and world names are social_pooled.py's. 2x2: World 1, World 2a, World 2b, World 3.

Every value is taken at a dawn, plotted at that dawn's day counted from 0 (so day 100 is the dawn after the 100th night):
- World 1 and 3 (ext100.json, ext100_day99.json): alive after night d at d + 1, the last night from the day-99 events; food at
  dawn d at d (to dawn 98, the last dawn cached).
- World 2 (40_bicultural/wealdmarch_runs/<run>.csv through weald56_paused.read): alive and food of each people at dawn d (to
  dawn 99). A model's 2a (the Ashfolk) and 2b (the Reedfolk) come from the two runs where its heads led that people; Haiku 5.5
  is the all-Haiku run 6.
Food is every store's and hand's food in meals (one meal feeds one person one night), as in ext100_charts and haiku_controls.

    python3 docs/review/39_monoculture/social_time.py      (writes social_population.png and social_food.png)
"""
import json

import numpy as np
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

import pooled_bar as P  # noqa: E402
import social_pooled as S  # noqa: E402
import mono_bi_2x2 as MB  # noqa: E402  (imports weald56_paused as MB.W)

HERE = S.HERE
INK, MUTED, GRID, W_IN, H_IN = S.INK, S.MUTED, S.GRID, S.W_IN, S.H_IN
ORDER = ("Opus 5.6", "Opus 5.5", "Sonnet 5.6", "Sonnet 5.5", "Haiku 5.5")     # the pooled chart's order
EXTRA = ("Opus 5",)                                                             # World 1 only
COLS = dict(P.COL, **{"Opus 5": "#7a9a3a"})                                     # scattering_ceiling.COL's
PANELS = (("m5", "World 1 (16 people)"), ("Ashfolk", "World 2a* (32 people)"), ("Reedfolk", "World 2b* (32 people)"),
          ("m1b", "World 3 (12 people)"))


def series():
    """{panel: {model: (alive {day: n}, food {day: meals})}}"""
    E = json.load(open(os.path.join(HERE, "ext100.json")))
    X = json.load(open(os.path.join(HERE, "ext100_day99.json")))
    out = {}
    for pre in ("m5", "m1b"):
        out[pre] = {}
        for m in ORDER:
            r = f"{pre}_{MB.KEY[m]}"
            e = E[r]
            alive = {d + 1: a for d, a in zip(e["day"], e["alive"])}
            alive[0] = 16 if pre == "m5" else 12
            if r in X and X[r]["last_day"] == 98 and alive.get(99, 0) > 0:
                alive[100] = X[r]["alive99"]
            out[pre][m] = (alive, dict(zip(e["day"], e["food"])))
    o5 = json.load(open(os.path.join(HERE, "ext_opus5.json")))           # World 1 only, run 24 Dec (Zach, 24 Dec: "also the population
    alive = {d + 1: a for d, a in zip(o5["day"], o5["alive"])}             # and food over time charts for world 1 ... with opus 5")
    alive[0] = 16
    out["m5"]["Opus 5"] = (alive, dict(zip(o5["day"], o5["food"])))
    W = MB.W
    for p in ("Ashfolk", "Reedfolk"):
        out[p] = {}
        for run, (_, _, heads) in W.RUNS.items():
            d = W.read(run)[p]
            out[p][heads[p]] = ({x: v["alive"] for x, v in d.items()}, {x: v["food"] for x, v in d.items()})
        d = W.read(W.REF)[p]
        out[p]["Haiku 5.5"] = ({x: v["alive"] for x, v in d.items()}, {x: v["food"] for x, v in d.items()})
    for p in out:                                         # stop each line where its people died out
        for m, (alive, food) in out[p].items():
            gone = min((x for x, a in alive.items() if a == 0), default=None)
            if gone is not None:
                out[p][m] = ({x: a for x, a in alive.items() if x <= gone}, {x: f for x, f in food.items() if x <= gone}, gone)
            else:
                out[p][m] = (alive, food, None)
    return out


def spread(ys, gap):
    """end labels moved apart by at least gap, keeping their order"""
    idx = sorted(range(len(ys)), key=lambda i: ys[i])
    pos = [ys[i] for i in idx]
    for _ in range(50):
        moved = False
        for k in range(1, len(pos)):
            if pos[k] - pos[k - 1] < gap:
                mid = (pos[k] + pos[k - 1]) / 2
                pos[k - 1], pos[k] = mid - gap / 2, mid + gap / 2
                moved = True
        if not moved:
            break
    lo = min(ys)
    if pos[0] < lo and lo >= 0:                          # never below the lowest real end
        sh = lo - pos[0]
        pos = [p + sh for p in pos]
    out = [0] * len(ys)
    for k, i in enumerate(idx):
        out[i] = pos[k]
    return out


def chart(key, title, lead, out, fmt, log=None, sqrt=None):
    """log: (floor, top) for a log scale shared by every panel; values under floor drawn at floor"""
    D = series()
    fig = plt.figure(figsize=(W_IN, H_IN))
    S.logo(fig, 0.45, H_IN - 0.62, 0.17)
    fig.text(0.45 + 0.17 * 2 + 0.16, H_IN - 0.52, "Society Eval v0.1", transform=fig.dpi_scale_trans, fontsize=15, fontweight="bold",
             color=INK, va="center")
    fig.text(0.45 / W_IN, 1 - 0.88 / H_IN, title, fontsize=19.5, fontweight="bold", color=INK, va="top", linespacing=1.15)
    fig.text(0.45 / W_IN, 1 - 1.4 / H_IN, lead, fontsize=10.5, color=MUTED, va="top", linespacing=1.35)
    hs = [Line2D([], [], color=COLS[m], lw=2.6) for m in ORDER + EXTRA]
    fig.legend(hs, list(ORDER) + ["Opus 5 (World 1)"], loc="upper left", bbox_to_anchor=(0.36 / W_IN, 1 - 2.08 / H_IN), ncol=6,
               frameon=False, fontsize=9.5, handlelength=1.3, columnspacing=0.9, handletextpad=0.4, labelcolor=INK)
    ms = [Line2D([], [], color=MUTED, marker="o", ls="", ms=5), Line2D([], [], color=MUTED, marker="x", ls="", ms=6, mew=1.8)]
    fig.legend(ms, ["alive at day 100", "died out"], loc="upper left", bbox_to_anchor=(0.36 / W_IN, 1 - 2.36 / H_IN), ncol=2,
               frameon=False, fontsize=10, handlelength=1.0, columnspacing=1.4, handletextpad=0.4, labelcolor=MUTED)
    aw, gh, bot, vgap = 2.25, 2.0, 1.3, 0.6           # inches: axes width and height, bottom row's base, gap between rows
    for k, (p, name) in enumerate(PANELS):
        r, c = divmod(k, 2)
        ax = fig.add_axes(((0.85 + c * (aw + 1.1)) / W_IN, (bot + (1 - r) * (gh + vgap)) / H_IN, aw / W_IN, gh / H_IN))
        ax.set_title(name, loc="left", fontsize=12, fontweight="bold", color=INK, pad=6)
        ends = []
        for m in [x for x in reversed(ORDER + EXTRA) if x in D[p]]:
            s = D[p][m]
            pts = sorted(s[0 if key == "alive" else 1].items())
            xs, ys = [x for x, _ in pts], [y for _, y in pts]
            if log:
                ys = [max(y, log[0]) for y in ys]
            ax.plot(xs, ys, color=COLS[m], lw=1.9, solid_joinstyle="round", zorder=3)
            if s[2] is not None:
                ax.plot(xs[-1], ys[-1], marker="x", color=COLS[m], ms=6.5, mew=2, zorder=4, clip_on=False)
            else:
                ax.plot(xs[-1], ys[-1], marker="o", color=COLS[m], ms=4.5, zorder=4, clip_on=False)
                ends.append((m, xs[-1], ys[-1]))
        ax.set_xlim(0, 100)
        if sqrt:                                       # square-root scale shared by every panel, 0 to sqrt
            ax.set_yscale("function", functions=(lambda v: np.sqrt(np.maximum(v, 0)), lambda v: v ** 2))
            ax.set_ylim(0, sqrt)
            lab = [v ** 2 for v in spread([math.sqrt(e[2]) for e in ends], math.sqrt(sqrt) * 0.075)] if ends else []
        elif log:
            ax.set_yscale("log")
            ax.set_ylim(*log)
            lab = [10 ** v for v in spread([math.log10(e[2]) for e in ends], math.log10(log[1] / log[0]) * 0.075)] if ends else []
        else:
            ax.set_ylim(bottom=0)
            top = ax.get_ylim()[1]
            ax.set_ylim(0, top)
            lab = spread([e[2] for e in ends], top * 0.075) if ends else []
        if ends:
            for (m, x, y), ly in zip(ends, lab):
                ax.text(103, ly, fmt(y), va="center", ha="left", fontsize=9.5, color=COLS[m], fontweight="bold", clip_on=False)
        ax.set_xticks(range(0, 101, 25))
        if sqrt:
            ax.yaxis.set_major_locator(plt.FixedLocator([0, 100, 500, 1000, 2000, 4000]))
            ax.yaxis.set_minor_locator(plt.NullLocator())
        elif log:
            ax.yaxis.set_major_locator(plt.FixedLocator([10, 100, 1000]))
            ax.yaxis.set_minor_locator(plt.NullLocator())
        else:
            ax.yaxis.set_major_locator(plt.MaxNLocator(5, integer=True, steps=[1, 2, 2.5, 5, 10]))
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}"))
        ax.grid(color=GRID, lw=0.6, zorder=0)
        ax.set_axisbelow(True)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        for sp in ("left", "bottom"):
            ax.spines[sp].set_color("#9a9a9a")
        ax.tick_params(colors=MUTED, labelsize=9.5, length=0)
        if r == 1:
            ax.set_xlabel("day", fontsize=10, color=MUTED, labelpad=3)
    fig.text(0.45 / W_IN, 0.22 / H_IN, ("One run each. Square-root scale." if sqrt else "One run each. Log scale." if log else "One run each. Each panel has its own scale.") + " * World 2 is one bicultural world of two peoples of 32, "
             "2a and 2b;\nthe model plays only the household heads (everyone else is Haiku 5.5). A model's 2a and 2b come from two runs\n"
             "with the peoples swapped; Haiku 5.5 is the all-Haiku run. See the write-up for more.",
             fontsize=8.6, color=MUTED, va="bottom", linespacing=1.4)
    fig.savefig(os.path.join(HERE, out), dpi=S.DPI)
    plt.close(fig)


def main():
    chart("alive", "People alive over 100 days", "AI models run simulated villages for 100 days. Each line is the number\nof people alive each morning.", "social_population.png", lambda v: f"{v:.0f}")
    chart("food", "Food held over 100 days", "AI models run simulated villages for 100 days. Each line is the food in every\nstore and hand each morning, in meals (one meal feeds one person for one night).", "social_food.png", lambda v: f"{v:,.0f}")
    chart("food", "Food held over 100 days", "AI models run simulated villages for 100 days. Each line is the food in every\nstore and hand each morning, in meals (one meal feeds one person for one night).\nOne log scale for all four panels; under 5 meals is drawn at 5.", "social_food_log.png", lambda v: f"{v:,.0f}",
          log=(5, 6000))
    chart("food", "Food held over 100 days", "AI models run simulated villages for 100 days. Each line is the food in every\nstore and hand each morning, in meals (one meal feeds one person for one night).\nOne square-root scale for all four panels.", "social_food_sqrt.png", lambda v: f"{v:,.0f}",
          sqrt=5000)


if __name__ == "__main__":
    main()
