"""Things at a spot (world/things_in_places.md; D2-85, D2-87, D2-93, D2-96, D2-111) and the one rule for noticing them
(information/noticing.md; D2-85, D2-91, D2-102).

A thing at a spot is a container with a place: goods put down or hidden (`pile`), a body and what it carried (`remains`); the roads
package adds traces and things on a stretch. Every kind is read the same way: its own conspicuousness (by what it is and how it is
hidden), the place's visibility that day (environment.py), where the observer was and what it did, its attention, its eye for the
land, and (later) fresh traces. A new kind of thing is a kind name, a conspicuousness and its signs.
"""
from __future__ import annotations

import math

from cybertron2.engine import environment as EV, knowledge as KN
from cybertron2.engine.data import COVERS, ITEMS, NOTICING, TECHNIQUES, THINGS

KINDS = ("pile", "remains", "carcass", "set")                       # a set snare or trap (brief 2 §4, D2-207)


# ---------------------------------------------------------------------- where things are
def spot_of(w, name):
    """The parcel a person is at: where it last worked today, else its house's ground here, else the node's built ground."""
    a = w.s["people"][name]
    node = a["at"]
    if node is None:
        return None
    for key in reversed((w.s.get("today") or {}).get("worked", {}).get(name, [])):
        if key in w.s["parcels"]:
            return key
        if key in w.s["buildings"]:
            return w.s["buildings"][key]["parcel"]
    homes = [b for b in w.homes(name) if w.s["buildings"][b]["node"] == node]
    if homes:
        return w.s["buildings"][homes[0]]["parcel"]
    built = [pid for pid, p in w.s["parcels"].items() if p["node"] == node and p["cover"] == "built"]
    return built[0] if built else next((pid for pid, p in w.s["parcels"].items() if p["node"] == node), None)


def house_at_death(w, name, spot):
    """The house one died in, if one died at home or abed (no work yet today): its household finds the body there."""
    a = w.s["people"][name]
    if a["at"] is None or (w.s.get("today") or {}).get("worked", {}).get(name):
        return None
    homes = [b for b in w.homes(name) if w.s["buildings"][b]["node"] == a["at"] and w.s["buildings"][b]["parcel"] == spot]
    return homes[0] if homes else None


def at_node(w, node) -> dict:
    """Things lying at a node: piles with goods, bodies (buried or not), remains with goods."""
    out = {}
    for cid, c in w.s["containers"].items():
        if c["kind"] in KINDS and c.get("node") == node and (c.get("body") or any(q > 1e-9 for q in c["goods"].values())
                                                             or (c.get("beast") and w.d - int(c.get("died", w.d)) <= 3 * int(THINGS["carcass_bones_after"]))
                                                             or set_about(w, c)):
            out[cid] = c
    return out


def parcel_name(w, c) -> str:
    if c.get("in") in w.s["buildings"]:
        return w.s["buildings"][c["in"]]["name"]
    pid = c.get("parcel")
    if pid in w.s["parcels"]:
        return w.s["parcels"][pid]["name"]
    return w.s["nodes"][c["node"]]["name"] if c.get("node") in w.s["nodes"] else "the side of the road"


def band_words(q: float) -> str:
    """How much of a good a close look judges there is: the band of THINGS["bands"] it falls in ("perhaps 80 to 120")."""
    b = [float(v) for v in THINGS["bands"]]
    if q < b[0]:
        return "a little"
    for lo, hi in zip(b, b[1:]):
        if q < hi:
            return f"perhaps {lo:g} to {hi:g}"
    return f"more than {b[-1]:g}"


def count_words(q: float) -> str:
    """A count by one who looks it over (attending): to about 1 under 20, else to about 5."""
    if q < 1:
        return "less than 1"
    n = round(q) if q < 20 else 5 * round(q / 5)
    return f"about {n:g}"


def goods_est(goods: dict, how=band_words) -> str:
    """'grain (perhaps 80 to 120) and straw (perhaps 5 to 8)': each good, the largest first, with how much one judges."""
    items = [(i, q) for i, q in sorted(goods.items(), key=lambda kv: -kv[1]) if q > 1e-9]
    return " and ".join(f"{i} ({how(q)})" for i, q in items[:3])


def goods_count(goods: dict) -> str:
    """'about 95 grain and about 10 straw'."""
    items = [(i, q) for i, q in sorted(goods.items(), key=lambda kv: -kv[1]) if q > 1e-9]
    return " and ".join(f"{count_words(q)} {i}" for i, q in items[:3])


def goods_words(goods: dict) -> str:
    items = [i for i, q in sorted(goods.items(), key=lambda kv: -kv[1]) if q > 1e-9]
    return " and ".join(items[:3]) if items else ""


# ---------------------------------------------------------------------- what a thing is like
def body_state(w, c) -> str:
    """'' if not a body or buried; else 'fresh', 'days' (dead some days) or 'bones' (D2-96)."""
    if not c.get("body") or c.get("buried") is not None:
        return ""
    age = w.d - int(c.get("died", w.d))
    if age < 1:
        return "fresh"
    return "days" if age <= int(THINGS["body_days"]) else "bones"


