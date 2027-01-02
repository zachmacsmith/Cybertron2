"""The weir and the water mill's gap as the verbs meet them (brief 5 §3, §3a; D2-210; W-69): what the build, set and repair verbs
do with a weir, through the slots `builds`, `sites`, `upgrades`, `repairs`, `sets` and `building_lines` (packages.py). The weir's
state (its sections, its gap) is read by mills.is_weir, mills.sections and mills.gap; its costs are gear.py's."""
from __future__ import annotations

from cybertron2.engine import acting as AC
from cybertron2.engine.features.building import api as BL

import math

from cybertron2.engine.here import Refused, show
from cybertron2.engine.features.wild import gear as GR
from cybertron2.engine.features.wild import mills as WMI
from cybertron2.engine.data import WATER_WORKS
from cybertron2.engine.amounts import and_list

# a weir's parts (D2-210; W-69): a further section (timber unless "structure" says wattle; "wattle section" one of wattle), a stone
# footing under the next section without one, or the first wattle section rebuilt in timber for the difference
PARTS = {"weir section": "section", "a weir section": "section", "timber section": "timber", "section": "section",
         "another section": "section", "wattle section": "wattle", "a wattle section": "wattle", "a timber section": "timber",
         "weir footing": "footing", "stone footing": "footing", "footing": "footing", "a stone footing": "footing",
         "section upgrade": "upgrade", "upgrade section": "upgrade", "upgrade a section": "upgrade", "weir upgrade": "upgrade",
         "upgrade the weir": "upgrade", "timber upgrade": "upgrade", "rebuild a section in timber": "upgrade"}
PART_WORDS = {"timber": "a timber section", "wattle": "a wattle section", "footing": "a stone footing",
              "upgrade": "a section rebuilt in timber"}
GAP_WORDS = ("gap", "the gap", "hatches", "sluice", "weir", "the weir")


def _water(here, pid) -> str:
    return here.wild.weir_water(pid)


def _the_weir(here, at):
    bid = here.building(at) if at else None
    if bid is None:
        bid = next((x for x in sorted(BL.ids(here, built=True)) if WMI.is_weir(here, x)), None)
    return bid


# ---------------------------------------------------------------------- build: a weir's parts (the `builds` slot)
def reads(what) -> bool:
    return what in PARTS


def build(here, mind, a, party, what):
    return part(here, mind, a, party, PARTS[what])


def left(here, what, a):
    """(units left, "weir") of a part under way at the weir, or None."""
    bid = _the_weir(here, a.get("at"))
    wk = BL.kept(here, bid, "weir_work") if bid and BL.exists(here, bid) else None
    return (float(wk["units_left"]), "weir") if wk else None


