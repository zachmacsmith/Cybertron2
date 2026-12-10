"""Stores and containers (u5; D2-272, D2-279; the build's stage 3, W-99): a store is a space and the containers in it, each holding real
kilograms and removing named risks; a good keeps at its base rate (well kept) times the penalties its place leaves, never below it.

One feature unit (D2-244; feature_packages.md §9.1, §10):
  - data: SPACES (fittings and floors as spaces: what each holds and removes, its vermin factor), CONTAINERS (sacks, baskets, chests,
    salting tubs, barrels: counted goods of a building's store), PENALTIES (what each good meets where it lies), VERMIN (the goods the
    wild kinds take); registered into ITEMS (`vermin`, `container`) and FITTINGS (`holds`, the smoke loft) at load (data.py);
  - the sort: `portions(b, goods, book)`, every good in a building in a space and, inside it, a container or loose, computed each
    time from the goods, the fittings, the containers and the book's `keep` rules (deterministic; nothing stored); buildings.alloc
    reads it for room, the night for spoiling, the wild layer for vermin;
  - processes: `rates` (a store's goods spoiled by portion, night.decay_rate), `exposure` and `take` (vermin by where the goods lie,
    wild._stores), `illness` (vermin's first magnitude on the adult's sudden illness, life._old_age);
  - what a person sees: `store_line` (the store by portion, u5 §7).

Moving within a building is free, so the sort costs nothing; taking down a hung lot is u4's quantity work (process.take_down).
"""
from __future__ import annotations
from cybertron2.engine.amounts import show
from cybertron2.engine.features.building import api as BL
from cybertron2.engine.rows.layers.stores import (CONTAINER_ORDER, CONTAINERS, CURED, DRY, FLIES, ILLNESS, PENALTY, ROOTS, SALTED, SPACE_ORDER,
                                           SPACES, VERMIN, WARM, WORDS)
from cybertron2.engine.rows.layers.stores import GRAINS  # noqa: F401  (the stores' grains, read through this module by book)
from cybertron2.engine import packages as PKG
from cybertron2.engine.data import ITEMS, STORES
from cybertron2.engine.features.weather import api as EV

# ---------------------------------------------------------------------------------------------------------------------- the sort
def suits(row, item) -> bool:
    s = row.get("suits")
    return s is None or item in s


def _cap(name, sp, n) -> float:
    """What n of a store space hold, in kilograms, in a building's floor as building answers it (`sp`: building's space)."""
    from cybertron2.engine.data import FITTINGS as FIT
    r = SPACES[name]
    if r["by"] == "footprint":
        return float(r["holds"]) * sp["footprint"]
    if r["by"] == "space":
        return float(r["holds"]) * int(FIT[name].get("spaces", 1)) * n
    if r["by"] == "floor":
        return float(r["holds"]) * sp["floor"]
    return float(r["holds"]) * n


def weight_of(item) -> float:
    return float(ITEMS.get(item, {}).get("weight", 1))


def stacked_weight(item) -> float:
    """What a unit of a good takes of free floor, as loose weight: goods stacked by the wall (fuel, straw, hay, stone) take less than
    their kilograms (STORES `stack`: kg a space stacked, against `floor` loose; D2-288's handling units, W-97)."""
    st = (STORES.get("stack") or {}).get(item)
    return weight_of(item) * (float(STORES["floor"]) / float(st) if st else 1.0)


def containers_in(goods) -> dict:
    """The containers a store holds, counted: {kind: n}."""
    return {k: int(float(goods.get(k, 0.0)) + 1e-9) for k in CONTAINER_ORDER if float(goods.get(k, 0.0)) >= 1 - 1e-9}


def container_spaces(goods) -> float:
    import math
    return sum(math.ceil(n / CONTAINERS[k]["per_space"] - 1e-9) for k, n in containers_in(goods).items())


def factor(item, kind, season=None, cold=False) -> float:
    """The penalties a good keeps at in a portion of `kind` (a space or a container), multiplied (u5 §3): what its place leaves."""
    if kind in CONTAINERS:
        row, half, _base = CONTAINERS[kind], CONTAINERS[kind].get("half", ()), "floor"
    else:
        row, half, _base = SPACES.get(kind, SPACES["floor"]), (), kind
    rm = set(row.get("removes", ()))
    k = 1.0
    damp = "cellar damp" in (row.get("adds") or ()) or "floor damp" not in rm
    if damp:
        cls = "dry" if item in DRY else "cured" if item in CURED else None
        if cls:
            f = PENALTY["floor damp"][cls]
            k *= 1.5 if "floor damp" in half else f
    if item in FLIES and season == "summer" and "flies" not in rm:
        k *= PENALTY["flies"]
    if item in SALTED and "brine" not in rm:
        k *= PENALTY["brine"]
    if item in ROOTS and "heap" not in rm and kind in ("floor", "upper floor", "cellar", "vault"):
        k *= PENALTY["heap"]
    return k