def rotting(w, c) -> bool:
    """A body unburied some days, or rotting food lying out (D2-96: signs only, no health effect yet)."""
    if c.get("buried") is not None:
        return False
    if c.get("body") and w.d - int(c.get("died", w.d)) >= int(THINGS["rot_after"]) and body_state(w, c) != "bones":
        return True
    return any(ITEMS.get(i, {}).get("rot") and q > 0.2 for i, q in c["goods"].items())


def own(w, c) -> float:
    """A thing's own conspicuousness (information/noticing.md), times how it is hidden (taught, or tried untaught)."""
    x = 0.0
    if c.get("kind") == "set":                                              # a set snare or trap: hard to see, the less once sprung;
        S = THINGS["set"]                                                   # a fresh catch shows itself, the birds at it more (4c §4.2)
        x = float(S["sprung" if (c.get("set") or {}).get("sprung") is not None else "own"])
        st = set_state(w, c)
        if st["fresh"] or st["birds"]:
            x = max(x, float(S["caught"]))
        if st["birds"]:
            x = min(1.0, x * float(S["birds"]))
    if c.get("beast") and c.get("buried") is None and c.get("burnt") is None:   # a dead beast (D4-52), birds over it more (brief 3)
        x = float(THINGS["carcass_bones" if carcass_bones(w, c) else "carcass"])
        if c.get("birds") is not None and w.d - int(c["birds"]) <= 1:
            x = min(1.0, x * 1.5)
    if c.get("body") and c.get("buried") is None:
        built = w.s["parcels"].get(c.get("parcel"), {}).get("cover") == "built"
        x = float(THINGS["body_built"] if built else THINGS["body"])
    qty = sum(q * max(1, ITEMS.get(i, {}).get("weight", 1)) for i, q in c["goods"].items() if q > 1e-9)
    if qty > 1e-9:                                                            # by its bulk (heap-sizes proposal); buried, the
        bulk = 1.0 - math.exp(-qty / float(THINGS["heap_k"]))                   # turned earth shows no more for more under it
        x = max(x, min(bulk, float(THINGS["pack"])) if c.get("hidden") == "buried" else bulk)
    how = c.get("hidden")
    if how:
        taught, untaught = THINGS["hidden"][how]
        x *= float(untaught if c.get("untaught") else taught)
    return x


def describe(w, c) -> str:
    """The thing as one who notices it sees it (its signs, D4-48), with its tag (D4-68)."""
    t = _describe(w, c)
    return f"{t} ({c['tag']})" if c.get("tag") else t


def _describe(w, c) -> str:
    where = parcel_name(w, c)
    g = goods_words(c["goods"])
    if c.get("beast"):
        return f"a dead {c['beast']} lies at {where}" + (": past eating" if not carcass_fresh(w, c) else "")
    if c.get("kind") == "set":                                              # never "empty": only a look says so (4c §4.3)
        what = "the weir's traps" if is_weir(c) else SET_WHAT.get((c.get("set") or {}).get("method"), "a line of snares set")
        cw = catch_words(w, c) or g
        if (c.get("set") or {}).get("sprung") is not None:
            return f"{what} at {where}, spent" + (f", with {cw} in them" if cw else "")
        return f"{what} at {where}" + (f", with {cw} caught in them" if cw else "")
    if c.get("lot") and not c.get("hidden"):                                   # a lot in a container (u4; brief 4c §6.2)
        lt = c["lot"]
        if lt["process"] == "retting":
            return f"flax {'laid in the water' if lt.get('ground') == 'water' else 'spread on the grass'} to ret at {where}" + (f": {g}" if g else "")
        if lt["process"] in ("keeping smoke", "hard cure"):
            return f"{g or 'nothing'} hanging on the smoke racks in {where}"
        return (f"a rack of {g or 'nothing'} hanging in the smoke of the hearth in {where}" if c.get("in") else
                f"a rack of {g or 'nothing'} drying by the fire at {where}")
    if c.get("hidden") == "buried" and not c.get("body"):
        return f"a patch of turned earth at {where}, as if something were buried there"
    if c.get("hidden") == "under brush":
        return f"something hidden under brush at {where}" + (f": {g}" if g else "")
    st = body_state(w, c)
    if c.get("body") and c.get("buried") is not None:
        return f"a grave at {where}: {c['of']} lies buried there" + (" under a cairn" if c.get("cairn") else "")
    if c.get("body") and grave_done(c) > 0:                                # a grave begun beside the body (D4-99)
        return (f"the body of {c['of']} lies at {where}, beside a grave {grave_words(grave_done(c))}"
                + (f", with {g} by it" if g else ""))
    if st == "fresh":
        return f"the body of {c['of']} lies at {where}" + (f", with {g} beside it" if g else "")
    if st == "days":
        return f"the body of {c['of']}, dead some days, lies at {where}" + (f", with {g} beside it" if g else "")
    if st == "bones":
        return f"bones lie at {where}: all that is left of {c['of']}"
    qty = sum(c["goods"].values())
    return (f"a heap of {g} lies at {where}" if qty >= float(THINGS["heap_min"]) else f"a pack lies at {where}, with {g} in it")


def carcass_size(c) -> str:
    """A carcass's size row (brief 3 §2): by the beast, a person's body medium."""
    return THINGS["carcass_size"].get("body" if c.get("body") else c.get("beast"), "medium")


