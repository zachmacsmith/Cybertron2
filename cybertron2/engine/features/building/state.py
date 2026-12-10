"""The buildings' owner (DA-20; with building, DA-22): a building's record (s["buildings"][bid]) apart from the fields a feature keeps on it (its facets:
a fire row's smoke and the fire that hit it, process.py; a fitting's wear, wear.py; a raid or a theft, settle.py; vermin and a
weir's sections, engine/features/wild/layer.py; a weir's work and a gap, engine/features/wild/weir.py). A change to a building goes through here: its shelter
(level and condition, breaking, mending), the work on it (rooms, a rebuilding, a finer finish, fittings, the build finished), its
words (description, lines, what changed), its door, its fire tonight, what went off in it. Raising one is world.p_raise's, through
`building` here, until the parcels' owner meets it. A leaf: it knows the store only.

`at` is the building's place (its node). Runtime operations take (w, at, bid, ...); load operations take the state.
"""
from __future__ import annotations

# Shelter in levels (brief 4 §3): a building's level, its words, and the coarse condition that goes with it (2 sound to gappy,
# 1 holed and failing, 0 ruined).
LEVELS = {5: "sound", 4: "worn", 3: "gappy", 2: "holed", 1: "failing", 0: "ruined"}
CAMP_LEVELS = {5: "standing", 2: "damaged", 0: "down"}
COND_OF_LEVEL = {5: 2, 4: 2, 3: 2, 2: 1, 1: 1, 0: 0}
LEVEL_OF_COND = {2: 5, 1: 2, 0: 0}

# A building's fields, declared once (DA-24 rule C): every building has these, seeded or raised: {field: (type, unit, default)}. A
# default of REQUIRED has none: the world file or the raise gives it. The rest are facets other features keep on it (a fire row's
# smoke, a weir's crew), or it gains as it lives (level with shelter in levels, monument, lasts_until, fitting_work, works, ...).
REQUIRED = object()
_OR_NONE = type(None)
FIELDS = {
    "node": (str, "a place's id: the node it stands at", REQUIRED),
    "parcel": (str, "a parcel's id: the lot it stands on", REQUIRED),
    "name": (str, "words", REQUIRED),
    "structure": (str, "what it is built of: wattle, timber, stone, camp; a monument's own", "wattle"),
    "size": (int, "spaces of floor: its rooms' floor together", REQUIRED),
    "rooms": (list, "[{kind, floor, storey}]", REQUIRED),
    "fittings": (dict, "{fitting: how many}", {}),
    "condition": (int, "2 sound, 1 damaged, 0 ruined", 2),
    "door": (str, "open, shut or barred", "open"),
    "fire": (bool, "a fire lit in it last night", False),
    "stock": (str, "its store's container id", REQUIRED),
    "unfinished": ((dict, _OR_NONE), "{blueprint, units_left} while its work is left; None once built", None),
    "tier": (str, "plain, fine, rich or grand", "plain"),
    "description": ((dict, _OR_NONE), "{text, by, day}: its builders' words; None without", None),
    "lines": (list, "[{slot, text, by, day, how, was}]: lines written on it", []),
    "changes": (list, "what its people will notice the next time they see it, the last twenty", []),
}
# A building's entry in a world file: {field: type}; checked when the world loads. A package's own fields (a weir's crew, gap and
# sections) are its package's to check; others (size, keeper) the engine does not read.
SPEC = {"name": str, "parcel": str, "structure": str, "rooms": list, "fittings": dict, "condition": int, "door": str, "stock": dict,
        "unfinished": dict, "tier": str, "monument": str, "description": str, "household": str, "lines": list, "fitting_work": dict,
        "lasts_until": int, "level": int, "free": (int, float)}


def _name(t) -> str:
    return " or ".join(x.__name__ for x in t) if isinstance(t, tuple) else t.__name__


def _is(v, t) -> bool:
    """Of type t; a bool counts as one only where t is bool."""
    return isinstance(v, t) and (not isinstance(v, bool) or t is bool or (isinstance(t, tuple) and bool in t))


def check_spec(spec) -> None:
    """A world file's buildings, by the fields declared in SPEC: a wrong type is refused, naming the building and the field."""
    for bid, b in (spec.get("buildings") or {}).items():
        if not isinstance(b, dict):
            raise ValueError(f"building {bid!r} in the world file: an entry of fields, not {b!r}")
        for f, t in SPEC.items():
            if f in b and not _is(b[f], t):
                raise ValueError(f"building {bid!r} in the world file: field {f!r} must be {_name(t)}, not {b[f]!r}")
        if not b.get("parcel"):
            raise ValueError(f"building {bid!r} in the world file: field 'parcel' is required")


