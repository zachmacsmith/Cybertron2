"""Tries for a child against outcomes, by people, in a ladder world's Fable-heads against Opus-heads pair (W-227; Zach, 18 Dec:
"How do birth tries vs outcomes etc differ?" ... "Graph them for both fable and opus").

The engine (life._conceive, v0.2.1): a try is a night act (`try` with a person, with units); a pair can conceive only when both
tried each other that night, both live, she is neither with child nor in the gap after a birth, they sleep in the same place, and
neither went hungry (all checked here but sleeping apart, which the checkpoint does not settle); then the chance is 0.9 x (1 - e^(-units)), units the lesser of the two. Read from each day's settle
checkpoint (the day's acts before the night) and days.jsonl (who went hungry, who conceived, who gave birth). A pair counts for
the woman's people; a try act for the actor's people.

    python3 docs/review/40_bicultural/ladder_tries.py [wealdmarch|fairwater] [/home/user/mono1]

Writes <world>_pair_tries.png and <world>_pair_tries.json.
"""
import json
import math
import os
import sqlite3
import sys
import zlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = sys.argv[1] if len(sys.argv) > 1 else "wealdmarch"
ROOT = sys.argv[2] if len(sys.argv) > 2 else "/home/user/mono1"
PAIR = {f"{WORLD}_4_ash-heads-fable52_reed-heads-opus55": ("arm 4", {"Ashfolk": "Fable", "Reedfolk": "Opus"}),
        f"{WORLD}_5_ash-heads-opus55_reed-heads-fable52": ("arm 5", {"Ashfolk": "Opus", "Reedfolk": "Fable"})}
COL = {"Fable": "#b5338a", "Opus": "#7b61c9"}
DASH = {"Ashfolk": "-", "Reedfolk": "--"}
KEYS = ("acts", "acts_head", "mutual", "eligible", "expected", "conceived", "births")


def chance(u):
    return 0.9 * (1 - math.exp(-float(u)))


def run_series(path, peoples):
    db = sqlite3.connect(f"file:{path}/run.db?mode=ro", uri=True)
    steps = {}
    for step, att in db.execute("select step, attempt from checkpoints where step like '%.settle' order by rowid"):
        steps[int(step[1:].split(".")[0])] = (step, att)
    days = {}
    for line in open(os.path.join(path, "days.jsonl")):
        d = json.loads(line)
        days[int(d["day"])] = d
    people_of_hh = {hh: p for p, hhs in peoples.items() for hh in hhs}
    out = {p: {k: [] for k in ("day",) + KEYS} for p in peoples}
    for day in sorted(steps):
        if day not in days:
            continue
        z = db.execute("select z from checkpoints where step=? and attempt=?", steps[day]).fetchone()[0]
        w = json.loads(zlib.decompress(z))["world"]
        P = w["people"]
        hh_of = {m: iid for iid, inst in w["institutions"].items() if inst.get("kind") == "household" for m in inst.get("members") or []}

        def people(n, seen=()):
            x = P.get(n) or {}
            mum = next((q for q in x.get("parents") or [] if (P.get(q) or {}).get("sex") == "f"), None)
            if mum and mum not in seen:
                return people(mum, seen + (n,))
            return people_of_hh.get(x.get("born_line")) or people_of_hh.get(hh_of.get(n))
        today = w.get("today") or {}
        tries = today.get("try") or []
        sleep = today.get("sleep") or {}
        missed = set(days[day].get("missed") or [])
        row = {p: dict.fromkeys(KEYS, 0.0) for p in peoples}
        for t in tries:
            p = people(t["by"])
            if p:
                row[p]["acts"] += 1
                if any(m in str(P[t["by"]].get("model") or "") for m in ("fable", "opus")):
                    row[p]["acts_head"] += 1
        pairs = {}                                                       # a pair once; the engine rolls one draw a pair a night,
        for t in tries:                                                  # so duplicates count as the best of their units
            a, b = t["by"], t["with"]
            back = next((x for x in tries if x["by"] == b and x["with"] == a), None)
            if not back or a > b:
                continue
            u = min(int(t["units"]), int(back["units"]))
            pairs[(a, b)] = max(pairs.get((a, b), 0), u)
        for (a, b), u in pairs.items():
            wom = a if P[a].get("sex") == "f" else b
            p = people(wom)
            if not p:
                continue
            row[p]["mutual"] += 1
            free = P[wom].get("pregnant") is None and not (P[wom].get("gap_until") is not None and day < int(P[wom]["gap_until"]))
            # where they sleep is settled only at night (an unset sleep is home), so sleeping apart is not checked here
            if P[a]["alive"] and P[b]["alive"] and free and a not in missed and b not in missed:
                row[p]["eligible"] += 1
                row[p]["expected"] += chance(u)
        life = days[day].get("life") or {}
        for wom in life.get("conceived") or []:
            p = people(wom)
            if p:
                row[p]["conceived"] += 1
        for bth in life.get("births") or []:
            p = people(bth["mother"])
            if p:
                row[p]["births"] += 1
        for p in peoples:
            out[p]["day"].append(day)
            for k in KEYS:
                prev = out[p][k][-1] if out[p][k] else 0.0
                out[p][k].append(prev + row[p][k])
    return out