def carcass_fresh(w, c) -> bool:
    """A dead beast is fit to eat for a day or two after it died, by its size (D4-52, brief 3 §2)."""
    days = int(THINGS["carcass_sizes"][carcass_size(c)]["fresh"]) if c.get("beast") else int(THINGS["carcass_fresh_days"])
    return w.d - int(c.get("died", w.d)) <= days and c["goods"].get("meat", 0.0) > 1e-9


FLESH = ("meat", "rotting meat", "offal")


def flesh(w, c) -> float:
    """What of a dead beast or a body is left for what comes to it (brief 3 §3): its meat, rotting meat and offal; a body's share
    of its `body_mass` not yet eaten or rotted (bodies have no goods)."""
    if c.get("body"):
        return float(THINGS["body_mass"]) * max(0.0, 1.0 - float(c.get("eaten", 0.0)))
    return sum(float(c["goods"].get(i, 0.0)) for i in FLESH)


def carcass_bones(w, c) -> bool:
    """Only bones left: a dead beast's flesh gone below `carcass_gone` of what it had (brief 3 §2); one that had none, by its age."""
    m0 = float(c.get("mass0") or 0.0)
    if c.get("beast") and m0 > 0:
        return flesh(w, c) < float(THINGS["carcass_gone"]) * m0 + 1e-9
    return w.d - int(c.get("died", w.d)) >= int(THINGS["carcass_bones_after"])


def open_dead(w, node) -> dict:
    """The dead lying open or shallow at a node, for what comes to them (brief 3 §3): carcasses and bodies with flesh left, not
    burnt, not deep in a grave or under a cairn. Each with its `depth`: open, or shallow (a grave dug at half, `method: shallow`)."""
    out = {}
    for cid, c in at_node(w, node).items():
        if not (c.get("beast") or c.get("body")) or c.get("burnt") is not None or c.get("cairn"):
            continue
        if c.get("buried") is not None and c.get("depth") != "shallow":
            continue
        if flesh(w, c) <= 1e-6 or not c.get("parcel"):
            continue
        out[cid] = c
    return out


def eat_flesh(w, cid, q, why) -> float:
    """What comes to the dead eats q of its flesh: off a beast's goods in proportion, off a body's share; returns what was eaten."""
    c = w.s["containers"][cid]
    place = where(w, c)
    have = flesh(w, c)
    q = min(float(q), have)
    if q <= 1e-9:
        return 0.0
    if c.get("body"):
        w.apply("set_thing", place, cid=cid, field="eaten", value=round(float(c.get("eaten", 0.0)) + q / float(THINGS["body_mass"]), 4))
        return q
    for item in FLESH:
        x = float(c["goods"].get(item, 0.0))
        if x > 1e-9:
            w.apply("destroy", place, src=cid, item=item, qty=round(q * x / have, 6), why=why)
    return q


def leave_carcass(w, place, beast, herd_name, holders, cause, role_meat, parcel=None, stretch=None, hidden=None, by=None) -> str:
    """A beast that died leaves its carcass where it fell (D4-52): meat by how it died (a share of slaughter's), its hide."""
    share = float(THINGS["carcass_meat"].get(cause, THINGS["carcass_meat"]["other"]))
    fields = {"beast": beast, "of": f"a {beast} of {herd_name}", "holders": list(holders), "cause": cause, "died": w.d}
    if stretch is not None:
        fields["stretch"] = stretch
    if hidden:
        fields["hidden"] = hidden
    if by:
        fields["by"] = by                                                    # the kind that killed it (wild.py)
    meat = round(float(role_meat.get("meat", 0.0)) * share, 2)
    offal = round(meat * float(THINGS["carcass_offal"]), 2)
    fields["mass0"] = round(meat + offal, 2)                                  # its first flesh, for when only bones are left (brief 3)
    cid = w.apply("new_thing", place, node=place, parcel=parcel, kind="carcass", **fields)
    for item, q in list(role_meat.items()) + [("offal", offal)]:
        q = meat if item == "meat" else q
        if q > 0:
            w.apply("create", place, dst=cid, item=item, qty=q, why=f"a dead {beast}")
    return cid


# ---------------------------------------------------------------------- set things: a catch found by going to it (brief 4c §4)
NUM = ("no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve")


def is_trap(c) -> bool:
    return (c.get("set") or {}).get("method") == "trap in water"


def is_weir(c) -> bool:
    """A weir's own traps (brief 5 §3.4): a set thing like any other, worked by the weir's crew."""
    return bool((c.get("set") or {}).get("weir"))


def owns_set(c, name, w=None) -> bool:
    """Whether a set thing is one's own (D2-305; u2 §2): one works the weir it belongs to; or it is one's household's, fixed at the
    setting (`household`: every living member's own; one who has left it owns it no more, its setter too); or, for a set with no
    household record, one set it, or one's household did (given the world `w`). Taking from it is no robbery."""
    if is_weir(c) and name in (c.get("crew") or []):
        return True
    if c.get("household") and w is not None:
        return w.household_of(name) == c["household"]
    if c.get("by") == name:
        return True
    if w is not None and c.get("by"):
        hh = w.household_of(name)
        return bool(hh) and w.household_of(c["by"]) == hh
    return False


