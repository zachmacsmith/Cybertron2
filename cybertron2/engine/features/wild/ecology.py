"""The population store and the ecology step (wild_layer.md §3.3, D2-199): every kind's numbers in every area of the land summary,
stepped one engine day at a time on the food web's rules (02zp part two, W2, §11 there). Pure functions of the state, the land, the
day and the weather: no randomness except keyed draws handed in, so the engine replays exactly.

Each day, for every area:
1. **foods grow** (stocks toward their cap, by season and the day's warmth; pulses produced in their seasons, mast by the trees'
   rhythm), and rot;
2. **every kind eats** what its body needs (Kleiber), choosing what is worth most where it stands (fine and coarse food by body
   size), from foods, other kinds (prey), beasts and carrion, never eating anything to the ground; snow buries forage;
3. **condition** follows what it got against what it needed; hunger beyond its reserves kills; crowding and disease kill more;
4. **breeding** at the start of its seasons, by condition and crowding;
5. **movement** along the links between areas toward better land, a share a day; migrants arrive and leave with their seasons; a
   thin immigration from beyond keeps nothing empty for ever.

Densities are a km2 of land, as in the food web; counts are density x area. A season of the food web is S engine days.
"""
from __future__ import annotations

import math

import numpy as np

from cybertron2.engine.features.wild import kinds as WK
from cybertron2.engine.features.wild import diseases as DS
from cybertron2.engine.features.wild import loads as LD

SEASON_T = (9.0, 16.0, 10.0, 3.0)        # the climate's seasonal means (02zp §15): warmth beyond them speeds plant growth
SEASON_DAYS_REAL = 91.0
RAIN_MEAN = 3.4                          # the climate's mean rain a day (calibrate with the climate, task P0)


# ------------------------------------------------------------------ the land as the food web sees it
def features(land: dict) -> tuple:
    """Each area's features (shares of its land, 0 to 1) and food resources (shares of full cover), from the land summary."""
    ids = sorted(land["areas"], key=lambda a: int(a[1:]))
    A = [land["areas"][a] for a in ids]
    km = float(land.get("km", 0.15))
    km2 = np.array([max(a["km2"], 1e-6) for a in A])
    cov = lambda *names: np.array([sum(a["cover"].get(n, 0.0) for n in names) for a in A]) / km2
    eco = lambda *names: np.array([sum(a["eco"].get(n, 0.0) for n in names) for a in A]) / km2
    home = np.array([a["kind"] == "home" and a.get("settled", True) for a in A], float)   # vacant land: no fields, stores or herds
    ring = np.array([a["kind"] == "ring" for a in A], float)
    wood = cov("forest")
    shrub = cov("scrub")
    grassy = cov("pasture", "meadow")
    heath = cov("heath", "moor")
    field = cov("field")
    wet = np.clip(cov("fen", "saltmarsh") + eco("alder carr", "wet grassland", "reedbed"), 0, 1)
    # water as a share of the land: the water cover (lakes and the large river's cells are water already) less what of the large
    # river's cells is bank (its channel fills about 0.6 of a 150 m cell, as the fowl's split reads it: engine/features/wild/layer.py _water_parts),
    # plus the small streams, which run under meadow and wood (about 0.12 of a cell's width). Lakes and the large river were
    # counted twice before (in the cover and again by length and area: 37.4's finding, 16 Nov)
    water = np.clip(np.maximum(cov("water") * km2 - np.array([0.4 * a["big_river_km"] * km for a in A]),
                               np.array([a["lake_km2"] for a in A]))
                    + np.array([0.12 * max(0.0, a["river_km"] - a["big_river_km"]) * km for a in A]), 0, None) / km2
    water = np.clip(water, 0, 1)
    farm = np.clip(home * (field + grassy + cov("built")) + ring * 0.4 * (grassy + field), 0, 1)
    f = {"wood": wood, "shrub": shrub, "open": np.clip(1 - wood - cov("water"), 0, 1), "grassy": grassy, "heath": heath, "wet": wet,
         "water": water, "rock": np.array([a["rock"] for a in A]), "old": np.array([a["old_wood_km2"] for a in A]) / km2,
         "oakbeech": eco("oak-ash wood", "beech wood", "upland oak wood"), "conifer": eco("birch and pine wood") * 0.5, "farm": farm,
         "h": np.array([a["elevation"] for a in A]), "temp": np.array([a["temp"] for a in A]),
         "river": np.clip(np.array([a["river_km"] for a in A]) / np.sqrt(km2), 0, 1),
         "bigriver": np.clip(np.array([a["big_river_km"] for a in A]) / np.sqrt(km2), 0, 1), "land": np.ones(len(A))}
    r = {"grass": grassy * 0.9 + 0.2 * heath, "sward": grassy * 0.6 + 0.3 * farm, "browse": shrub + wood * (1 - wood) + 0.05 * wood,
         "heather": heath, "mast": f["oakbeech"], "nuts": 0.3 * f["oakbeech"] + 0.3 * shrub, "fruit": 0.5 * shrub + 0.1 * wood,
         "roots": 0.3 * wood + 0.5 * grassy, "inverts": (1 - wood) * 0.8 + wood * 0.6, "seeds": grassy + 0.3 * farm,
         "aquatic": wet + 0.5 * water, "fish": water, "crops": home * field, "livestock": home * (grassy + field) * 0.5,
         "stores": home.copy()}
    return ids, km2, f, r


