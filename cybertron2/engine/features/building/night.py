"""Building's night (DA-24 item 4, rule B: building carved whole): a camp falling in after its nights (D2-68); breaks by structure
(H-5, D2-168), a painted line on wattle fading; in levels, wear and damage by the weather (brief 4 §3, shelter_damage.md §2). Moved
from night.py, whose `camps fall` and `breaks` parts call them through building's api.
"""
from __future__ import annotations

import math

from cybertron2.engine.features.building import api as BL
from cybertron2.engine.features.weather import api as EV


def camps_fall(w, levelled) -> None:
    """A camp falls in after its nights (D2-68); not with shelter in levels, which has no fixed life (brief 4 §3)."""
    s = w.s
    if levelled:
        return
    for bid, b in s["buildings"].items():
        if b.get("lasts_until") is not None and w.d >= b["lasts_until"] and b["condition"] > 0:
            BL.fell_in(w, b["node"], bid)
            w.event(b["node"], "build", f"{b['name']} has fallen in", about=[f"building:{bid}"], salience=0.3, tags=["shelter"])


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
        q = float(p["breaks"]["cold" if EV.cold(w, b["node"]) else "p"]) * float(p["breaks"]["structure"].get(b["structure"], 1.0))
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
