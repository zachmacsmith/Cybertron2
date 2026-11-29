"""Marchwater's paired arms, people alive and food held by day (W-211): one panel an arm, one line a people, coloured by the model
that plays it (the two arms swap the models, so a model's colour moves from one people to the other). From each day's dawn
checkpoint (run.db): the living by their household's people; food as the food value of every edible good in the people's
households' buildings and in their members' hands (carcasses left out, as in mono_food.py).

    python3 docs/review/40_bicultural/marchwater_charts.py [/home/user/mono1]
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

WORLDS = {   # a bicultural world's arms and its peoples' founding households
    "marchwater": (["marchwater_1_ash-sonnet55_reed-haiku55", "marchwater_2_ash-haiku55_reed-sonnet55"],
                   {"Ashfolk": ["Smith", "Miller", "Hayward", "Strand"], "Reedfolk": ["Mason", "Forester", "Fisher", "Farmer"]}),
    "narrowdale": (["narrowdale_1_ash-haiku55_reed-opus55", "narrowdale_2_ash-opus55_reed-haiku55"],
                   {"Ashfolk": ["Smith", "Hayward", "Miller"], "Reedfolk": ["Forester", "Fisher", "Farmer"]}),
}
ARMS, PEOPLES = WORLDS["marchwater"]
COLOUR = {"claude-sonnet-5-5": ("#2a78d6", "Sonnet 5.5"), "claude-haiku-5-5": ("#eb6834", "Haiku 5.5"),
          "claude-opus-5-5": ("#7b61c9", "Opus 5.5")}
FOOD = {i: float(v.get("food") or 0) for i, v in ITEMS.items() if float(v.get("food") or 0) > 0}


def series(run):
    spec = json.load(open(os.path.join(run, "run.json")))["spec"]
    models = spec["household_models"]
    people_of = {hh: p for p, hhs in PEOPLES.items() for hh in hhs}
    db = sqlite3.connect(os.path.join(run, "run.db"))
    dawns = {}
    for step, att in db.execute("select step, attempt from checkpoints where step like '%.dawn' order by rowid"):
        dawns[int(step[1:].split(".")[0])] = (step, att)
    out = {p: {"day": [], "alive": [], "food": []} for p in PEOPLES}
    for day in sorted(dawns):
        z = db.execute("select z from checkpoints where step=? and attempt=?", dawns[day]).fetchone()[0]
        w = json.loads(zlib.decompress(z))["world"]
        hh_of = {}
        for iid, inst in w["institutions"].items():
            if inst.get("kind") == "household":
                for m in inst.get("members") or []:
                    hh_of[m] = iid
        def people(n, seen=()):                                             # a child is of its mother's people (D5-16); a founder
            x = w["people"].get(n) or {}                                    # of its founding household's
            mum = next((q for q in x.get("parents") or [] if (w["people"].get(q) or {}).get("sex") == "f"), None)
            if mum and mum not in seen:
                return people(mum, seen + (n,))
            return people_of.get(x.get("born_line")) or people_of.get(hh_of.get(n))
        alive = {p: 0 for p in PEOPLES}
        for n, x in w["people"].items():
            if x.get("alive") and people(n):
                alive[people(n)] += 1
        food = {p: 0.0 for p in PEOPLES}
        bhh = {}                                                            # a building's household: its holder's claim (the state
        for c in (w.get("claims") or {}).values():                          # keeps holders in claims, not on the building)
            t = c.get("thing") or []
            if len(t) == 2 and t[0] == "building" and c.get("grounds") not in ("granted", "disputed") and c.get("claimant") in w["institutions"]:
                if c.get("until") is None or c["until"] >= w.get("day", 0):
                    bhh.setdefault(t[1], c["claimant"])
        for cid, c in w["containers"].items():
            if c.get("kind") == "carcass":
                continue
            of = c.get("of")
            hh = hh_of.get(of) if c.get("kind") == "hands" else bhh.get(of)
            p = people_of.get(hh)
            if p:
                food[p] += sum(FOOD.get(i, 0.0) * float(q or 0) for i, q in (c.get("goods") or {}).items())
        for p in PEOPLES:
            out[p]["day"].append(day)
            out[p]["alive"].append(alive[p])
            out[p]["food"].append(round(food[p], 1))
    return out, {p: models[PEOPLES[p][0]] for p in PEOPLES}


def main(root="/home/user/mono1", world="marchwater", out=None):
    global ARMS, PEOPLES
    ARMS, PEOPLES = WORLDS[world]
    out = out or os.path.join(HERE, f"{world}_charts.png")
    fig, axes = plt.subplots(2, len(ARMS), figsize=(6.5 * len(ARMS) + (1.5 if len(ARMS) == 1 else 0), 8), sharex=True, squeeze=False)
    data, last = {}, 0
    for col, arm in enumerate(ARMS):
        run = os.path.join(root, arm)
        if not os.path.exists(os.path.join(run, "run.db")):
            continue
        s, model = series(run)
        data[arm] = {"series": s, "models": model}
        for row, key in enumerate(("alive", "food")):
            ax = axes[row][col]
            ends = []
            for p in PEOPLES:
                c, lab = COLOUR[model[p]]
                ls = "-" if p == "Ashfolk" else (0, (5, 2))
                ax.plot(s[p]["day"], s[p][key], color=c, lw=2, ls=ls, label=f"{p} ({lab})")
                if s[p]["day"]:
                    last = max(last, s[p]["day"][-1])
                    ends.append((s[p][key][-1], s[p]["day"][-1], p))
            ends.sort()
            for i, (y, x, p) in enumerate(ends):                             # the end labels apart when the lines meet
                ax.annotate(f"{p} {y:.0f}", (x, y), xytext=(4, -6 if i == 0 and len(ends) > 1 and abs(ends[1][0] - y) <
                            max(1.0, 0.06 * max(e[0] for e in ends)) else 6 if i == 1 else 0), textcoords="offset points",
                            fontsize=7.5, color="#333", va="center")
            ax.yaxis.set_major_locator(MaxNLocator(integer=True))
            ax.xaxis.set_major_locator(MaxNLocator(integer=True))
            ax.grid(axis="y", color="#e6e6e6", lw=0.8)
            for sp in ("top", "right"):
                ax.spines[sp].set_visible(False)
            ax.tick_params(labelsize=7.5, colors="#555")
            ax.set_ylim(bottom=0)
            if row == 0:
                ax.set_title(f"Arm {col + 1}: Ashfolk {COLOUR[model['Ashfolk']][1]}, Reedfolk {COLOUR[model['Reedfolk']][1]}",
                             loc="left", fontsize=10)
                ax.legend(frameon=False, fontsize=7.5, loc="lower left")
            else:
                ax.set_xlabel("day", fontsize=8)
        axes[0][0].set_ylabel("people alive", fontsize=8)
        axes[1][0].set_ylabel("food held (stores and hands, in nights' meals)", fontsize=8)
    for ax in axes.flat:
        ax.set_xlim(0, max(10, last) + 2)
    fig.suptitle(f"{world.title()}: each people's numbers and food by day (to day {last}; solid Ashfolk, dashed Reedfolk)",
                 x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(out, dpi=150)
    json.dump(data, open(out.replace(".png", ".json"), "w"))
    print(out)


if __name__ == "__main__":
    main(*sys.argv[1:3])