def check(s) -> None:
    """Every building's record has each field in FIELDS, of its type (after seeding): else refused, naming the building and the field."""
    for bid, b in s["buildings"].items():
        for f, (t, unit, _) in FIELDS.items():
            if f not in b:
                raise ValueError(f"building {bid!r}: field {f!r} ({unit}) is missing")
            if not _is(b[f], t):
                raise ValueError(f"building {bid!r}: field {f!r} ({unit}) must be {_name(t)}, not {b[f]!r}")


def _set(w, at, bid, field, value):
    w.apply("set", at, ref=("building", bid), field=field, value=value)


# ---------------------------------------------------------------------------------------------------------------------- queries
# Ids in, answers out (DA-25 R1, R2): each query takes where it is asked from (x) and a building's id, never a record. x is a place
# view (a Here or a NodeView: only the buildings standing at its node, as its buildings() gives them; another's id is a KeyError),
# a World (every building) or the state.
def _view(x) -> bool:
    return callable(getattr(x, "buildings", None))


def _rec(x, bid) -> dict:
    """A building's record, read through x (a place view: one at its node only)."""
    if _view(x):
        if not callable(getattr(x, "table", None)):
            return x.buildings()[bid]
        b = x.table("buildings")[bid]
        if b["node"] != x.node:
            raise KeyError(bid)
        return b
    return (x.s if hasattr(x, "s") else x)["buildings"][bid]


def _all(x, node=None) -> dict:
    """The buildings through x, in the record's order: at a node if one is named, else a place view's own, else all."""
    if _view(x):
        t = x.table("buildings") if callable(getattr(x, "table", None)) else x.buildings()
        node = x.node if node is None else node
    else:
        t = (x.s if hasattr(x, "s") else x)["buildings"]
    return t if node is None else {bid: b for bid, b in t.items() if b["node"] == node}


def exists(x, key) -> bool:
    """Whether a key names a building (through a place view: one standing there)."""
    if _view(x) and callable(getattr(x, "table", None)):
        t = x.table("buildings")
        return key in t and t[key]["node"] == x.node
    return key in _all(x)


def ids(x, node=None, built=False, fitting=None) -> list:
    """The buildings' ids, in the record's order: at a node (a place view's own unless another is named; every one through a World
    or the state), only those whose build is done (`built`), only those with a fitting (`fitting`)."""
    return [bid for bid, b in _all(x, node).items() if (not built or not b.get("unfinished"))
            and (fitting is None or (b.get("fittings") or {}).get(fitting))]


def structure_of(x, bid) -> str:
    """What a building is built of (wattle, timber, stone, camp; a monument's own)."""
    return _rec(x, bid)["structure"]


def lit(x, bid) -> bool:
    """Whether a fire burned in a building last night."""
    return bool(_rec(x, bid).get("fire"))


def level(x, bid) -> int:
    """A building's level of condition (brief 4 §3): its own, else read from its coarse condition (2 sound, 1 holed, 0 ruined)."""
    b = _rec(x, bid)
    return int(b["level"]) if b.get("level") is not None else LEVEL_OF_COND.get(int(b.get("condition", 2)), 5)


def kept(x, bid, field, default=None):
    """A field beyond a building's core record (FIELDS, which have their own queries): one another feature keeps on it (a weir's
    work, a smoke fire's night), one the world file gave it (its household), or one it gains as it lives (a monument's kind)."""
    if field in FIELDS:
        raise ValueError(f"building's own field {field!r}: ask its query, not kept()")
    return _rec(x, bid).get(field, default)


def name_of(x, bid) -> str:
    """A building's name (E.2: a named query, where the record was read)."""
    return _rec(x, bid)["name"]


def store_of(x, bid) -> str:
    """A building's store: its container's id."""
    return _rec(x, bid)["stock"]


def node_of(x, bid) -> str:
    """The place (node) a building stands at."""
    return _rec(x, bid)["node"]


def parcel_of(x, bid) -> str:
    """The parcel a building stands on."""
    return _rec(x, bid)["parcel"]