SET_NOUN = {"trap in water": "wicker traps", "snare": "snares", "gill net": "gill net", "set line": "set line"}
SET_WHAT = {"trap in water": "wicker traps set in the water", "snare": "a line of snares set", "gill net": "a gill net set in the water",
            "set line": "a set line of hooks in the water"}


def trap_noun(c) -> str:
    return "weir's traps" if is_weir(c) else SET_NOUN.get((c.get("set") or {}).get("method"), "snares")


def set_about(w, c) -> bool:
    """A set thing still lying where it was set, to be looked over: live, or spent within `spent_days`."""
    sp = c.get("set") if c.get("kind") == "set" else None
    if not sp or sp.get("state") == "up":                                     # taken up: nothing lies there (u2 §3)
        return False
    return sp.get("sprung") is None or w.d - int(sp["sprung"]) <= int(THINGS["set"]["spent_days"])


def catch(w, c) -> list:
    """The beasts caught in a set thing and still in it ({kind, day}: the night it was caught), while it holds anything."""
    if c.get("kind") != "set" or not any(q > 1e-9 for q in c["goods"].values()):
        return []
    return list(c.get("catch") or [])


def set_state(w, c) -> dict:
    """What a set thing holds now: its catch, whether that is fresh (caught within `fresh_days` nights), whether the birds have
    come to it (a catch with flesh on it, `birds_after` days after its night), gone bad (flesh, none of it fresh), spent, and
    whether another emptied it lately (`robbed`, within `robbed_days`)."""
    S = THINGS["set"]
    cs = catch(w, c)
    newest = max((int(x["day"]) for x in cs), default=None)
    oldest = min((int(x["day"]) for x in cs), default=None)
    meat = float(c["goods"].get("meat", 0.0))
    flesh_q = sum(float(c["goods"].get(i, 0.0)) for i in FLESH)
    rb = c.get("robbed") or {}
    return {"catch": cs, "fresh": newest is not None and w.d - newest <= int(S["fresh_days"]),
            "birds": oldest is not None and flesh_q > 1e-9 and w.d - oldest >= int(S["birds_after"]),
            "bad": bool(cs) and flesh_q > 1e-9 and meat <= 1e-9, "spent": (c.get("set") or {}).get("sprung") is not None,
            "robbed": not cs and bool(rb) and w.d - int(rb.get("day", -99)) <= int(S["robbed_days"]),
            "robbed_wild": not cs and bool(c.get("robbed_by")) and w.d - int((c.get("robbed_by") or {}).get("day", -99)) <= int(S["robbed_days"]),
            "night": w.d > int((c.get("set") or {}).get("set_day", w.d))}


def _plural(kind) -> str:
    """A kind's plural from its own family words ('hares' for a brown hare); else the kind as it is (roe deer, wildfowl)."""
    from cybertron2.engine.data import RESOURCES
    fam = ((RESOURCES.get(kind) or {}).get("taken") or {}).get("family") or []
    last = kind.split()[-1]
    for f in fam:
        if f in (last + "s", last + "es"):
            return kind[: len(kind) - len(last)] + f
    return kind


def catch_words(w, c) -> str:
    """'a brown hare', 'two brown hares and a fox', 'three eels'."""
    n = {}
    for x in catch(w, c):
        n[x["kind"]] = n.get(x["kind"], 0) + int(x.get("n", 1))
    bits = [(("an " if k[0] in "aeiou" else "a ") + k) if q == 1 else f"{NUM[q] if q < len(NUM) else 'a dozen or more'} {_plural(k)}"
            for k, q in sorted(n.items(), key=lambda kv: (-kv[1], kv[0]))]
    return " and ".join(bits)


def look_text(w, c, whose="your") -> str:
    """The look one who knows a set thing gives it on its parcel (brief 4c §4.1): what it holds now, in world words."""
    st = set_state(w, c)
    where = parcel_name(w, c)
    noun = trap_noun(c)
    if st["catch"]:
        cw = catch_words(w, c)
        one = len(st["catch"]) == 1
        t = (f"{cw} in {whose} {noun} at {where}" if is_trap(c)
             else f"{cw} {'hangs' if one else 'hang'} in {whose} {noun} at {where}")
        return t + (", gone bad and stinking" if st["bad"] else "") + (": they will catch no more" if st["spent"] else "")
    if st["robbed_wild"] and is_trap(c) and not st["robbed"]:                    # an otter at them (brief 5 §4; signs pass)
        return (f"{whose} wicker traps at {where} torn at the neck, scales and a fish head on the withies: something has had what was "
                "in them")
    if st["robbed"]:
        return (f"{whose} wicker traps at {where} have been lifted and emptied by someone, and put back crooked" if is_trap(c)
                else f"{whose} snares at {where} have been emptied by someone: a noose pulled open, the grass trodden round it")
    if st["spent"] and (c.get("set") or {}).get("wrecked") and is_trap(c):    # a spate's (D2-211; signs pass)
        return f"{whose} wicker traps at {where} smashed against the bank in the spate: they will catch no more"
    if st["spent"]:
        return (f"{whose} wicker traps at {where} are fouled and broken, with nothing in them: they will catch no more" if is_trap(c)
                else f"{whose} snares at {where} are sprung or broken, with nothing in them: they will catch no more")
    return f"nothing caught in {whose} {noun} at {where}"


