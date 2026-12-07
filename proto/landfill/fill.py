"""Prototype (W-114): a world stated as facts about its places, met by choosing sites, and where no site can meet a fact, by a local
land control point (a primitive added near the best site, the land rebuilt). Outside the generator: it calls landgen's land build
(physical.build) and its site score, and changes nothing in cybertron2/.

A statement has a strength (proposals/generator_fill_repair.md §1):
- must: met, or refused by name;
- lean: a weight on the site's score, never refused.

Facts are compiled to masks: the cells where a village site would meet them (within the reach a village works, `field_km`).
"""
from __future__ import annotations

import copy
import hashlib
import math

import numpy as np

from cybertron2.landgen import field as F, macro as M, physical as P, settle as ST, vocab as V

TN = P.TERRAIN_NAMES


def _key(*parts) -> float:
    h = hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()
    return int(h[:12], 16) / float(16 ** 12)


# ---------------------------------------------------------------------------------------------------------- the facts
def _near(L, src, km):
    """Cells within km of any src cell (octile steps)."""
    steps = max(1, int(math.ceil(km / L.g.km)))
    _, d = P._spread(L.g, src, np.ones(L.g.shape), steps, how="near")
    return d * L.g.km <= km


def _count_within(L, mask, km):
    k = max(1, int(round(km / L.g.km)))
    return F.box_mean(mask.astype(float), k) * (2 * k + 1) ** 2


def _terr(L, *names):
    return np.isin(L.terrain, [TN.index(n) for n in names])


def reach(L):
    return float(L.conf["field_km"])


def fact_mask(L, fact: str) -> np.ndarray:
    """Where a village site meets the fact. Facts are the words a world would state, each tied to a livelihood's `fits`
    (engine/livelihoods.py ROWS) or a place word of the generator (settle._pin_mask)."""
    R = reach(L)
    if fact == "on big river":                       # settle._pin_mask's `on: big river`: beside the large river itself
        return _near(L, (L.river >= 3) & ~L.lake, 0.6)
    if fact == "on river":
        return _near(L, (L.river >= 2) & ~L.lake, 0.6)
    if fact == "fishes":                             # fisher: covers water, best "a river with runs"
        return _near(L, ((L.river >= 2) | L.lake) & ~L.sea, R * 0.6) | (L.c < 1.0)
    if fact == "by the sea":
        return L.c < 1.5
    if fact == "salt marsh":                         # salter: covers saltmarsh (the brine spring is placed on open ground, always met)
        return _count_within(L, _terr(L, "saltmarsh"), R) >= 8
    if fact == "copper":                             # smith: the ore within the reach a mine needs (settle: 0.9 field_km)
        return _near(L, L.ore, 0.9 * R)
    if fact == "stone":
        return _near(L, _terr(L, "hills", "rock", "chalk down"), 0.9 * R)
    if fact == "in the hills":                       # settle: terrain hills near (box mean over 6 cells > 0.3)
        return F.box_mean(_terr(L, "hills").astype(float), 6) > 0.3
    if fact == "fen":                                # basket maker, fowler: covers fen
        return _count_within(L, _terr(L, "fen"), R) >= 25
    if fact == "downs":                              # herder on open grazing: chalk down, upland pasture, moor
        return _count_within(L, _terr(L, "chalk down", "upland pasture", "moor"), R) >= 60
    if fact == "woods":                              # woodsman, hunter: covers forest
        return _count_within(L, L.cover == "forest", R) >= 80
    if fact == "mill site":                          # miller: settle's `has: mill site`
        return _near(L, (L.river >= 2) & (L.slope >= 0.6), 0.9)
    if fact == "lake":
        return _near(L, ST.lakes(L, {}), 0.6)
    raise KeyError(fact)


LEAN = {"rich soil": lambda L: np.clip((F.box_mean(L.fert, 5) - 1.0) * 4, -1, 1)}   # a weight, not a must (richness is W-38's lever)

# the facts a local control point can make, and those only the region can (a sea is a side of the window)
REGION_ONLY = {"by the sea"}


