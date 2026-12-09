"""Gear set and left in the wild: snares and the night they work, what they hold, and their untended goods (moved from layer.py).
"""
from __future__ import annotations

from cybertron2.engine.owners import sets as SE
from cybertron2.engine.features.wild import switches as SW
from cybertron2.engine import gear as GE
from cybertron2.engine.features.wild import methods as MT
from cybertron2.engine.features.wild import water as WT
from cybertron2.engine.features.wild.kinds import HUNT
from cybertron2.engine.features.wild import riverside as WRS
from cybertron2.engine.features.wild import layer as WL


SET_HOLD_KG = {"trap in water": None, "gill net": {"run": 15.0, "open": 6.0}, "set line": {"run": 3.0, "open": 1.0}}   # u2 §4.4, §4.5


SNARE_NIGHT = {"dead": 0.8, "free": 1 / 3, "scavenged": 0.25, "scavenged_frost": 1 / 3}   # u2 §4.2 (default, est.; calibrate)


def _head_goods(k) -> dict:
    from cybertron2.engine.data import RESOURCES
    return dict((((RESOURCES.get(k) or {}).get("taken") or {}).get("goods")) or {})


def _snare_untended(w, cid, c) -> dict:
    """A snare line's untended night (u2 §4.2): a catch still alive breaks free 1 in 3, tearing its noose; a dead one is taken by a
    fox, crows or a stoat 1 in 4 a night (1 in 3 in a hard frost). Returns {"freed": n, "scavenged": n}."""
    out = {"freed": 0, "scavenged": 0}
    catch = list(c.get("catch") or [])
    if not catch or not any(float(q) > 1e-9 for q in c["goods"].values()):
        return out
    node = c["node"]
    rng = w.rng("snare-night", w.d, cid)
    frost = w.cold(node)
    keep = []
    for x in catch:
        if int(x.get("day", w.d)) >= w.d:
            keep.append(x)
            continue
        gone = None
        if x.get("alive") and rng.random() < SNARE_NIGHT["free"]:
            gone = "freed"
        elif rng.random() < (SNARE_NIGHT["scavenged_frost"] if frost else SNARE_NIGHT["scavenged"]):
            gone = "scavenged"
        if gone is None:
            keep.append(dict(x, alive=False))
            continue
        out[gone] += 1
        for item, q in sorted(_head_goods(x["kind"]).items()):
            have = float(w.s["containers"][cid]["goods"].get(item, 0.0))
            if have > 1e-9:
                w.apply("destroy", node, src=cid, item=item, qty=round(min(have, float(q) * int(x.get("n", 1))), 4),
                        why="taken from the snare in the night" if gone == "scavenged" else "broke free")
    if out["freed"]:                                                      # the noose torn as it broke free
        gear = GE.laid(c)
        gear["snare"] = max(0, int(gear.get("snare", 0)) - out["freed"])
        if not gear["snare"]:
            gear.pop("snare")
        SE.gear_left(w, node, cid, gear)
    if out["freed"] or out["scavenged"]:
        SE.catch_now(w, node, cid, keep)
        SE.lost(w, node, cid, out)
    return out


