"""Whether a technique can be done here now (DA-25 2c, moved from knowledge.py): a site's readiness, which asks the features whose
state it draws on (farming's holdings and teams, building's springs and soundness, processing's rooms, gear's lines, a package's
own `work.ready`), the shortfall a refusal names, the scripted bots' candidates, and a craft's parts as one is told them by level
(its inputs, what it gives, its units, where, and a tool's life, which asks gear). A caller file: no feature imports it.
"""
from __future__ import annotations

from cybertron2.engine.data import FITTINGS, RESOURCES, TECHNIQUES, TRY
from cybertron2.engine import clocks as CK
from cybertron2.engine.features.building import api as BL
from cybertron2.engine.features.farming import api as FM
from cybertron2.engine.features.gear import api as GE
from cybertron2.engine.features.processing import api as PROC
from cybertron2.engine import packages as PKG
from cybertron2.engine import packs as PK
from cybertron2.engine.knowledge import available, doing, draws_at, label, level, skill_word, where


def ready(here, tech, kind, key, a=None) -> str:
    """'' if the site can be worked by this technique now, else why not (what it draws on, in its state)."""
    t = TECHNIQUES[tech]
    y = (t.get("yield") or {}).get("kind")
    if t.get("seasons") and here.calendar()["season"] not in t["seasons"]:
        return f"{label(tech)} is done in {' and '.join(t['seasons'])}"
    if kind == "parcel" and y in ("sow", "break", "tend", "manure", "crop", "herd", "milk", "slaughter", "works", "select", "fence", "gate",
                                  "pull", "dig_strip"):
        return FM.ready(here, tech, key, a)                                  # on whose holding (D2-172)
    if kind == "parcel":
        p = here.parcels()[key]
        d = draws_at(here, tech, key)
        for f in PKG.hook("work.ready"):                                      # a package's own (`work.ready`): ice, a run passing, a season
            why = f(here, tech, t, key, p, d)
            if why is not None:
                return why
        if d in RESOURCES and d not in p["res"]:                              # any stock the data names (D4-103)
            return f"there is no {({'plants': 'wild food', 'grass': 'grass to cut', 'willow': 'willow to cut', 'shallows': 'shallow water to fish'}).get(d, d)} at {p['name']}"
        if d == "willow" and p["res"][d]["S"] < 0.5:
            return f"the willow at {p['name']} is cut back: no rods left worth cutting until spring"
        if d == "grass" and p["res"][d]["S"] <= 0.2 * p["res"][d]["K"]:
            return f"{p['name']} is grazed too short to cut"
        if d == "dung" and p["res"][d]["S"] < 1:
            return f"there is little dung on {p['name']}"
        if d in ("seam",) and p["res"][d]["S"] <= 1e-9:
            return f"the seam at {p['name']} is worked out"
        if d == "plants" and p["res"][d]["S"] <= (here.p["refuge"] + 0.02) * p["res"][d]["K"]:
            return f"{p['name']} is picked bare"
        if d == "fish" and p["res"][d]["S"] <= (here.p["refuge"] + 0.02) * p["res"][d]["K"]:
            return f"the fish at {p['name']} are fished out for now"
        if d == "shallows" and p["res"][d]["S"] <= (here.p["refuge"] + 0.02) * p["res"][d]["K"]:   # never "no fish" (u2 §4.6)
            return f"the shallows of {p['name']} are fished out for now, and nothing is running"
    if kind == "thing":
        c = here.thing(key)
        if not c or not (c.get("body") or c.get("beast")):                    # a body, or a dead beast (brief 3 §4)
            return "there is no body there"
        if c.get("burnt") is not None:
            return "it has been burned; ash and bone are left"
        if c.get("buried") is not None:
            if str((a or {}).get("method", "")).lower() == "cairn":            # a cairn over the grave, after the burial (D4-99)
                return f"the grave of {c['of']} already has a cairn" if c.get("cairn") else ""
            return f"{c['of']} is already buried" + ("" if c.get("cairn") else "; a cairn of stones can still be raised over the grave "
                                                      "(method cairn, 3 stone)")
        return ""
    if kind == "building" and PROC.hangs_in_building(tech):                   # u4: the room,
        why = PROC.refuse_load(here, tech, key)
        if why:
            return why
    if kind == "building" and any(FITTINGS[f].get("spring") for f in (t.get("at") or {}).get("fittings") or [] if f in FITTINGS):
        sp = next(FITTINGS[f]["spring"] for f in t["at"]["fittings"] if FITTINGS.get(f, {}).get("spring"))   # brine drawn there (5 §4b.3)
        if not here.near_spring(BL.parcel_of(here, key), sp):
            return f"there is no {sp} spring at or beside {BL.name_of(here, key)} to draw from"
    if kind == "building" and y == "repair":
        if BL.sound(here, key):                                                # a monument by its own measure (a weir's sections)
            return f"{BL.name_of(here, key)} is sound"
    if kind == "parcel" and y == "clear_built" and any(c.get("left", 0) > 1e-9 for _, _, c in FM.standing(here, key)):
        return f"{here.parcels()[key]['name']} has a crop standing in it"
    return ""


