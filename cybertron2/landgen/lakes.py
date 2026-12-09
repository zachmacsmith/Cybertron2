"""A lake of a stated area, made on the drained land (DV-5; WV-8; design 04 §3.2.4, from the prototype proto/lake/lake.py).

The statement asks for the outcome, not a shape:

    features:
      - {kind: lake, name: the_mere, area_km2: 3, near: Meresby}         # near a place (its `at`) or an anchor; or at_km: [x, y]

Today's lake is a bowl laid in the relief and whatever the flood makes of it (0 to 37 km² for one bowl across seeds: design 04
§2.2). Here, after the land's last flow pass, every cell drains to the sea or the edge, so a lake is made by lowering ground only:
a sill on a stream with the catchment to fill it; the lake is the ground just upstream of the sill that no lower ground touches,
grown lowest first to the stated area; that ground is cut below the sill's height, the sill notched so the lake has one outlet.
The rim is the land as it stands. Where a hollow lay before the breach, the cut is almost nothing.

Candidates are ranked by the ground they remove (the least first); one is kept only if it has banks (at most a quarter of its
rim within 0.5 m of the water: a flat floor holds a pond of any area with no shore), the cut is within `lake_cut_max_m`, the
land's own flood then stands water on the planned cells at the stated area, with nothing else drowned, and the stream at the sill
carries what it did (no neighbouring stream captured). The first three that pass the plan are tried in turn; then the lake is
refused by name, with the best candidate's measures.
"""
from __future__ import annotations

import heapq
import math

import numpy as np

from cybertron2.landgen import field as F

BAND = (0.75, 1.33)          # "about" an area: the share of it a made lake may have (calibrate)
CATCH_RATIO = 3.0            # a sill drains at least this many times the lake's area (calibrate)
BANK_LOW_MAX = 0.25          # at most this share of the rim within 0.5 m of the water (calibrate)
NOTCH_M = 0.3                # the sill cut below the rest of the rim: one outlet
MAX_CAND = 60
TRIES = 3


def is_stated(p: dict) -> bool:
    return p.get("kind") == "lake" and p.get("area_km2") is not None


def _children(recv):
    rv = np.asarray(recv)
    idx = np.flatnonzero(rv >= 0)
    o = idx[np.argsort(rv[idx], kind="stable")]
    keys = rv[o]
    return o, np.searchsorted(keys, np.arange(rv.size)), np.searchsorted(keys, np.arange(rv.size), side="right")


def _catchment(ch, s, sr, sc, lim, nx):
    o, st, en = ch
    inc, todo = set(), [s]
    while todo:
        i = todo.pop()
        for j in o[st[i]:en[i]]:
            j = int(j)
            r, c = divmod(j, nx)
            if abs(r - sr) <= lim and abs(c - sc) <= lim:
                inc.add(j)
                todo.append(j)
    return inc


def _grow(g, H, s, n_cells, forbid, max_km, ch):
    """From the sill s: the n lowest cells uphill of it, in its catchment, that no ground lower than the sill touches."""
    ny, nx = g.shape
    W = H[s]
    sr, sc = divmod(s, nx)
    lim = int(max_km / g.km)
    inc = _catchment(ch, s, sr, sc, lim, nx)
    R, seen, heap = [], {s}, []

    def leaky(j):
        r, c = divmod(j, nx)
        for dr, dc in F.N8:
            rr, cc = r + dr, c + dc
            if not (0 <= rr < ny and 0 <= cc < nx):
                return True
            k = rr * nx + cc
            if k != s and H[k] < W:
                return True
        return False

    def push(i):
        r, c = divmod(i, nx)
        for dr, dc in F.N8:
            rr, cc = r + dr, c + dc
            if 0 <= rr < ny and 0 <= cc < nx:
                j = rr * nx + cc
                if j in seen:
                    continue
                seen.add(j)
                if j not in inc or H[j] < W or forbid[j] or abs(rr - sr) > lim or abs(cc - sc) > lim or leaky(j):
                    continue
                heapq.heappush(heap, (float(H[j]), j))

    push(s)
    while heap and len(R) < n_cells:
        _, j = heapq.heappop(heap)
        R.append(j)
        push(j)
    return R if len(R) >= n_cells else None


