"""Each household's living, drawn from what its village's land affords and what the places need of each other; then the fill and
the run gate (WV-8 A3; design 05 §3.2 step 3; the prototype proto/landfill/uses.py, measured on the 18 configurations: every
generated world refused its own run gate, 16 of 18 pass with the draw).

Before this, the generator gave every household the same farming template and no livelihood row, and `livelihoods.fill` skips a
household it is not given, so a generated world refused its run gate (P3 on every household, M6 on every trap-setter). Here:

- a village **affords** the built livelihoods whose `fits` its parcels meet (covers, a brine spring, a track), and the miller
  where the place is pinned `has: mill site`;
- each village's first household takes its **food living** (farmer on field, else herder, fisher, hunter); the others are drawn
  one at a time to meet the most **needs unmet within a day** (the rows' `depends.needs`, and the gate's: the maker of the gear a
  craft sets), never two of one living in a village, a chokepoint holding first, a keyed draw on ties;
- a household not farming keeps farming second where it holds a field;
- needs still unmet are reported with the lever that would meet them, never dropped (the designed scarcity of
  scenario_design §1);
- the gate runs inside the stage: a household refused by P3 or M1 (its living's land or inputs not within a day: a fact no draw
  elsewhere changes) has that living barred in its village, with the gate's reason, and the draw is made again, at most ROUNDS
  times. The gate's M8 (every make tried on a copy of the world: report-level, the code's gate) is left to the run's start.

Traders and cottagers are not drawn (QV-8: a carrier and a fallback, drawn only if stated).
"""
from __future__ import annotations

import contextlib
import copy
import hashlib
import io

from cybertron2.engine import livelihoods as LV
from cybertron2.landgen import gate_check as GC, gates as G

FOOD = ("farmer", "herder", "fisher", "hunter")
NOT_DRAWN = {"cottager", "trader"}
ROUNDS = 4