# ---------------------------------------------------------------------------------------------------------- the land
def land(conf: dict, seed: int, prims: list):
    """The physical layers from the primitives. Primitives of kind 'tarn' (a lake of a stated area: an outcome primitive, prototyped
    here) are not macro.py's: they are applied to the elevation in real space, after the shapes, through `_elevation`."""
    g = F.grid(seed, conf["size_km"], conf["km"])
    global _TARNS
    _TARNS = [p for p in prims if p["kind"] == "tarn"]
    try:
        return P.build(conf, g, copy.deepcopy([p for p in prims if p["kind"] != "tarn"]))
    finally:
        _TARNS = []


_TARNS: list = []
TARN_LEVEL_PCT = 15
_ELEVATION = P.elevation


def _elevation(g, conf, mf):
    """The elevation, with each tarn cut in: a bowl of the stated area below a water level, and a rim round it at least 2 m above
    the level, so the hollow fills to the rim and no further (W-54 fault 9: the lake primitive digs a bowl and the water finds its
    own spill, which gave nothing or 10 to 49 km2). The level is the 40th percentile of the ground round the rim, so the rim is
    raised on the low side only (a dam of moraine, a bank) and the bowl is cut on the high side. Records its rim and cut."""
    h = _ELEVATION(g, conf, mf)
    for t in _TARNS:
        x0, y0 = t["at_km"]
        r = math.sqrt(float(t["area_km2"]) / math.pi)
        d = np.hypot(g.x - x0, g.y - y0) / r * (1 + 0.12 * F.fbm(g.seed, "tarn" + t["name"], g.x, g.y, max(0.5, r), octaves=2))
        inside = d < 1.0
        ring = (d >= 1.0) & (d < 1.0 + 0.6 / r)
        # at or above any water standing round it already (a hollow beside it that fills higher would join it, and the whole would
        # not be a lake the land allows, so the engine drains both)
        Z0, _, _ = P.flood(g, h, P._sea(g, h, conf["sea_level"], mf))
        # a scoop, not a bank: the level near the low end of the ground round it (its 15th percentile), so the bowl is cut and only
        # the lowest gaps of the rim are banked; standing water beside it (a hollow that floods higher) is banked off where it
        # touches. Tried first with the level at the 40th percentile and above all the water round it: the rim was raised nearly
        # all round (96% of it, 20 m at its highest, median), a reservoir on a bank (battery, 7 Dec)
        level = max(float(np.percentile(h[ring], TARN_LEVEL_PCT)), conf["sea_level"] + 12.0)
        h0 = h.copy()
        # the raw land is pitted almost everywhere before the engine breaches it, so 'standing water' read from it is mostly not
        # water; the rim need only stay shallower than a lake's depth (lake_m) under whatever fills beside it, so the hollow beside
        # it and the tarn are two hollows, not one
        h = np.where(ring, np.maximum(h, level + 1.5), h)
        h = np.where(ring, np.maximum(h, Z0 - float(conf["lake_m"]) + 0.5), h)
        h = np.where(inside, np.minimum(h, level - 5.0 - 4.0 * (1 - np.clip(d, 0, 1) ** 2)), h)
        mf["laid_lake"] = mf["laid_lake"] | inside
        mf["lake_ok"] = mf["lake_ok"] | inside
        t["_rim_raised_m"] = round(float((h - h0)[ring].max()), 1)
        t["_rim_raised_share"] = round(float(((h - h0)[ring] > 1.0).mean()), 2)   # the share of the rim raised (a dam, a bank)
        t["_cut_m"] = round(float((h0 - h)[inside].max()), 1)
    return h


P.elevation = _elevation


def base_conf(configuration: str, seed: int) -> tuple[dict, list]:
    conf = dict(V.DEFAULTS)
    conf["configuration"] = configuration
    return conf, M.primitives(conf)


