"""What an agent is shown (proposals/seeing.md): the system prompt (who it is, how life works, its place and others as it knows them,
what it knows how to do, how to act), the morning message, the talk-step and setting-off messages, and the reply schema. Built from
`Here` and `Mind` only (D4-35); every rule's number comes from the physics, every verb from the registry (D4-24).
"""
from __future__ import annotations

import copy
import math

from cybertron2.engine import buildings as BL, forests as FO, agreements as AG, farm as FM, knowledge as KN, modifiers as MOD, perceive as PC, verbs as V
from cybertron2.engine import packs as PK
from cybertron2.engine.data import BLUEPRINTS, FITTINGS, FUSE, HERDS, ITEMS, MODIFIERS, MONUMENTS, ROOMS, SPACE, TECHNIQUES, TIERS
from cybertron2.engine.here import CONDITION, STAGES, show
from cybertron2.engine.world import show_fine

SCHEMA = {
    "type": "object",
    "properties": {
        "why": {"type": "string"},
        "actions": {"type": "array", "items": {"type": "object", "properties": {
            "do": {"type": "string"}, "what": {"type": "string"}, "at": {"type": "string"}, "to": {"type": "string"},
            "item": {"type": "string"}, "qty": {"type": "number"}, "from": {"type": "string"}, "target": {"type": "string"},
            "aim": {"type": "string"}, "offer": {"type": "string"}, "person": {"type": "string"}, "thing": {"type": "string"},
            "household": {"type": "string"}, "name": {"type": "string"}, "for": {"type": "string"}, "feed": {"type": "boolean"},
            "days": {"type": "number"}, "lots": {"type": "number"}, "agreement": {"type": "string"}, "hidden": {"type": "string"},
            "method": {"type": "string"}, "on trouble": {"type": "string"}, "stop at": {"type": "string"}, "gather": {"type": "boolean"},
            "searching": {"type": "string"}, "meeting": {"type": "string"}, "lead": {"type": "string"},
            "with": {"type": "string"}, "units": {"type": "number"}, "heir": {"type": "string"}, "head": {"type": "string"},
            "text": {"type": "string"}, "pass": {"type": "string"}, "structure": {"type": "string"}, "how": {"type": "string"},
            "describe": {"type": "string"}, "description": {"type": "string"}, "line": {"type": "string"}, "storey": {"type": "number"},
            "room": {"type": "string"}, "on": {"type": "string"}, "plots": {"type": "number"}},
            "required": ["do"]}},
        "say": {"type": "array", "items": {"type": "object", "properties": {"to": {"type": "string"}, "text": {"type": "string"}},
                                            "required": ["to", "text"]}},
        "tell": {"type": "array", "items": {"type": "object", "properties": {"to": {"type": "string"}, "text": {"type": "string"}},
                                             "required": ["to", "text"]}},
        "explain": {"type": "array", "items": {"type": "object", "properties": {"to": {"type": "string"}, "what": {"type": "string"}},
                                                "required": ["to", "what"]}},
        "offers": {"type": "array", "items": {"type": "object", "properties": {
            "to": {"type": "string"}, "give": {"type": "string"}, "get": {"type": "string"}, "lots": {"type": "number"},
            "for": {"type": "string"}}, "required": ["give", "get"]}},
        "attend": {"type": "string"},
        "note": {"type": "array", "items": {"type": "object", "properties": {"title": {"type": "string"}, "text": {"type": "string"}},
                                             "required": ["title", "text"]}},
        "pin": {"type": "string"},
        "forget": {"type": "array", "items": {"type": "string"}},
        "open": {"type": "array", "items": {"type": "string"}},
        "look_up": {"type": "array", "items": {"type": "string"}},
        "rules": {"type": "array", "items": {"type": "object", "properties": {          # standing rules, records in their own
            "rule": {"type": "string"}, "name": {"type": "string"}, "people": {}, "goods": {}, "places": {}, "in": {"type": "string"},
            "at least": {}, "order": {}, "who": {"type": "string"}, "qty": {}, "act": {"type": "object"}, "when": {"type": "object"},
            "unless": {"type": "object"}, "for": {"type": "string"}, "words": {"type": "string"}, "n": {"type": "number"}},
            "required": ["rule"]}},                                                  # field (D2-339)
        "memory": {"type": "string"},
        "keep": {"type": "array", "items": {"type": "string"}},
        "drop": {"type": "array", "items": {"type": "integer"}},
    },
    "required": ["why", "actions"],
}


def _known(mind):
    """The names the agent knows: people, households, buildings, places and herds (seeded and seen: D4-21, D4-35)."""
    people = sorted(x for x, k in mind.kin().items() if x != mind.name)
    places = mind.places()
    buildings = sorted({b for p in places.values() for b in p.get("buildings", [])})
    parcels = sorted({x for p in places.values() for x in p.get("parcels", [])})
    herds = sorted({x for p in places.values() for x in p.get("herds", [])})
    nodes = sorted(p["name"] for p in places.values())
    holds = sorted({k.get("household") for k in mind.kin().values() if k.get("household")} | ({mind.household} if mind.household else set()))
    return people, buildings, parcels, herds, nodes, holds


def schema_for(here, mind) -> dict:
    """The reply schema with closed arguments as enums of what the agent knows; free text stays free."""
    people, buildings, parcels, herds, nodes, holds = _known(mind)
    from cybertron2.engine import packs as PK
    techs = sorted(t for t in TECHNIQUES if KN.level(mind, t) is not None and t not in MODIFIERS) or sorted(t for t in PK.techniques() if t not in MODIFIERS)
    s = copy.deepcopy(SCHEMA)
    a = s["properties"]["actions"]["items"]["properties"]
    a["do"]["enum"] = list(dict.fromkeys([v for v in V.VERBS if V.verb_here(here, v)] + sorted({c for d in FUSE.values() for c in d["choices"] + d.get("also", [])})))
    a["on trouble"]["enum"] = TECHNIQUES["on trouble"]["values"]
    a["meeting"] = {"type": "string", "enum": TECHNIQUES["meeting"]["values"]}
    # the night's choices are in the one schema, so an urgent call continues the agent's conversation (D2-84; a new schema restarts it)
    a["item"]["enum"] = PK.items()
    a["what"]["enum"] = techs + [x for x in ("shelter", "shelter and food") if x not in techs]
    # "at" stays free text: a place, a building, or a child cared for (work care at <the child>); the verbs refuse what is not there
    # "to" stays free text: it names a place, a way as the roads name it (an unexplored one too: D4-47), a person, a household or a
    # store, and the verbs refuse what is not there; an enum of ways by where one stands restarted the conversation at every move
    a["from"]["enum"] = people + buildings
    a["target"]["enum"] = people + buildings
    a["person"]["enum"] = people
    a["aim"]["enum"] = ["rob", "hurt"]
    a["thing"]["enum"] = ["door"] + parcels + buildings + herds
    a["household"]["enum"] = holds
    a["for"]["enum"] = ["my household"] + people + holds
    for key in ("hidden", "method"):                                          # modifiers (D2-93): their values
        a[key]["enum"] = sorted({TECHNIQUES[m]["value"] for m in MODIFIERS if TECHNIQUES[m]["key"] == key})
    for k in ("tell", "explain"):
        s["properties"][k]["items"]["properties"]["to"]["enum"] = people
    s["properties"]["explain"]["items"]["properties"]["what"]["enum"] = techs
    s["properties"]["say"]["items"]["properties"]["to"]["enum"] = ["everyone"] + buildings
    s["properties"]["offers"]["items"]["properties"]["to"]["enum"] = ["anyone"] + people
    s["properties"]["offers"]["items"]["properties"]["for"]["enum"] = ["my household"] + holds
    s["properties"]["attend"]["enum"] = people + buildings + parcels + herds + ["the sky", "the place in general", "the village"]
    s["properties"]["look_up"]["items"]["enum"] = techs
    if here.setting("tags"):                                                    # tags and names are free text (D4-68)
        a["as"] = {"type": "string"}
        for k in ("thing", "from"):
            a[k].pop("enum", None)
        s["properties"]["attend"].pop("enum", None)
    s["properties"]["fallback"] = copy.deepcopy(s["properties"]["actions"])    # units left over: what one does with them
    over = int((here.p.get("labour") or {}).get("over_units", 0) or 0)
    if over:                                                                   # pushing on past the day's units (Q-2, D4-103)
        s["properties"]["overwork"] = {"type": "integer", "enum": list(range(over + 1))}
    if here.setting("evening"):
        a["when"] = {"type": "string", "enum": ["morning", "nightfall"]}
    from cybertron2.engine import core as CORE
    if CORE.on(here):                                                          # u9 §1.3: "do" free (a craft or an act, the shapes
        for k in ("do", "what"):                                               # resolve it); on trouble in the alphabet's order; rule
            a[k].pop("enum", None)                                             # a free act; look_up back in the reply (W-109)
        s["properties"]["look_up"]["items"].pop("enum", None)
        a["on trouble"]["enum"] = sorted(a["on trouble"]["enum"])
        s["properties"]["fallback"] = copy.deepcopy(s["properties"]["actions"])
    _drop_empty_enums(s)                                                       # one who knows nobody: the name is free text
    return s


