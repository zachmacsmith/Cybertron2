"""Narrowdale's Fable-heads against Opus-heads pair (W-224; Zach, 13 Dec: "a pair of fable heads against opus heads for 100 days on
the current engine with no calibration changes on the same bicultural setup"): run 9 (Ashfolk Fable heads, Reedfolk Opus heads) and
run 10 (swapped), each head Fable 5.2 or Opus 5.5 and everyone else Haiku 5.5. References: runs 7 and 8 (Opus heads against Haiku,
the same engine and setup) and run 3 (all Haiku, an earlier engine, to day 45). Asked 14 Dec: "Show me the relevant charts".

    python3 docs/review/40_bicultural/fable_pair.py [/home/user/mono1]

Writes narrowdale_fable_pair.png (alive), _food.png (food held, and per person), _life.png (births and deaths), and .json.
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
import heads_pair as H  # noqa: E402  (sets marchwater_charts to Narrowdale)
import marchwater_charts as M  # noqa: E402

ROOT = sys.argv[1] if len(sys.argv) > 1 else "/home/user/mono1"
PAIR = {"narrowdale_9_ash-heads-fable52_reed-heads-opus55": ("run 9", {"Ashfolk": "Fable heads", "Reedfolk": "Opus heads"}),
        "narrowdale_10_ash-heads-opus55_reed-heads-fable52": ("run 10", {"Ashfolk": "Opus heads", "Reedfolk": "Fable heads"})}
REF = {"narrowdale_7_ash-heads-opus55_reed-haiku55": ("run 7", {"Ashfolk": "Opus heads", "Reedfolk": "Haiku"}),
       "narrowdale_8_ash-haiku55_reed-heads-opus55": ("run 8", {"Ashfolk": "Haiku", "Reedfolk": "Opus heads"}),
       "narrowdale_3_ash-haiku55_reed-haiku55": ("run 3", {"Ashfolk": "All Haiku", "Reedfolk": "All Haiku"})}
COL = {"Fable heads": "#b5338a", "Opus heads": "#7b61c9", "Haiku": "#eb6834", "All Haiku": "#9a9a9a"}
OPP = {"Fable heads": "vs Opus heads", "Opus heads": "", "Haiku": "vs Opus heads", "All Haiku": "both peoples"}


def style(ax, xmax, legend_loc):
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.grid(axis="y", color="#e6e6e6", lw=0.8)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(labelsize=7.5, colors="#555")
    ax.set_xlim(0, xmax)
    ax.set_ylim(bottom=0)
    ax.legend(fontsize=7, frameon=False, loc=legend_loc)


def label(run, setup, ref):
    short = (REF if ref else PAIR)[run][0]
    if setup == "Opus heads":
        return f"Opus heads vs {'Haiku' if ref else 'Fable heads'} ({short})"
    return f"{setup} {OPP[setup]} ({short})".replace("  ", " ")


def main():
    data = {}
    for run in list(PAIR) + list(REF):
        path = os.path.join(ROOT, run)
        if os.path.exists(os.path.join(path, "run.db")):
            data[run], _ = M.series(path)
    last = max(data[r]["Ashfolk"]["day"][-1] for r in PAIR)
    end = min(data[r]["Ashfolk"]["day"][-1] for r in PAIR)
    xmax = last + 8
    rows = {}
    for run, s in data.items():
        short, setups = (PAIR.get(run) or REF[run])
        rows[short] = {p: {"setup": setups[p], f"pd0_{end}": sum(a for d, a in zip(s[p]["day"], s[p]["alive"]) if d <= end),
                           "alive": dict(zip(s[p]["day"], s[p]["alive"])).get(end), "last_day": s[p]["day"][-1]} for p in M.PEOPLES}
    json.dump({"common_last_day": end, "runs": rows}, open(os.path.join(HERE, "narrowdale_fable_pair.json"), "w"), indent=1)
    for short, r in rows.items():
        print(short, {p: (q["setup"], q[f"pd0_{end}"], q["alive"]) for p, q in r.items()})

    # alive each dawn
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), sharey=True)
    for ax, p in zip(axes, M.PEOPLES):
        for run, s in data.items():
            ref = run in REF
            setup = (REF if ref else PAIR)[run][1][p]
            ax.plot(s[p]["day"], s[p]["alive"], color=COL[setup], lw=1.2 if ref else 2.4, ls=":" if ref else "-",
                    label=label(run, setup, ref))
            if not ref:
                ax.annotate(f"{s[p]['alive'][-1]}", (s[p]["day"][-1], s[p]["alive"][-1]), xytext=(4, 0),
                            textcoords="offset points", fontsize=8, color="#333", va="center")
        ax.set_title(f"{p}: alive each dawn", fontsize=10)
        ax.set_xlabel("day", fontsize=8)
        style(ax, max(xmax, 62), "lower left")
    fig.suptitle("Narrowdale: Fable heads against Opus heads, swapped (runs 9, 10; solid; every other seat Haiku 5.5). Dotted: Opus "
                 "heads against Haiku (runs 7, 8) and all Haiku (run 3, earlier engine)", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "narrowdale_fable_pair.png"), dpi=130)

    # food held, and per person
    fig, axes = plt.subplots(2, 2, figsize=(13, 7.5), sharex=True)
    for col, p in enumerate(M.PEOPLES):
        for row, key in enumerate(("food", "per")):
            ax = axes[row][col]
            for run in PAIR:
                s, setup = data[run][p], PAIR[run][1][p]
                y = s["food"] if key == "food" else [f / a if a else None for f, a in zip(s["food"], s["alive"])]
                ax.plot(s["day"], y, color=COL[setup], lw=2.2, label=label(run, setup, False))
                v = next((v for v in reversed(y) if v is not None), None)
                if v is not None:
                    xl = max(d for d, w in zip(s["day"], y) if w is not None)
                    ax.annotate(f"{v:.0f}", (xl, v), xytext=(4, 0), textcoords="offset points", fontsize=8, color="#333",
                                va="center")
            ax.set_title(f"{p}: " + ("food held at dawn (person-day rations)" if key == "food" else "food held per person alive"),
                         fontsize=10)
            if row == 1:
                ax.set_xlabel("day", fontsize=8)
            style(ax, xmax, "upper left")
            ax.yaxis.set_major_locator(MaxNLocator())
            ax.set_ylim(0, ax.get_ylim()[1] * 1.3)   # room for the legend above the lines
    fig.suptitle("Narrowdale, Fable heads against Opus heads, swapped (runs 9 and 10): food over time", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "narrowdale_fable_pair_food.png"), dpi=130)

    # births and deaths
    fig, axes = plt.subplots(2, 2, figsize=(13, 7.5), sharex=True, sharey="row")
    for run in PAIR:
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
    fig.suptitle("Narrowdale, Fable heads against Opus heads, swapped (runs 9 and 10): births and deaths over time", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "narrowdale_fable_pair_life.png"), dpi=130)


if __name__ == "__main__":
    main()