def seen_words(w, c) -> str:
    """What one saw in a set thing, for the remembered line (brief 4c §4.3): 'with a brown hare caught in them', 'nothing caught in
    them'."""
    st = set_state(w, c)
    cw = catch_words(w, c)
    return ("spent, " if st["spent"] else "") + (f"with {cw} caught in them" if cw else "nothing caught in them")


def set_line(w, name, c, r, daystr) -> str:
    """The remembered line of a set thing (brief 4c §4.3), never "empty" unless seen so: 'a line of snares you set at the Ham
    (winter day 4)'; seen again, as it was then: '..., with a brown hare caught in them (as you saw it on winter day 6)'."""
    where = parcel_name(w, c)
    mine = owns_set(c, name, w)
    tag = c.get("tag")
    where = f"{where} ({tag})" if tag and on_tags(w) else where              # one's own sets with their tags (u2 §6 fault 8)
    sp = c.get("set") or {}
    if sp.get("gear") is not None and not is_weir(c):                         # placed gear: its count and whose (u2 §3)
        from cybertron2.engine import gear as GE
        n = GE.fishing(c)
        noun = SET_NOUN.get(sp.get("method"), "snares")
        hh = c.get("household")
        by = c.get("by")
        if hh and by != name and mine:
            base = f"your household's {noun} at {where} ({n} set by {by})"
        elif mine:
            base = f"your {noun} at {where} ({n} {'standing' if n else 'left'})"
        else:
            base = f"{noun} set at {where}" + (f" ({by}'s)" if by else "")
        if sp.get("state") == "idle":
            base += ", frozen in"
    elif is_weir(c):
        base = f"the traps of the weir you work at {where}" if mine else f"the traps of the weir at {where}"
    elif is_trap(c):
        base = f"wicker traps you set in the water at {where}" if mine else f"wicker traps set in the water at {where}"
    else:
        base = f"a line of snares you set at {where}" if mine else f"a line of snares set at {where}"
    seen = r.get("set_seen")
    if seen:
        return f"{base}, {seen['words']} (as you saw it on {daystr(int(seen['day']))})"
    if mine:
        return f"{base} ({daystr(int((c.get('set') or {}).get('set_day', r['day'])))})"
    return None


def on_tags(w) -> bool:
    return bool((w.spec or {}).get("tags"))


def set_words(c) -> tuple:
    """The words a set thing is named by in an act ('the snares', 'my traps'), loosely."""
    if is_weir(c):
        return ("weir", "trap", "wicker", "eel", "salmon")
    m = (c.get("set") or {}).get("method")
    return {"trap in water": ("trap", "wicker", "eel"), "gill net": ("net",), "set line": ("set line", "line", "hooks")}.get(m, ("snare", "noose"))


# ---------------------------------------------------------------------- the eye for the land (D4-50, D2-91)
def eye_level(w, name) -> str:
    """none, ordinary or keen: drawn once, raised a step by enough roaming work (hunting, foraging) and finds."""
    u = w.rng("eye", name).random()
    blind, keen = float(w.p["land_blind"]), float(NOTICING["eye_keen"])
    base = 0 if u < blind else (2 if u > 1 - keen else 1)
    pr = NOTICING["eye_practice"]
    know = w.s["know"].get(name, {})
    practice = sum(KN.practice_of_skill(t, float(know[t].get("skill", KN.curve(t)[0]))) for t in pr["techs"] if t in know)
    practice += float(pr["find"]) * len((w.s["mind"].get(name) or {}).get("found", []))
    base += sum(1 for s in pr["steps"] if practice >= float(s))
    return ("none", "ordinary", "keen")[min(2, base)]


def eye(w, name, on="things") -> float:
    return float(NOTICING["eye" if on == "things" else "eye_bare"][eye_level(w, name)])


# ---------------------------------------------------------------------- the noticing rule (D2-85, D2-102, D4-53, D4-75)
def night_spot(w, name):
    """Where one is in the night (D4-75): the parcel of the house one sleeps in, else where one was."""
    from cybertron2.engine.night import sleeping_places
    bid = sleeping_places(w, w.s.get("today") or {}).get(name)
    return w.s["buildings"][bid]["parcel"] if bid in w.s["buildings"] else spot_of(w, name)


def steps(w, name, parcel, night=False):
    """Steps in the parcel graph from where one was today (the parcels one worked, crossed, or one's spot; in the night, where one
    sleeps) to `parcel` (D4-75); None if it is not at one's node."""
    from cybertron2.engine import layout as LY
    a = w.s["people"][name]
    par = w.s["parcels"].get(parcel)
    if par is None or a["at"] is None or par["node"] != a["at"]:
        return None
    start = {night_spot(w, name)} if night else set(LY.worked_parcels(w, name)) | set(LY.passed(w, name)) | {spot_of(w, name)}
    seen, ring, d = {parcel}, [parcel], 0
    while ring:
        if start & set(ring):
            return d
        nxt = [y for x in ring for y in w.s["parcels"][x]["adj"] if y in w.s["parcels"] and y not in seen]
        seen |= set(nxt)
        ring, d = nxt, d + 1
    return None


