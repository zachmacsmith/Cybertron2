"""The dead's owner (DA-20): a body's remains and a beast's carcass, things at a spot (containers of kind remains or carcass), as
they are buried, burned, eaten and dug. Their goods (flesh, hide) are the goods' owner's; the fields that say what became of the
dead are written here, each by a thing that happens to them. A leaf: it knows the store only.
"""
from __future__ import annotations


def _set(w, at, cid, field, value):
    w.apply("set_thing", at, cid=cid, field=field, value=value)


def cairn(w, at, cid, day, by) -> None:
    """A cairn of stones raised over it (D4-99), and by whom, for its signs."""
    _set(w, at, cid, "cairn", True)
    _set(w, at, cid, "cairn_day", day)
    _set(w, at, cid, "cairn_by", by)


def under_cairn(w, at, cid, day) -> None:
    """Buried under the cairn just raised over it (no grave dug)."""
    _set(w, at, cid, "buried", day)
    _set(w, at, cid, "grave", None)


def in_grave(w, at, cid, day, depth) -> None:
    """Buried in the grave dug for it (D2-96), shallow or deep (brief 3 §4)."""
    _set(w, at, cid, "buried", day)
    _set(w, at, cid, "cairn", False)
    _set(w, at, cid, "grave", None)
    _set(w, at, cid, "depth", depth)


def by_the_road(w, at, cid, day) -> None:
    """Buried by the road where it was found."""
    _set(w, at, cid, "buried", day)


def dug_at(w, at, cid, grave) -> None:
    """Its grave dug further: how much is done, by whom, since when (the work keeps between days)."""
    _set(w, at, cid, "grave", grave)


def burnt(w, at, cid, day) -> None:
    """Burned where it lay (brief 3 §4): nothing comes to it after."""
    _set(w, at, cid, "burnt", day)


def eaten(w, at, cid, share) -> None:
    """How much of a body has been eaten, as a share of a body's mass."""
    _set(w, at, cid, "eaten", share)


def dug_open(w, at, cid, day) -> None:
    """A shallow grave dug open by beasts: what is left of it lies open."""
    _set(w, at, cid, "dug", day)
    _set(w, at, cid, "buried", None)
    _set(w, at, cid, "depth", "dug")


def cached(w, at, cid, kind, until) -> None:
    """A beast covered its find and lies up near it until a day (a bear: brief 3 §3)."""
    _set(w, at, cid, "cached", {"kind": kind, "until": until})


def birds(w, at, cid, day) -> None:
    """Carrion birds at it today: their sign."""
    _set(w, at, cid, "birds", day)
