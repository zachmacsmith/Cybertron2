"""What the wild takes from people's food: the crops standing, the stores and racks, food left out, and the beasts that come to them (moved from layer.py).
"""
from __future__ import annotations

import numpy as np
from cybertron2.engine.features.building import api as BL
from cybertron2.engine.features.farming import api as FM
from cybertron2.engine.features.stores import api as SR
from cybertron2.engine.features.processing import api as PROC
from cybertron2.engine.features.wild.kinds import CAT
from cybertron2.engine.features.wild.kinds import FOLLOW_HARVEST
from cybertron2.engine.features.wild.kinds import LEFT_OUT
from cybertron2.engine.features.wild.kinds import OWL
from cybertron2.engine.features.wild.kinds import STORE_KIND
from cybertron2.engine.features.wild.kinds import STORE_STOPS
from cybertron2.engine.features.wild import conditions as WCN

DRY_STORES = SR.VERMIN                # the goods the wild kinds take from stores (the core's stores)


EGG_KG = 0.045                  # an egg in shell, kg (a medieval hen's small egg): the egg good is a kg of eggs (D2-258), so an egg is
                                # 0.027 food at its 0.6 a kg (was EGG_FOOD 0.02 an egg on a 0.1-weight good of 0.6 food)
HENS_A_HOUSE = 6                # hens a household keeps, seeded with the wild pack (calibrate)


def _follow_harvest(w, m, st, real) -> dict:
    """Within days of the harvest coming in, rats and mice move from the hedges to the barns (wild_systems.md §6, followers): the
    stores the ecology's kinds find on a village's land follow its real stores against their running mean, so a full barn after the
    harvest feeds (and draws) more of them. Returns that scale for the step."""
    seen = st.setdefault("stores_seen", [0.0] * m.n)
    a = np.ones(m.n)
    for i, nd in enumerate(m.nodes):
        if not m.home[i]:
            continue
        now = float(real["stores"].get(i, 0.0))
        base = float(seen[i]) if seen[i] > 1e-9 else now
        a[i] = 1.0 if base <= 1e-9 else float(np.clip(now / base, 0.2, 1.0 + 2.0 * max(FOLLOW_HARVEST.values())))
        seen[i] = round(0.9 * base + 0.1 * now, 4)
    return a


def _shares(out, real, m) -> dict:
    """What share of each home's standing crop and store the wild kinds ate tonight, for the signs (engine/features/wild/signs.py eaten)."""
    res = {}
    for i, nd in enumerate(m.nodes):
        if not m.home[i]:
            continue
        for food in ("crops", "stores"):
            lost, have = float(out[food].get(nd, 0.0)), float(real[food].get(i, 0.0))
            if lost > 1e-6 and have > 1e-9:
                res.setdefault(nd, {})[food] = round(lost / have, 4)
    return res


def _hens_lay(w) -> None:
    """Kept hens lay (wild_layer.md, wave 2): an engine day is about 11 real days, so a hen lays about five eggs a day (calibrate)."""
    for bid in sorted(BL.ids(w)):
        st = BL.store_of(w, bid)
        if not st:
            continue
        n = float((w.s["containers"].get(st, {}).get("goods") or {}).get("hen", 0))
        if n >= 1:
            si = ["spring", "summer", "autumn", "winter"].index(w.calendar()["season"])
            eggs = round(n * (5.0, 4.0, 2.0, 0.5)[si] * EGG_KG, 2)          # kg laid (eggs a hen on the old clock: OPEN L-138)
            if eggs > 0:
                w.apply("create", BL.node_of(w, bid), dst=st, item="egg", qty=eggs, why="laid")


def _crop_food(w, node) -> float:
    """The standing crop on a node's fields, in its own units (what `_crops` draws a share of)."""
    return sum(float(c.get("left", 0.0)) for pid, par in w.s["parcels"].items() if par["node"] == node
               for _, _, c in FM.standing(w, pid) if c.get("area_left", 0) > 1e-6)


def _store_food(w, node) -> float:
    """The exposed store the ecology reads (u5 §5): each building's vermin goods by where they lie, and what is left at the doors
    (x1.5): grain heaped on floors and at doors feeds and draws the rats; a village of chests starves them down."""
    out = sum(SR.exposed(w, bid) for bid in sorted(BL.ids(w, node)) if BL.store_of(w, bid)
              and BL.store_of(w, bid) in w.s["containers"] and not BL.kept(w, bid, "monument"))
    out += sum(float(q) * float(LEFT_OUT["exposure"]) for _, c in _left_out(w, node, vermin=True)
               for item, q in (c.get("goods") or {}).items() if item in DRY_STORES)
    return out


