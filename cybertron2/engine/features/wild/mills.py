"""The weirs and mills in the water: what a weir holds and lets by, its sections and wear, its trap, and the mill's water and rate (moved from layer.py).
"""
from __future__ import annotations

from cybertron2.engine.features.building import state as BD
from cybertron2.engine.features.wild import gear as GR
from cybertron2.engine.features.wild import runs as RU
from cybertron2.engine.features.wild import riverside as WRS
from cybertron2.engine.features.wild import layer as WL


def is_weir(b) -> bool:
    return (b or {}).get("monument") == "weir"


def weirs(w, node) -> list:
    """The finished weirs at a village, [(bid, building)]."""
    return [(bid, b) for bid, b in sorted(w.s["buildings"].items()) if is_weir(b) and b.get("node") == node and not b.get("unfinished")]


def mill_water(w, b):
    """A water wheel's water: the river parcel at its building, or beside it (the leat's), the first by name; else the village's own
    river water (a leat brought from it); None off a river."""
    par = w.s["parcels"].get(b.get("parcel")) or {}
    for q in [b.get("parcel")] + sorted(par.get("adj") or []):
        if WRS._river_parcel(w, q):
            return q
    return next((q for q, p in sorted(w.s["parcels"].items()) if p.get("node") == b.get("node") and WRS._river_parcel(w, q)), None)


def has_gap(w, b) -> bool:
    """A weir, or a water wheel on a river that a run passes (brief 5 §3a): a gap, open or shut. A mill elsewhere has none."""
    if is_weir(b):
        return True
    if not (b.get("fittings") or {}).get("water wheel") or not WL.on(w) or not (w.s.get("wild") or {}).get("state"):
        return False
    return mill_water(w, b) is not None and RU.on_river(WL.model(w), b.get("node"))


def gap(b) -> str:
    """A gap's state: a new weir's and a new water wheel's are shut (as built to fish, and as a miller builds it)."""
    return str(b.get("gap") or "shut")


def mills(w, node) -> list:
    return [(bid, b) for bid, b in sorted(w.s["buildings"].items()) if b.get("node") == node and not b.get("unfinished")
            and (b.get("fittings") or {}).get("water wheel") and has_gap(w, b)]


def made(b) -> dict:
    """The wild's fields on a building as it is made, seeded or raised (`building.made`): a weir's crew, a weir's or a mill's gap
    (brief 5 §3), a weir's sections (D2-210)."""
    return {k: list(b[k]) if isinstance(b[k], list) else b[k] for k in ("crew", "gap", "sections") if b.get(k) is not None}


def sections_now(w, at, bid, secs) -> None:
    """A weir's sections now (D2-210): worn tonight, mended, built or rebuilt in timber."""
    w.apply("set", at, ref=("building", bid), field="sections", value=secs)


def sections(b) -> list:
    """A weir's sections (D2-210) as [{"m": wattle | timber, "foot": a stone footing, "level": 5 to 0}], first to last: position decides
    share and hold, material wear and cost (engine/features/wild/gear.py, W-69). A material's name alone is a sound section of it at the building's
    level (an old world's list); a weir built before the sections is one wattle section, at the building's level."""
    from cybertron2.engine.features.building import buildings as BL
    if b.get("sections"):
        return GR.normal(b["sections"], BL.level(b))
    return [{"m": "wattle", "foot": False, "level": BL.level(b)}]


def weir_share(b) -> float:
    """What a weir takes of each run passing tonight (D2-210): each section's share by its place and condition, all of it x `open`
    with the gap open (engine/features/wild/gear.py)."""
    return GR.share(sections(b), gap(b))


def weir_hold(b) -> float:
    """What a weir's traps hold a night, in kg (D2-210, D2-258): each section's by its place and condition."""
    return GR.hold(sections(b))