def part(here, mind, a, party, part):
    """Adding to a weir (D2-210; gear.py, W-69): its materials when the part is begun, then its work, two units an action (more
    with skill), by anyone who builds at it: a further section of wattle or timber (up to `most` added), a stone footing for the next
    section without one, or the first wattle section rebuilt in timber, for the difference of the two materials (its level kept).
    A part begun is finished before another is begun."""
    bid = _the_weir(here, a.get("at"))
    if not bid or not BL.exists(here, bid) or not WMI.is_weir(here, bid) or not BL.built(here, bid):
        raise Refused("say which weir here to add to (\"at\": the weir)", code="unclear")
    if part == "section":
        part = AC.STRUCTURE_WORDS.get(str(a.get("structure") or a.get("material") or "timber").strip().lower())
        if part not in GR.MATERIALS:
            raise Refused(f"a weir's section is wattle or timber, not {a.get('structure') or a.get('material')!r}", code="unclear")
    nm, pid = BL.name_of(here, bid), BL.parcel_of(here, bid)
    if here.name not in (BL.kept(here, bid, "crew") or []):                   # its crew works on it under one who knows it (bug 4)
        AC.need_craft(mind, "weir")
    wk = dict(BL.kept(here, bid, "weir_work") or {})
    secs = WMI.sections(here, bid)
    if not wk:
        if part in GR.MATERIALS:
            if len(secs) - 1 >= GR.most_added():
                raise Refused(f"{nm} has all its sections: {len(secs)}", code="no_room")
            c = GR.cost(len(secs), part, water=_water(here, pid))
        elif part == "footing":
            if all(sc.get("foot") for sc in secs):
                raise Refused(f"every section of {nm} stands on a stone footing", code="already")
            c = {"materials": WATER_WORKS["weir"]["footing"]["materials"], "units": WATER_WORKS["weir"]["footing"]["units"]}
        else:
            if not any(sc["m"] == "wattle" for sc in secs):
                raise Refused(f"every section of {nm} is timber already", code="already")
            c = GR.upgrade_cost("wattle", "timber", j=next(i for i, sc in enumerate(secs) if sc["m"] == "wattle"),
                                water=_water(here, pid))
        AC.consume(here, c["materials"], 1.0, here.party_container(party) if party else None)
        wk = {"part": part, "units_left": float(c["units"])}
    elif wk["part"] != part:
        raise Refused(f"{nm} has {PART_WORDS.get(wk['part'], 'a part')} under way: finish that first", code="already")
    AC.at_work(here, bid)
    wk["units_left"] = round(max(0.0, float(wk["units_left"]) - AC.build_act(here, mind, "weir", wk["units_left"])), 2)
    what = PART_WORDS[part]
    if wk["units_left"] > 1e-9:
        here.apply("set", ref=("building", bid), field="weir_work", value=wk)
        here.event("build", f"{here.name} was working on {nm}", actor=here.name, about=[f"building:{bid}"], salience=0.2,
                   tags=["building"])
        return f"You worked on {what} for {nm}: about {show(wk['units_left'])} units of work left."
    here.apply("set", ref=("building", bid), field="weir_work", value=None)
    if part in GR.MATERIALS:
        secs.append({"m": part, "foot": False, "level": 5})
    elif part == "footing":
        next(sc for sc in secs if not sc.get("foot"))["foot"] = True
    else:
        next(sc for sc in secs if sc["m"] == "wattle")["m"] = "timber"
    here.do(WMI.sections_now, bid, secs)
    here.event("build", f"{here.name} finished {what} on {nm}", actor=here.name, about=[f"building:{bid}"], salience=0.4,
               tags=["building", "fishing"])
    return f"You finished {what} on {nm}: it now has {len(secs)} section{'s' if len(secs) != 1 else ''}."


# ---------------------------------------------------------------------- a weir raised (the `sites` slot: a monument's "river" site)
def river_site(here, mind, a, pid, d) -> dict:
    """A weir begun across a river by a declared crew (brief 5 §3): its crew, its first section's material and cost by its water
    (W-69, D2-302), and the fields it is raised with."""
    par = here.parcels()[pid]
    if not here.wild.river_parcel(pid):
        raise Refused(f"{d['label'][2:]} is built across a river: at a place of water on a river here", code="not_here")
    have = next((x for x in BL.ids(here) if WMI.is_weir(here, x) and BL.parcel_of(here, x) == pid), None)
    if have is not None:                                                      # what one may build at it instead, from the parts' words
        full = len(WMI.sections(here, have)) - 1 >= GR.most_added()                 # (W-111: Fallowmere's "second weir" was refused unexplained)
        raise Refused(f"there is a weir across {par['name']} already" + (
            f": to add to it, build {and_list(sorted(set(PART_WORDS.values())), 'or')} at it" if not full else
            f"; it has all its sections, but you can build {PART_WORDS['footing']} or {PART_WORDS['upgrade']} at it"), code="already")
    crew = []
    for x in AC.names(a.get("with")):
        n_ = here.person(x)                                                   # a living person here (at the node)
        if n_ and n_ != here.name and n_ not in crew:
            crew.append(n_)
    if len(crew) + 1 < int(d.get("crew", 1)):
        raise Refused(f"{d['label'][2:]} is crew work: name who builds it with you (\"with\": one or more people here)", code="unclear")
    first = AC.STRUCTURE_WORDS.get(str(a.get("structure") or a.get("material") or "wattle").strip().lower())
    if first not in GR.MATERIALS:
        raise Refused(f"a weir's section is wattle or timber, not {a.get('structure') or a.get('material')!r}", code="unclear")
    c = GR.cost(0, first, water=_water(here, pid))
    return {"materials": c["materials"], "units": float(c["units"]),
            "rec": {"crew": [here.name] + crew, "gap": "shut",
                    **({"sections": [{"m": first, "foot": False, "level": 5}]} if first != "wattle" else {})}}