def _crops(w, node, share) -> float:
    """Draw a share of every standing crop on the node's fields (as herds trample, D2-123): what wild kinds ate in the night."""
    total = 0.0
    for pid, par in sorted(w.s["parcels"].items()):
        if par["node"] != node:
            continue
        for hd, _, c in FM.standing(w, pid):
            left = float(c.get("left", 0.0))
            if c.get("area_left", 0) <= 1e-6 or left <= 1e-9:
                continue
            q = round(left * share, 4)
            if q <= 1e-9:
                continue
            w.apply("reap", node, parcel=pid, qty=q, **({"holder": hd} if hd is not None else {}))
            total += q
    return total


def _stops(w, bid, kind) -> float:
    """What a building's beasts leave of a kind's take from its store (u5 §5; STORE_STOPS, storage §6 from Elton 1953, est.): a cat
    mice x0.4 and rats x0.7, a barn owl in its hole mice x0.6 and rats x0.9, a dog rats x0.5 and mice x0.8 (what the granary and the
    bins stop is in their exposure now, so it is not counted twice)."""
    col = STORE_KIND.get(kind, "other")
    s = w.s if hasattr(w, "s") else w                                      # a World, or a state (the stores' tests)
    keep = 1.0
    for f_, row in STORE_STOPS.items():
        if row.get("in_store"):                                            # a cat: a beast in the store, not a fitting (D2-206)
            have = float((s.get("containers", {}).get(BL.store_of(w, bid), {}).get("goods") or {}).get(f_, 0)) >= 1
        elif row.get("occupied"):                                          # an owl in its hole
            have = (s.get("wild", {}).get(row["occupied"]) or {}).get(bid) is not None
        else:
            have = bool(BL.fitted(w, bid, f_))
        if have:
            keep *= float(row["keep"].get(col, row["keep"].get("other", 1.0)) if kind is not None else min(row["keep"].values()))
    return keep


def _left_out(w, node, vermin=False) -> list:
    """Food lying at the doors of a node's houses (D2-85 things there, D4-89): [(thing id, thing)] (brief 4 §4.1); with `vermin`, the
    piles of the goods vermin take (u5 §5: dry goods at a door too)."""
    items = DRY_STORES if vermin else LEFT_OUT["items"]
    out = []
    for cid, c in sorted(w.s["containers"].items()):
        if c.get("kind") == "pile" and c.get("node") == node and c.get("door") and BL.exists(w, c["door"]) and not c.get("hidden") \
                and not PROC.is_lot(c) and any(float((c.get("goods") or {}).get(i, 0.0)) > 1e-9 for i in items):
            out.append((cid, c))
    return out


def _racks_in(w, node) -> list:
    """Racks of food hanging inside a node's houses, at a hearth (brief 4c §6.2): [(thing id, thing)]. Part of the house: what comes
    for them comes as for its store."""
    return [(cid, c) for cid, c in sorted(w.s["containers"].items()) if c.get("kind") == "pile" and c.get("node") == node
            and c.get("in") and BL.exists(w, c["in"]) and PROC.is_lot(c)
            and any(float((c.get("goods") or {}).get(i, 0.0)) > 1e-9 for i in LEFT_OUT["items"])]


def _food_out_night(w) -> None:
    """Which houses had food left out at the door tonight, for the cats that come to it (brief 4 §4.1)."""
    rec = dict(w.s["wild"].get(LEFT_OUT["record"]) or {})
    for node in sorted(w.s["nodes"]):
        for cid, c in _left_out(w, node):
            rec[c["door"]] = w.d
    if rec != (w.s["wild"].get(LEFT_OUT["record"]) or {}):
        w.apply("set_wild", sorted(w.s["nodes"])[0], path=[LEFT_OUT["record"]], value=rec)


