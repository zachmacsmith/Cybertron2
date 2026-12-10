"""The wild layer's signs at a place (wild_layer.md §3.6, D2-199; waves 3 to 5, brief 5, the signs pass): what the wild kinds' numbers,
traces, meals, mast, loads, conditional layers, sites, runs, thaw, wariness, rare regimes and diseases show to someone there. Each is a
source `(here, add)` the place's signs call in order (signs.facts and its parcels' loop); the rows' data is in the kinds' tables.
Moved whole from engine/signs.py (W-112): the feature's signs live with the feature."""
from __future__ import annotations

from cybertron2.engine.bundles import spot_rows
from cybertron2.engine.features.weather.api import event_context
from cybertron2.engine.features.wild import layer as WL
from cybertron2.engine.features.wild import groups as WGR
from cybertron2.engine.features.wild import methods as MT
from cybertron2.engine.features.wild import river as RV
from cybertron2.engine.features.wild import runs as RU
from cybertron2.engine.features.wild.kinds import DISEASE_SIGNS
from cybertron2.engine.features.wild.kinds import EATEN_SIGNS
from cybertron2.engine.features.wild.kinds import EXPERT_KILL
from cybertron2.engine.features.wild.kinds import EXPERT_SIGNS
from cybertron2.engine.features.wild.kinds import KILL_READINGS
from cybertron2.engine.features.wild.kinds import LEADERS
from cybertron2.engine.features.wild.kinds import LEGENDS
from cybertron2.engine.features.wild.kinds import LOADS
from cybertron2.engine.features.wild.kinds import LOAD_READ
from cybertron2.engine.features.wild.kinds import LOAD_SIGNS
from cybertron2.engine.features.wild.kinds import MARKERS
from cybertron2.engine.features.wild.kinds import MAST
from cybertron2.engine.features.wild.kinds import MAST_SIGNS
from cybertron2.engine.features.wild.kinds import MAST_WINDOWS
from cybertron2.engine.features.wild.kinds import OPEN_WATER
from cybertron2.engine.features.wild.kinds import RAID_SIGNS
from cybertron2.engine.features.wild.kinds import RAVENS_OVER
from cybertron2.engine.features.wild.kinds import REGIMES
from cybertron2.engine.features.wild.kinds import RUNS
from cybertron2.engine.features.wild.kinds import RUN_SIGNS
from cybertron2.engine.features.wild.kinds import SCARE_WORDS
from cybertron2.engine.features.wild.kinds import SIGNS
from cybertron2.engine.features.wild.kinds import SITE_SIGNS
from cybertron2.engine.features.wild.kinds import WATCH_SIGNS
from cybertron2.engine.features.wild.kinds import WEATHER_LEADS
from cybertron2.engine.features.wild.kinds import WHEN
from cybertron2.engine.features.wild import riverside as WRS
from cybertron2.engine.features.wild import setgear as WSG
from cybertron2.engine.features.building import api as BL
from cybertron2.engine.features.wild import mills as WMI
from cybertron2.engine.features.wild import vermin as WVE
from cybertron2.engine.data import CROPS, NOTICING, RESOURCES, TECHNIQUES, WATER_WORKS
from cybertron2.engine import things as TH
from cybertron2.engine.features.wild import conditions as WCN
from cybertron2.engine.features.herding import api as HG


def presence(here, add) -> None:
    """What the wild kinds' numbers round this village show (wild_layer.md §3.6): each kind's presence rows (kestrels over the grass,
    howling at night, ravens over a kill), the highest its numbers reach, read two ways (`knows`/`lay`). Data in the kinds' rows."""
    w = here._w
    wild = w.s.get("wild") or {}
    if not wild.get("state"):
        return
    import numpy as np
    m = WL.model(w)
    land = wild["land"]
    ring = next((i for i, a in enumerate(m.ids) if land["areas"][a]["kind"] == "ring" and land["areas"][a]["node"] == here.node), None)
    if ring is None:
        return
    spot = next((pid for pid, p in sorted(here.parcels().items()) if p["cover"] in ("forest", "scrub", "heath")),
                next(iter(sorted(here.parcels())), None))
    if spot is None:
        return
    st = wild["state"]
    far = [i for i in WL._reach(m, land, here.node, "far") if land["areas"][m.ids[i]]["kind"] != "home"]
    rows = []
    for kind, row in sorted(RESOURCES.items()):
        for pr in row.get("presence") or []:
            if kind not in st["pop"]:
                continue
            if pr["where"] == "far":
                v = sum(float(st["pop"][kind][i]) * float(m.km2[i]) for i in far)
                hit = v >= float(pr.get("count", 1))
            else:
                at = m.ids.index(land["home"][here.node]) if pr["where"] == "home" and here.node in land.get("home", {}) else ring
                v = float(st["pop"][kind][at])
                hit = ("min" in pr and v >= float(pr["min"])) or ("max" in pr and v <= float(pr["max"]))
            if hit:
                rows.append((kind, pr))
                break
    if float(np.asarray(st["carrion"])[ring]) >= float(RAVENS_OVER["min_carrion"]):
        rows.append(("raven", RAVENS_OVER))
    x = event_context(here, here.parcels()[spot]["name"], here.day)
    for i, (kind, pr) in enumerate(rows):
        for key in ("lay", "knows", "expert"):
            if pr.get(key):
                row = dict(when=lambda x: True, own=0.5, sense="sound" if "calling" in pr[key] or "howling" in pr[key] else "sight",
                           tags=["animals"], text=lambda x, t=pr[key]: t)
                kw = {"knows": "expert:hunt"} if key == "expert" else {key: "hunt"}
                spot_rows(here, [row], x, [f"parcel:{spot}"], here.node, spot, add, name=f"wildp{i}{key}", **kw)


