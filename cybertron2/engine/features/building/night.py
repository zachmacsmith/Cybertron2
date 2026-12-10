"""Building's night (DA-24 item 4, rule B: building carved whole; DA-25 item 1): a camp falling in after its nights (D2-68); breaks
by structure (H-5, D2-168), a painted line on wattle fading; in levels, wear and damage by the weather (brief 4 §3,
shelter_damage.md §2); the fires in its buildings with sleepers and the heat they burn (D2-157, D4-93); a sleeper's shelter for the
food need (D2-68, brief 4 §3). Moved from night.py, whose `house fires`, `meals` and `buildings` parts ask them through building's
api.
"""
from __future__ import annotations

import math

from cybertron2.engine import fuel as FL
from cybertron2.engine.data import FITTINGS
from cybertron2.engine.features.building import api as BL
from cybertron2.engine.features.building import state as BD
from cybertron2.engine.features.weather import api as EV

FIRE = tuple(f for f, d in FITTINGS.items() if d.get("fire"))   # the fittings a fire burns in
SHELTER = {5: "housed", 4: "worn", 3: "gappy", 2: "damaged", 1: "unsheltered", 0: "unsheltered"}   # a level's shelter (brief 4 §3)


def night(w, rec) -> None:
    """Building's night after the stores': a camp falls in after its nights; breaks by structure, in levels wear and damage by the
    weather."""
    levelled = BL.levels_on(w)
    camps_fall(w, levelled)
    breaks(w, rec, levelled)


def _heat(p, b, cold) -> float:
    """The heat a house's fire burns tonight (D2-157): one fire for its hearths, 1 a normal night and 4 a cold one for each hearth;
    a fire ring alone counts as one; a ring beside a hearth adds nothing (D4-93: one room, one fire)."""
    hp = p["heat"]
    hearths, rings = int(b["fittings"].get("hearth") or 0), int(b["fittings"].get("fire ring") or 0)
    return float(hp["cold" if cold else "normal"]) * max(1, hearths if hearths else rings)


def heat(x, bid, cold) -> float:
    """What a house's fire burns tonight, a normal night or a cold one (D4-93)."""
    return _heat(x.p, BD._rec(x, bid), cold)


def fires(w, where, rec) -> None:
    """Fires in buildings with sleepers, in heat (D2-157, D2-159): fuelled from the store then the woodpile at the door (D4-89); a
    camp's fire in the weather (D4-49, D4-83); the warmth a fire gives by its spaces of floor. `where`: who sleeps where."""
    s, p = w.s, w.p
    hp = p["heat"]
    levelled = BL.levels_on(w)
    for bid, b in s["buildings"].items():
        sleepers = [x for x, y in where.items() if y == bid]
        lit, warm = False, 0.0
        if sleepers and any(b["fittings"].get(f_) for f_ in FIRE):
            hearths, rings = int(b["fittings"].get("hearth") or 0), int(b["fittings"].get("fire ring") or 0)
            if b["structure"] == "camp":                                      # a camp's fire (D4-49), in the weather (D4-83)
                heat_ = float(hp["camp"]) * EV.fire_fuel(w, b["node"]) * (float(p["wear"]["camp_fire"]) if levelled else 1.0)
            else:
                heat_ = _heat(p, b, EV.cold(w, b["node"]))                    # one room, one fire (D4-93); the node's night (D4-109)
            piles = [cid for cid, c in s["containers"].items() if c.get("kind") == "pile" and c.get("door") == bid and not c.get("hidden")]
            if any(FL.burn(w, b["node"], [cid], heat_) for cid in [b["stock"]] + piles):
                lit = True
                if b["structure"] == "camp" and EV.fire_out(w, ("camp", bid), rings > 0, b["node"]):
                    rec.setdefault("fire_out", []).extend(sleepers)              # cooked on, but cold by morning (D4-83)
                    BL.fire_died(w, b["node"], bid)
                spaces = float(hp["hearth_spaces"]) * hearths + float(hp["ring_spaces"]) * rings
                warm = 1.0 if b["structure"] == "camp" else min(1.0, spaces / max(1.0, float(BL.floor(b) or 1)))   # spaces of floor
                if not hearths and b["structure"] != "camp":
                    warm = min(warm, 0.5)                                     # a fire ring half-warms a house in the cold
        if lit and b.get("fire_out") == w.d:
            warm = 0.0
        if sleepers and not lit and any(b["fittings"].get(f_) for f_ in FIRE):
            rec.setdefault("fire_need", {})[bid] = heat_                      # what the fire wanted, for the night line (D4-93)
        BL.fire_tonight(w, b["node"], bid, lit, warm)
        if sleepers:
            rec["hearth"][bid] = {"sleepers": len(sleepers), "lit": lit, "warm": round(warm, 2)}