def _store_beasts(w, m, st) -> dict:
    """At a season's turn (D2-206; brief 2 K1): a cat (kinds.CAT) settles at a store with dry food and its prey about (no dog), or
    leaves one with none or with a dog; in its season a barn owl (kinds.OWL) takes an empty owl hole in a building nobody sleeps in."""
    out = {}
    if w.calendar(w.d + 1)["season"] == w.calendar()["season"]:
        return out
    land = w.s["wild"]["land"]
    sleeping = set((w.s.get("today") or {}).get("sleep", {}).values())
    nests = dict(w.s["wild"].get(OWL["record"]) or {})
    beast = CAT["item"]
    for bid in sorted(BL.ids(w)):
        cid, node = BL.store_of(w, bid), BL.node_of(w, bid)
        if not cid or cid not in w.s["containers"]:
            continue
        goods = w.s["containers"][cid].get("goods") or {}
        dry = sum(float(goods.get(i, 0)) for i in DRY_STORES)
        dog = bool(BL.fitted(w, bid, "dog"))
        have = float(goods.get(beast, 0)) >= 1
        aid = land.get("home", {}).get(node)
        i = m.ids.index(aid) if aid in m.ids else None
        prey = float(st["pop"][CAT["prey"]][i]) * float(m.km2[i]) if i is not None and CAT["prey"] in st["pop"] else 0.0
        rng = w.rng("wild-cat", w.d, bid)
        fed = w.d - int(((w.s["wild"].get(LEFT_OUT["record"]) or {}).get(bid) or -99)) <= int(CAT["fed_days"])   # food left out lately
        mice = dry > 1e-6 and prey >= float(CAT["prey_least"])
        S = w.year_days() // 4
        if have and (dog or (not mice and w.d - int(((w.s["wild"].get(LEFT_OUT["record"]) or {}).get(bid) or -99)) > S)):
            w.apply("destroy", node, src=cid, item=beast, qty=float(goods[beast]), why="it went off")
            out[bid] = "left"                                               # no mice and no food left out for a season (cats.md §3)
        elif not have and not dog and (mice or fed) and rng.random() < float(CAT["fed_p" if fed else "settle_p"]):
            w.apply("create", node, dst=cid, item=beast, qty=1.0, why="it came in after the prey in the store")
            w.event(node, beast, f"a {beast} has taken up at {BL.name_of(w, bid)}", about=[f"building:{bid}"], salience=0.3, tags=["animals"])
            out[bid] = "came"
        if BL.fitted(w, bid, OWL["fitting"]) and nests.get(bid) is None and w.calendar(w.d + 1)["season"] == OWL["season"] \
                and bid not in sleeping and w.rng("wild-nest", w.d, bid).random() < float(OWL["take_p"]):
            nests[bid] = w.d
            out[bid] = "nested"
    if nests != (w.s["wild"].get(OWL["record"]) or {}):
        w.apply("set_wild", m.nodes[0], path=[OWL["record"]], value=nests)
    return out


def _stores(w, node, share) -> float:
    """What wild kinds took tonight from a node's stores (u5 §5), kind by kind ({kind: share}): from each portion of each building's
    vermin goods, q x share x its exposure (where it lies: loose 1.0, sacks 0.8 and 0.7, a chest 0.2 and 0.15, hung 0.3; the space's
    factor with it) x what its beasts stop x a plague; at the doors x1.5, dry goods too. Each building keeps where it lost most, for
    its signs (`vermin`)."""
    shares = share if isinstance(share, dict) else {None: share}
    total = 0.0
    plague = 1.0 + sum(float(r.get("stores", 0.0)) for name, r in WCN.REGIMES_ON(w, node).items())
    for bid in sorted(BL.ids(w, node)):
        cid = BL.store_of(w, bid)
        if not cid or cid not in w.s["containers"] or BL.kept(w, bid, "monument"):
            continue
        lost_by, items_by = {}, {}
        racks = {r: c for r, c in _racks_in(w, node) if c["in"] == bid}
        for item, q, kind in SR.vermin_portions(w, bid):
            f = sum(sh * SR.exposure(kind, STORE_KIND.get(k, "other")) * _stops(w, bid, k) for k, sh in shares.items())
            take = round(float(q) * f * plague, 4)
            if take <= 1e-6:
                continue
            src = cid
            if kind == "smoke loft" and item not in w.goods(cid):              # hung in a lot inside (u4)
                src = next((r for r, c in racks.items() if float(c["goods"].get(item, 0.0)) > 1e-9), None)
                if src is None:
                    continue
            take = min(take, float(w.goods(src).get(item, 0.0)))
            if take > 1e-6:
                w.apply("destroy", node, src=src, item=item, qty=take, why="eaten in store by wild kinds")
                total += take
                key = "hung" if kind == "smoke loft" else kind
                lost_by[key] = lost_by.get(key, 0.0) + take
                items_by.setdefault(key, set()).add(item)
        if lost_by:
            where = max(sorted(lost_by), key=lambda k: lost_by[k])
            w.apply("set", node, ref=("building", bid), field="vermin", value={"day": w.d, "where": where, "lost": round(sum(lost_by.values()), 4),
                                                                              "what": " and ".join(sorted(items_by[where]))})   # what was at it (W-111)
    door = float(LEFT_OUT["exposure"])
    for pid_, c in _left_out(w, node, vermin=True) + [x for x in _left_out(w, node) if x not in _left_out(w, node, vermin=True)]:
        for item in sorted(set(LEFT_OUT["items"]) | set(DRY_STORES)):
            q = float((c.get("goods") or {}).get(item, 0.0))
            take = round(q * min(1.0, door * sum(shares.values())), 4)
            if take > 1e-6:
                w.apply("destroy", node, src=pid_, item=item, qty=take, why="eaten by vermin at the door")
                total += take
                if c.get("door") and BL.exists(w, c["door"]):
                    w.apply("set", node, ref=("building", c["door"]), field="vermin", value={"day": w.d, "where": "door", "lost": round(take, 4)})
    return total
