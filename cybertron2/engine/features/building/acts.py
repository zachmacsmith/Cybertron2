"""Building's acts (DA-24 item 4, rule B: building carved whole; D2-9, recipes.md §3; review 02zh, D2-154 to D2-171): putting up a
building, a camp or a monument, a room, a storey, a rebuilding, a finer finish, a fitting, and carrying on their work; mending a
break (D2-168); writing on a building and scratching a line out (D2-169, D2-170; building_lines.md); the units a build or a writing
takes. Moved from verbs.py, which hands the build, write and erase verbs and the repair yield to them (through building's api).
"""
from __future__ import annotations

from cybertron2.engine import acting as AC
from cybertron2.engine import knowledge as KN
from cybertron2.engine import modifiers as MOD
from cybertron2.engine import packages as PKG
from cybertron2.engine.features.processing import api as PROC
from cybertron2.engine.data import (BLUEPRINTS, FITTING_ALIAS, FITTINGS, LINES, MONUMENTS, PHYSICS, ROOMS, SPACE, TECHNIQUES, TIERS,
                                    TRY)
from cybertron2.engine.features.building import api as BL
from cybertron2.engine.features.building import buildings as BLD   # its own module: fitting_spaces, footprint, free_floor, space_words are not interface names (DA-25 R5)
from cybertron2.engine.features.building.buildings import levels_here
from cybertron2.engine.here import Refused, show


# ---------------------------------------------------------------------- the units a build takes (D2-324)
def _build_left(here, a):
    """(units left, technique whose skill builds it) of the work a build act would carry on, or None for a work begun now."""
    what = str(a.get("what") or "").strip().lower()
    what = MONUMENT_ALIAS.get(what, what)
    if what not in BLUEPRINTS and what not in FITTINGS and what not in MONUMENTS:
        what = FITTING_ALIAS.get(what, what)
    bid = here.building(a.get("at")) if a.get("at") else None
    bp = builder_of(what)
    if bp is not None:                                                         # a part a package builds (`builds`)
        return bp.left(here, what, a)
    if what in FITTINGS:
        if bid is None:
            bid = (here.homes_here() or [None])[0]
        u = ((here.buildings().get(bid) or {}).get("fitting_work") or {}).get(what) if bid else None
        return (float(u["units_left"]), what) if u else None
    if bid is None:
        return None
    b = here.buildings()[bid]
    if b.get("unfinished"):
        return float(b["unfinished"]["units_left"]), b["unfinished"]["blueprint"]
    wk = b.get("works")
    if wk:
        return float(wk["units_left"]), wk.get("tech") or "small room"
    return None


def build_cost(here, a) -> int:
    try:
        got = _build_left(here, a)
    except Refused:
        got = None
    if got is None:
        return 2
    left, tech = got
    return AC.build_units(left, KN.skill(here.mind(), tech), here.can().work)


def y_repair(w) -> None:                                                      # by its size and structure (D2-168)
    if w.here.buildings()[w.key]["structure"] == "stone":
        _mason(w.mind)                                                          # mending stone is walling (D4-97)
    w.word, w.thing = _repair(w.here, w.key, w.m), ("building", w.key)