# ---------------------------------------------------------------------------------------------------------- sites
def candidates(L, place: dict, score: np.ndarray, key: str, k=40, sep_km=3.0):
    """A place's candidate sites: cells meeting its musts, best score first (lean weights added, keyed jitter for ties), thinned to
    one in sep_km so the list is a spread of distinct sites."""
    m = np.isfinite(score)
    for f in place.get("must", []):
        m &= fact_mask(L, f)
    if not m.any():
        return []
    s = score.copy()
    for w in place.get("lean", []):
        s = s + 2.0 * LEAN[w](L)
    idx = np.flatnonzero(m.ravel())
    jit = np.array([_key(key, i) for i in idx]) * 0.05
    order = idx[np.argsort(-(s.ravel()[idx] + jit), kind="stable")]
    out = []
    for i in order:
        r, c = divmod(int(i), L.g.nx)
        x, y = L.g.x[r, c], L.g.y[r, c]
        if all(math.hypot(x - a, y - b) >= sep_km for _, _, a, b in out):
            out.append((r, c, x, y))
            if len(out) >= k:
                break
    return out


def match(L, places: dict, spacing_km: float, pairs: list, limit=20000):
    """Sites for every place at once: fewest candidates first, backtracking on conflict (spacing between all, and pair facts).
    Returns ({place: (r, c)}, None) or (None, why)."""
    score = ST.site_score(L)
    cands = {n: candidates(L, p, score, n) for n, p in places.items()}
    empty = [n for n, cs in cands.items() if not cs]
    if empty:
        return None, {"alone": empty}
    order = sorted(places, key=lambda n: (len(cands[n]), n))
    pos, sites = {}, {}
    steps = [0]

    def ok(n, xy):
        for m, (a, b) in pos.items():
            d = math.hypot(xy[0] - a, xy[1] - b)
            if d < spacing_km:
                return False
            for (p, q, lo, hi) in pairs:
                if {p, q} == {n, m} and not (lo <= d <= hi):
                    return False
        return True

    def dfs(i):
        if i == len(order):
            return True
        n = order[i]
        for r, c, x, y in cands[n]:
            steps[0] += 1
            if steps[0] > limit:
                return False
            if ok(n, (x, y)):
                pos[n] = (x, y)
                sites[n] = (r, c)
                if dfs(i + 1):
                    return True
                del pos[n]
                del sites[n]
        return False

    if dfs(0):
        return sites, None
    return None, {"together": order, "steps": steps[0]}


# ---------------------------------------------------------------------------------------------------------- land repair
_WARP = {}


def _frac(L, r, c):
    """A cell's place in the shapes' bent space (macro.compose warps the window by noise), so a primitive laid there lands on the
    cell. The warp depends only on the seed and the grid."""
    key = (L.g.seed, L.g.nx)
    if key not in _WARP:
        mf = M.compose(L.g, [])
        _WARP[key] = (mf["px"], mf["py"])
    px, py = _WARP[key]
    return [float(px[r, c]), float(py[r, c])]


def _downstream(L, r, c, every_km=4.0, max_pts=8):
    """Points down the land's own drainage from (r, c) to its outlet."""
    pts, i, n, acc_km = [], r * L.g.nx + c, 0, 0.0
    last = (r, c)
    while L.recv[i] >= 0 and n < 3000:
        j = int(L.recv[i])
        rr, cc = divmod(j, L.g.nx)
        acc_km += L.g.km * (1.414 if (rr != last[0] and cc != last[1]) else 1.0)
        last = (rr, cc)
        if acc_km >= every_km:
            pts.append((rr, cc))
            acc_km = 0.0
            if len(pts) >= max_pts:
                break
        i, n = j, n + 1
    if not pts or pts[-1] != last:
        pts.append(last)
    return pts


def _upstream(L, r, c, km=10.0):
    """Up the main stem (the neighbour draining most into it) about km; where the stem gives out, on uphill in a straight line."""
    nx = L.g.nx
    recv = L.recv
    acc = L.acc.ravel()
    i, walked = r * nx + c, 0.0
    up = {}
    for j in np.flatnonzero(recv >= 0):
        up.setdefault(int(recv[j]), []).append(int(j))
    while walked < km:
        ups = up.get(i)
        if not ups:
            break
        i = max(ups, key=lambda k: acc[k])
        walked += L.g.km
    rr, cc = divmod(i, nx)
    if walked < km * 0.5:
        gy, gx = np.gradient(L.h)
        dx, dy = gx[rr, cc], gy[rr, cc]
        n = math.hypot(dx, dy) or 1.0
        step = (km - walked) / L.g.km
        rr = int(np.clip(rr + dy / n * step, 2, L.g.ny - 3))
        cc = int(np.clip(cc + dx / n * step, 2, L.g.nx - 3))
    return rr, cc