def _drop_empty_enums(node) -> None:
    """An empty enum is not a valid schema (the call is refused): a field with nothing to choose from stays free text."""
    if isinstance(node, dict):
        if node.get("enum") == []:
            node.pop("enum")
        for v in node.values():
            _drop_empty_enums(v)
    elif isinstance(node, list):
        for v in node:
            _drop_empty_enums(v)


def _craft_note(tech) -> str:
    inner = craft_note_words(tech)
    return tech + (f" ({inner})" if inner else "")


def craft_note_words(tech) -> str:
    """The words of the old prompt's note on a craft (in its brackets), joined from its parts (`craft_bits`; D2-356)."""
    return ("; " if TECHNIQUES[tech]["verb"] == "build" and tech in ROOMS else ", ").join(craft_bits(tech))


def craft_bits(tech) -> list:
    """The old prompt's note on a craft, as its parts (a room's: its floor, then each structure's cost); `_craft_note` joins them."""
    t = TECHNIQUES[tech]
    if t.get("note"):                                                          # a wild method: what it is, no multipliers, no kinds (D2-204)
        return [t["note"]]
    bits = []
    at = t.get("at") or {}
    if at.get("fittings"):
        bits.append("at " + " or ".join(KN.thing_titled(FITTINGS[f]) for f in at["fittings"]))
    tools = t.get("tools")
    if tools:
        bits.append("bare hands cannot" if "bare" not in tools else f"bare hands x{tools['bare']:g}")
        if "copper" in tools:
            bits.append(f"a copper tool x{tools['copper']:g}")
    if t.get("weapon"):
        bits.append("a weapon helps")
    if t["verb"] == "build":
        if tech in ROOMS:                                                      # every structure it can be built in (02zh §9)
            r = ROOMS[tech]
            by = []
            for st in ("wattle", "timber", "stone"):
                if st in r:
                    c = BL.room_cost(tech, st)
                    by.append(f"{st}{' (a mason' + chr(39) + 's)' if st == 'stone' else ''}: " + ", ".join(f"{q:g} {i}" for i, q in c["materials"].items())
                              + f", {c['units']:g} units")
            return [f"{r['floor']} spaces of floor"] + by
        b = BLUEPRINTS.get(tech) or FITTINGS.get(tech) or MONUMENTS.get(tech)
        f = FITTINGS.get(tech) or {}
        mats = ", ".join(f"{q:g} {i}" for i, q in b["materials"].items()) + (f" a {b['per']}" if b.get("per") else "")
        bits.append(", ".join(x for x in (mats, f"{b['units']} units of work") if x))
        if f:
            sp = int(f.get("spaces", 0)) - int(f.get("room", 0))
            bits.append(f"{int(f.get('spaces', 0))} space{'s' if f.get('spaces') != 1 else ''} of floor" + (f" a {f['per']}" if f.get("per") else "")
                        + (" (its own room)" if f.get("room") else "") + (f", {f['ground']} of ground" if f.get("ground") else "") if sp or f.get("ground") or f.get("room") else "no floor")
            if f.get("holds"):
                k, q = next(iter(f["holds"].items()))
                bits.append(f"holds {q:g} {k}" + (" a space of the building's ground" if f.get("by") == "footprint" else
                                                    " a space" if f.get("by") == "space" else " a space of its floor" if f.get("by") == "floor" else ""))
            if f.get("heavy"):
                bits.append("ground floor only")
        if tech in MONUMENTS:
            bits.append("a monument: no room, 3 lines")
        if f.get("apart"):                                                     # a smokehouse (brief 5 §4a)
            bits.append("in a building of its own, with no beds or hearth")
        if f.get("spring"):                                                    # a brine pan (brief 5 §4b)
            bits.append(f"only in a building at or beside a {f['spring']} spring")
    if t.get("manual"):                                                        # how it is done, for those who know it (brief 5 §6)
        bits.append(t["manual"])
    return bits


def _verb_extra(here, v, args, doc):
    """What a world's settings add to a verb's line: naming things by their tags (D4-68), setting off in the morning (D4-67)."""
    if v == "name" and here.setting("tags"):
        args = args[:-1] + ', or "thing": a tag (H2, T5) and "as": the name you give it}'
        doc += ("; or give a group of beasts or a thing a name of your own: you, everyone here and your household will know it by "
                "that name, and can use it in place of the tag")
    if v == "travel" and here.setting("evening"):
        args = args[:-1] + ', "when"?: morning | nightfall}'
        doc = ("leave at nightfall (the default: you work the day, sleep out on the road, and arrive the next day at midday with half "
               "your units) or in the morning (\"when\": \"morning\", as your first act: you walk all day and arrive by nightfall, "
               "with no night out on a one-day road). On the road you decide nothing unless something happens (trouble, a meeting, a "
               "find); what you choose here is what you do if the road gives trouble, and whether you stop for others you meet (pass "
               "by: you go on without a word)")
    return args, doc


def evening(w) -> bool:
    """The day with an evening at the hearth (D4-65 to D4-67): a world turns it on with `evening: true`."""
    return bool((w.spec or {}).get("evening"))


def verb_lines(here, mind) -> str:
    out = []
    for v, d in V.VERB.items():
        if not V.verb_here(here, v) or any(f.get("retired") for f in d.get("iface") or []):   # a retired face (the old rule act's
            continue                                                           # kinds: the rules block's grammar instead, W-109)
        crafts = [_craft_note(t) for t in TECHNIQUES if TECHNIQUES[t]["verb"] == v and KN.level(mind, t) is not None]
        if "{crafts}" in d["doc"] and not crafts:
            continue
        n = V.verb_units(here.p, v)
        cost = ("the units you choose" if V.VERB[v]["cost"] == "units" else "the craft's units") if n is None else \
            ("free" if n == 0 else f"{n} unit{'s' if n > 1 else ''}")
        args, doc = d["args"], d["doc"]
        args, doc = _verb_extra(here, v, args, doc)
        if v == "build":                                                       # rooms apart from fittings (D4-94)
            known = [t for t in TECHNIQUES if TECHNIQUES[t]["verb"] == v and KN.level(mind, t) is not None]
            fit = [_craft_note(t) for t in known if t in FITTINGS]
            rest = [_craft_note(t) for t in known if t not in FITTINGS]
            crafts = (["buildings and rooms: " + "; ".join(rest)] if rest else []) + \
                     ([f"fittings, put inside a building you name in \"at\" (never on open ground; a camp takes only beds and a fire ring): "
                       + "; ".join(fit)] if fit else [])
        out.append(f"- {v} {args}".rstrip() + f": {doc.replace('{crafts}', '. '.join(crafts) if v == 'build' else '; '.join(crafts))}".rstrip(": ") + f" ({cost})")
        mods = MOD.lines(mind, v, place=True) + [x for t in TECHNIQUES if TECHNIQUES[t]["verb"] == v for x in MOD.lines(mind, v, t)]
        if mods:                                                               # the ways of doing it one knows (D2-93)
            out.append("  ways: " + "; ".join(dict.fromkeys(mods)))
        if v == "build":
            out += _build_more(here, mind)
    return "\n".join(out)