def _emit(here, rows, x, sub, pid, add, name, fmt, age, who=None, tags=("animals", "farming"), key="hunt") -> None:
    """A bundle of wild signs from the kinds' data (kinds.SIGNS and the like): each row in its ages and conditions, read by the
    practised (`knows`), by the rest (`lay`) or by anyone, a watcher's row only by the one who watched; the one rule gives the chance."""
    for j, r in enumerate(rows):
        lo, hi = r["ages"]
        if not lo <= age <= hi or (r.get("cond") == "snow" and not x.snow):
            continue
        only = None
        if r.get("who") == "watcher":
            if not who:
                continue
            only = [who]
        row = dict(when=lambda x: True, own=r["own"], sense=r["sense"], tags=list(tags), text=lambda x, t=r["text"].format(**fmt): t)
        if r.get("knack"):
            row["knack"] = r["knack"]
        if r.get("cond") == "night":
            row["night"] = True
        kw = {r["read"]: key} if r["read"] in ("lay", "knows") else ({"knows": f"expert:{key}"} if r["read"] == "expert" else
                                                                       ({"knows": "elder"} if r["read"] == "elder" else {}))
        spot_rows(here, [row], x, sub, here.node, pid, add, name=f"{name}{j}", only=only, **kw)


def _kinds_word(kind) -> str:
    """A wild kind as many: 'wolves', 'foxes', 'wild boar', 'brown bears' (signs pass, 17 Nov)."""
    same = {"wild boar", "red deer", "roe deer", "fallow deer", "deer", "sheep"}
    if kind in same:
        return kind
    if kind.endswith("f"):
        return kind[:-1] + "ves"
    p = TH._plural(kind)
    return p if p != kind else kind + "s"


def traces(here, pid, p, sub, add) -> None:
    """What wild groups left on this parcel (wild_layer.md §3.5-3.6, D2-197): the kind's bundle for each trace (at the wood's edge,
    a raid, turned by a watch), and a watch's own night; read two ways by `knows`/`lay`, in the kinds' data."""
    for i, tr in enumerate(((here._w.s.get("wild") or {}).get("traces") or {}).get(pid, [])):
        age = here.day - int(tr["day"])
        if not 0 <= age <= 3:
            continue
        x = event_context(here, p["name"], tr["day"], n=tr["n"])
        scare = SCARE_WORDS.get(tr.get("scare"), tr.get("scare") or "watch")
        fmt = dict(n=tr["n"], place=p["name"], scare=scare, beast=tr.get("beast") or "beast", house=tr.get("house") or "the house",
                   kinds=_kinds_word(tr.get("kind") or "beast"))
        what, _, sort = tr["what"].partition(":")
        by_kind = RAID_SIGNS.get(sort) or {} if sort else {}
        rows = (by_kind.get(tr.get("kind")) or by_kind.get("*") if sort else None) or (SIGNS.get(tr.get("kind")) or {}).get(what) \
            or WATCH_SIGNS.get(what) or []
        rows = list(rows) + list((EXPERT_SIGNS.get(tr.get("kind")) or {}).get(what) or [])
        g = WL.group_at(here._w, tr.get("kind"), here.node)[1] or {}        # its group, or the ranging one there (brief 4c §7.2)
        ld = LEADERS.get(tr.get("kind"))
        if ld and what in ("edge", "raid"):
            lr = g.get("leader") or {}
            rows += list(ld["rows"]) if lr.get("alive") else (list(ld["dead_rows"]) if lr.get("died") is not None else [])
        _emit(here, rows, x, sub, pid, add, f"wild{i}", fmt, age, who=tr.get("by"))
        if what in ("raid", "tried") and tr.get("by"):
            _emit(here, WATCH_SIGNS["failed"], x, sub, pid, add, f"wild{i}f", fmt, age, who=tr.get("by"))