def exposure(kind, beast="rats") -> float:
    """A portion's exposure to a kind of vermin (u5 §2, §5): loose 1.0, hung 0.3, in sacks 0.8 and 0.7, in a chest 0.2 and 0.15; the
    space's factor with it (a granary floor 0.6)."""
    col = "mice" if "mice" in str(beast) else "rats"
    row = CONTAINERS.get(kind) or SPACES.get(kind) or SPACES["floor"]
    v = row.get("vermin", 1.0)
    return float(v.get(col, 1.0) if isinstance(v, dict) else v)


def _rank(item, kind, season, cold):
    return (factor(item, kind, season, cold), exposure(kind), (CONTAINER_ORDER + SPACE_ORDER + ("upper floor", "floor")).index(kind))


def portions(sp, goods, book=None, season=None, cold=False) -> dict:
    """Where every good in a building lies (u5 §4): {"portions": [{"space", "container", "kind", "item", "qty"}], "left": {item: qty}
    (what found no room), "floor_kg", "floor_spaces", "used": {kind: kg}}. The book's `keep` rules first (u6: [(item, kind, qty)]),
    then for each good the place with room it keeps best in (fewest penalties, then the least exposure, then a fixed order), the most
    perishable first, then by name; then loose on the free floor (the upper storey first for what the damp spoils); what does not fit
    is `left`."""
    import math

    from cybertron2.engine.data import FITTINGS as FIT
    from cybertron2.engine.data import ITEMS as I
    fit = sp["fittings"]                                                      # the building's floor, as building answers it
    room = {}
    for name in SPACE_ORDER:
        n = int(fit.get(name, 0) or 0)
        if n and name in FIT:
            room[name] = _cap(name, sp, n)
    for k, n in containers_in(goods).items():
        room[k] = float(CONTAINERS[k]["holds"]) * n
    free = max(0, sp["open"] - int(math.ceil(container_spaces(goods) - 1e-9)))
    upper = min(free, max(0, sp["upper"]))
    room["upper floor"] = upper * 30.0
    room["floor"] = (free - upper) * 30.0
    left = {i: float(q) for i, q in goods.items() if q > 1e-9 and i not in CONTAINERS}   # the containers are counted, not kept in one
    out = []
    used = {}

    def put(item, kind, q):
        floor_like = kind in ("floor", "upper floor")
        wt = stacked_weight(item) if floor_like else weight_of(item)
        take = min(q, room[kind] / wt) if wt > 0 else q
        if take <= 1e-9:
            return 0.0
        room[kind] -= take * wt
        used[kind] = used.get(kind, 0.0) + take * wt
        out.append({"kind": kind, "item": item, "qty": round(take, 6)})
        return take

    for item, kind, q in (book or []):                                        # the book's keep rules (u6 §4 moment 2)
        if item in left and kind in room and (kind in ("floor", "upper floor") or suits(CONTAINERS.get(kind) or SPACES[kind], item)):
            left[item] -= put(item, kind, min(left[item], float(q) if q is not None else left[item]))
    order = sorted(left, key=lambda i: (-float(I.get(i, {}).get("spoil", 0.0)), i))
    for item in order:
        cands = [k for k in room if k not in ("floor", "upper floor") and suits(CONTAINERS.get(k) or SPACES[k], item)]
        cands += ["upper floor", "floor"]
        for kind in sorted(cands, key=lambda k: _rank(item, k, season, cold)):
            if left.get(item, 0.0) <= 1e-9:
                break
            if room.get(kind, 0.0) <= 1e-9:
                continue
            left[item] -= put(item, kind, left[item])
    left = {i: round(q, 6) for i, q in left.items() if q > 1e-6}
    fl = used.get("floor", 0.0) + used.get("upper floor", 0.0)
    return {"portions": out, "left": left, "floor_kg": round(fl, 6), "used": {k: round(v, 6) for k, v in used.items()},
            "free_spaces": free, "floor_spaces": int(math.ceil(fl / 30.0 - 1e-9)) + int(math.ceil(container_spaces(goods) - 1e-9))}


# ---------------------------------------------------------------------------------------------------------------------- keeping
def _hazard(r, k) -> float:
    """A penalty multiplies the hazard, never the share (wave1 §2.1): r' = 1 - (1 - r)^k."""
    r = min(1.0, max(0.0, float(r)))
    return 1.0 - (1.0 - r) ** float(k) if r < 1.0 else 1.0