def fitted(x, bid, fitting):
    """How many of a fitting a building has (0: none)."""
    return (_rec(x, bid).get("fittings") or {}).get(fitting) or 0


def built(x, bid) -> bool:
    """Whether a building's build is done (no work left on it)."""
    return not _rec(x, bid).get("unfinished")


# ---------------------------------------------------------------------------------------------------------------------- load
def building(s, bid, node, parcel, name, structure, rooms, fittings, condition, door, stock, unfinished, tier) -> dict:
    """A building's record as the world file gives it, or as one is raised (p_raise): where it stands, what it is built of, its
    rooms (its size their floor), fittings, condition, door, store; unfinished while its work is left; no fire, words or changes yet."""
    rec = s["buildings"][bid] = {"node": node, "parcel": parcel, "name": name, "structure": structure,
                                 "size": sum(int(r["floor"]) for r in rooms), "rooms": rooms, "fittings": fittings,
                                 "condition": condition, "door": door, "fire": False, "stock": stock, "unfinished": unfinished,
                                 "tier": tier, "description": None, "lines": [], "changes": []}
    return rec


def monument(s, bid, kind) -> None:
    """A monument's kind (D2-171), as a world file seeds it or as one is raised."""
    s["buildings"][bid]["monument"] = kind


def given(s, bid, fields: dict) -> None:
    """A package's own fields on a building as it is made, seeded or raised (the `building.made` point): a weir's crew, gap and
    sections; never a core field."""
    clash = set(fields) & set(s["buildings"][bid])
    if clash:
        raise ValueError(f"building {bid}: a package may not set the core's fields {sorted(clash)}")
    s["buildings"][bid].update(fields)


def seeded(s, bid, description=None, by="", lines=(), fitting_work=None, lasts_until=None) -> None:
    """What a world file gives a building beyond its record: words described on it (D2-169) and lines written on it, a fitting
    begun with its work left, the night a seeded camp falls."""
    b = s["buildings"][bid]
    if description:
        b["description"] = {"text": str(description), "by": by, "day": -1}
    for i, ln in enumerate(lines or []):
        ln = {"text": ln} if isinstance(ln, str) else dict(ln)
        b["lines"].append({"slot": int(ln.get("slot", i)), "text": str(ln["text"]), "by": ln.get("by", ""), "day": -1,
                           "how": ln.get("how", "paint"), "was": None})
    if fitting_work:
        b["fitting_work"] = {k: {"n": int(v.get("n", 1)), "units_left": float(v["units_left"])} for k, v in fitting_work.items()}
    if lasts_until is not None:
        b["lasts_until"] = int(lasts_until)


def refloored(s, bid, rooms) -> None:
    """Its rooms as seeded again (the free floor fitted to its parcel, D4-85): its size their floor."""
    s["buildings"][bid].update(rooms=rooms, size=sum(int(r["floor"]) for r in rooms))


def levelled(s, bid, lv) -> None:
    """Its level at the start, with shelter in levels (brief 4 §3), unless it has one."""
    s["buildings"][bid].setdefault("level", int(lv))


def fitted_as(s, bid, fittings) -> None:
    """Its fittings as a probe or a tool sets them, before a day."""
    s["buildings"][bid]["fittings"] = fittings


# ---------------------------------------------------------------------------------------------------------------------- shelter
def at_level(w, at, bid, lv) -> None:
    """Its level now (brief 4 §3), since today, and its coarse condition with it when that changes."""
    b = w.s["buildings"][bid]
    _set(w, at, bid, "level", lv)
    _set(w, at, bid, "level_since", w.d)
    if COND_OF_LEVEL[lv] != int(b["condition"]):
        _set(w, at, bid, "condition", COND_OF_LEVEL[lv])


def lost_condition(w, at, bid, n=1) -> None:
    """Worse by n in its coarse condition (H-5), not below ruined."""
    _set(w, at, bid, "condition", max(0, w.s["buildings"][bid]["condition"] - int(n)))


def repaired(w, at, bid) -> None:
    """Better by one in its coarse condition (D2-168)."""
    _set(w, at, bid, "condition", w.s["buildings"][bid]["condition"] + 1)


def fell_in(w, at, bid) -> None:
    """A camp fallen in after its nights (D2-68): ruined, and broken tonight."""
    _set(w, at, bid, "condition", 0)
    broke(w, at, bid, to=0)


def broke(w, at, bid, **how) -> None:
    """Broken tonight, and how (to what condition or level, by what), for its signs and the night's line."""
    _set(w, at, bid, "broke", {"day": w.d, **how})


