"""Forests (spec/environment/resources.md "Forests": D2-156): the woods package's code (QA-68).

A forest or scrub parcel holds three stocks: its trees (`wood`, in timber), young growth (`young`) and dead wood (`dead`), both in
firewood. The trees grow slowly toward their capacity and shed dead wood in proportion to their number; felling takes trees and
leaves brash as dead wood; young growth regrows fast but not while beasts are on the parcel; dead wood rots. Under 40% of its trees
a forest's cover turns to scrub. Fuel, counted in heat, is the fire's (engine/fuel.py).
"""
from __future__ import annotations

from cybertron2.engine.data import FORESTS
from cybertron2.engine import environment as EV
from cybertron2.engine.owners import parcels as PA
from cybertron2.engine.features.herding import api as HG
from cybertron2.engine.data import RESOURCES

KINDS = FORESTS["kinds"]


# ---------------------------------------------------------------------- seeding
def seed(cover: str, size: int, state: dict, year: float = 24.0) -> dict:
    """The forest stocks for a parcel from its world-file state: `wood: {kind, trees?: share standing, young?, dead?: shares}`, or an
    older world's `wood: {S, K, r}` read as its trees (young growth and dead wood in a copse's proportions); scrub with no wood
    state gets scrub's. Returns {key: {S, K, r, ...}} to merge into the parcel's resources."""
    w = state.get("wood")
    out = {}
    year = float(year)
    if isinstance(w, dict) and w.get("kind"):
        k = KINDS[w["kind"]]
        if k["trees"]:
            K = k["trees"] * size
            out["wood"] = {"S": round(K * float(w.get("trees", 1.0)), 4), "K": float(K), "r": k["grow"] / year, "kind": w["kind"]}
        for key in ("young", "dead"):
            K = k[key] * size
            out[key] = {"S": round(K * float(w.get(key, 1.0)), 4), "K": float(K), "r": k["regrow"] / year if key == "young" else 0.0}
        return out
    if isinstance(w, dict) and "K" in w:                                       # an older world: its trees as given
        c = KINDS["copse"]
        K = float(w["K"]) * float(RESOURCES["wood"].get("spec_unit", 1.0))   # its old timber in 25 kg ones (D2-288)
        out["young"] = {"S": round(K * c["young"] / c["trees"], 4), "K": round(K * c["young"] / c["trees"], 4), "r": c["regrow"] / year}
        out["dead"] = {"S": round(K * c["dead"] / c["trees"], 4), "K": round(K * c["dead"] / c["trees"], 4), "r": 0.0}
        return out
    if cover == "scrub":
        k = KINDS["scrub"]
        out["young"] = {"S": float(k["young"] * size), "K": float(k["young"] * size), "r": k["regrow"] / year}
        out["dead"] = {"S": float(k["dead"] * size), "K": float(k["dead"] * size), "r": 0.0}
    return out


def stocks(cover: str, size: int, state: dict, year: float) -> dict:
    """The woods' stocks on a parcel at a world's making (`place.stocks`): seeded from its state, which gives up a new world's
    `wood: {kind, ...}` (an older world's `wood: {S, K, r}` stays, read by the core as the trees' stock)."""
    out = seed(cover, size, state, year=year)
    if isinstance(state.get("wood"), dict) and state["wood"].get("kind"):
        state.pop("wood")
    return out



# ---------------------------------------------------------------------- the work
CALLED = {"dead": "dead wood", "young": "young growth"}                      # a stock missing, in words (the trees: "wood")


def ready(here, tech, t, key, p, d):
    """The woods' stocks as work meets them (`work.ready`): none on the parcel, or too little left to take (D2-156)."""
    if d not in ("wood", "young", "dead"):
        return None
    if d not in p["res"]:
        return f"there is no {CALLED.get(d, d)} at {p['name']}"
    if d == "wood":
        return f"there is no standing timber left in {p['name']}" if p["res"][d]["S"] <= 0.5 else None
    return f"there is no {CALLED[d]} left to take at {p['name']}" if p["res"][d]["S"] < 0.5 else None
def extra(w) -> None:
    """What felling leaves (`work.extra`): its branches as dead wood on the parcel (D2-156), a quarter of the timber got."""
    if w.tech == "fell" and w.got > 0:
        w.here.apply("add_res", parcel=w.key, key="dead", qty=round(w.got * float(FORESTS["brash"]), 2))


