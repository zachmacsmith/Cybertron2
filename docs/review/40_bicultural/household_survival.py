"""Narrowdale: members alive by household, in every run long enough to read (runs 1, 2, 3, 7, 8, 9, 10), drawn two ways (Zach, 13 Dec:
"do one showing different models for the same household, which shows how well they each fare in the different roles, while all
households in one run show how hard each of the households is"):

- narrowdale_survival_by_run.png: one panel a run, a line a household: how hard each household is;
- narrowdale_survival_by_household.png: one panel a household, a line a run, coloured by what plays that household: how each model
  fares in each role.

Members alive: the household's members that dawn (institution membership; a child is in its mother's household; someone who moves
house on partnering counts in the new one). Runs 1 to 3 ran on the earlier engine (before the plough fix, D5-24) and to day 45; they
are dashed. The series are cached in narrowdale_household_survival.json; pass --fresh to read the runs again.

    python3 docs/review/40_bicultural/household_survival.py [/home/user/mono1] [--fresh]
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
args = [a for a in sys.argv[1:] if not a.startswith("--")]
ROOT = args[0] if args else "/home/user/mono1"
FRESH = "--fresh" in sys.argv
sys.argv = sys.argv[:1]                      # household_food and links read argv at import
import household_food as H  # noqa: E402
import links as L  # noqa: E402

ASH, REED = L.PEOPLES["Ashfolk"], L.PEOPLES["Reedfolk"]
RUNS = {   # short: (folder, what plays the Ashfolk, what plays the Reedfolk, earlier engine)
    "run 1": ("narrowdale_1_ash-haiku55_reed-opus55", "Haiku", "Opus", True),
    "run 2": ("narrowdale_2_ash-opus55_reed-haiku55", "Opus", "Haiku", True),
    "run 3": ("narrowdale_3_ash-haiku55_reed-haiku55", "Haiku", "Haiku", True),
    "run 7": ("narrowdale_7_ash-heads-opus55_reed-haiku55", "Opus heads", "Haiku", False),
    "run 8": ("narrowdale_8_ash-haiku55_reed-heads-opus55", "Haiku", "Opus heads", False),
    "run 9": ("narrowdale_9_ash-heads-fable52_reed-heads-opus55", "Fable heads", "Opus heads", False),
    "run 10": ("narrowdale_10_ash-heads-opus55_reed-heads-fable52", "Opus heads", "Fable heads", False),
}
SETUP_COL = {"Haiku": "#eb6834", "Opus": "#2a1d66", "Opus heads": "#8a74d6", "Fable heads": "#b5338a"}
HH_COL = {"Smith": "#c62828", "Hayward": "#c9a227", "Miller": "#8a5a2b", "Forester": "#2e7d32", "Fisher": "#2a78d6",
          "Farmer": "#7b61c9"}
PLACE = {"Smith": "Highcairn", "Forester": "Highcairn", "Hayward": "Upper Reach", "Fisher": "Upper Reach", "Miller": "Millbridge",
         "Farmer": "Millbridge"}


def setup_of(run, h):
    _, ash, reed, _ = RUNS[run]
    return ash if h in ASH else reed


def load():
    cache = os.path.join(HERE, "narrowdale_household_survival.json")
    data = {} if FRESH or not os.path.exists(cache) else json.load(open(cache))
    for run, (folder, *_rest) in RUNS.items():
        path = os.path.join(ROOT, folder)
        last = json.loads(open(os.path.join(path, "days.jsonl")).readlines()[-1])["day"]
        if run in data and data[run]["Smith"]["day"][-1] >= last:
            continue
        data[run] = {h: {k: v for k, v in s.items() if k in ("day", "alive")} for h, s in H.by_household(path).items()}
        json.dump(data, open(cache, "w"))
    return data


def style(ax, xmax, ymax):
    ax.yaxis.set_major_locator(MaxNLocator(integer=True, nbins=5))
    ax.grid(axis="y", color="#e6e6e6", lw=0.8)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(labelsize=7.5, colors="#555")
    ax.set_xlim(0, xmax)
    ax.set_ylim(0, ymax)


def by_run(data, xmax, ymax):
    runs = list(RUNS)
    fig, axes = plt.subplots(2, 4, figsize=(16, 7.6), sharex=True, sharey=True)
    for ax, run in zip(axes.flat, runs):
        for h in ASH + REED:
            s = data[run][h]
            ax.plot(s["day"], s["alive"], color=HH_COL[h], lw=1.9, ls="-" if h in ASH else (0, (5, 2)))
        _, ash, reed, old = RUNS[run]
        ax.set_title(f"{run}: Ashfolk {ash}, Reedfolk {reed}" + (" (earlier engine)" if old else ""), fontsize=9, loc="left")
        style(ax, xmax, ymax)
    leg = axes.flat[-1]
    leg.axis("off")
    handles = [Line2D([0], [0], color=HH_COL[h], lw=2, ls="-" if h in ASH else (0, (5, 2))) for h in ASH + REED]
    leg.legend(handles, [f"{h}s ({'Ash' if h in ASH else 'Reed'}, {PLACE[h]})" for h in ASH + REED], loc="center", frameon=False,
               fontsize=9, title="household (solid Ashfolk, dashed Reedfolk)", title_fontsize=9)
    for ax in axes[1]:
        ax.set_xlabel("day", fontsize=8)
    for ax in axes[:, 0]:
        ax.set_ylabel("members alive", fontsize=8)
    fig.suptitle("Narrowdale: members alive by household, each run (how hard each household is)", fontsize=10.5)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "narrowdale_survival_by_run.png"), dpi=130)


def by_household(data, xmax, ymax):
    fig, axes = plt.subplots(2, 3, figsize=(16, 8.4), sharex=True, sharey=True)
    for col, h in enumerate(ASH):
        for row, hh in enumerate((h, REED[col])):
            ax = axes[row][col]
            ends = []
            for run, (_, _, _, old) in RUNS.items():
                s, su = data[run][hh], setup_of(run, hh)
                ax.plot(s["day"], s["alive"], color=SETUP_COL[su], lw=2.1, ls=(0, (4, 2)) if old else "-", alpha=0.95)
                ends.append((s["day"][-1], s["alive"][-1], run.replace("run ", "r")))
            used = {}
            for x, y, lab in ends:                                       # run names at the line ends, stacked where they meet
                k = (round(x / 4), y)
                ax.annotate(lab, (x, y), xytext=(3, 7 * used.get(k, 0)), textcoords="offset points", fontsize=7, color="#333",
                            va="center")
                used[k] = used.get(k, 0) + 1
            ax.set_title(f"the {hh}s ({'Ashfolk' if hh in ASH else 'Reedfolk'}, {PLACE[hh]})", fontsize=10, loc="left")
            style(ax, xmax, ymax)
    handles = [Line2D([0], [0], color=c, lw=2.2) for c in SETUP_COL.values()]
    handles += [Line2D([0], [0], color="#777", lw=2, ls=(0, (4, 2)))]
    fig.legend(handles, [f"played by: {k}" for k in SETUP_COL] + ["dashed: runs 1 to 3, earlier engine, to day 45"], loc="lower center",
               ncol=5, frameon=False, fontsize=8.5)
    for ax in axes[1]:
        ax.set_xlabel("day", fontsize=8)
    for ax in axes[:, 0]:
        ax.set_ylabel("members alive", fontsize=8)
    fig.suptitle("Narrowdale: each household under each model (how each fares in each role). Heads: the household's head is that "
                 "model, the rest Haiku 5.5; run number at each line's end", fontsize=10.5)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(os.path.join(HERE, "narrowdale_survival_by_household.png"), dpi=130)


def main():
    data = load()
    xmax = max(data[r]["Smith"]["day"][-1] for r in RUNS) + 8
    ymax = max(max(data[r][h]["alive"]) for r in RUNS for h in ASH + REED) + 1
    by_run(data, xmax, ymax)
    by_household(data, xmax, ymax)
    for run in RUNS:
        print(run, {h: (data[run][h]["alive"][-1], next((d for d, a in zip(data[run][h]["day"], data[run][h]["alive"]) if a == 0
                                                          and d > 0), None)) for h in ASH + REED})


if __name__ == "__main__":
    main()