def shelter(w, bid, floor) -> dict:
    """A sleeper's shelter tonight in a building (D2-68, brief 4 §3, 02zh §2): the state its food need reads (housed, worn, gappy,
    damaged, unsheltered, no fuel, the floor's state without a bed or while the structure is rebuilt), the gear a camp gives (a camp,
    a damaged camp a bedroll's), the night's cold where it stands, and its warmth, hearth and fire for the need. `floor`: sleeping on
    the floor (no bed). With them, its store (eaten from first) and whether a fire cooks there tonight."""
    b, p = w.s["buildings"][bid], w.p
    levelled = BL.levels_on(w)
    camp = b.get("structure") == "camp"
    cold = EV.cold(w, b["node"])
    state = "unsheltered" if b["condition"] == 0 else ("damaged" if b["condition"] == 1 else "housed")
    if levelled and not camp:                                                  # in levels: worn and gappy cost warmth too
        state = SHELTER[BL.level(w, bid)]
    if state == "housed" and (floor or (b.get("works") or {}).get("kind") == "upgrade"):
        state = p["beds"]["floor"]                                              # no bed, or the structure being rebuilt
    if cold and state == "housed" and not b["fire"]:
        state = "no_fuel"
    gear = None
    if state == "housed" and camp:                                             # a camp (D2-68)
        gear = "camp"
    elif levelled and camp and BL.level(w, bid) == 2:                          # a damaged camp: a bedroll's shelter (brief 4 §3)
        state, gear = "unsheltered", "bedroll"
    return {"state": state, "gear": gear, "cold": cold, "camp": camp, "warm": b.get("warm", 1.0),
            "hearth": bool(b["fittings"].get("hearth")), "fire": bool(b["fire"]), "store": b["stock"],
            "cooks": any(b["fittings"].get(f_) for f_ in FIRE) and bool(b["fire"])}


def camps_fall(w, levelled) -> None:
    """A camp falls in after its nights (D2-68); not with shelter in levels, which has no fixed life (brief 4 §3)."""
    s = w.s
    if levelled:
        return
    for bid, b in s["buildings"].items():
        if b.get("lasts_until") is not None and w.d >= b["lasts_until"] and b["condition"] > 0:
            BL.fell_in(w, b["node"], bid)
            w.event(b["node"], "build", f"{b['name']} has fallen in", about=[f"building:{bid}"], salience=0.3, tags=["shelter"])


def break_chance(p, structure, cold) -> float:
    """A building's chance to break on a night (H-5, D2-168), from physics `p`: by the night's cold (1 a cold night, 0 not; the
    projection passes the share of the people whose night is cold) and by its structure."""
    br = p["breaks"]
    return (float(br["cold"]) * cold + float(br["p"]) * (1 - cold)) * float(br["structure"].get(structure, 1.0))


def breaks(w, rec, levelled) -> None:
    """Breaks (H-5) by structure (D2-168); in levels, wear and damage by the weather (brief 4 §3); with each break of a wattle
    building, one painted line on it fades (building_lines.md), in levels as without."""
    s, p = w.s, w.p
    for bid, b in s["buildings"].items():
        if levelled:
            if not b.get("unfinished") and BL.level(w, bid) > 0 and wear(w, bid, b, p):
                rec["breaks"].append(bid)
                _paint_fades(w, bid, b)
            continue
        q = break_chance(p, b["structure"], 1.0 if EV.cold(w, b["node"]) else 0.0)
        if not b.get("unfinished") and b["condition"] > 0 and w.rng("break", w.d, bid).random() < q:
            BL.lost_condition(w, b["node"], bid)
            BL.broke(w, b["node"], bid, to=b["condition"])
            rec["breaks"].append(bid)
            _paint_fades(w, bid, b)