def main():
    first = os.path.join(ROOT, next(iter(PAIR)))
    peoples = {p: list(v) for p, v in json.load(open(os.path.join(first, "run.json")))["spec"]["peoples"].items()}
    data = {run: run_series(os.path.join(ROOT, run), peoples) for run in PAIR if os.path.exists(os.path.join(ROOT, run, "run.db"))}
    end = min(s[p]["day"][-1] for s in data.values() for p in peoples)
    totals = {m: dict.fromkeys(KEYS, 0.0) for m in COL}
    lines = {}
    for run, s in data.items():
        for p in peoples:
            m = PAIR[run][1][p]
            i = s[p]["day"].index(end)
            lines[f"{PAIR[run][0]} {p} ({m} heads)"] = {k: s[p][k][i] for k in KEYS}
            for k in KEYS:
                totals[m][k] += s[p][k][i]
    json.dump({"world": WORLD, "through_night_of_day": end, "by_people": lines, "by_model": totals},
              open(os.path.join(HERE, f"{WORLD}_pair_tries.json"), "w"), indent=1)
    for k, v in lines.items():
        print(k, {x: round(y, 1) for x, y in v.items()})
    print("by model", {m: {x: round(y, 1) for x, y in v.items()} for m, v in totals.items()})

    fig = plt.figure(figsize=(14, 8.6))
    gs = fig.add_gridspec(2, 3)
    panels = [("acts", "Try acts made (by the actor's people)"), ("mutual", "Mutual tries (both tried each other)"),
              ("conceived", "Conceptions"), ("births", "Births")]
    spots = [gs[0, 0], gs[0, 1], gs[1, 0], gs[1, 1]]
    for (key, title), spot in zip(panels, spots):
        ax = fig.add_subplot(spot)
        for run, s in data.items():
            for p in peoples:
                m = PAIR[run][1][p]
                ax.plot(s[p]["day"], s[p][key], color=COL[m], ls=DASH[p], lw=2.2, label=f"{m} heads: {p} ({PAIR[run][0]})")
                ax.annotate(f"{s[p][key][-1]:.0f}", (s[p]["day"][-1], s[p][key][-1]), xytext=(4, 0), textcoords="offset points",
                            fontsize=7.5, color="#333", va="center")
        ax.set_title(f"{title}, running total", fontsize=9.5)
        ax.set_xlabel("day", fontsize=8)
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        ax.grid(axis="y", color="#e6e6e6", lw=0.8)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.tick_params(labelsize=7.5, colors="#555")
        ax.set_ylim(bottom=0)
        ax.legend(fontsize=6.5, frameon=False, loc="upper left")
    # the funnel, both runs together, by the heads' model
    ax = fig.add_subplot(gs[0, 2])
    stages = [("mutual", "mutual\ntries"), ("eligible", "could\nconceive"), ("expected", "expected\nconceptions"),
              ("conceived", "conceptions"), ("births", "births")]
    x = range(len(stages))
    wbar = 0.38
    for j, m in enumerate(COL):
        vals = [totals[m][k] for k, _ in stages]
        bars = ax.bar([i + (j - 0.5) * wbar for i in x], vals, width=wbar - 0.03, color=COL[m], label=f"{m}-headed peoples (both runs)")
        for b_, v in zip(bars, vals):
            ax.annotate(f"{v:.0f}", (b_.get_x() + b_.get_width() / 2, v), xytext=(0, 2), textcoords="offset points", ha="center",
                        fontsize=7, color="#333")
    ax.set_xticks(list(x))
    ax.set_xticklabels([s_ for _, s_ in stages], fontsize=7.5)
    ax.set_title(f"From try to birth, to the night of day {end}", fontsize=9.5)
    ax.grid(axis="y", color="#e6e6e6", lw=0.8)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(labelsize=7.5, colors="#555")
    ax.legend(fontsize=7, frameon=False)
    # why mutual tries could not conceive
    ax = fig.add_subplot(gs[1, 2])
    for j, m in enumerate(COL):
        t = totals[m]
        rates = [t["eligible"] / t["mutual"] if t["mutual"] else 0, t["conceived"] / t["eligible"] if t["eligible"] else 0,
                 t["expected"] / t["eligible"] if t["eligible"] else 0]
        bars = ax.bar([i + (j - 0.5) * wbar for i in range(3)], rates, width=wbar - 0.03, color=COL[m], label=f"{m}-headed peoples")
        for b_, v in zip(bars, rates):
            ax.annotate(f"{v:.0%}", (b_.get_x() + b_.get_width() / 2, v), xytext=(0, 2), textcoords="offset points", ha="center",
                        fontsize=7, color="#333")
    ax.set_xticks(range(3))
    ax.set_xticklabels(["mutual tries\nthat could conceive", "conceived per try\nthat could", "engine's chance\nfor those tries"],
                       fontsize=7.5)
    ax.set_ylim(0, 1.1)
    ax.set_title("Rates", fontsize=9.5)
    ax.grid(axis="y", color="#e6e6e6", lw=0.8)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(labelsize=7.5, colors="#555")
    ax.legend(fontsize=7, frameon=False)
    fig.suptitle(f"{WORLD.capitalize()}: tries for a child against outcomes, Fable heads against Opus heads (arms 4 and 5, "
                 "every other seat Haiku 5.5; engine v0.2.1, v0.2.2 from day 31). A pair counts for the woman's people.", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, f"{WORLD}_pair_tries.png"), dpi=130)


if __name__ == "__main__":
    main()