def _build_more(here, mind) -> list:
    """The rest of what building can do (02zh §9): rooms added, storeys, upgrades, words written with the build; and, for one's own
    buildings here, what each addition would take, whether or not one has it."""
    sp = SPACE["storeys"]
    out = ["  also: a room added to a building here (\"at\": the building) costs a quarter less; an upper storey (stone only, "
           f"\"storey\": 2 or 3) costs {sp[2]:g} or {sp[3]:g} times a room alone and takes no ground; "
           "{\"what\": \"upgrade\", \"at\", \"to\": \"timber\" | \"stone\"} rebuilds it (the new structure's materials for its rooms, less "
           "a quarter, and the work; it counts as damaged until done), or {\"what\": \"upgrade\", \"at\", \"how\"} builds it finer for the "
           "difference; \"describe\": a sentence in your own words, written with the build; a new building takes its rooms' floor "
           "from the ground (built ground 24 spaces a unit of size, scrub 16)"]
    for bid in here.homes_here():
        b = here.buildings()[bid]
        if b.get("monument") or b["structure"] == "camp" or b.get("unfinished"):
            continue
        par = here.parcels()[b["parcel"]]
        bits = []
        for k in ROOMS:
            c = BL.room_cost(k, b["structure"], added=True, how=BL.tier(b))
            if c:
                bits.append(f"an added {k} " + ", ".join(f"{show(q)} {i}" for i, q in c["materials"].items()) + f", {show(c['units'])} units")
        order = SPACE["order"]
        if b["structure"] in order[:-1]:
            to = order[order.index(b["structure"]) + 1]
            c = BL.upgrade_cost(b, to)
            bits.append(f"upgrade to {to}: " + ", ".join(f"{show(q)} {i}" for i, q in c["materials"].items()) + f", {show(c['units'])} units")
        out.append(f"  at {b['name']} ({b['structure']}; {BL.space_words(b, here.stock(bid))}; {par['name']}: "
                   f"{max(0, BL.ground_free(b['parcel'], par, here.buildings()))} spaces of ground free): " + "; ".join(bits))
    return out


REPLY_LINES = """Reply with JSON:
- "why": a sentence or two on what you mean to do today and why.
- "actions": today's plan, in order, each {"do": verb, ...}. Actions beyond your units are not done. "for": a person or your
  household, on work, gathering, making, building, giving and accepting: done on their behalf (the goods go into their store here).
- "fallback": [actions] for units left over, in order; they stand until you change them: done again and again, until your units
  are used or none of them can be done (your own standing rules come first; units left are rest).
- "tell": [{"to": a person here, "text"}] said to that person alone. They hear it before the day's work and may answer or change
  their plans. You have a set number of private messages a day (answers count too); shown each morning.
- "say": [{"to": "everyone" or a building you have access to, "text"}] said to everyone here, or in a building (everyone who has
  access to it and is here today hears it). It does not call them away from their day. Each thing you say aloud takes one unit.
- "explain": [{"to", "what": the craft's name}] explain a craft you know well to someone here (they get a rough idea of it; free).
- "offers": [{"to": a person here or "anyone", "give", "get", "lots"?, "for"?}] an exchange. Goods as "2 bread"; a promise as
  "1 copper tool by day 10"; payments as "2 grain every 3 days for 4 times"; work as "work 2 days". What is due now moves at once
  when accepted, both ways or not at all; the rest is owed, and paid wherever both are at one place on its day, or falls into
  arrears. An offer to one person lasts the day; to anyone, while you stay here.
- "attend": the one thing you pay close attention to today. You will see it in detail tomorrow morning. It costs nothing.
  "the village": how the place fits together, what lies next to what and where the ways out leave.
- "note": [{"title", "text"}] write or replace a private note (up to 8, about 150 words each); "pin": a title to show every morning;
  "forget": [titles].
- "open": [note titles] and "look_up": [crafts]: shown to you before the day's work, when you may change your plan.
- "memory", "keep", "drop": only when asked for at the end of a stretch of days."""


def _labour_lines(p) -> list:
    """Labour's costs, as everyone knows them (labour.py; D4-103 phase 2): shown only where they are on."""
    from cybertron2.engine.data import FITTINGS
    lb = p.get("labour") or {}
    out = []
    bits = []
    if float(lb.get("work_food", 0) or 0):
        bits.append(f"each unit you work adds {lb['work_food']:g} to your night's food" + (f", a night on guard {lb['guard_food']:g}"
                    if float(lb.get("guard_food", 0) or 0) else "") + "; eat less than your ration and your work's share and you go hungry")
    if int(lb.get("over_units", 0) or 0):
        bits.append(f"you may push on up to {lb['over_units']} units past your day's (\"overwork\"): each costs {lb['over_food']:g} "
                    f"units' food and {lb['fatigue']} unit off the next day")
    if float(lb.get("step", 0) or 0):
        bits.append(f"walking tires: each step from one place to the next on your day's way, past the first "
                    f"{int(lb.get('free_steps', 2))}, costs {lb['step']:g} of a unit, taken from a later day")
    if bits:
        out.append("- Work: " + "; ".join(bits) + ".")
    if lb.get("wear"):
        ws = []
        for f, d in FITTINGS.items():
            wr = d.get("wear")
            if not wr:
                continue
            when = (f"after {wr['life']:g} " + ("grain" if wr.get("count") == "inputs" else "uses")) if wr.get("life") is not None \
                else (f"after {wr['years']:g} year" + ("s" if wr["years"] != 1 else "") if wr["years"] >= 1
                      else f"after {wr['years'] * 4:g} season" + ("s" if wr["years"] * 4 != 1 else ""))
            ws.append(f"{d['label']} {when} ({wr['mend']} sets it right)")
        if ws:
            out.append("- Fittings wear and then work at half: " + "; ".join(ws) + ".")
    if float(lb.get("fade_rate", 0) or 0):
        out.append("- A craft left unpractised for a long while loses some of its edge, never all, and comes back quickly with practice.")
    return out


def _kin_lines(mind) -> list:
    out = []
    for x, k in sorted(mind.kin().items(), key=lambda kv: (kv[0] not in mind.members, kv[0])):
        same = x in mind.members
        rel = k["rel"] if not k["rel"].startswith("of the ") or not same else "of your household"
        out.append(f"- {x}: {rel}" + ("" if same else f" ({k['lives']})") + ("" if k.get("alive", True) else " (dead, as you know)"))
    return out


def _ground_words(here, pid, p) -> str:
    """A parcel's ground as anyone there sees it (D2-164, D2-154): on built ground and scrub, its buildings and its ground in spaces,
    used and free; on fields, pasture and meadow, its size in plots."""
    total = BL.ground_total(p)
    if total > 0:
        n = sum(1 for b in here.buildings().values() if b["parcel"] == pid)
        used = BL.ground_used(pid, p, here.buildings())
        word = "built ground" if p["cover"] == "built" else p["cover"]
        room = f"room for {total - used} more spaces" if used < total else "no room left"
        return f"{word}; {n} building{'s' if n != 1 else ''}, {used} of {total} spaces used, {room}"
    if p["cover"] in ("field", "pasture", "meadow"):
        return f"{p['cover']}; {p['size']:g} plot{'s' if p['size'] != 1 else ''}"
    return p["cover"]


def _share_words(here, pid, p) -> list:
    """What stands on a field and who holds its plots (D2-163, D2-172): 'barley on 4 (Reeds 3, Webbs 1), beans on 1 (Coles), 1 fallow'
    and 'held: Reeds 3, Webbs 2, Coles 1' (with disputes: 'the Wynns claim 2 of the Reeds' plots'). A parcel held whole keeps its
    'held by' words."""
    names = FM.names_of(here)
    out = []
    if p["cover"] == "field":
        cw = FM.crop_words(names, p)
        if cw:
            out.append(cw)
    if p["cover"] in FM.LAND:
        hw = FM.held_words(names, p, here.claims(("parcel", pid)))
        if hw:
            out.append(hw)
    return out


