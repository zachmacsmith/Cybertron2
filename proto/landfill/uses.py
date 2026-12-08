"""Superseded 8 Dec 2026: built into the generator as cybertron2/landgen/living.py (WV-8 A3). Kept as the prototype measured.

The use stage, first part (WV-4 §5 stage 5, §10 step 2): livelihoods drawn for a generated world's households from the land and
from what the places need of each other, then `livelihoods.fill`, then the run gate. Prototype: changes nothing in cybertron2/.

Today the generator gives every household the same farming template and no livelihood row, and `livelihoods.fill` skips a household
it is not given ("the generator's draw by village_mix is landgen's, step 3"), so a generated world refuses its own run gate (P3 on
every household, M6 on every trap-setter, P21). Here:

- a village affords the built livelihoods whose `fits` its parcels meet (covers, a brine spring, a mill site, a track);
- each village's first household takes its food living (farmer on field, else herder, fisher, hunter); the others are drawn, one at a
  time, to meet the most unmet needs within a day (the rows' `depends.needs`, and the gate's needs as needs: M6's maker of the gear a
  craft sets), never two of one living in a village, chokepoint holdings first, a keyed draw on ties;
- a household drawn to a living other than farming keeps farming as its second trade where it holds a field (the template's crafts);
- needs still unmet are reported, with the lever the ladder would try next (§6: a link, a livelihood the land affords elsewhere, the
  land) and never dropped.

    python3 -m proto.landfill.uses [configuration seed ...]     (a world each, generated with people: about a minute each)
"""
from __future__ import annotations

import contextlib
import copy
import hashlib
import io
import json
import os
import sys

from cybertron2.engine import livelihoods as LV
from cybertron2.landgen import gate_check as GC, gates as G

HERE = os.path.dirname(os.path.abspath(__file__))
FOOD = ("farmer", "herder", "fisher", "hunter")
NOT_DRAWN = {"cottager", "trader"}          # a fallback and a carrier: not land livings (QV-8: drawn only if stated)


