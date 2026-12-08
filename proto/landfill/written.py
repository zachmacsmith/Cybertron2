"""An independent check of the prototype's siting (WV-5, the over-fitting audit): is a fact the fill counts as met on the land's cells
still there in the world the engine runs, the place's written parcels?

The fill judges a fact by `fill.fact_mask`, the same predicate it searched and repaired against (a fen is "met" when 25 fen cells lie
within the reach), so its 267 of 270 is partly its own objective graded. Here each place is pinned at the fill's site (`at`, within
0.3 km) with the pins today's words can carry (resources, on), the generator's own allocator (`settle.settle`) sizes and lays its
parcels, and each fact is read from those parcels: the ground a livelihood would work. Today's pins are put through the same reading.

    python3 -m proto.landfill.written [configurations ...]     -> proto/landfill/results/written.json
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import sys

from cybertron2.landgen import settle as ST, vocab as V
from proto.landfill import battery as B, fill as FL

HERE = os.path.dirname(os.path.abspath(__file__))
SETS = ["river and salt", "copper and grain", "fen and downs", "lake and woods"]


def evidence(s, fact) -> bool | None:
    """Whether a settlement's written parcels carry the ground the fact is for (None: not read here)."""
    ps = s.parcels
    cov = {p.cover for p in ps}
    ter = {p.terrain for p in ps}
    if fact in ("fishes", "lake", "on river", "on big river", "mill site"):
        return "water" in cov
    if fact == "salt marsh":
        return "saltmarsh" in cov
    if fact == "fen":
        return "fen" in cov
    if fact == "woods":
        return "forest" in cov
    if fact == "downs":
        return bool(ter & {"chalk down", "upland pasture", "moor"}) or "moor" in cov
    if fact == "copper":
        return bool(s.facts.get("mine_copper"))
    if fact == "stone":
        return bool(s.facts.get("mine_stone")) or "rock" in cov
    if fact == "in the hills":
        return "hills" in ter
    return None


def pins_for(st_places):
    out = {}
    for n, p in st_places.items():
        pin = {}
        for f in p.get("must", []):
            if f in B.PIN:
                k, v = B.PIN[f]
                if k in ("resources", "has"):
                    if k == "resources":
                        pin.setdefault(k, []).append(v)
                elif k == "on" and "on" not in pin and v != "sea":
                    pin[k] = v
        out[n] = pin
    return out


def read(L, conf, places, st_places):
    with contextlib.redirect_stdout(io.StringIO()):
        setts = ST.lay_out(L, conf, {}, ST.sites(L, conf, places))
    by = {s.key: s for s in setts}
    return {f"{n}:{f}": evidence(by[n], f) for n, p in st_places.items() for f in p.get("must", [])}


def one(job):
    configuration, seed, name = job
    st = B.SETS[name]
    out = {"configuration": configuration, "seed": seed, "set": name}
    try:                                                    # the fill's sites, through the allocator
        r = FL.fill(configuration, seed, st["places"], st["pairs"])
        out["fill_ok"] = r["ok"]
        if r["ok"]:
            conf, prims = FL.base_conf(configuration, seed)
            L = FL.land(conf, seed, prims + r["added"])
            places = pins_for(st["places"])
            for n, (rr, cc) in r["sites"].items():
                places[n]["at"] = [float(L.g.x[rr, cc]), float(L.g.y[rr, cc])]
                places[n]["within"] = 0.3
            conf2 = dict(conf, settlements=len(places), spacing_km=r["spacing"] - 0.5)
            out["fill_cells"] = r["met"]
            out["fill_written"] = read(L, conf2, places, st["places"])
    except ST.Refused as e:
        out["fill_written"] = {"refused": str(e)[:200]}
    except Exception as e:
        out["fill_written"] = {"error": repr(e)[:200]}
    try:                                                    # today's pins, the same reading
        conf, prims = FL.base_conf(configuration, seed)
        t = B.today(configuration, seed, st)
        out["today_cells"] = t.get("met")
        if not t.get("refused") and "error" not in t:
            places = pins_for(st["places"])
            for a, b_, lo, hi in st["pairs"]:
                places[b_]["days_out"] = {"from": a, "days": 1}
            kinds = {p_["kind"] for p_ in prims}
            if any("by the sea" in p.get("must", []) or "salt marsh" in p.get("must", []) for p in st["places"].values()) \
                    and not kinds & {"sea", "coast"}:
                prims.append({"kind": "coast", "name": "coast", "side": "west", "at": 0.12})
            if any("in the hills" in p.get("must", []) for p in st["places"].values()) and not kinds & {"ridge", "massif", "plateau", "ring"}:
                prims.append({"kind": "massif", "name": "hills", "at": [0.72, 0.62], "r": 0.22, "height": 340})
            L = FL.land(conf, seed, prims)
            out["today_written"] = read(L, dict(conf, settlements=len(places)), places, st["places"])
        else:
            out["today_written"] = {"refused": True}
    except ST.Refused as e:
        out["today_written"] = {"refused": str(e)[:200]}
    except Exception as e:
        out["today_written"] = {"error": repr(e)[:200]}
    print(configuration, seed, name, "fill cells", sum((out.get("fill_cells") or {}).values()), "written",
          {k: v for k, v in (out.get("fill_written") or {}).items() if v is not True}, flush=True)
    return out


if __name__ == "__main__":
    import multiprocessing as mp
    confs = sys.argv[1:] or sorted(V.CONFIGS)
    jobs = [(c, 1, n) for c in confs for n in SETS]
    with mp.Pool(3) as pool:
        res = pool.map(one, jobs, chunksize=1)
    json.dump(res, open(os.path.join(HERE, "results", "written.json" if len(confs) > 2 else "written_some.json"), "w"), indent=1)