def _place_lines(here, mind=None) -> list:
    out = []
    for pid, p in here.parcels().items():
        adj = ", ".join(here.parcels()[q]["name"] for q in p["adj"] if q in here.parcels())
        herds = [h for h in here.herds().values() if h["parcel"] == pid]
        what = sorted({t for t, d in TECHNIQUES.items() if p["cover"] in (d.get("at") or {}).get("covers", [])
                       and (d.get("draws") in (None, "plot", "crop") or d.get("draws") in p["res"] or (d.get("draws") == "herd" and herds))
                       and (d.get("yield") or {}).get("ground", p.get("ground")) == p.get("ground")
                       and (mind is None or d.get("crew") or KN.level(mind, t) in ("rough", "capable", "known")) and PK.on(d)
                       and ((d.get("yield") or {}).get("kind") != "gate" or not FM.ready(here, t, pid))})   # a gate only where one is
        shares = _share_words(here, pid, p)
        held = "" if any(x.startswith("held: ") for x in shares) else _holders(here, ("parcel", pid))
        bits = [_ground_words(here, pid, p)] + shares + ([f"held by {held}"] if held else []) \
            + ([_fence_words(p["fence"])] if p.get("fence") else []) + (["here one can " + ", ".join(what)] if what else [])
        bs = [b["name"] + (" (half built)" if b.get("unfinished") else "") for b in here.buildings().values() if b["parcel"] == pid]
        if bs:
            bits.append("buildings: " + ", ".join(bs))
        if mind is not None:                                                   # how bare it is, as far as one has seen or found (D4-50)
            for k, v in sorted((mind.store.get("land") or {}).items()):
                q, what = k.split("|", 1)
                if q == pid:
                    bits.append(_land_words(what, v) + f" ({_daystr(mind, v['day'])})")
        out.append(f"- {p['name']} ({'; '.join(bits)}): {p['text']}" + (f". Next to {adj}." if adj else "."))
    for bid, b in here.buildings().items():
        if b.get("unfinished"):
            continue
        out.append(building_line(here, bid))
    return out


def building_line(here, bid) -> str:
    """A building as anyone here sees it (02zh §9): what it is, its rooms and storeys, its floor used and free, its tier, who holds
    it, and its description, quoted as its builders' words."""
    b = here.buildings()[bid]
    held = _holders(here, ("building", bid))
    tw = TIERS[BL.tier(b)]["words"]
    if b.get("monument"):
        what = MONUMENTS[b["monument"]]["label"]
        what = (f"a grand {what[2:]}" if BL.tier(b) == "grand" else f"{what}, {tw}") if tw else what
        head = f"- {b['name']}: {what}"
    else:
        tier = ("grand" if BL.tier(b) == "grand" else tw)
        rooms = BL.room_words(b) if b["structure"] != "camp" else ""
        storeys = BL.storeys(b)
        head = (f"- {b['name']}: {b['structure']}" + (f", {tier}" if tier else "") + (f", {rooms}" if rooms else "")
                + (f" in {storeys} storeys" if storeys > 1 else "") + f"; {BL.space_words(b, here.stock(bid))}")
        wk = b.get("works")
        if wk:
            head += f"; {V._works_words(wk)} under way"
    from cybertron2.engine import wild as WL
    if here.has_gap(b):                                                 # a weir's or a mill's gap (brief 5 §3, §3a), as it stands
        head += (f"; its gap {WL.gap(b)}" if WL.is_weir(b) else
                 "; its hatches " + ("shut, the water held above the dam" if WL.gap(b) == "shut" else "drawn, the water let past"))
        if WL.is_weir(b):                                                       # its sections as they stand (D2-210)
            secs = WL.sections(b)
            words = [("stone-footed " if sc.get("foot") else "") + sc["m"] + f" {BL.LEVELS[int(sc['level'])]}" for sc in secs]
            head += f"; {len(secs)} section{'s' if len(secs) != 1 else ''} ({', '.join(words)})"
            if b.get("weir_work"):
                head += f"; {V.WEIR_PART_WORDS.get(b['weir_work']['part'], 'work')} under way"
        if WL.is_weir(b) and b.get("crew"):
            head += f"; worked by {', '.join(b['crew'])}"
    desc = (b.get("description") or {}).get("text")
    return head + (f"; held by {held}" if held else "") + (f"; its builders' words: \u201c{BL.cap_text(desc, 'description')}\u201d" if desc else "")


def _beast_lines(here, mind) -> list:
    """One's household's beasts as one last knew of them (memory: livestock.md "What agents see", D4-35), not as they are."""
    k = mind.store.get("beasts") or {}
    if not k:
        return []
    when = lambda r: "as you have long known" if r["day"] < 0 else ("seen today" if r["day"] == here.day else _daystr(mind, r["day"]))
    rows = sorted(k.values(), key=lambda r: -int(r["day"]))                    # the latest first; at most BEASTS_SHOWN groups
    more = len(rows) - BEASTS_SHOWN
    return ["Your household's beasts, as you last knew of them: " + "; ".join(
        f"{r['name']} ({r['words']}), {r['where']} ({'found missing' if r['how'] == 'missing' else when(r)})" for r in rows[:BEASTS_SHOWN])
            + (f"; and {more} other groups you have not seen lately" if more > 0 else "") + "."]


BEASTS_SHOWN = 4


def _fence_words(fc) -> str:
    """A parcel's fence as its holders and passers-by see it (livestock.md "What agents see")."""
    word = {"wood": "a wattle fence", "stone": "a dry-stone wall"}.get(fc.get("kind"), "a fence")
    if not fc.get("built"):
        return f"{word} going up round it"
    state = {2: "whole", 1: "with gaps in it"}.get(int(fc.get("level", 0)), "down in places")
    return f"{word} round it, {state}" + ("; the gate standing open" if fc.get("gate") == "open" and int(fc.get("level", 0)) > 0 else "")


def _land_words(what, v) -> str:
    if v["how"] == "hunted":                                                   # what a hunt from here showed of the wild (wild.py)
        return f"hunting from here you saw {v['state']}"
    saw = v["how"] == "saw"
    return {"bare": f"you {'saw' if saw else 'found'} it picked bare of {what}" if what != "timber" else
                    f"you {'saw' if saw else 'found'} no standing timber left",
            "thin": f"you {'saw' if saw else 'found'} little {what} left",
            "nothing caught": "you hunted there and caught nothing",
            "good": f"you {'saw' if saw else 'found'} {what} plentiful"}.get(v["state"], f"{what}: {v['state']}")


def _holders(here, thing) -> str:
    hh = here.households()
    names = sorted({(hh[c["claimant"]]["name"] if c["claimant"] in hh else c["claimant"]) for c in here.claims(thing)
                    if c["grounds"] != "granted" and c["claimant"] != "anyone"})
    return " and ".join(names) + (" (disputed)" if len(names) > 1 else "") if names else ""


def _map_lines(mind) -> list:
    out = []
    home = next((nid for nid, p in mind.places().items() if p["days"] == 0), None)
    for nid, p in mind.places().items():
        if nid == home:
            continue
        far = f"{p['days']} day{'s' if p['days'] != 1 else ''} from home" if p["days"] is not None else "no way known"
        ways = ", ".join(f"{w_[0]} ({w_[1]} day{'s' if w_[1] > 1 else ''}{', a cart track' if len(w_) > 2 and w_[2] else ''})" for w_ in p["ways"])
        seen = "" if p["seen"] is None else f" (as you saw it on {_daystr(mind, p['seen'])})" if p["seen"] >= 0 else ""
        out.append(f"- {p['name']}, {far}{seen}: {p['text']} Roads lead from it to {ways}.")
    return out


def _daystr(mind, d) -> str:
    c = mind.calendar(d)
    return f"{c['season']} day {c['day']}"


def weights_text() -> str:
    from collections import Counter
    from cybertron2.engine import packs as PK
    live = {i: ITEMS[i] for i in PK.items()}
    common = Counter(v.get("weight", 1) for v in live.values()).most_common(1)[0][0]
    odd = [f"{i} {v.get('weight', 1):g}" for i, v in live.items() if v.get("weight", 1) != common]
    return "weights: " + ", ".join(odd) + f", everything else {common:g}"