# ---------------------------------------------------------------------- a section rebuilt in timber (the weir's `upgrade`)
def upgrade(here, mind, a, party, bid, to):
    if to == "timber":                                                       # a weir's wattle section rebuilt in timber (W-69)
        return part(here, mind, a, party, "upgrade")
    return None


# ---------------------------------------------------------------------- mending (the weir's `repair`)
def repair(here, bid, m):
    """Mending a weir (D2-210): its worst section a level, for `mend` of that section's build (by its place and material, with its
    footing: gear.py) in materials (at least one of each) when the mending starts, and its work, two units an action."""
    nm, st = BL.name_of(here, bid), BL.store_of(here, bid)
    W = WATER_WORKS["weir"]
    secs = WMI.sections(here, bid)
    md = dict(BL.kept(here, bid, "mending") or {})
    if not md:
        j = min(range(len(secs)), key=lambda i: (int(secs[i]["level"]), i))
        if int(secs[j]["level"]) >= 5:
            return f"{nm} is sound: there is nothing to mend."
        sc = secs[j]
        c = GR.cost(j, sc["m"], bool(sc.get("foot")), water=_water(here, BL.parcel_of(here, bid)))
        need = {k: max(1, math.ceil(float(v) * float(W["mend"]) - 1e-9)) for k, v in c["materials"].items()}
        AC.consume(here, need, extra=st if here.may_take(st) else None)
        md = {"units_left": round(float(c["units"]) * float(W["mend"]), 2), "day": here.day, "section": j}
    md["units_left"] = round(max(0.0, float(md["units_left"]) - 2 * m), 2)
    if md["units_left"] > 1e-9:
        here.do(BL.mending, bid, md)
        return f"You worked on mending {nm}: about {show(md['units_left'])} units of work left."
    here.do(BL.mending, bid, None)
    j = int(md.get("section", 0))
    secs[j]["level"] = min(5, int(secs[j]["level"]) + 1)
    here.do(WMI.sections_now, bid, secs)
    here.do(BL.at_level, bid, max(int(sc["level"]) for sc in secs))
    return f"You mended a section of {nm}: it is now {BL.LEVELS[int(secs[j]['level'])]}."


# ---------------------------------------------------------------------- the gap (the `sets` slot)
def sets(thing) -> bool:
    return thing in GAP_WORDS


def gap_site(here, at):
    """The weir or water mill a gap is set at: named, or the one at the place named, or the only one here."""
    gaps = [bid for bid in sorted(BL.ids(here, built=True)) if here.wild.has_gap(bid)]
    bid = here.building(at) if at else None
    if bid is None and at:
        pid = here.parcel(at)
        bid = next((x for x in gaps if BL.parcel_of(here, x) == pid or here.wild.mill_water(x) == pid), None)
    if bid is None and not at and len(gaps) == 1:
        bid = gaps[0]
    if bid is None or bid not in gaps:
        names = ", ".join(BL.name_of(here, x) for x in gaps) or "none here"
        raise Refused(f"say which weir or mill's gap (\"at\"): {names}", code="unclear")
    return bid


def _to(a) -> str:
    to = str(a.get("to") or "").strip().lower()
    return {"closed": "shut", "close": "shut", "down": "shut", "up": "open"}.get(to, to)


