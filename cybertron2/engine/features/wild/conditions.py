"""The wild's conditions: the vocabulary of when (kinds.WHEN), the regimes and their kills, the season's window, legends, frozen water and the cold's push to open water (moved from layer.py).
"""
from __future__ import annotations

import numpy as np
from cybertron2.engine.features.wild import runs as RU
from cybertron2.engine.features.wild.ecology import RAIN_MEAN
from cybertron2.engine.features.wild.kinds import LEGENDS
from cybertron2.engine.features.wild.kinds import MAST
from cybertron2.engine.features.wild.kinds import OPEN_WATER
from cybertron2.engine.features.wild.kinds import PUSHED
from cybertron2.engine.features.wild.kinds import REGIMES
from cybertron2.engine.features.wild.kinds import WHEN
from cybertron2.engine.features.wild import layer as WL
from cybertron2.engine.features.weather import api as EV


def _seed_legends(w) -> None:
    """At world build, seldom: a legendary beast of a kind present in the world (D2-195), in the area its kind is thickest."""
    st = w.s["wild"].get("state") or {}
    if not st.get("pop"):
        return
    m = WL.model(w)
    out = {}
    for kind, lg in sorted(LEGENDS.items()):
        if kind not in st["pop"]:
            continue
        counts = [float(st["pop"][kind][i]) * float(m.km2[i]) for i in range(m.n)]
        scale = float((w.spec.get("wild") or {}).get("legend_scale", 1.0))   # an experiment's knob: how seldom
        if sum(counts) < 1.0 or w.rng("wild-legend", kind).random() >= float(lg["p"]) * scale:
            continue
        i = max(range(m.n), key=lambda j: (counts[j] * (0.0 if m.home[j] else 1.0), -j))
        out[kind] = {"name": lg["name"], "area": m.ids[i], "alive": True}
    w.s["wild"]["legends"] = out


def REGIMES_ON(w, node) -> dict:
    """The rare regimes holding at a village today (kinds.REGIMES)."""
    st = (w.s.get("wild") or {}).get("state") or {}
    land = (w.s.get("wild") or {}).get("land") or {}
    out = {}
    for name, rg in REGIMES.items():
        if not cond(w, node, rg.get("if")):
            continue
        if rg.get("of"):
            m = WL.model(w)
            ri = next((i for i, a in enumerate(m.ids) if land["areas"][a]["kind"] == "ring" and land["areas"][a]["node"] == node), None)
            if ri is None or float(st["pop"][rg["of"]][ri]) < float(rg["least"]):
                continue
        out[name] = rg
    return out


def _regime_kills(w, m, st) -> None:
    """A rare regime's kill among kinds (a great freeze: the fowl, the owls), in each area of a village where it holds."""
    for node in sorted(set(m.nodes)):
        on_ = REGIMES_ON(w, node) if node in w.s["nodes"] else {}
        for name, rg in on_.items():
            for k, share in (rg.get("kill") or {}).items():
                if k in st["pop"]:
                    st["pop"][k] = [float(x) * (1 - float(share)) if m.nodes[i] == node else float(x) for i, x in enumerate(st["pop"][k])]


def _season_window(w, day, seasons) -> bool:
    cal = w.calendar(day)
    si = ["spring", "summer", "autumn", "winter"].index(cal["season"])
    sd = int(cal["day"]) - 1
    return si in seasons and seasons[si][0] <= sd <= seasons[si][1]


def _level_name(x) -> str:
    L = MAST["levels"]
    return min(L, key=lambda k: abs(float(L[k]) - float(x)))


def _frozen_day(w, node, day) -> bool:
    v = WL._wx(w, node, day)
    return v["low"] < -3.0 and v["temp"] < 3.0


def frozen_run(w, node, day=None, most=6) -> int:
    day = w.d if day is None else day
    n = 0
    while n < most and day - n >= 0 and _frozen_day(w, node, day - n):
        n += 1
    return n