# ---------------------------------------------------------------------- the night
def trees_step(S, K, r, slow=1.0) -> float:
    """A night's growth of the trees (D2-156): logistic at their rate, slowed in winter. Pure: the engine and the capacity model."""
    return round(min(K, S + r * slow * S * (1 - S / K)), 4)


def young_step(S, K, r, slow=1.0) -> float:
    """A night's regrowth of young growth (D2-156): logistic from at least 5% of its capacity, slowed in winter."""
    return round(min(K, S + r * slow * max(S, 0.05 * K) * (1 - S / K)), 4)


def shed_a_night(trees, year) -> float:
    """Dead wood the trees shed a night, in firewood (D2-156)."""
    return FORESTS["shed"] / year * trees * FORESTS["per_timber"]


def dead_step(S, trees, year) -> float:
    """A night of dead wood: what the trees shed comes in, a share rots (D2-156)."""
    return round(max(0.0, S + shed_a_night(trees, year) - FORESTS["rot"] / year * S), 4)


def slow(p, res, ctx):
    """The trees' renewal rule (`slow`), run by the woods' night."""
    return trees_step(res["S"], res["K"], res["r"], ctx.get("slow", 1.0))


def young(p, res, ctx):
    """Young growth's renewal rule (`young`), run by the woods' night."""
    return young_step(res["S"], res["K"], res["r"], ctx.get("slow", 1.0))


def dead(p, res, ctx):
    """Dead wood's renewal rule (`dead`), run by the woods' night."""
    return dead_step(res["S"], ctx.get("trees", 0.0), ctx.get("year", 32.0))


def night_part(n) -> None:
    """The woods' part of the night (`night`), right after the core's growth."""
    night(n.w)


def night(w) -> list:
    """Each night: trees grow, young growth regrows where no beasts are, trees shed dead wood and it rots, a gale throws trees; a
    forest thinned under 40% of its trees turns to scrub (and back above it). Returns the parcels whose cover changed."""
    year = float(w.year_days())
    from cybertron2.engine import night as NI, renewal as RN
    slow = float(w.p["regrow_winter"]) if NI.slow_season(w.calendar()["season"]) else 1.0
    gale_at = {}                                                                # the gale where each wood stands (D4-109)
    grazed = {pid for _, _, pid in HG.grazing_at(w)}                           # parcels with beasts on them (herding's query)
    changed = []
    for pid, par in w.s["parcels"].items():
        res = par["res"]
        t, y, d = res.get("wood"), res.get("young"), res.get("dead")
        node = par["node"]
        tS = t["S"] if t else None
        if t and t["K"] > 0:
            tS = RN.RULES["slow"](w.p, t, RN.context(w, par, slow=slow))
        if y and y["K"] > 0 and pid not in grazed:
            yS = RN.RULES["young"](w.p, y, RN.context(w, par, slow=slow))
            if yS != y["S"]:
                PA.stands(w, node, pid, "young", yS)
        gale = gale_at.setdefault(node, EV.weather(w, node) == "gale")
        if d is not None:
            dS = RN.RULES["dead"](w.p, d, RN.context(w, par, trees=tS if t else 0.0, year=year))
            if t and gale:
                down = tS * FORESTS["gale"]
                tS = round(tS - down, 4)
                dS = round(dS + down * FORESTS["per_timber"], 4)
            if dS != d["S"] or max(d["K"], dS) != d["K"]:
                PA.dead_wood(w, node, pid, dS)
        if t and tS != t["S"]:
            PA.stands(w, node, pid, "wood", tS)
        if t and t["K"] > 0 and par["cover"] in ("forest", "scrub") and t.get("kind") != "scrub":
            share = t["S"] / t["K"]
            if par["cover"] == "forest" and share < FORESTS["scrub_below"]:
                PA.became(w, node, pid, "scrub", was="forest")
                changed.append(pid)
            elif par["cover"] == "scrub" and par.get("was") == "forest" and share >= FORESTS["scrub_below"] + 0.05:
                PA.became(w, node, pid, "forest")
                changed.append(pid)
    return changed


def brash(w, parcel, timber) -> None:
    """Felling leaves its branches as dead wood: 1 firewood a timber (D2-156)."""
    if w.s["parcels"][parcel]["res"].get("dead") is not None and timber > 0:
        w.apply("add_res", w.s["parcels"][parcel]["node"], parcel=parcel, key="dead", qty=float(FORESTS["brash"]) * timber)