def _set_night(w, m, st) -> dict:
    """Each set thing draws once a night by the take's rule (brief 2 §4): the kinds in its village's home area and ring, the method's
    table and cue rows, the setter's skill and familiarity, at a lower chance than a hunter there; a catch goes into it as the kind's
    goods. A head met that is one of a run passing is not taken here: the set thing's draws on the run are kept (`w._set_run_wants`,
    {cid: {kind: heads}}, its room kept for them) and shared with the weirs and the race in the river's night (engine/features/wild/gear.py, W-69:
    within a parcel no gear stands before another).

    Placed gear (u2 §2, §4; u1 §4, §6; u3 §3): a set stands until taken up, never springing by age; its `line` is its sound pieces;
    under ice it is idle (takes nothing, robbed by nothing, its pieces' nights still run); a trap meets a run by its parcel's reach
    (the fen beside the river half); a gill net and a set line draw the water's own fish too; a snare line's catch is dead by morning
    4 in 5 and is scavenged or breaks free while untended; each night set is a night of its pieces' lives. A set with no gear record
    (a world saved before this) springs by age as before."""
    from cybertron2.engine import knowledge as KN
    from cybertron2.engine.data import RESOURCES, TECHNIQUES, WATER_WORKS
    land = w.s["wild"]["land"]
    out = {}
    pop = {k: [float(x) for x in v] for k, v in st["pop"].items()}
    run = WRS.run_density(w, m, st)                                           # a run passing tonight (brief 5 §2.4)
    wants = {}
    w._set_run_wants = wants
    for cid, c in sorted(w.s["containers"].items()):
        sp = c.get("set")
        if c.get("kind") != "set" or not sp or sp.get("sprung") is not None or sp.get("weir"):   # a weir's traps: its own rule
            continue
        node = c["node"]
        placed = "gear" in sp
        tech = sp["method"]
        if not placed:
            if w.d - int(sp["set_day"]) >= int(sp.get("life", 8)):
                SE.sprung(w, node, cid, w.d)
                continue
            line = int(sp.get("line", 1))
        else:
            if sp.get("state") in ("up", "spent"):
                continue
            line = GE.fishing(c)
            if line <= 0:
                SE.spent(w, node, cid, w.d)
                continue
            if tech in ("trap in water", "gill net", "set line") and WT.iced(w, c.get("parcel")):   # idle under ice (u1 §4)
                if sp.get("state") != "idle":
                    SE.iced(w, node, cid)
                GE.worn_night(w, cid)
                continue
            if sp.get("state") == "idle":
                SE.thawed(w, node, cid)
            if tech == "snare":
                _snare_untended(w, cid, c)
                c = w.s["containers"][cid]
                sp = c["set"]
                line = GE.fishing(c)
                if line <= 0:
                    continue
        y = TECHNIQUES[tech]["yield"]
        areas = [i for i, a in enumerate(m.ids) if land.get("home", {}).get(node) == a
                 or (land["areas"][a]["kind"] == "ring" and land["areas"][a].get("node") == node)]
        ri = next((i for i in areas if land["areas"][m.ids[i]]["kind"] == "ring"), areas[0] if areas else None)
        if ri is None:
            continue
        reach = WT.run_reach(w, c.get("parcel")) if placed and tech != "snare" else 1.0   # a run by the parcel's reach (u1 §6)
        rows = [r for r in (y.get("when") or []) if WL.cond(w, node, r.get("if"), None, m, st, ri)]
        mind = SimpleMind(w, c.get("by"))
        cand = []
        for k, tw in sorted((y.get("takes") or {}).items()):
            if k not in pop:
                continue
            tk = (RESOURCES.get(k) or {}).get("taken") or {}
            tr = tk.get("traits") or {}
            x = 1.0
            for r in rows:
                if all(tr.get(t) == v for t, v in (r.get("for") or {}).items()):
                    x *= float(r.get("x", 1.0))
            for i in areas:                                                # by density on the ground the sets cover (brief 4 §2.10):
                dens = pop[k][i] * SW.resident(w.spec, k) + (run[k][i] * reach if k in run else 0.0)   # the village's own land, and half
                                                                            # that from the ring (no resident fish: a run's only, W-69)
                cnt = dens * float(m.km2[i])
                gr = min(float(m.km2[i]), float(sp.get("ground", 0.2)) * (1.0 if m.home[i] else 0.5))
                wgt = dens * gr * float(tk.get("detect", 0.2)) * float(tw) * x * MT.factor(mind, k)
                if wgt > 0 and cnt >= 1.0:
                    cand.append((k, i, wgt))
        total = sum(x[2] for x in cand)
        rng = w.rng("wild-set", w.d, cid)
        effort = float(TECHNIQUES[tech]["units"]) / 2.0 * float(sp["base"]) * line
        held = int(c.get("caught", 0) or 0) if any(float(q) > 1e-9 for q in c["goods"].values()) else 0   # emptied: room again
        per = int(TECHNIQUES[tech].get("set", {}).get("holds", 1))
        room = (per * line if placed else int(sp.get("holds", 1))) - held   # a snare holds one beast, a wicker trap several
        meet = float(TECHNIQUES[tech].get("set", {}).get("meet", HUNT["set_meet"]))
        tries = WL._poisson(rng, meet * total * effort, max(0, room)) if total > 0 else 0   # (brief 4 §2.10:
        skill = float(((w.s["know"].get(c.get("by")) or {}).get(tech) or {}).get("skill", KN.curve(tech, w.packs)[0]))   # the run shows)
        got = []
        cap = None
        passing = any(any(v[i] > 0 for i in areas) for k, v in run.items()) and reach > 0
        if tech == "trap in water":                                       # a set trap in water holds about 10 kg (D2-213, D2-258)
            cap = float(WATER_WORKS["trap"]["hold"]) * (line if placed else 1) - held_kg(c)
        elif tech in SET_HOLD_KG and SET_HOLD_KG[tech]:
            cap = float(SET_HOLD_KG[tech]["run"]) * line - held_kg(c)
        cap0 = cap
        for _ in range(tries):
            u, acc = rng.random() * total, 0.0
            for k, i, wgt in cand:
                acc += wgt
                if u < acc:
                    break
            tk = (RESOURCES.get(k) or {}).get("taken") or {}
            p = WL.chance(0.6 * skill * float(sp["base"]) * (1 - float(tk.get("flee", 0.5))) * MT.factor(mind, k))   # brief 4c §3.1 (0.6 keeps brief 4's catch within about 6%)
            if rng.random() >= p:
                continue
            if cap is not None:                                           # no room for it: it swims free
                if _kg_of(k) > cap + 1e-9:
                    continue
                cap -= _kg_of(k)
            r_ = run[k][i] * reach if k in run else 0.0
            if r_ > 0 and rng.random() < r_ / (r_ + pop[k][i] * SW.resident(w.spec, k)):   # one of the run's: drawn on the run in
                wants.setdefault(cid, {})[k] = wants.get(cid, {}).get(k, 0) + 1           # the river's night, shared (gear.py)
                continue
            pop[k][i] = max(0.0, pop[k][i] - 1.0 / float(m.km2[i]))
            w.apply("set_wild", node, path=["state", "pop", k], value=pop[k])
            for item, q in sorted((tk.get("goods") or {}).items()):
                w.apply("create", node, dst=cid, item=item, qty=float(q), why="caught in a set")
            got.append(k)
        drew = 0.0
        if placed and tech in ("gill net", "set line"):                  # the water's own fish (u2 §4.4, §4.5): up to a night's draw
            fr = (w.s["parcels"].get(c.get("parcel")) or {}).get("res", {}).get("fish")   # at full stock, falling with S/K
            if fr and float(fr["K"]) > 0:
                q = float(SET_HOLD_KG[tech]["open"]) * line * max(0.0, min(1.0, float(fr["S"]) / float(fr["K"])))
                q *= 0.5 + rng.random()                                    # a night's luck about its mean
                q = min(q, max(0.0, (cap if cap is not None else q)), max(0.0, float(fr["S"]) - (w.p["refuge"] + 0.02) * float(fr["K"])))
                if q > 0.01:
                    drew = w.apply("draw", node, parcel=c["parcel"], key="fish", qty=round(q, 2))
                    if drew > 0:
                        w.apply("create", node, dst=cid, item="fish", qty=round(drew, 2), why="caught in a set")
                        if cap is not None:
                            cap -= drew
        if got:
            had = list(c.get("catch") or []) if held else []                   # what it holds, by the night caught (brief 4c §4)
            new = [{"kind": k, "day": w.d} for k in got]
            if tech == "snare":                                               # dead by morning 4 in 5 (u2 §4.2)
                new = [dict(x, alive=rng.random() >= SNARE_NIGHT["dead"]) for x in new]
            SE.caught(w, node, cid, had + new, held + len(got))
            out[cid] = got[0] if len(got) == 1 else got
        elif drew > 0:
            out[cid] = "fish"
        if placed:
            sp = w.s["containers"][cid]["set"]
            full = cap is not None and cap0 is not None and cap0 > 0 and cap < 0.5 * min([_kg_of(k) for k, _, _ in cand] or [1.0])
            SE.night(w, node, cid, w.d, passing, full)
            GE.worn_night(w, cid)
    return out


class SimpleMind:
    """A setter's mind store, for familiarity read away from them (a set thing catching by night)."""
    def __init__(self, w, name):
        self.store = (w.s.get("mind") or {}).get(name) or {}


def _kg_of(kind) -> float:
    """What a head of a kind weighs in a trap, in kg: its taken goods that are food (D2-258: holds in kg, not food)."""
    from cybertron2.engine.data import ITEMS, RESOURCES
    return sum(float(q) * float((ITEMS.get(i) or {}).get("weight", 1.0))
               for i, q in ((((RESOURCES.get(kind) or {}).get("taken") or {}).get("goods")) or {}).items()
               if float((ITEMS.get(i) or {}).get("food", 0.0)) > 0)


def held_kg(c) -> float:
    """The kg of food a set thing or a weir's traps hold (D2-258)."""
    from cybertron2.engine.data import ITEMS
    return sum(float(q) * float((ITEMS.get(i) or {}).get("weight", 1.0)) for i, q in c["goods"].items()
               if float((ITEMS.get(i) or {}).get("food", 0.0)) > 0)