def shortfall(here, mind, tech, mult=1.0, at=None, extra=None, a=None) -> str:
    """'' if the technique can be done here now, else what is short."""
    t = TECHNIQUES[tech]
    sites = where(here, tech, graves=str((a or {}).get("method", "")).lower() == "cairn")
    if not sites:
        need = t.get("at", {})
        what = need.get("covers") or [FITTINGS[f]["label"] for f in need.get("fittings", [])] or ["building"]
        what = [x[2:] if x.startswith("a ") else x[3:] if x.startswith("an ") else x for x in what]   # "no hand mill", not "no a hand mill"
        return f"there is no {' or '.join(what)} here you can use"
    if at is not None and t.get("at"):
        if not any(s[1] == at for s in sites):
            return f"{label(tech)} is done at {', '.join(s[2] for s in sites)}, not there"
        sites = [s for s in sites if s[1] == at]
    if t.get("tools"):
        tool, m = here.best_tool(t["tools"])
        if m is None:
            from cybertron2.engine.data import TOOLS
            near = next((cid for cid in here.takeable() if cid != here.hands and any(here.contents(cid).get(x, 0) >= 1 for x in TOOLS)), None)
            return f"you need a tool in your hands for {label(tech)}" + (
                f"; there is one in {here.buildings()[near[len('stock:'):]]['name']}'s store: take it into your hands (move)" if near else "; you have none")
    for f_ in t.get("home_fittings") or []:                                   # kept at one's home (a dog for a watch)
        if not any((here.buildings()[b].get("fittings") or {}).get(f_) for b in here.homes_here() if b in here.buildings()):
            return f"you keep no {f_} at your home here"
    if t.get("gear_x") and not any(GE.sound_here(here, g) > 0 for g in t["gear_x"]):   # a line to fish with (u2 §4.5)
        return "you have no line to fish with (a hand line, or a rod and line)"
    if t.get("animals") or t.get("uses"):
        why = FM.team_shortfall(here, t)
        if why:
            return why
    for item, q in (t.get("inputs") or {}).items():
        alts = q if isinstance(q, dict) else {item: q}
        if t.get("batch") and not any(available(here, i, extra=extra) > 1e-6 for i in alts):    # any amount, up to the batch (4c §6.1)
            i, n = next(iter(alts.items()))
            from cybertron2.engine import acting as AC
            return f"it takes up to {round(n * mult, 2):g} {i}, and you have none to hand" + AC.short_note(here, i)
        if t.get("batch"):
            continue
        if not any(available(here, i, extra=extra) + 1e-9 >= round(n * mult, 2) for i, n in alts.items()):
            i, n = next(iter(alts.items()))
            more = "".join(f" or {round(n2 * mult, 2):g} {i2}" for i2, n2 in list(alts.items())[1:])
            from cybertron2.engine import acting as AC                         # who took it today; where it comes from (D4-95)
            return f"it needs {round(n * mult, 2):g} {i}{more}; you have " + " and ".join(
                f"{available(here, i2, extra=extra):.1f} {i2}" if len(alts) > 1 else f"{available(here, i2, extra=extra):.1f}" for i2 in alts) \
                + " to hand" + AC.short_note(here, i)
    if sites[0][0] != "anywhere":
        why = [ready(here, tech, k, key, a) for k, key, _ in sites]
        if all(why):
            return why[0]
    return ""


def doable(here, mind) -> list:
    """The scripted bots' candidates: "verb technique" for each technique one could do here now (smoke tests only). Never shown to a
    person: the list of what one could do today is gone from every prompt (D2-286)."""
    out = []
    for tech, t in TECHNIQUES.items():
        if t.get("modifies"):
            continue
        lvl = level(mind, tech)
        if t.get("crew") and lvl not in ("rough", "capable", "known") and PK.on(t, mind.packs):
            lvl = "known"                                                     # anyone can work on a crew (D2-66), of this world's packs
        if lvl not in ("rough", "capable", "known") or t["verb"] == "build" or (t.get("yield") or {}).get("kind") == "clear_built":
            continue
        if not shortfall(here, mind, tech, TRY[lvl]["inputs"]):
            out.append(f"{t['verb']} {tech}")
    return out[:10]