def water_kind(w, m, pid) -> str:
    """A weir's water (D2-210): an upland beck (a brook high up), a large river (the stretch holds big river), else a lowland river."""
    from cybertron2.engine.data import WATER_WORKS
    land = (w.s["parcels"].get(pid) or {}).get("land") or {}
    if land.get("river") == "brook" and float(land.get("elevation", 0.0)) >= float(WATER_WORKS["weir"]["wear"]["beck_m"]):
        return "beck"
    return "large" if float(RU.net(m).big.get(f"v:{w.s['parcels'][pid]['node']}", 0.0)) > 0 else "lowland"


def _weir_wear(w, m, bid, b, flow) -> list:
    """A weir's sections worn tonight (D2-210): each loses Poisson(base x material x water x flow x the gap shut in high water x ice)
    levels; the building's level is its best section's. Returns the levels each lost."""
    from cybertron2.engine.features.building import buildings as BL
    from cybertron2.engine.data import WATER_WORKS
    W = WATER_WORKS["weir"]
    E = W["wear"]
    node = b["node"]
    ice = float(E["ice"]) if w.cold(node) else (float(E["thaw"]) if w.d >= 2 and w.cold(node, w.d - 1) and w.cold(node, w.d - 2) else 1.0)
    high = flow in ("high", "spate", "flood")
    x = float(E["base"]) * float(E["water"][water_kind(w, m, b["parcel"])]) * float(E["flow"][flow]) * ice \
        * (float(E["gap_high"]) if high and gap(b) == "shut" else 1.0)
    secs = sections(b)
    lost = []
    for j, sc in enumerate(secs):
        mat = GR.wear_of(sc)                                             # by material (and footing), not position (W-69)
        n = WL._poisson(w.rng("weir-wear", w.d, bid, j), x * mat, 5) if int(sc["level"]) > 0 else 0
        lost.append(n)
        sc["level"] = max(0, int(sc["level"]) - n)
    if any(lost):
        sections_now(w, node, bid, secs)
        best = max(int(sc["level"]) for sc in secs)
        if best != BL.level(b):
            BL.set_level(w, node, bid, best)
        BD.broke(w, node, bid, level=best, by=[flow] + (["ice"] if ice > 1 else []), sections=lost)
    return lost


def mill_rate(w, b) -> float:
    """A water mill's rate by its gap (brief 5 §3a.1): shut, full; open, `open_rate` (the head of water lost)."""
    from cybertron2.engine.data import WATER_WORKS
    return float(WATER_WORKS["mill"]["open_rate"]) if has_gap(w, b) and gap(b) == "open" else 1.0


def _dam_stops(w, m) -> dict:
    """Each stretch's share of a run going up held below its shut dams tonight: {stretch: share}."""
    from cybertron2.engine.data import WATER_WORKS
    out = {}
    for node in sorted({b.get("node") for b in w.s["buildings"].values()}):
        n = sum(1 for _, b in mills(w, node) if gap(b) == "shut")
        if n:
            out[f"v:{node}"] = 1.0 - (1.0 - float(WATER_WORKS["mill"]["stop"])) ** n
    return out


def weir_trap(w, bid):
    """The weir's own traps (a set thing at its parcel, `weir`: its building), or None."""
    return next((cid for cid, c in sorted(w.s["containers"].items()) if c.get("kind") == "set" and (c.get("set") or {}).get("weir") == bid),
                None)


def _weir_trap_make(w, bid, b) -> str:
    """The weir's traps, made the first night it stands: anyone's set thing by brief 4c's rules, known to its crew."""
    from cybertron2.engine import things as TH
    cid = weir_trap(w, bid)
    if cid is not None:
        return cid
    crew = list(b.get("crew") or [])
    by = crew[0] if crew else None
    cid = w.apply("new_thing", b["node"], node=b["node"], parcel=b["parcel"], kind="set", by=by, crew=crew,
                  set={"method": "trap in water", "weir": bid, "life": 0, "base": 0.0, "set_day": w.d, "line": 1, "holds": 0})
    for n in crew:
        if n in w.s["people"] and w.s["people"][n].get("alive", True):
            TH.remember(w, n, cid, "put")
    return cid
