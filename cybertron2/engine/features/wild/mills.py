"""The weirs and mills in the water: what a weir holds and lets by, its sections and wear, its trap, and the mill's water and rate (moved from layer.py).
"""
from __future__ import annotations

from cybertron2.engine.features.building import api as BL
from cybertron2.engine.features.wild import gear as GR
from cybertron2.engine.features.wild import runs as RU
from cybertron2.engine.features.wild import riverside as WRS
from cybertron2.engine.features.wild import layer as WL
from cybertron2.engine.data import WATER_WORKS
from cybertron2.engine.features.weather import api as EV


# A weir or a mill is a building: asked of building by its id (DA-25 R1), with the wild's own fields on it (its crew, gap and
# sections: building.kept). `x` is a World or a place view; a mill's water needs the World.
def is_weir(x, bid) -> bool:
    return BL.kept(x, bid, "monument") == "weir"


def weirs(w, node) -> list:
    """The finished weirs at a village: their ids."""
    return [bid for bid in sorted(BL.ids(w, node, built=True)) if is_weir(w, bid)]


def mill_water(w, bid):
    """A water wheel's water: the river parcel at its building, or beside it (the leat's), the first by name; else the village's own
    river water (a leat brought from it); None off a river."""
    pid = BL.parcel_of(w, bid)
    par = w.s["parcels"].get(pid) or {}
    for q in [pid] + sorted(par.get("adj") or []):
        if WRS._river_parcel(w, q):
            return q
    node = BL.node_of(w, bid)
    return next((q for q, p in sorted(w.s["parcels"].items()) if p.get("node") == node and WRS._river_parcel(w, q)), None)


def has_gap(w, bid) -> bool:
    """A weir, or a water wheel on a river that a run passes (brief 5 §3a): a gap, open or shut. A mill elsewhere has none."""
    if is_weir(w, bid):
        return True
    if not BL.fitted(w, bid, "water wheel") or not WL.on(w) or not (w.s.get("wild") or {}).get("state"):
        return False
    return mill_water(w, bid) is not None and RU.on_river(WL.model(w), BL.node_of(w, bid))


def gap(x, bid) -> str:
    """A gap's state: a new weir's and a new water wheel's are shut (as built to fish, and as a miller builds it)."""
    return str(BL.kept(x, bid, "gap") or "shut")


def mills(w, node) -> list:
    """The finished mills with a gap at a village: their ids."""
    return [bid for bid in sorted(BL.ids(w, node, built=True, fitting="water wheel")) if has_gap(w, bid)]


def made(b) -> dict:
    """The wild's fields on a building as it is made, seeded or raised (`building.made`): a weir's crew, a weir's or a mill's gap
    (brief 5 §3), a weir's sections (D2-210)."""
    return {k: list(b[k]) if isinstance(b[k], list) else b[k] for k in ("crew", "gap", "sections") if b.get(k) is not None}


def sections_now(w, at, bid, secs) -> None:
    """A weir's sections now (D2-210): worn tonight, mended, built or rebuilt in timber."""
    w.apply("set", at, ref=("building", bid), field="sections", value=secs)


def sections(x, bid) -> list:
    """A weir's sections (D2-210) as [{"m": wattle | timber, "foot": a stone footing, "level": 5 to 0}], first to last: position decides
    share and hold, material wear and cost (engine/features/wild/gear.py, W-69). A material's name alone is a sound section of it at the building's
    level (an old world's list); a weir built before the sections is one wattle section, at the building's level."""
    secs = BL.kept(x, bid, "sections")
    if secs:
        return GR.normal(secs, BL.level(x, bid))
    return [{"m": "wattle", "foot": False, "level": BL.level(x, bid)}]


def weir_share(x, bid) -> float:
    """What a weir takes of each run passing tonight (D2-210): each section's share by its place and condition, all of it x `open`
    with the gap open (engine/features/wild/gear.py)."""
    return GR.share(sections(x, bid), gap(x, bid))


def weir_hold(x, bid) -> float:
    """What a weir's traps hold a night, in kg (D2-210, D2-258): each section's by its place and condition."""
    return GR.hold(sections(x, bid))