def craft_parts(tech, lvl, rec=None, w=None) -> tuple:
    """A craft as one at `lvl` is shown it (D2-263; u3 §4): at known and capable its inputs with their batch, what it gives, its units
    and where; at known also its life and its season (D2-251); at capable the odds and the extra materials; at rough its inputs as
    the card has them; aware, its name and where one heard of it. Returned as (what doing it does, the words in its brackets). Numbers come from the data at the world's factor (`w`). The
    season is left out (D5-2: seasons are the world's), and "anywhere" (W-109)."""
    t = TECHNIQUES[tech]
    lab = doing(tech)
    rec = rec or {}
    src = f"{rec['source']}; " if rec.get("source") and lvl in ("rough", "capable") else ""   # whom to ask (finding 3)
    if lvl == "aware":
        return lab, rec.get('source') or 'you know of it'
    ins = t.get("inputs") or {}
    place = _place_words(t)
    gives = _gives_words(t)
    hours = bool(t.get("hours"))
    units = CK.act_units(t, w) if hours else int(t.get("units", 1) or 0)
    if lvl == "rough":
        body = _ins_words(ins) or "no materials"
        return lab, f"{src}a rough idea: {body}" + (f", {place}" if place != "anywhere" else "")
    if hours and isinstance(t.get("gives"), dict) and len(t["gives"]) == 1:
        item = next(iter(t["gives"]))
        b = CK.batch_of(t, w)
        thing = GE.plural(item) if b != 1 else item
        body = (f"up to {b} {thing} a unit, each from {_ins_words(ins)}" if b > 1 else
                f"{_ins_words(ins) or 'no materials'}, {units} unit{'s' if units != 1 else ''}; gives a {item}") if ins else \
            f"{units} unit{'s' if units != 1 else ''}; gives {gives}"
        life = GE.life_words(item, w) if lvl == "known" else ""
    elif t.get("batch") and ins:
        body = f"up to {_ins_words(ins)}, {units} unit{'s' if units != 1 else ''}" + (f"; gives as much {gives.split(' ', 1)[-1]}" if gives else "")
        life = ""
    elif ins:
        body = f"{_ins_words(ins)}, {units} unit{'s' if units != 1 else ''}" + (f"; gives {gives}" if gives else "")
        life = ""
    else:
        body = f"{units} unit{'s' if units != 1 else ''}" if units else ""
        life = ""
    bits = [x for x in (body, place if place != "anywhere" else "", life) if x]
    head = "known" if lvl == "known" else "capable"
    if lvl == "known" and rec.get("skill") is not None:
        head += f", {skill_word(float(rec['skill']), tech, w)}"
    if lvl == "capable":
        bits.append(f"works about {int(round(TRY['capable']['chance'] * 4))} times in 4, with about "
                    f"{'a third' if abs(TRY['capable']['inputs'] - 1.3) < 0.05 else str(round((TRY['capable']['inputs'] - 1) * 100)) + '%'} more materials")
    return lab, f"{src}{head}" + (": " + "; ".join(bits) if bits else "")


def _or(xs) -> str:
    xs = list(xs)
    return ", ".join(xs[:-1]) + " or " + xs[-1] if len(xs) > 2 else " or ".join(xs)


def _place_words(t) -> str:
    """Where a craft is done, from the data (u3 §4.1): 'at a smoke racks', 'at a house', 'on water, fen or meadow', 'anywhere'."""
    at = t.get("at") or {}
    if at.get("fittings"):
        labs = [FITTINGS.get(f, {}).get("label", f).removeprefix("a ").removeprefix("an ").removeprefix("the ")
                for f in at["fittings"]]
        return "at " + _or(("an " if x[:1] in "aeiou" else "a ") + x for x in labs)
    if at.get("building"):
        return "at a house"
    if at.get("covers"):
        return "on " + _or(at["covers"])
    if at.get("things"):
        return "at " + _or(at["things"])
    return "anywhere"


def _ins_words(ins, mult=1.0) -> str:
    return " and ".join(" or ".join(f"{round(float(n) * mult, 3):g} {i}" for i, n in q.items()) if isinstance(q, dict)
                        else f"{round(float(q) * mult, 3):g} {item}" for item, q in (ins or {}).items())


def _gives_words(t) -> str:
    g = t.get("gives")
    if not g:
        return ""
    return g if isinstance(g, str) else " and ".join(f"{q:g} {i}" for i, q in g.items())