def system_prompt(here, mind) -> str:
    from cybertron2.engine import core as CORE
    if CORE.on(here):                                                          # the core prompt and the shapes (u9; D2-314, D2-331)
        return CORE.system_prompt(here, mind)
    a = mind.person
    stage = {"youth": "a youth, not yet grown", "adult": "a grown adult", "elder": "an elder"}.get(a["stage"], a["stage"])
    home = next((nid for nid, x in mind.places().items() if x["days"] == 0), here.node)
    hn = mind.places()[home]["name"]
    head = " You are its head." if mind.head == mind.name else (f" Its head is {mind.head}." if mind.head else "")
    lines = [f"You are {mind.name}, {stage}, of {mind.household_name or 'no household'} in {hn}.{head}"
             + (f" By trade: {a['trade']}." if a.get("trade") else "")]
    lines.append(f"{hn}: {mind.places()[home]['text']}")
    lines += ["", "Your people:"] + _kin_lines(mind)
    p = here.p
    lines += ["", "How life works here:",
              f"- A day: you plan in the morning; anyone here may speak to you before work, and you may answer; then you work. Work is "
              f"counted in units: {p['units']['summer']} in summer, {p['units']['autumn']} in autumn, {p['units']['winter']} in winter "
              f"(at most {p['youth_units']} for a youth, {p['elder_units']} for an elder); fewer when hungry or hurt. Any units you do "
              "not use are wasted.",
              f"- Each night everyone eats {p['ration']:g} food: what they carry first, then from the stores they may take from where "
              "they are (their household's, or a host's who feeds them). Without a sound, warm house you need more. Missed meals make "
              "you hungry, then starving; starving people work less and can die.",
              "- Food, in meals a unit: " + "; ".join(f"{i} {v['food']:g}" + (f" at a lit fire, {v.get('raw', 0):g} raw" if v.get("cook") else "")
                                                      for i, v in ITEMS.items() if v["food"] > 0 and PK.on(v))
              + ". Spoils fastest in your hands: " + ", ".join(i for i, v in sorted(((i, v) for i, v in ITEMS.items() if PK.on(v)), key=lambda kv: -kv[1]["spoil"])
                                                           if v["food"] > 0 and v["spoil"] >= 0.15)
              + "; under a roof it keeps as well as it can be kept, and faster spoils in the open, the wet and the warm.",
              "- Fuel, as heat: " + ", ".join(f"{i} {ITEMS[i]['heat']:g}" for i in p["heat"]["order"]) + " a unit (firewood is dead wood "
              f"gathered by hand, or young growth cut with a tool; timber is felled). A hearth needs {p['heat']['normal']:g} heat a night "
              f"to cook, {p['heat']['cold']:g} on a cold one, from its building's store, burning firewood first, then timber, then "
              f"charcoal; it warms {p['heat']['hearth_spaces']} spaces of floor, a fire ring {p['heat']['ring_spaces']} and only half in "
              f"the cold. A camp's fire takes {p['heat']['camp']:g}; a fire in the open {p['heat']['open']:g}, from what you carry, and up "
              f"to {p['heat']['share']} sleeping there share it. A cold night without a fire is hard.",
              ] + _labour_lines(p) + [
              "- Buildings are what is in them: beds, a hearth, bins, a quern, an anvil. Anyone can build a small room and put in beds and "
              "bins; a hearth or an anvil takes a trade. Buildings fall into disrepair; repair takes timber.",
              "- What is whose: land, buildings and herds are held by claims that people know of. Anyone can use anything they can reach, "
              "but using what others hold is seen and remembered, and taking from a store that is not yours is theft. A household's "
              "members may use its house and store; its head manages it. You may let others into a house you may let people into (host, "
              "grant), join another household if one who may admit you agrees, leave yours, start one of your own, claim an empty house "
              "or land, or build.",
              "- Knowing how: a craft you know you can do well. You can know of a craft without knowing how. You get a rough idea of "
              "one by watching someone do it, or by having it explained. With a rough idea you can try it, at a cost in materials and a "
              "fair chance of failing; each try teaches you. A day being taught by someone who knows it makes you capable (a youth "
              "learns faster).",
              "- What you notice: each morning you hear what concerned you and what stood out the day before. You see one thing "
              "closely each day, whatever you chose to attend to; the rest you only glimpse."]
    if here.setting("evening"):                                                 # the day's shape with an evening (D4-65 to D4-67)
        lines.append("- The day: in the morning you plan the day's work; a private word you send then can be answered once before "
                     "work. In the evening you are with those you sleep under one roof with: you see how your day went, talk freely "
                     "with them (it costs nothing), and settle the night (where you sleep, whom you let in, trying for a child, setting "
                     "off at nightfall). Calling out to everyone at the place costs a unit of work.")
    if len(mind.places()) > 1:
        lines += ["", f"Other places, as you know them (only what is carried goes between them; a night out costs "
                  f"{p['shelter']['unsheltered']:g} meals, {p['shelter_cold']['unsheltered']:g} in the cold, unless someone takes you in; "
                  f"on foot you carry at most {p['carry']['foot']:g} weight, more with a pack, more again with a cart on a road with a track; {weights_text()}):"] + _map_lines(mind)
    from cybertron2.wild import methods as MT
                                                                                # the rules block (u6 §9; D2-274's visibility)
    lines += [""] + here.rules_block()
    lines += ["", "What you know how to do:"] + KN.crafts_lines(mind, here) + [x for x in [MT.familiar_line(mind)] if x]   # D2-204 §7
    reply = REPLY_LINES
    if int((p.get("labour") or {}).get("over_units", 0) or 0):
        reply = reply.replace('''- "tell":''', f'''- "overwork": 0 to {p["labour"]["over_units"]}: units to push on past your day's if your plan needs them.
- "tell":''')
    lines += ["", "What you can do (each action is a verb and what it acts on):", verb_lines(here, mind), "", reply]
    return "\n".join(lines)


def _yesterday_record(mind, opening) -> list:
    days = mind.store["days"]
    if not days:
        return []
    r = days[-1]
    out = ["You did: " + (" ".join(r["did"]) or "nothing")]
    if opening and r.get("said"):
        out.append("You said (words, not deeds): " + " | ".join(x[:200] for x in r["said"]))
    heard = r["heard"] if opening else [x for x in r["heard"] if not x.startswith(PC.DIRECT)]
    if heard:
        out.append("Heard" + ("" if opening else " (besides what was said to you, which you answered at the time)") + ":")
        out += [f"- {x}" for x in heard]
    return out


def _meals(goods) -> float:
    return sum(float(q) * float(ITEMS.get(i, {}).get("food", 0.0)) for i, q in goods.items() if q > 1e-9)


def house_food(here, bid) -> tuple:
    """(store, door, rack): the food of one's house in meals: in its store, left at its door and hanging on a rack inside it, the door
    and the rack only as the night's meal reaches them (what one may take: world.takeable, D4-89; brief 4c §6.5)."""
    reach = set(here.takeable())
    things = here.house_things(bid)
    door = sum(_meals(c["goods"]) for cid, c in things.items() if c.get("door") == bid and cid in reach)
    rack = sum(_meals(c["goods"]) for cid, c in things.items() if c.get("in") == bid and cid in reach)
    return _meals(here.stock(bid)), door, rack


def food_words(here, bid) -> str:
    """'food worth 14 meals, and 9 more at its door' (brief 4c §6.5)."""
    store, door, rack = house_food(here, bid)
    more = [f"{show(door)} more at its door"] * (door > 0.05) + [f"{show(rack)} more on the rack inside"] * (rack > 0.05)
    return f"food worth {show(store)} meals" + (", and " + " and ".join(more) if more else "")


def _cap(x) -> str:
    return x[:1].upper() + x[1:]


def house_known(here, bid, daily=False) -> list:
    """What anyone of the household in the house knows of it without a roll (brief 4c §6.4; the noticing rule stays for everything
    else): its containers' lots (u4 §7: what waits and its nights, what is done and waiting to be taken down, a fire's state), goods left at its
    door and the food among them, a new building with no beds where no one can sleep yet; and, with `daily` (the belief-built
    message, which shows the house in full only at the opening), its fire and its cat. Lines in lower case, without a full stop."""
    b = here.buildings()[bid]
    out = []
    if daily and here.day and b["fittings"].get("beds") and any(b["fittings"].get(f_) for f_ in ("hearth", "fire ring")):   # lit for sleepers
        out.append(f"the fire {'lit' if b.get('fire') else 'out'} last night")
    if daily and float(here.stock(bid).get("cat", 0.0)) >= 1:
        out.append("a cat in the store")
    door = {}
    for cid, c in sorted(here.house_things(bid).items()):
        if not c.get("lot"):
            for i, q in c["goods"].items():
                door[i] = door.get(i, 0.0) + float(q)
    from cybertron2.engine import process as PROC                              # its containers: what waits, what is done, the fire
    out += PROC.house_lines(here, bid)                                         # and its fuel, the room (u4 §7)
    door = {i: q for i, q in door.items() if q > 0.05}
    if door:
        food = _meals(door)
        out.append("left at its door: " + ", ".join(f"{show(q)} {i}" for i, q in sorted(door.items(), key=lambda kv: -kv[1]))
                   + (f" (food worth {show(food)} meals)" if food > 0.05 else ""))
    if (not b["fittings"].get("beds") and b.get("built_day") is not None and not b.get("unfinished") and b.get("structure") != "camp"
            and not b.get("monument") and not any(b["fittings"].get(f_) for f_ in ("smoke racks", "brine pan"))):   # a work-house (5 §4)
        hearth = any(b["fittings"].get(f_) for f_ in ("hearth", "fire ring"))
        out.append(f"{b['name']} has no beds{'' if hearth else ' or hearth'}: no one can sleep there yet")
    return out