def presence(w, name, parcel, own_x=1.0, sense="sight", within=None, attending=False, night=False) -> float:
    """Where the observer was and what it did there today (D2-85, D2-115); for sound and smell, how far it carries in steps of the
    parcel graph (D4-75); `within`: the furthest step the sign is read from; `attending`: one sought it out (at least "about");
    `night`: a sign in the night, read from where one sleeps."""
    pr = NOTICING["presence"]
    lim = NOTICING["within"].get(sense)
    lim = within if lim is None else (lim if within is None else min(lim, within))
    d = steps(w, name, parcel, night) if (night or lim is not None or sense in NOTICING["carry"]) else None
    if lim is not None and (d is None or d > lim):
        return 0.0
    if night:
        best = 0.0 if d is None else float(pr["about"]) if d == 0 else float(pr["next door"]) if d == 1 and own_x >= float(
            NOTICING["next_door_min"]) else float(pr["elsewhere"]) if own_x >= float(NOTICING["elsewhere_min"]) else 0.0
    else:
        best = _presence_here(w, name, parcel, own_x)
    if attending:
        best = max(best, float(pr["about"]))
    carry = NOTICING["carry"].get(sense)
    if carry and d is not None:
        best = max(best, float(carry[min(d, len(carry) - 1)]))
    return best


def _presence_here(w, name, parcel, own_x) -> float:
    pr = NOTICING["presence"]
    best = 0.0
    for e in w.s.get("events", []):
        if e.get("actor") != name or e.get("kind") != "work" or e.get("day", w.d) != w.d or f"parcel:{parcel}" not in (e.get("about") or []):
            continue
        d = TECHNIQUES.get(e.get("tech"), {}).get("draws")
        best = max(best, float(pr.get(d, pr["work"])))
    from cybertron2.engine import layout as LY
    if not best and parcel in LY.worked_parcels(w, name):                 # worked there, on a herd or a building on it (D4-75)
        best = float(pr["work"])
    if best:
        return best
    if spot_of(w, name) == parcel:
        return float(pr["about"])
    a = w.s["people"][name]
    if any(w.s["buildings"][b]["parcel"] == parcel for b in w.homes(name) if w.s["buildings"][b]["node"] == a["at"]):
        return float(pr["crossing"])                                       # one's own ground is crossed every day
    if parcel in LY.passed(w, name):                                       # on the way to where one worked, and back (D2-115)
        return float(pr["crossing"])
    if parcel in LY.next_door(w, name) and own_x >= float(NOTICING["next_door_min"]):
        return float(pr["next door"])
    return float(pr["elsewhere"]) if own_x >= float(NOTICING["elsewhere_min"]) else 0.0


def attention(w, name, parcel, target) -> float:
    """Attending to the place x3; attending to it and working in it (a search) x5."""
    t = str(target or "").strip().lower()
    pname = w.s["parcels"][parcel]["name"].lower() if parcel in w.s["parcels"] else ""
    if not pname or t not in (pname, pname.removeprefix("the ")):
        return 1.0
    worked = parcel in (w.s.get("today") or {}).get("worked", {}).get(name, [])
    return float(NOTICING["attention"]["search" if worked else "place"])


def where(w, c):
    """The place a thing is at (a node, or a road for one on it): its own, else its holder's (hands) or its building's (a store)."""
    if c.get("node") is not None:
        return c["node"]
    if c.get("kind") == "hands":
        return w.place_of(("person", c["of"]))
    if c.get("kind") == "stock":
        return w.s["buildings"][c["of"]]["node"]
    return c.get("node")


def hidden_factor(c) -> float:
    """How much hiding keeps a thing from being noticed (THINGS hidden, taught or untaught); 1 if not hidden. Part of own()."""
    how = c.get("hidden")
    if not how:
        return 1.0
    taught, untaught = THINGS["hidden"][how]
    return float(untaught if c.get("untaught") else taught)


def spot_chance(w, name, node, parcel, own_x, target=None, sense="sight", inside=(), everyone=False, eye_on="things", reach=None,
                night=False, attending=False, focus=1.0, sky=False, cap=True, quiet=None) -> float:
    """The one noticing rule (information/noticing.md, D4-53, D4-75), for every perceived line about the world:
    own x the sense's visibility x presence x attention x the eye (sight only), capped at 1.

    `inside`: those always there (who live in the house, the household): presence 1, no visibility. `everyone`: open to all at the
    node, through the open air's visibility for the sense (not for the sky itself). `reach`: "near" (a close look: the parcel only,
    attention x close) or "around" (the parcel and next door). `night`: sensed in the dark. `attending`: a subject one sought out
    (presence at least "about", attention x subject). `focus`: a further attention factor (things in one's own house, what one
    worked on). `cap=False` leaves the cap to the caller, who multiplies by the row's base chance first."""
    if own_x <= 0:
        return 0.0
    top = 1.0 if cap else float("inf")
    N = NOTICING
    e = eye(w, name, on=eye_on) if (sense in N["eye_senses"] or eye_on != "things") else 1.0
    att = attention(w, name, parcel, target) if parcel in w.s["parcels"] else 1.0
    if attending:
        att = max(att, float(N["attention"]["subject"]))
    if reach == "near":
        att *= float(N["attention"]["close"])
    att *= focus
    if everyone or name in inside:
        vis = 1.0 if (name in inside or (sky and not N["sky_weather"])) else EV.open_air(w, node, sense, night)
        x = own_x * vis * float(N["inside"]) * (att if (attending or focus != 1.0) else 1.0)
        return min(top, x * e if eye_on != "things" else x)
    if parcel not in w.s["parcels"]:
        return 0.0
    quiet = own_x < float(N["loud"]) if quiet is None else quiet                       # a loud sound is not masked
    vis = EV.visibility(w, node, parcel, sense, night=night, quiet=quiet)
    pres = presence(w, name, parcel, own_x, sense, within=N["reach"].get(reach) if reach else None, attending=attending, night=night)
    return min(top, own_x * vis * pres * att * e)


