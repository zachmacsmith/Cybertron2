"""Narrowdale's Opus-heads swap pair (W-222, D5-30; Zach, 12 Dec: "a bicultural run is comparing two models ... one model haiku 5.5
and the other opus heads mixed with 5.5"): run 7 (Ashfolk Opus heads, Reedfolk Haiku) and run 8 (swapped), both with D5-29 from
day 0, to day 60. Each people under each setup, with the full-Opus arms (1, 2) and the all-Haiku run (3) as references, which ran
without D5-29 from day 0 and only to day 45.

    python3 docs/review/40_bicultural/heads_pair.py [/home/user/mono1]
"""
import json
import os
import sqlite3
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import marchwater_charts as M  # noqa: E402

M.ARMS, M.PEOPLES = M.WORLDS["narrowdale"]
ROOT = sys.argv[1] if len(sys.argv) > 1 else "/home/user/mono1"
ASH = ("Ashfolk", "Reedfolk")
RUNS = {   # run: (label of each people's setup, line style)
    "narrowdale_7_ash-heads-opus55_reed-haiku55": {"Ashfolk": "Opus heads", "Reedfolk": "Haiku"},
    "narrowdale_8_ash-haiku55_reed-heads-opus55": {"Ashfolk": "Haiku", "Reedfolk": "Opus heads"},
    "narrowdale_1_ash-haiku55_reed-opus55": {"Ashfolk": "Haiku", "Reedfolk": "Opus"},
    "narrowdale_2_ash-opus55_reed-haiku55": {"Ashfolk": "Opus", "Reedfolk": "Haiku"},
    "narrowdale_3_ash-haiku55_reed-haiku55": {"Ashfolk": "Haiku", "Reedfolk": "Haiku"},
}
SHORT = {"narrowdale_7_ash-heads-opus55_reed-haiku55": "run 7", "narrowdale_8_ash-haiku55_reed-heads-opus55": "run 8",
         "narrowdale_1_ash-haiku55_reed-opus55": "arm 1", "narrowdale_2_ash-opus55_reed-haiku55": "arm 2",
         "narrowdale_3_ash-haiku55_reed-haiku55": "run 3"}
PAIR = list(RUNS)[:2]
COL = {"Opus heads": "#7b61c9", "Haiku": "#eb6834", "Opus": "#3b2a80"}


def deaths(run):
    """Deaths by people and cause, from the death events (a child is of its mother's people: taken from the dawn series' owner
    of the name, else the founding household)."""
    db = sqlite3.connect(os.path.join(run, "run.db"))
    hh = {}
    for line in open(os.path.join(run, "turns.jsonl")):
        try:
            t = json.loads(line)
        except ValueError:                                                     # a line cut off by a full disk (Wealdmarch 5, 19 Dec)
            continue
        hh[t["agent"]] = t["household"]
    people_of = {h: p for p, hs in M.PEOPLES.items() for h in hs}
    out = {p: {} for p in M.PEOPLES}
    for day, target, text, concerns in db.execute("select day, target, text, concerns from events where kind='death'"):
        p = people_of.get(hh.get(target))
        if p is None:                                                    # a child without turns: its household's people
            p = next((people_of.get(hh.get(c)) for c in json.loads(concerns or "[]") if hh.get(c)), "?")
        cause = ("a child" if ("a child" in text or "infant" in text) else text.split(" of ")[-1] if " of " in text else text)
        out.setdefault(p, {})
        out[p][cause] = out[p].get(cause, 0) + 1
    return out