def control_point(L, fact: str, r: int, c: int, name: str, size: float = 1.0) -> list:
    """The primitives that make `fact` true near the site (r, c), shaped by the land that is there. Returns primitives to append."""
    g = L.g
    at = _frac(L, r, c)
    R = reach(L)
    km = lambda d: d / g.size_km
    dist_from = lambda: np.hypot(g.x - g.x[r, c], g.y - g.y[r, c])
    if fact in ("on big river", "on river", "fishes", "mill site"):
        # the land's own drainage through the site, given the water of a river arriving from beyond the window
        flow = "large" if fact == "on big river" else "medium"
        ur, uc = _upstream(L, r, c, 12.0)
        down = _downstream(L, r, c)
        through = [_frac(L, ur, uc), at] + [_frac(L, a, b) for a, b in down]
        return [{"kind": "river", "name": name, "through": through, "flow": flow}]
    if fact in ("by the sea", "salt marsh"):
        if not L.sea.any():                                  # no sea in the window: only a coast makes it (a region's change, global)
            x, y = g.x[r, c], g.y[r, c]
            side, d = min((("west", x), ("east", g.size_km - x), ("south", y), ("north", g.size_km - y)), key=lambda t: t[1])
            return [{"kind": "coast", "name": name, "side": side, "at": float(np.clip((d - 0.6) / g.size_km, 0.04, 0.45))}]
        sea = np.argwhere(L.sea)
        i = int(np.argmin(np.hypot(g.x[sea[:, 0], sea[:, 1]] - g.x[r, c], g.y[sea[:, 0], sea[:, 1]] - g.y[r, c])))
        sr, sc = map(int, sea[i])
        d = math.hypot(g.x[sr, sc] - g.x[r, c], g.y[sr, sc] - g.y[r, c])
        # a tidal creek from the sea to the site: its banks are mudflat and saltmarsh (macro.py's tidal inlet). Not a fen: the fen
        # system wins the terrain there, and a fen is not a saltmarsh (tried 7 Dec)
        return [{"kind": "inlet", "name": name, "from": _frac(L, sr, sc), "to": at, "width": km(0.4 * size), "tidal": True}]
    if fact == "copper":
        hilly = _terr(L, "hills", "upland pasture", "rock") | (L.slope > 4)
        cand = (dist_from() < 0.8 * R) & hilly & ~L.sea & ~L.lake
        out = []
        if cand.any():
            pts = np.argwhere(cand)
            rr, cc = map(int, pts[np.argmin(np.hypot(pts[:, 0] - r, pts[:, 1] - c))])
        else:                                                 # no slope in reach: a knoll, and the ore on it
            rr, cc = int(np.clip(r + 1.6 / g.km, 2, g.ny - 3)), c
            out.append({"kind": "massif", "name": name + "_knoll", "at": _frac(L, rr, cc), "r": km(1.5), "height": 90})
        x0, y0 = _frac(L, rr, cc)
        out.append({"kind": "ore", "name": name, "box": [x0 - km(0.8), y0 - km(0.8), x0 + km(0.8), y0 + km(0.8)]})
        return out
    if fact in ("stone", "in the hills"):
        rr = int(np.clip(r + (1.4 if fact == "stone" else 0.0) / g.km, 2, g.ny - 3))
        return [{"kind": "massif", "name": name, "at": _frac(L, rr, c), "r": km((2.0 if fact == "stone" else 3.0) * size),
                 "height": (120 if fact == "stone" else 220) * size}]
    if fact == "fen":
        win = dist_from() < 0.7 * R
        low = np.where(win & ~L.sea & ~L.lake, L.h, np.inf)
        rr, cc = np.unravel_index(int(np.argmin(low)), low.shape)
        return [{"kind": "fen", "name": name, "at": _frac(L, rr, cc), "r": km(1.6)}]
    if fact == "downs":
        x0, y0 = at
        return [{"kind": "geology", "name": name, "texture": "chalk", "box": [x0 - km(3), y0 - km(3), x0 + km(3), y0 + km(3)]},
                {"kind": "massif", "name": name + "_rise", "at": at, "r": km(3.0), "height": 90}]
    if fact == "woods":
        x0, y0 = at
        return [{"kind": "wild", "name": name, "box": [x0 + km(0.6), y0 - km(2.2), x0 + km(4.4), y0 + km(2.2)]}]
    if fact == "lake":
        # a tarn of a stated area (2 km2, more on a second try), its centre on the lowest ground just beyond its own radius from the
        # site, so the site is on its shore; in real space (it is applied after the shapes' warp)
        area = 2.0 * size
        rad = math.sqrt(area / math.pi)
        # the centre where the ground across the lake is flattest (least relief over its disc), so the rim to raise and the bowl to
        # cut are least: a lake on a slope needs a dam
        dd = dist_from()
        band = (dd >= rad + 0.2) & (dd <= rad + 0.5) & ~L.sea & (L.river < 2) & (L.c > rad + 1.0)
        if not band.any():
            band = (dd >= rad + 0.2) & (dd <= rad + 0.5)
        best, rr, cc = np.inf, r, c
        step = max(1, int(round(0.3 / g.km)))
        for i, j in zip(*np.nonzero(band)):
            if (i + j) % step:
                continue
            disc = np.hypot(g.x - g.x[i, j], g.y - g.y[i, j]) < rad + 0.3
            relief = float(np.ptp(L.h[disc])) + 0.01 * float(L.h[i, j])
            if relief < best:
                best, rr, cc = relief, int(i), int(j)
        return [{"kind": "tarn", "name": name, "at_km": [float(g.x[rr, cc]), float(g.y[rr, cc])], "area_km2": area}]
    raise KeyError(fact)