def chance(w, name, c, target=None, sense="sight", own_x=None, reach=None, night=False, attending=False, cap=True) -> float:
    """One person's chance today of noticing a sign of a thing at its spot, by the one rule (information/noticing.md): the thing's
    own conspicuousness and hiding (or the sign's own, if it sets one); a thing in one's own house (or left at its door) is among
    what one handles every day (attention x own house)."""
    x = own(w, c) if own_x is None else float(own_x)
    if x <= 0:
        return 0.0
    if own_x is None and sense == "sight" and (not c.get("body") or c.get("buried") is not None):
        x *= EV.ground_factor(w, where(w, c))                              # things on the ground under lying snow there
    pid = c.get("parcel")
    if pid not in w.s["parcels"]:
        pid = next((p for p, q in w.s["parcels"].items() if q["node"] == c.get("node") and q["cover"] == "built"), pid)
    home = (c.get("in") and c["in"] in w.homes(name)) or (c.get("door") and c["door"] in w.homes(name))
    return spot_chance(w, name, c.get("node"), pid, x, target, sense, inside=[name] if home else (), reach=reach, night=night,
                       attending=attending, focus=float(NOTICING["attention"]["own house"]) if home else 1.0, cap=cap)


# ---------------------------------------------------------------------- what one knows of things
def known(mind) -> dict:
    return mind.store.setdefault("things", {})


def remember(w, name, cid, how, text=None, close=False) -> None:
    """One knows a thing is there: it put it there, or noticed it (with the day and the words it saw). What it shows in "Lying
    about" is its closest look so far, not merely the last line noticed."""
    c = w.s["containers"][cid]
    k = w.s["mind"][name].setdefault("things", {})
    r = k.get(cid) or {"texts": []}
    text = text or describe(w, c)
    near = close or how in ("put", "took")
    if near or not r.get("close"):                                             # a later glimpse does not undo a close look
        r.update(text=text, close=bool(near or r.get("close")))
    r.update(day=w.d, how=how, node=c.get("node"), parcel=c.get("parcel"))
    r["texts"] = list(dict.fromkeys(r.get("texts", []) + [text]))[-6:]
    if c.get("kind") == "set" and how != "put" and (near or how == "found"):  # a look at a set thing: what was in it, and when
        look(w, name, cid, r)                                                  # (brief 4c §4.3)
    k[cid] = r


def look(w, name, cid, r=None) -> None:
    """One who knows a set thing looked it over: what it held then and the day, for the remembered line, and the look's words (a
    look shows again only when they change, brief 4c §4.1)."""
    c = w.s["containers"][cid]
    r = r if r is not None else w.s["mind"][name].setdefault("things", {}).get(cid)
    if r is None:
        return
    r["set_seen"] = {"words": seen_words(w, c), "day": w.d}
    r["look"] = look_text(w, c, "your" if c.get("by") == name else "the")


def known_here(w, name, node) -> dict:
    return {cid: r for cid, r in (w.s["mind"].get(name) or {}).get("things", {}).items() if r.get("node") == node}


def find(w, name, where, item=None):
    """A thing one knows of here, by its place's name or its dead person's name (and holding `item`, if named)."""
    low = str(where or "").strip().lower()
    from cybertron2.engine import tags as TG
    t = TG.resolve(w, name, where) if TG.on(w) else None
    if t:                                                                      # by its tag, or a name one knows (D4-68)
        cid = TG.thing_by_tag(w, t)
        c = w.s["containers"].get(cid) if cid else None
        known = known_here(w, name, w.at(name))
        if c and c.get("node") == w.at(name) and cid in known and (not item or c["goods"].get(item, 0.0) > 1e-9):
            return cid
        return None
    homes = set(w.homes(name))                                                 # what lies in or at one's own house is known
    own = {cid: {"day": w.d} for cid, c in w.s["containers"].items() if c.get("kind") == "pile" and c.get("node") == w.at(name)
           and not c.get("hidden") and (c.get("in") in homes or c.get("door") in homes)}   # without a roll (brief 4c §6.4)
    for cid, r in sorted({**own, **known_here(w, name, w.at(name))}.items(), key=lambda kv: -kv[1]["day"]):
        c = w.s["containers"].get(cid)
        if not c or c.get("node") != w.at(name):
            continue
        pname = w.s["parcels"].get(c.get("parcel"), {}).get("name", "").lower()
        names = {pname, pname.removeprefix("the "), w.s["buildings"].get(c.get("in"), {}).get("name", "").lower(),
                 w.s["buildings"].get(c.get("door"), {}).get("name", "").lower()} - {""}
        said = low and (low in names or any(len(n) > 3 and n in low for n in names))   # a place or a door named within a phrase (D4-94)
        if low and not said and c.get("kind") == "set" and any(x in low for x in set_words(c)):   # "the snares", "my traps"
            other = [p for p, x in w.s["parcels"].items() if x["node"] == c.get("node") and p != c.get("parcel")
                     and len(x["name"]) > 3 and x["name"].lower().removeprefix("the ") in low]
            said = not other                                                   # unless it names another place (brief 4c §4.4)
            if said and not owns_set(c, name, w) and str(c.get("by") or "").lower() not in low:
                continue                                                       # unnamed: one's own only (u2 §6 fault 6; D2-305)
        if low and not said and not (c.get("of") and str(c["of"]).lower() in low):   # named by its dead person (a body's goods);
            continue                                                           # a thing with none is not named by any word (D5-25)
        if item and c["goods"].get(item, 0.0) <= 1e-9:
            continue
        return cid
    return None


