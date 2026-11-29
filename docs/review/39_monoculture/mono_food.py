"""Food held in the whole world by day, for the monoculture arms' 5.5 models (W-204): at each day's dawn checkpoint (run.db), the food
value (data.ITEMS 'food' a kg: what a person eats a night is about 1) of every edible good in every container in the world (house
and building stores, people's hands, goods at doors and on the ground), summed; carcasses (a dead beast where it fell) left out. One line a model, a panel a world.

    python3 docs/review/39_monoculture/mono_food.py [/home/user/mono1]
"""
import json
import os
import sqlite3
import sys
import zlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
from cybertron2.engine.data import ITEMS  # noqa: E402

MODELS = [("opus55", "Opus 5.5", "#1baf7a"), ("sonnet55", "Sonnet 5.5", "#eb6834"), ("haiku55", "Haiku 5.5", "#2a78d6")]   # house colours
WORLDS = [("m5", "The Scattering (4 homes, 16 founders)"), ("m1b", "Fallowmere, rebuilt (2 homes a day apart, 12 founders)")]
FOOD = {i: float(v.get("food") or 0) for i, v in ITEMS.items() if float(v.get("food") or 0) > 0}


def series(run):
    db = sqlite3.connect(os.path.join(run, "run.db"))
    rows = db.execute("select step, attempt from checkpoints where step like '%.dawn' order by rowid").fetchall()
    best = {}
    for step, att in rows:                                                # the last attempt of each dawn
        best[int(step[1:].split(".")[0])] = (step, att)
    xs, ys = [], []
    for day in sorted(best):
        step, att = best[day]
        z = db.execute("select z from checkpoints where step=? and attempt=?", (step, att)).fetchone()[0]
        w = json.loads(zlib.decompress(z))["world"]
        tot = 0.0
        for c in (w.get("containers") or {}).values():
            if c.get("kind") == "carcass":                                  # a dead beast lying where it fell is no one's store:
                continue                                                     # Haiku's Fallowmere herd dying after its keepers (28 Nov)
            for item, q in (c.get("goods") or {}).items():
                tot += FOOD.get(item, 0.0) * float(q or 0)
        xs.append(day)
        ys.append(tot)
    return xs, ys


def main(root="/home/user/mono1", out=os.path.join(HERE, "mono_food_55.png")):
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.2), gridspec_kw={"width_ratios": [1.2, 1]})
    data = {}
    for ax, (wk, title) in zip(axes, WORLDS):
        top, ends = 0, []
        for m, label, col in MODELS:
            run = os.path.join(root, f"{wk}_{m}")
            if not os.path.exists(os.path.join(run, "run.db")):
                continue
            xs, ys = series(run)
            data[f"{wk}_{m}"] = list(zip(xs, [round(y, 1) for y in ys]))
            top = max(top, max(ys))
            ax.plot(xs, ys, color=col, lw=2, label=label, solid_capstyle="round")
            ends.append([ys[-1], xs[-1], f"{label} {ys[-1]:.0f}", col])
        ends.sort(key=lambda e: e[0])
        gap, placed = top * 0.05, []
        for y0, x0, text, col in ends:
            y = max(y0, placed[-1] + gap) if placed else y0
            placed.append(y)
            ax.annotate(text, (x0, y0), xytext=(x0 + 0.4, y), textcoords="data", fontsize=7.5, color="#333", va="center")
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        ax.set_title(title, loc="left", fontsize=10)
        ax.set_xlabel("day", fontsize=8)
        ax.set_ylim(0, top * 1.08)
        ax.set_xlim(0, ax.get_xlim()[1] + 5)
        ax.grid(axis="y", color="#e6e6e6", lw=0.8)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color("#bbb")
        ax.tick_params(labelsize=7.5, colors="#555")
    axes[0].set_ylabel("food held, in nights' meals (all stores and hands; carcasses left out)", fontsize=8)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper right", frameon=False, fontsize=8, ncol=3)
    fig.suptitle("Monoculture arms: all the food in the world by day (the 5.5 models)", x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(out, dpi=150)
    json.dump(data, open(out.replace(".png", ".json"), "w"))
    print(out)


if __name__ == "__main__":
    main(*sys.argv[1:2])