def set_cost(here, a) -> int:
    """The units of putting the traps or hatches in or out (brief 5 §3); none when it is so already."""
    to = {"closed": "shut", "close": "shut"}.get(str(a.get("to") or "").strip().lower(), str(a.get("to") or "").strip().lower())
    try:
        bid = gap_site(here, a.get("at"))
    except Refused:
        return 0
    if WMI.gap(here, bid) == to:
        return 0
    return int(WATER_WORKS["weir" if WMI.is_weir(here, bid) else "mill"]["units"].get(to, 1))


def set_gap(here, mind, a):
    """A weir's or a water mill's gap, open or shut (brief 5 §3.2, §3a.1): a weir's by its crew or those who manage it; a mill's by
    those who manage the water wheel. It takes the work of putting the traps or the hatches in, or out."""
    bid = gap_site(here, a.get("at"))
    nm = BL.name_of(here, bid)
    to = _to(a)
    if to not in ("open", "shut"):
        raise Refused('set {"thing": "gap", "to": "open" or "shut", "at": the weir or the mill}', code="unclear")
    weir = WMI.is_weir(here, bid)
    may = "management" in here.rights(("building", bid)) or (weir and here.name in (BL.kept(here, bid, "crew") or []))
    if not may:
        who = "its crew or those who manage it" if weir else "those who manage the water wheel"
        raise Refused(f"the gap of {nm} is set by {who}", code="not_allowed")
    if WMI.gap(here, bid) == to:
        return f"The gap of {nm} is already {to}."
    here.apply("set", ref=("building", bid), field="gap", value=to)
    here.apply("set", ref=("building", bid), field="gap_set", value={"day": here.day, "by": here.name, "to": to})
    what = ("the traps put into the weir's gap" if to == "shut" else "the traps taken out of the weir's gap") if weir else \
        ("the hatches shut, the water held above the dam" if to == "shut" else "the hatches drawn, the water let past the wheel")
    here.event("work", f"{here.name} {'shut' if to == 'shut' else 'opened'} the gap of {nm}", actor=here.name,
               about=[f"building:{bid}"], salience=0.4, tags=["food", "fishing"])
    return f"The gap of {nm} is now {to}: {what}."


# ---------------------------------------------------------------------- as a building is seen (the `building.line` point)
def building_line(here, bid) -> str:
    """A weir's or a mill's gap as it stands, a weir's sections and its crew (brief 5 §3, §3a; D2-210)."""
    out = ""
    if here.wild.has_gap(bid):
        weir, gap = WMI.is_weir(here, bid), WMI.gap(here, bid)
        out += (f"; its gap {gap}" if weir else
                "; its hatches " + ("shut, the water held above the dam" if gap == "shut" else "drawn, the water let past"))
        if weir:
            secs = WMI.sections(here, bid)
            words = [("stone-footed " if sc.get("foot") else "") + sc["m"] + f" {BL.LEVELS[int(sc['level'])]}" for sc in secs]
            out += f"; {len(secs)} section{'s' if len(secs) != 1 else ''} ({', '.join(words)})"
            wk = BL.kept(here, bid, "weir_work")
            if wk:
                out += f"; {PART_WORDS.get(wk['part'], 'work')} under way"
        crew = BL.kept(here, bid, "crew") if weir else None
        if crew:
            out += f"; worked by {', '.join(crew)}"
    return out


def sound(x, bid):
    """A weir is sound by its sections (D2-210), none of them worn and none being mended (the weir's `sound`)."""
    return all(int(sc["level"]) >= 5 for sc in WMI.sections(x, bid)) and not BL.kept(x, bid, "mending")


def mill_rate(here, bid, fits) -> float:
    """A water mill grinds at full with its gap shut, at half with it open: the head of water lost (brief 5 §3a)."""
    return here.wild.mill_rate(bid) if "water wheel" in fits else 1.0
