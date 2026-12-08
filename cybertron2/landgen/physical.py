"""The physical layers (generator.md §2b, §7, §10; stage 1 §3, §11a): elevation, climate, water, soil, terrain and natural cover,
each a field over the grid. Physics is kept cheap and only where it ends in leverage (generator.md §7): noise and the large shapes
for elevation, one wind sweep for rain and its shadow, depression filling and flow accumulation for rivers and lakes, one pass of
valley cutting, rules for soil, and a scored table for terrain."""
from __future__ import annotations

import heapq
from dataclasses import dataclass, field as dfield

import numpy as np

from cybertron2.landgen import field as F, keyed, macro as M, vocab as V
from cybertron2.landgen.field import Grid

TERRAIN_NAMES = list(V.TERRAINS) + ["water"]                           # the base environment (temperate_landscapes.md §2)
WATER = TERRAIN_NAMES.index("water")


@dataclass
class Land:
    g: Grid
    conf: dict
    h: np.ndarray                  # height, m
    sea: np.ndarray                # bool
    lake: np.ndarray               # bool
    slope: np.ndarray              # degrees
    temp: np.ndarray               # a year's mean, C
    moist: np.ndarray              # 0 to 1
    acc: np.ndarray                # km2 drained (weighted by rain)
    recv: np.ndarray               # flat index of the cell each drains to, -1 at an outlet
    river: np.ndarray              # 0 none, 1 river, 2 medium, 3 large
    spring: np.ndarray             # bool: a stream's head
    wet: np.ndarray                # 0 to 1
    tex: np.ndarray                # vocab.SAND, LOAM, CLAY, CHALK
    depth: np.ndarray              # 0 to 1
    fert: np.ndarray               # a multiplier on a plot's harvest
    f: np.ndarray                  # height above the nearest river of class 2 or more, m (99 if none within 3 km)
    near_river: np.ndarray         # the largest river class within 1.5 km
    c: np.ndarray                  # distance to the sea, km (99 beyond 3 km)
    wild: np.ndarray               # the frontier's preference, 0 to 1
    ore: np.ndarray                # bool: an ore belt (copper) in hill country (stage 1 §3.7)
    terrain: np.ndarray            # index into TERRAIN_NAMES: the base environment (landform, soil, water)
    cover: np.ndarray              # the engine's cover (str), from the ecosystem (ecology.py)
    anchors: dict
    rivers: list = dfield(default_factory=list)   # rivers laid by the world file: [{name, through (km), flow}]
    system: np.ndarray = None      # the landscape system of each cell (str; temperate_landscapes.md §2)
    eco: np.ndarray = None         # the ecosystem of each cell (str): natural first, then as people have used it (ecology.py)
    band: np.ndarray = None        # a wood's depth: 0 not wood, 1 edge, 2 interior, 3 core
    lake_ok: np.ndarray = None     # where a closed hollow may hold a lake

    def tname(self, r, c) -> str:
        return TERRAIN_NAMES[int(self.terrain[r, c])]


