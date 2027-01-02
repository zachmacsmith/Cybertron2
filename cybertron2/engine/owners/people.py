"""The people's owner (DA-20): a person's record (s["people"][name]) apart from the body's fields (engine/owners/body.py), which
are a facet: where one is and the road one is on (setting out, the way, coming in), one's partner, and the fields that are the
person's own (the house as last seen, a guard kept, the mind that speaks for one). A change to a person goes through here. Death
and birth, which change the body, goods, remains, household and what one knows at once, are world.p_die's and p_born's until those
owners meet (milestone 6). A leaf: it knows the store only.

`at` is the person's place (w.place_of(("person", name))): the node, or the road.
"""
from __future__ import annotations

import copy

from cybertron2.engine.rows.life import MINOR


def _set(w, at, name, field, value):
    w.apply("set", at, ref=("person", name), field=field, value=value)


def _way(w, at, name, **fields):
    w.apply("transit", at, person=name, fields=fields)


# ---------------------------------------------------------------------------------------------------------------------- load
def days_old(w, name):
    """Days since one's birth; None for one with no birth day (D2-139)."""
    born = w.s["people"][name].get("born")
    return None if born is None else w.d - int(born)


def minor(w, name) -> bool:
    """A child or an infant: one a household minds (D2-139)."""
    return w.s["people"][name].get("stage") in MINOR


def played(w) -> list:
    """[(name, what plays it)] of everyone grown who is played: a model, a bot or a person (naming a run by them)."""
    return [(n, str(a["model"])) for n, a in w.s["people"].items() if a.get("model") and not minor(w, n)]


def person(s, name, a, hands, stage, born, frailty, attack, defence, messages) -> dict:
    """A person's record as the world file gives it (D2-139: `born` a day, negative before the run; the stage the caller found from
    it): who one is, one's hands, one's body as at the start, where one is (nowhere yet), one's family; the livelihood line and its
    crafts (u9 §2.2, §2.3; u11) and a seeded widow's late partner (WV-2) when given."""
    rec = s["people"][name] = {
        "stage": stage, "sex": a.get("sex", ""), "model": a.get("model"), "role": a.get("role", ""),
        "born_line": a.get("born_line") or a.get("household"), "trade": a.get("trade", ""), "aim": a.get("aim", ""),
        "concerns": list(a.get("concerns") or []), "hands": hands, "hunger": 0, "missed": 0, "wounded": False, "alive": True,
        "died": None, "cause": None, "relations": dict(a.get("relations") or {}), "notes": {}, "pinned": None,
        "frailty": frailty, "attack": attack, "defence": defence,
        "messages": messages, "at": None, "transit": None, "home_seen": None,
        "born": None if born is None else int(born), "parents": list(a.get("parents") or []), "partner": a.get("partner"),
        "pregnant": a.get("pregnant"), "gap_until": a.get("gap_until"), "order": None}
    for f in ("livelihood", "crafts_first", "widowed_of"):
        if a.get(f):
            rec[f] = copy.deepcopy(a[f])
    return rec


def placed(s, name, node) -> None:
    """Where one is at the start (or as a probe or a tool sets one down, before a day)."""
    s["people"][name]["at"] = node


def seeded(w, name, notes, pinned, interests) -> None:
    """What one has noted, keeps pinned, and is drawn to, as the world file gives it (D4-21)."""
    a = w.s["people"][name]
    a["notes"], a["pinned"], a["interests"] = notes, pinned, interests


# ---------------------------------------------------------------------------------------------------------------------- primitives
def p_depart(w, person, road, to):
    a = w.s["people"][person]
    r = w.s["roads"][road]
    a["transit"] = {"road": road, "from": a["at"], "to": to, "left": w.d, "arrive": w.d + r["days"]}
    a["at"] = None
    return a["transit"]


def p_arrive(w, person):
    a = w.s["people"][person]
    t = a["transit"]
    a["at"], a["transit"] = t["to"], None
    return t