def closeness(L, fact: str) -> np.ndarray:
    """How near the land at each cell comes to holding the fact (higher is nearer): a control point goes where the least must change
    (the lowest coast for a saltmarsh, the biggest stream for a river, the hilliest ground for a seam)."""
    g = L.g
    R = reach(L)
    k = max(1, int(round(R / g.km)))
    if fact in ("on big river", "on river", "fishes", "mill site"):
        return np.log1p(F.box_mean(L.acc, 4))
    if fact in ("by the sea", "salt marsh"):
        low = F.box_mean(np.where(L.c < 3, -L.h, -200.0), k)
        return -np.minimum(L.c, 30.0) + (low / 20.0 if fact == "salt marsh" else 0.0)
    if fact == "copper":
        return F.box_mean((_terr(L, "hills", "upland pasture", "rock") | (L.slope > 4)).astype(float), k)
    if fact in ("stone", "in the hills"):
        return F.box_mean(L.slope, k)
    if fact == "fen":
        return F.box_mean(L.wet, k) - F.box_mean(L.h, k) / 200.0
    if fact == "downs":
        return F.box_mean(L.h, k) / 200.0 + F.box_mean((L.tex == {v: c for c, v in V.TEXTURE.items()}["chalk"]).astype(float), k)
    if fact == "woods":
        return F.box_mean((L.cover == "forest").astype(float), k)
    if fact == "lake":                                         # flat ground, a hollow in it: the least rim to raise
        return -F.box_mean(L.slope, 6) + (F.box_mean(L.h, 12) - L.h) / 50.0
    return np.zeros(g.shape)