def elevation(g: Grid, conf: dict, mf: dict) -> np.ndarray:
    s = g.seed
    h = (conf["base_m"] + conf["relief_m"] * F.warped(s, "relief", g.x, g.y, 12.0, 4.0)
         + 0.35 * conf["relief_m"] * F.fbm(s, "detail", g.x, g.y, 3.0, octaves=4))
    h = h + mf["add"] * (1 + 0.08 * F.fbm(s, "rough", g.x, g.y, 2.0, octaves=3))
    tilt = conf["tilt_m_km"] * {"west": g.x, "east": g.size_km - g.x, "south": g.y, "north": g.size_km - g.y}[conf["wind"]]
    h = h + tilt                                                           # land rises away from the windward side: rivers run to it
    datum = float(conf.get("datum", 0.0))                                 # the shapes hold land above this, not above the sea
    h = mf["land"] * np.maximum(h, datum + 2) + (1 - mf["land"]) * (datum - 30 + 8 * F.fbm(s, "seabed", g.x, g.y, 6.0))
    fen_floor = conf["sea_level"] + 1.2 + 1.0 * F.fbm(s, "fen", g.x, g.y, 2.0, octaves=3)         # just above the sea, so a fen
    h = h * (1 - mf["flat"]) + mf["flat"] * np.maximum(fen_floor, conf["sea_level"] + 0.4)       # drains to it, not into a pit
    mf["laid"] = np.zeros(g.shape, dtype=bool)                            # the channels as carved (in the shapes' bent space)
    for rv in mf["rivers"]:                                                # a laid river: a channel that runs downhill all the way
        pts = [[a / g.size_km, b / g.size_km] for a, b in rv["through"]]
        d, along = M._poly_dist(mf["px"], mf["py"], pts)                    # in the same bent space as the shapes
        dk = d * g.size_km
        r0, c0 = g.cell(*rv["through"][0])
        r1, c1 = g.cell(*rv["through"][-1])
        top = max(float(h[r0, c0]), conf["sea_level"] + 10)
        low = min(float(h[r1, c1]), conf["sea_level"] + 1)
        prof = top + (low - top) * along
        # the channel only falls downstream: the straight profile, and below any lower ground it crosses (so a valley crossing it
        # cannot capture its water), as a running minimum along the course
        segl = [float(np.hypot(b[0] - a_[0], b[1] - a_[1])) for a_, b in zip(pts, pts[1:])]
        A = np.concatenate([[0.0], np.cumsum(segl)]) / max(sum(segl), 1e-9)
        cells = [g.cell(*pt) for pt in rv["through"]]
        Zs = np.array([float(h[r, c]) for r, c in cells])
        run = np.minimum.accumulate(np.minimum(Zs, top + (low - top) * A))
        prof = np.minimum(prof, np.interp(along, A, run))
        floor = conf["sea_level"] + 0.5                                   # a channel never below the sea inland: rivers meeting
        h = np.where(dk < 0.25, np.minimum(h, np.maximum(prof - 2, floor)), h)    # must not dig a sea where they join
        ch = np.flatnonzero((dk < 0.25).ravel())                           # then the channel falls along its own course (the
        if ch.size:                                                        # profile above is read at the straight points; the
            o = ch[np.argsort(along.ravel()[ch], kind="stable")]           # channel lies in the shapes' bent space)
            hf = h.ravel().copy()
            hf[o] = np.maximum(np.minimum.accumulate(hf[o]), floor)
            h = hf.reshape(h.shape)
        mf["laid"] |= dk < 0.25
        h = np.where((dk >= 0.25) & (dk < 1.5), np.minimum(h, prof + (h - prof).clip(0) * (dk / 1.5)), h)
    return h


# absolute bounds (02zp): measured as the medians over the default configurations (10 configurations x 3 seeds) of what each world
# used to stretch to its own range; a default world comes out much as before, and a different climate or land now differs
RAIN_MEAN = 0.0458                 # the sweep's mean rain over land, in its own units
MM_LO, MM_HI = 707.0, 3260.0       # the rain (mm) that used to be each world's 2nd and 98th percentile
TWI_LO, TWI_HI = 7.29, 15.79       # the wetness index's 2nd and 99.5th percentile
SURPLUS_REF = 290.0                # the default lowland cell's water surplus, mm a year (about 740 rain less 450 evaporation)


def _sea(g: Grid, h: np.ndarray, sea_level: float, mf: dict) -> np.ndarray:
    """The sea: ground below sea level that joins the ocean (the shapes' sea, or the window's edge); a closed hollow is not sea."""
    low = h < sea_level
    lab, n = F.components(low)
    if n == 0:
        return low
    edge = np.zeros(g.shape, dtype=bool)
    edge[0, :] = edge[-1, :] = edge[:, 0] = edge[:, -1] = True
    ocean = set(np.unique(lab[low & (edge | (mf["land"] < 0.5))]).tolist()) - {0}
    return np.isin(lab, list(ocean)) & low