def water_kind(w, m, pid) -> str:
    """A weir's water (D2-210): an upland beck (a brook high up), a large river (the stretch holds big river), else a lowland river."""
    land = (w.s["parcels"].get(pid) or {}).get("land") or {}
    if land.get("river") == "brook" and float(land.get("elevation", 0.0)) >= float(WATER_WORKS["weir"]["wear"]["beck_m"]):
        return "beck"
    return "large" if float(RU.net(m).big.get(f"v:{w.s['parcels'][pid]['node']}", 0.0)) > 0 else "lowland"


def _weir_wear(w, m, bid, flow) -> list:
    """A weir's sections worn tonight (D2-210): each loses Poisson(base x material x water x flow x the gap shut in high water x ice)
    levels; the building's level is its best section's. Returns the levels each lost."""
    W = WATER_WORKS["weir"]
    E = W["wear"]
    node = BL.node_of(w, bid)
    ice = float(E["ice"]) if EV.cold(w, node) else (float(E["thaw"]) if w.d >= 2 and EV.cold(w, node, w.d - 1) and EV.cold(w, node, w.d - 2) else 1.0)
    high = flow in ("high", "spate", "flood")
    x = float(E["base"]) * float(E["water"][water_kind(w, m, BL.parcel_of(w, bid))]) * float(E["flow"][flow]) * ice \
        * (float(E["gap_high"]) if high and gap(w, bid) == "shut" else 1.0)
    secs = sections(w, bid)
    lost = []
    for j, sc in enumerate(secs):
        mat = GR.wear_of(sc)                                             # by material (and footing), not position (W-69)
        n = WL._poisson(w.rng("weir-wear", w.d, bid, j), x * mat, 5) if int(sc["level"]) > 0 else 0
        lost.append(n)
        sc["level"] = max(0, int(sc["level"]) - n)
    if any(lost):
        sections_now(w, node, bid, secs)
        best = max(int(sc["level"]) for sc in secs)
        if best != BL.level(w, bid):
            BL.set_level(w, node, bid, best)
        BL.broke(w, node, bid, level=best, by=[flow] + (["ice"] if ice > 1 else []), sections=lost)
    return lost


def mill_rate(w, bid) -> float:
    """A water mill's rate by its gap (brief 5 §3a.1): shut, full; open, `open_rate` (the head of water lost)."""
    return float(WATER_WORKS["mill"]["open_rate"]) if has_gap(w, bid) and gap(w, bid) == "open" else 1.0


def _dam_stops(w, m) -> dict:
    """Each stretch's share of a run going up held below its shut dams tonight: {stretch: share}."""
    out = {}
    for node in sorted({BL.node_of(w, bid) for bid in BL.ids(w)}):
        n = sum(1 for bid in mills(w, node) if gap(w, bid) == "shut")
        if n:
            out[f"v:{node}"] = 1.0 - (1.0 - float(WATER_WORKS["mill"]["stop"])) ** n
    return out


def weir_trap(w, bid):
    """The weir's own traps (a set thing at its parcel, `weir`: its building), or None."""
    return next((cid for cid, c in sorted(w.s["containers"].items()) if c.get("kind") == "set" and (c.get("set") or {}).get("weir") == bid),
                None)


def _weir_trap_make(w, bid) -> str:
    """The weir's traps, made the first night it stands: anyone's set thing by brief 4c's rules, known to its crew."""
    from cybertron2.engine import things as TH
    cid = weir_trap(w, bid)
    if cid is not None:
        return cid
    crew = list(BL.kept(w, bid, "crew") or [])
    by = crew[0] if crew else None
    node = BL.node_of(w, bid)
    cid = w.apply("new_thing", node, node=node, parcel=BL.parcel_of(w, bid), kind="set", by=by, crew=crew,
                  set={"method": "trap in water", "weir": bid, "life": 0, "base": 0.0, "set_day": w.d, "line": 1, "holds": 0})
    for n in crew:
        if n in w.s["people"] and w.s["people"][n].get("alive", True):
            TH.remember(w, n, cid, "put")
    return cid
