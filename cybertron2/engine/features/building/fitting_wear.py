"""A fitting's wear, building's own (moved from engine/wear.py, DA-24 QA-94; D4-103 phase 2; proposals/economic_calibration.md G; building_risks.md: capital has upkeep).

A fitting's row may carry `wear`: {life, count, mend} for wear by use (count "act": each act done at it; "inputs": the quantity of
inputs it works) or {years, mend} for wear by time (a share of the year, on the year clock). A worn fitting works at half: an act
there takes and gives half (a worn millstone grinds half the grain in the same work). Its mending technique (TECHNIQUES, yield kind
"mend") sets it right. The record is the building's `worn`: {fitting: {"used": n, "since": day mended}}. PHYSICS labour.wear false
turns it off (the engine before phase 2).
"""
from __future__ import annotations

from cybertron2.engine import packages as PKG
from cybertron2.engine.data import FITTINGS
from cybertron2.engine.features.building import state as BD


def fittings_worked(fittings) -> list:
    """The fittings an act wears: those it is done at and what they need to work (a water wheel turns the millstones)."""
    out = []
    for f in fittings:
        while f and f not in out:
            out.append(f)
            f = (FITTINGS.get(f) or {}).get("needs")
    return out


def wear_on(p) -> bool:
    return bool((p.get("labour") or {}).get("wear"))


def _rec(b, f) -> dict:
    return (b.get("worn") or {}).get(f) or {}


def is_worn(p, b, f, day, year) -> bool:
    wr = (FITTINGS.get(f) or {}).get("wear")
    if not wr or not wear_on(p):
        return False
    r = _rec(b, f)
    if wr.get("life") is not None and float(r.get("used", 0.0)) >= float(wr["life"]):
        return True
    if wr.get("years") is not None and day - int(r.get("since", b.get("built_day") or 0)) >= float(wr["years"]) * year:
        return True
    return False


def wear_factor(p, b, fittings, day, year) -> float:
    """What an act at these fittings of building b gives, as a share: half if any is worn."""
    return 0.5 if b is not None and any(is_worn(p, b, f, day, year) for f in fittings) else 1.0


def worn_words(p, b, fittings, day, year) -> str:
    bad = [f for f in fittings if is_worn(p, b, f, day, year)]
    if not bad:
        return ""
    return "; ".join(f"the {FITTINGS[f]['label'].replace('a ', '', 1).replace('an ', '', 1)} worn: half as much until mended "
                     f"({FITTINGS[f]['wear']['mend']})" for f in bad)


def wear_by_use(here, bid, fittings, inputs_qty) -> None:
    """An act done at these fittings: each fitting that wears by use counts it."""
    if not wear_on(here.p):
        return
    b = here.buildings()[bid]
    worn = dict(b.get("worn") or {})
    changed = False
    for f in fittings:
        wr = (FITTINGS.get(f) or {}).get("wear") or {}
        if wr.get("life") is None:
            continue
        r = dict(worn.get(f) or {})
        r["used"] = round(float(r.get("used", 0.0)) + (float(inputs_qty) if wr.get("count") == "inputs" else 1.0), 4)
        worn[f] = r
        changed = True
    if changed:
        here.apply("set", ref=("building", bid), field="worn", value=worn)


def mend_fitting(here, bid, f) -> str:
    b = here.buildings()[bid]
    worn = dict(b.get("worn") or {})
    was = is_worn(here.p, b, f, here.day, here.year_days())
    worn[f] = {"used": 0.0, "since": here.day}
    here.apply("set", ref=("building", bid), field="worn", value=worn)
    return "set right" if was else "seen to, though it was not yet worn"


# ---------------------------------------------------------------------------------------------------------------------- work at it
# Work done at a building's fittings, asked by the act in three calls, each where the act's steps put it (DA-25 item 1b): what the
# work gives before it is done, the wear it puts on them, and what a success leaves on them. `bid` None (work not at a building, or
# not at one here) and no fittings ask nothing of a building.
def _here(here, bid):
    return BD._rec(here, bid) if bid is not None and BD.exists(here, bid) else None


def work_at(here, bid, at) -> tuple:
    """Work at a building's fittings `at` (a technique's row's): (the share it gives, the share a worn fitting leaves, the words
    for a worn one). Half if any it wears is worn (D4-103), times each package's own rate on work there (`building.fitting_rate`: a
    mill's head of water)."""
    b, fits = _here(here, bid), fittings_worked(at)
    fac = wear_factor(here.p, b, fits, here.day, here.year_days()) if fits else 1.0
    worn_fac = fac
    for f in PKG.hook("building.fitting_rate") if b is not None else ():
        fac *= f(here, bid, fits)
    return fac, worn_fac, worn_words(here.p, b, fits, here.day, here.year_days()) if worn_fac < 1.0 else ""


def wore(here, bid, at, qty) -> None:
    """The wear of work at a building's fittings `at`, the inputs it worked `qty`: each fitting that wears by use counts it."""
    fits = fittings_worked(at)
    if _here(here, bid) is not None and fits and wear_on(here.p):
        wear_by_use(here, bid, fits, qty)


def worked(here, bid, at) -> None:
    """Work at a building's fittings `at` done: a pan boiled at its spring, for the pan's rim (5 §4b.5)."""
    if _here(here, bid) is not None and any(FITTINGS.get(f, {}).get("spring") for f in fittings_worked(at)):
        here.do(BD.boiled, bid)