def _repair(here, bid, m) -> str:
    """A break mended (D2-168): its materials when the mending starts (1 timber, stone for stone, for every 4 spaces of floor, at
    least 2), then its work, two units an action, until it is mended a step. In levels (brief 4 §3) a step is a level, and cheap:
    wattle earth and work, timber or stone one of its stuff, for every `mend_per` spaces of floor."""
    b = here.buildings()[bid]
    fix = PKG.keyed("monuments", b.get("monument")).get("repair")           # a monument's own mending: a weir's, a section at a time
    if fix:
        return fix(here, bid, m)
    md = dict(b.get("mending") or {})
    if not md and b.get("level") is not None:
        W = PHYSICS["wear"]
        n = max(1, int((BL.floor(b) or 4) // int(W["mend_per"])))
        need = {"materials": {k: v * n for k, v in (W["mend"].get(b.get("structure", "wattle")) or {}).items()}, "units": n}
        if need["materials"]:
            AC.consume(here, need["materials"], extra=b["stock"] if here.may_take(b["stock"]) else None)
        md = {"units_left": float(need["units"]), "day": here.day}
    if not md:
        need = BLD.repair_need(b)
        AC.consume(here, need["materials"], extra=b["stock"] if here.may_take(b["stock"]) else None)
        md = {"units_left": float(need["units"]), "day": here.day}
    md["units_left"] = round(max(0.0, float(md["units_left"]) - 2 * m), 2)
    if md["units_left"] > 1e-9:
        here.do(BL.mending, bid, md)
        return f"You worked on mending {b['name']}: about {show(md['units_left'])} units of work left."
    here.do(BL.mending, bid, None)
    if b.get("level") is not None:
        here.do(BL.at_level, bid, min(5, BL.level(here, bid) + (3 if b.get("structure") == "camp" and BL.level(here, bid) == 2 else 1)))
        return f"You mended {b['name']}: it is now {BL.level_word(here, bid)}."
    here.do(BL.repaired, bid)
    return f"You repaired {b['name']}: it is now {('ruined', 'damaged', 'sound')[b['condition']]}."


# ---------------------------------------------------------------------- building (D2-9, recipes.md §3; review 02zh, D2-154 to D2-171)
MONUMENT_ALIAS = {x: k for k, d in MONUMENTS.items() for x in [k] + d.get("aliases", [])}
UPGRADE = ("upgrade", "rebuild", "raise", "improve")


def _mason(mind):
    """Building in stone is stone walling (D2-3, D4-97): stone rooms, storeys and upgrades, mending stone, carving in stone, and a
    mason's fitting one has not learned itself; the level is one's walling."""
    lv = KN.level(mind, "wall")
    if lv not in ("rough", "capable", "known"):
        raise Refused("building in stone is stone walling, a mason's craft you have not learned (watch a mason, be taught, or have it "
                      "explained)", code="not_able")
    return lv


def _lvl_for(mind, tech, structure=None):
    """The level one works at: in stone, as a mason; a mason's fitting or monument by that craft, or else as a mason; otherwise
    the technique itself (a carpenter's for a timber medium room or hall)."""
    if structure == "stone":
        return _mason(mind)
    if TECHNIQUES.get(tech, {}).get("trade") == "mason":
        lv = KN.level(mind, tech)
        return lv if lv in ("rough", "capable", "known") else _mason(mind)
    return AC.need_craft(mind, tech)


def _how(here, mind, a):
    if str(a.get("how") or "").strip().lower() in ("plain", "none", ""):
        a = {k: v for k, v in a.items() if k != "how"}
    mods = MOD.resolve(here, mind, "build", a)
    return mods.get("tier") or "plain", mods


def _ground_check(here, pid, need, what):
    par = here.parcels()[pid]
    total = BL.ground_total(par)
    if total <= 0:
        raise Refused(f"{par['name']} is {par['cover']}, not ground for building: build on built ground or scrub, or clear it first "
                      "(work clear for building)", code="not_now")
    free = BL.ground_free(pid, par, here.buildings())
    if free < need:
        raise Refused(f"there is no room left to build on {par['name']}: {total - free} of its {total} spaces are taken, and {what} "
                      f"needs {need} (build up in stone, build elsewhere, or clear more ground)", code="no_room")


def build(here, mind, a, party):
    what = str(a.get("what") or "").strip().lower()
    what = MONUMENT_ALIAS.get(what, what)
    if what not in BLUEPRINTS and what not in FITTINGS and what not in MONUMENTS:
        what = FITTING_ALIAS.get(what, what)                                  # "salt pan": the brine pan (brief 5 §4b)
    if what in UPGRADE:
        return _upgrade(here, mind, a, party)
    bp = builder_of(what)
    if bp is not None:                                                         # a part a package builds (`builds`): a weir's section
        return bp.build(here, mind, a, party, what)
    if what in ("storey", "upper storey", "second storey", "third storey"):
        what = str(a.get("room") or "small room").strip().lower()
        a = {**a, "storey": a.get("storey") or (3 if "third" in str(a.get("what")) else 2)}
    if what not in BLUEPRINTS and what not in FITTINGS and what not in MONUMENTS:
        raise Refused(f"{a.get('what')!r} is not something you build (rooms: {', '.join(r for r in BLUEPRINTS)}; fittings: "
                      f"{', '.join(FITTINGS)}; monuments: {', '.join(MONUMENTS)}; or upgrade a building)", code="unclear")
    owner = party or here.name
    at = a.get("at")
    if what in BLUEPRINTS or what in MONUMENTS:
        bid = here.building(at) if at else None
        if bid and here.buildings()[bid].get("unfinished"):                      # carry on
            u = here.buildings()[bid]["unfinished"]
            if here.name in (here.buildings()[bid].get("crew") or []):           # crew work, led by one who knows it (u2 §6 bug 4)
                return _build_work(here, mind, bid, KN.level(mind, u["blueprint"]) or "rough")
            return _build_work(here, mind, bid, _lvl_for(mind, u["blueprint"], here.buildings()[bid]["structure"]))
        if bid and what in BLUEPRINTS and what != "camp":
            return _add_room(here, mind, a, party, bid, what)
        if bid:
            raise Refused(f"{at} is a building: say a place on built ground or scrub here to put up a new one", code="unclear")
        pid = here.parcel(at) if at else None
        if pid is None:
            lots = [p for p, x in here.parcels().items() if BL.ground_total(x) > 0]
            raise Refused(f"say where to build: a place on built ground or scrub here ({', '.join(here.parcels()[p]['name'] for p in lots) or 'none'})"
                          " or, to add a room, a building here", code="unclear")
        if what in MONUMENTS:
            return _monument(here, mind, a, party, pid, what)
        return _new_building(here, mind, a, party, pid, what, owner)
    return _fitting(here, mind, a, party, what)


def _new_building(here, mind, a, party, pid, what, owner):
    bp = BLUEPRINTS[what]
    par = here.parcels()[pid]
    who = here.households()[party]['name'] if party in here.households() else here.name
    if bp.get("structure") == "camp":                                        # a camp goes up anywhere but on water (D2-68)
        lvl = AC.need_craft(mind, what)
        if par["cover"] == "water":
            raise Refused("you cannot camp on water", code="not_here")
        if BL.ground_total(par) > 0 and BL.ground_free(pid, par, here.buildings()) < int(SPACE["camp_floor"]):
            raise Refused(f"there is no room left to camp on {par['name']}", code="no_room")
        mats = dict(PHYSICS["wear"]["camp_build"]) if levels_here(here) else bp["materials"]   # cheap in levels (brief 4 §3)
        AC.consume(here, mats, TRY[lvl]["inputs"], here.party_container(party) if party else None)
        name = str(a.get("name") or "").strip()[:40] or f"{who}'s camp on {par['name']}"
        bid = here.apply("raise", node=here.node, parcel=pid, rec={"name": name, "structure": "camp", "fittings": {},
                                                                     "unfinished": {"blueprint": what, "units_left": bp["units"]}})
        here.apply("claim", thing=("building", bid), claimant=owner, rights="all", grounds="built")
        here.event("build", f"{here.name} began building {bp['label']} on {par['name']}", actor=here.name, about=[f"building:{bid}"],
                   salience=0.5, tags=["building"])
        return _build_work(here, mind, bid, lvl, started=True)
    structure = AC.STRUCTURE_WORDS.get(str(a.get("structure") or bp["structure"]).strip().lower())
    if structure is None:
        raise Refused(f"a building is wattle, timber or stone, not {a.get('structure')!r}", code="unclear")
    if structure not in ROOMS[what]:
        raise Refused(f"a {what} is too large for wattle: build it in timber (on a stone footing) or in stone", code="not_able")
    how, mods = _how(here, mind, a)
    lvl = _lvl_for(mind, what, structure)
    floor = int(ROOMS[what]["floor"])
    _ground_check(here, pid, floor, f"a {what}")
    cost = BL.room_cost(what, structure, how=how)
    AC.consume(here, cost["materials"], TRY[lvl]["inputs"], here.party_container(party) if party else None)
    name = str(a.get("name") or "").strip()[:40] or f"{who}'s new house"
    rec = {"name": name, "structure": structure, "fittings": {}, "tier": how, "rooms": [{"kind": what, "floor": floor, "storey": 1}],
           "unfinished": {"blueprint": what, "units_left": cost["units"]}}
    bid = here.apply("raise", node=here.node, parcel=pid, rec=rec)
    if a.get("describe"):                                                     # the description, written with the build (D2-169)
        here.do(BL.described, bid, BL.cap_text(a["describe"], "description"), here.name)
    here.apply("claim", thing=("building", bid), claimant=owner, rights="all", grounds="built")
    tw = TIERS[how]["words"]
    here.event("build", f"{here.name} began building a {what} in {structure}" + (f", {tw}" if tw and how != "grand" else
                                                                                      (", on a grand scale" if how == "grand" else ""))
               + f", on {par['name']}", actor=here.name, about=[f"building:{bid}"], salience=0.5, tags=["building"])
    MOD.practise(here, mind, mods)
    return _build_work(here, mind, bid, lvl, started=True)


def _monument(here, mind, a, party, pid, what):
    d = MONUMENTS[what]
    par = here.parcels()[pid]
    site = None
    if d.get("site"):                                                         # a monument's own site (`monuments`): a weir across a river
        fn = PKG.keyed("monuments", what).get("site")
        if fn is None:
            raise Refused(f"{d['label'][2:]} cannot be built here", code="not_here")
        site = fn(here, mind, a, pid, d)
    elif par["cover"] == "water":
        raise Refused("a monument cannot stand in water", code="not_here")
    how, mods = _how(here, mind, a)
    lvl = _lvl_for(mind, what)
    if BL.ground_total(par) > 0:
        _ground_check(here, pid, int(SPACE["monument_ground"]), d["label"])
    t = TIERS[how]
    mats, units = (dict(site["materials"]), float(site["units"])) if site else (dict(d["materials"]), float(d["units"]))
    AC.consume(here, {i: q * float(t["materials"]) for i, q in mats.items()}, TRY[lvl]["inputs"],
             here.party_container(party) if party else None)
    name = str(a.get("name") or "").strip()[:40] or f"the {what} on {par['name']}"
    bid = here.apply("raise", node=here.node, parcel=pid, rec={"name": name, "structure": d["structure"], "fittings": {}, "rooms": [],
                                                                 "monument": what, "tier": how,
                                                                 "unfinished": {"blueprint": what, "units_left": units * float(t["work"])},
                                                                 **(site["rec"] if site else {})})
    if a.get("describe"):
        here.do(BL.described, bid, BL.cap_text(a["describe"], "description"), here.name)
    here.apply("claim", thing=("building", bid), claimant=party or here.name, rights="all", grounds="built")
    here.event("build", f"{here.name} began raising {d['label']} on {par['name']}", actor=here.name, about=[f"building:{bid}"],
               salience=0.5, tags=["building"])
    MOD.practise(here, mind, mods)
    return _build_work(here, mind, bid, lvl, started=True)


def _usable(here, bid):
    b = here.buildings()[bid]
    if b.get("unfinished"):
        raise Refused(f"{b['name']} is not finished", code="not_now")
    if not here.can_enter(bid):
        raise Refused(f"you cannot get into {b['name']}", code="not_able")
    return b


def _add_room(here, mind, a, party, bid, what):
    """A room added to a building: a quarter less (D2-154); on an upper storey in stone only, at 1.5 and 2 times (D2-3)."""
    b = _usable(here, bid)
    if b.get("monument"):
        raise Refused(f"{b['name']} is a monument: it has no rooms", code="not_able")
    if b["structure"] == "camp":
        raise Refused(f"{b['name']} is a camp: build a house to add rooms to", code="not_able")
    storey = max(1, int(AC.qty(a.get("storey"), 1)))
    wk = b.get("works")
    if wk:
        if wk.get("kind") == "room" and wk.get("room") == what and int(wk.get("storey", 1)) == storey:
            return _works_progress(here, mind, bid)
        raise Refused(f"{works_words(wk)} is under way at {b['name']}: finish it first", code="already")
    if what not in ROOMS or b["structure"] not in ROOMS[what]:
        raise Refused(f"a {what} is too large for a wattle building: upgrade {b['name']} to timber or stone first", code="not_able")
    floor = int(ROOMS[what]["floor"])
    if storey > 1:
        if b["structure"] != "stone":
            raise Refused(f"only a stone building takes an upper storey (D2-3): {b['name']} is {b['structure']}; upgrade it to stone first", code="not_able")
        if storey > max(SPACE["storeys"]):
            raise Refused(f"a building stands at most {max(SPACE['storeys'])} storeys", code="not_able")
        below = BL.floor(b, storey - 1)
        if BL.floor(b, storey) + floor > below:
            raise Refused(f"storey {storey} of {b['name']} can hold no more floor than the one below it ({below} spaces; "
                          f"{BL.floor(b, storey)} built)", code="not_able")
    else:
        _ground_check(here, b["parcel"], floor, f"a {what}")
    how = BL.tier(b)
    lvl = _lvl_for(mind, what, b["structure"])
    cost = BL.room_cost(what, b["structure"], added=True, storey=storey, how=how)
    AC.consume(here, cost["materials"], TRY[lvl]["inputs"], b["stock"] if here.may_take(b["stock"]) else
             (here.party_container(party) if party else None))
    here.do(BL.works, bid, {"kind": "room", "room": what, "floor": floor, "storey": storey, "units_left": cost["units"], "tech": what,
                            "by": here.name})
    here.record("build", what, party)
    return _works_progress(here, mind, bid, started=True)


def _upgrade(here, mind, a, party):
    """A building's structure raised (wattle to timber, timber to stone), or its tier raised by the difference (02zh §2, D2-171)."""
    at = a.get("at")
    bid = here.building(at) if at else (here.homes_here() or [None])[0]
    if bid is None:
        raise Refused("say which building here to upgrade (\"at\")", code="unclear")
    b = _usable(here, bid)
    if b["structure"] == "camp":
        raise Refused(f"{b['name']} is a camp: it cannot be rebuilt", code="not_able")
    wk = b.get("works")
    to = AC.STRUCTURE_WORDS.get(str(a.get("to") or a.get("structure") or "").strip().lower())
    how = str(a.get("how") or "").strip().lower() or None
    if wk:
        if wk.get("kind") in ("upgrade", "tier"):
            return _works_progress(here, mind, bid)
        raise Refused(f"{works_words(wk)} is under way at {b['name']}: finish it first", code="already")
    if to and how:
        raise Refused("one thing at a time: a new structure (\"to\") or a finer tier (\"how\")", code="unclear")
    if how:
        mods = MOD.resolve(here, mind, "build", a)
        how = mods.get("tier") or how
        if how not in TIERS or not BL.tier_up(how, BL.tier(b)):
            raise Refused(f"{b['name']} is already {BL.tier(b)}; it can be raised to " +
                          (", ".join(t for t in TIERS if BL.tier_up(t, BL.tier(b))) or "nothing finer"), code="already")
        cost = BL.tier_cost(b, how)
        tech = b.get("monument") or (b["rooms"][0]["kind"] if b.get("rooms") else "small room")
        lvl = _lvl_for(mind, tech, b["structure"] if b["structure"] == "stone" else None)
        AC.consume(here, cost["materials"], TRY[lvl]["inputs"], b["stock"] if here.may_take(b["stock"]) else None)
        here.do(BL.works, bid, {"kind": "tier", "to": how, "units_left": cost["units"], "tech": tech, "by": here.name})
        here.record("build", "upgrade", party)
        return _works_progress(here, mind, bid, started=True)
    up = PKG.keyed("monuments", b.get("monument")).get("upgrade")            # a monument's own upgrade: a weir's section in timber
    said = up(here, mind, a, party, bid, to) if up else None
    if said is not None:
        return said
    if b.get("monument"):
        raise Refused(f"{b['name']} is a monument: raise its tier (\"how\") instead", code="unclear")
    order = SPACE["order"]
    if to is None:
        nxt = order[order.index(b["structure"]) + 1] if b["structure"] in order[:-1] else None
        raise Refused(f"say what to upgrade {b['name']} to: \"to\": " + (nxt or "nothing: it is stone already")
                      + "; or \"how\": fine, rich or grand", code="unclear")
    if order.index(to) <= order.index(b["structure"]):
        raise Refused(f"{b['name']} is {b['structure']} already", code="already")
    cost = BL.upgrade_cost(b, to)
    big = next((r["kind"] for r in b["rooms"] if r["kind"] in ("hall", "medium room")), "small room")
    lvl = _mason(mind) if to == "stone" else AC.need_craft(mind, big)
    AC.consume(here, cost["materials"], TRY[lvl]["inputs"], b["stock"] if here.may_take(b["stock"]) else None)
    here.do(BL.works, bid, {"kind": "upgrade", "to": to, "units_left": cost["units"], "tech": big, "by": here.name})
    here.record("build", "upgrade", party)
    return _works_progress(here, mind, bid, started=True)


def works_words(wk) -> str:
    if wk["kind"] == "room":
        return f"a {wk['room']}" + (f" on storey {wk['storey']}" if int(wk.get("storey", 1)) > 1 else "")
    if wk["kind"] == "upgrade":
        return f"rebuilding in {wk['to']}"
    return f"work to make it {TIERS[wk['to']]['words']}"


def build_reads(what) -> bool:
    """Whether `_build` reads this "what" itself: a room, fitting, monument (or an alias of one), an upgrade, a weir's part, a
    storey. The core reader passes these to build as they are, before reading the words as a craft."""
    w = str(what or "").strip().lower()
    w = FITTING_ALIAS.get(MONUMENT_ALIAS.get(w, w), MONUMENT_ALIAS.get(w, w))
    return (w in BLUEPRINTS or w in FITTINGS or w in MONUMENTS or w in UPGRADE or builder_of(w) is not None
            or w in ("storey", "upper storey", "second storey", "third storey"))


def builder_of(what):
    """The package that builds this "what" itself (the `builds` slot), or None."""
    return next((m for m in PKG.calls("builds") if m.reads(what)), None)




def _works_progress(here, mind, bid, started=False):
    """Work on a room, a rebuilding or a finer finish, two units an action (more with skill), until done; it counts when done."""
    AC.at_work(here, bid)
    b = here.buildings()[bid]
    wk = dict(b["works"])
    done = AC.build_act(here, mind, wk.get("tech") or "small room", wk["units_left"])
    wk["units_left"] = round(max(0.0, float(wk["units_left"]) - done), 2)
    words = works_words(wk)
    if wk["units_left"] > 1e-9:
        here.do(BL.works, bid, wk)
        here.event("build", f"{here.name} was working on {words} at {b['name']}", actor=here.name, about=[f"building:{bid}"],
                   salience=0.25, tags=["building"])
        return ("You began " if started else "You worked on ") + f"{words} at {b['name']}: about {show(wk['units_left'])} units of work left."
    here.do(BL.works, bid, None)
    if wk["kind"] == "room":
        here.do(BL.rooms_now, bid, BL.rooms(b) + [{"kind": wk["room"], "floor": int(wk["floor"]), "storey": int(wk.get("storey", 1))}])
        out = f"You finished {words} at {b['name']}: it has {BL.floor(here.buildings()[bid])} spaces of floor now."
    elif wk["kind"] == "upgrade":
        here.do(BL.rebuilt_in, bid, wk["to"])
        out = f"You finished rebuilding {b['name']} in {wk['to']}: its rooms, fittings, stores and writing are as they were."
    else:
        here.do(BL.finer, bid, wk["to"])
        out = f"You finished the work on {b['name']}: it is {TIERS[wk['to']]['words']} now."
    here.event("build", f"{here.name} finished {words} at {b['name']}", actor=here.name, about=[f"building:{bid}"], salience=0.5,
               tags=["building"])
    return out


def _fitting(here, mind, a, party, what):
    f = FITTINGS[what]
    at = a.get("at")
    bid = here.building(at) if at else (here.homes_here() or [None])[0]
    if bid is None:
        inside = ", ".join(x["name"] for x in here.buildings().values() if not x.get("unfinished"))
        raise Refused(f"{f['label']} is fitted inside a building, not built on open ground: say which building in \"at\""
                      + (f" ({inside})" if inside else " (there is none here yet: build a small room first)"), code="unclear")
    b = _usable(here, bid)
    if b.get("monument"):
        raise Refused(f"{b['name']} is a monument: nothing is fitted in it", code="not_able")
    lvl = _lvl_for(mind, what)
    if f.get("needs") and not b["fittings"].get(f["needs"]):
        raise Refused(f"{f['label']} needs {FITTINGS[f['needs']]['label']} first", code="not_able")
    if f.get("structure") and b["structure"] != f["structure"]:                # an oven only in stone, for its fire (D4-97)
        raise Refused(f"{f['label']} is built only in a {f['structure']} building ({b['name']} is {b['structure']}): "
                      f"build it in one, or raise one", code="not_able")
    if f.get("apart") and any(b["fittings"].get(x) for x in ("beds", "hearth")):    # a smokehouse stands apart (brief 5 §4a.1)
        raise Refused(f"{f['label']} go in a building of their own, not in a house with beds or a hearth: build a small room for them "
                      "(on another parcel than the houses, a fire there reaches none of them)", code="not_able")
    if what in ("beds", "hearth") and any(b["fittings"].get(x) for x, d in FITTINGS.items() if d.get("apart")):
        raise Refused(f"{b['name']} is a smokehouse: people do not sleep or keep a hearth in it", code="not_able")
    if f.get("spring"):                                                      # at or beside a spring (brief 5 §4b.2)
        if not here.near_spring(b["parcel"], f["spring"]):
            raise Refused(f"{f['label']} is set where the {f['spring']} is: at or beside a {f['spring']} spring, and {b['name']} is not", code="not_here")
    if f.get("site") and not any(here.parcels()[x]["cover"] == f["site"] for x in [b["parcel"]] + here.parcels()[b["parcel"]]["adj"]
                                 if x in here.parcels()):
        raise Refused(f"{f['label']} needs a building by {f['site']}", code="not_here")
    under = dict(b.get("fitting_work") or {})
    if what in under:                                                          # carry on one under way: no more materials (02zg)
        return _fitting_work(here, mind, bid, what, lvl)
    camp = b["structure"] == "camp"
    if camp and what not in ("beds", "fire ring"):                             # a lean-to keeps 10 weight: no stores, no hearth (D4-94)
        raise Refused(f"{b['name']} is a camp: it takes only beds and a fire ring (a store or a hearth needs a building)", code="not_able")
    sp = int(f.get("spaces", 0)) - int(f.get("room", 0))                       # a vault brings its own room
    free = BLD.free_floor(b, here.stock(bid)) if not camp else 99
    n = max(1, int(AC.qty(a.get("qty"), 1))) if f.get("per") else 1
    if what == "smoke racks":                                                  # the building caps the sets: its work floor kept (u4 §4)
        n = min(n, PROC.sets_fit(b, free))
        if n <= 0:
            raise Refused(f"{b['name']}'s floor takes no more sets of racks: it needs {PROC.work_floor(b)} space"
                          f"{'s' if PROC.work_floor(b) != 1 else ''} free to work and keep the fire ({BLD.space_words(b, here.stock(bid))})", code="no_room")
    elif f.get("per"):
        n = min(n, free // sp) if sp > 0 else n
        if n <= 0:
            raise Refused(f"{b['name']} has no free floor for {f['label']} ({sp} space{'s' if sp != 1 else ''} a {f['per']}): "
                          f"{BLD.space_words(b, here.stock(bid))}. Add a room, or make room", code="no_room")
    elif b["fittings"].get(what):
        raise Refused(f"{b['name']} already has {f['label']}", code="already")
    elif sp > free:
        raise Refused(f"{b['name']} has no free floor for {f['label']} (it takes {sp} space{'s' if sp != 1 else ''}): "
                      f"{BLD.space_words(b, here.stock(bid))}. Add a room, or make room", code="no_room")
    if f.get("heavy") and not camp and BLD.fitting_spaces(b, heavy=True) + int(f.get("spaces", 0)) * n > BLD.footprint(b) + int(f.get("room", 0)):
        raise Refused(f"{f['label']} goes on the ground floor, and {b['name']}'s ground floor has no room for it", code="no_room")
    if f.get("ground") or f.get("room"):
        _ground_check(here, b["parcel"], int(f.get("ground", 0)) + int(f.get("room", 0)) * n, f["label"])
    AC.consume(here, f["materials"], TRY[lvl]["inputs"] * n, b["stock"] if here.may_take(b["stock"]) else None)
    ok = here.rng("build", here.day, here.name, what).random() < TRY[lvl]["chance"]
    if not ok:                                                                 # a spoilt start is a try that failed (its practice)
        KN.tried(here, mind, what, False)
        return f"Your try at {f['label']} went wrong; the materials are spoilt."
    under[what] = {"n": n, "units_left": float(f["units"]) * n}                  # its work charged over days, as a building's
    here.do(BL.fitting_work, bid, under)
    here.record("build", what, party)
    return _fitting_work(here, mind, bid, what, lvl, started=True)


def _fitting_work(here, mind, bid, what, lvl, started=False):
    """A fitting's work, two units an action (more with skill), until it is done; it counts only when finished (02zg)."""
    AC.at_work(here, bid)
    f = FITTINGS[what]
    b = here.buildings()[bid]
    under = dict(b.get("fitting_work") or {})
    u = dict(under[what])
    done = AC.build_act(here, mind, what, u["units_left"])
    u["units_left"] = round(max(0.0, float(u["units_left"]) - done), 2)
    n = int(u["n"])
    words = f"{str(n) + ' ' if f.get('per') else ''}{f['label']}"
    if u["units_left"] > 1e-9:
        under[what] = u
        here.do(BL.fitting_work, bid, under)
        here.event("build", f"{here.name} was working on {words} in {b['name']}", actor=here.name, about=[f"building:{bid}"],
                   salience=0.2, tags=["building"])
        return ("You began " if started else "You worked on ") + f"{words} in {b['name']}: about {show(u['units_left'])} units of work left."
    under.pop(what)
    here.do(BL.fitting_work, bid, under or None)
    fit = dict(b["fittings"])
    fit[what] = int(fit.get(what, 0)) + n
    here.do(BL.fittings, bid, fit)
    if f.get("room"):                                                          # a vault: a stone room of its own (02zh §4)
        here.do(BL.rooms_now, bid, BL.rooms(b) + [{"kind": what, "floor": int(f["room"]), "storey": 1} for _ in range(n)])
    here.event("build", f"{here.name} put {words} into {b['name']}", actor=here.name, about=[f"building:{bid}"], salience=0.3, tags=["building"])
    return f"You put {words} into {b['name']}."


def _build_work(here, mind, bid, lvl, started=False):
    AC.at_work(here, bid)
    b = here.buildings()[bid]
    u = dict(b["unfinished"])
    done = AC.build_act(here, mind, u["blueprint"], u["units_left"])
    u["units_left"] = round(max(0.0, u["units_left"] - done), 2)
    here.record("build", u["blueprint"], None)
    if u["units_left"] > 1e-9:                                                 # heard and seen at work (signs.BUILDING)
        here.event("build", f"{here.name} was working on {b['name']}", actor=here.name, about=[f"building:{bid}"], salience=0.2,
                   tags=["building"])
    if u["units_left"] <= 1e-9:
        bp = BLUEPRINTS.get(u["blueprint"]) or MONUMENTS.get(u["blueprint"]) or {}
        here.do(BL.finished, bid, bp.get("fittings"), bp.get("lasts"))     # fitted as a blueprint comes (a camp: D2-68)
        here.event("build", f"{here.name} finished {b['name']}", actor=here.name, about=[f"building:{bid}"], salience=0.6, tags=["building", "shelter"])
        if bp.get("fittings"):
            return f"You made {b['name']}: shelter for {bp['size']} with a fire, for about {bp['lasts']} nights."
        if b.get("monument"):
            return (f"You finished {b['name']}. It has room for {BL.places(b)} lines written on it (write {{\"at\": \"{b['name']}\", "
                    "\"text\"}).")
        return (f"You finished {b['name']}: {BL.floor(b)} spaces of floor, all free. It has no fittings yet: beds, a hearth and bins "
                "make it a house.")
    here.do(BL.unfinished, bid, u)
    return ("You began " if started else "You worked on ") + f"{b['name']}: about {show(u['units_left'])} units of work left."


# ---------------------------------------------------------------------- writing on buildings (D2-169, D2-170; building_lines.md)
def _writing_site(here, at):
    bid = here.building(at) if at else None
    if bid is None:
        names = ", ".join(b["name"] for b in here.buildings().values() if not b.get("unfinished")) or "none"
        raise Refused(f"say which building or monument here to write on (\"at\": {names})", code="unclear")
    b = here.buildings()[bid]
    if b.get("unfinished"):
        raise Refused(f"{b['name']} is not finished", code="not_now")
    if b["condition"] <= 0:
        raise Refused(f"{b['name']} is a ruin: there is nothing left to write on", code="not_now")
    if b["structure"] == "camp":
        raise Refused(f"{b['name']} is a lean-to of branches: there is nothing to write on", code="not_able")
    return bid, b


def _slot_of(b, x):
    """A line's place: its number (1 up) or where it is ("over the door")."""
    if x is None or str(x).strip() == "":
        return None
    s = str(x).strip().lower()
    try:
        k = int(float(s)) - 1
        return k if 0 <= k < BL.places(b) else -1
    except ValueError:
        pass
    for k in range(BL.places(b)):
        if BL.spot_words(b, k) in s or s in BL.spot_words(b, k):
            return k
    return -1


def _write_how(b, a):
    how = str(a.get("how") or "paint").strip().lower()
    how = {"painted": "paint", "painting": "paint", "carved": "carve", "carving": "carve", "cut": "carve", "engrave": "carve"}.get(how, how)
    if how not in ("paint", "carve"):
        raise Refused("a line is painted (\"how\": \"paint\") or carved (\"how\": \"carve\", with a tool)", code="unclear")
    return "stone" if how == "carve" and b["structure"] == "stone" else how


def write_units(here, a, erase=False) -> int:
    """The work of a line (D2-170): painting 2, carving 4, in stone 6; another's line, or the description, the same plus 1."""
    try:
        bid, b = _writing_site(here, a.get("at"))
    except Refused:
        return 0
    if erase:
        k = _slot_of(b, a.get("line"))
        ln = next((x for x in b.get("lines") or [] if int(x["slot"]) == k), None)
        if ln is None:
            return 0
        return int(LINES["units"][ln.get("how", "paint")]) + (int(LINES["other"]) if ln.get("by") != here.name else 0)
    if a.get("description") is not None and a.get("text") is None:
        d = b.get("description") or {}
        return int(LINES["units"]["paint"]) + (int(LINES["other"]) if d and d.get("by") != here.name else 0)
    try:
        how = _write_how(b, a)
    except Refused:
        return 0
    k = _slot_of(b, a.get("line"))
    ln = next((x for x in b.get("lines") or [] if int(x["slot"]) == k), None) if k is not None else None
    return int(LINES["units"][how]) + (int(LINES["other"]) if ln and ln.get("by") != here.name else 0)


def write(here, mind, a, party):
    bid, b = _writing_site(here, a.get("at"))
    if a.get("description") is not None and a.get("text") is None:           # the description replaced (D2-169)
        text = BL.cap_text(a["description"], "description")
        if not text:
            raise Refused("say what to write (\"description\": text)", code="unclear")
        old = b.get("description") or {}
        AC.at_work(here, bid)
        here.do(BL.described, bid, text, here.name, was=old.get("text"))
        if old and old.get("by") != here.name:
            here.do(BL.changed, bid, f"the words describing {b['name']} have been changed", here.name)
        here.event("write", f"{here.name} was painting new words on {b['name']}", actor=here.name, about=[f"building:{bid}"],
                   salience=0.6, tags=["building"], own=3.0)
        here.record("write", "description", party, site=bid)
        return f"You wrote on {b['name']}: “{text}”."
    text = BL.cap_text(a.get("text"), "line")
    if not text:
        raise Refused("say what to write (\"text\")", code="unclear")
    how = _write_how(b, a)
    lines = [dict(x) for x in b.get("lines") or []]
    k = _slot_of(b, a.get("line"))
    if k == -1:
        raise Refused(f"{b['name']} has {BL.places(b)} places for lines: say one by its number (1 to {BL.places(b)}) or where it is", code="unclear")
    if k is None:
        used = {int(x["slot"]) for x in lines}
        k = next((i for i in range(BL.places(b)) if i not in used), None)
        if k is None:
            raise Refused(f"every place on {b['name']} is written on ({BL.places(b)}): replace one (\"line\": its number) or erase one", code="no_room")
    if how in ("carve", "stone"):
        tool, m = here.best_tool(LINES["carve_tools"])
        if tool is None:
            raise Refused("carving needs a tool in your hands", code="short")
        if how == "stone":
            _mason(mind)
        here.apply("wear", container=here.hands, item=tool, uses=float(LINES["carve_wear"]))
    old = next((x for x in lines if int(x["slot"]) == k), None)
    AC.at_work(here, bid)
    here.do(BL.line_written, bid, {"slot": k, "text": text, "by": here.name, "day": here.day, "how": how,
                                   "was": old["text"] if old else None, "was_by": old["by"] if old else None})
    spot = BL.spot_words(b, k)
    verb = {"paint": "painting", "carve": "carving", "stone": "cutting"}[how]
    if old and old.get("by") != here.name:
        here.do(BL.changed, bid, f"the line {spot} of {b['name']} has been " + ("painted over" if how == "paint" else "cut away")
                + " and new words put there", here.name)
    here.event("write", f"{here.name} was {verb} words {spot} of {b['name']}", actor=here.name, about=[f"building:{bid}"],
               salience=0.6 if not old else 0.8, tags=["building"], own=3.0)
    here.record("write", how, party, site=bid)
    return f"You {'painted' if how == 'paint' else 'carved'} {spot} of {b['name']}: “{text}”."


def erase(here, mind, a, party):
    bid, b = _writing_site(here, a.get("at"))
    k = _slot_of(b, a.get("line"))
    ln = next((x for x in b.get("lines") or [] if int(x["slot"]) == k), None) if k is not None else None
    if ln is None:
        have = "; ".join(f"{int(x['slot']) + 1}: {BL.spot_words(b, int(x['slot']))}" for x in b.get("lines") or []) or "none"
        raise Refused(f"say which line of {b['name']} to scratch out (\"line\": {have})", code="unclear")
    if ln.get("how") in ("carve", "stone"):
        tool, m = here.best_tool(LINES["carve_tools"])
        if tool is None:
            raise Refused("scratching out a carved line needs a tool in your hands", code="short")
        here.apply("wear", container=here.hands, item=tool, uses=float(LINES["carve_wear"]))
    AC.at_work(here, bid)
    here.do(BL.line_gone, bid, k)
    spot = BL.spot_words(b, k)
    if ln.get("by") != here.name:
        here.do(BL.changed, bid, f"the line {spot} of {b['name']} has been scratched out", here.name)
    here.event("write", f"{here.name} was scratching out the words {spot} of {b['name']}", actor=here.name, about=[f"building:{bid}"],
               salience=0.9, tags=["building"], own=3.0)
    here.record("erase", ln.get("how"), party, site=bid, was=ln["text"], was_by=ln.get("by"))
    return f"You scratched out the line {spot} of {b['name']} (it said: “{ln['text']}”)."