def _paint_fades(w, bid, b) -> None:
    """A break of a wattle building: its oldest painted line fades away with the damp (carved lines last)."""
    painted = [ln for ln in b.get("lines") or [] if ln.get("how") == "paint"]
    if b["structure"] == "wattle" and painted:
        gone = sorted(painted, key=lambda ln: (int(ln.get("day", -1)), int(ln["slot"])))[0]
        BL.line_faded(w, b["node"], bid, gone)
        BL.changed(w, b["node"], bid, f"the painted words {BL.spot_words(b, int(gone['slot']))} of {b['name']} have faded "
                   "away with the damp", None)


def wear(w, bid, b, p) -> bool:
    """A building's night in levels (brief 4 §3, shelter_damage.md §2): minor wear (a level) and serious damage (as many levels as
    its cause is severe), both by structure, times the night's weather where it stands and the root of its floor; a camp's three
    states wear faster and a gale flattens one. Returns whether it lost a level."""
    W = p["wear"]
    node, st_ = b["node"], b.get("structure", "wattle")
    rng = w.rng("wear", w.d, bid)
    lab = EV.weather(w, node)
    v = EV.values(w, node) or {}
    causes = []
    if EV.cold(w, node):
        causes.append("frost")
    if lab == "heavy rain":
        causes.append("heavy rain")
    if lab == "gale" or float(v.get("storm", 0.0) or 0.0) >= float(W["storm"]):
        causes.append("gale")
    elif float(v.get("wind", 0.0) or 0.0) >= float(W["strong_wind"]):
        causes.append("strong wind")
    if EV.snow_lying(w, node) and st_ != "stone":
        causes.append("snow")
    if lab == "heavy rain" and int((w.s["parcels"].get(b.get("parcel")) or {}).get("height", 1)) == 0 and st_ != "stone":
        causes.append("flood")
    if b.get("monument") == "weir":                                           # a weir wears by its sections, by the river (D2-210:
        return False                                                           # wild._weir_wear)
    lv = BL.level(w, bid)
    if lv in (3, 4) and w.d - int(b.get("level_since", -999) if b.get("level_since") is not None else -999) >= int(W["unmended_days"]) \
            and b.get("level_since") is not None:
        causes.append("unmended")
    minor_x = serious_x = 1.0
    for c in causes:
        mx, sx = W["weather"][c]
        minor_x *= float(mx)
        serious_x *= float(sx)
    size = math.sqrt(max(1.0, float(b.get("size") or 4)) / float(W["size_ref"]))
    if st_ == "camp":
        if "gale" in causes and lv >= 5 and rng.random() < float(W["camp_flatten"]):
            to = 0
        else:
            q = (float(W["minor"]["camp"]) if lv >= 5 else float(W["camp_down"])) * minor_x
            to = (2 if lv >= 5 else 0) if rng.random() < min(1.0, q) else lv
    else:
        to = lv
        if rng.random() < min(1.0, float(W["serious"].get(st_, 0.001)) * serious_x * size):
            sev = "gale" if "gale" in causes else ("heavy" if ("snow" in causes or "flood" in causes) else "mild")
            odds = W["take"][sev]
            u, acc, n = rng.random(), 0.0, 1
            for i_, o in enumerate(odds):
                acc += float(o)
                if u < acc:
                    n = i_ + 1
                    break
            n = max(1, n - 1) if st_ == "timber" else (min(2, 1 if n < 3 else 2) if st_ == "stone" else n)
            to = lv - n
        elif rng.random() < min(1.0, float(W["minor"].get(st_, 0.01)) * minor_x * size):
            to = lv - 1
    to = max(0, to)
    if to >= lv:
        return False
    BL.set_level(w, node, bid, to)
    BL.broke(w, node, bid, to=BL.COND_OF_LEVEL[to], level=to, by=causes[:2])
    if to <= 0:
        w.event(node, "build", f"{b['name']} has fallen in" if st_ != "camp" else f"{b['name']} was blown flat in the night",
                about=[f"building:{bid}"], salience=0.4, tags=["shelter"])
    return True