def _bed(g, m, depth_max):
    """Depth below the water by distance from the shore: 0.5 m at the shore, a metre more each cell in, to depth_max."""
    d = np.zeros(g.shape)
    inner, k = m.copy(), 0
    while inner.any() and k < 40:
        nb = np.ones(g.shape, bool)
        for dr, dc in F.N8:
            nb &= g.shifted(inner.astype(float), dr, dc, fill=0.0) > 0
        d[inner] = k
        inner, k = inner & nb, k + 1
    return np.where(m, np.minimum(0.5 + d, depth_max), 0.0)


def candidates(g, conf, h, acc, recv, sea, lake, want: dict, anchor_km=None) -> tuple[list, str | None]:
    """Every sill that can hold the stated area, best first by mean ground removed; or none and why."""
    ny, nx = g.shape
    area = float(want["area_km2"])
    n = max(1, int(round(area / (g.km * g.km))))
    rad = math.sqrt(area / math.pi)
    within = float(want.get("within_km", 2.0))
    margin = int(1.0 / g.km)
    edge = np.ones(g.shape, bool)
    edge[margin:-margin, margin:-margin] = False
    near_lake = lake.copy()
    for dr, dc in F.N8:
        near_lake |= g.shifted(lake.astype(float), dr, dc, fill=0.0) > 0
    forbid = sea | near_lake | edge
    ok = (acc >= CATCH_RATIO * area) & ~forbid & (h > float(conf["sea_level"]) + 1.0)
    if anchor_km is not None:
        da = np.hypot(g.x - anchor_km[0], g.y - anchor_km[1])
        ok &= da <= within + 2.5 * rad
        forbid = forbid | (da <= 0.3)                                       # the place's own ground stays dry
        order = da
    else:
        order = F.fbm(g.seed, f"lake-cand:{want.get('name', '')}", g.x, g.y, 1.0, octaves=1)
    idx = np.flatnonzero(ok.ravel())
    if not idx.size:
        return [], "no stream in reach drains enough land to fill it"
    idx = idx[np.argsort(order.ravel()[idx], kind="stable")]
    H, fb, ch = h.ravel(), forbid.ravel(), _children(recv)
    out = []
    for s in idx[::max(1, idx.size // MAX_CAND)][:MAX_CAND]:
        s = int(s)
        R = _grow(g, H, s, n, fb, 4.0 * rad + 1.0, ch)
        if R is None:
            continue
        R = np.array(R)
        W = float(H[s])
        rel = H[R] - W
        inR = np.zeros(ny * nx, bool)
        inR[R] = True
        rr, cc = np.divmod(R, nx)
        rim = set()
        for dr, dc in F.N8:
            a, b = np.clip(rr + dr, 0, ny - 1), np.clip(cc + dc, 0, nx - 1)
            for j in (a * nx + b)[~inR[a * nx + b]]:
                rim.add(int(j))
        rim.discard(s)
        rim = np.array(sorted(rim))
        low = float((H[rim] < W + 0.5).mean()) if rim.size else 1.0
        shore = None
        if anchor_km is not None:
            shore = float(np.hypot(g.x.ravel()[R] - anchor_km[0], g.y.ravel()[R] - anchor_km[1]).min())
            if shore > within:
                continue
        out.append({"sill": s, "cells": R, "W": W, "cut_max_m": float(rel.max()), "cut_mean_m": float(rel.mean()),
                    "open_shore": low, "shore_km": shore})
    if not out:
        return [], "no hollow of that area can be held in reach"
    banked = [c for c in out if c["open_shore"] <= BANK_LOW_MAX]
    if not banked:
        return [], (f"no hollow with banks: the low ground in reach is flat ({len(out)} candidates, the least open shore "
                    f"{min(c['open_shore'] for c in out):.2f})")
    banked.sort(key=lambda c: (c["cut_mean_m"], c["sill"]))
    return banked, None


def cut(g, h, recv, cand: dict, depth_max: float) -> tuple[np.ndarray, int]:
    """The ground under the planned cells cut to its bed, and the sill notched down the stream until the ground falls below it."""
    m = np.zeros(g.shape, bool)
    m.ravel()[cand["cells"]] = True
    W = cand["W"] - NOTCH_M
    h1 = np.where(m, np.minimum(h, W - _bed(g, m, depth_max)), h).ravel().copy()
    j, t, k = cand["sill"], W, 0
    while j >= 0 and h1[j] > t - 1e-9 and k < 400:
        h1[j] = t
        t -= 0.01
        k += 1
        j = int(recv[j])
    return h1.reshape(g.shape), k


def make(g, conf, h, acc, recv, sea, lake, rain, wants: list, anchors: dict, flood, accumulate):
    """Every stated lake made in turn. Returns the land's height, the lake mask and a record of each lake (how it was made, what
    was considered). A lake that cannot be made is refused by name (settle.Refused)."""
    from cybertron2.landgen.settle import Refused
    records = []
    lake = lake.copy()
    for want in wants:
        name = want.get("name") or "a lake"
        area = float(want["area_km2"])
        at = want.get("at_km")
        if isinstance(at, str):
            if at not in anchors:
                raise Refused(f"{name}: no anchor called {at!r} to put it near")
            at = anchors[at]
        cands, why = candidates(g, conf, h, acc, recv, sea, lake, want, at)
        bound = float(conf.get("lake_cut_max_m") or conf["breach_max_m"])
        fits = [c for c in cands if c["cut_max_m"] <= bound]
        if cands and not fits:
            why = (f"every hollow in reach needs more than {bound:g} m of ground cut (the least: "
                   f"{min(c['cut_max_m'] for c in cands):.1f} m)")
        tried, made = [], None
        for c in fits[:TRIES]:
            h1, notch = cut(g, h, recv, c, float(want.get("depth_m", 4.0)))
            Z1, recv1, order1 = flood(g, h1, sea)
            stand = (Z1 - h1 > 0.05) & ~sea & ~lake
            lab, _ = F.components(stand)
            plan = np.zeros(g.shape, bool)
            plan.ravel()[c["cells"]] = True
            labs = np.unique(lab[plan])
            body = np.isin(lab, labs[labs > 0])
            got = float(body.sum()) * g.km * g.km
            acc1 = accumulate(g, recv1, order1, rain, sea)
            kept = float(acc1.ravel()[c["sill"]] / max(acc.ravel()[c["sill"]], 1e-9))
            res = {"area_km2": round(got, 2), "drowned_cells": int((body & ~plan).sum()), "flow_kept": round(kept, 3)}
            tried.append({**{k: (round(v, 2) if isinstance(v, float) else v) for k, v in c.items() if k != "cells"}, **res})
            if BAND[0] * area <= got <= BAND[1] * area and res["drowned_cells"] <= 0.05 * len(c["cells"]) and kept >= 0.9:
                made = (c, h1, body, notch)
                break
        if made is None:
            best = tried[0] if tried else None
            raise Refused(f"{name}: no lake of about {area:g} km² can be held" + (f" within {want.get('within_km', 2.0):g} km of "
                          f"{want.get('near') or at}" if at is not None else "") + f": {why or 'the land would not hold it'}"
                          + (f" (best tried: {best})" if best else ""))
        c, h, body, notch = made
        lake = lake | body
        Z, recv, order = flood(g, h, sea)
        acc = accumulate(g, recv, order, rain, sea)
        r, cc = divmod(c["sill"], g.nx)
        records.append({"name": name, "stated_km2": area, "area_km2": round(float(body.sum()) * g.km * g.km, 2),
                        "sill_km": [round(float(g.x[r, cc]), 2), round(float(g.y[r, cc]), 2)], "level_m": round(c["W"] - NOTCH_M, 2),
                        "cut_mean_m": round(c["cut_mean_m"], 2), "cut_max_m": round(c["cut_max_m"], 2),
                        "open_shore": round(c["open_shore"], 3), "notch_cells": notch, "candidates": len(cands),
                        "within_bound": len(fits), "tried": len(tried), "near": want.get("near"), "at_km": at,
                        "shore_km": None if c["shore_km"] is None else round(c["shore_km"], 2), "cells": body})
    return h, lake, records
