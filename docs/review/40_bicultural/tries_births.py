"""A bicultural world's tries for a child, conceptions and births over time, one line a people in an arm, coloured by the model that
plays it (Zach, 12 Dec: "chart the births and tries per model over time"). Tries: a person's day with a try in their day's plan
(turns.jsonl; one a person a day, refused or not). Conceptions and births: days.jsonl's life record, by the mother's founding
household's people.

    python3 docs/review/40_bicultural/tries_births.py [/home/user/mono1] [narrowdale]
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


def series(run, peoples):
    people_of = {hh: p for p, hhs in peoples.items() for hh in hhs}
    models = json.load(open(os.path.join(run, "run.json")))["spec"]["household_models"]
    turns = [json.loads(l) for l in open(os.path.join(run, "turns.jsonl"))]
    hh_of = {t["agent"]: t.get("household") for t in turns}
    days = [json.loads(l) for l in open(os.path.join(run, "days.jsonl"))]
    last = days[-1]["day"]
    out = {p: {k: [0] * (last + 1) for k in ("tries", "conceived", "births")} for p in peoples}
    seen = set()
    for t in turns:
        p = people_of.get(t.get("household"))
        if p is None or t["day"] > last or (t["agent"], t["day"]) in seen:
            continue
        if any(isinstance(a, dict) and a.get("do") == "try" for a in t.get("plan") or []):
            seen.add((t["agent"], t["day"]))
            out[p]["tries"][t["day"]] += 1
    for d in days:
        life = d.get("life") or {}
        for mum in life.get("conceived") or []:
            p = people_of.get(hh_of.get(mum))
            if p:
                out[p]["conceived"][d["day"]] += 1
        for b in life.get("births") or []:
            p = people_of.get(hh_of.get(b["mother"]))
            if p:
                out[p]["births"][d["day"]] += 1
    for p in out:
        for k in out[p]:
            c, s = [], 0
            for v in out[p][k]:
                s += v
                c.append(s)
            out[p][k] = c
    return out, {p: models[peoples[p][0]] for p in peoples}, last


def main(root="/home/user/mono1", world="narrowdale"):
    arms, peoples = M.WORLDS[world]
    fig, axes = plt.subplots(1, 3, figsize=(16, 5.2))
    titles = {"tries": "Tries for a child (a person's day with a try), running total", "conceived": "Conceptions, running total",
              "births": "Births, running total (about 4 days after conception)"}
    data, last = {}, 0
    for k, arm in enumerate(arms):
        run = os.path.join(root, arm)
        if not os.path.exists(os.path.join(run, "turns.jsonl")):
            continue
        s, models, d = series(run, peoples)
        data[arm] = {"series": s, "models": models}
        last = max(last, d)
        for ax, key in zip(axes, ("tries", "conceived", "births")):
            for p in peoples:
                c, lab = M.COLOUR[models[p]]
                y = s[p][key]
                ax.plot(range(len(y)), y, color=c, lw=2, ls="-" if p == "Ashfolk" else (0, (5, 2)),
                        label=f"{lab} as {p} (arm {k + 1})")
                ax.annotate(f"{y[-1]}", (len(y) - 1, y[-1]), xytext=(4, 0), textcoords="offset points", fontsize=8, va="center",
                            color="#333")
    for ax, key in zip(axes, ("tries", "conceived", "births")):
        ax.set_title(titles[key], loc="left", fontsize=9.5)
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        ax.grid(axis="y", color="#e6e6e6", lw=0.8)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.tick_params(labelsize=7.5, colors="#555")
        ax.set_xlim(0, last + 3)
        ax.set_ylim(bottom=0)
        ax.set_xlabel("day", fontsize=8)
    axes[0].legend(frameon=False, fontsize=8, loc="upper left")
    fig.suptitle(f"{world.title()}: tries, conceptions and births by people and model (to day {last}; solid Ashfolk, dashed Reedfolk)",
                 x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    out = os.path.join(HERE, f"{world}_tries_births.png")
    fig.savefig(out, dpi=150)
    json.dump(data, open(out.replace(".png", ".json"), "w"))
    print(out)


if __name__ == "__main__":
    main(*sys.argv[1:3])
