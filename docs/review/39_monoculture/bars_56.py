"""Person-days lived and missed meals per 10 person-days for every all-one-model run, as bars, in the Scattering and in Fallowmere
(Zach, 22 Dec: "Can you do a bar chart of all of the models person days lived, and the meals one. Do for the scattering which has more
models and fallowmete"). The numbers are eci_56.data's, at the furthest day every run reached (the Scattering 49, Fallowmere 59);
a run that died out counts 0 people after its end and keeps its hunger rate. Haiku 5.5 and Sonnet 5.5: the mean of their runs, with
± one standard deviation of person-days (hunger keeps only the mean). The heads runs are mixed models and are left out.

    python3 docs/review/39_monoculture/bars_56.py
    python3 docs/review/39_monoculture/bars_56.py --ext100    (the five models carried on to day 99, W-232, O-244: one run each,
        from ext100.json; the other models and the repeat seeds were not extended (Zach, 22 Dec: "not the repeat seeds"); bars_56_d99.png)
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from eci_56 import GRID, INK, MUTED, NEW, WORLDS, data  # noqa: E402
from eci_missed import COLOUR, LABEL  # noqa: E402


EXT = {"opus56": ("Opus 5.6", "#0d6e4c", True), "sonnet56": ("Sonnet 5.6", "#a8431a", True),
       "opus55": None, "sonnet55": None, "haiku55": None}


def ext100(world):
    """Day 99 (or the day a run died out, counting 0 people after) from ext100.json: person-days and missed per 10 person-days."""
    E = json.load(open(os.path.join(HERE, "ext100.json")))
    runs = []
    for m, spec in EXT.items():
        e = E[f"{WORLDS[world]['prefix']}_{m}"]
        lab, col, new = spec or (LABEL[m], COLOUR[m], False)
        pd_ = sum(e["alive"])
        runs.append((lab, col, pd_, 0, 10 * sum(e["missed"]) / pd_, 1, new))
    return max(max(E[k]["day"]) for k in E if k.startswith(WORLDS[world]["prefix"] + "_")), runs


def main(ext=False):
    fig, axes = plt.subplots(2, 2, figsize=(13, 8.6), gridspec_kw={"height_ratios": [8, 5]})
    for row, world in enumerate(("scattering", "fallowmere")):
        if ext:
            D, runs = ext100(world)
        else:
          D, E, CI, old, nw = data(world)
          runs = [(LABEL[m], COLOUR[m], old[m]["pd"], old[m]["sd"] if old[m]["n"] > 1 else 0, old[m]["missed"], old[m]["n"], False)
                for m in E]
          runs += [(lab, col, nw[r]["pd"], 0, nw[r]["missed"], 1, True) for r, (lab, col) in NEW.items()]
        for ax, key, title, better in ((axes[row][0], 2, f"Person-days lived, days 0 to {D}", "higher is better"),
                                       (axes[row][1], 4, f"Missed meals per 10 person-days, days 0 to {D}", "lower is better")):
            order = sorted(runs, key=lambda r: r[key], reverse=(key == 2))  # best at the top
            for i, (lab, col, pd_, sd, missed, n, new) in enumerate(order):
                v = pd_ if key == 2 else missed
                ax.barh(i, v, height=0.62, color=col, edgecolor=INK if new else "none", linewidth=1.4 if new else 0,
                        hatch="//" if new else None)
                if key == 2 and sd:
                    ax.errorbar(v, i, xerr=sd, color=INK, lw=1, capsize=3)
                txt = f"{v:.0f}" if key == 2 else f"{v:.2f}"
                ax.text(v + (sd if key == 2 else 0) + (12 if key == 2 else 0.03), i, txt, va="center", fontsize=8.5, color=INK)
            ax.set_yticks(range(len(order)), [r[0] + (f" (mean of {r[5]})" if r[5] > 1 else "") for r in order], fontsize=9)
            ax.invert_yaxis()
            ax.set_title(f"{WORLDS[world]['name']}: {title}\n({better})", loc="left", fontsize=10, color=INK)
            ax.grid(axis="x", color=GRID, lw=0.6)
            ax.set_axisbelow(True)
            for s in ("top", "right"):
                ax.spines[s].set_visible(False)
            ax.tick_params(colors=MUTED, labelsize=8.5)
            ax.set_xlim(0, max(r[key] + (r[3] if key == 2 else 0) for r in runs) * 1.12)
            print(f"{WORLDS[world]['name']} {'person-days' if key == 2 else 'missed'}: "
                  + ", ".join(f"{r[0]} {r[key]:.2f}" for r in order))
    fig.suptitle("All-one-model runs carried on to day 99, seed 2311, one run each (hatched: the 5.6 models)" if ext else
                 "All-one-model runs, seed 2311 (hatched: the 5.6 models; bars: ± 1 SD across a model's repeat runs)",
                 x=0.01, ha="left", fontsize=11.5, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    out = os.path.join(HERE, "bars_56_d99.png" if ext else "bars_56.png")
    fig.savefig(out, dpi=150)
    print(out)


if __name__ == "__main__":
    main(ext="--ext100" in sys.argv)
