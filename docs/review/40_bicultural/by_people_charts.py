"""A bicultural world's arms drawn by people (Zach, 12 Dec: "chart ashfolk both on the same chart and reedfolk both on the same
chart"): one column a people, its two arms as two lines coloured by the model that played it; people alive above, food held below.
Series from marchwater_charts.series (each day's dawn checkpoint).

    python3 docs/review/40_bicultural/by_people_charts.py [/home/user/mono1] [narrowdale]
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
import marchwater_charts as M  # noqa: E402

EXTRA = {"narrowdale": ["narrowdale_3_ash-haiku55_reed-haiku55"]}   # monoculture arms on the same seed, drawn dashed (W-221)


def main(root="/home/user/mono1", world="narrowdale"):
    M.ARMS, M.PEOPLES = M.WORLDS[world]
    data = {}
    for k, arm in enumerate(M.ARMS):
        run = os.path.join(root, arm)
        if os.path.exists(os.path.join(run, "run.db")):
            data[k + 1] = M.series(run)
    for k, arm in enumerate(EXTRA.get(world, [])):
        run = os.path.join(root, arm)
        if os.path.exists(os.path.join(run, "run.db")):
            data[len(M.ARMS) + k + 1] = M.series(run)
    fig, axes = plt.subplots(2, 2, figsize=(13, 8), sharex=True)
    last = max(s[p]["day"][-1] for s, _ in data.values() for p in M.PEOPLES if s[p]["day"])
    for col, p in enumerate(M.PEOPLES):
        for row, key in enumerate(("alive", "food")):
            ax = axes[row][col]
            ends = []
            for arm, (s, models) in data.items():
                c, lab = M.COLOUR[models[p]]
                mono = arm > len(M.ARMS)
                ax.plot(s[p]["day"], s[p][key], color=c, lw=2, ls="--" if mono else "-",
                        label=f"{lab} ({'all-' + lab.split()[0] + ' arm' if mono else f'arm {arm}'})")
                ends.append((s[p][key][-1], s[p]["day"][-1], lab))
            ends.sort()
            close = len(ends) > 1 and abs(ends[1][0] - ends[0][0]) < max(1.0, 0.06 * max(e[0] for e in ends))
            for i, (y, x, lab) in enumerate(ends):
                ax.annotate(f"{lab} {y:.0f}", (x, y), xytext=(4, (-7 * (len(ends) - 1) / 2 + 7 * i) if close else 0), textcoords="offset points",
                            fontsize=8, color="#333", va="center")
            ax.yaxis.set_major_locator(MaxNLocator(integer=True))
            ax.xaxis.set_major_locator(MaxNLocator(integer=True))
            ax.grid(axis="y", color="#e6e6e6", lw=0.8)
            for sp in ("top", "right"):
                ax.spines[sp].set_visible(False)
            ax.tick_params(labelsize=7.5, colors="#555")
            ax.set_ylim(bottom=0)
            ax.set_xlim(0, last + 4)
            if row == 0:
                ax.set_title(f"The {p}", loc="left", fontsize=11)
                ax.legend(frameon=False, fontsize=8, loc="lower left")
            else:
                ax.set_xlabel("day", fontsize=8)
    axes[0][0].set_ylabel("people alive", fontsize=8)
    axes[1][0].set_ylabel("food held (stores and hands, in nights' meals)", fontsize=8)
    for row in range(2):                                                   # one y scale across the two peoples
        hi = max(axes[row][0].get_ylim()[1], axes[row][1].get_ylim()[1])
        for col in range(2):
            axes[row][col].set_ylim(0, hi)
    fig.suptitle(f"{world.title()}: each people under the two models (to day {last}; every arm shares the seed and the land; dashed: the all-Haiku arm)",
                 x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    out = os.path.join(HERE, f"{world}_by_people.png")
    fig.savefig(out, dpi=150)
    json.dump({str(k): {"series": s, "models": m} for k, (s, m) in data.items()}, open(out.replace(".png", ".json"), "w"))
    print(out)


if __name__ == "__main__":
    main(*sys.argv[1:3])