def main():
    data, rows = {}, {}
    for run in RUNS:
        path = os.path.join(ROOT, run)
        if not os.path.exists(os.path.join(path, "run.db")):
            continue
        s, _ = M.series(path)
        cost = json.loads(open(os.path.join(path, "days.jsonl")).readlines()[-1])["cost_usd"]
        data[run] = s
        rows[run] = {"cost": round(cost, 2), "days": s["Ashfolk"]["day"][-1], "deaths": deaths(path), "people": {}}
        for p in M.PEOPLES:
            d, a = s[p]["day"], s[p]["alive"]
            rows[run]["people"][p] = {
                "setup": RUNS[run][p],
                "pd45": sum(x for t, x in zip(d, a) if t < 45), "pd60": sum(x for t, x in zip(d, a) if t < 60) if d[-1] >= 59 else None,
                "alive": {t: x for t, x in zip(d, a) if t in (15, 30, 45, 60)}, "food60": s[p]["food"][-1]}
    json.dump(rows, open(os.path.join(HERE, "narrowdale_heads_pair.json"), "w"), indent=1)
    for run, r in rows.items():
        print(SHORT[run], f"${r['cost']}", "to day", r["days"])
        for p, q in r["people"].items():
            print(f"   {p:9} {q['setup']:10} pd0-45 {q['pd45']:4} pd0-60 {q['pd60']}  alive {q['alive']}  deaths {r['deaths'].get(p)}")

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), sharey=True)
    for ax, p in zip(axes, M.PEOPLES):
        ends = []
        for run in RUNS:
            if run not in data:
                continue
            s, setup = data[run][p], RUNS[run][p]
            main_pair = run in PAIR
            ax.plot(s["day"], s["alive"], color=COL[setup], lw=2.2 if main_pair else 1.2, ls="-" if main_pair else ":",
                    label=f"{setup} ({SHORT[run]})")
            if main_pair:
                ends.append((s["alive"][-1], s["day"][-1], f"{setup} {s['alive'][-1]}"))
        for y, x, lab in ends:
            ax.annotate(lab, (x, y), xytext=(4, 0), textcoords="offset points", fontsize=8, color="#333", va="center")
        ax.set_title(f"{p}: alive each dawn", fontsize=10)
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        ax.grid(axis="y", color="#e6e6e6", lw=0.8)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.tick_params(labelsize=7.5, colors="#555")
        ax.set_xlim(0, 68)
        ax.set_ylim(bottom=0)
        ax.set_xlabel("day", fontsize=8)
        ax.legend(fontsize=7, frameon=False, loc="lower left")
    fig.suptitle("Narrowdale, Opus heads (rest Haiku) against Haiku, swapped (runs 7, 8; solid). Dotted: full Opus arms and the "
                 "all-Haiku run (no plough fix from day 0, to day 45)", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "narrowdale_heads_pair.png"), dpi=130)
    food_chart(data)
    life_chart()


def life_series(run):
    """Running totals a day for each people: conceptions and births (by the mother's people), deaths and deaths of hunger (the dead
    person's household; a child who never took a turn, by its mother, else by the household its death concerns)."""
    people_of = {h: p for p, hs in M.PEOPLES.items() for h in hs}
    hh = {}
    for line in open(os.path.join(run, "turns.jsonl")):
        try:
            t = json.loads(line)
        except ValueError:                                                     # a line cut off by a full disk (Wealdmarch 5, 19 Dec)
            continue
        hh[t["agent"]] = t["household"]
    days = [json.loads(x) for x in open(os.path.join(run, "days.jsonl"))]
    last = days[-1]["day"]
    mother = {b["child"]: b["mother"] for d in days for b in (d.get("life") or {}).get("births") or []}

    def people(n, concerns=()):
        if n in hh:
            return people_of.get(hh[n])
        if n in mother:
            return people(mother[n])
        return next((people_of.get(hh[c]) for c in concerns if c in hh), None)
    out = {p: {k: [0] * (last + 1) for k in ("conceived", "births", "deaths", "hunger")} for p in M.PEOPLES}
    for d in days:
        life = d.get("life") or {}
        for m in life.get("conceived") or []:
            if people(m):
                out[people(m)]["conceived"][d["day"]] += 1
        for b in life.get("births") or []:
            if people(b["mother"]):
                out[people(b["mother"])]["births"][d["day"]] += 1
    db = sqlite3.connect(os.path.join(run, "run.db"))
    for day, target, text, concerns in db.execute("select day, target, text, concerns from events where kind='death'"):
        p = people(target, json.loads(concerns or "[]"))
        if p and day <= last:
            out[p]["deaths"][day] += 1
            if "hunger" in text:
                out[p]["hunger"][day] += 1
    for p in out:
        for k in out[p]:
            c, t = [], 0
            for v in out[p][k]:
                t += v
                c.append(t)
            out[p][k] = c
    return out


