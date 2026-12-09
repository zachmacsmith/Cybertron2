"""Populations on the calibration set (OV-1, under WV-2): each calibration world's land is generated once, without people; then
several population arms are seeded into the same land as landgen seeds people (generate.build on the world and its settings, then
beds and stores), and each arm is read through the economy checks, livelihoods.fill and the gate check. The land is held fixed, so
what differs between arms is the people alone.

    python -m cybertron2.peoplegen.calibration [--workers 3] [--worlds w01,w02] [--seeds 1,2]

Writes proto/peoplegen/results/calibration_set.json and .md.
"""
from __future__ import annotations

import argparse
import collections
import contextlib
import copy
import io
import json
import multiprocessing as mp
import os
import statistics as st
import time

ARMS = {
    "forward": None,                                                     # the old generator, the comparison
    "backward": {"build": "backward"},                                   # the default mix
    "test_conditions": {"build": "backward", "forms": {"widow_alone": 3, "stem": 2, "three_generations": 2, "widower_children": 2,
                                                       "single_man": 2, "siblings": 1, "couple_old": 0.2, "couple_children": 0.8}},
    "old_society": {"build": "backward", "forms": {"couple_old": 0.35, "widow_alone": 0.15, "three_generations": 0.3,
                                                   "couple_children": 0.2}},
    "large_households": {"build": "backward", "size": [6, 9], "forms": {"couple_children": 0.6, "three_generations": 0.3,
                                                                         "stem": 0.1}},
}
OUT = os.path.join("proto", "peoplegen", "results")


def land(world_id, seed):
    from cybertron2.landgen import write as W
    from cybertron2.specs.calibration import make_calibration_worlds as CW
    wd = next(x for x in CW.WORLDS if x["id"] == world_id)
    spec = CW.spec_for(wd, seed)
    with contextlib.redirect_stdout(io.StringIO()):
        world, _, report = W.generate(copy.deepcopy(spec), None, people=False)
    return world, W._base_settings(spec, None), report, wd


def people(world, settings, seed, pop):
    """The people seeded as landgen seeds them (write.py's people step), into a copy of the land."""
    from cybertron2.engine import generate as GEN
    from cybertron2.landgen import write as W
    w = copy.deepcopy(world)
    base = W._merged_for_people(w, settings)
    if pop:
        base["population"] = copy.deepcopy(pop)
    built = GEN.build(base, seed)
    for k in ("agents", "tree", "history"):
        w[k] = built[k]
    w["generated"] = {**(w.get("generated") or {}), "people": built.get("generated")}
    for k in ("lines", "bounds", "sim"):
        w.pop(k, None)
    members = collections.Counter(a["household"] for a in w["agents"].values())
    for b in w["buildings"].values():                                   # as write.py: a bed each and one spare, stores for a week
        n = members.get(b.get("household"), 0)
        if (b.get("fittings") or {}).get("beds") and n:
            b["size"] = b["fittings"]["beds"] = max(4, n + 1)
            b["stock"] = {"grain": 8 * n, "beans": 2 * n, "timber": 8, "firewood": 6 * n}
    return w


def node_of_household(w):
    out = {}
    for b in w["buildings"].values():
        if b.get("household") and (b.get("fittings") or {}).get("beds"):
            out[b["household"]] = next((nid for nid, n in w["nodes"].items() if b["parcel"] in (n.get("parcels") or {})), None)
    return out


def measure(w):
    from cybertron2.engine import livelihoods as LV
    from cybertron2.landgen import economy as ECO
    from cybertron2.landgen import gate_check as GC
    A = w["agents"]
    T = {t["name"]: t for t in w.get("tree") or []}
    hh = collections.Counter(a["household"] for a in A.values())
    stages = collections.Counter(a["stage"] for a in A.values())
    village = node_of_household(w)
    grown = [n for n, a in A.items() if a["stage"] in ("youth", "adult", "elder")]

    def sibs(n):
        par = set((T.get(n) or {}).get("parents") or [])
        return {m for m in A if m != n and par & set((T.get(m) or {}).get("parents") or [])}

    kin_away = sum(1 for n in grown if any(village.get(A[m]["household"]) != village.get(A[n]["household"]) for m in sibs(n)))
    dead = [t for t in T.values() if t.get("died") is not None]
    kids = collections.Counter(p for t in T.values() for p in (t.get("parents") or [])[1:2])   # children per mother
    out = {"people": len(A), "households": len(hh), "sizes": sorted(hh.values()), "stages": dict(stages),
           "elders": stages.get("elder", 0), "tree": len(T), "dead": len(dead),
           "grown with a sibling in another village": round(kin_away / max(1, len(grown)), 3),
           "most children to one mother": max(kids.values()) if kids else 0,
           "origins": len({t.get("origin") for t in T.values() if t.get("origin")}),
           "foundings": ((w.get("generated") or {}).get("people") or {}).get("foundings")}
    out["economy failing"] = sorted(k for k, v in ECO.check(w).items() if not v["ok"])
    w2 = copy.deepcopy(w)
    w2["skills"] = {"depth": "full", "households": {h: {"livelihoods": ["farmer"]} for h in hh}}
    with contextlib.redirect_stdout(io.StringIO()):
        rep = LV.fill(w2)
        gc = GC.check(w2, probe=False)
    out["fill refused"] = rep["refused"]
    out["gate refuse"] = len(gc["refuse"])
    out["gate refuse by check"] = dict(collections.Counter(x["check"] for x in gc["refuse"]))
    out["gate warn"] = len(gc["warn"])
    out["carried crafts warned"] = sum(1 for x in gc["warn"] if "brought by marriage" in x["text"])
    out["refusals"] = [f"{x['check']}: {x['text'][:100]}" for x in gc["refuse"]]
    return out