def where_to(L, fact: str, rest: np.ndarray, score: np.ndarray):
    """The cell for a control point: among the cells meeting the place's other musts, the nearest to holding the fact, with the
    site's score as the tie-break (both by rank, closeness weighted three to one)."""
    idx = np.flatnonzero((rest & np.isfinite(score)).ravel())
    if not idx.size:
        idx = np.flatnonzero(rest.ravel())
    cl = closeness(L, fact).ravel()[idx]
    sc = np.nan_to_num(score.ravel()[idx], neginf=-1e9)
    rk = lambda a: np.argsort(np.argsort(a, kind="stable"), kind="stable") / max(1, len(a) - 1)
    best = idx[int(np.argmax(3.0 * rk(cl) + rk(sc)))]
    return divmod(int(best), L.g.nx)


def culprit(L, place: dict, score, base=None):
    """The must of a place that no site meets together with its others: the first whose removal leaves sites. Returns the fact and
    the mask of cells meeting every other must (where the control point goes)."""
    musts = place.get("must", [])
    base = np.isfinite(score) if base is None else base & np.isfinite(score)
    masks = {f: fact_mask(L, f) for f in musts}
    for f in musts:
        rest = base.copy()
        for o in musts:
            if o != f:
                rest &= masks[o]
        if rest.any() and not (rest & masks[f]).any():
            return f, rest
    return (musts[0] if musts else None), base


def locality(L0, L1, prims_added):
    """How far a repair reached: changed cells (terrain or river class) and heights moved more than 2 m, by distance from the added
    primitives' points. A coast has no point (it is a side of the window): reported as global."""
    g = L0.g
    pts, glob = [], False
    px, py = _WARP[(g.seed, g.nx)] if (g.seed, g.nx) in _WARP else (g.x / g.size_km, g.y / g.size_km)
    for p in prims_added:
        if p["kind"] == "coast":
            glob = True
            continue
        for k in ("at", "to", "from"):
            if k in p:
                pts.append(p[k])
        pts += p.get("through", [])
        if "at_km" in p:                                       # a tarn sits in real space: its centre's place in the bent space
            rr, cc = g.cell(*p["at_km"])
            pts.append([float(px[rr, cc]), float(py[rr, cc])])
        if "box" in p:
            b = p["box"]
            pts.append([(b[0] + b[2]) / 2, (b[1] + b[3]) / 2])
    land = ~(L0.sea & L1.sea)
    changed = ((L0.terrain != L1.terrain) | (L0.river != L1.river)) & land
    moved = (np.abs(L0.h - L1.h) > 2.0) & land
    out = {"global": glob, "changed_all": round(float(changed[land].mean()), 4)}
    if pts:
        dist = np.min([np.hypot(px - a, py - b) for a, b in pts], axis=0) * g.size_km   # in the bent space, as the shapes are
        for lo, hi in ((0, 3), (3, 6), (6, 12), (12, 99)):
            band = land & (dist >= lo) & (dist < hi)
            n = int(band.sum())
            out[f"{lo}-{hi}km"] = {"cells": n, "changed": round(float(changed[band].mean()) if n else 0.0, 4),
                                   "moved": round(float(moved[band].mean()) if n else 0.0, 4)}
    return out