def p_transit(w, person, fields):
    """A traveller's journey record updated (its choices, where it was last, what it noticed: world/roads.md)."""
    w.s["people"][person]["transit"].update(fields)
    return fields


def p_partner(w, person, other, on=True):
    """A partnership made (both chose it) or ended (D2-140); it is in the family tree."""
    a, b = w.s["people"][person], w.s["people"][other]
    if on:
        for x in (a, b):
            if x.get("partner") in w.s["people"]:
                w.s["people"][x["partner"]]["partner"] = None
        a["partner"], b["partner"] = other, person
        a.pop("widowed_of", None), b.pop("widowed_of", None)
    else:
        a["partner"] = b["partner"] = None
    return on


def widowed(w, person) -> None:
    """One who died: their partner free to partner again, the line kept till it is known (called within the die primitive,
    from life's answer to a death: `person.died`)."""
    a = w.s["people"][person]
    if a.get("partner") in w.s["people"]:
        w.s["people"][a["partner"]]["partner"] = None
        w.s["people"][a["partner"]]["widowed_of"] = person



# ---------------------------------------------------------------------------------------------------------------------- the way
def chose(w, at, name, choices) -> None:
    """What one chose for the way at setting out (where to stop, a beast to lead: D2-109, D2-136)."""
    _way(w, at, name, choices=choices)


def carried(w, at, name, by) -> None:
    """An infant carried on the way by its mother (D2-141)."""
    _way(w, at, name, carried_by=by)


def by_day(w, at, name, arrive) -> None:
    """Set off in the morning (D4-67): on the road by day, in at nightfall of a day."""
    _way(w, at, name, by_day=True, arrive=arrive)


def noticed(w, at, name, text, first=False) -> None:
    """A line for "On the way" (D2-97), once: what happened (`first`) before what was merely seen."""
    t = w.s["people"][name]["transit"]
    if t is None:
        return
    notices = list(t.get("notices") or [])
    if text in notices:
        return
    if first:
        k = int(t.get("notices_first", 0))
        notices.insert(k, text)
        _way(w, at, name, notices=notices, notices_first=k + 1)
    else:
        _way(w, at, name, notices=notices + [text])


def delayed(w, at, name, days) -> None:
    """Held up on the way: in so many days later."""
    _way(w, at, name, arrive=w.s["people"][name]["transit"]["arrive"] + days)


def stopped(w, name, until, days) -> None:
    """Stopped at a good place on the way until a day, in that many days later (D2-109)."""
    t = w.s["people"][name]["transit"]
    t.update(stopped=True, stop_until=until, arrive=t["arrive"] + days)


def turned_back(w, name, arrive) -> None:
    """Turned back the way one came, home on a day (D2-110)."""
    t = w.s["people"][name]["transit"]
    t.update({"from": t["to"], "to": t["from"], "arrive": arrive, "turned": True})


def passed(w, at, name, pos) -> None:
    """Where on the road one was last (its stretch tonight)."""
    _way(w, at, name, last_pos=pos)


def came_in(w, at, name, day, by, came_from) -> None:
    """In from the road on a day, by midday or nightfall, and from where (D4-67)."""
    _set(w, at, name, "arrived", day)
    _set(w, at, name, "arrived_by", by)
    _set(w, at, name, "came_from", came_from)


# ---------------------------------------------------------------------------------------------------------------------- one's own
def saw_home(w, at, name, seen) -> None:
    """The house as last seen at leaving (D4-35: not watched from afar): day, building, stock, condition, door."""
    _set(w, at, name, "home_seen", seen)


def guarded(w, at, name, day, bid) -> None:
    """Standing guard tonight, over a building or none (D4-74)."""
    _set(w, at, name, "guarded", {"day": day, "at": bid})


def minded_by(w, at, name, model) -> None:
    """The mind that speaks for one: a model, a bot, a person."""
    _set(w, at, name, "model", model)