def rate(p, item, kind, season, cold) -> float:
    """A good's share lost a night in a portion (u5 §3): its base (well kept, D2-272) with the season (the warm and the frost,
    removed by a cellar for the goods they ruin) and every penalty its place leaves."""
    from cybertron2.engine.data import DECAY
    from cybertron2.engine.data import ITEMS as I
    base = float(I.get(item, {}).get("spoil", 0.0))
    if base <= 0:
        return 0.0
    table = DECAY.get(I.get(item, {}).get("decay") or "default", DECAY["default"])
    s = 1.0
    cellar = kind == "cellar"
    if cold:
        s = PENALTY["frost"] if item in ROOTS and not cellar else (1.0 if item in ROOTS else float(table.get("frozen", 1.0)))
    elif season == "summer" and not (cellar and item in WARM):
        s = float(table.get("warm", 1.0))
    return _hazard(base * s, factor(item, kind, season, cold))


def book_keeps(w, bid) -> list:
    """The `keep` rules of the household that holds a building, as the sort reads them: [(item, kind, qty)]."""
    try:
        from cybertron2.engine import book as BK
    except ImportError:                                                       # pragma: no cover
        return []
    return BK.keeps(w, bid)


def rates(w, bid) -> dict:
    """A store's goods tonight, spoiled by portion (u5 §3): {item: the share lost over all of it}."""
    from cybertron2.engine.owners import goods as GO
    goods, node = w.goods(BL.store_of(w, bid)), BL.node_of(w, bid)
    season, cold = w.calendar()["season"], EV.cold(w, node)
    lv = BL.kept(w, bid, "level")                                              # in levels (brief 4 §3), else None
    if lv is not None and int(lv) <= 1:                                       # a failing store is the open (brief 4 §3)
        where = "open_wet" if EV.wet(w, node) else "open_dry"
        return {i: GO.spoil_rate(w.p, i, where, season, cold) for i in goods}
    damp = float(w.p["wear"]["damp"].get(str(int(lv)), 1.0)) if lv is not None else 1.0
    pt = portions(BL.space(w, bid), goods, book_keeps(w, bid), season, cold)
    lost, have = {}, {}
    for x in pt["portions"]:
        r = rate(w.p, x["item"], x["kind"], season, cold)
        lost[x["item"]] = lost.get(x["item"], 0.0) + x["qty"] * min(1.0, r * damp)
        have[x["item"]] = have.get(x["item"], 0.0) + x["qty"]
    for i, q in pt["left"].items():                                           # no room: loose on the floor at its worst
        r = rate(w.p, i, "floor", season, cold)
        lost[i] = lost.get(i, 0.0) + q * min(1.0, r * damp)
        have[i] = have.get(i, 0.0) + q
    return {i: (lost[i] / have[i] if have[i] > 1e-12 else 0.0) for i in lost}


def in_hand_rate(w, name, item, season, cold) -> float:
    """In hand (u5 §3): fresh foods x1.5, unless carried in a creel or basket."""
    from cybertron2.engine.owners import goods as GO
    from cybertron2.engine.data import ITEMS as I
    from cybertron2.engine.data import KEEP_DAYS
    r = GO.spoil_rate(w.p, item, "hand", season, cold)
    fresh = float(KEEP_DAYS.get(item, 99)) <= 4 and float(I.get(item, {}).get("food", 0.0)) > 0
    if fresh and not any(float(w.goods(w.hands(name)).get(x, 0.0)) >= 1 for x in ("creel", "basket")):
        return _hazard(r, PENALTY["in hand"])
    return r


# ---------------------------------------------------------------------------------------------------------------------- vermin
def vermin_portions(w, bid) -> list:
    """[(item, qty, kind)] of a building's vermin goods by where they lie, and its lots hung inside (0.3)."""
    from cybertron2.engine.features.processing import api as PROC
    goods = w.goods(BL.store_of(w, bid))
    pt = portions(BL.space(w, bid), goods, book_keeps(w, bid), w.calendar()["season"], EV.cold(w, BL.node_of(w, bid)))
    out = [(x["item"], x["qty"], x["kind"]) for x in pt["portions"] if x["item"] in VERMIN]
    out += [(i, q, "floor") for i, q in pt["left"].items() if i in VERMIN]
    for cid, c in PROC.lots(w.s["containers"], bid).items():
        if c.get("in") == bid:
            out += [(i, float(q), "smoke loft") for i, q in sorted(c["goods"].items()) if i in VERMIN and q > 1e-9]
    return out


def exposed(w, bid) -> float:
    """A building's exposed store (u5 §5): sum of its vermin goods by their exposure (rats and mice alike, their mean)."""
    return sum(q * 0.5 * (exposure(k, "rats") + exposure(k, "mice")) for _, q, k in vermin_portions(w, bid))