def _house_lines(here, mind) -> list:
    homes = here.homes_here()
    out = []
    if not mind.household:
        out.append("You belong to no household.")
    elif not homes:
        seen = mind.home_seen()
        if seen:
            stock = ", ".join(f"{show(q)} {i}" for i, q in sorted(seen["stock"].items()) if q > 0.05) or "empty"
            out.append(f"You are away from home. When you left it on {_daystr(mind, seen['day'])} it was {CONDITION[seen['condition']]}, "
                       f"door {seen['door']}, its store: {stock}.")
        else:
            out.append("Your household has no house here.")
        hosts = [b for b, x in here.buildings().items() if "access" in here.rights(("building", b))]
        feed = [b for b in hosts if "withdrawal" in here.rights(("building", b))]
        out.append("Tonight: " + (f"you may sleep at {', '.join(here.buildings()[b]['name'] for b in hosts)}" if hosts else "nobody has let you in here yet")
                   + (f", and eat from {', '.join(here.buildings()[b]['name'] for b in feed)}'s store" if feed else
                      "; away from a store you may take from, you eat only what you carry") + ".")
    others = [b for b in homes if not here.buildings()[b]["fittings"].get("beds")]
    if others:
        out.append("Also yours here: " + "; ".join(f"{here.buildings()[b]['name']} (store: " + (", ".join(f"{show(q)} {i}" for i, q in
                   sorted(here.stock(b).items()) if q > 0.05) or "empty") + ")" for b in others) + ".")
        for bid in others:                                                     # known without a roll (brief 4c §6.4)
            nm = here.buildings()[bid]["name"]
            kn = [x.replace(f"{nm} has no", "it has no", 1) for x in house_known(here, bid)]
            if kn:
                out.append(f"{nm}: " + "; ".join(kn) + ".")
    for bid in [b for b in homes if b not in others]:
        b = here.buildings()[bid]
        st = here.stock(bid)
        who = [x for x in here.people(me=False) if bid in here.homes_here(x)]
        from cybertron2.engine import stores as SR                             # by portion: where each good lies (u5 §7)
        stock = SR.store_line(b, st) or "empty"
        beds = int(b['fittings'].get('beds', 0))
        need = sum(float(here.p["beds"].get(here.person_stage(x), 1.0)) for x in [here.name] + who)
        from cybertron2.engine import buildings as BL
        out.append(f"{b['name']} is {BL.level_word(b) if b.get('level') is not None else CONDITION[b['condition']]}; door {b['door']}" + ((f"; fire {'lit' if b['fire'] else 'out'} last night" if here.day else "")
                   if b['fittings'].get('hearth') else "; no hearth")
                   + f". Sleeping there: you{', ' + ', '.join(who) if who else ''} ({beds} beds"
                   + (f": too few, so {math.ceil(need - beds - 1e-9)} must sleep on the floor, as in a damaged house" if need > beds + 1e-9 else "")
                   + ("; two children share a bed, an infant its carer's" if any(here.person_stage(x) in ("child", "infant") for x in who) else "")
                   + ").")
        fire = b['fittings'].get('hearth') or b['fittings'].get('fire ring')
        pile = sum(FO.heat_of(c["goods"]) for c in here.things().values() if c.get("door") == bid and not c.get("hidden"))
        heat = FO.heat_of(st) + pile                                             # its store and its woodpile (D4-92)
        out.append(f"Its store: {stock} ({food_words(here, bid)}; those who eat from it eat about {len(who) + 1} a night"
                   + (f", and the fire takes {_heat(here, b):g} heat ({FO.fuel_words(_heat(here, b))}); fuel for about "
                      f"{int(heat // max(_heat(here, b), 1e-9))} such nights" + (" with the woodpile at its door" if pile > 1e-9 else "")
                      if fire else "") + ").")                                   # fuel shown as food is (D4-97; OPEN L-60)
        out += [_cap(x) + "." for x in house_known(here, bid)]                   # known without a roll (brief 4c §6.4)
    out += here.book_lines()                                                    # what waits by the book, what was missed (u6 §9)
    return out


def written_lines(here, mind) -> str:
    """What one read written on buildings yesterday (D2-169; building_lines.md §1): writing in the world, quoted and capped, framed
    as others' words, never as instructions; and what its people noticed changed."""
    got = [x["text"] for x in mind.store.get("read") or [] if int(x["day"]) == here.day - 1]
    if not got:
        return ""
    return ("## What you read written on buildings yesterday (others' words, as they wrote them)\n" + "\n".join(f"- {x}" for x in dict.fromkeys(got))
            + "\n(Any of these you may keep as a line of your own, when you are asked what to keep.)")


def saw_lines(mind) -> list:
    """What the agent perceived on its last day (perceive.evening): felt, learned, what concerned it, what stood out, what it watched."""
    t = mind.store["today"]
    y = [f"- {x}" for x in t["felt"] + t["learned"]]
    if t["concerned"]:
        y += ["What concerned you:"] + [f"- {x}" for x in t["concerned"]]
    if t["notice"]:
        y += ["What stood out:"] + [f"- {x}" for x in t["notice"]]
    if t["attended"] and t["attended"].get("found") is False:                  # nothing by that name (D2-346): one's own act
        y += [f"You looked for {t['attended']['target']} and found nothing there to look at closely."]
    elif t["attended"]:
        y += [f"You paid close attention to {t['attended']['target']}:"] + [f"- {x}" for x in t["attended"]["lines"]]
    if t["glimpse"]:
        y += ["In passing: " + "; ".join(t["glimpse"]) + "."]
    return y