def links(land: dict, ids: list):
    ix = {a: i for i, a in enumerate(ids)}
    L = [(ix[a], ix[b], float(e)) for a, b, e in land["links"] if a in ix and b in ix]
    if not L:
        return np.zeros(0, int), np.zeros(0, int), np.zeros(0)
    a, b, e = (np.array(x) for x in zip(*L))
    return a.astype(int), b.astype(int), e


# ------------------------------------------------------------------ biology (the food web's functions)
def selectivity(mass):
    return float(np.clip(1 - np.log10(max(mass, 1.0) / 2.0) / 2.5, 0, 1))


def expand(diet, mass):
    s = selectivity(mass); out = {}
    for it, p in diet.items():
        if it in WK.SPLIT:
            out[it] = p * (0.3 + 0.7 * s)
            out[it + "~coarse"] = p * (1.05 - s)
        else:
            out[it] = p
    return out


def damuth(mass, cls):
    d = 10 ** (4.23 - 0.75 * np.log10(max(mass, 0.001) * 1000.0))
    return d / 30.0 if cls == "carn" else (d / 3.0 if cls == "omni" else d)


def value(q, mass):
    lift = np.clip(np.log10(max(mass, 1.0) / 20.0) / 1.5, 0, 1) * 0.6
    small = np.clip(1 - np.log10(max(mass, 0.01) / 0.5) / 2.0, 0, 1)
    return (q + (1 - q) * lift) * (1 - 0.8 * small) if q < 0.5 else q


def reserve_seasons(mass, hibernate):
    return (0.12 * mass ** 0.33) * (2.0 if hibernate else 1.0)


def suitability(f, k):
    s = np.zeros(len(f["land"]))
    for fe, w in k["hab"].items():
        s = s + w * f.get(fe, 0.0)
    s = np.clip(s, 0, 1)
    for lim, (lo, hi) in (k.get("limits") or {}).items():
        x = f[lim]; w = 0.15 * abs(hi - lo) + 1e-9
        s = s * np.clip((x - lo) / w, 0, 1) * np.clip((hi - x) / w, 0, 1)
    return s


def presence(land: dict, ids: list) -> np.ndarray:
    """People's presence in each area (0 to 1, brief 4b §2.2): each village's falls off with the distance of the area's land from it,
    exp(-d / REACH km), where d puts together the distance between their middles and two-thirds of the area's radius (about the mean
    distance of its land from a point at its middle); the villages' presences add, at most 1. The villages are the home areas."""
    homes = [land["areas"][a] for a in land.get("home", {}).values() if a in land["areas"]] or \
        [x for x in land["areas"].values() if x.get("kind") == "home"]
    homes = [h for h in homes if h.get("settled", True)]                   # a vacant place's land is a node's, but no one lives there
    D = float(WK.REACH["km"])
    out = np.zeros(len(ids))
    for i, a in enumerate(ids):
        x = land["areas"][a]
        if "xy_km" not in x:                                                # a hand-made land without positions: by its kind
            out[i] = {"home": 1.0, "ring": 0.4}.get(x.get("kind"), 0.0)
            continue
        r = math.sqrt(max(float(x["km2"]), 1e-6) / math.pi)
        for h in homes:
            if "xy_km" not in h:
                continue
            d = math.hypot(math.dist(x["xy_km"], h["xy_km"]), 2.0 / 3.0 * r)
            out[i] += math.exp(-d / D)
    return np.clip(out, 0.0, 1.0)