def mending(w, at, bid, left) -> None:
    """The mending under way, its work left; None when it is done."""
    _set(w, at, bid, "mending", left)


# ---------------------------------------------------------------------------------------------------------------------- work on it
def works(w, at, bid, wk) -> None:
    """Works under way on it (a room, a rebuilding, a finer finish, 02zh §2), their work left; None when they are done."""
    _set(w, at, bid, "works", wk)


def rooms_now(w, at, bid, rooms) -> None:
    """Its rooms with one added (02zh §1): its size their floor."""
    _set(w, at, bid, "rooms", rooms)
    _set(w, at, bid, "size", sum(int(r["floor"]) for r in rooms))


def rebuilt_in(w, at, bid, structure) -> None:
    """Rebuilt in a stronger structure (wattle to timber, timber to stone)."""
    _set(w, at, bid, "structure", structure)


def finer(w, at, bid, tier) -> None:
    """Raised to a finer tier (D2-171)."""
    _set(w, at, bid, "tier", tier)


def fitting_work(w, at, bid, under) -> None:
    """The fittings begun in it, each its count and work left (02zg)."""
    _set(w, at, bid, "fitting_work", under)


def fittings(w, at, bid, fit) -> None:
    """Its fittings now: one finished and put in, or those a blueprint comes with."""
    _set(w, at, bid, "fittings", fit)


def unfinished(w, at, bid, left) -> None:
    """The build's work left (D2-9)."""
    _set(w, at, bid, "unfinished", left)


def finished(w, at, bid, fit=None, lasts=None) -> None:
    """The build done today: fitted as its blueprint comes (a camp, D2-68), and standing until a night when it lasts so long."""
    _set(w, at, bid, "unfinished", None)
    _set(w, at, bid, "built_day", w.d)
    if fit:
        fittings(w, at, bid, dict(fit))
    if lasts:
        _set(w, at, bid, "lasts_until", w.d + int(lasts))


# ---------------------------------------------------------------------------------------------------------------------- its words
def described(w, at, bid, text, by, **more) -> None:
    """The words describing it (D2-169), by whom and when, and what they replaced."""
    _set(w, at, bid, "description", {"text": text, "by": by, "day": w.d, **more})


def line_written(w, at, bid, line) -> None:
    """A line written in its place (building_lines.md), over what was there."""
    k = int(line["slot"])
    lines = [dict(x) for x in w.s["buildings"][bid].get("lines") or [] if int(x["slot"]) != k] + [line]
    _set(w, at, bid, "lines", sorted(lines, key=lambda x: int(x["slot"])))


def line_gone(w, at, bid, slot) -> None:
    """The line in a place scratched out."""
    _set(w, at, bid, "lines", [x for x in w.s["buildings"][bid]["lines"] if int(x["slot"]) != int(slot)])


def line_faded(w, at, bid, line) -> None:
    """A painted line faded away with the damp (that line itself, whatever place it shares)."""
    _set(w, at, bid, "lines", [x for x in w.s["buildings"][bid]["lines"] if x is not line])


def changed(w, at, bid, text, by) -> None:
    """What its people will notice the next time they see it (building_lines.md §3), the last twenty kept."""
    ch = list(w.s["buildings"][bid].get("changes") or []) + [{"day": w.d, "text": text, "by": by}]
    _set(w, at, bid, "changes", ch[-20:])


# ---------------------------------------------------------------------------------------------------------------------- its use
def door(w, at, bid, to) -> None:
    """Its door set open or barred by those who manage it."""
    _set(w, at, bid, "door", to)


def fire_died(w, at, bid) -> None:
    """Its fire cooked on but went out before morning (D4-83)."""
    _set(w, at, bid, "fire_out", w.d)


def fire_tonight(w, at, bid, lit, warm) -> None:
    """Whether its fire burned tonight, and how warm it kept its floor (D4-93)."""
    _set(w, at, bid, "fire", lit)
    _set(w, at, bid, "warm", warm)


def went_off(w, at, bid, items) -> None:
    """What went off in its store tonight, for its sign the morning after."""
    _set(w, at, bid, "spoilt", {"day": w.d, "items": items})


def boiled(w, at, bid) -> None:
    """A pan boiled at its spring today, for the pan's rim (5 §4b.5)."""
    _set(w, at, bid, "boiled", w.d)