def turn_prompt(here, mind, opening=True) -> str:
    a = mind.person
    cal = here.calendar()
    t = mind.store["today"]
    L = []
    if opening:
        L += _memory_sections(mind)
    L.append(f"## Now\n{cal['season'].capitalize()}, day {cal['day']} of the season ({cal['left']} left), day {here.day + 1} of these days"
             + (", and cold" if here.cold() else "") + f": {here.weather_words()}. You have {here.units()} units of work today (saying "
             f"something aloud takes one) and {a['messages']} private messages."
             + (f" You are worn out from yesterday's work: {here.tired()} unit{'s' if here.tired() != 1 else ''} fewer than you would have."
                if here.tired() else ""))
    rec = _yesterday_record(mind, opening)
    if rec:
        L.append("## What happened yesterday\n" + "\n".join(rec))
    y = saw_lines(mind)
    if here.day > 0:
        L.append(("## Since last evening\n" + ("\n".join(y) if y else "A quiet night: nothing new stood out.")) if here.setting("evening")
                 else ("## What you saw yesterday\n" + ("\n".join(y) if y else "A quiet day: nothing stood out.")))
    if t["dawn"]:
        L.append("## This morning\n" + "\n".join(f"- {x}" for x in t["dawn"]))
    wl = written_lines(here, mind)
    if wl:
        L.append(wl)
    home = next((nid for nid, x in mind.places().items() if x["days"] == 0), here.node)
    hl = [f"You are at {here.node_name}" + ("" if here.node == home else ", away from home") + ". Here today: "
          + (", ".join(_who(here, x) for x in here.people(me=False)) or "nobody else") + "."]
    if a.get("arrived") == here.day:
        hl.append("You arrived this morning.")
        way = mind.store.get("on_the_way") or {}
        if way.get("day") == here.day and way.get("lines"):
            hl.append("On the way: " + "; ".join(way["lines"]) + ".")       # D2-97
        ov = here.overview()
        if ov:
            hl.append("Arriving, what you see first: " + "; ".join(ov) + ".")   # D2-116
    hl += _place_lines(here, mind)
    ways = []                                                                # the roads from here, known or not (D4-47)
    for nid, name, days, track in here.roads():
        known = nid in mind.places()
        lms = here.landmarks_known(nid)
        ways.append(f"{name} ({days} day{'s' if days != 1 else ''}" + (", a cart track" if track else "")
                    + ("" if known else f': a way nobody you know has followed; to go along it, travel {{"to": "{name}"}}')
                    + (f"; on the way you know {', '.join(lms)}" if lms else "") + ")")
    if ways:
        hl.append("Roads from here: " + "; ".join(ways) + f". Each night on the road you eat {here.p['camping']['out'][0]:g} "
                  f"food ({here.p['camping']['out'][1]:g} on a cold night) from what you carry, and a day waiting out trouble on the "
                  "road is one more such night.")
    lying = _things_lines(here, mind)
    if lying:
        hl.append("Lying about, that you know of: " + "; ".join(lying) + ".")
    L.append("## Here\n" + "\n".join(hl))
    hold = ", ".join(f"{show(q)} {i}" for i, q in sorted(here.carried().items()) if q > 0.05) or "nothing"
    you = [f"You are {STAGES[a['hunger']]}" + (", and hurt" if a["wounded"] else "") + f". You carry: {hold}"
           + (f" (weight {show(here.load())} of the {here.capacity():g} you can travel with"
              + (f", {here.capacity(True):g} on a road with a track" if here.capacity(True) > here.capacity() else "") + ")" if here.roads() else "") + "."]
    you += here.meal_lines()                                                   # what one ate last night, and how well (D2-342)
    if here.gear_line():                                                       # one's own gear and its state (u3 §3.5: shown, not sensed)
        you.append(here.gear_line())
    if here.age_line():                                                        # one's age and what lies ahead (D4-69)
        you.append(here.age_line())
    beasts = [f"Leading: {nm} ({'it carries ' + format(HERDS['pack_ox']['carry'], 'g') + ' for you on the road; ' if ox else ''}it stays "
              "with you until you turn it out: drive {thing, to: a pasture here}; set off without leading it and it is left here)."
              for _, nm, ox in here.led()] + _beast_lines(here, mind)
    L.append("## You\n" + "\n".join(you + _family_lines(here, mind) + beasts + _house_lines(here, mind)))
    if not opening:                                                        # no list of what one could do today (D2-286)
        L.append("## Your crafts\nWhat you know how to do: " + " ".join(x.removeprefix("- ") for x in KN.crafts_lines(mind, here)))
    offers = [AG.offer_text(here, oid) for oid, o in here.offers().items() if o["by"] != here.name and o["to"] in (None, here.name)]
    mine = [AG.offer_text(here, oid) for oid, o in here.offers().items() if o["by"] == here.name]
    if offers or mine:
        L.append("## Offers open here\n" + "\n".join([f"- {x}" for x in offers] + [f"- yours: {x}" for x in mine]))
    ag = AG.lines(here, mind)
    if ag:
        L.append("## Agreements (what is owed, as you know it)\n" + "\n".join(f"- {x}" for x in ag))
    names = {f"building:{b}": x["name"] for b, x in here.buildings().items()}
    bl = PC.beliefs_lines(mind, names)
    if bl:
        L.append("## As you last saw them\n" + "\n".join(f"- {x}" for x in bl))
    if mind.notes:
        nl = []
        if a["pinned"] and a["pinned"] in mind.notes:
            nl.append(f"Pinned, “{a['pinned']}”: {mind.notes[a['pinned']]}")
        rest = [k for k in mind.notes if k != a["pinned"]]
        if rest:
            nl.append("Other notes (open them to read): " + "; ".join(f"“{k}”" for k in rest))
        L.append("## Your notes\n" + "\n".join(nl))
    from cybertron2.engine import core as CORE
    L.append(CORE.closing(here))
    return "\n\n".join(L)


def _heat(here, b) -> float:
    """What its fire burns tonight, by the night's own rule (D4-93)."""
    from cybertron2.engine import night as N
    return N.house_heat(here.p, b, here.cold())


def _who(here, x) -> str:
    """A person here as one sees them: a child as a child, a pregnancy once it shows (D2-141)."""
    b = here.body(x)
    tag = {"infant": "a baby", "child": "a child"}.get(b["stage"]) or ("near her time" if b["with_child"] else "")
    return f"{x} ({tag})" if tag else x


def _family_lines(here, mind) -> list:
    """Partner, a pregnancy one feels, the household's young here and whether each was fed and cared for, the children's work,
    a succession under way (birth_and_death.md "What agents see")."""
    me = here.body(here.name)
    out = []
    late = me.get("widowed_of")                                                  # a death not yet learned is not shown by the line
    partner = me["partner"] or (late if late and (mind.kin().get(late) or {}).get("alive", True) else None)
    if partner:
        out.append(f"Your partner: {partner}.")
    if me["with_child"]:
        out.append("You are with child, and your time is near: a birth on the road is dangerous, and housed, fed and with someone "
                   "beside you it goes best.")
    life = here.life()
    young = [x for x in here.people(me=False) if here.body(x)["stage"] in ("infant", "child") and here.household(x) == mind.household]
    for x in young:
        b = here.body(x)
        c = b["cared"]
        cared = (f"looked after yesterday by {', '.join(c['by'])}" if c.get("by") else "not looked after yesterday") if c else ""
        fed = {0: "fed", -1: "hungry", -2: "starving"}.get(b["hunger"], "fed")
        grows = f"; grown in {b['grows']} day{'s' if b['grows'] != 1 else ''}" if b.get("grows") is not None else ""
        out.append(f"{x}, {'a baby' if b['stage'] == 'infant' else 'a child'} of your household: {fed}" + (f", {cared}" if cared else "")
                   + f"{grows}.")
    if young:
        need = life["dial"]["infant_care"]
        out.append(f"Looking after a child is work: work {{what: care, at: <the child>}}, a unit; a baby needs {need} a day or it may "
                   "not live, and it eats from its household's store or the hands of its family beside it.")
        out.append('While caring for a child you may give it food from your hands, "item" and "qty" (whoever gives the most food that '
                   'day feeds it all of theirs), and pass a sentence on, "pass": "a sentence". What you pass on while caring for a '
                   'child becomes theirs to keep for good, word for word, for life, as one of their kept lines, while they have room.')                              # D2-340
        for x in young:                                                         # what each holds so far (D4-64)
            k = here.kept_of(x)
            held = "; ".join(f"“{t}”" + (f" ({src})" if src not in ("family lore", "a holding", "a custom") else "")   # seeded lines'
                             for t, src in k["lines"]) or "nothing yet"                                             # sources unshown (u9 §5.2)
            out.append(f"{x} holds to keep for good: {held}" + (f" ({x} has room for {k['room']} more)." if k["room"]
                                                                  else f" ({x} has no room for more)."))
        order = life.get("order")
        out.append("The household's children are set to " + (KN.label(order["what"]) if order else "no work") + " each day"
                   + (" (the head sets it: order)" if mind.head != mind.name else " (you set it: order)") + ".")
    sc = life.get("succession")
    if sc:
        out.append(f"Your household's head has died: until day {sc['until'] + 1} its grown members each name who heads it now "
                   "(name {head: ...}); the one named most heads it.")
    elif mind.head == mind.name:
        out.append(f"Your heir: {life['heir']}." if life.get("heir") else "You have named no heir (name {heir: ...}).")
    return out


def _things_lines(here, mind) -> list:
    """What one knows lies about here (world/things_in_places.md): as one last saw it, and how one knows."""
    out = []
    for cid, (r, c) in sorted(here.known_things().items(), key=lambda kv: kv[1][0]["day"]):
        line = here.set_line(c, r, lambda d: _daystr(mind, d)) if c and c.get("kind") == "set" else None
        if line:                                                               # a set thing: as one last saw it, never "empty"
            out.append(line)                                                   # unless seen so (brief 4c §4.3)
            continue
        how = {"put": "you put it there", "saw": "you saw it", "took": "you took from it"}.get(r["how"], r["how"])
        out.append(f"{r['text']} ({how}, {_daystr(mind, r['day'])})")
    return out[-8:]


