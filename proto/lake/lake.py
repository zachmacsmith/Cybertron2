"""Prototype: a lake of a stated area near a stated point, cut on the drained (breached, floored) land. Scratch only."""
import heapq, json, sys, time, math
import numpy as np
from cybertron2.landgen import field as F, macro as M, physical as P, vocab as V, settle as ST

CAP = {}
_flood = P.flood
def flood_spy(g, h, outlet):
    out = _flood(g, h, outlet)
    CAP.setdefault("calls", []).append((h.copy(), out[0].copy()))
    return out

def build(config, seed):
    conf = dict(V.DEFAULTS); conf["configuration"] = None if config == "plain" else config
    g = F.grid(seed, conf["size_km"], conf["km"])
    CAP.clear(); P.flood = flood_spy
    try:
        L = P.build(conf, g, M.primitives(conf))
    finally:
        P.flood = _flood
    h2, Z2 = CAP["calls"][1]                       # the land before the breach (channels cut): its hollows
    L.hollow = np.clip(Z2 - h2, 0, None)
    return conf, g, L

def bed_depth(R_mask, g, dmax):
    """Depth below the water by distance from the shore: 0.5 m at the shore, 1 m more each cell in, to dmax."""
    d = np.zeros(g.shape); cur = R_mask.copy(); k = 0
    inner = R_mask.copy()
    while inner.any() and k < 40:
        nb = np.ones(g.shape, bool)
        for dr, dc in F.N8:
            nb &= g.shifted(inner.astype(float), dr, dc, fill=0.0) > 0
        d[inner] = k
        inner = inner & nb; k += 1
    return np.where(R_mask, np.minimum(0.5 + 1.0 * d, dmax), 0.0)

def children(L):
    rv = np.asarray(L.recv); idx = np.flatnonzero(rv >= 0)
    o = idx[np.argsort(rv[idx], kind="stable")]; keys = rv[o]
    starts = np.searchsorted(keys, np.arange(rv.size)); ends = np.searchsorted(keys, np.arange(rv.size), side="right")
    return o, starts, ends

def catchment(L, ch, s, sr, sc, lim):
    o, st, en = ch; nx = L.g.nx; inc = set(); todo = [s]
    while todo:
        i = todo.pop()
        for j in o[st[i]:en[i]]:
            j = int(j); r, c = divmod(j, nx)
            if abs(r - sr) <= lim and abs(c - sc) <= lim:
                inc.add(j); todo.append(j)
    return inc

def grow(L, s, n_cells, forbid, max_km, ch=None):
    """From sill cell s (flat index): the n lowest cells reachable uphill of it that no lower ground touches. Returns list or None."""
    g = L.g; ny, nx = g.shape; H = L.h.ravel(); W = H[s]
    sr, sc = divmod(s, nx)
    lim = int(max_km / g.km)
    R, seen, heap = [], {s}, []
    inc = catchment(L, ch, s, sr, sc, lim) if ch is not None else None
    def leaky(j):
        r, c = divmod(j, nx)
        for dr, dc in F.N8:
            rr, cc = r + dr, c + dc
            if not (0 <= rr < ny and 0 <= cc < nx): return True
            k = rr * nx + cc
            if k != s and H[k] < W: return True
        return False
    def push_nb(i):
        r, c = divmod(i, nx)
        for dr, dc in F.N8:
            rr, cc = r + dr, c + dc
            if 0 <= rr < ny and 0 <= cc < nx:
                j = rr * nx + cc
                if j in seen: continue
                seen.add(j)
                if (inc is not None and j not in inc) or H[j] < W or forbid[j] or abs(rr - sr) > lim or abs(cc - sc) > lim or leaky(j): continue
                heapq.heappush(heap, (float(H[j]), j))
    push_nb(s)
    while heap and len(R) < n_cells:
        _, j = heapq.heappop(heap)
        R.append(j); push_nb(j)
    return R if len(R) >= n_cells else None