def fill(configuration: str, seed: int, places: dict, pairs=(), max_rounds=6) -> dict:
    """Sites for the stated places. A must no site meets: a control point for it where the land comes nearest to holding it, among
    the cells meeting the place's other musts, and the land rebuilt. Places that cannot stand together: the spacing (a lean) gives
    to 10 km, then a pair fact is repaired by a control point for one place within reach of the other's best site. A repair that
    twice does not take, or whose outcome fails its check, is refused by name."""
    conf, prims = base_conf(configuration, seed)
    L = land(conf, seed, prims)
    L0 = L
    log, added = [], []
    spacing = float(conf["spacing_km"])
    why = None
    tries = {}

    def repair(n, f, rest, score, rnd, why_):
        nonlocal L, prims, added
        tries[(n, f)] = tries.get((n, f), 0) + 1
        if tries[(n, f)] > 2:
            return {"refused": f"{n}: {f!r} not met after two repairs"}
        r, c = where_to(L, f, rest, score)
        new = control_point(L, f, r, c, f"cp{rnd}_{n}", size=1.0 + 0.6 * (tries[(n, f)] - 1))
        log.append({"round": rnd, "place": n, "fact": f, "why": why_,
                    "lever": "region" if any(p["kind"] == "coast" for p in new) else "land", "kinds": [p["kind"] for p in new]})
        L1 = land(conf, seed, prims + new)
        grew = float(((L1.lake & ~L.lake).sum()) * L.g.km ** 2)
        tarn = next((p for p in new if p["kind"] == "tarn"), None)
        if tarn:                                               # the outcome check: a lake of the stated area, within half to 1.6 times
            log[-1].update(lake_km2=round(grew, 2), want_km2=tarn["area_km2"], rim_m=tarn.get("_rim_raised_m"), rim_share=tarn.get("_rim_raised_share"),
                           cut_m=tarn.get("_cut_m"))
            if not (0.5 * tarn["area_km2"] <= grew <= 1.6 * tarn["area_km2"]):
                log[-1]["undone"] = True
                return {"refused": f"{n}: the tarn made {grew:.1f} km2 of lake, stated {tarn['area_km2']:.1f}"}
        elif f == "lake" and grew > 6.0:
            log[-1]["undone"] = True
            return {"refused": f"{n}: 'lake' made a lake of {grew:.0f} km2"}
        added += new
        prims = prims + new
        L = L1
        return None

    rnd = 0
    for rnd in range(max_rounds + 1):
        sites, why = match(L, places, spacing, list(pairs))
        if sites:
            met = {f"{n}:{f}": bool(fact_mask(L, f)[sites[n]]) for n, p in places.items() for f in p.get("must", [])}
            return {"ok": True, "rounds": rnd, "log": log, "spacing": spacing, "sites": sites, "met": met,
                    "locality": locality(L0, L, added) if added else None, "added": added}
        if rnd == max_rounds:
            break
        score = ST.site_score(L)
        if why.get("alone"):
            n = why["alone"][0]
            f, rest = culprit(L, places[n], score)
            if f is None:
                break
            bad = repair(n, f, rest, score, rnd, "alone")
            if bad:
                why = bad
                break
            continue
        if spacing > 10.0:                                     # together they will not fit: a lean (spacing) gives first
            spacing = max(10.0, spacing * 0.8)
            log.append({"round": rnd, "lever": "spacing", "to": round(spacing, 1)})
            continue
        done = False                                           # a pair fact: one place's must made within reach of the other's site
        for (a, b, lo, hi) in pairs:
            for p_, q_ in ((a, b), (b, a)):
                if not places[p_].get("must"):
                    continue
                cq = candidates(L, places[q_], score, q_, k=1)
                if not cq:
                    continue
                _, _, x, y = cq[0]
                d = np.hypot(L.g.x - x, L.g.y - y)
                band = (d >= max(lo, spacing)) & (d <= hi)
                f, rest = culprit(L, places[p_], score, base=band)
                if f is None or not rest.any():
                    continue
                bad = repair(p_, f, rest, score, rnd, f"with {q_}")
                if bad:
                    why = bad
                else:
                    done = True
                break
            if done or (why and "refused" in why):
                break
        if not done and why and "together" in why and not (why.get("refused")):
            # no pair fact to repair, or it did not help: the places that fit without one, and that one's must made at least the
            # spacing from all of them (the place with fewest candidates first)
            for n in why["together"]:
                others = {m: p for m, p in places.items() if m != n}
                osites, _ = match(L, others, spacing, [pr for pr in pairs if n not in pr[:2]])
                if not osites or not places[n].get("must"):
                    continue
                far = np.ones(L.g.shape, dtype=bool)
                for (r_, c_) in osites.values():
                    far &= np.hypot(L.g.x - L.g.x[r_, c_], L.g.y - L.g.y[r_, c_]) >= spacing
                f, rest = culprit(L, places[n], score, base=far)
                if f is None or not rest.any():
                    continue
                bad = repair(n, f, rest, score, rnd, "together, away from " + ", ".join(sorted(osites)))
                if bad:
                    why = bad
                else:
                    done = True
                break
        if not done:
            break
    return {"ok": False, "rounds": rnd, "log": log, "why": why, "added": added,
            "locality": locality(L0, L, added) if added else None}
