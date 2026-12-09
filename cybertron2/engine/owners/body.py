"""The body's owner (DA-20): what a person's body is and goes through, fields of the person's record (s["people"][name]): hunger
and wounds (the primitive harm), the day's walking and the tiredness it leaves, a night slept out, growing into the next stage of
life, a pregnancy (conceived, lost, delivered), and an infant's or child's care. Death, which changes the body, its goods, its
remains and the household at once, is world.p_die's until those owners meet. A leaf: it knows the store only.

`at` is the person's place (w.place_of(("person", name))): the node, or the road.
"""
from __future__ import annotations


def _set(w, at, name, field, value):
    w.apply("set", at, ref=("person", name), field=field, value=value)


# ---------------------------------------------------------------------------------------------------------------------- primitive
def p_harm(w, person, wounded=None, hunger=None):
    a = w.s["people"][person]
    if wounded is not None:
        a["wounded"] = wounded
    if hunger is not None:
        a["hunger"] = hunger
    return a


# ---------------------------------------------------------------------------------------------------------------------- the day
def walked(w, at, name, walked) -> None:
    """The legs walked today past the free ones, kept as a share toward the next unit of tiredness (D4-103)."""
    _set(w, at, name, "walked", walked)


def tired(w, at, name, day, units) -> None:
    """Tired from walking: units fewer on a day (D4-103 phase 2)."""
    _set(w, at, name, "tired", {"day": day, "units": units})


def slept_out(w, at, name, day, cold) -> None:
    """A night slept out of any house, and whether it was cold."""
    _set(w, at, name, "slept_out", {"day": day, "cold": cold})


# ---------------------------------------------------------------------------------------------------------------------- life
def grew(w, at, name, stage) -> None:
    """Into the next stage of life (D2-139)."""
    _set(w, at, name, "stage", stage)


def conceived(w, at, name, day, father) -> None:
    """With child, from a day, by a father (D2-141)."""
    _set(w, at, name, "pregnant", day)
    _set(w, at, name, "father", father)


def lost_child(w, at, name) -> None:
    """A pregnancy lost (late, on the road: D2-141)."""
    _set(w, at, name, "pregnant", None)


def delivered(w, at, name, gap_until) -> None:
    """Delivered of a child: no longer with child, not again before a day (D2-142)."""
    _set(w, at, name, "pregnant", None)
    _set(w, at, name, "gap_until", gap_until)
    _set(w, at, name, "father", None)


def cared(w, at, name, day, units, by) -> None:
    """An infant's or child's care tonight: the units given and by whom (D2-150)."""
    _set(w, at, name, "cared", {"day": day, "units": units, "by": by})