def climate(g: Grid, conf: dict, h: np.ndarray, sea: np.ndarray, mf: dict) -> tuple[np.ndarray, np.ndarray]:
    """Temperature by height and a north-south gradient; moisture from one sweep along the prevailing wind: rain on windward
    slopes, a shadow beyond, recharge over the sea."""
    temp = conf["temperature_c"] - conf["lapse_c_km"] * np.clip(h, 0, None) / 1000.0 - 1.5 * (g.y / g.size_km - 0.5)
    k = {"west": 0, "south": 1, "east": 2, "north": 3}[conf["wind"]]
    hh, ss = np.rot90(h, k), np.rot90(sea, k)
    smooth = F.box_mean(hh, 8)
    rain = np.zeros(hh.shape)
    v = np.full(hh.shape[0], 1.0)
    prev = smooth[:, 0]
    for j in range(hh.shape[1]):
        lift = np.clip(smooth[:, j] - prev, 0, None) / 30.0
        r = np.clip(0.18 * v + lift * v, 0, v)
        rain[:, j] = r
        v = np.where(ss[:, j], np.minimum(1.3, v + 0.08), np.clip(v - 0.35 * r + 0.004, 0.2, 1.3))
        prev = smooth[:, j]
    rain = np.rot90(rain, -k)
    # rain in millimetres a year (02zp): the world's windward lowland rainfall, scaled by the sweep (fixed bounds measured on the
    # default worlds, so a hilly or wet world is wetter than a flat or dry one, not stretched to the same range)
    mm = float(conf.get("rain_mm", 900.0)) * np.clip(rain / RAIN_MEAN, 0.5, 4.0)
    mf["rain_mm"] = mm
    m = 0.4 + 0.4 * np.clip((mm - MM_LO) / (MM_HI - MM_LO), 0, 1.2) + 0.12 * F.fbm(g.seed, "moist", g.x, g.y, 15.0, octaves=3)
    return temp, np.clip(m + mf["moist"], 0, 1)


def flood(g: Grid, h: np.ndarray, outlet: np.ndarray) -> tuple[np.ndarray, np.ndarray, list]:
    """Priority-Flood (Barnes and others): fill hollows from the outlets (the sea and the window's edge) inward, a millimetre a
    step on flats so everything drains; each cell drains to the cell it was reached from. Returns the filled surface, each cell's
    receiver (flat index, -1 at an outlet) and the order cells were reached (downstream first)."""
    ny, nx = g.shape
    H = h.ravel()
    Z = H.copy()
    eps = 0.001 + 0.02 * keyed.nprng(g.seed, "flood-eps").random(H.size)  # uneven steps on flats, so a drained hollow meanders
    recv = np.full(H.size, -1, dtype=np.int64)
    done = np.zeros(H.size, dtype=bool)
    heap, order = [], []
    edge = np.zeros(g.shape, dtype=bool)
    edge[0, :] = edge[-1, :] = edge[:, 0] = edge[:, -1] = True
    for i in np.flatnonzero((edge | outlet).ravel()):
        heapq.heappush(heap, (float(Z[i]), int(i)))
        done[i] = True
    while heap:
        z, i = heapq.heappop(heap)
        order.append(i)
        r, c = divmod(i, nx)
        for dr, dc in F.N8:
            rr, cc = r + dr, c + dc
            if 0 <= rr < ny and 0 <= cc < nx:
                j = rr * nx + cc
                if not done[j]:
                    done[j] = True
                    Z[j] = max(H[j], z + eps[j])
                    recv[j] = i
                    heapq.heappush(heap, (float(Z[j]), j))
    return Z.reshape(g.shape), recv, order


def _breach(g: Grid, h: np.ndarray, Z: np.ndarray, recv, order, lake: np.ndarray) -> np.ndarray:
    """Hollows that are not lakes drain: walking from the heads of the drainage down, each cell is lowered to just below the one
    above it, so the rim a hollow spilled over is cut down to the hollow (least-cost breaching along the filled surface's paths). A
    lake keeps its flat water at its spill height."""
    D = np.where(lake, Z, h).ravel().copy()
    eps = 0.01
    for i in reversed(order):
        j = recv[i]
        if j >= 0 and D[j] > D[i] - eps:
            D[j] = D[i] - eps
    return D.reshape(g.shape)


def accumulate(g: Grid, recv, order, rain_km2: np.ndarray, outlet: np.ndarray) -> np.ndarray:
    acc = rain_km2.ravel().copy()
    acc[outlet.ravel()] = 0.0
    for i in reversed(order):
        j = recv[i]
        if j >= 0 and not outlet.flat[i]:
            acc[j] += acc[i]
    return acc.reshape(g.shape)


