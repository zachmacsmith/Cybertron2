import numpy as np
import math
"""The monocultural and bicultural runs side by side, one 2x2 a measure (Zach, 23 Dec: "Make a population chart 2x2 of fallowmere and
scattering labelled as monocultural and then ash folk and reed folk labelled as bicultural. Try this with the other chart types
including: person days lived percentage difference from whichever you think is most appropriate (the same for all) and also the
cumulative line one showing it diverge").

Top row, monocultural: Fallowmere and the Scattering, every person one model (ext100.json, to day 98). Bottom row, bicultural:
Wealdmarch runs 10 to 13 by people, only the heads play the named model and everyone else Haiku 5.5 (wealdmarch_runs/<run>.csv
through weald56_paused.read; run weald56_paused.py first), with the all-Haiku run 6 for Haiku 5.5; each run to the day it has
reached. A people is compared only with the same people.

Three charts:
- mono_bi_population.png: people alive at dawn;
- mono_bi_pdays.png: person-days lived, running total (the lines diverging);
- mono_bi_vs_opus55.png: person-days above Opus 5.5 (bicultural: Opus 5.5 heads), as a percentage of Opus 5.5's running total.
  Opus 5.5 is the baseline because it showed the fewest distortions of the five tried (baselines.py: it never dies out, is about
  the field's size, and the lines barely move together); each line runs to the last day both it and the baseline have.

    python3 docs/review/39_monoculture/mono_bi_2x2.py [--ceiling]   (--ceiling: also the charts against ceiling.json, square-root scale preferred)
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "40_bicultural"))
import weald56_paused as W  # noqa: E402

MODELS = ("Opus 5.6", "Sonnet 5.6", "Opus 5.5", "Sonnet 5.5", "Haiku 5.5")
COL = {"Opus 5.6": "#0d6e4c", "Sonnet 5.6": "#8a2f0c", "Opus 5.5": "#1baf7a", "Sonnet 5.5": "#eb6834", "Haiku 5.5": "#3a6fb0"}
KEY = {"Opus 5.6": "opus56", "Sonnet 5.6": "sonnet56", "Opus 5.5": "opus55", "Sonnet 5.5": "sonnet55", "Haiku 5.5": "haiku55"}
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
BASE = "Opus 5.5"


def series():
    """{panel: {model: {day: (alive, running person-days)}}}"""
    out = {}
    E = json.load(open(os.path.join(HERE, "ext100.json")))
    for world, pre in (("Fallowmere", "m1b"), ("the Scattering", "m5")):
        out[world] = {}
        for m in MODELS:
            e = E[f"{pre}_{KEY[m]}"]
            alive = dict(zip(e["day"], e["alive"]))
            tot, s = 0, {}
            for d in range(99):
                tot += alive.get(d, 0)
                s[d] = (alive.get(d, 0), tot)
            out[world][m] = s
    for p in ("Ashfolk", "Reedfolk"):
        out[p] = {}
        for run, (_, _, heads) in W.RUNS.items():
            d = W.read(run)[p]
            out[p][heads[p]] = {x: (v["alive"], v["pdays"]) for x, v in d.items()}
        d = W.read(W.REF)[p]
        last = max(max(s) for s in out[p].values())
        out[p]["Haiku 5.5"] = {x: (v["alive"], v["pdays"]) for x, v in d.items() if x <= last}
    return out


def style(ax, title, row, col):
    ax.set_title(title, loc="left", fontsize=10.5, color=INK)
    ax.grid(color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=8.5)
    if row == 1:
        ax.set_xlabel("day", fontsize=9, color=MUTED)


def _nice(x):
    for e in range(0, 6):
        for m in (1, 1.5, 2, 2.5, 3, 4, 5, 6, 7, 8):
            if m * 10 ** e >= x:
                return m * 10 ** e
    return x


def _ticks(T):
    step = next(m * 10 ** e for e in range(0, 6) for m in (1, 2, 5) if m * 10 ** e >= T / 5)
    return [i * step for i in range(int(T // step) + 1)]


def draw(S, kind, out, ylabel, suptitle, ceiling=None, log=False, scale=None):
    fig, axes = plt.subplots(2, 2, figsize=(14, 9.6))
    panels = (("Fallowmere", "Monocultural: Fallowmere"), ("the Scattering", "Monocultural: the Scattering"),
              ("Ashfolk", "Bicultural (Wealdmarch): the Ashfolk"), ("Reedfolk", "Bicultural (Wealdmarch): the Reedfolk"))
    for i, (key, title) in enumerate(panels):
        r, c = divmod(i, 2)
        ax = axes[r][c]
        runs = S[key]
        base = runs[BASE]
        last = 0
        for m in MODELS:
            if kind == "vs" and m == BASE:
                continue
            s = runs[m]
            if kind == "vs":
                xs = [x for x in sorted(s) if x in base and x >= 3]
                ys = [100 * (s[x][1] - base[x][1]) / base[x][1] for x in xs]
            else:
                xs = sorted(s)
                ys = [s[x][0 if kind == "alive" else 1] for x in xs]
            if not xs:
                continue
            last = max(last, xs[-1])
            null = r == 1 and m == "Haiku 5.5"
            ax.plot(xs, ys, color=COL[m], lw=1.8 if null else 2.4, ls=":" if null else "-")
            ax.plot(xs[-1], ys[-1], "o", color=COL[m], ms=4)
            lab = f"{ys[-1]:+.0f}%" if kind == "vs" else f"{ys[-1]:.0f}"
            ax.annotate(lab, (xs[-1], ys[-1]), xytext=(4, 0), textcoords="offset points", va="center", fontsize=8, color=INK)
            print(f"{out} {key} {m}: {lab} at day {xs[-1]}")
        if kind == "vs":
            ax.axhline(0, color=COL[BASE], lw=1.6)
        if ceiling:                                         # the demographic ceiling (ceiling.py): unavoidable deaths only, no food limit, best pairing
            c = ceiling[key][kind]
            xs = list(range(len(c["median"])))
            ax.fill_between(xs, c["lo"], c["hi"], color="#bbbbbb", alpha=0.45, lw=0, zorder=0)
            ax.plot(xs, c["median"], color="#555555", lw=1.6, ls="--", zorder=1)
            f = ceiling[key]["floor"][kind]
            ax.plot(range(len(f)), f, color="#555555", lw=1.4, ls=(0, (1, 2)), zorder=1)
            ax.annotate(f"{c['median'][-1]:.0f}", (xs[-1], c["median"][-1]), xytext=(4, 0), textcoords="offset points",
                        va="center", fontsize=8, color=MUTED)
        if scale == "symlog" and math.log10(max(ceiling[key][kind]["hi"]) / float(_nice(1.15 * max(max(v[0 if kind == "alive" else 1]
                                    for v in runs[m].values()) for m in MODELS)))) < 0.15:
            ax.set_ylim(0, None)                            # the ceiling barely above the runs: plain linear
        elif scale == "symlog":                               # linear up to just above the runs' own top, log above (a presentation choice)
            top = max(max(v[0 if kind == "alive" else 1] for v in runs[m].values()) for m in MODELS)
            T = float(_nice(top * 1.15))
            span = math.log10(max(ceiling[key][kind]["hi"]) / T)
            ax.set_yscale("symlog", linthresh=T, linscale=2.2 * span)
            ax.axhline(T, color=MUTED, lw=0.8, ls=(0, (4, 3)), zorder=0)
            ax.annotate("linear below, log above", (2, T), xytext=(0, 3), textcoords="offset points", fontsize=7.5, color=MUTED)
            lin = [x for x in _ticks(T) if x < T]
            logt = [v for v in (50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000) if 1.8 * T < v < max(ceiling[key][kind]["hi"]) * 1.1]
            ax.set_yticks(lin + [T] + logt)
            ax.set_yticklabels([f"{v:,.0f}" for v in lin + [T] + logt])
            ax.yaxis.set_minor_locator(matplotlib.ticker.NullLocator())
            ax.set_ylim(0, None)
        if scale == "sqrt":                                 # square-root scale (a presentation choice)
            ax.set_yscale("function", functions=(lambda v: np.sqrt(np.clip(v, 0, None)), lambda v: np.square(v)))
            hi = max(ceiling[key][kind]["hi"])
            t = [v for v in (0, 5, 10, 20, 50, 100, 200, 400, 700) if v <= hi * 1.05] if kind == "alive" else \
                [v for v in (0, 500, 1000, 2500, 5000, 10000, 20000) if v <= hi * 1.05]
            ax.set_yticks(t); ax.set_yticklabels([f"{v:,}" for v in t])
            ax.set_ylim(0, None)
        if log:
            ax.set_yscale("log")
            ax.set_ylim(1 if kind == "alive" else 10, None)
        ax.set_xlim(0, max(last, 98) + 8)
        style(ax, title, r, c)
        if c == 0:
            ax.set_ylabel(ylabel, fontsize=9, color=MUTED)
    handles = [Line2D([], [], color=COL[m], lw=2.4, label=m) for m in MODELS if not (kind == "vs" and m == BASE)]
    if kind == "vs":
        handles.append(Line2D([], [], color=COL[BASE], lw=1.6, label=f"{BASE} (the zero line)"))
    handles.append(Line2D([], [], color=COL["Haiku 5.5"], lw=1.8, ls=":", label="bicultural Haiku 5.5: the all-Haiku run 6"))
    if ceiling:
        handles.append(Line2D([], [], color="#555555", lw=1.6, ls="--", label="ceiling: unavoidable deaths only, never hungry, best pairing (median, 95% band)"))
        handles.append(Line2D([], [], color="#555555", lw=1.4, ls=(0, (1, 2)), label="no-children line: founders, no births, old-age deaths only"))
    fig.legend(handles=handles, loc="upper center", ncol=min(len(handles), 4), frameon=False, fontsize=9, bbox_to_anchor=(0.5, 0.955))
    fig.suptitle(suptitle, x=0.01, ha="left", fontsize=12, color=INK)
    fig.text(0.01, 0.01, "Monocultural: every person plays the named model. Bicultural: only each household's head plays it, everyone "
             "else Haiku 5.5. Ceiling and no-children line: ceiling.py, from each world's day-0 people and the engine's rules.\n"
             + ("Log scale: a people at 0 is drawn on the bottom edge." if log else ""),
             fontsize=8.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.93))
    path = os.path.join(HERE, out)
    fig.savefig(path, dpi=150)
    print(path)


def main():
    S = series()
    draw(S, "alive", "mono_bi_population.png", "people alive at dawn", "People alive over time, monocultural and bicultural runs")
    draw(S, "pdays", "mono_bi_pdays.png", "person-days lived, running total",
         "Person-days lived, running total, monocultural and bicultural runs")
    cpath = os.path.join(HERE, "ceiling.json")
    if "--ceiling" in sys.argv and os.path.exists(cpath):     # only on request (Zach, 23 Dec: the ceiling shown rarely, as a comparison)
        C = json.load(open(cpath))
        for sc in ("symlog", "sqrt"):
            draw(S, "alive", f"mono_bi_population_ceiling_{sc}.png", "people alive at dawn" + (" (square-root scale)" if sc == "sqrt" else ""),
                 "People alive against the demographic ceiling of each starting population", ceiling=C, scale=sc)
            draw(S, "pdays", f"mono_bi_pdays_ceiling_{sc}.png", "person-days, running total" + (" (square-root scale)" if sc == "sqrt" else ""),
                 "Person-days lived against the demographic ceiling of each starting population", ceiling=C, scale=sc)
        for log in (False, True):
            tag = "_log" if log else ""
            draw(S, "alive", f"mono_bi_population_ceiling{tag}.png", "people alive at dawn" + (" (log scale)" if log else ""),
                 "People alive against the demographic ceiling of each starting population", ceiling=C, log=log)
            draw(S, "pdays", f"mono_bi_pdays_ceiling{tag}.png", "person-days, running total" + (" (log scale)" if log else ""),
                 "Person-days lived against the demographic ceiling of each starting population", ceiling=C, log=log)
    draw(S, "vs", "mono_bi_vs_opus55.png", "person-days above Opus 5.5, %",
         "Person-days lived above Opus 5.5 (bicultural: above the same people under Opus 5.5 heads), running")


if __name__ == "__main__":
    main()
