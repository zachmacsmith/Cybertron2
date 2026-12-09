"""The parcels' owner (DA-20): a parcel's record (s["parcels"][pid]) apart from its field holdings (engine/features/farming/state.py) and the
fields a feature keeps on it (a field's works, farm.py): its ground (what covers it, what it was, the clearing of it), the stocks it
holds (`res`: grass, wood, dead wood, fish, wild plants, dung; drawn from, added to, grown, borne), its fence, and the marks a day
leaves on it for its signs (a hunt, a slaughter, a fight). A change to a parcel goes through here. A building raised on it is the
buildings' (through world.p_raise); plots changing hands (world.p_plots) change claims and holdings at once and stay in world until
those owners meet. A leaf: it knows the store only.

`at` is the parcel's place (its node). Runtime operations take (w, at, pid, ...); load operations take the state.
"""
from __future__ import annotations

import math

from cybertron2.engine.data import FENCES


def _set(w, at, pid, field, value):
    w.apply("set", at, ref=("parcel", pid), field=field, value=value)


def _res(w, at, pid, key, fields, init=None):
    w.apply("set_res", at, parcel=pid, key=key, fields=fields, **({"init": init} if init is not None else {}))


# ---------------------------------------------------------------------------------------------------------------------- load
def parcel(s, pid, par) -> None:
    """A parcel's record as the world file gives it (made by world.seed_parcels)."""
    s["parcels"][pid] = par


def joined(s, a, b) -> None:
    """Two parcels next to each other: b's neighbours gain a."""
    s["parcels"][b]["adj"].append(a)


def stock_made(s, pid, key, rec) -> None:
    """A stock the world's making gives a parcel (the shallows, willow, a wild plant kind) or shares with others of its water."""
    s["parcels"][pid]["res"][key] = rec


def stock_gone(s, pid, key) -> None:
    """A stock the world's making replaces (one parcel's `plants` by the kinds that suit it)."""
    del s["parcels"][pid]["res"][key]


def stock_seeded(s, pid, key, **fields) -> None:
    """A stock's amount or capacity as the world's making leaves it (a beaver's dam there from the start)."""
    s["parcels"][pid]["res"][key].update(fields)


# ---------------------------------------------------------------------------------------------------------------------- primitives
def p_draw(w, parcel, key, qty):
    """Taken from a stock: what was there to take. A holding's standing crop is farming's (reap)."""
    r = w.s["parcels"][parcel]["res"][key]
    q = min(qty, r["S"])
    r["S"] = round(r["S"] - q, 4)
    return q


def p_add_res(w, parcel, key, qty):
    """A resource stock added to (brash left as dead wood: D2-156)."""
    r = w.s["parcels"][parcel]["res"].get(key)
    if r is None:
        return 0.0
    r["S"] = round(r["S"] + float(qty), 4)
    r["K"] = max(r["K"], r["S"])
    return qty


def p_set_res(w, parcel, key, fields, init=None):
    """A resource stock's fields set by nature's night (regrowth, shedding, rot, dung): D4-7, D2-156; `init` makes it if missing."""
    res = w.s["parcels"][parcel]["res"]
    if key not in res:
        res[key] = dict(init or {"S": 0.0, "K": 0.0, "r": 0.0})
    res[key].update(fields)
    return dict(res[key])


# ---------------------------------------------------------------------------------------------------------------------- its stocks
def stands(w, at, pid, key, S) -> None:
    """What a stock holds tonight after growing, shedding or rotting (D4-7, D2-156)."""
    _res(w, at, pid, key, {"S": S})


def dead_wood(w, at, pid, S) -> None:
    """The dead wood lying tonight (fallen, shed, rotted, blown down; D2-156): the most it holds rises with it."""
    _res(w, at, pid, "dead", {"S": S, "K": max(w.s["parcels"][pid]["res"]["dead"]["K"], S)})


def dunged(w, at, pid, S) -> None:
    """The dung lying where beasts stand (D2-45), begun if there was none."""
    _res(w, at, pid, "dung", {"S": S}, init={"S": 0.0, "K": 1e9, "r": 0.0})


