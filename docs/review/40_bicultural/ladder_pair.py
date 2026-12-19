"""The ladder worlds' Fable-heads against Opus-heads pairs (W-227; Zach, 15 Dec: "do the paired runs now"; "Chart the population and
food using the normal bicultural charts"): for Wealdmarch or Fairwater, arm 4 (Ashfolk Fable heads, Reedfolk Opus heads) and arm 5
(swapped), each head Fable 5.2 or Opus 5.5 and everyone else Haiku 5.5, engine v0.2.1. The same three charts as fable_pair.py
(Narrowdale's runs 9 and 10): alive each dawn by people; food held at dawn and per person; births and deaths, running totals.
The peoples are read from each run's spec (its "peoples": the founding households of each).

    python3 docs/review/40_bicultural/ladder_pair.py [wealdmarch|fairwater] [/home/user/mono1]

Writes <world>_pair.png (alive), <world>_pair_food.png, <world>_pair_life.png, and <world>_pair.json.
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WORLD = sys.argv[1] if len(sys.argv) > 1 else "wealdmarch"
ROOT = sys.argv[2] if len(sys.argv) > 2 else "/home/user/mono1"
sys.argv = sys.argv[:1]
import heads_pair as H  # noqa: E402  (sets marchwater_charts to Narrowdale; the peoples are set again below)
import marchwater_charts as M  # noqa: E402

PAIR = {f"{WORLD}_4_ash-heads-fable52_reed-heads-opus55": ("arm 4", {"Ashfolk": "Fable heads", "Reedfolk": "Opus heads"}),
        f"{WORLD}_5_ash-heads-opus55_reed-heads-fable52": ("arm 5", {"Ashfolk": "Opus heads", "Reedfolk": "Fable heads"})}
COL = {"Fable heads": "#b5338a", "Opus heads": "#7b61c9"}
NAME = WORLD.capitalize()


def style(ax, xmax, legend_loc):
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.grid(axis="y", color="#e6e6e6", lw=0.8)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(labelsize=7.5, colors="#555")
    ax.set_xlim(0, xmax)
    ax.set_ylim(bottom=0)
    ax.legend(fontsize=7, frameon=False, loc=legend_loc)


def label(run, setup):
    other = "Opus heads" if setup == "Fable heads" else "Fable heads"
    return f"{setup} vs {other} ({PAIR[run][0]})"


def main():
    first = os.path.join(ROOT, next(iter(PAIR)))
    peoples = json.load(open(os.path.join(first, "run.json")))["spec"]["peoples"]
    M.PEOPLES = {p: list(peoples[p]) for p in ("Ashfolk", "Reedfolk")}
    data = {}
    for run in PAIR:
        path = os.path.join(ROOT, run)
        if os.path.exists(os.path.join(path, "run.db")):
            data[run], _ = M.series(path)
    last = max(data[r]["Ashfolk"]["day"][-1] for r in data)
    end = min(data[r]["Ashfolk"]["day"][-1] for r in data)
    xmax = last + max(2, last // 6)
    rows = {}
    for run, s in data.items():
        short, setups = PAIR[run]
        rows[short] = {p: {"setup": setups[p], f"pd0_{end}": sum(a for d, a in zip(s[p]["day"], s[p]["alive"]) if d <= end),
                           "alive": dict(zip(s[p]["day"], s[p]["alive"])).get(end), "food": dict(zip(s[p]["day"], s[p]["food"])).get(end),
                           "last_day": s[p]["day"][-1]} for p in M.PEOPLES}
    json.dump({"world": WORLD, "common_last_dawn": end, "runs": rows}, open(os.path.join(HERE, f"{WORLD}_pair.json"), "w"), indent=1)
    for short, r in rows.items():
        print(short, {p: (q["setup"], q["alive"], q["food"]) for p, q in r.items()})

    # alive each dawn
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), sharey=True)
    for ax, p in zip(axes, M.PEOPLES):
        for run, s in data.items():
            setup = PAIR[run][1][p]
            ax.plot(s[p]["day"], s[p]["alive"], color=COL[setup], lw=2.4, label=label(run, setup))
            ax.annotate(f"{s[p]['alive'][-1]}", (s[p]["day"][-1], s[p]["alive"][-1]), xytext=(4, 0),
                        textcoords="offset points", fontsize=8, color="#333", va="center")
        ax.set_title(f"{p}: alive each dawn", fontsize=10)
        ax.set_xlabel("day", fontsize=8)
        style(ax, xmax, "lower right")
    top = max(max(s[p]["alive"]) for s in data.values() for p in M.PEOPLES)
    axes[0].set_ylim(0, top * 1.08)
    fig.suptitle(f"{NAME}: Fable heads against Opus heads, swapped (arms 4, 5; every other seat Haiku 5.5; engine v0.2.1, v0.2.2 from day 31)",
                 fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, f"{WORLD}_pair.png"), dpi=130)

    # food held, and per person
    fig, axes = plt.subplots(2, 2, figsize=(13, 7.5), sharex=True)
    for col, p in enumerate(M.PEOPLES):
        for row, key in enumerate(("food", "per")):
            ax = axes[row][col]
            for run, d in data.items():
                s, setup = d[p], PAIR[run][1][p]
                y = s["food"] if key == "food" else [f / a if a else None for f, a in zip(s["food"], s["alive"])]
                ax.plot(s["day"], y, color=COL[setup], lw=2.2, label=label(run, setup))
                v = next((v for v in reversed(y) if v is not None), None)
                if v is not None:
                    xl = max(d_ for d_, w in zip(s["day"], y) if w is not None)
                    ax.annotate(f"{v:.0f}", (xl, v), xytext=(4, 0), textcoords="offset points", fontsize=8, color="#333",
                                va="center")
            ax.set_title(f"{p}: " + ("food held at dawn (person-day rations)" if key == "food" else "food held per person alive"),
                         fontsize=10)
            if row == 1:
                ax.set_xlabel("day", fontsize=8)
            style(ax, xmax, "upper right")
            ax.yaxis.set_major_locator(MaxNLocator())
            ax.set_ylim(0, ax.get_ylim()[1] * 1.3)
    fig.suptitle(f"{NAME}, Fable heads against Opus heads, swapped (arms 4 and 5): food over time", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, f"{WORLD}_pair_food.png"), dpi=130)

    # births and deaths
    fig, axes = plt.subplots(2, 2, figsize=(13, 7.5), sharex=True, sharey="row")
    for run in data:
        s = H.life_series(os.path.join(ROOT, run))
        for col, p in enumerate(M.PEOPLES):
            setup = PAIR[run][1][p]
            for row, (a, b, la, lb) in enumerate((("births", "conceived", "births", "conceptions"),
                                                  ("deaths", "hunger", "all deaths", "of hunger"))):
                ax = axes[row][col]
                x = range(len(s[p][a]))
                ax.plot(x, s[p][a], color=COL[setup], lw=2.2, label=f"{setup} ({PAIR[run][0]}): {la}")
                ax.plot(x, s[p][b], color=COL[setup], lw=1.2, ls=(0, (4, 2)), label=f"{setup} ({PAIR[run][0]}): {lb}")
                ax.annotate(f"{s[p][a][-1]}", (len(x) - 1, s[p][a][-1]), xytext=(4, 0), textcoords="offset points", fontsize=8,
                            color="#333", va="center")
                ax.set_title(f"{p}: " + ("births (solid) and conceptions (dashed), running total" if row == 0 else
                                         "deaths (solid) and deaths of hunger (dashed), running total"), fontsize=10)
    for row in axes:
        for ax in row:
            style(ax, xmax, "upper left")
    for ax in axes[1]:
        ax.set_xlabel("day", fontsize=8)
    fig.suptitle(f"{NAME}, Fable heads against Opus heads, swapped (arms 4 and 5): births and deaths over time", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, f"{WORLD}_pair_life.png"), dpi=130)


if __name__ == "__main__":
    main()