def _key(*parts) -> float:
    return int(hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


def villages(world) -> dict:
    """{node: [household]} from the houses' parcels."""
    p2n = {pid: nid for nid, nd in world["nodes"].items() for pid in (nd.get("parcels") or {})}
    out = {}
    for b in (world.get("buildings") or {}).values():
        if b.get("household"):
            out.setdefault(p2n[b["parcel"]], [])
            if b["household"] not in out[p2n[b["parcel"]]]:
                out[p2n[b["parcel"]]].append(b["household"])
    return {k: sorted(v) for k, v in sorted(out.items())}


def within_a_day(world) -> dict:
    """{node: {nodes within a day by road}} (a road of 1 day or less), itself included."""
    out = {nid: {nid} for nid in world["nodes"]}
    for a, b, days, *_ in world.get("roads") or []:
        if float(days) <= 1:
            out[a].add(b)
            out[b].add(a)
    return out


def affords(world, nid) -> list:
    """The built livelihoods a village's land fits (the rows' `fits`). A mill site is read as a parcel on a river (the parcels carry
    `land.river`); the prototype's reading, named as one."""
    ps = (world["nodes"][nid].get("parcels") or {}).values()
    covers = {p["cover"] for p in ps}
    springs = {p.get("spring") for p in ps}
    river = any((p.get("land") or {}).get("river") not in (None, "none") for p in ps)
    out = []
    for lv, row in LV.ROWS.items():
        if row.get("status") != "built" or lv in NOT_DRAWN:
            continue
        f = row["fits"]
        ok = bool(covers & set(f.get("covers") or [])) or (f.get("spring") and f["spring"] in springs) \
            or (f.get("mill_site") and river)
        if ok:
            out.append(lv)
    return out


def makers(craft) -> list:
    """The livelihoods whose crafts include `craft` at broad or capable (who can make a gear)."""
    return [lv for lv, r in LV.ROWS.items() if r.get("status") == "built" and lv not in NOT_DRAWN
            and (craft in r.get("broad", []) or craft in r.get("capable", []))]


def needs_of(world, vil, livs, known=None) -> dict:
    """{(node, need): [households]}: what each household needs within a day. The rows' needs, and the gate's: M6, the maker of the
    gear a craft the household knows sets (a trap-setter needs a trap-maker: 'traps' given by the livelihoods that make them)."""
    from cybertron2.engine.gear import craft_of
    out = {}
    for nid, hhs in vil.items():
        for hh in hhs:
            for lv in livs.get(hh, []):
                for g in LV.ROWS[lv]["depends"]["needs"]:
                    out.setdefault((nid, g), []).append(hh)
            kn = (known or {}).get(hh) or {t for n, a in world["agents"].items() if a.get("household") == hh
                                            for t in (a.get("knows") or {})}
            for tech, item in G.GEAR_OF.items():
                if tech in kn and craft_of(item):
                    out.setdefault((nid, "gear:" + craft_of(item)), []).append(hh)
    return out


def gives(lv) -> set:
    r = LV.ROWS[lv]
    return set(r["depends"]["gives"]) | {"gear:" + c for c in r.get("broad", []) + r.get("capable", [])}


def draw(world, seed=0, known=None, banned=()) -> tuple[dict, dict]:
    """{household: [livelihoods]} and the report: for each village what it affords and drew, and every need with its maker in reach
    or the gap with the next lever."""
    vil = villages(world)
    reach = within_a_day(world)
    aff = {nid: [lv for lv in affords(world, nid) if (nid, lv) not in banned] for nid in vil}
    livs = {}
    for nid, hhs in vil.items():                                    # the food living first
        food = next((lv for lv in FOOD if lv in aff[nid]), None)
        if food:
            livs[hhs[0]] = [food]
    while True:                                                     # then the rest, one household at a time, most needs met first
        need = needs_of(world, vil, livs, known)
        open_ = {(nid, g) for (nid, g) in need if not any(g in gives(lv) for m in reach[nid] for hh in vil.get(m, [])
                                                               for lv in livs.get(hh, [])[:1])}
        best = None
        for nid, hhs in vil.items():
            free = [hh for hh in hhs if hh not in livs]
            if not free:
                continue
            here = {livs[h][0] for h in hhs if h in livs}
            for lv in aff[nid]:
                if lv in here:
                    continue
                met = sum(len(need[(m, g)]) for (m, g) in open_ if nid in reach[m] and g in gives(lv))
                chk = any(LV.HOLDINGS[k]["chokepoint"] for k in (LV.ROWS[lv]["capital"].get("likely") or []) if k in LV.HOLDINGS)
                near = any(livs.get(h, [None])[0] == lv for m in reach[nid] for h in vil.get(m, []))   # one in reach already
                sc = (met, not near, chk, _key(seed, nid, lv))
                if best is None or sc > best[0]:
                    best = (sc, nid, free[0], lv)
        if best is None:
            break
        _, nid, hh, lv = best
        livs[hh] = [lv]
    for nid, hhs in vil.items():                                    # a household not farming keeps farming second where it holds a field
        for hh in hhs:
            if hh not in livs:
                livs[hh] = ["cottager"]
            fields = LV._held_parcels(world, hh, "field")
            if livs[hh][0] != "farmer" and fields:
                livs[hh].append("farmer")
    need = needs_of(world, vil, livs, known)
    gaps = []
    for (nid, g), hhs in sorted(need.items()):
        if any(g in gives(lv) for m in reach[nid] for hh in vil.get(m, []) for lv in livs.get(hh, [])):
            continue
        could = sorted({m for m in vil if any(g in gives(lv) for lv in aff[m])})
        lever = ("a link to " + ", ".join(could) + " (more than a day now)") if could else \
            ("a livelihood the land affords nowhere: the land (a must) or report (a lean)")
        gaps.append({"village": nid, "need": g, "households": hhs, "next lever": lever})
    rep = {"affords": aff, "drew": livs, "gaps": gaps}
    return livs, rep


def draw_twice(world, seed=0, banned=()):
    """The draw, then again with the crafts each household holds in the built world after the fill (every person sets traps at
    `known` once the world is built: the needs a gate reads are the built world's, not the spec's)."""
    livs, _ = draw(world, seed, banned=banned)
    w2 = copy.deepcopy(world)
    apply(w2, livs)
    from cybertron2.engine.world import World
    with contextlib.redirect_stdout(io.StringIO()):
        built = World(copy.deepcopy(w2))                            # crafts the world gives at its build (every person sets traps)
    known = {}
    for n, a in w2["agents"].items():
        if a.get("household"):
            known.setdefault(a["household"], set()).update(t for t, r in (built.s["know"].get(n) or {}).items()
                                                          if (r or {}).get("level") in G.LEVELS)
    return draw(world, seed, known, banned)


def loop(world, seed=0, rounds=4):
    """The gate inside the loop (§8): draw, fill and gate; a household refused by P3 or M1 (its living's inputs or land not within a
    day: a fact of the ground and the stores, which no living drawn elsewhere changes) bans its core living in its village, with the
    gate's reason, and the draw is made again. Stops when the gate passes or nothing new is banned. Returns the filled world, the
    draw's report, the last gate, and the log of bans."""
    vil = villages(world)
    where = {hh: nid for nid, hhs in vil.items() for hh in hhs}
    banned, log = {}, []
    for rnd in range(rounds):
        livs, rep = draw_twice(world, seed, banned)
        w = copy.deepcopy(world)
        fr = apply(w, livs)
        g = gate(w, probe=False)
        new = {}
        for x in g["refuse_raw"]:
            hh = x.get("who")
            if x["check"] in ("P3", "M1") and hh in livs and livs[hh][0] not in FOOD[:1]:
                new.setdefault((where[hh], livs[hh][0]), x["check"] + " " + x["text"][:120])
        log.append({"round": rnd, "drew": livs, "refuse": g["refuse"], "banned": {f"{k[0]}:{k[1]}": v for k, v in new.items()}})
        if g["verdict"] == "pass" or not new:
            break
        banned.update(new)
    g = gate(w)                                                     # the last, with M8
    return w, rep, g, log, fr


def apply(world, livs) -> dict:
    """The draw as the households' pins, `livelihoods.fill`, and the beliefs view (P21: the writer's default). Returns fill's report."""
    sk = world.setdefault("skills", {})
    sk.setdefault("households", {})
    for hh, lv in livs.items():
        sk["households"].setdefault(hh, {})["livelihoods"] = lv
    world["view"] = "beliefs"
    with contextlib.redirect_stdout(io.StringIO()):
        return LV.fill(world, sk, seed=world.get("generated", {}).get("seed", 0))


def gate(world, probe=True) -> dict:
    """The run gate at the start. probe=False leaves out M8 (each make tried on a deep copy of the world, per village: nearly all of
    the gate's time, and report-level, a check on the code not the world): the loop's rounds run without it, the last with it."""
    keep = G.probe_making
    if not probe:
        G.probe_making = lambda w: []
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            g = GC.at_start(copy.deepcopy(world))
    finally:
        G.probe_making = keep
    count = lambda xs: dict(sorted({x["check"]: sum(1 for y in xs if y["check"] == x["check"]) for x in xs}.items()))
    return {"verdict": g["verdict"], "refuse": count(g["refuse"]), "warn": count(g["warn"]), "refuse_raw": g["refuse"],
            "refuse_text": [f"{x['check']} {x['text'][:140]}" for x in g["refuse"]]}


def one(cs) -> dict:
    conf, seed = cs
    from cybertron2.landgen import write as W
    spec = {"generate": {"seed": seed, "configuration": conf}, "agents": {}, "days": 32, "calendar": {"season_days": 8},
            "climate": {"era": "steady"}, "packs": ["wild"]}
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            world, _, _ = W.generate(spec, "x.yaml", people=True, describe=False, out_path=None)
    except Exception as e:
        return {"conf": conf, "seed": seed, "error": repr(e)[:200]}
    before = gate(world, probe=False)
    world, rep, after, log, fr = loop(world, seed)
    before.pop("refuse_raw", None)
    after.pop("refuse_raw", None)
    out = {"conf": conf, "seed": seed, "before": before, "after": after, "draw": rep, "log": log,
           "fill_refused": fr.get("refused"), "fill_skipped": fr.get("skipped")}
    print(conf, seed, before["verdict"], "->", after["verdict"], after["refuse"], "gaps", len(rep["gaps"]), flush=True)
    return out


if __name__ == "__main__":
    import multiprocessing as mp
    from cybertron2.landgen import vocab as V
    args = sys.argv[1:]
    jobs = [(args[i], int(args[i + 1])) for i in range(0, len(args), 2)] if args else [(c, 1) for c in sorted(V.CONFIGS)]
    with mp.Pool(min(4, len(jobs))) as pool:
        res = pool.map(one, jobs, chunksize=1)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    json.dump(res, open(os.path.join(HERE, "results", "uses.json" if not args else "uses_some.json"), "w"), indent=1, default=str)