# ------------------------------------------------------------------ the model of one world's land
class Model:
    """What does not change: the areas, their features and foods, the kinds compiled."""

    def __init__(self, land: dict, kinds: dict | None = None, Y: int = 32, knobs: dict | None = None, off=(), runs_off=()):
        """off: kinds a world switches off (engine/features/wild/switches.py, W-69): no land suits them, so they start at none and none come; runs_off:
        the kinds whose runs do not run (engine/features/wild/runs.py)."""
        self.land, self.Y, self.S = land, Y, Y // 4
        self.knobs = knobs or {}
        self.ids, self.km2, self.f, self.res = features(land)
        self.la, self.lb, self.le = links(land, self.ids)
        self.res.update({x + "~coarse": self.res[x] for x in WK.SPLIT})
        self.kinds = {n: dict(k, diet=expand(k["diet"], k["mass"])) for n, k in (kinds or WK.KINDS).items()}
        self.names = list(self.kinds)
        self.suit = {n: suitability(self.f, self.kinds[n]) for n in self.names}
        self.off, self.runs_off = frozenset(off), frozenset(runs_off) | frozenset(off)
        for n_ in self.off & set(self.names):
            self.suit[n_] = np.zeros(len(self.f["land"]))
        self.crowd_at = {n: 3.0 * damuth(self.kinds[n]["mass"], self.kinds[n]["cls"]) * self.knobs.get("crowd", 1.0) for n in self.names}
        self.nodes = [land["areas"][a]["node"] for a in self.ids]
        self.home = np.array([land["areas"][a]["kind"] == "home" and land["areas"][a].get("settled", True) for a in self.ids])
        self.n = len(self.ids)
        self.cap_stock = 1 - (1 - 0.6) ** (1.0 / self.S)                    # a season's share never eaten (0.6, 0.8), as a day's
        self.cap_other = 1 - (1 - 0.8) ** (1.0 / self.S)
        self.provided = set(self.knobs.get("provided") or ())              # foods the engine supplies (its crops, its stores)
        self.busy = presence(land, self.ids)                               # people's presence, by distance (brief 4b §2.2)
        for n_ in self.names:                                              # a shy kind finds busy land worth less
            shy = float(self.kinds[n_].get("shy", 0.8))
            self.suit[n_] = self.suit[n_] * (1 - 0.75 * shy * self.busy)

    def cap(self, food):
        return self.res[food] * WK.FOOD[food]["cap"] * WK.SCALE.get(food.split("~")[0], 1.0)

    def initial(self, seed: int = 0) -> dict:
        """A starting state: each kind at half a real density where its habitat is good, foods at 60% of their caps."""
        st = {"pop": {}, "cond": {}, "stock": {}, "pulse": {}, "carrion": [0.0] * self.n, "mast": {"budget": 0, "th": 3, "years": {}},
              "flower_frost": [False] * self.n, "day": -1}
        for n in self.names:
            k = self.kinds[n]
            st["pop"][n] = list((k["ref"] or 1.0) * k["d0"] * 0.5 * self.suit[n] * (0.0 if k["migrant"] else 1.0))
            st["cond"][n] = [0.6] * self.n
            if k["people"] > 0:
                st.setdefault("wary", {})[n] = [0.0] * self.n                   # naive until hunted (brief 4b §2.1)
        for fd, sp in WK.FOOD.items():
            if sp["type"] == "stock":
                st["stock"][fd] = list(self.cap(fd) * 0.6)
            elif sp["type"] == "pulse":
                st["pulse"][fd] = [0.0] * self.n
        return st


def carrion_keep() -> float:
    """The share of the carrion pool left after a day's decay (its half-life)."""
    return 0.5 ** (1.0 / float(WK.CARRION["half_life_days"]))


def mast_level(st: dict, year: int, frost: bool, draw: float) -> float:
    """The year's mast: the trees' budget builds a year at a time; at its threshold the mast comes unless frost spoiled the
    flowering; the year after a heavy mast fails. draw is a keyed uniform number for the year (0 to 1)."""
    M, L = st["mast"], WK.MAST["levels"]
    key = str(year)
    if key in M["years"]:
        return M["years"][key]
    prev = M["years"].get(str(year - 1))
    M["budget"] += 1
    if prev == L["heavy"]:
        lvl = L["fail"]
    elif M["budget"] >= M["th"]:
        lvl = L["fail"] if frost else L["heavy"]
        if lvl == L["heavy"]:
            lo, hi = WK.MAST["every"]
            M["budget"], M["th"] = 0, lo + int((draw * 7.31) % 1.0 * (hi - lo + 1))
    else:
        lvl = L["fail"] if frost else (L["ordinary"] if (draw * 3.7) % 1.0 < WK.MAST["ordinary_p"] else L["poor"])
    M["years"][key] = lvl
    return lvl