def _spread(g: Grid, src: np.ndarray, val: np.ndarray, steps: int, how="max"):
    """For each cell within `steps` cells of a source, the value of the nearest (how='near') or the largest (how='max'), and the
    distance in cells (np.inf beyond)."""
    dist = np.where(src, 0.0, np.inf)
    out = np.where(src, val, np.nan if how == "near" else 0.0)
    for _ in range(steps):
        for (dr, dc), d in zip(F.N8, F.D8):
            nd = g.shifted(dist, dr, dc, fill=np.inf) + d
            nv = g.shifted(out, dr, dc, fill=np.nan if how == "near" else 0.0)
            if how == "near":
                better = nd < dist
                out = np.where(better, nv, out)
                dist = np.where(better, nd, dist)
            else:
                ok = nd < np.inf
                out = np.where(ok & (np.nan_to_num(nv) > out), nv, out)
                dist = np.minimum(dist, nd)
    return out, dist



def _floodplains(g: Grid, conf: dict, h: np.ndarray, acc: np.ndarray, recv, riv: np.ndarray, sea: np.ndarray, mf: dict) -> np.ndarray:
    """A valley floor along every river (D2-226), the floor's half-width growing with the river (floodplain_km x sqrt(area drained /
    river_km2), at most floodplain_max_km) and narrowed where the river falls steeply (an upland beck runs in a V; a lowland river
    on a wide flat), lying floodplain_rise_m above the river's channel (low at the bank, higher at the floor's edge), with the
    valley's sides beyond rising at valley_side_m_km until they meet the land. The land is only ever lowered. A fen is left as it is
    (water spreads on the flat already). Before this the valley was a notch one cell wide, the river 14 to 24 m below the land
    beside it (02zzn §3.1)."""
    ny, nx = g.shape
    H = h.ravel()
    grad = np.zeros(H.size)
    rr = np.flatnonzero(riv.ravel())
    for i in rr:                                                           # the river's fall to the next cell down, per km
        j = recv[i]
        if j >= 0:
            d = g.km * (1.4142 if (i // nx != j // nx and i % nx != j % nx) else 1.0)
            grad[i] = max(0.0, (H[i] - H[j]) / (d * 1000.0))
    grad = grad.reshape(g.shape)
    half = np.clip(float(conf["floodplain_km"]) * np.sqrt(acc / float(conf["river_km2"])), 0, float(conf["floodplain_max_km"]))
    half = half * np.clip(float(conf["floodplain_grad"]) / np.maximum(grad, 1e-6), 0.15, 1.0) * riv
    lo, hi = conf["floodplain_rise_m"]
    side = float(conf["valley_side_m_km"])                               # steeper sides where the river falls fast (up to 3x)
    reach = int(np.ceil((float(conf["floodplain_max_km"]) + float(conf.get("valley_side_reach_km", 1.5))) / g.km))
    out = h.copy()
    fen = mf["systems"]["fen"] > 0.5
    # one pass per river size, largest first, so a cell beside a big river takes the big river's floor even if a brook is nearer
    for cls_lo, cls_hi in ((conf["large_km2"], np.inf), (conf["medium_km2"], conf["large_km2"]), (conf["river_km2"], conf["medium_km2"])):
        src = riv & (acc >= cls_lo) & (acc < cls_hi)
        if not src.any():
            continue
        zr, dist = _spread(g, src, h, reach, how="near")                  # the nearest such river's channel height, distance in cells
        hw, _ = _spread(g, src, half, reach, how="near")                  # and its floor's half-width, km
        steep, _ = _spread(g, src, np.clip(grad / float(conf["floodplain_grad"]), 1.0, 3.0), reach, how="near")
        d_km = dist * g.km
        ok = np.isfinite(dist) & ~src & ~sea & ~fen
        zr, hw, steep = np.nan_to_num(zr), np.nan_to_num(hw), np.nan_to_num(steep, nan=1.0)
        floor = zr + lo + (hi - lo) * np.clip(d_km / np.maximum(hw, 1e-6), 0, 1)
        surface = np.where(d_km <= hw, floor, zr + hi + side * steep * (d_km - hw))
        out = np.where(ok, np.minimum(out, surface), out)
    return out

def build(conf: dict, g: Grid, prims: list) -> Land:
    from cybertron2.landgen import lakes as LK
    stated_lakes = [p for p in prims if LK.is_stated(p)]                  # a lake of a stated area is made on the drained land
    mf = M.compose(g, [p for p in prims if not LK.is_stated(p)])           # (lakes.py), not laid as a shape
    h = elevation(g, conf, mf)
    sea = _sea(g, h, conf["sea_level"], mf)                                # below sea level and joined to the ocean (02zp)
    h = np.where((h < conf["sea_level"]) & ~sea, conf["sea_level"] + 0.5, h)  # a closed hollow inland stays dry ground
    temp, moist = climate(g, conf, h, sea, mf)
    area = g.km * g.km
    rain = moist / 0.6 * area
    for rv in mf["rivers"]:                                                # a laid river arrives with the water of the land beyond the
        inner = [g.cell(*pt) for pt in rv["through"]]                     # window (or of its springs): its size's drainage at its head,
        r0, c0 = next(((r, c) for r, c in inner if 3 <= r < g.ny - 3 and 3 <= c < g.nx - 3), inner[0])   # inside the edge, which
        rain[r0, c0] += {"large": conf["large_km2"], "medium": conf["medium_km2"]}.get(rv["flow"], conf["river_km2"]) * 1.2
    for cut in (True, False):                                              # flow once, cut valleys by flow, flow again
        Z, recv, order = flood(g, h, sea)
        acc = accumulate(g, recv, order, rain, sea)
        if cut:
            riv = acc >= conf["river_km2"]
            # the channel is cut from the drained surface (Z: the land with its hollows filled, so it only ever falls downstream),
            # a little below it by the river's size; not from the raw land by a depth that grows with the flow, which left pits
            # where low ground met a deep cut, and the breach then dragged the whole river down to the deepest pit (02zzn §3.1:
            # 42% of a large river's cells below 1 m)
            chan = np.clip(float(conf["channel_m"]) * np.sqrt(acc / conf["river_km2"]), float(conf["channel_m"]),
                           float(conf["channel_max_m"]))
            chan = np.where(mf["systems"]["fen"] > 0.5, float(conf["channel_m"]), chan)   # a fen's rivers lie in the flat
            h = np.where(riv, np.minimum(h, Z - chan), h)
    # a closed hollow holds water only where this landscape makes lakes (meres in fens, tarns in uplands, a laid lake) and it is
    # deep and large enough; every other hollow is breached, its outlet cut through the rim, as river country drains
    # (temperate_landscapes.md §3b)
    deep = (Z - h > conf["lake_m"]) & ~sea
    lab, n = F.components(deep)
    lake = np.zeros(g.shape, dtype=bool)
    if n:
        sizes = np.bincount(lab.ravel())
        vol = np.bincount(lab.ravel(), weights=(Z - h).ravel())
        ok = mf["lake_ok"]
        cand = [k for k in range(1, n + 1) if sizes[k] * area >= conf["lake_min_km2"] and ok[lab == k].mean() > 0.5]
        cap = max(1, int(round(ok.sum() * area / 1000.0 * conf["lakes_per_1000km2"])))   # a few tarns or meres, the largest
        for k in sorted(cand, key=lambda k: -vol[k])[:cap]:                # a stated lake is made later, outside the cap (lakes.py)
            lake |= lab == k
    # a hollow deeper than breach_max_m is filled to that depth below its spill (a flat basin, which the wetness reads), so the
    # breach cuts its rim by at most that: cutting the whole way dragged every river below a deep hollow down to the hollow's floor
    # for kilometres (a canyon 20 to 40 m below its banks: 02zzn §3.1)
    h = np.where(~lake & ~sea & (Z - h > float(conf["breach_max_m"])), Z - float(conf["breach_max_m"]), h)
    h = _breach(g, h, Z, recv, order, lake)
    Z, recv, order = flood(g, h, sea)
    acc = accumulate(g, recv, order, rain, sea)
    # valley floors along the rivers as they finally run (D2-226), then the flow once more over the floored land
    riv = (acc >= conf["river_km2"]) & ~sea & ~lake
    h = _floodplains(g, conf, h, acc, recv, riv, sea, mf)
    Z, recv, order = flood(g, h, sea)
    acc = accumulate(g, recv, order, rain, sea)
    made_lakes = []
    if stated_lakes:                                                       # then the stated lakes, cut into the land as it drains
        h, lake, made_lakes = LK.make(g, conf, h, acc, recv, sea, lake, rain, stated_lakes, mf["anchors"], flood, accumulate)
        for m in made_lakes:
            mf["lake_ok"] = mf["lake_ok"] | m["cells"]
        Z, recv, order = flood(g, h, sea)
        acc = accumulate(g, recv, order, rain, sea)
    river = np.select([acc >= conf["large_km2"], acc >= conf["medium_km2"], acc >= conf["river_km2"]], [3, 2, 1], 0) * ~sea * ~lake
    river = np.where((mf["systems"]["fen"] > 0.5) & (river == 1), 0, river)   # in a fen small streams sink into the peat; only the
                                                                           # rivers run through it (no branching network on the flat)
    stream = (acc >= conf["stream_km2"]) & ~sea & ~lake & ~((mf["systems"]["fen"] > 0.5) & (river == 0))
    up = np.zeros(h.size, dtype=bool)
    flat_stream = stream.ravel()
    for i in np.flatnonzero(flat_stream):
        j = recv[i]
        if j >= 0:
            up[j] = True
    slope = F.slope_deg(g, h)
    spring = stream & ~up.reshape(g.shape) & (slope >= 1.0)
    edge = np.zeros(g.shape, dtype=bool)
    edge[0, :] = edge[-1, :] = edge[:, 0] = edge[:, -1] = True
    spring &= ~edge
    twi = np.log(np.maximum(acc, 1e-6) * 1e6 / (g.km * 1000.0) / (np.tan(np.radians(slope)) + 0.0005))
    wet = (twi - TWI_LO) / (TWI_HI - TWI_LO)                                # fixed bounds (02zp), not this world's own range
    et = 450.0 + 30.0 * (temp - 9.0)                                        # evaporation a year, mm, by warmth
    surplus = np.maximum(mf["rain_mm"] - et, 100.0)
    wet = np.clip(wet + 0.08 * np.log2(surplus / SURPLUS_REF), 0, 1)        # a wetter climate lies wetter (flow already carries rain)
    wet = np.clip(np.maximum(wet, mf["wet"]), 0, 1)
    wet[lake | (river >= 2) | sea] = 1.0
    rh, rd = _spread(g, river >= 2, Z, 20, how="near")
    f = np.where(np.isfinite(rd), h - np.nan_to_num(rh), 99.0)
    f = np.clip(f, 0, 99)
    near, _ = _spread(g, river > 0, river.astype(float), 10, how="max")
    _, cd = _spread(g, sea, np.ones(g.shape), 20, how="near")
    c = np.where(np.isfinite(cd), cd * g.km, 99.0)
    # soil: texture by belt, else by rules; depth by slope; fertility by texture, river silt, wetness, depth and height
    n = F.fbm(g.seed, "geology", g.x, g.y, 9.0, octaves=3)                  # regions of rock and soil under the land (a geology mask)
    n2 = F.fbm(g.seed, "geology-chalk", g.x, g.y, 14.0, octaves=2)
    tex = np.full(g.shape, V.LOAM)
    tex = np.where((h < 160) & (moist >= 0.4) & (n > conf["clay_n"]), V.CLAY, tex)
    tex = np.where(n < conf["sand_n"], V.SAND, tex)
    tex = np.where((n2 > conf["chalk_n"]) & (h > 80) & (n >= conf["sand_n"]), V.CHALK, tex)
    tex = np.where(mf["tex"] >= 0, mf["tex"], tex)
    tex = np.where((mf["systems"]["fen"] > 0.5) & (wet > 0.6) & ~sea, V.PEAT, tex)              # a fen's ground is peat
    drain = np.select([tex == V.SAND, tex == V.CHALK, tex == V.CLAY, tex == V.PEAT], [-0.08, -0.12, 0.06, 0.08], 0.0)
    wet = np.where(sea | lake, wet, np.clip(wet + drain, 0, 1))             # sand and chalk drain; clay and peat hold water (02zp)
    wet[lake | (river >= 2) | sea] = 1.0
    depth = np.clip(1 - slope / 25.0, 0.1, 1.0)
    base = np.select([tex == V.SAND, tex == V.CLAY, tex == V.CHALK, tex == V.PEAT], [0.7, 1.1, 0.75, 1.15], 1.0)
    silt = np.where((f < 2) & (near >= 2), 1.25, 1.0)
    fert = base * silt * np.where(wet > 0.85, 0.8, 1.0) * (0.8 + 0.2 * depth) * (1 - np.clip((h - 300) / 600, 0, 0.5))
    land = Land(g, conf, h, sea, lake, slope, temp, moist, acc, recv, river.astype(int), spring, wet, tex.astype(int), depth,
                np.round(fert, 3), f, near.astype(int), c, mf["wild"], np.zeros(g.shape, dtype=bool), np.zeros(g.shape, dtype=int),
                np.zeros(g.shape, dtype=object), mf["anchors"], mf["rivers"])
    land.lake_ok = mf["lake_ok"]
    land.stated_lakes = made_lakes
    land.rain_mm = mf["rain_mm"]                                           # rain a year, mm (02zp): for the climate map
    land.laid = mf["laid"]                                                 # where laid rivers were carved (for the check)
    land._sys = mf["systems"]
    terrains(land)
    systems(land)
    from cybertron2.landgen import ecology as EC                           # the ecosystem before anyone settles, and its cover
    EC.natural(land)
    hilly = np.isin(land.terrain, [TERRAIN_NAMES.index(t) for t in ("hills", "upland pasture", "rock")])
    belt = F.fbm(g.seed, "ore", g.x, g.y, 5.0, octaves=3, ridged=True) > conf["ore_belt"]      # veins along ridged lines
    land.ore = (hilly & belt) | (mf["ore"] & hilly) | (mf["ore"] & (land.slope > 4))
    return land


class _Ctx:
    def __init__(self, L: Land):
        self.h, self.s, self.m, self.w, self.tex, self.f = L.h, L.slope, L.moist, L.wet, L.tex, L.f
        self.near_river, self.c, self.wild = L.near_river, L.c, L.wild
        self.fen = L._sys["fen"] if getattr(L, "_sys", None) else np.zeros(L.g.shape)


def terrains(L: Land, pins: dict | None = None) -> None:
    """Each cell's terrain by the catalogue's scores (stage 1 §11a), ties broken by keyed noise; water where there is water.
    `pins` maps a terrain name to a boost field (a pin tilting the choice: RimWorld's way, generator.md §9)."""
    x = _Ctx(L)
    names = list(V.TERRAINS)
    jitter = 0.05 * F.fbm(L.g.seed, "terrain-ties", L.g.x, L.g.y, 1.0, octaves=2)
    scores = []
    for nm in names:
        sc = np.zeros(L.g.shape)
        for wgt, test in V.TERRAINS[nm]:
            ok = test(x)
            sc += np.where(ok, wgt, -0.5 * wgt)
        if pins and nm in pins:
            sc += pins[nm]
        scores.append(sc + jitter * (1 + names.index(nm) % 3))
    L.terrain = np.argmax(np.stack(scores), axis=0)
    L.terrain[L.sea | L.lake | (L.river >= 3)] = WATER


def systems(L: Land) -> None:
    """Each cell's landscape system: the strongest laid one, else coast near the sea, upland on high or hill ground, scarp and vale
    on chalk, sand country on sand, and river country for the rest (temperate_landscapes.md §2)."""
    sy = L._sys
    names = np.array(M.SYSTEMS, dtype=object)
    w = np.stack([sy[k] for k in M.SYSTEMS])
    laid = w.max(0) > 0.5
    out = np.full(L.g.shape, "river country", dtype=object)
    tn = np.array(TERRAIN_NAMES, dtype=object)[L.terrain]
    out[np.isin(tn, ["sandy ground"])] = "sand country"
    out[np.isin(tn, ["chalk down"])] = "scarp and vale"
    out[(L.h >= 250) | np.isin(tn, ["hills", "upland pasture", "moor"])] = "upland"
    out[(L.c < 1.2) & ~L.sea] = "coast"
    out[laid] = names[np.argmax(w, axis=0)][laid]
    out[L.sea] = "sea"
    L.system = out


def deep_forest(L: Land, sites: list) -> None:
    """The land as people have used it, once the sites are chosen: cleared by how long the region has been settled, woods left
    where they survive, and each wood's depth (ecology.settled; this replaces the old fixed-radius deep forest)."""
    from cybertron2.landgen import ecology as EC
    EC.settled(L, sites)
