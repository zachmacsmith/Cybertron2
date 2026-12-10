"""The herds where one is, asked with the place view (DA-25 item 2a): the place view (engine/here.py) names no feature, so the code
that needs herds at a place asks herding, giving it the view; herding reads the world through the view.

Loaded on first use through herding's interface, as its other behaviour modules are. Each takes the place view (`Here`, or a node's `NodeView`), never a herd record the caller fetched (DA-25 R1)."""
from __future__ import annotations

from cybertron2.engine.features.herding import herds as HD
from cybertron2.engine.features.herding import state as ST


def _w(here):
    return here._w                                                              # the world behind the view, for herding's own reads


def herds_here(here) -> dict:
    """The herds here, {id: record}: for herding's own modules; the rest asks herd_names and herds_on."""
    return ST.at(_w(here), here.node)


def herd_names(here, living=False) -> dict:
    """{id: name} of the herds here; with a beast in them, if living."""
    return ST.names_at(_w(here), here.node, living)


def herds_on(here, pid, living=False) -> list:
    """The ids of the herds here on a parcel."""
    return list(ST.names_at(_w(here), here.node, living, parcel=pid))


def herd_parcel(here, hid):
    """The parcel of a herd here."""
    return ST.place(_w(here), hid)[1]


def herd_home(here, hid):
    """The home pasture of a herd here, else None."""
    p = ST.place(_w(here), hid)
    return p[2] if p and p[0] == here.node else None


def herd_lines(here) -> list:
    """The herds here with a beast counted in them: [(kind, words)], for a place's line."""
    return ST.counted_at(_w(here), here.node)


def herd_meant(here, x=None):
    """The herd here one means by a word (a tag, a name one knows, its name, kind or a herd word), else None."""
    return ST.find(_w(here), here.name, here.node, x)


def herd_tag(here, x):
    """The tag of the herd here one means by a word, else None."""
    hid = herd_meant(here, x)
    return ST.tag_of(_w(here), hid) if hid else None


def tagged_here(here, tag) -> bool:
    """Whether a group of beasts here has this tag."""
    return ST.by_tag(_w(here), tag) in herd_names(here)


def pack_ox(here, want=None):
    """A herd here with an ox one could lead as a pack ox (one must carry a harness), else None (D2-136)."""
    return HD.pack_ox_for(_w(here), here.name, want)


def led(here) -> list:
    """The beasts one is leading, here with one (D2-136): [(id, name, oxen)]."""
    return HD.leading(_w(here), here.name)


def capacity_here(here, track=False, oxen=None) -> float:
    """What one can carry where one is (herding's capacity: a pack ox led counts)."""
    return HD.capacity(_w(here), here.name, track, oxen)
