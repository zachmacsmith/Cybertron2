"""Narrowdale's peoples as Haiku 5.5 played them, with an Opus 5.5 neighbour (the swapped arms) and with a Haiku 5.5 neighbour
(the all-Haiku arm, W-221) (Zach, 12 Dec: "what if you just compare the subset of the populations that were haiku in each run?").
Same seed, same code path to day 45. One column a people; people alive, food held, and person-days to the last common day.

    python3 docs/review/40_bicultural/haiku_subset.py [/home/user/mono1]
"""
import json
import os
import sqlite3
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import marchwater_charts as M  # noqa: E402
from cybertron2.specs.make_bicultural import PEOPLE  # noqa: E402

RUNS = {"Ashfolk": [("narrowdale_1_ash-haiku55_reed-opus55", "Opus 5.5 neighbour (arm 1)", "#eb6834", "-"),
                    ("narrowdale_3_ash-haiku55_reed-haiku55", "Haiku 5.5 neighbour (all-Haiku arm)", "#eb6834", "--")],
        "Reedfolk": [("narrowdale_2_ash-opus55_reed-haiku55", "Opus 5.5 neighbour (arm 2)", "#2a78d6", "-"),
                     ("narrowdale_3_ash-haiku55_reed-haiku55", "Haiku 5.5 neighbour (all-Haiku arm)", "#2a78d6", "--")]}


def deaths(run, people):
    out = {}
    db = sqlite3.connect(os.path.join(run, "run.db"))
    hh = {}
    for l in open(os.path.join(run, "turns.jsonl")):
        t = json.loads(l)
        hh.setdefault(t["agent"], t.get("household"))
    for day, actor, text in db.execute("select day, actor, text from events where kind='death'"):
        name = (text or "").split(" died")[0].split(",")[0]
        h = hh.get(name)
        if h and PEOPLE.get(h) == people:
            why = "hunger" if "hunger" in text else "old age" if "old age" in text else "illness" if "illness" in text else "a child" if "a child" in text else "other"
            out.setdefault(why, []).append(day)
    return out


def main(root="/home/user/mono1"):
    M.ARMS, M.PEOPLES = M.WORLDS["narrowdale"]
    ser = {r: M.series(os.path.join(root, r))[0] for p in RUNS for r, *_ in RUNS[p]}
    last = min(s[p]["day"][-1] for s in ser.values() for p in M.PEOPLES)
    fig, axes = plt.subplots(2, 2, figsize=(13, 8), sharex=True)
    table = {}
    for col, p in enumerate(M.PEOPLES):
        for run, lab, c, ls in RUNS[p]:
            s = ser[run][p]
            n = sum(1 for d in s["day"] if d <= last)
            axes[0][col].plot(s["day"][:n], s["alive"][:n], color=c, ls=ls, lw=2, label=lab)
            axes[1][col].plot(s["day"][:n], s["food"][:n], color=c, ls=ls, lw=2, label=lab)
            table[(p, lab)] = {"person-days": sum(s["alive"][:n]), "alive at start": s["alive"][0], f"alive day {last}": s["alive"][n - 1],
                               "deaths": deaths(os.path.join(root, run), p)}
        axes[0][col].set_title(f"The {p}, played by Haiku 5.5", loc="left", fontsize=11)
        axes[0][col].legend(frameon=False, fontsize=8, loc="lower left")
        for row in (0, 1):
            ax = axes[row][col]
            ax.grid(axis="y", color="#e6e6e6", lw=0.8)
            ax.set_axisbelow(True)
            for sp in ("top", "right"):
                ax.spines[sp].set_visible(False)
        axes[1][col].set_xlabel("day")
    axes[0][0].set_ylabel("people alive")
    axes[1][0].set_ylabel("food held (stores and hands, in nights' meals)")
    for ax in axes[0]:
        ax.set_ylim(0, max(a.get_ylim()[1] for a in axes[0]))
    for ax in axes[1]:
        ax.set_ylim(0, max(a.get_ylim()[1] for a in axes[1]))
    fig.suptitle(f"Narrowdale: each people as Haiku played it, beside an Opus neighbour or a Haiku one (to day {last})", x=0.01, ha="left", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(os.path.join(HERE, "narrowdale_haiku_subset.png"), dpi=150)
    json.dump({f"{p} | {lab}": v for (p, lab), v in table.items()}, open(os.path.join(HERE, "narrowdale_haiku_subset.json"), "w"), indent=1)
    for (p, lab), v in table.items():
        print(p, "|", lab, "|", v)


if __name__ == "__main__":
    main(*sys.argv[1:2])
