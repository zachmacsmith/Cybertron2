"""Forests (spec/environment/resources.md "Forests": D2-156): the woods package's code (QA-68).

A forest or scrub parcel holds three stocks: its trees (`wood`, in timber), young growth (`young`) and dead wood (`dead`), both in
firewood. The trees grow slowly toward their capacity and shed dead wood in proportion to their number; felling takes trees and
leaves brash as dead wood; young growth regrows fast but not while beasts are on the parcel; dead wood rots. Under 40% of its trees
a forest's cover turns to scrub. Fuel, counted in heat, is the fire's (engine/fuel.py).
"""
from __future__ import annotations

from cybertron2.engine.data import FORESTS, PHYSICS
from cybertron2.engine.owners import parcels as PA
from cybertron2.engine.features.herding import api as HG
from cybertron2.engine.data import RESOURCES
from cybertron2.engine.features.weather import api as EV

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


def dead_step(S, trees, year, slow=1.0) -> float:
    """A night of dead wood: what the trees shed comes in, a share rots (D2-156), slower in winter as growth is (QA-89)."""
    return round(max(0.0, S + shed_a_night(trees, year) - FORESTS["rot"] * slow / year * S), 4)


def slow(p, res, ctx):
    """The trees' renewal rule (`slow`), run by the woods' night."""
    return trees_step(res["S"], res["K"], res["r"], ctx.get("slow", 1.0))


def young(p, res, ctx):
    """Young growth's renewal rule (`young`), run by the woods' night."""
    return young_step(res["S"], res["K"], res["r"], ctx.get("slow", 1.0))


def dead(p, res, ctx):
    """Dead wood's renewal rule (`dead`), run by the woods' night."""
    return dead_step(res["S"], ctx.get("trees", 0.0), ctx.get("year", 32.0), ctx.get("slow", 1.0))


def night_part(n) -> None:
    """The woods' part of the night (`night`), right after the core's growth."""
    night(n.w)


def night(w) -> list:
    """Each night: trees grow, young growth regrows where no beasts are, trees shed dead wood and it rots, a gale throws trees; a
    forest thinned under 40% of its trees turns to scrub (and back above it). Returns the parcels whose cover changed."""
    year = float(w.year_days())
    from cybertron2.engine import renewal as RN
    pace = float(w.p["regrow_winter"]) if RN.slow_season(w.calendar()["season"]) else 1.0
    gale_at = {}                                                                # the gale where each wood stands (D4-109)
    grazed = {pid for _, _, pid in HG.grazing_at(w)}                           # parcels with beasts on them (herding's query)
    changed = []
    for pid, par in w.s["parcels"].items():
        res = par["res"]
        t, y, d = res.get("wood"), res.get("young"), res.get("dead")
        node = par["node"]
        tS = t["S"] if t else None
        if t and t["K"] > 0:
            tS = slow(w.p, t, EV.stock_context(w, par, slow=pace))
        if y and y["K"] > 0 and pid not in grazed:
            yS = young(w.p, y, EV.stock_context(w, par, slow=pace))
            if yS != y["S"]:
                PA.stands(w, node, pid, "young", yS)
        gale = gale_at.setdefault(node, EV.weather(w, node) == "gale")
        if d is not None:
            dS = dead(w.p, d, EV.stock_context(w, par, trees=tS if t else 0.0, year=year, slow=pace))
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


# ---------------------------------------------------------------------- the projection (the tools)
# What a stand gives a year at its best steady take, by these night rules: the capacity model's fuel asks year_take alone
# (DA-25 item 4).
def _msy(step, K):
    best = 0.0
    for i in range(1, 200):
        S = K * i / 200
        best = max(best, step(S) - S)
    return best


def year_take(res: dict, seasons: list, year: float) -> dict:
    """A parcel's woods over a year of these seasons, night by night: {dead, young, trees} a year at the best steady take (dead wood
    as the trees shed it and young growth in firewood, trees in timber), and `standing`, the stocks there now ({trees, young, dead},
    each only where the parcel has it)."""
    from cybertron2.engine import renewal as RN   # inside: renewal loads the packages, which load the woods
    slow = [float(PHYSICS["regrow_winter"]) if RN.slow_season(s_) else 1.0 for s_ in seasons]
    t, y, d = res.get("wood"), res.get("young"), res.get("dead")
    out = {"dead": 0.0, "young": 0.0, "trees": 0.0, "standing": {}}
    if t and float(t["K"]) > 0:
        trees = float(t["S"])
        out["dead"] = len(seasons) * shed_a_night(trees, year)
        K, r = float(t["K"]), float(t["r"])
        out["trees"] = sum(_msy(lambda S, k=k: trees_step(S, K, r, k), K) for k in slow)
        out["standing"]["trees"] = trees
    if y and float(y["K"]) > 0:
        K, r = float(y["K"]), float(y["r"])
        out["young"] = sum(_msy(lambda S, k=k: young_step(S, K, r, k), K) for k in slow)
        out["standing"]["young"] = float(y["S"])
    if d:
        out["standing"]["dead"] = float(d["S"])
    return out