def _key(*parts) -> float:
    return int(hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


def villages(world) -> dict:
    """{node: [household]} from the houses' parcels."""
    p2n = {pid: nid for nid, nd in world["nodes"].items() for pid in (nd.get("parcels") or {})}
    out = {}
    for b in (world.get("buildings") or {}).values():
        if b.get("household"):
            hhs = out.setdefault(p2n[b["parcel"]], [])
            if b["household"] not in hhs:
                hhs.append(b["household"])
    return {k: sorted(v) for k, v in sorted(out.items())}


def within_a_day(world) -> dict:
    """{node: {nodes within a day by road}}, itself included."""
    out = {nid: {nid} for nid in world["nodes"]}
    for a, b, days, *_ in world.get("roads") or []:
        if float(days) <= 1:
            out[a].add(b)
            out[b].add(a)
    return out


def affords(world, nid, mill_sites) -> list:
    """The built livelihoods a village's land fits (the rows' `fits`)."""
    ps = (world["nodes"][nid].get("parcels") or {}).values()
    covers = {p["cover"] for p in ps}
    springs = {p.get("spring") for p in ps}
    out = []
    for lv, row in LV.ROWS.items():
        if row.get("status") != "built" or lv in NOT_DRAWN:
            continue
        f = row["fits"]
        if bool(covers & set(f.get("covers") or [])) or (f.get("spring") and f["spring"] in springs) or (f.get("mill_site") and nid in mill_sites):
            out.append(lv)
    return out


def gives(lv) -> set:
    r = LV.ROWS[lv]
    return set(r["depends"]["gives"]) | {"gear:" + c for c in r.get("broad", []) + r.get("capable", [])}


def needs_of(world, vil, livs, known=None) -> dict:
    """{(node, need): [households]}: what each household needs within a day: its rows' needs, and the gate's (M6: the maker of
    the gear a craft it knows sets)."""
    from cybertron2.engine.gear import craft_of
    out = {}
    for nid, hhs in vil.items():
        for hh in hhs:
            for lv in livs.get(hh, []):
                for g in LV.ROWS[lv]["depends"]["needs"]:
                    out.setdefault((nid, g), []).append(hh)
            kn = (known or {}).get(hh) or {t for a in world["agents"].values() if a.get("household") == hh for t in (a.get("knows") or {})}
            for tech, item in G.GEAR_OF.items():
                if tech in kn and craft_of(item):
                    out.setdefault((nid, "gear:" + craft_of(item)), []).append(hh)
    return out


def draw(world, seed, mill_sites, known=None, barred=(), stated=None) -> tuple[dict, dict]:
    """{household: [livelihoods]} and what was drawn from: each village's afforded rows, and every need unmet with its lever. A
    household's stated living (`stated`) is taken as given and drawn around."""
    vil = villages(world)
    reach = within_a_day(world)
    aff = {nid: [lv for lv in affords(world, nid, mill_sites) if (nid, lv) not in barred] for nid in vil}
    livs = {h: list(v) for h, v in (stated or {}).items() if any(h in hs for hs in vil.values())}
    for nid, hhs in vil.items():                                            # the food living first
        food = next((lv for lv in FOOD if lv in aff[nid]), None)
        free = [h for h in hhs if h not in livs]
        if food and free and not any(livs[h][0] in FOOD for h in hhs if h in livs):
            livs[free[0]] = [food]
    while True:                                                             # then the rest, one household at a time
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
                near = any(livs.get(h, [None])[0] == lv for m in reach[nid] for h in vil.get(m, []))
                sc = (met, not near, chk, _key(seed, nid, lv))
                if best is None or sc > best[0]:
                    best = (sc, nid, free[0], lv)
        if best is None:
            break
        _, nid, hh, lv = best
        livs[hh] = [lv]
    for nid, hhs in vil.items():                                            # farming second where a household holds a field
        for hh in hhs:
            if hh in (stated or {}):
                continue
            livs.setdefault(hh, ["cottager"])
            if livs[hh][0] != "farmer" and LV._held_parcels(world, hh, "field"):
                livs[hh].append("farmer")
    need = needs_of(world, vil, livs, known)
    gaps = []
    for (nid, g), hhs in sorted(need.items()):
        if any(g in gives(lv) for m in reach[nid] for hh in vil.get(m, []) for lv in livs.get(hh, [])):
            continue
        could = sorted({m for m in vil if any(g in gives(lv) for lv in aff[m])})
        lever = (f"a road of a day or less to {', '.join(could)}" if could else "a living no village's land affords: the land")
        gaps.append({"village": nid, "need": g, "households": hhs, "lever": lever})
    return livs, {"affords": aff, "drew": livs, "gaps": gaps}


def _known(world, livs, settings) -> dict:
    """The crafts each household holds once the drawn world is filled and built (the needs the gate reads are the built world's)."""
    from cybertron2.engine.world import World
    w = copy.deepcopy(world)
    fill(w, livs)
    with contextlib.redirect_stdout(io.StringIO()):
        built = World({**settings, **w})
    known = {}
    for n, a in w["agents"].items():
        if a.get("household"):
            known.setdefault(a["household"], set()).update(t for t, r in (built.s["know"].get(n) or {}).items()
                                                          if (r or {}).get("level") in G.LEVELS)
    return known


def fill(world, livs) -> dict:
    """The draw as the households' pins, then `livelihoods.fill`. Returns the fill's report."""
    sk = world.setdefault("skills", {})
    hh_pins = sk.setdefault("households", {})
    for hh, lv in livs.items():
        hh_pins.setdefault(hh, {})["livelihoods"] = lv
    with contextlib.redirect_stdout(io.StringIO()):
        return LV.fill(world, sk, seed=(world.get("generated") or {}).get("seed", 0))


def gate(world, settings, making_probe=False) -> dict:
    with contextlib.redirect_stdout(io.StringIO()):
        g = GC.at_start({**settings, **copy.deepcopy(world)}, making_probe=making_probe)
    count = lambda xs: dict(sorted({x["check"]: sum(1 for y in xs if y["check"] == x["check"]) for x in xs}.items()))
    return {"verdict": g["verdict"], "refuse": count(g["refuse"]), "warn": count(g["warn"]), "raw": g["refuse"],
            "refuse_text": [f"{x['check']} {x['text'][:160]}" for x in g["refuse"]]}


def make(world: dict, settings: dict, seed: int, mill_sites=()) -> tuple[dict, dict]:
    """The stage: the draw, the fill and the gate, a few rounds; returns the filled world and the report."""
    vil = villages(world)
    where = {hh: nid for nid, hhs in vil.items() for hh in hhs}
    stated = {h: list(p["livelihoods"]) for h, p in (((world.get("skills") or {}).get("households")) or {}).items()
              if (p or {}).get("livelihoods")}
    barred, rounds, best = {}, [], None
    for rnd in range(ROUNDS):
        livs, rep = draw(world, seed, set(mill_sites), barred=barred, stated=stated)
        livs, rep = draw(world, seed, set(mill_sites), _known(world, livs, settings), barred, stated)
        livs = {hh: lv for hh, lv in livs.items() if hh not in stated}      # a household stated by hand keeps its own
        w = copy.deepcopy(world)
        fr = fill(w, livs)
        g = gate(w, settings)
        new = {}
        for x in g["raw"]:
            hh = x.get("who")
            if x["check"] in ("P3", "M1") and hh in livs and livs[hh][0] != "farmer":
                new.setdefault((where[hh], livs[hh][0]), x["check"] + " " + x["text"][:160])
        rounds.append({"round": rnd, "drew": livs, "refuse": g["refuse"], "barred": {f"{k[0]}: {k[1]}": v for k, v in new.items()}})
        if best is None or len(g["raw"]) < len(best[3]["raw"]):            # a bar can cost more than it mends (a fisher barred for
            best = (w, rep, fr, g, rnd)                                     # one gear's input leaves the traps with no maker): the
        if g["verdict"] == "pass" or not new:                               # round with the fewest refusals is kept
            break
        barred.update(new)
    w, rep, fr, g, kept = best
    g = {k: v for k, v in g.items() if k != "raw"}                          # M8 left out: report-level, the code's gate (a run's
                                                                            # start runs it)
    return w, {**rep, "rounds": rounds, "kept_round": kept, "fill": {"refused": fr.get("refused"), "skipped": fr.get("skipped")}, "gate": g}