def _home_i(w, m, node):
    land = (w.s.get("wild") or {}).get("land") or {}
    aid = (land.get("home") or {}).get(node)
    return m.ids.index(aid) if aid in m.ids else None


def _water_parts(m, i) -> dict:
    """An area's water as shares of its land, by how long each stays open in a frost (kinds.OPEN_WATER): its lakes, its big river,
    and the rest (the small waters: pools, brooks, ponds), from the land summary (engine/features/wild/areas.py) as the ecology's `water` feature."""
    a = m.land["areas"][m.ids[i]]
    km2 = max(float(m.km2[i]), 1e-6)
    total = float(m.f["water"][i])
    lake = min(total, float(a.get("lake_km2", 0.0)) / km2)
    big = min(total - lake, 0.6 * float(a.get("big_river_km", 0.0)) * float(m.land.get("km", 0.15)) / km2)
    return {"small": max(0.0, total - lake - big), "big river": big, "lake": lake}


def open_water(w, m, i, node, day=None, kind=None) -> float:
    """The cold's push at area i (brief 5 §4; kinds.OPEN_WATER, PUSHED): what a pushed kind's density at the water is multiplied by.
    1 with no hard frost at the node or no water in the area; on a frost of n nights in a row, its wet ground and water over the
    water still open (each part open while n is within its `hold`), at most the kind's `most`; 0 when all of it is frozen over."""
    parts = _water_parts(m, i)
    total = sum(parts.values())
    if total <= 1e-9:
        return 1.0
    hold = OPEN_WATER["hold"]
    n = frozen_run(w, node, day, most=max(int(x) for x in hold.values()) + 1)
    if n <= 0:
        return 1.0
    open_ = sum(v for k, v in parts.items() if n <= int(hold[k]))
    if open_ <= 1e-9:
        return 0.0
    most = float((PUSHED.get(kind) or {}).get("most", max([float(v["most"]) for v in PUSHED.values()] or [1.0])))
    return min(most, (float(m.f["wet"][i]) + total) / open_)


def at_water(w, pid):
    """Whether a parcel is at the water, and how: "water" (a water parcel, or one a river runs through) or "small" (only a brook);
    None off the water."""
    par = w.s["parcels"].get(pid) or {}
    riv = (par.get("land") or {}).get("river")
    if par.get("cover") == "water" or riv == "river":
        return "water"
    return "small" if riv == "brook" else None


def pushed(w, m, node, pid, kind, i, day=None) -> float:
    """A kind's density at a parcel in area i by the cold's push (open_water): 1 for a kind not pushed, or off the water; at a brook
    only while the small waters are open."""
    if kind not in PUSHED:
        return 1.0
    how = at_water(w, pid)
    if how is None:
        return 1.0
    f_ = open_water(w, m, i, node, day, kind)
    if how == "small" and f_ != 1.0 and frozen_run(w, node, day, most=int(OPEN_WATER["hold"]["small"]) + 1) > int(OPEN_WATER["hold"]["small"]):
        return 0.0
    return f_


def _season_of(w, day):
    cal = w.calendar(day)
    return ["spring", "summer", "autumn", "winter"].index(cal["season"]), int(cal["day"]) - 1


