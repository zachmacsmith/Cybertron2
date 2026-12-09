"""A technique worked at a site (W-112): the one record every yield kind reads and writes.

The verb `_technique` (verbs.py) resolves the technique, its site and its ways, then hands a `Work` to the handler for its
yield kind and closes the act from what the handler left on it (the goods made, the words, the practice, the event). The core's
yield kinds are verbs.CORE_YIELDS; a package adds its own through the `yields` slot (packages.py), so the verb names no
feature's kinds. Features that add to any technique's work, whatever its kind, do it through `work_meet` (before the act:
what meets one at the site), `work_extra` (after the yield: more the same work gave) and `work_notices` (after the act: what
the work showed of the place).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Work:
    here: Any
    mind: dict
    verb: str
    tech: str
    t: dict                       # the technique's row
    y: dict                       # its yield
    a: dict                       # the act's arguments, with its ways (`_mods`)
    kind: str                     # the site's kind: parcel, thing, building, herd, ...
    key: str
    place_name: str
    out: str                      # where the goods go
    party: Any
    m: float                      # skill
    tm: float                     # tool
    rng: Any
    lead: Any = None              # the party's leader, for a party's work
    got: float = 0.0
    gives: Any = None             # the item made, by quantity `got`; None when the handler made its own goods
    word: str = ""                # the handler's own words for the outcome, in place of the plain result
    suffix: str = ""              # words after the plain result
    after: str = ""               # what was noticed on the way, after everything
    extra_got: str = ""
    thing: tuple = ()
    note: str = ""                # whose it is, when worked against another's
    holding: Any = None
    dk: Any = None                # the resource drawn, where one was
    success: Any = None           # practice: None, by `got`; else as set
    self_practised: bool = False  # the handler practised it itself
    extra: dict = field(default_factory=dict)


def handlers(core: dict) -> dict:
    """The yield kinds and their handlers: the core's, then each package's; a kind named twice is an error."""
    from cybertron2.engine import packages as PKG
    out = dict(core)
    for kind, ref in PKG.slot("yields"):
        if kind in out:
            raise KeyError(f"yield kind {kind!r} is registered twice")
        out[kind] = PKG.ref(ref)
    return out