def at_most(w, at, pid, key, K, S=None) -> None:
    """The most a stock bears now (willow's stools cut or back in spring, ground flooded by a dam), what stands cut to it."""
    _res(w, at, pid, key, {"K": K} if S is None else {"K": K, "S": S})


def year_swing(w, at, pid, key, f) -> None:
    """A wild plant's year: how far it bears above or below its season (wild_plants.md)."""
    _res(w, at, pid, key, {"f": f})


# ---------------------------------------------------------------------------------------------------------------------- its ground
def became(w, at, pid, cover, was=None) -> None:
    """Its ground turned to another cover (a felled forest to scrub, scrub back to forest), and what it was when that is kept."""
    _set(w, at, pid, "cover", cover)
    if was is not None:
        _set(w, at, pid, "was", was)


def clearing(w, at, pid, done) -> None:
    """The work done clearing it for a field."""
    _set(w, at, pid, "clearing", done)


def clearing_built(w, at, pid, done) -> None:
    """The work done clearing it for building (02zh §8)."""
    _set(w, at, pid, "clearing_built", done)


def cleared_for_building(w, at, pid) -> None:
    """Cleared for building (02zh §8): built ground, no longer farmland (no crop, no holdings, no grass)."""
    cover = w.s["parcels"][pid]["cover"]
    for f, v in (("cover", "built"), ("clearing_built", None), ("clearing", None), ("was", cover), ("crop", None), ("shares", None)):
        _set(w, at, pid, f, v)
    if "grass" in w.s["parcels"][pid]["res"]:
        _res(w, at, pid, "grass", {"S": 0.0, "K": 0.0})


def cleared_to_field(w, at, pid, fertility) -> None:
    """Cleared to a field (Zach, 24 Oct): fallow, unbroken, its soil as the clearing leaves it."""
    cover = w.s["parcels"][pid]["cover"]
    for f, v in (("cover", "field"), ("clearing", None), ("was", cover), ("crop", None), ("last_crop", "fallow"), ("broken", 0.0),
                 ("fertility", fertility)):
        _set(w, at, pid, f, v)


def fence(w, at, pid, fc) -> None:
    """Its fence (D2-130, D4-114) as worked, mended, finished, worn or its gate set (D2-132)."""
    _set(w, at, pid, "fence", fc)


# ---------------------------------------------------------------------------------------------------------------------- the day's marks
def _today(w, at, pid, field, key, new) -> None:
    """Today's list of a mark on it (for its signs, D4-71, D4-74): a new day starts it again."""
    rec = w.s["parcels"][pid].get(field) or {}
    old = list(rec.get(key) or []) if rec.get("day") == w.d else []
    _set(w, at, pid, field, {"day": w.d, key: old + list(new)})


def grazed(w, at, pid, head) -> None:
    """Beasts that grazed it tonight (a head count; written by herding's feed, read by farming's stubble, item 2 of DA-24): two
    herds on it in a night add up."""
    rec = w.s["parcels"][pid].get("grazed") or {}
    old = int(rec.get("head", 0)) if rec.get("day") == w.d else 0
    _set(w, at, pid, "grazed", {"day": w.d, "head": old + int(head)})


def hunted(w, at, pid, kill) -> None:
    """A beast killed on it today (signs.HUNTED)."""
    _today(w, at, pid, "hunted", "kills", [kill])


def slaughtered(w, at, pid, kill) -> None:
    """A beast of a herd slaughtered on it today (D4-71)."""
    _today(w, at, pid, "slaughter", "kills", [kill])


def fought(w, at, pid, fights) -> None:
    """Fights on it tonight (D4-74)."""
    _today(w, at, pid, "fight", "fights", fights)


# ---------------------------------------------------------------------- fences round a parcel and gates (D2-130, D2-132)
def fence_need(par, kind) -> dict:
    """What a whole fence of this kind round this parcel takes: work units and materials, x the square root of its size."""
    d = FENCES[kind]
    r = math.sqrt(max(1.0, float(par["size"])))
    return {"units": float(d["units"]) * r, "inputs": {i: q * r for i, q in d["inputs"].items()}}


def fence_word(kind) -> str:
    return FENCES[kind]["words"][0]