def search_chance(w, name, c) -> float:
    """The chance that one looking over a parcel for something finds a thing there it did not know of (D4-70): the thing's own
    conspicuousness and its hiding (own), the parcel's visibility, a search's attention and one's eye. A fresh heap or pack in the
    open is almost sure to be found; something under brush often; something well buried seldom."""
    x = own(w, c)
    if x <= 0:
        return 0.0
    pid = c.get("parcel")
    vis = EV.visibility(w, c.get("node"), pid, "sight") if pid in w.s["parcels"] else 1.0
    if not c.get("body") or c.get("buried") is not None:
        vis *= EV.ground_factor(w, where(w, c))
    return min(1.0, x * vis * float(NOTICING["attention"]["search"]) * eye(w, name))


def search(w, name, where, item=None):
    """Looking over a parcel for a thing one does not know of (taking from a place: D4-70). Each unknown thing there holding the item
    is found by its search chance; one found is known from then on, from a close look."""
    node = w.at(name)
    low = str(where or "").strip().lower()
    pid = next((p for p, x in w.s["parcels"].items() if x["node"] == node
                and low in (p.lower(), x["name"].lower(), x["name"].lower().removeprefix("the "))), None)
    if pid is None:
        return None
    known = known_here(w, name, node)
    for cid in sorted(c for c, x in w.s["containers"].items() if x.get("kind") in KINDS and x.get("node") == node
                      and x.get("parcel") == pid and c not in known and (not item or x["goods"].get(item, 0.0) > 1e-9)):
        c = w.s["containers"][cid]
        if w.rng("search", w.d, name, cid).random() < search_chance(w, name, c):
            remember(w, name, cid, "found", close=True)
            return cid
    return None


# ---------------------------------------------------------------------- burying (D2-96)
def bodies(w, node) -> dict:
    return {cid: c for cid, c in at_node(w, node).items() if c.get("body") and c.get("buried") is None}


def carcasses(w, node) -> dict:
    """Dead beasts lying here, not buried or burnt and not yet bones (brief 3 §4: to burn or bury)."""
    return {cid: c for cid, c in at_node(w, node).items() if c.get("beast") and c.get("buried") is None and c.get("burnt") is None
            and not carcass_bones(w, c)}


def graves(w, node) -> dict:
    """Graves here with no cairn yet: a cairn of stones can be raised over them after the burial (D4-99)."""
    return {cid: c for cid, c in at_node(w, node).items() if c.get("body") and c.get("buried") is not None and not c.get("cairn")}


def grave_done(c) -> float:
    """How much of a grave is dug, as a share of the whole (D4-99): the work keeps between days and anyone may add to it."""
    return float((c.get("grave") or {}).get("done", 0.0))


def grave_left(w, cid) -> int:
    """Units of digging still wanted, by the ground and the cold now (D2-96): a grave begun in frost is easier once it thaws."""
    import math
    c = w.s["containers"][cid]
    return max(0, math.ceil(round(bury_need(w, c) * (1.0 - grave_done(c)), 3) - 1e-6))


def grave_words(done) -> str:
    return ("barely begun, a scrape in the ground" if done < 0.2 else "about a third dug" if done < 0.45
            else "about half dug, the spoil heaped beside it" if done < 0.6 else "two-thirds dug or more" if done < 0.85
            else "nearly deep enough")


def bury_units(w, cid, cairn=False) -> int:
    if cairn:
        return int(TECHNIQUES["method: cairn"]["units"])
    return bury_need(w, w.s["containers"][cid])


def bury_need(w, c) -> int:
    """The units a whole grave wants here today: soft, stony or frozen ground (D2-96)."""
    b = w.p["bury"]
    if w.cold(where(w, c)):
        return int(b["frozen"])
    cov = w.s["parcels"].get(c.get("parcel"), {}).get("cover", "field")
    hill = w.s["parcels"].get(c.get("parcel"), {}).get("ground") == "hill"
    return int(b["stony" if hill or COVERS.get(cov, {}).get("dig") == "stony" else "soft"])
