"""The wild package's nightly renewal (the `renewal` slot: a record per rule): the shallows (u1 §2; D2-317) and
wild willow (u3 §1.1)."""
from __future__ import annotations
from cybertron2.engine.owners import parcels as PA
from cybertron2.engine.features.wild import water as WT
from cybertron2.engine.features.wild import willow as WI


def shallows(p, res, ctx):
    """The shallows of a water or fen parcel (u1 §2; D2-317): logistic toward K at the season's rate on the year clock, with a
    stripped margin's refill; nothing on a night the parcel is iced (`iced` in the context)."""
    return WT.renew(res, ctx.get("season"), bool(ctx.get("iced")))


def willow(p, res, ctx):
    """Wild willow's rods (u3 §1.1): a yearly crop on the stools, back to its K on the first night of spring and not before; summer
    cutting lowers K (verbs), which comes back a tenth of the loss each spring."""
    return WI.renew(res, ctx)


def shallows_context(w, pid, season) -> dict:
    """None under ice (u1 §4)."""
    return {"iced": WT.iced(w, pid)}


def willow_context(w, pid, season) -> dict:
    """The rods' year (u3 §1.1): the first night of spring, and whether beasts graze the parcel."""
    return {"first_spring": season == "spring" and int(w.calendar()["day"]) == 1,
            "grazed": any(h.get("parcel") == pid and int(h.get("count", 0)) > 0 for h in w.s["herds"].values())}


def willow_after(w, par, pid, key, r, extra) -> None:
    """The stools' K back each spring (u3 §1.1)."""
    if extra.get("first_spring"):
        if WI.spring_K(r) != r["K"]:
            PA.at_most(w, par["node"], pid, key, WI.spring_K(r))