def household_exposure(w, hh) -> float:
    """E_h (u5 §6): the exposure-weighted share of a household's vermin goods, sum q x exposure / sum q over its buildings, at most 1;
    0 with none."""
    tot = ex = 0.0
    for bid in sorted(BL.ids(w)):
        if not BL.store_of(w, bid) or BL.kept(w, bid, "monument") or not any(c["claimant"] == hh for c in w.claims_on(("building", bid))):
            continue
        for _, q, k in vermin_portions(w, bid):
            tot += q
            ex += q * 0.5 * (exposure(k, "rats") + exposure(k, "mice"))
    return min(1.0, ex / tot) if tot > 1e-9 else 0.0


def illness(w, name) -> float:
    """Vermin's factor on an adult's sudden illness (u5 §6; G11, a first magnitude, est.): 1 + 2 x min(1, R / 120) x E_h, R the rats a
    km2 in the household's home area, E_h its exposure. 1 without the wild layer, rats or a household."""
    hh = w.household_of(name)
    if not hh:
        return 1.0
    R = rats_at(w, w.at(name))
    if R <= 0:
        return 1.0
    return 1.0 + float(ILLNESS["most"]) * min(1.0, R / float(ILLNESS["rats"])) * household_exposure(w, hh)


def rats_at(w, node) -> float:
    return sum(f(w, node) for f in PKG.hook("place.rats")) if node is not None else 0.0   # the packages' rats there (`place.rats`)


# ---------------------------------------------------------------------------------------------------------------------- words
def store_line(sp, goods, book=None) -> str:
    """The store by portion (u5 §7): '735 grain (400 in the chest, 300 in 6 sacks, 35 loose on the floor), 80 salt fish in brine in
    the salting tub'. Facts, never advice."""
    from cybertron2.engine.amounts import show
    pt = portions(sp, goods, book)
    by = {}
    for x in pt["portions"]:
        by.setdefault(x["item"], []).append(x)
    for i, q in pt["left"].items():
        by.setdefault(i, []).append({"kind": "none", "item": i, "qty": q})
    cs = containers_in(goods)
    bits = []
    for item in sorted(by, key=lambda i: -sum(x["qty"] for x in by[i])):
        tot = sum(x["qty"] for x in by[item])
        if tot <= 0.05:
            continue
        parts = []
        for x in by[item]:
            k = x["kind"]
            if k in CONTAINERS:
                n = cs.get(k, 0)
                where = (f"in brine in {WORDS[k][0]}" if k in ("salting tub", "barrel") and item in SALTED else
                         f"in {WORDS[k][0]}" if n == 1 and k in ("chest", "salting tub") else
                         f"in a {k}" if n == 1 else f"in {n} {WORDS[k][1]}")
            elif k == "none":
                where = "with no room for it"
            else:
                where = SPACES[k]["words"]
            parts.append((x["qty"], where))
        if len(parts) == 1:                                                   # all loose on the floor: the plain case, unsaid
            bits.append(f"{show(round(tot, 1))} {item}" + ("" if parts[0][1] == SPACES["floor"]["words"] else f" {parts[0][1]}"))
        else:
            bits.append(f"{show(round(tot, 1))} {item} (" + ", ".join(f"{show(round(q, 1))} {wh}" for q, wh in parts) + ")")
    return ", ".join(bits)


# ---------------------------------------------------------------------- what an act drew from the stores, in words (D4-96)
def store_name(here, cid) -> str:
    if cid.startswith("stock:"):
        return f"{BL.name_of(here, cid[len('stock:'):])}'s store"
    c = here.thing(cid) or {}
    door = BL.name_of(here, c["door"]) if BL.exists(here, c.get("door") or "") else None
    return f"what lies at the door of {door}" if door else "what lies here"


def drew_reset(here) -> int:
    """The mark in today's draws where this act starts."""
    try:
        return len(here.today().get("drawn") or [])
    except KeyError:
        return -1


def drew_words(here, start) -> str:
    """' (from the Hearne hut's store: 10 flour, 1 timber)': what an act took from the stores rather than one's hands (D4-96)."""
    if start < 0:
        return ""
    got = {}
    for d in (here.today().get("drawn") or [])[start:]:
        if d["by"] == here.name and not d.get("taken"):
            got.setdefault(d["cid"], {}).setdefault(d["item"], 0.0)
            got[d["cid"]][d["item"]] += d["qty"]
    if not got:
        return ""
    return " (from " + "; ".join(f"{store_name(here, c)}: " + ", ".join(f"{show(q)} {i}" for i, q in g.items()) for c, g in got.items()) + ")"
