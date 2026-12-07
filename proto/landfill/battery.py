"""The prototype's sweep (W-114): stated worlds over the generator's 18 configurations and 3 seeds, met by fill (sites, then local
land control points) and by today's pins (settle.choose_sites with write.py's word primitives), side by side.

    python3 -m proto.landfill.battery [jobs]      -> proto/landfill/results/battery.json
"""
from __future__ import annotations

import json
import os
import sys
import time

import numpy as np

from cybertron2.landgen import settle as ST, vocab as V, field as F, physical as P, macro as M
from proto.landfill import fill as FL

# the stated worlds, each modelled on a kind of world that has been built by hand (02zzzo_landfill/patch_scripts.md)
SETS = {
    "none": {"places": {"A": {}, "B": {}, "C": {}, "D": {}}, "pairs": []},
    "river and salt": {"places": {"A": {"must": ["on big river", "fishes"]}, "B": {"must": ["by the sea", "salt marsh"]},
                                  "C": {"lean": ["rich soil"]}, "D": {}}, "pairs": [("A", "B", 8.0, 24.0)]},
    "copper and grain": {"places": {"A": {"must": ["copper", "in the hills"]}, "B": {"must": ["mill site"], "lean": ["rich soil"]},
                                    "C": {"must": ["woods"]}, "D": {}}, "pairs": [("A", "C", 8.0, 24.0)]},
    "fen and downs": {"places": {"A": {"must": ["fen", "fishes"]}, "B": {"must": ["downs"]}, "C": {"must": ["mill site", "on river"]},
                                 "D": {"must": ["stone"]}}, "pairs": []},
    "lake and woods": {"places": {"A": {"must": ["lake"]}, "B": {"must": ["woods"]}, "C": {"must": ["on big river"]},
                                  "D": {"must": ["copper"]}}, "pairs": []},
}

PIN = {"on big river": ("on", "big river"), "on river": ("on", "river"), "fishes": ("on", "river"), "by the sea": ("on", "sea"),
       "copper": ("resources", "copper"), "stone": ("resources", "stone"), "in the hills": ("terrain", "hills"),
       "mill site": ("has", "mill site"), "lake": ("on", "lake")}


def today(configuration, seed, st):
    """Today's pins for the same statement: what is expressible, sited by settle.choose_sites on a land with write.py's word
    primitives. Returns whether it was refused, which facts could not be said, and which facts the chosen sites meet."""
    conf, prims = FL.base_conf(configuration, seed)
    places, unsaid = {}, []
    for n, p in st["places"].items():
        pin = {}
        for f in p.get("must", []):
            if f not in PIN:
                unsaid.append(f)
                continue
            k, v = PIN[f]
            if k in ("resources", "has"):
                pin.setdefault(k, []).append(v)
            elif k in pin:                                  # one `on` a place: the first said
                unsaid.append(f)
            else:
                pin[k] = v
        if "rich soil" in p.get("lean", []):
            pin["soil"] = "rich"
        places[n] = pin
    for a, b, lo, hi in st["pairs"]:
        places[b]["days_out"] = {"from": a, "days": 1}
    kinds = {p_["kind"] for p_ in prims}
    pins = list(places.values())
    if any(p_.get("on") == "sea" for p_ in pins) and not kinds & {"sea", "coast"}:
        prims.append({"kind": "coast", "name": "coast", "side": "west", "at": 0.12})
    if any(p_.get("terrain") == "hills" for p_ in pins) and not kinds & {"ridge", "massif", "plateau", "ring"}:
        prims.append({"kind": "massif", "name": "hills", "at": [0.72, 0.62], "r": 0.22, "height": 340})
    L = FL.land(conf, seed, prims)
    conf2 = dict(conf, settlements=len(places))
    try:
        chosen = dict(ST.choose_sites(L, conf2, places))
    except ST.Refused as e:
        return {"refused": str(e)[:160], "unsaid": unsaid}
    met = {}
    for n, p in st["places"].items():
        for f in p.get("must", []):
            r, c = chosen[n]
            met[f"{n}:{f}"] = bool(FL.fact_mask(L, f)[r, c])
    return {"refused": None, "unsaid": unsaid, "met": met, "all_met": all(met.values())}


def one(job):
    configuration, seed, name = job
    st = SETS[name]
    t = time.time()
    out = {"configuration": configuration, "seed": seed, "set": name}
    try:
        out["today"] = today(configuration, seed, st)
    except Exception as e:
        out["today"] = {"error": repr(e)[:200]}
    try:
        r = FL.fill(configuration, seed, st["places"], st["pairs"])
        r.pop("sites", None)
        out["fill"] = r
    except Exception as e:
        import traceback
        out["fill"] = {"error": traceback.format_exc()[-400:]}
    out["s"] = round(time.time() - t, 1)
    print(configuration, seed, name, "today:", "refused" if out["today"].get("refused") else out["today"].get("all_met"),
          "fill:", out["fill"].get("ok"), out["fill"].get("rounds"), out["s"], flush=True)
    return out


if __name__ == "__main__":
    import multiprocessing as mp
    out_p = os.path.join(os.path.dirname(__file__), "results", "battery.json")
    if len(sys.argv) > 1 and sys.argv[1] == "rerun":                    # only the rows fill refused, after a fix to fill.py
        rows = json.load(open(out_p))
        bad = [(r["configuration"], r["seed"], r["set"]) for r in rows if r["fill"].get("ok") is not True]
        with mp.Pool(4) as pool:
            new = {(r["configuration"], r["seed"], r["set"]): r for r in pool.map(one, bad, chunksize=1)}
        rows = [new.get((r["configuration"], r["seed"], r["set"]), r) for r in rows]
        json.dump(rows, open(out_p, "w"), indent=1)
        sys.exit(0)
    jobs = [(c, s, n) for c in sorted(V.CONFIGS) for s in (1, 2, 3) for n in SETS]
    if len(sys.argv) > 2:
        jobs = jobs[: int(sys.argv[2])]
    with mp.Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as pool:
        res = pool.map(one, jobs, chunksize=1)
    os.makedirs(os.path.join(os.path.dirname(__file__), "results"), exist_ok=True)
    json.dump(res, open(os.path.join(os.path.dirname(__file__), "results", "battery.json"), "w"), indent=1)
