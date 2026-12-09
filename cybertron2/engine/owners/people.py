"""The people's owner (DA-20): a person's record (s["people"][name]) apart from the body's fields (engine/owners/body.py), which
are a facet: where one is and the road one is on (setting out, the way, coming in), one's partner, and the fields that are the
person's own (the house as last seen, a guard kept, the mind that speaks for one). A change to a person goes through here. Death
and birth, which change the body, goods, remains, household and what one knows at once, are world.p_die's and p_born's until those
owners meet (milestone 6). A leaf: it knows the store only.

`at` is the person's place (w.place_of(("person", name))): the node, or the road.
"""
from __future__ import annotations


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
