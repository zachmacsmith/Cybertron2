"""The wild package's nightly renewal (the `renewal`, `renewal_context` and `renewal_after` slots): the shallows (u1 §2; D2-317) and
wild willow (u3 §1.1)."""
from __future__ import annotations


def shallows(p, res, ctx):
    """The shallows of a water or fen parcel (u1 §2; D2-317): logistic toward K at the season's rate on the year clock, with a
    stripped margin's refill; nothing on a night the parcel is iced (`iced` in the context)."""
    from cybertron2.wild import water as WT
    return WT.renew(res, ctx.get("season"), bool(ctx.get("iced")))


def willow(p, res, ctx):
    """Wild willow's rods (u3 §1.1): a yearly crop on the stools, back to its K on the first night of spring and not before; summer
    cutting lowers K (verbs), which comes back a tenth of the loss each spring."""
    from cybertron2.wild import willow as WI
    return WI.renew(res, ctx)


def shallows_context(w, pid, season) -> dict:
    """None under ice (u1 §4)."""
    from cybertron2.wild import water as WT
    return {"iced": WT.iced(w, pid)}


def willow_context(w, pid, season) -> dict:
    """The rods' year (u3 §1.1): the first night of spring, and whether beasts graze the parcel."""
    return {"first_spring": season == "spring" and int(w.calendar()["day"]) == 1,
            "grazed": any(h.get("parcel") == pid and int(h.get("count", 0)) > 0 for h in w.s["herds"].values())}


def willow_after(w, par, pid, key, r, extra) -> None:
    """The stools' K back each spring (u3 §1.1)."""
    if extra.get("first_spring"):
        from cybertron2.wild import willow as WI
        if WI.spring_K(r) != r["K"]:
            w.apply("set_res", par["node"], parcel=pid, key=key, fields={"K": WI.spring_K(r)})