def eaten(here, add) -> None:
    """What the wild kinds ate of this village's crops and stores in the night (the bridge's losses, kept in `wild.eaten`): on its
    fields and in its stores, plainer the more was lost."""
    rec = ((here._w.s.get("wild") or {}).get("eaten") or {}).get(here.node)
    if not rec:
        return
    age = here.day - int(rec["day"])
    for food in ("crops", "stores"):
        share = float(rec.get(food, 0.0))
        if share < 0.002:
            continue
        scale = min(1.5, share / 0.01)
        rows = [dict(r, own=r["own"] * scale) for r in EATEN_SIGNS[food]]
        if food == "crops":
            for pid in WGR._fields(here._w, here.node)[:2]:
                p = here.parcels()[pid]
                x = event_context(here, p["name"], rec["day"])
                _emit(here, rows, x, [f"parcel:{pid}"], pid, add, "wildeat", dict(place=p["name"]), age)
        else:
            for bid in sorted(BL.ids(here)):
                vm = BL.kept(here, bid, "vermin") or {}
                nm, pid, st = BL.name_of(here, bid), BL.parcel_of(here, bid), BL.store_of(here, bid)
                if vm.get("day") is not None and int(vm["day"]) == int(rec["day"]) and EATEN_SIGNS.get(vm.get("where")):   # by where (u5 §5)
                    x = event_context(here, nm, rec["day"])
                    rows_b = [dict(r, own=r["own"] * scale) for r in EATEN_SIGNS[vm["where"]]]
                    _emit(here, rows_b, x, [f"building:{bid}"], pid, add, "wildeat",
                               dict(place=nm, what=vm.get("what") or "food"), age)
                elif st and WVE._store_food(here._w, here.node) > 0 and any(
                        it in WVE.DRY_STORES and q > 0 for it, q in (here._w.s["containers"].get(st, {}).get("goods") or {}).items()):
                    x = event_context(here, nm, rec["day"])
                    _emit(here, rows, x, [f"building:{bid}"], pid, add, "wildeat", dict(place=nm), age)


def mast(here, add) -> None:
    """The oaks' mast on this village's woods, as it comes (kinds.MAST_WINDOWS): heavy catkins or frost-blackened flowers in the
    spring, acorns thick or none in the autumn; the practised read what follows for the boar and the swine."""
    w = here._w
    wild = w.s.get("wild") or {}
    st, land = wild.get("state"), wild.get("land") or {}
    if not st or here.node not in land.get("home", {}):
        return
    wood = next((pid for pid, p in sorted(here.parcels().items()) if p["cover"] == "forest"), None)
    if wood is None:
        return
    cal = here.calendar()
    si, sd = ["spring", "summer", "autumn", "winter"].index(cal["season"]), int(cal["day"]) - 1
    m = WL.model(w)
    i = m.ids.index(land["home"][here.node])
    L = MAST["levels"]
    year = int(cal.get("year", 0))
    level = None
    if si == MAST_WINDOWS["flowering"][0] and MAST_WINDOWS["flowering"][1] <= sd <= MAST_WINDOWS["flowering"][2]:
        M = st.get("mast") or {}
        if bool((st.get("flower_frost") or [False] * m.n)[i]):
            level, rows = "frost", MAST_SIGNS["flowering"]["frost"]
        elif M.get("years", {}).get(str(year - 1)) != L["heavy"] and int(M.get("budget", 0)) + 1 >= int(M.get("th", 3)):
            level, rows = "heavy", MAST_SIGNS["flowering"]["heavy"]
    elif si == MAST_WINDOWS["fallen"][0] and MAST_WINDOWS["fallen"][1] <= sd <= MAST_WINDOWS["fallen"][2]:
        now = st.get("mast_now")
        if now is not None and float(now) >= L["heavy"]:
            level, rows = "heavy", MAST_SIGNS["fallen"]["heavy"]
        elif now is not None and float(now) <= L["fail"]:
            level, rows = "fail", MAST_SIGNS["fallen"]["fail"]
    if level is None:
        return
    p = here.parcels()[wood]
    x = event_context(here, p["name"], here.day)
    _emit(here, rows, x, [f"parcel:{wood}"], wood, add, f"wildmast{level}", dict(place=p["name"]), 0, tags=("animals", "land"))


