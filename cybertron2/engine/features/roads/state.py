"""A road's record (s["roads"][rid]), its fields declared once (DA-24 rule C) and checked when the world seeds. A leaf: it reads
nothing of the engine.

A road joins two places and is one place with parts: a stretch a day of its length, each with a terrain and its landmarks
(world/roads.md; D2-104, D2-122). Its ends inside each place (`ends`: the side and the parcels a road meets) are layout's
(parcel_graph.build_ends, D2-90).
"""
from __future__ import annotations

_OR_NONE = type(None)

# {field: (type, unit, default)}. A default of REQUIRED has none: the world file gives it.
REQUIRED = object()
FIELDS = {
    "a": (str, "a place's id: the end the stretches are counted from", REQUIRED),
    "b": (str, "a place's id: the other end", REQUIRED),
    "days": (int, "days: its length, one stretch a day", 1),
    "track": (bool, "a track a cart can pass", False),
    "way": (str, "words: the way seen from its known end (D4-47)", "an unexplored way"),
    "terrain": ((str, _OR_NONE), "its terrain (TERRAIN); None on a bare road", "farmland"),
    "stretches": (list, "[{terrain, landmarks: [{kind, ...}]}], one a day, counted from a", REQUIRED),
    "ends": (dict, "{node: {side, parcels}}: where it meets each place (layout's)", REQUIRED),
}
OPTIONAL = {"bare": (bool, "a road made to hold nothing: the comparison switch (D2-104)", False)}


def _name(t) -> str:
    return " or ".join(x.__name__ for x in t) if isinstance(t, tuple) else t.__name__


def _is(v, t) -> bool:
    """Of type t; a bool counts as one only where t is bool."""
    return isinstance(v, t) and (not isinstance(v, bool) or t is bool or (isinstance(t, tuple) and bool in t))


def check(rid, r) -> None:
    """A road's record has each field in FIELDS, of its type, and as many stretches as days: else refused, naming the road and the
    field."""
    for f, (t, unit, _) in FIELDS.items():
        if f not in r:
            raise ValueError(f"road {rid!r}: field {f!r} ({unit}) is missing")
        if not _is(r[f], t):
            raise ValueError(f"road {rid!r}: field {f!r} ({unit}) must be {_name(t)}, not {r[f]!r}")
    for f, (t, unit, _) in OPTIONAL.items():
        if f in r and not _is(r[f], t):
            raise ValueError(f"road {rid!r}: field {f!r} ({unit}) must be {_name(t)}, not {r[f]!r}")
    if len(r["stretches"]) != r["days"]:
        raise ValueError(f"road {rid!r}: {len(r['stretches'])} stretches for {r['days']} days")


# ---------------------------------------------------------------------------------------------------------------------- queries
# Named queries (DA-24 rule E.2): what the core asks of a road, answered with ids and numbers, not the record.
def between(s, a, b):
    """The road joining places a and b (the first in the roads' order), or None."""
    return next((rid for rid, r in s["roads"].items() if {r["a"], r["b"]} == {a, b}), None)


def days_of(s, rid) -> int:
    """A road's length in days: one stretch a day."""
    return int(s["roads"][rid]["days"])


def end_of(s, rid, node) -> dict:
    """Where a road meets a place: {side, parcels} (layout's, D2-90)."""
    return s["roads"][rid]["ends"][node]


def is_road(s, at) -> bool:
    """Whether a place's id is a road's."""
    return at in s["roads"]