def cond(w, node, c, kind=None, m=None, st=None, ri=None, day=None, ctx=None) -> bool:
    """Whether a condition (kinds.WHEN's vocabulary) holds at a village on a day: every key must hold."""
    day = w.d if day is None else day
    st = st if st is not None else (w.s.get("wild") or {}).get("state") or {}
    for key, v in (c or {}).items():
        if key == "seasons":
            if not _season_window(w, day, v):
                return False
        elif key == "frozen_run":
            if frozen_run(w, node, day) < int(v):
                return False
        elif key == "snow":
            if bool(EV.snow_lying(w, node, day)) != bool(v):
                return False
        elif key in ("mast", "mast_last"):
            Y = w.year_days()
            k0 = WL.eco_day(w, day)
            si, year = (k0 % Y) // (Y // 4), k0 // Y
            yr = year if key == "mast" else (year - 1 if si < 2 else year - 1)
            lv = ((st.get("mast") or {}).get("years") or {}).get(str(yr))
            if key == "mast" and si < 2:
                return False
            if lv is None or _level_name(lv) not in v:
                return False
        elif key == "hungry":
            if kind is None or ri is None or 1.0 - float(np.asarray(st["cond"][kind])[ri]) < float(v):
                return False
        elif key == "pressure":
            if kind is None or ri is None or float(((st.get("pressure") or {}).get(kind) or [0.0] * (ri + 1))[ri]) < float(v):
                return False
        elif key == "hard_winter":
            Y, S = w.year_days(), w.year_days() // 4
            k0 = WL.eco_day(w, day)
            start = day - ((k0 % Y) - 3 * S) if (k0 % Y) >= 3 * S else day - (k0 % Y) - S
            if sum(1 for d in range(max(0, start), max(0, start) + S) if d <= day and _frozen_day(w, node, d)) < int(v):
                return False
        elif key == "open_water":
            m_ = m if m is not None else WL.model(w)
            hi = _home_i(w, m_, node)
            f_ = open_water(w, m_, hi, node, day) if hi is not None else 1.0
            if ("frozen over" if f_ <= 0.0 else ("crowded" if f_ > 1.0 + 1e-6 else "open")) != v:
                return False
        elif key == "rain_after_dry":
            if WL._wx(w, node, day)["rain"] < 1.5 * RAIN_MEAN or any(WL._wx(w, node, day - k)["rain"] >= 0.5 * RAIN_MEAN for k in range(1, int(v) + 1)):
                return False
        elif key == "tomorrow":
            t = WL._wx(w, node, day + 1)
            if v.get("frozen") and not (t["low"] < -3.0 and t["temp"] < 3.0):
                return False
            if v.get("rain") and t["rain"] < RAIN_MEAN:
                return False
        elif key == "wet":
            if bool(EV.wet(w, node, day)) != bool(v):
                return False
        elif key == "wounded":
            wd = (st.get("wounded") or {})
            if not any(k_.startswith(f"{kind}@") and day - int(d_) <= 2 for k_, d_ in wd.items()):
                return False
        elif key == "river_run":                                          # the village's water on a river that runs (brief 5 §2)
            if not (w.s.get("wild") or {}).get("land") or not st.get("pop"):
                here_run = False
            else:
                here_run = RU.on_river(m if m is not None else WL.model(w), node)
            if here_run != bool(v):
                return False
        elif key == "not":
            if cond(w, node, v, kind, m, st, ri, day, ctx):
                return False
    return True


def effects(w, node, kind, m=None, st=None, ri=None, day=None) -> dict:
    """What a kind's conditional layers do at a village today (kinds.WHEN): drive, bold, danger, flee and detect multiply; targets
    add; lone allows a group of one."""
    out = {"drive": 1.0, "bold": 0.0, "danger": 1.0, "flee": 1.0, "detect": 1.0, "targets": [], "lone": False}
    for row in WHEN.get(kind) or []:
        if not cond(w, node, row.get("if"), kind, m, st, ri, day):
            continue
        for k in ("drive", "danger", "flee", "detect"):
            out[k] *= float(row.get(k, 1.0))
        out["bold"] = max(out["bold"], float(row.get("bold", 0.0)))
        out["targets"] += list(row.get("targets") or [])
        out["lone"] = out["lone"] or bool(row.get("lone"))
    if kind is not None:
        wd = ((st if st is not None else (w.s.get("wild") or {}).get("state") or {}).get("wounded") or {})
        d = w.d if day is None else day
        if any(k_.startswith(f"{kind}@") and d - int(v) <= 2 for k_, v in wd.items()):
            out["danger"] *= 2.0                                               # a wounded beast lying up
    return out