def loads(here, add) -> None:
    """The fast kinds round this village (engine/features/wild/loads.py): a load's level as it rises past its mark, read by the practised in the
    work it bears on (kinds.LOAD_READ) and by anyone; its harm on the field it fell on; and the year's markers on the day each comes,
    with the lore the practised hold of it (some of which holds and some not: kinds.MARKERS)."""
    w = here._w
    wild = w.s.get("wild") or {}
    st, land = wild.get("state"), wild.get("land") or {}
    if not st or not st.get("loads") or here.node not in land.get("home", {}):
        return
    m = WL.model(w)
    i = m.ids.index(land["home"][here.node])
    L = st["loads"]
    si = (WL.eco_day(w) % w.year_days()) // (w.year_days() // 4)
    pars = sorted(here.parcels().items())
    spot = lambda covers: next((pid for pid, p in pars if p["cover"] in covers), pars[0][0] if pars else None)

    def emit(rows, pid, name, read, age=0, fmt=None):
        if pid is None:
            return
        p = here.parcels()[pid]
        rows = [r for r in rows if r["read"] == "all" or read]                 # a reading needs a practice to read it by
        x = event_context(here, p["name"], here.day - age)
        _emit(here, rows, x, [f"parcel:{pid}"], pid, add, name, dict(place=p["name"], **(fmt or {})), age,
                   tags=("animals", "farming", "season"), key=read or "hunt")
    prev = L.get("prev") or {}
    for k, spec in sorted(LOADS.items()):
        sg = LOAD_SIGNS.get(k)
        if not sg or si not in spec["seasons"]:
            continue
        now = float(L["level"][k][i])
        was = float((prev.get(k) or L["level"][k])[i])
        if now >= float(sg["least"]) and (was < float(sg["least"]) or now > 1.15 * was):     # a change: rising past its mark
            covers = (spec.get("feeds") or {}).get("covers") or ["field"]
            emit(sg["level"], spot(covers), f"wildload{k[:4]}", LOAD_READ.get(k))
    for pid, ks in sorted((wild.get("hits") or {}).items()):
        for k, hit in sorted(ks.items()):
            if pid in here.parcels() and k in LOAD_SIGNS and hit["share"] >= 0.005:
                emit(LOAD_SIGNS[k]["harm"], pid, f"wildhit{k[:4]}", LOAD_READ.get(k), age=here.day - int(hit["day"]))
    day = WL.eco_day(w)
    for name, mk in sorted(MARKERS.items()):
        d0 = ((L.get("marks") or {}).get(name) or [None] * m.n)[i]
        if d0 is not None and 0 <= day - int(d0) <= 0:
            off = (int(d0) % w.year_days()) - int(mk.get("usual", int(d0) % w.year_days()))
            when = "early" if off <= -2 else "late" if off >= 2 else "at its usual time"
            when2 = "sooner than most years" if off <= -2 else "later than most years" if off >= 2 else "as in most years"
            rows = list(mk["rows"])
            if mk.get("times"):                                             # the saying it times, from the families' lore (brief 2 K1)
                cal = here.calendar()
                half = ("early" if int(cal["day"]) <= max(1, w.season_len // 2) else "late", cal["season"])
                from cybertron2.engine.features.farming import api as FM
                best, good = FM.sowing_times(w.season_len).get(mk["times"], ([], []))
                if half in best or half in good:
                    rows.append({"read": "knows", "sense": rows[0]["sense"], "own": 0.7, "ages": [0, 0],
                                 "text": mk["say"].format(crop=CROPS[mk["times"]]["names"][0])})
            emit(rows, spot(["scrub", "forest", "pasture", "meadow", "field"]), f"wildmark{name[:4]}", mk.get("read"),
                 fmt={"when": when, "when2": when2})


def when(here, add) -> None:
    """The signs of a kind's conditional layers and phases (kinds.WHEN rows with rows: the rut, the frost, the young dispersing),
    shown the day a row starts to hold (a change, not a standing fact; on a run's first day all that holds is news), for kinds
    about the village; and the signs that lead the
    weather (kinds.WEATHER_LEADS) on the day they hold."""
    w = here._w
    wild = w.s.get("wild") or {}
    st, land = wild.get("state") or {}, wild.get("land") or {}
    if not st.get("pop") or here.node not in land.get("home", {}):
        return
    m = WL.model(w)
    ri = next((i for i, a in enumerate(m.ids) if land["areas"][a]["kind"] == "ring" and land["areas"][a]["node"] == here.node), None)
    if ri is None:
        return
    spot = next((pid for pid, p in sorted(here.parcels().items()) if p["cover"] in ("forest", "scrub")),
                next(iter(sorted(here.parcels())), None))
    if spot is None:
        return
    far = [i for i in WL._reach(m, land, here.node, "far") if land["areas"][m.ids[i]]["kind"] != "home"]
    about = lambda k: k in st["pop"] and sum(float(st["pop"][k][i]) * float(m.km2[i]) for i in (far if (WL._near(k) or {}).get("gather") == "far" else [ri])) >= 1.0
    x = event_context(here, here.parcels()[spot]["name"], here.day)
    for kind, rows in sorted(WHEN.items()):
        if not about(kind):
            continue
        for j, row in enumerate(rows):
            if not row.get("rows"):
                continue
            at, xa = spot, x
            if row.get("at") == "water":                                  # seen at the village's water (brief 5 §4), or not at all
                at = next((pid for pid, p in sorted(here.parcels().items()) if WCN.at_water(w, pid) == "water"),
                          next((pid for pid, p in sorted(here.parcels().items()) if WCN.at_water(w, pid)), None))
                if at is None:
                    continue
                xa = event_context(here, here.parcels()[at]["name"], here.day)
            if WCN.cond(w, here.node, row.get("if"), kind, m, st, ri) and (here.day == 0 or not WCN.cond(w, here.node, row.get("if"), kind,
                                                                                                      m, st, ri, day=here.day - 1)):   # news on the first day too
                _emit(here, row["rows"], xa, [f"parcel:{at}"], at, add, f"wildwhen{kind[:4]}{j}", dict(place=here.parcels()[at]["name"]),
                           0, tags=("animals",), key="hunt")
    for j, lead in enumerate(WEATHER_LEADS):
        if lead.get("kind") and not about(lead["kind"]):
            continue
        if WCN.cond(w, here.node, lead["if"], None, m, st, ri):
            _emit(here, lead["rows"], x, [f"parcel:{spot}"], spot, add, f"wildlead{j}", dict(place=here.parcels()[spot]["name"]), 0,
                       tags=("weather", "animals"), key=lead.get("read", "hunt"))


def sites(here, add) -> None:
    """A village's sites (kinds.SITE_SIGNS): back at the start of their season (an expert reads the size against last year's and
    why), gone (empty that season), a dam standing (on a run's first day and when rebuilt) or broken, a rookery at the young corn."""
    w = here._w
    for sid, site in sorted(((w.s.get("wild") or {}).get("sites") or {}).items()):
        if site["node"] != here.node or site["parcel"] not in here.parcels():
            continue
        sg = SITE_SIGNS.get(site["kind"]) or {}
        pid = site["parcel"]
        p = here.parcels()[pid]
        last, n = site.get("last"), float(site.get("size", 0))
        change = "more" if last is not None and n > float(last) + 0.5 else ("fewer" if last is not None and n < float(last) - 0.5 else "as many")
        why = {"crash": "the hard winter took many of them", "freeze": "the great freeze took many of them",
               "grew": "the fish are good", "few": "the fish in the water here are too few for more"}.get(site.get("why"), "")
        fmt = dict(place=p["name"], n=int(round(n)), change=change, why=why or "as in other years")
        x = event_context(here, p["name"], here.day)
        def emit(key, age=0, at=pid):
            rows = sg.get(key) or []
            if rows:
                _emit(here, rows, x, [f"parcel:{at}"], at, add, f"wildsite{site['kind'][:4]}{key}", dict(fmt, place=here.parcels()[at]["name"]), age,
                           tags=("animals",), key="hunt")
        if site.get("gone") is not None:
            if here.day == int(site["gone"]) + 1 or (site.get("back") == here.day):
                emit("gone")
            continue
        if site.get("back") == here.day or here.day == 0:
            emit("back")
            if here.day == 0:
                emit("here")
        flooded = [q for q in sorted({k.split("|")[0] for k in (site.get("k0") or {}) if not k.endswith("|fish")}) if q in here.parcels()]
        pond = [q for q in sorted({k.split("|")[0] for k in (site.get("k0") or {}) if k.endswith("|fish")}) if q in here.parcels()]
        if site.get("dam") and (here.day == 0 or site.get("rebuilt") == here.day - 1):
            emit("dam", at=(flooded or [pid])[0])                         # at the drowned meadow (brief 5 §4), and the pond it fills
            if pond:
                emit("pond", at=pond[0])
        if site.get("broken") is not None and here.day - int(site["broken"]) == 0:
            emit("broken")
        if site.get("harm_day") is not None and 0 <= here.day - int(site["harm_day"]) <= 1 and site.get("harm_at") in here.parcels():
            emit("harm", at=site["harm_at"])


def wary(here, add) -> None:
    """Game grown shy on a hunted ground (brief 4b §2.1; signs pass, 17 Nov): for those who know hunting, on the parcel, the day its
    learned wariness passes `wild.WARY_SEEN` (wild.hunt keeps the day in `wary_seen`); the experts read it in a hunt's notices."""
    seen = ((here._w.s.get("wild") or {}).get("wary_seen") or {})
    for pid, rec in sorted(seen.items()):
        if pid not in here.parcels() or int(rec.get("day", -9)) != here.day:
            continue
        kinds = sorted({"deer" if k.endswith("deer") else _kinds_word(k) for k in rec.get("kinds") or []})
        if not kinds:
            continue
        x = event_context(here, here.parcels()[pid]["name"], here.day)
        what = " and ".join(kinds)
        spot_rows(here, [dict(when=lambda x: True, own=0.9, sense="sight", tags=["hunting", "food"],
                              text=lambda x, t=f"the {what} break and run long before you are near: hunted too often here": t)],
                  x, [f"parcel:{pid}"], here.node, pid, add, name=f"wildwary{pid}", knows="hunt")


def thaw(here, add) -> None:
    """Fowl back on the water with the thaw (brief 5 §4; kinds.OPEN_WATER; signs pass, 17 Nov): the first day not frozen after a frost
    that froze some of the village's water over; for fowlers, fewer than before when the great freeze held (REGIMES, frozen_run 4,
    which killed a share of them)."""
    w = here._w
    wild = w.s.get("wild") or {}
    st = wild.get("state") or {}
    land = wild.get("land") or {}
    if "wildfowl" not in (st.get("pop") or {}) or here.node not in (land.get("home") or {}) or not here.day:
        return
    if WCN.frozen_run(w, here.node, here.day) > 0:
        return
    before = WCN.frozen_run(w, here.node, here.day - 1, most=8)
    m = WL.model(w)
    ri = next((i for i, a in enumerate(m.ids) if land["areas"][a]["kind"] == "ring" and land["areas"][a]["node"] == here.node), None)
    if ri is None or float(st["pop"]["wildfowl"][ri]) <= 0:
        return
    parts = {k: v for k, v in WCN._water_parts(m, ri).items() if v > 1e-9}
    if not parts or before <= min(int(OPEN_WATER["hold"][k]) for k in parts):
        return                                                                 # none of its water froze over: nothing came back
    water = [pid for pid, p in sorted(here.parcels().items()) if p["cover"] == "water"]
    if not water:
        return
    at = water[0]
    x = event_context(here, here.parcels()[at]["name"], here.day)
    nm = here.parcels()[at]["name"]
    great = before >= int(REGIMES["great freeze"]["if"]["frozen_run"])
    rows = [dict(when=lambda x: True, own=0.9, sense="sight", tags=["animals", "food"],
                 text=lambda x: f"duck and geese back on the water at {nm} with the thaw")]
    spot_rows(here, rows, x, [f"parcel:{at}"], here.node, at, add, name="wildthaw", **({"lay": "net"} if great else {}))
    if great:
        spot_rows(here, [dict(when=lambda x: True, own=0.8, sense="sight", tags=["animals", "food"],
                              text=lambda x: f"duck and geese back on the water at {nm} with the thaw, fewer than before the freeze")],
                  x, [f"parcel:{at}"], here.node, at, add, name="wildthawn", knows="net")


def river(here, add) -> None:
    """The river's signs (brief 5 §3.5, §3a.5, §4; kinds.RUN_SIGNS): a run at the village's water today (the practised read it as a run
    night); fish held below a shut dam, plain to anyone at its water; a weir's or a mill's gap set, that day and the next; the year's
    run against last year's, for the practised, the day after its window; a robber's traces at the traps in the water."""
    w = here._w
    wild = w.s.get("wild") or {}
    st = wild.get("state") or {}
    if not st.get("runs") or here.node not in (wild.get("land") or {}).get("home", {}):
        return
    m = WL.model(w)
    g = f"v:{here.node}"
    if g not in RU.net(m).members:
        return
    water = [pid for pid in sorted(here.parcels()) if WRS._river_parcel(w, pid)]
    if not water:
        return
    spot = water[0]
    day = WL.eco_day(w)
    x = event_context(here, here.parcels()[spot]["name"], here.day)
    fmt0 = dict(place=here.parcels()[spot]["name"])
    now = {}
    for p in RU.today(m, st, day):
        if p["g"] == g:
            key = "held" if p.get("held") else p["dir"]
            now[(p["k"], key)] = now.get((p["k"], key), 0.0) + float(p["n"])
    RV.day_signs(here, add)                                                    # otters and the fen (u8 §2.3, §3)
    for (k, key), n in sorted(now.items()):
        if n < 3.0 or key in ("down", "up"):                                   # a few fish are no run; the run's own rows are u8's
            continue
        at = spot
        if key == "held":
            mill = next((bid for bid in WMI.mills(w, here.node) if WMI.gap(w, bid) == "shut"), None)
            at = WMI.mill_water(w, mill) if mill else spot
        _emit(here, RUN_SIGNS[key], x, [f"parcel:{at}"], at, add, f"wildrun{k[:4]}{key}",
                   dict(fmt0, place=here.parcels()[at]["name"], kind=TH._plural(k)), 0, tags=("animals", "food"), key="trap in water")
    for k, r in sorted(RUNS.items()):                                          # the year's run, the day after its window
        if not RU.ended(m, day, r["seasons"]):
            continue
        ty = (((st["runs"].get("tally") or {}).get(k) or {}).get(g) or {})
        yr = (day - 1) // m.Y
        this, last = float(ty.get(str(yr), 0.0)), float(ty.get(str(yr - 1), 0.0))
        if last < 5.0:
            continue
        share = this / last
        rows = RUN_SIGNS["thin"] if share < 0.7 else (RUN_SIGNS["good"] if share > 1.3 else [])
        words = "half" if 0.35 <= share < 0.6 else ("a third" if 0.2 <= share < 0.35 else ("hardly any" if share < 0.2 else "two-thirds"))
        _emit(here, rows, x, [f"parcel:{spot}"], spot, add, f"wildrunyear{k[:4]}", dict(fmt0, kind=k, share=words), 0,
                   tags=("animals", "food"), key="trap in water")
    for bid in sorted(BL.ids(here)):                                          # a gap set, today and the day after
        gs = BL.kept(here, bid, "gap_set") or {}
        if not gs or not WMI.has_gap(w, bid) or here.day - int(gs.get("day", -9)) not in (0, 1):
            continue
        at = BL.parcel_of(w, bid) if WMI.is_weir(w, bid) else (WMI.mill_water(w, bid) or BL.parcel_of(w, bid))
        rows = RUN_SIGNS["gap"]["weir" if WMI.is_weir(w, bid) else "mill"][WMI.gap(w, bid)]
        _emit(here, rows, x, [f"building:{bid}", f"parcel:{at}"], at, add, f"wildgap{bid}", dict(fmt0, work=BL.name_of(w, bid)),
                   here.day - int(gs["day"]), tags=("food",), key="trap in water")
    for cid, c in sorted(w.s["containers"].items()):                         # a robber at the traps in the water
        rb = c.get("robbed_by") or {}
        if c.get("kind") != "set" or c.get("node") != here.node or not rb or c.get("parcel") not in here.parcels():
            continue
        age = here.day - int(rb.get("day", -9)) - 1
        rows = (RUN_SIGNS["robbed"] or {}).get(rb.get("kind")) or []
        if 0 <= age <= 1 and rows:
            _emit(here, rows, x, [f"parcel:{c['parcel']}"], c["parcel"], add, f"wildrob{cid}",
                       dict(fmt0, place=here.parcels()[c["parcel"]]["name"]), age, tags=("animals", "food"), key="trap in water")
    run_now = any(n >= 3.0 for n in now.values())
    for cid, c in sorted(w.s["containers"].items()):                         # traps full in a run; smashed in a spate (signs pass)
        sp = c.get("set") or {}
        if c.get("kind") != "set" or c.get("node") != here.node or sp.get("method") != "trap in water" or c.get("parcel") not in here.parcels():
            continue
        pname = here.parcels()[c["parcel"]]["name"]
        sub = [f"parcel:{c['parcel']}"]
        if sp.get("weir"):
            wb = sp["weir"] if BL.exists(w, sp["weir"]) else None
            hold, keepers = WMI.weir_hold(w, wb) if wb else 0.0, list((BL.kept(w, wb, "crew") if wb else None) or [])
        else:
            hold, keepers = float(WATER_WORKS["trap"]["hold"]), [c.get("by")]
        held = WSG.held_kg(c)                                                   # holds in kg (D2-258): full when the
        least = min([WSG._kg_of(k) for (k, _), n in now.items() if n >= 1.0] or [0.25])   # smallest head running would not fit
        if run_now and sp.get("sprung") is None and hold > 0 and held > hold - max(0.25, least):
            row = dict(when=lambda x: True, own=1.0, sense="sight", tags=["fishing", "food"],
                       text=lambda x, t=f"the traps at {pname} crammed full: whatever comes down now goes past": t)
            spot_rows(here, [row], x, sub, here.node, c["parcel"], add, name=f"wildfull{cid}", only=[k for k in keepers if k])
        wk = sp.get("wrecked")
        if wk and sp.get("sprung") is not None and 0 <= here.day - int(sp["sprung"]) <= 1:
            mine = [k for k in ([c.get("by")] + list(keepers)) if k]
            others = [n for n in here.people() if n not in mine]
            spot_rows(here, [dict(when=lambda x: True, own=1.0, sense="sight", tags=["fishing", "food"],
                                  text=lambda x, t=f"your wicker traps at {pname} smashed against the bank in the spate": t)],
                      x, sub, here.node, c["parcel"], add, name=f"wildwreck{cid}", only=mine)
            spot_rows(here, [dict(when=lambda x: True, own=0.6, sense="sight", tags=["fishing"],
                                  text=lambda x, t=f"broken wicker in the reeds below {pname}": t)],
                      x, sub, here.node, c["parcel"], add, name=f"wildwreckx{cid}", only=others)


def rare(here, add) -> None:
    """A rare regime the day it begins (and on a run's first day), with what the elders remember; and the legends' tales the old tell,
    on a run's first day, of a legendary beast alive in the world (D2-195)."""
    w = here._w
    if not (w.s.get("wild") or {}).get("state"):
        return
    spot = next((pid for pid, p in sorted(here.parcels().items()) if p["cover"] in ("forest", "scrub", "water", "field")),
                next(iter(sorted(here.parcels())), None))
    if spot is None:
        return
    x = event_context(here, here.parcels()[spot]["name"], here.day)
    on = WCN.REGIMES_ON(w, here.node)
    for name, rg in sorted(on.items()):
        if here.day == 0 or not WCN.cond(w, here.node, rg.get("if"), day=here.day - 1):
            _emit(here, rg["rows"], x, [f"parcel:{spot}"], spot, add, f"wildrare{name[:4]}", {"place": here.parcels()[spot]["name"]}, 0,
                       tags=("animals", "danger"), key="hunt")
    if here.day == 0:
        for k, lg in sorted(((w.s.get("wild") or {}).get("legends") or {}).items()):
            if lg.get("alive") and LEGENDS.get(k, {}).get("tale"):
                row = dict(when=lambda x: True, own=1.0, sense="sound", tags=["animals"], text=lambda x, t=LEGENDS[k]["tale"]: t)
                spot_rows(here, [row], x, [f"parcel:{spot}"], here.node, spot, add, name=f"wildtale{k[:4]}", knows="elder")


def sick(here, add) -> None:
    """Disease (engine/features/wild/diseases.py): a herd's new sick beasts the day they fall ill and the next, read by the practised in herding and
    by anyone; a disease rising past its mark among the wild hosts on the village's land, read by its practice (kinds.DISEASE_SIGNS)."""
    w = here._w
    for hid, h in sorted(HG.herds_here(here).items()):
        for name, rec in sorted((h.get("ill") or {}).items()):
            sg = DISEASE_SIGNS.get(name) or {}
            if not sg.get("herd") or rec.get("new") is None or not rec.get("sick") or not 0 <= here.day - int(rec["new"]) <= 1:
                continue
            pid = h.get("parcel")
            if pid not in here.parcels():
                continue
            x = event_context(here, here.parcels()[pid]["name"], rec["new"])
            _emit(here, sg["herd"], x, [f"herd:{hid}", f"parcel:{pid}"],
                       pid, add, f"wildsick{name[:4]}", dict(herd=h["name"]), 0, tags=("animals", "danger"), key=sg["read"])
    wild = w.s.get("wild") or {}
    st, land = wild.get("state") or {}, wild.get("land") or {}
    if not st.get("dis") or here.node not in land.get("home", {}):
        return
    m = WL.model(w)
    i = m.ids.index(land["home"][here.node])
    spot = next((pid for pid, p in sorted(here.parcels().items()) if p["cover"] in ("forest", "scrub", "pasture", "field")), None)
    if spot is None:
        return
    for name, sg in sorted(DISEASE_SIGNS.items()):
        now = float((st["dis"].get(name) or [0.0] * m.n)[i])
        was = float(((st.get("dis_prev") or {}).get(name) or [now] * m.n)[i])
        if sg.get("wild") and now >= float(sg["least"]) and (was < float(sg["least"]) or now > 1.15 * was):
            x = event_context(here, here.parcels()[spot]["name"], here.day)
            _emit(here, sg["wild"], x, [f"parcel:{spot}"], spot, add, f"wilddis{name[:4]}", dict(place=here.parcels()[spot]["name"]), 0,
                       tags=("animals",), key=sg.get("wild_read", sg["read"]))


# a weir broken by the river or the ice (D2-210): in place of a building's break
WEIR_BROKE = [
    dict(when=lambda x: x.age <= 2 and not x.ice, own=1.0, sense="sight", tags=["fishing", "building"],
         text=lambda x: f"stakes torn out of {x.nm}, a stretch of wattle gone: the river runs through the hole"),
    dict(when=lambda x: x.age <= 2 and x.ice, own=1.0, sense="sight", tags=["fishing", "building"],
         text=lambda x: f"ice piled against {x.nm}, the stakes leaning"),
]


def broke(x, bid):
    """A weir's own signs of a break (the weir's `broke_signs`): (rows, context fields)."""
    return WEIR_BROKE, {"ice": "ice" in ((BL.kept(x, bid, "broke") or {}).get("by") or [])}


def ice(here, pid, p, x) -> None:
    """A parcel's ice for its signs (`signs.parcel_context`): where the shallows are (u1 §4)."""
    if p["cover"] in ("water", "fen") and "shallows" in p["res"]:
        x.ice = here.wild.ice(pid)


def practised(mind) -> set:
    """The readings the wild gives one (`signs.practised`): one who fishes, by any water craft from a rough idea up (D2-325; a basic one
    only practised; the expert's reading at the expert's skill, u8 §0); a kind one knows well, its expert readings (D2-204 §5)."""
    from cybertron2.engine import knowledge as KN
    out = set()
    for t in RV.WATER_CRAFTS:
        r = mind.know.get(t)
        if t not in TECHNIQUES or not isinstance(r, dict) or r.get("level") not in ("rough", "capable", "known"):
            continue
        lo, hi = KN.curve(t, mind.packs)
        if KN.basic(t, mind.packs) and float(r.get("skill", lo)) < lo + 0.1:
            continue
        out.add("fish")
        if r.get("level") == "known" and float(r.get("skill", lo)) >= lo + float(NOTICING.get("expert_at", 0.8)) * (hi - lo):
            out.add("expert:fish")
    out.update(f"familiar:{k}" for k, x in MT.familiar_of(getattr(mind, "store", None)).items()
               if not k.startswith("_") and float(x) >= float(MT.FAMILIAR["expert"]))
    return out


def flow_is(here, v) -> bool:
    """A sign row's `when: {flow: [...]}`: the river's flow at the place today."""
    return RV.flow_today(here._w, here.node) in v


def spate(w, pid) -> bool:
    """The river in spate or flood tonight on a parcel on it."""
    return WRS.flow_tonight(w, w.s["parcels"][pid]["node"]) in ("spate", "flood") and bool(WRS._river_parcel(w, pid))


def rats(w, node) -> float:
    """The rats a km2 in a place's home area (u5 §6), from the wild layer's populations; 0 without them."""
    wild = w.s.get("wild") or {}
    st = wild.get("state") or {}
    if "rats" not in (st.get("pop") or {}):
        return 0.0
    m = WL.model(w)
    home = (wild.get("land") or {}).get("home", {}).get(node)
    if home not in m.ids:
        return 0.0
    return float(st["pop"]["rats"][m.ids.index(home)])


def kill_reading(kind):
    """How the practised read a beast a wild kind killed (kinds.KILL_READINGS) or a disease (kinds.DISEASE_SIGNS), and the expert's
    reading (kinds.EXPERT_KILL); None for a killer the wild does not know."""
    r = KILL_READINGS.get(kind) or (DISEASE_SIGNS.get(kind) or {}).get("carcass")
    x = EXPERT_KILL.get(kind)
    return (r, x) if (r or x) else None