def run_world(args):
    world_id, seed = args
    t0 = time.time()
    try:
        world, settings, report, wd = land(world_id, seed)
    except Exception as e:                                               # noqa: BLE001 (reported, not hidden)
        return {"world": world_id, "seed": seed, "land": f"error: {type(e).__name__}: {e}"[:200]}
    row = {"world": world_id, "name": wd["name"], "seed": seed, "land refused": report.get("refused"),
           "land seconds": round(time.time() - t0, 1), "arms": {}}
    for arm, pop in ARMS.items():
        t = time.time()
        try:
            w = people(world, settings, seed, pop)
            m = measure(w)
            m["seconds"] = round(time.time() - t, 2)
            row["arms"][arm] = m
        except Exception as e:                                           # noqa: BLE001
            row["arms"][arm] = {"error": f"{type(e).__name__}: {e}"[:300], "seconds": round(time.time() - t, 2)}
    return row


def summary(rows) -> str:
    L = ["# Populations on the calibration set (OV-1, WV-2)", "",
         "Each calibration world's land generated once without people; five population arms seeded into the same land as landgen "
         "seeds people; each read through the economy checks, livelihoods.fill (every household pinned a farmer, so the gate's "
         "livelihood checks are a common yardstick, not the worlds' own) and the gate check. Means over the worlds that built.", ""]
    L += ["| Arm | Built | People | Households | Elders | Grown with a sibling in another village | Economy checks failing | "
          "Gate refusals | Of them M1 | Carried crafts warned | Seconds |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for arm in ARMS:
        ok = [r["arms"][arm] for r in rows if "arms" in r and "error" not in r["arms"].get(arm, {"error": 1})]
        n = sum(1 for r in rows if "arms" in r)
        if not ok:
            L.append(f"| {arm} | 0 of {n} | | | | | | | | | |")
            continue
        mean = lambda k: round(st.mean(x[k] for x in ok), 2)
        L.append(f"| {arm} | {len(ok)} of {n} | {mean('people')} | {mean('households')} | {mean('elders')} | "
                 f"{mean('grown with a sibling in another village')} | {round(st.mean(len(x['economy failing']) for x in ok), 2)} | "
                 f"{mean('gate refuse')} | {round(st.mean(x['gate refuse by check'].get('M1', 0) for x in ok), 2)} | "
                 f"{mean('carried crafts warned')} | {round(st.mean(x['seconds'] for x in ok), 2)} |")
    errs = [(r["world"], r["seed"], arm, r["arms"][arm]["error"]) for r in rows if "arms" in r for arm in ARMS if "error" in r["arms"][arm]]
    L += ["", "## What failed to build", ""] + ([f"- {w} seed {s}, {a}: {e}" for w, s, a, e in errs] or ["- nothing"])
    L += ["", "## Economy checks failing, by arm (worlds)", ""]
    for arm in ARMS:
        c = collections.Counter(k for r in rows if "arms" in r for k in r["arms"].get(arm, {}).get("economy failing", []))
        L.append(f"- {arm}: " + (", ".join(f"{k} {v}" for k, v in c.most_common()) or "none"))
    L += ["", "## World by world", "", "| World | Seed | " + " | ".join(ARMS) + " |", "|---|---|" + "---|" * len(ARMS)]
    for r in rows:
        if "arms" not in r:
            L.append(f"| {r['world']} | {r['seed']} | {r.get('land')} |")
            continue
        cell = lambda m: ("error" if "error" in m else f"{m['people']}p {m['households']}h e{m['elders']} r{m['gate refuse']} "
                          f"ec{len(m['economy failing'])}")
        L.append(f"| {r['world']} {r['name']} | {r['seed']} | " + " | ".join(cell(r["arms"][a]) for a in ARMS) + " |")
    L += ["", "Cells: people (p), households (h), elders (e), gate refusals (r), economy checks failing (ec)."]
    return "\n".join(L) + "\n"


def main(argv=None):
    from cybertron2.specs.calibration import make_calibration_worlds as CW
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--worlds", default="")
    ap.add_argument("--seeds", default="1,2")
    a = ap.parse_args(argv)
    ids = [w["id"] for w in CW.WORLDS if not a.worlds or w["id"] in a.worlds.split(",")]
    jobs = [(i, int(s)) for i in ids for s in a.seeds.split(",")]
    with mp.get_context("fork").Pool(a.workers) as pool:
        rows = []
        for r in pool.imap(run_world, jobs):
            rows.append(r)
            print(r["world"], r["seed"], {k: ("error" if "error" in v else v["people"]) for k, v in (r.get("arms") or {}).items()},
                  flush=True)
    os.makedirs(OUT, exist_ok=True)
    json.dump(rows, open(os.path.join(OUT, "calibration_set.json"), "w"), indent=1, default=str)
    open(os.path.join(OUT, "calibration_set.md"), "w").write(summary(rows))
    print(os.path.join(OUT, "calibration_set.md"))


if __name__ == "__main__":
    main()