def plan(L, conf, area_km2, anchor=None, within_km=2.0, catch_ratio=3.0, max_cand=60, dmax=4.0, rim_low_max=0.25):
    """Candidates (sill, cells, measures), best first by mean ground removed above the water."""
    g = L.g; ny, nx = g.shape; cell = g.km * g.km
    n = max(1, int(round(area_km2 / cell)))
    rad = math.sqrt(area_km2 / math.pi)
    margin = int(1.0 / g.km)
    edge = np.ones(g.shape, bool); edge[margin:-margin, margin:-margin] = False
    lake_near = L.lake.copy()
    for dr, dc in F.N8: lake_near |= g.shifted(L.lake.astype(float), dr, dc, fill=0.0) > 0
    forbid = (L.sea | lake_near | edge)
    ok = (L.acc >= catch_ratio * area_km2) & ~forbid & (L.h > conf["sea_level"] + 1.0)
    if anchor is not None:
        ar, ac = anchor
        da = np.hypot(g.x - g.x[ar, ac], g.y - g.y[ar, ac])
        ok &= da <= within_km + 2.5 * rad
        dry = da <= 0.3                                    # the place's own ground stays dry
        forbid = forbid | dry
        order_key = da
    else:
        order_key = F.fbm(g.seed, "lake-cand", g.x, g.y, 1.0, octaves=1)
    idx = np.flatnonzero(ok.ravel())
    if not idx.size: return [], "no stream with the catchment in reach"
    idx = idx[np.argsort(order_key.ravel()[idx], kind="stable")]
    step = max(1, idx.size // max_cand)
    cands = []
    H = L.h.ravel(); fb = forbid.ravel(); ch = children(L)
    for s in idx[::step][:max_cand]:
        s = int(s)
        R = grow(L, s, n, fb, max_km=4.0 * rad + 1.0, ch=ch)
        if R is None: continue
        R = np.array(R); W = float(H[s])
        rel = H[R] - W
        inR = np.zeros(ny * nx, bool); inR[R] = True
        rr_, cc_ = np.divmod(R, nx); rim = set()
        for dr, dc in F.N8:
            a, b = rr_ + dr, cc_ + dc
            k_ = a * nx + b
            for j_ in k_[~inR[k_]]: rim.add(int(j_))
        rim.discard(s); rim = np.array(sorted(rim))
        rim_low = float((H[rim] < W + 0.5).mean()) if rim.size else 1.0
        compact = float(rim.size / (2 * math.sqrt(math.pi * len(R))))
        if anchor is not None:
            rr, cc = np.divmod(R, nx)
            shore = float(np.hypot(g.x[rr, cc] - g.x[ar, ac], g.y[rr, cc] - g.y[ar, ac]).min())
            if shore > within_km: continue
            if L.h[ar, ac] < W + 1.0: continue           # the place stands above the water
        else: shore = None
        cands.append({"sill": s, "cells": R, "W": W, "relief_max": float(rel.max()), "relief_mean": float(rel.mean()), "shore_km": shore, "rim_low_plan": rim_low, "shore_ratio": compact})
    if not cands: return [], "no hollow of the area can be held in reach"
    n_all = len(cands)
    banked = [c for c in cands if c["rim_low_plan"] <= rim_low_max]
    if not banked: return [], "no hollow with banks: the low ground in reach is flat (%d candidates, lowest open-shore share %.2f)" % (n_all, min(c["rim_low_plan"] for c in cands))
    banked.sort(key=lambda c: (c["relief_mean"], c["sill"]))
    return banked, None

def apply_and_check(L, conf, cand, dmax=4.0):
    g = L.g; ny, nx = g.shape; cell = g.km * g.km
    m = np.zeros(g.shape, bool); m.ravel()[cand["cells"]] = True
    NOTCH = 0.3                                     # the sill cut this far below the rest of the rim: one outlet
    W = cand["W"] - NOTCH
    bed = W - bed_depth(m, g, dmax)
    if hasattr(L, "hollow"):                        # where a hollow lay before the breach, its own bed (deeper only)
        pass
    h1 = np.where(m, np.minimum(L.h, bed), L.h)
    hf = h1.ravel(); j = cand["sill"]; t = W; notch_cells = 0; rv = L.recv
    while j >= 0 and hf[j] > t - 1e-9 and notch_cells < 400:
        hf[j] = t; t -= 0.01; notch_cells += 1; j = int(rv[j])
    h1 = hf.reshape(g.shape)
    Z, recv, order = _flood(g, h1, L.sea)
    stand = (Z - h1 > 0.05) & ~L.sea & ~L.lake
    lab, k = F.components(stand)
    labs = np.unique(lab[m]); labs = labs[labs > 0]
    if not labs.size: return {"ok": False, "why": "no water stands"}
    body = np.isin(lab, labs)
    area = float(body.sum()) * cell
    level = float(np.median(Z[body])); cand = dict(cand, W=W)
    # the rim: cells beside the body not in it
    rim = np.zeros(g.shape, bool)
    for dr, dc in F.N8: rim |= g.shifted(body.astype(float), dr, dc, fill=0.0) > 0
    rim &= ~body
    rimh = h1[rim] - cand["W"]
    # the outlet: the body cell whose receiver is outside it
    bi = np.flatnonzero(body.ravel()); out = [int(i) for i in bi if recv[i] >= 0 and not body.ravel()[recv[i]]]
    rain = L.moist / 0.6 * cell
    acc1 = P.accumulate(g, recv, order, rain, L.sea)
    s = cand["sill"]
    depth = (Z - h1)[body]
    return {"ok": True, "area": area, "level_off": level - cand["W"], "outlets": len(out), "sill_is_outlet": bool(out and all(recv[i] == s for i in out)),
            "extra_cells": int((body & ~m).sum()), "notch_cells": notch_cells, "rim_low_share": float((rimh < 0.5).mean()), "rim_min": float(rimh.min()),
            "acc_down_ratio": float(acc1.ravel()[s] / max(L.acc.ravel()[s], 1e-9)), "depth_mean": float(depth.mean()), "depth_max": float(depth.max()),
            "vol_cut_Mm3": float((L.h - h1)[m].sum() * cell), "hollow_share": float((L.hollow[m] > 0.5).mean()),
            "river_cells_lost": int((L.river[m] > 0).sum())}

def today_lakes(L):
    lab, n = F.components(L.lake); cell = L.g.km ** 2
    return sorted((float((lab == k).sum()) * cell for k in range(1, n + 1)), reverse=True)

if __name__ == "__main__":
    configs = list(V.CONFIGS); seeds = [int(x) for x in sys.argv[1].split(",")]; outp = sys.argv[2]
    areas = [1.0, 3.0, 10.0]
    rows = []
    for cf in configs:
        for seed in seeds:
            t = time.time()
            try:
                conf, g, L = build(cf, seed)
            except Exception as e:
                rows.append({"config": cf, "seed": seed, "error": repr(e)}); continue
            tb = time.time() - t
            try:
                sites = ST.choose_sites(L, conf, {})
            except Exception as e:
                sites = []
            lk = today_lakes(L)
            # is today's lake a hollow in the stored height? (h is the water surface there)
            Zf, _, _ = _flood(g, L.h, L.sea)
            stand_in_lake = float(((Zf - L.h) > 0.05)[L.lake].mean()) if L.lake.any() else None
            base = {"config": cf, "seed": seed, "build_s": round(tb, 1), "today_lakes": [round(x, 2) for x in lk[:12]], "today_lake_stands": stand_in_lake,
                    "hollow_share_land": float((L.hollow[~L.sea] > 0.5).mean())}
            for A in areas:
                for mode, anchors in (("anchor", [rc for _, rc in sites]), ("free", [None])):
                    for ai, an in enumerate(anchors):
                        t = time.time()
                        cands, why = plan(L, conf, A, an)
                        row = dict(base, want=A, mode=mode, anchor=ai, n_cand=len(cands))
                        if not cands:
                            row.update(ok=False, why=why)
                        else:
                            c = cands[0]
                            res = apply_and_check(L, conf, c)
                            row.update(res, relief_max=c["relief_max"], relief_mean=c["relief_mean"], shore_km=c["shore_km"], W=c["W"], rim_low_plan=c["rim_low_plan"], shore_ratio=c["shore_ratio"],
                                       best3_relief_max=[round(x["relief_max"], 2) for x in cands[:3]])
                        row["plan_s"] = round(time.time() - t, 2)
                        rows.append(row)
            print(cf, seed, round(time.time() - t, 1), flush=True)
            json.dump(rows, open(outp, "w"))
