"""The minds' record, one owner (W-112, knot 2): what each person knows of the world beyond their crafts, kept at w.s["mind"][name].
Nothing outside this module and the world's own primitives reads or writes w.s["mind"] directly; each feature keeps its part of a
person's record in a key named below, through `slot` (made on first use) or `put`, and reads it through `get`.

A leaf: it imports nothing of the engine, so any module may use it.
"""
from __future__ import annotations

# The keys a feature keeps in a person's record through `slot` or `put`, and the feature that keeps each.
KEYS = {
    "beasts": "perceive: the beasts one has come to know by sight",
    "childhood": "life: the lines a child keeps of its growing up (D4-64)",
    "found": "roads: what one has found on the road",
    "landmarks": "roads: the landmarks one has crossed, and their words",
    "names": "tags: the names one has given to things (tags)",
    "on_the_way": "roads: what one saw on the way today",
    "things": "things: the things one knows of, where they lie",
    "ways": "layout: the ways out of a place one knows",
}


def of(w, name) -> dict:
    """A person's record (KeyError if they have none)."""
    return w.s["mind"][name]


def has(w, name) -> bool:
    return name in w.s["mind"]


def get(w, name, key):
    """A key of a person's record, None if the person or the key is missing."""
    return (w.s["mind"].get(name) or {}).get(key)


def slot(w, name, key, default):
    """A feature's part of a person's record, made from `default` on first use."""
    if key not in KEYS:
        raise KeyError(f"minds: no feature keeps '{key}' (minds.KEYS)")
    return w.s["mind"][name].setdefault(key, default)


def put(w, name, key, value) -> None:
    if key not in KEYS:
        raise KeyError(f"minds: no feature keeps '{key}' (minds.KEYS)")
    w.s["mind"][name][key] = value


def new(w, name, record) -> None:
    """A person's record begun (perceive.seed)."""
    w.s["mind"][name] = record


def remember_land(mind, day, pid, what, state, how) -> None:
    """What one knows of how bare a place is: seen as a sign, or found by working it (D4-50)."""
    mind.store.setdefault("land", {})[f"{pid}|{what}"] = {"day": day, "state": state, "how": how}