def step(m: Model, st: dict, day: int, weather: dict, draws: dict, take: dict | None = None, scale: dict | None = None,
         history: bool = False) -> dict:
    """One engine day. weather: {node: {temp, low, rain, snow}} for this day; draws: keyed uniform numbers {"mast": u for the year};
    take: {kind: [per-area share taken today by people]} (the acts), or None; history: the days before the run, when people's take is
    the background one, by their presence in each area (brief 4b §2.2; in the run the people hunt for themselves); scale: {food: [per area]}, how
    much of a food the land's stocks hold for the wild kinds where the engine keeps them (D2-202). Returns the day's effects:
    {"eaten": {food: [kg per area]}, "killed": {kind: [head per area]}, "dead": {...}} for the engine's bridge."""
    Y, S, n = m.Y, m.S, m.n
    si, sd = (day % Y) // S, day % S
    year = day // Y
    knobs = m.knobs
    N = {k: np.asarray(v, float) for k, v in st["pop"].items()}
    Yl = {k: np.asarray(v, float) for k, v in (st.get("yearling") or {}).items() if k in N}   # a ranging kind's young (4c §7.1)
    E = {k: np.asarray(v, float) for k, v in st["cond"].items()}
    stock = {k: np.asarray(v, float) for k, v in st["stock"].items()}
    pulse = {k: np.asarray(v, float) for k, v in st["pulse"].items()}
    carrion = np.asarray(st["carrion"], float)
    temp = np.array([weather[nd]["temp"] for nd in m.nodes]); low = np.array([weather[nd]["low"] for nd in m.nodes])
    snow = np.array([1.0 if weather[nd].get("snow") else 0.0 for nd in m.nodes])
    frozen = (low < -3.0) & (temp < 3.0)
    if si == 0 and 5 <= sd <= 7:                                          # frost at the oaks' flowering spoils the year's mast
        st["flower_frost"] = [bool(x) for x in (np.asarray(st["flower_frost"], bool) | (low < -1.5))]
    if si == 0 and sd == 0:
        st["flower_frost"] = [False] * n
    mast = mast_level(st, year, bool(np.mean(st["flower_frost"]) > 0.3) if si >= 2 else False, draws.get("mast", 0.5)) if si >= 2 else 1.0
    # 1. foods grow and rot: warmth beyond the season's mean speeds growth, frost stops it, a dry ground holds grass back
    rain = np.array([weather[nd].get("rain", 1.0) for nd in m.nodes])
    soil_prev = np.asarray(st.get("soil", [1.0] * n), float)
    soil = 0.75 * np.asarray(st.get("soil", [1.0] * n), float) + 0.25 * np.clip(rain / RAIN_MEAN, 0, 3)   # a slow bucket (an
                                                                          # engine day is about 11 real days): 1 at the mean rain
    st["soil"] = [round(float(x), 3) for x in soil]
    LD.step(m, st, day, temp, low, frozen, soil, soil_prev)                          # the fast kinds and the year's warmth (wave 3)
    warm = np.clip(1 + 0.08 * (temp - SEASON_T[si]), 0.4, 1.6) * np.where(frozen, 0.3, 1.0)
    dry = np.clip(0.35 + 0.65 * np.minimum(soil / 0.8, 1.2), 0.3, 1.25)
    WATERED = ("grass", "grass~coarse", "sward", "browse", "browse~coarse", "inverts", "roots")
    for fd, B in stock.items():
        cap = m.cap(fd)
        g = WK.FOOD[fd]["grow"][si] / S * warm * (dry if fd in WATERED else 1.0)
        stock[fd] = B + g * cap * np.clip(1 - B / np.maximum(cap, 1e-9), 0, 1) + 0.02 / S * cap * (B < 0.05 * cap)
    for fd, P in pulse.items():
        sp = WK.FOOD[fd]
        boost = mast if fd == "mast" else (np.clip(1 + 0.12 * (temp - SEASON_T[si]), 0.4, 1.8) if fd in ("fruit", "nuts", "seeds") else 1.0)
        if fd == "seeds":
            boost = boost * np.clip(1.25 - 0.25 * soil, 0.6, 1.2)            # a wet summer spoils seed
        prod = m.res[fd] * sp["prod"] * WK.SCALE.get(fd, 1.0) * sp["season"][si] / S * boost * (0.0 if fd in m.provided else 1.0)
        pulse[fd] = P * (1 - sp["rot"]) ** (1.0 / S) + prod * np.where(frozen, 0.4, 1.0)
    avail = {**stock, **pulse, "carrion": carrion}
    for fd, a_ in (scale or {}).items():                                  # the land's own stocks on a village's land (D2-202)
        for key in (fd, fd + "~coarse"):
            if key in avail:
                avail[key] = avail[key] * np.asarray(a_, float)
    present = {k: m.kinds[k]["migrant"] is None or SEASONS_OF[si] in m.kinds[k]["migrant"] for k in m.names}
    if sd == 0:                                                            # migrants come and go with their seasons
        for k in m.names:
            kd = m.kinds[k]
            if kd["migrant"] is not None:
                ret = st.setdefault("returns", {})
                if not present[k]:
                    if float(np.sum(N[k])) > 0 and k in ret:                    # how many leave of those that came: next year's flocks
                        ret[k]["back"] = round(float(np.clip(np.sum(N[k]) / max(ret[k]["came"], 1e-9), 0.3, 1.2)), 4)
                    N[k] = N[k] * 0.0
                elif SEASONS_OF[si] == kd["migrant"][0]:
                    back = float((ret.get(k) or {}).get("back", 1.0))
                    N[k] = kd["arrive"] * m.suit[k] * knobs.get("arrive", 1.0) * (0.5 + 0.5 * back)
                    ret[k] = {"came": round(float(np.sum(N[k])), 4), "back": back}
    for k in m.names:
        kd = m.kinds[k]
        refuge = 0.1 * m.crowd_at[k] / 3.0 * m.suit[k]
        avail["kind:" + k] = np.maximum(N[k] - refuge, 0) * kd["mass"] * kd["vuln"] if present[k] else np.zeros(n)
    # 2. eating
    want, need = {}, {}
    for k in m.names:
        kd = m.kinds[k]
        if not present[k] or (kd["hibernate"] and si == 3):
            continue
        base = N[k] * WK.KLEIBER[kd["cls"]] * kd["mass"] ** 0.75 * SEASON_DAYS_REAL / S
        need[k] = base
        hungry = base * (1.0 + 0.4 * np.clip(1 - E[k], 0, 1))
        if kd["cls"] == "carn":
            hungry = hungry / (1.0 + N[k] / np.maximum(m.crowd_at[k] * m.suit[k], 1e-9))
        items = [(it, p) for it, p in kd["diet"].items() if it in WK.FOOD or it in m.kinds]
        if not items:
            continue
        sw = kd["switch"] if kd["switch"] is not None else (1.5 if any(x not in WK.FOOD for x in kd["diet"]) else 1.0)
        worth = lambda it: value(WK.FOOD[it]["q"], kd["mass"]) if it in WK.FOOD else 0.95
        w = np.stack([p * worth(it) ** 2 * np.power(np.maximum(avail.get(it if it in WK.FOOD else "kind:" + it, np.zeros(n)), 0) + 1e-6, sw)
                      for it, p in items])
        sh = w / w.sum(0)
        for (it, p), s_ in zip(items, sh):
            key = it if it in WK.FOOD else "kind:" + it
            want.setdefault(key, []).append((k, hungry * s_))
    got = {k: np.zeros(n) for k in need}
    eff = {"eaten": {}, "killed": {}, "dead": {}}
    for key, lst in want.items():
        tot = sum(x for _, x in lst)
        cap_ = np.maximum(avail.get(key, 0.0), 0) * (m.cap_stock if key in stock else m.cap_other)   # a season's 0.6 or 0.8, a day at a time
        if si == 3 and key.split("~")[0] in ("grass", "sward", "heather", "seeds", "roots", "inverts", "browse"):
            cap_ = cap_ * (1 - (0.8 if key.split("~")[0] != "browse" else 0.4) * snow)
        f_ = np.where(tot > cap_, cap_ / np.maximum(tot, 1e-12), 1.0)
        for k, x in lst:
            g = x * f_
            item = key[5:] if key.startswith("kind:") else key
            q = WK.FOOD[item]["q"] if item in WK.FOOD else 0.95
            got[k] += g * value(q, m.kinds[k]["mass"]) / 0.6
            if key.startswith("kind:"):
                prey = key[5:]
                head = g / m.kinds[prey]["mass"] * 1.2
                N[prey] = np.maximum(N[prey] - head, 0)
                eff["killed"][prey] = eff["killed"].get(prey, 0) + head * m.km2
                carrion = carrion + 0.2 * g
            elif key in stock:
                stock[key] = np.maximum(stock[key] - g, 0)
                eff["eaten"][key] = eff["eaten"].get(key, 0) + g * m.km2      # every food: the shared stocks (D2-202)
            elif key in pulse:
                pulse[key] = np.maximum(pulse[key] - g, 0)
                eff["eaten"][key] = eff["eaten"].get(key, 0) + g * m.km2
                by = eff.setdefault("eaten_by", {}).setdefault(key, {})       # by kind, for what stops which (brief 2 §4)
                by[k] = by.get(k, 0) + g * m.km2
            elif key == "carrion":
                carrion = np.maximum(carrion - g, 0)
                eff["eaten"]["carrion"] = eff["eaten"].get("carrion", 0) + g * m.km2   # what the dead in it lose (brief 3 §3)
    carrion = carrion * carrion_keep()                                    # a flow, gone within days (brief 4 §4.6)
    # 3-4. condition, death, birth, people's take
    dis = knobs.get("disease", 0.15)
    wary = {k: np.asarray(v, float) for k, v in (st.get("wary") or {}).items()}
    fade = 0.5 ** (1.0 / float(WK.WARY["half_life_days"]))
    extra = DS.step(m, st, day, N, draws)                                 # named diseases spreading by host and area (wave 4)
    named = DS.hosts_of()
    for k in m.names:
        kd = m.kinds[k]
        if not present[k]:
            continue
        R = reserve_seasons(kd["mass"], kd["hibernate"]) * S
        s_ = np.where(need[k] > 1e-12, got[k] / np.maximum(need[k], 1e-12), 1.0) if k in need else np.zeros(n)
        E[k] = E[k] + (s_ - 1.0) / R
        short = np.clip(-E[k], 0, None) * R / S
        E[k] = np.clip(E[k], 0, 1)
        crowd = N[k] / np.maximum(m.crowd_at[k] * m.suit[k], 1e-9)
        surv = np.exp(-kd["m"] / 4 / S - kd["starve"] * short - dis * crowd ** 2 / S)
        if k in extra:
            surv = surv * np.exp(-extra[k])
        if si == 1 and sd == 0 and kd["migrant"] is None and "epi" in draws and k not in named:   # a background outbreak (02zp §11)
            p_out = np.clip(knobs.get("epi_p0", 0.12) * crowd ** 2, 0, 0.5)
            u = np.asarray(draws["epi"].get(k, np.ones(n)), float)
            surv = np.where(u < p_out, surv * (1 - knobs.get("epi_kill", 0.4)), surv)
        if kd["terr"]:
            tc = N[k] / np.maximum(kd["terr"] * m.suit[k], 1e-9)
            surv = surv * np.exp(-0.5 / S * np.clip(tc - 1, 0, None))
        dead = N[k] * (1 - surv)
        carrion = carrion + dead * kd["mass"] * 0.6
        eff["dead"][k] = dead * m.km2
        if k in Yl:                                                       # the young die first (brief 4c §7.1)
            Yl[k] = np.maximum(Yl[k] - dead, 0.0)
        N[k] = N[k] - dead
        ph = (st.get("phase") or {}).get(k)
        if ph is not None and k in WK.PHASES:                             # the phase clock's deaths (the crash)
            surv = surv * np.exp(-float(WK.PHASES[k]["die"][ph]))
        through = kd.get("litters") == "through"                          # several litters: a share born each day (brief 4b §2.4)
        if (sd == 0 or through) and SEASONS_OF[si] in kd["breed"] and kd["migrant"] is None:
            cond = np.clip(0.2 + 0.8 * E[k], 0, 1) / (1.0 + (dis / 0.15) * crowd ** 2)
            if ph is not None and k in WK.PHASES:
                cond = cond * float(WK.PHASES[k]["breed"][ph])
            if WK.CYCLE.get(k):                                               # a cycler: last year's crowding holds this year's breeding
                lag = np.asarray((st.get("lag") or {}).get(k, N[k]), float) / np.maximum(m.crowd_at[k] * m.suit[k], 1e-9)
                cond = cond / (1.0 + float(WK.CYCLE[k]) * lag ** 2)
            born = N[k] * ((1 + kd["b"] / len(kd["breed"]) * cond) ** ((1.0 / S) if through else 1.0) - 1)
            ranging = bool((kd.get("group") or {}).get("range_km2")) and not through
            N[k] = N[k] + born
            if ranging:                                                       # a ranging kind (brief 4c §7.1): the season's young stay at
                grown = Yl.get(k, np.zeros(n))                                # home, uncounted; at the year's turn last year's are grown
                Yl[k] = born                                                  # and disperse
                if kd.get("fidelity"):
                    st.setdefault("young", {})[k] = [round(float(x), 6) for x in grown * m.km2 * float(WK.DRIFT["young"])]
            elif kd.get("fidelity") and not through:                          # the young that will disperse this season (§2.3)
                st.setdefault("young", {})[k] = [round(float(x), 6) for x in born * m.km2 * float(WK.DRIFT["young"])]
        if k in wary:
            wary[k] = wary[k] * fade
        if take is None:
            if kd["people"] > 0 and history:                                  # people's take by their presence (brief 4b §2.2)
                share = kd["people"] / 4 / S * m.busy
                if k in Yl:
                    Yl[k] = np.maximum(Yl[k] - N[k] * share, 0.0)
                N[k] = N[k] * (1 - share)
                wary[k] = wary.get(k, np.zeros(n)) + float(WK.WARY["take"]) * share
        elif k in take:
            sh = np.clip(np.asarray(take[k], float), 0, 1)
            if k in Yl:
                Yl[k] = np.maximum(Yl[k] - N[k] * sh, 0.0)
            N[k] = N[k] * (1 - sh)
            wary[k] = wary.get(k, np.zeros(n)) + float(WK.WARY["take"]) * sh
    # 5. movement along the links, migrants excepted; a thin immigration from beyond
    smooth = st.setdefault("smooth", {})
    if len(m.la):
        border = np.zeros(n); np.add.at(border, m.la, m.le); np.add.at(border, m.lb, m.le)
        for k in m.names:
            kd = m.kinds[k]
            if kd["migrant"] is not None or kd["move"] <= 0:
                continue
            att = m.suit[k] * (0.3 + E[k]) + 1e-9
            cs = float(kd["diet"].get("carrion", 0.0)) / max(sum(kd["diet"].values()), 1e-9)
            if cs > 0:                                                    # carrion lying there draws its eaters (brief 4b §2.5)
                att = att * (1 + float(WK.CARRION["draw"]) * cs * carrion / (carrion + float(WK.CARRION["draw_ref"])))
            fid = float(kd.get("fidelity") or 0.0)
            home = np.minimum(Yl[k], N[k]) if k in Yl else np.zeros(n)       # the year's young stay at home (brief 4c §7.1)
            C = (N[k] - home) * m.km2
            mv = min(0.6, kd["move"] * knobs.get("move_scale", 1.0)) / S * C * (1 - fid)   # a home range: it wanders less
            wa = att[m.lb] * m.le; wb = att[m.la] * m.le               # a to b drawn by b's attraction, b to a by a's
            tot = np.zeros(n); np.add.at(tot, m.la, wa); np.add.at(tot, m.lb, wb)
            out_ = np.zeros(n); inn = np.zeros(n)
            fa = mv[m.la] * wa / np.maximum(tot[m.la], 1e-12); fb = mv[m.lb] * wb / np.maximum(tot[m.lb], 1e-12)
            np.add.at(out_, m.la, fa); np.add.at(inn, m.lb, fa)
            np.add.at(out_, m.lb, fb); np.add.at(inn, m.la, fb)
            if fid > 0:                                                   # and drifts toward land that has been emptier (§2.3)
                sm = np.asarray(smooth.get(k, N[k]), float)
                rel = sm / att
                ea = np.clip((rel[m.la] - rel[m.lb]) / np.maximum(rel[m.la], 1e-12), 0, 1)   # how much emptier b is than a
                eb = np.clip((rel[m.lb] - rel[m.la]) / np.maximum(rel[m.lb], 1e-12), 0, 1)
                dr = float(WK.DRIFT["drift"])
                fa = dr * C[m.la] * m.le / np.maximum(border[m.la], 1e-12) * ea
                fb = dr * C[m.lb] * m.le / np.maximum(border[m.lb], 1e-12) * eb
                Y_ = np.asarray((st.get("young") or {}).get(k, np.zeros(n)), float)
                if Y_.any() and SEASONS_OF[si] in kd["breed"]:            # the season's young disperse, the emptier land first
                    ya = att[m.lb] * m.le * (1 + ea); yb = att[m.la] * m.le * (1 + eb)
                    yt = np.zeros(n); np.add.at(yt, m.la, ya); np.add.at(yt, m.lb, yb)
                    go = np.minimum(Y_ / max(S - sd, 1), C)
                    fa = fa + go[m.la] * ya / np.maximum(yt[m.la], 1e-12)
                    fb = fb + go[m.lb] * yb / np.maximum(yt[m.lb], 1e-12)
                    st["young"][k] = [round(float(x), 6) for x in np.maximum(Y_ - go, 0)]
                np.add.at(out_, m.la, fa); np.add.at(inn, m.lb, fa)
                np.add.at(out_, m.lb, fb); np.add.at(inn, m.la, fb)
            C = C - np.minimum(out_, C) + inn
            N[k] = np.maximum(C / m.km2, 0) + home
    tau = float(WK.DRIFT["tau"])
    for k in m.names:                                                     # the density a home range remembers (§2.3)
        if m.kinds[k].get("fidelity"):
            sm = np.asarray(smooth.get(k, N[k]), float)
            smooth[k] = [round(float(x), 6) for x in sm + (N[k] - sm) / tau]
    P = st.get("pressure") or {}                                          # hunted areas: the shy leave, and come back as it fades
    for k, share in WK.HUNTED["flee"].items():
        if k in N and k in P and len(m.la):
            p_ = np.asarray(P[k], float)
            go = N[k] * m.km2 * np.clip(float(share) * p_, 0, 0.5)
            deg = np.zeros(n)
            np.add.at(deg, m.la, 1.0); np.add.at(deg, m.lb, 1.0)
            inn = np.zeros(n)
            np.add.at(inn, m.lb, go[m.la] / np.maximum(deg[m.la], 1)); np.add.at(inn, m.la, go[m.lb] / np.maximum(deg[m.lb], 1))
            N[k] = np.maximum((N[k] * m.km2 - go + inn) / m.km2, 0)
    if P:
        st["pressure"] = {k: [round(float(x) * float(WK.HUNTED["fade"]), 3) for x in v] for k, v in P.items()}
    for k in m.names:
        kd = m.kinds[k]
        if kd["migrant"] is None:
            N[k] = N[k] + 0.002 / S * m.suit[k] * (kd["ref"] or 1.0) * (~m.home)
    if sd == 0 and si == 0:                                               # the phase clocks step a year (02zp §23)
        P_ = st.setdefault("phase", {})
        for k, pc in WK.PHASES.items():
            order = pc["order"]
            cur = P_.get(k, order[int(float(draws.get("mast", 0.5)) * len(order)) % len(order)])
            frosty = float(np.mean(st.get("winter_frozen", [0]))) >= float(pc.get("hard_winter", 99))
            prev = ((st.get("mast") or {}).get("years") or {}).get(str(year - 1))
            held = (st.get("phase_held") or {}).get(k, False)
            step_ = 0 if frosty and cur == "increase" and not held else 1
            st.setdefault("phase_held", {})[k] = step_ == 0
            if pc.get("mast_ahead") and prev is not None and float(prev) >= float(WK.MAST["levels"]["heavy"]) and cur == "low":
                step_ = 2 if order.index(cur) + 2 < len(order) else 1
            P_[k] = order[(order.index(cur) + step_) % len(order)]
        st["winter_frozen"] = [0] * n
    if si == 3:
        st["winter_frozen"] = [int(x) + int(bool(f_)) for x, f_ in zip(st.get("winter_frozen", [0] * n), frozen)]
    if sd == 0 and si == 0:                                               # the year's mean crowding, kept for the cyclers
        st["lag"] = {k: [round(float(x), 6) for x in (0.5 * np.asarray((st.get("lag_acc") or {}).get(k, N[k]), float) + 0.5 * N[k])]
                     for k in WK.CYCLE if k in N}
        st["lag_acc"] = {}
    acc = st.setdefault("lag_acc", {})
    for k in WK.CYCLE:
        if k in N:
            acc[k] = [round(float(x), 6) for x in (0.9 * np.asarray(acc.get(k, N[k]), float) + 0.1 * N[k])]
    st["wary"] = {k: [round(float(x), 4) for x in v] for k, v in wary.items()}
    st["pop"] = {k: [round(float(x), 6) for x in v] for k, v in N.items()}
    if Yl:                                                                # the year's young, never more than are there (4c §7.1)
        st["yearling"] = {k: [round(float(x), 6) for x in np.clip(v, 0, N[k])] for k, v in sorted(Yl.items())}
    st["cond"] = {k: [round(float(x), 4) for x in v] for k, v in E.items()}
    st["stock"] = {k: [round(float(x), 2) for x in v] for k, v in stock.items()}
    st["pulse"] = {k: [round(float(x), 2) for x in v] for k, v in pulse.items()}
    st["carrion"] = [round(float(x), 2) for x in carrion]
    st["day"] = day
    st["mast_now"] = mast
    return eff


SEASONS_OF = WK.SEASONS
