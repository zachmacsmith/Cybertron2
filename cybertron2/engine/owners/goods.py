"""The goods' owner (DA-20): the containers (a person's hands, a building's stock, a thing at a spot) and the goods, wear and
pieces they hold. A change to `s["containers"]` goes through here: the primitives that make, use up, move and wear goods, applied
through the journal (`w.apply("create", ...)`: each a named operation of this owner), and the load. A leaf beside the data: it knows
the store and the tags, nothing of the features that use goods: a feature's own record of a good (gear's pieces) follows
through the `goods` hooks (engine/packages.py), called inside these primitives.

Thing kinds that are records of a feature (a set's gear and catch: the wild; a lot: process; a carcass's burial: things) keep their
own fields through their own operations; this owner makes the container and holds its goods.
"""
from __future__ import annotations

from cybertron2.engine import packages as PK
from cybertron2.engine import tags as TG
from cybertron2.engine.amounts import show
from cybertron2.engine.data import DECAY, ITEMS
from cybertron2.engine.errors import Refused


# ---------------------------------------------------------------------------------------------------------------------- load
def listed(rows, whose) -> dict:
    """A world file's goods for a container, each a known item: a package's goods with the package off are refused by name."""
    out = {k: float(v) for k, v in (rows or {}).items()}
    unknown = sorted(k for k in out if k not in ITEMS)
    if unknown:
        raise ValueError(f"{whose}: no item {', '.join(map(repr, unknown))} (its package is not installed: packages.INSTALLED)")
    return out


def hands(s, name, goods) -> str:
    """A person's hands, with what they hold from the start."""
    cid = f"hands:{name}"
    s["containers"][cid] = {"kind": "hands", "of": name, "goods": goods, "wear": {}}
    return cid


def stock(s, bid, goods) -> str:
    """A building's stock, with what it holds from the start."""
    cid = f"stock:{bid}"
    s["containers"][cid] = {"kind": "stock", "of": bid, "goods": goods, "wear": {}}
    return cid


def lying(w, cid, t, goods) -> None:
    """A thing lying at its spot from the start (D2-85): a body's fields (seeded remains), its goods, its age."""
    for k in ("of", "body", "died", "cause"):
        if k in t:
            w.s["containers"][cid][k] = t[k] if k != "died" else -int(t[k])
    w.s["containers"][cid]["goods"] = goods
    w.s["containers"][cid]["day"] = -int(t.get("age", 1))


def kept_from_the_start(w, cid, item, q) -> None:
    """Goods a container holds from the start unless its world file gave it some already (a house's hens: engine/features/wild/layer)."""
    w.s["containers"][cid].setdefault("goods", {}).setdefault(item, q)


def given(w, cid, item, q) -> None:
    """A container given an amount of a good outright, as a world file gives it (a probe's or a tool's setting-up, before a day)."""
    w.s["containers"][cid]["goods"][item] = q


def tag_new(w, cid: str) -> None:
    """A thing that has just come to be: its tag (D4-68: T1, T2, ...)."""
    w.s["containers"][cid]["tag"] = TG.give(w, "T")


# ---------------------------------------------------------------------------------------------------------------------- queries
def amount(w, cid, item) -> float:
    """How much of a good a container holds."""
    return float(w.goods(cid).get(item, 0.0))


# ---------------------------------------------------------------------------------------------------------------------- primitives
def add(goods, item, q):
    """The store's sum: an amount added to a container's goods, rounded to the millionth."""
    goods[item] = round(goods.get(item, 0.0) + q, 6)


_HOOKS: dict = {}


def _hooks(point) -> list:
    """The installed features' answers at a goods hook point, resolved once."""
    if point not in _HOOKS:
        _HOOKS[point] = PK.hook("goods." + point)
    return _HOOKS[point]


def _life(item, w) -> float:
    """A tool's life in standard uses: a feature's answer, else the item's own."""
    for f in _hooks("life"):
        n = f(item, w)
        if n is not None:
            return n
    return float(ITEMS[item]["life"])


def p_transfer(w, src, dst, item, qty):
    g = w.goods(src)
    if g.get(item, 0.0) + 1e-9 < qty:
        raise Refused(f"there is only {show(g.get(item, 0.0))} {item} there", code="short")
    b_src, b_dst = g[item], w.goods(dst).get(item, 0.0)
    g[item] = round(g[item] - qty, 6)
    add(w.goods(dst), item, qty)
    for f in _hooks("moved"):
        f(w, w.s["containers"][src], w.s["containers"][dst], item, b_src, b_dst, qty)
    wear = w.s["containers"][src]["wear"]
    if item in wear and g[item] < 1 - 1e-9:                                # the worn tool goes with the last of them
        w.s["containers"][dst]["wear"][item] = wear.pop(item)
    return qty