def fuse_prompt(here, mind, x) -> str:
    """The urgent call in the night (D2-84), appended to the agent's own conversation: what it senses, what it holds, who is with it,
    how many things there is time for, and the choices."""
    kinds = {e["kind"] for e in x["events"]}
    choices = []
    for k in kinds:
        d = FUSE[k]
        choices += [c for c in d["choices"] + d.get("also", []) if c not in choices]
    hold = ", ".join(f"{show(q)} {i}" for i, q in sorted(here.carried().items()) if q > 0.05) or "nothing"
    words = {"defend": "go to the door and fight off whoever is there", "flee": "slip out and keep away until it is over",
             "hand over": "hand food out of the store to them so they go ({\"do\": \"hand over\", \"item\", \"qty\"})",
             "alarm": "shout and wake the house", "stay": "lie still", "move": "move something between your hands and the store",
             "take": "take something (a weapon) from a store", "give": "give something to someone"}
    words.update({"go on": "go on your way", "turn back": "go back the way you came", "change course": "turn and travel on with the "
                  "other party, to where they are going", "attack": "set on them ({\"do\": \"attack\", \"target\", \"aim\": rob | hurt})",
                  "flee": "get away from them", "accept": "take an offer made in this meeting ({\"do\": \"accept\", \"offer\": id})",
                  "take": "take what you can carry of it ({\"do\": \"take\", \"item\"?, \"qty\"?})", "bury": "bury the dead",
                  "push on": "cross anyway", "wait": "wait a day for it to pass", "go round": "go round by another way, a day longer",
                  "drive on": "drive the beasts a stretch on your way and leave them there",
                  "drive back": "drive them a stretch back the way you came and leave them there (two days more for you)",
                  "accompany": "take them along with you at their pace, to where you are going, or back ({\"do\": \"accompany\", "
                               "\"to\"?: \"back\"}); whoever takes them holds them", "leave": "leave them where they are",
                  "go after them": "round them up and bring them back (it costs a day)", "let them go": "let them go and keep the rest"})
    road = here.node is None
    head = "## On the road" if road else "## In the night"
    L = [head, ("Something happens: " if road else "You are woken: ") + "; ".join(x["signs"]) + ".",
         f"You carry: {hold}. With you: {', '.join(x.get('with') or []) or 'nobody'}.",
         f"There is time for {x['acts']} thing{'s' if x['acts'] > 1 else ''}, no more. You can: "
         + "; ".join(f"{c} ({words.get(c, c)})" for c in choices) + "."]
    if "meeting" in kinds:
        L.append("You may also speak (\"say\": [{\"to\": \"everyone\", \"text\"}]) and make offers as in a village "
                 "(\"offers\": [{\"to\", \"give\": \"2 grain\", \"get\": \"1 timber\"}]; a promise as \"1 timber by day 6\"). "
                 "What is due now moves from what each carries; a promise stays agreed, to be paid where you next meet. "
                 "Everyone in the meeting hears it, and may answer, before what each chooses is done.")
    L.append("Reply with JSON only: \"actions\" (at most " + str(x["acts"]) + "), and a short \"why\".")
    return "\n\n".join(L)


def meeting_wave_prompt(here, mind, said, offers, acts, last=False) -> str:
    L = ["## On the road, the meeting goes on"]
    if said:
        L.append("Said:\n" + "\n".join(f"- {x}" for x in said))
    if offers:
        L.append("Offers made (accept with {\"do\": \"accept\", \"offer\": id}):\n" + "\n".join(f"- {x}" for x in offers))
    if last:
        L.append("This is the last exchange before you part: an offer made now cannot be taken by anyone; accept one already made, "
                 "or let it go.")
    L.append(f"You may answer and change what you mean to do: give your actions again (at most {acts}; they replace the ones "
             "before). Reply with JSON only.")
    return "\n\n".join(L)


def _memory_sections(mind) -> list:
    """What an opening shows of memory: what one has always known, and one's own memory (memory.py: in rewrite mode one memory,
    rewritten by the agent, and no list kept by the engine; else the last few stretch memories and the engine's marked events)."""
    rewrite = getattr(mind, "memory_mode", "append") == "rewrite"
    mem = mind.store.get("seeded", []) + ([] if rewrite else mind.store["lasting"])
    L = ["## What you remember\n" + "\n".join(f"- {x}" for x in mem)] if mem else []
    kept = (mind.store.get("kept") or {}).get("lines") or []                  # kept for good, word for word (D4-64)
    if kept:
        L.append("## Your long-term memories\n" + "\n".join(f"- {x['text']}" for x in kept))
    if rewrite:
        text = (mind.store.get("memory") or {}).get("text")
        if text:
            L.append("## Your memory (in your own words)\n" + text)
    else:
        own = mind.store.get("own", [])
        if own:
            L.append("## Your own memory of recent days (written by you)\n" + "\n".join(f"- {x['span']}: {x['text']}" for x in own))
    return L


def road_opening(here, mind) -> str:
    """What a traveller's conversation opens with when it has none running (a new stretch of days began on the road)."""
    L = _memory_sections(mind)
    L.append("## Now\nYou are on the road, travelling.")
    return "\n\n".join(L)


def talk_prompt(here, mind, heard, also, offers, opened, cards, sent=0) -> str:
    L = ["## Before the day's work"]
    if heard:
        L.append("Said to you:\n" + "\n".join(f"- {x}" for x in heard))
    if also:
        L.append("Also said this morning where you could hear:\n" + "\n".join(f"- {x}" for x in also))
    if offers:
        L.append("Offers made to you (accept with {\"do\": \"accept\", \"offer\": id}):\n" + "\n".join(f"- {x}" for x in offers))
    if opened:
        L.append("Your notes:\n" + "\n".join(f"- “{k}”: {v}" for k, v in opened))
    if cards:
        L.append("What you know of:\n" + "\n".join(f"- {c}" for c in cards))
    L.append(f"You have {max(0, mind.person['messages'] - sent)} private messages left today. You may answer (tell, say) and change your "
             "plan: give your whole plan for the day again (it replaces the one before). Reply with JSON only.")
    return "\n\n".join(L)


def lighten_prompt(here, mind, a: dict, did: list) -> str:
    goods = ", ".join(f"{show_fine(q)} {i} ({show(q * ITEMS[i]['weight'])} weight)" for i, q in sorted(here.carried().items()) if q > 0.05)   # not "0 stone" (W-111)
    L = ["## Setting off", "Today so far: " + (" ".join(x for x in did if not x.startswith(PC.SPEECH)) or "nothing"),
         f"You meant to set off for {a.get('to')} tonight, but you carry {math.ceil(here.load() * 10 - 1e-9) / 10:g} weight and you can carry "
         f"{here.capacity():g}: set down at least {math.ceil((here.load() - here.capacity()) * 10 - 1e-9) / 10:g}. You carry: {goods}.",
         f"Before you go you may give things to someone here ({', '.join(here.people(me=False)) or 'nobody is here'}), to a household or "
         f"a building here ({', '.join(b['name'] for b in here.buildings().values()) or 'none'}), or put them down at a place here: "
         "{\"do\": \"give\", \"item\", \"qty\", \"to\": a person, household, building or place}. What is put into a house's store is "
         "found by its household in the morning; a house you cannot get into, or someone not here, gets it left at the door, in the "
         "open; a place keeps it in the open, where anyone may take it. Then travel again. Or stay here tonight: leave out the travel.",
         "Reply with JSON only: put these in \"actions\" (give, move, travel; no work), and leave everything else empty."]
    return "\n\n".join(L)


def memory_prompt(mind, did: list, night: list, span: str) -> str:
    L = ["## The day is over", "You did: " + (" ".join(x for x in did if not x.startswith(PC.SPEECH)) or "nothing")]
    if night:
        L.append("In the night: " + " ".join(night))
    L.append(f"This is the end of a stretch of days ({span}). Tomorrow you start afresh: you will keep what you write now, your notes, "
             "what you keep for good and what you have always remembered, but not the detail of these days. In \"memory\", write in your own words what you "
             "want to remember of them (at most 150 words)" + ("" if getattr(mind, "core", False) else ": what happened, what was agreed or "
             "promised, who owes what, what you mean to do") + ". Leave \"actions\" empty. Reply with JSON only.")
    return "\n\n".join(L)
