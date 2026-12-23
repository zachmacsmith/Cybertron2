"""Wealdmarch runs 10 to 13: do the Sonnet-headed peoples try for children and pair up more, and who dies (Zach, 23 Dec: "The sonnets
are fighting the deaths so fast? Are they much more aggressive with trying and pairing up?"). For each people of each run, from the
run's own records (turns.jsonl: every action each person chose, the evening talk replies included; days.jsonl: the night's
conceptions, births, deaths; run.db events: each death's words; the last checkpoint: sex, birth day, partner):

- tries: "try" actions (each partner names the other; counted once for each woman who tried on a day), by whether the woman or her
  partner was a head; women who tried; conceptions per woman-try;
- pairings: "partner" actions taken and couples standing at the last checkpoint;
- births, and deaths split into children born in the run (with their age at death) and everyone else; of hunger.

    python3 docs/review/40_bicultural/weald56_pairing.py      (prints a table; writes weald56_pairing.json)
"""
import collections
import json
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = "/home/user/mono1"
sys.path.insert(0, "/home/user/Cybertron2")
from cybertron2.engine import journal as JN  # noqa: E402

RUNS = {
    "wealdmarch_10_ash-heads-opus55_reed-heads-opus56": {"Ashfolk": "Opus 5.5", "Reedfolk": "Opus 5.6"},
    "wealdmarch_12_ash-heads-opus56_reed-heads-opus55": {"Ashfolk": "Opus 5.6", "Reedfolk": "Opus 5.5"},
    "wealdmarch_11_ash-heads-sonnet56_reed-heads-sonnet55": {"Ashfolk": "Sonnet 5.6", "Reedfolk": "Sonnet 5.5"},
    "wealdmarch_13_ash-heads-sonnet55_reed-heads-sonnet56": {"Ashfolk": "Sonnet 5.5", "Reedfolk": "Sonnet 5.6"},
}


def actions(t):
    out = list(t.get("plan") or [])
    for w in t.get("talk") or []:
        r = w.get("reply")
        if isinstance(r, dict):
            out += r.get("actions") or []
    return [a for a in out if isinstance(a, dict)]


def one(run, heads, upto):
    path = os.path.join(ROOT, run)
    spec = json.load(open(os.path.join(path, "run.json")))["spec"]
    people_of = {h: p for p in ("Ashfolk", "Reedfolk") for h in spec["peoples"][p]}
    hh, model = {}, {}
    tries = collections.defaultdict(set)          # (day, woman) -> partners
    partner_acts = collections.Counter()
    head_try = collections.Counter()
    for line in open(os.path.join(path, "turns.jsonl")):
        try:
            t = json.loads(line)
        except ValueError:
            continue
        if t["day"] > upto:
            continue
        hh[t["agent"]], model[t["agent"]] = t["household"], t["model"]
        for a in actions(t):
            if a.get("do") == "try" and a.get("with"):
                tries[(t["day"], t["agent"])].add(a["with"])
            if a.get("do") == "partner":
                partner_acts[people_of.get(t["household"])] += 1
    db = sqlite3.connect(os.path.join(path, "run.db"))
    step = db.execute("select step from checkpoints where step like ? order by rowid desc limit 1", (f"d{upto}.%",)).fetchone() \
        or db.execute("select step from checkpoints order by rowid desc limit 1").fetchone()
    w = JN.checkpoint(os.path.join(path, "run.db"), step[0])["world"]
    P = w["people"]
    days = [json.loads(x) for x in open(os.path.join(path, "days.jsonl"))]
    born_day, mother = {}, {}
    for d in days:
        for b in (d.get("life") or {}).get("births") or []:
            born_day[b["child"]], mother[b["child"]] = d["day"], b["mother"]

    def people(n):
        if n in hh:
            return people_of.get(hh[n])
        if n in mother:
            return people(mother[n])
        return None
    out = {p: collections.Counter() for p in ("Ashfolk", "Reedfolk")}
    women_tried = {p: set() for p in out}
    for (day, n), withs in tries.items():
        if (P.get(n) or {}).get("sex") != "f" or not people(n):
            continue
        p = people(n)
        out[p]["woman-tries"] += 1
        women_tried[p].add(n)
        if "haiku" not in model.get(n, "haiku") or any("haiku" not in model.get(m, "haiku") for m in withs):
            out[p]["tries with a head"] += 1
    for d in days:
        if d["day"] > upto:
            continue
        life = d.get("life") or {}
        for m in life.get("conceived") or []:
            if people(m):
                out[people(m)]["conceived"] += 1
        for b in life.get("births") or []:
            if people(b["mother"]):
                out[people(b["mother"])]["births"] += 1
    ages = {p: [] for p in out}
    for day, target, text in db.execute("select day, target, text from events where kind='death'"):
        p = people(target)
        if not p or day > upto:
            continue
        out[p]["deaths"] += 1
        out[p]["of hunger"] += "hunger" in text
        if target in born_day:
            out[p]["deaths of run-born"] += 1
            out[p]["run-born of hunger"] += "hunger" in text
            ages[p].append(day - born_day[target])
    for n, x in P.items():
        if x.get("alive") and x.get("sex") == "f" and x.get("partner") and people(n):
            out[people(n)]["couples standing"] += 1
        if x.get("alive") and people(n):
            out[people(n)]["alive"] += 1
            out[people(n)]["adult women alive"] += x.get("sex") == "f" and x.get("stage") in ("adult", "youth")
    for p in out:
        out[p]["partner acts"] = partner_acts[p]
        out[p]["women who tried"] = len(women_tried[p])
        a = sorted(ages[p])
        out[p]["median age at death of run-born"] = a[len(a) // 2] if a else None
    return {p: {"heads": heads[p], **dict(out[p])} for p in out}


def main():
    upto = min(json.loads(open(os.path.join(ROOT, r, "days.jsonl")).readlines()[-1])["day"] for r in RUNS)
    res = {run: one(run, heads, upto) for run, heads in RUNS.items()}
    json.dump({"day": upto, "runs": res}, open(os.path.join(HERE, "weald56_pairing.json"), "w"), indent=1)
    keys = ("alive", "adult women alive", "couples standing", "partner acts", "women who tried", "woman-tries", "tries with a head",
            "conceived", "births", "deaths", "of hunger", "deaths of run-born", "run-born of hunger", "median age at death of run-born")
    print(f"all runs up to day {upto}")
    print("run/people/heads | " + " | ".join(keys))
    for run, r in res.items():
        for p, x in r.items():
            print(f"{run[:13]} {p} {x['heads']} | " + " | ".join(str(x.get(k, 0)) for k in keys))


if __name__ == "__main__":
    main()