def p_create(w, dst, item, qty, why=""):
    before = w.goods(dst).get(item, 0.0)
    add(w.goods(dst), item, qty)
    for f in _hooks("created"):
        f(w, w.s["containers"][dst], item, before, w.goods(dst)[item])
    return qty


def p_destroy(w, src, item, qty, why=""):
    g = w.goods(src)
    q = min(qty, g.get(item, 0.0))
    before = g.get(item, 0.0)
    g[item] = round(g.get(item, 0.0) - q, 6)
    for f in _hooks("destroyed"):
        f(w, w.s["containers"][src], item, before, g[item])
    return q


def p_wear(w, container, item, uses):
    """Wear on a tool or weapon (D2-46): a use's wear in standard uses; at its life the tool breaks and one is gone. Pieced gear wears
    its piece in use, which at 0 uses is broken and kept, wanting mending (u3 §3.2); the older tools' lives are converted (D2-310)."""
    c = w.s["containers"][container]
    for f in _hooks("wear"):
        broke = f(w, c, item, uses)
        if broke is not None:
            return broke
    c["wear"][item] = round(c["wear"].get(item, 0.0) + uses, 4)
    if c["wear"][item] >= _life(item, w) - 1e-9:
        c["wear"][item] = 0.0
        p_destroy(w, container, item, 1, "worn out")
        return True
    return False


def p_new_thing(w, node, parcel, kind, **fields):
    """A thing at a spot (world/things_in_places.md): an empty container at a parcel (or, on the road, a stretch), filled by transfer."""
    w.s["seq"] += 1
    cid = f"{kind}:{w.s['seq']}"
    w.s["containers"][cid] = {"kind": kind, "node": node, "parcel": parcel, "goods": {}, "wear": {}, "day": w.d, **fields}
    tag_new(w, cid)
    return cid


# ---------------------------------------------------------------------------------------------------------------------- using up
def use_up(w, at, stores, items, need, worth=None, free=None, why="") -> tuple:
    """A need met from stores in order (LR-1): each store in turn, its goods in `items`' order, each good worth `worth(item)` a unit
    (1 if not given; a good worth nothing is passed over), up to `need` in worth, used up (destroyed, with `why`). `free(cid, item)`
    is what of a good one may take (all it holds if not given: a book's holding back is the caller's). Returns (the worth got, rounded
    to the millionth; [(store, good, qty)] for each good used)."""
    got, took = 0.0, []
    for cid in stores:
        for item in items:
            if got + 1e-9 >= need:                                            # met: the stores after are not looked in
                return round(got, 6), took
            v = worth(item) if worth else 1.0
            if v <= 0:
                continue
            have = free(cid, item) if free else w.goods(cid).get(item, 0.0)
            if have > 1e-9:
                gone = w.apply("destroy", at, src=cid, item=item, qty=min(have, (need - got) / v), why=why)
                got += gone * v
                if gone > 1e-9:
                    took.append((cid, item, float(gone)))
    return round(got, 6), took


def fetch(w, at, stores, dst, item, qty, free=None) -> list:
    """Up to `qty` of a good brought into a container (one's hands) from stores in order, moved whole (LR-1). `free(cid, item)` is
    what of it one may take (all a store holds if not given). Returns [(store, good, qty)] for each store drawn from."""
    took, left = [], qty
    for cid in stores:
        if left <= 1e-9:
            break
        take = min(left, free(cid, item) if free else w.goods(cid).get(item, 0.0))
        if take > 1e-9:
            w.apply("transfer", at, src=cid, dst=dst, item=item, qty=round(take, 6))
            took.append((cid, item, take))
            left -= take
    return took


# ---------------------------------------------------------------------- how a good keeps a night (D2-87): a rule over the goods' rows
def spoil_rate(p, item, where, season, cold, fittings=()) -> float:
    """The share of a good lost a night (D2-87): `where` is "hand", "store" (a building's, kept by its best keeping fitting),
    "open_dry", "open_wet" or "buried". Pure: the engine and the capacity model both use it."""
    base = float(ITEMS.get(item, {}).get("spoil", 0.0))
    table = DECAY.get(ITEMS.get(item, {}).get("decay") or "default", DECAY["default"])
    s = float(table.get("frozen", 1.0)) if cold else (float(table.get("warm", 1.0)) if season == "summer" else 1.0)
    if where in ("store", "hand"):                                             # well kept: the base (D2-272); a store's portions are
        return base * s                                                         # stores.rate's, in hand the creel's (u5 §3)
    if where == "hand":
        return base * s
    if base <= 0:
        return float((table.get("abs") or {}).get(where, 0.0))
    return base * float(table.get(where, 1.0)) * s