def life_chart():
    """Births and deaths over time, each people under each setup (Zach, 12 Dec: "also with food give the birth / death over time
    charts")."""
    fig, axes = plt.subplots(2, 2, figsize=(13, 7.5), sharex=True, sharey="row")
    for run in PAIR:
        s = life_series(os.path.join(ROOT, run))
        for col, p in enumerate(M.PEOPLES):
            setup = RUNS[run][p]
            for row, (a, b, la, lb) in enumerate((("births", "conceived", "births", "conceptions"),
                                                  ("deaths", "hunger", "all deaths", "of hunger"))):
                ax = axes[row][col]
                x = range(len(s[p][a]))
                ax.plot(x, s[p][a], color=COL[setup], lw=2.2, label=f"{setup} ({SHORT[run]}): {la}")
                ax.plot(x, s[p][b], color=COL[setup], lw=1.2, ls=(0, (4, 2)), label=f"{setup} ({SHORT[run]}): {lb}")
                ax.annotate(f"{s[p][a][-1]}", (len(x) - 1, s[p][a][-1]), xytext=(4, 0), textcoords="offset points", fontsize=8,
                            color="#333", va="center")
                ax.set_title(f"{p}: " + ("births (solid) and conceptions (dashed), running total" if row == 0 else
                                         "deaths (solid) and deaths of hunger (dashed), running total"), fontsize=10)
    for row in axes:
        for ax in row:
            ax.yaxis.set_major_locator(MaxNLocator(integer=True))
            ax.grid(axis="y", color="#e6e6e6", lw=0.8)
            for sp in ("top", "right"):
                ax.spines[sp].set_visible(False)
            ax.tick_params(labelsize=7.5, colors="#555")
            ax.set_xlim(0, 66)
            ax.set_ylim(bottom=0)
            ax.legend(fontsize=7, frameon=False, loc="upper left")
    for ax in axes[1]:
        ax.set_xlabel("day", fontsize=8)
    fig.suptitle("Narrowdale, Opus heads (rest Haiku) against Haiku, swapped: births and deaths over time (runs 7 and 8)", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "narrowdale_heads_pair_life.png"), dpi=130)


def food_chart(data):
    """Food each people holds at dawn (food value of goods in its households' hands and buildings; marchwater_charts.series), and
    per person alive, for the swap pair only (Zach, 12 Dec: "the food over time charts for opus heads v haiku")."""
    fig, axes = plt.subplots(2, 2, figsize=(13, 7.5), sharex=True)
    for col, p in enumerate(M.PEOPLES):
        for row, key in enumerate(("food", "per")):
            ax = axes[row][col]
            for run in PAIR:
                s, setup = data[run][p], RUNS[run][p]
                y = s["food"] if key == "food" else [f / a if a else None for f, a in zip(s["food"], s["alive"])]
                ax.plot(s["day"], y, color=COL[setup], lw=2.2, label=f"{setup} ({SHORT[run]})")
                last = next((v for v in reversed(y) if v is not None), None)
                if last is not None:
                    xl = max(d for d, v in zip(s["day"], y) if v is not None)
                    ax.annotate(f"{setup} {last:.0f}", (xl, last), xytext=(4, 0), textcoords="offset points", fontsize=8,
                                color="#333", va="center")
            ax.set_title(f"{p}: " + ("food held at dawn (person-day rations)" if key == "food" else "food held per person alive"),
                         fontsize=10)
            ax.grid(axis="y", color="#e6e6e6", lw=0.8)
            for sp in ("top", "right"):
                ax.spines[sp].set_visible(False)
            ax.tick_params(labelsize=7.5, colors="#555")
            ax.set_xlim(0, 68)
            ax.set_ylim(bottom=0)
            if row == 1:
                ax.set_xlabel("day", fontsize=8)
            ax.legend(fontsize=7, frameon=False, loc="upper right")
    fig.suptitle("Narrowdale, Opus heads (rest Haiku) against Haiku, swapped: food over time (runs 7 and 8, plough fix from day 0)",
                 fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "narrowdale_heads_pair_food.png"), dpi=130)


if __name__ == "__main__":
    main()
