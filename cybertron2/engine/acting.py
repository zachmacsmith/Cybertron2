"""The act mechanics shared by the verbs and the packages' acts (W-112): whom an act is for and from whose store, the craft one
must know, inputs drawn from hands and stores, a building act's work and its day at the site. Public, so a package's acts use them
without reaching into verbs.py."""
from __future__ import annotations

import math

from cybertron2.engine import knowledge as KN
from cybertron2.engine.data import SELF_NAMES, TECHNIQUES
from cybertron2.engine.here import Refused, show
from cybertron2.engine.owners import goods as GO


def qty(x, default=1.0) -> float:
    """An act's quantity argument as a positive number (`default` when it is not given); a refusal otherwise."""
    if x is None:
        return default
    try:
        q = float(x)
    except (TypeError, ValueError):
        raise Refused("qty must be a number", code="unclear")
    if q <= 0:
        raise Refused("qty must be positive", code="unclear")
    return q


def names(x) -> list:
    """People named in an act's "with": a list, or words joined by commas or "and"."""
    if isinstance(x, (list, tuple)):
        return [str(v).strip() for v in x if str(v).strip()]
    return [v.strip() for v in str(x or "").replace(" and ", ",").split(",") if v.strip()]


STRUCTURE_WORDS = {"wattle": "wattle", "wattle and daub": "wattle", "timber": "timber", "wood": "timber", "wooden": "timber",
                   "stone": "stone", "masonry": "stone"}


def party_of(here, x):
    """Whom an act is done for (D2-37): a person here, or a household (its own name, or 'my household')."""
    s = str(x or "").strip()
    low = s.lower()
    if low in SELF_NAMES["home"]:                                             # one's own words for it (data.SELF_NAMES)
        hh = here.household()
        if not hh:
            raise Refused("you belong to no household", code="not_allowed")
        return hh
    who = here.person(s)
    if who:
        return who
    for iid, h in here.households().items():
        if low in (iid.lower(), iid.lower() + "s", h["name"].lower(), h["name"].lower().removeprefix("the ")):
            return iid
    raise Refused(f"there is no one called {s!r} to act for", code="not_here")


def source(here, party, out):
    """A party's store as a source of inputs: only if one may take from it, or works for the party (D2-37, D2-38)."""
    if out == here.hands or not out.startswith("stock:"):
        return None
    return out if (here.may_take(out) or here.works_for(party)) else None


def need_craft(mind, tech) -> str:
    lvl = KN.level(mind, tech)
    if lvl is None:
        raise Refused(f"{KN.label(tech)} is not among your crafts: you have never learned it", code="unknown")
    if lvl == "aware":
        raise Refused(f"you know of {KN.label(tech)}, but have no idea how it is done (watch someone, ask to be taught, or have it explained)", code="not_able")
    return lvl


def consume(here, needs: dict, mult=1.0, extra=None):
    """Take inputs from what one carries, then from stores here one may take from (or a party's, acting for it)."""
    order = [here.hands] + ([extra] if extra and extra != here.hands else []) + [c for c in here.takeable() if c not in (here.hands, extra)]
    needs = KN.pick_inputs(here, needs, mult, extra)
    for item, q in needs.items():                                            # all or nothing: check before taking any
        have = KN.available(here, item, extra=extra)
        if have + 1e-9 < q * mult:
            raise Refused(f"it needs {q * mult:g} {item}; you have {show(have)} to hand" + short_note(here, item), code="short")
    for item, q in needs.items():                                            # from hands, a store, or what lies at its door (D4-89),
        need = round(q * mult, 6)                                            # less what the book holds back (u6 §4 moment 3)
        got, took = here.do(GO.use_up, order, [item], need, free=here.free, why="used")
        for cid, _, take in took:
            if cid != here.hands:
                drawn(here, cid, item, take)
        if need - got > 1e-6:
            raise Refused(f"it needs {q * mult:g} {item}", code="short")


def short_note(here, item) -> str:
    """Why a good is short: who else drew it from the stores one shares today, and where it comes from (D4-95)."""
    mine = set(here.takeable())
    took = {}
    try:
        drawn = here.today().get("drawn") or []
    except KeyError:
        drawn = []
    for d in drawn:
        if d["item"] == item and d["cid"] in mine and d["by"] != here.name:
            took[d["by"]] = took.get(d["by"], 0.0) + d["qty"]
    out = ""
    if took:
        out += "; " + ", ".join(f"{who} took {show(q)} from the store today" for who, q in took.items())
    src = next((t for t, d in TECHNIQUES.items() if isinstance(d.get("gives"), dict) and item in d["gives"] and d.get("inputs")), None)
    if src:                                                                    # where it comes from: the recipe that makes it
        out += f"; {item} is made by {KN.label(src)}"
    return out


def drawn(here, cid, item, q) -> None:
    """Who drew what from a store today, so the next one who finds it gone is told by whom (D4-95)."""
    try:
        today = here.today()
    except KeyError:                                                           # outside a day (a test, a tool): nothing to tell later
        return
    today.setdefault("drawn", []).append({"by": here.name, "cid": cid, "item": item, "qty": round(q, 2)})


def build_units(left, sk, ym=1.0) -> int:
    """A build act's units (D2-324; u7 §5.4): what is left of the work at one's skill, at least 1 and at most 2."""
    return max(1, min(2, math.ceil(float(left) / max(1e-9, float(sk) * float(ym)) - 1e-9)))


def build_act(here, mind, tech, left):
    """One act on a work (D2-324, u7 §5.2): its units (what is left, 1 or 2), the work it puts in (units x skill), and its practice
    (every act counts its units, not only the finishing one)."""
    sk, ym = KN.skill(mind, tech), here.can().work
    n = build_units(left, sk, ym)
    KN.tried(here, mind, tech, True, units=n)
    return round(n * sk * ym, 2)


def at_work(here, bid):
    """Building work, writing: a day's work at the building (its parcel: presence, glimpses, the day's route)."""
    here.today()["worked"].setdefault(here.name, []).append(bid)


def meals(food) -> str:
    """Food in meals, as people say it: a mouthful, a quarter or half a meal, else about n meals (L-179, W-111: at least "1 meal"
    had read 0.1 kg of small fish as a meal)."""
    f = float(food)
    if f < 0.1:
        return "hardly a mouthful"
    if f < 0.375:
        return "about a quarter of a meal"
    if f < 0.75:
        return "about half a meal"
    n = max(1, round(f))
    return f"about {n} meal{'s' if n != 1 else ''}"


# ---------------------------------------------------------------------------------------------------------------------- set
