"""Where the Reedfolk's food came from in Wealdmarch runs 10 to 13 (Zach, 23 Dec: "The reedfolk opus 5.6 models have an immensely
higher quantity of food... where from?"). For each run's Reedfolk (and Ashfolk, for reference): food held at chosen dawns, in the
charts' meal units (marchwater_charts.FOOD, counted as marchwater_charts.series counts it), split by item and by household; and from
turns.jsonl, the harvest and food-getting acts each people chose up to the last common day (reap, fish, hunt, milk, slaughter and the
rest), by whether a head or a Haiku member chose them.

    python3 docs/review/40_bicultural/weald56_food_sources.py      (prints; writes weald56_food_sources.json)
"""
import collections
import json
import os
import sqlite3
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.argv = sys.argv[:1]
import marchwater_charts as M  # noqa: E402
import weald56_paused as W  # noqa: E402

ROOT = "/home/user/mono1"
DAYS = (8, 12, 40, 45, 64)
FOODISH = ("reap", "harvest", "fish", "net", "trap", "snare", "hunt", "milk", "slaughter", "butcher", "gather", "forage", "glean",
           "dig", "bake", "smoke", "dry", "salt", "thresh", "mill", "cheese", "sow", "plough", "weed", "hoe", "manure", "dung")


def holdings(path, day, people_of):
    db = sqlite3.connect(f"file:{os.path.join(path, 'run.db')}?mode=ro", uri=True)
    row = db.execute("select z from checkpoints where step=? order by rowid desc limit 1", (f"d{day}.dawn",)).fetchone()
    if not row:
        return None
    w = json.loads(zlib.decompress(row[0]))["world"]
    hh_of = {m: iid for iid, inst in w["institutions"].items() if inst.get("kind") == "household" for m in inst.get("members") or []}
    bhh = {}
    for c in (w.get("claims") or {}).values():
        t = c.get("thing") or []
        if len(t) == 2 and t[0] == "building" and c.get("grounds") not in ("granted", "disputed") and c.get("claimant") in w["institutions"]:
            if c.get("until") is None or c["until"] >= w.get("day", 0):
                bhh.setdefault(t[1], c["claimant"])
    out = {p: {"item": collections.Counter(), "household": collections.Counter()} for p in ("Ashfolk", "Reedfolk")}
    for c in w["containers"].values():
        if c.get("kind") == "carcass":
            continue
        hh = hh_of.get(c.get("of")) if c.get("kind") == "hands" else bhh.get(c.get("of"))
        p = people_of.get(hh)
        if not p:
            continue
        for i, q in (c.get("goods") or {}).items():
            v = M.FOOD.get(i, 0.0) * float(q or 0)
            if v:
                out[p]["item"][i] += v
                out[p]["household"][hh] += v
    return out


def acts(path, people_of, upto):
    out = {p: collections.Counter() for p in ("Ashfolk", "Reedfolk")}
    for line in open(os.path.join(path, "turns.jsonl")):
        try:
            t = json.loads(line)
        except ValueError:
            continue
        if t["day"] > upto:
            continue
        p = people_of.get(t["household"])
        if not p:
            continue
        who = "head" if "haiku" not in t["model"] else "member"
        seq = list(t.get("plan") or []) + [a for w in t.get("talk") or [] if isinstance(w.get("reply"), dict)
                                           for a in (w["reply"].get("actions") or [])]
        for a in seq:
            do = (a.get("do") or "") if isinstance(a, dict) else ""
            if any(do.startswith(k) or k in do for k in FOODISH):
                out[p][(do, who)] += 1
    return out


def main():
    res = {}
    upto = min(json.loads(open(os.path.join(ROOT, r, "days.jsonl")).readlines()[-1])["day"] for r in W.RUNS)
    for run, (short, _, heads) in W.RUNS.items():
        path = os.path.join(ROOT, run)
        spec = json.load(open(os.path.join(path, "run.json")))["spec"]
        people_of = {h: p for p in ("Ashfolk", "Reedfolk") for h in spec["peoples"][p]}
        H = {d: holdings(path, d, people_of) for d in DAYS if d <= upto}
        A = acts(path, people_of, upto)
        res[run] = {"heads": heads, "holdings": {d: {p: {k: dict(v[k].most_common()) for k in v} for p, v in h.items()}
                                                 for d, h in H.items() if h},
                    "acts": {p: {f"{k[0]}|{k[1]}": n for k, n in c.most_common()} for p, c in A.items()}}
        for p in ("Reedfolk", "Ashfolk"):
            print(f"\n== {short} {p}, {heads[p]} heads")
            for d, h in H.items():
                if h:
                    tot = sum(h[p]["item"].values())
                    top = ", ".join(f"{i} {v:.0f}" for i, v in h[p]["item"].most_common(5))
                    hh = ", ".join(f"{k} {v:.0f}" for k, v in h[p]["household"].most_common(4))
                    print(f"  day {d}: {tot:.0f}  items: {top}  | households: {hh}")
            c = A[p]
            byact = collections.Counter()
            for (do, who), n in c.items():
                byact[do] += n
            print("  acts to day", upto, ":", ", ".join(f"{k} {n} (head {c[(k, 'head')]})" for k, n in byact.most_common(10)))
    json.dump(res, open(os.path.join(HERE, "weald56_food_sources.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
