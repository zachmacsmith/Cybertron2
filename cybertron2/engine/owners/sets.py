"""The set things' owner (DA-20): snares, traps, nets and lines set at a spot (containers of kind set, u2 §2), and a weir's traps.
What one is doing (its `set`: method, state, when it sprang, what the night did, its laid gear and the pieces of it), what it has
caught (`catch`, `caught`), and who robbed it, are written here, each by a thing that happens to it. Its goods are the goods'
owner's; the pieces' wear is gear.py's, whose laying and taking up (p_lay, p_unlay) set the laid gear here (laid_now). A leaf: it
knows the store only.
"""
from __future__ import annotations


def _thing(w, at, cid, field, value):
    w.apply("set_thing", at, cid=cid, field=field, value=value)


def _laid(w, at, cid, field, value):
    w.apply("gear_night", at, cid=cid, field=field, value=value)


def _set(w, cid) -> dict:
    return w.s["containers"][cid]["set"]


# ---------------------------------------------------------------------------------------------------------------------- primitive
def p_gear_night(w, cid, field, value):
    """A set thing's laid gear changed by the night (worn, torn, rotted): `field` "pieces" or "gear" of its `set`."""
    c = w.s["containers"][cid]
    sp = dict(c.get("set") or {})
    sp[field] = value
    c["set"] = sp
    return value


def laid_now(w, cid, gear, pieces) -> None:
    """Its laid gear as it is now, from within laying and taking up (gear.p_lay, p_unlay; inside a primitive, so the primitive's body
    is called, not applied): {item: n} and the pieces of each."""
    p_gear_night(w, cid, "gear", gear)
    p_gear_night(w, cid, "pieces", pieces)


# ---------------------------------------------------------------------------------------------------------------------- its state
def sprung(w, at, cid, day, **how) -> None:
    """It sprang, or stands no more (an old set past its life; wrecked in a spate: `wrecked`)."""
    _thing(w, at, cid, "set", dict(_set(w, cid), sprung=day, **how))


def spent(w, at, cid, day, **how) -> None:
    """Nothing of its gear is left fishing (`lost`, `tended` when found so by the one tending it)."""
    _thing(w, at, cid, "set", dict(_set(w, cid), state="spent", sprung=day, **how))


def iced(w, at, cid) -> None:
    """Idle under the ice (u1 §4)."""
    _thing(w, at, cid, "set", dict(_set(w, cid), state="idle"))


def thawed(w, at, cid) -> None:
    """Fishing again, the ice gone."""
    _thing(w, at, cid, "set", dict(_set(w, cid), state="fishing"))


def night(w, at, cid, day, run, full) -> None:
    """What the night was at it: whether a run passed, and whether it filled."""
    _thing(w, at, cid, "set", dict(_set(w, cid), night={"day": day, "run": bool(run)}, **({"full": day} if full else {})))


def tended(w, at, cid, day) -> None:
    """Tended today and left standing as it was (an older world's set, with no laid gear)."""
    _thing(w, at, cid, "set", dict(_set(w, cid), tended=day))


def taken_up(w, at, cid, day) -> None:
    """Its gear taken up and brought home."""
    _thing(w, at, cid, "set", dict(_set(w, cid), state="up", sprung=day, lost={}, tended=day))


def set_again(w, at, cid, day, fishing) -> None:
    """Tended and set again: the night's losses said and forgotten, still fishing or nothing left to; the otter's mark gone."""
    _thing(w, at, cid, "set", dict(_set(w, cid), tended=day, lost={}, full=None, state="fishing" if fishing else "spent",
                                   **({"sprung": day} if not fishing else {})))
    _thing(w, at, cid, "robbed_by", None)


def moved(w, at, cid, to) -> None:
    """Moved to another parcel of the place by the one tending it."""
    _thing(w, at, cid, "parcel", to)


# ---------------------------------------------------------------------------------------------------------------------- its catch
def caught(w, at, cid, catch, n) -> None:
    """What it holds, by the night caught (brief 4c §4), and how many."""
    _thing(w, at, cid, "catch", catch)
    _thing(w, at, cid, "caught", n)


def catch_now(w, at, cid, catch) -> None:
    """What is left in it after the night took some (freed, scavenged)."""
    _thing(w, at, cid, "catch", catch)


def catch_gone(w, at, cid) -> None:
    """Its catch gone: emptied, or swept away."""
    _thing(w, at, cid, "catch", [])


def emptied(w, at, cid) -> None:
    """Emptied by the one tending it: nothing caught in it now."""
    _thing(w, at, cid, "catch", [])
    _thing(w, at, cid, "caught", 0)


def robbed(w, at, cid, day, by) -> None:
    """Emptied by one not of it (theft, u2 §6 fault 7): it shows to those who know the line."""
    _thing(w, at, cid, "robbed", {"day": day, "by": by})


def robbed_in_the_night(w, at, cid, left, day, n, kind) -> None:
    """Robbed in the night by a beast: what it left, and its mark."""
    _thing(w, at, cid, "catch", left)
    _thing(w, at, cid, "robbed_by", {"day": day, "n": n, "kind": kind})


# ---------------------------------------------------------------------------------------------------------------------- its laid gear
def worn(w, at, cid, item, pieces) -> None:
    """A night's use on the laid pieces of one good (u3 §3.2)."""
    _laid(w, at, cid, "pieces", {**(_set(w, cid).get("pieces") or {}), item: pieces})


def pieces_now(w, at, cid, pieces) -> None:
    """Its laid pieces after some were torn away or rotted through."""
    _laid(w, at, cid, "pieces", pieces)


def gear_left(w, at, cid, gear) -> None:
    """The gear still laid after some was torn, broke free or rotted."""
    _laid(w, at, cid, "gear", gear)


def lost(w, at, cid, counts) -> None:
    """Gear lost in the night, by why (spate, flood, thaw, rotted, freed, scavenged), added to what its tender will be told."""
    note = dict(_set(w, cid).get("lost") or {})
    for why, n in counts.items():
        if n:
            note[why] = int(note.get(why, 0)) + n
    _laid(w, at, cid, "lost", note)
