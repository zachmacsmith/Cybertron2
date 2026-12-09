"""The wild layer in the engine (proposals/wild_layer.md §3, §4; D2-199, the ecology branch): only in a world with the `wild` pack.

- **At world build** (`seed`): the land summary the generator wrote (`spec["wild"]["land"]`) and a starting state, run forward
  through a history before the run (§3.9: the same step with no people, on the world's own climate at days far ahead of the run, so
  the past does not repeat the run's weather). Kept in `s["wild"]`.
- **Each night** (`night`, called after farm.night): the ecology step for the day (cybertron2/engine/features/wild/ecology.py), with the weather at
  each area's node (D4-111) and keyed draws (`w.rng`), written back by the `set_wild` primitive so the journal holds every change.
- **The bridge out** (§3.8): what wild kinds ate of the people's crops and stores in a node's home area is drawn from the standing
  crops and the stores there, through the engine's own primitives. A share of the model's crop eaten is the share drawn from the
  real crop, so no unit has to match.

Hunts, groups near people, traces and signs come in phase 3 (wild_layer.md §6).
"""
from __future__ import annotations
from cybertron2.engine.features.building import state as BD
from cybertron2.engine.owners import goods as GO
from cybertron2.engine.owners import parcels as PA
from cybertron2.engine.owners import sets as SE

import math

import numpy as np

from cybertron2.engine import packs as PK
from cybertron2.engine.features.farming import farm as FM
from cybertron2.engine.features.wild import switches as SW
from cybertron2.engine import gear as GE
from cybertron2.engine import stores as SR
from cybertron2.engine import waters as WA
from cybertron2.engine.features.wild import ecology as WEC
from cybertron2.engine.features.wild import gear as GR
from cybertron2.engine.features.wild import kinds as WK
from cybertron2.engine.features.wild import methods as MT
from cybertron2.engine.features.wild import plants as PL
from cybertron2.engine.features.wild import river as RV
from cybertron2.engine.features.wild import runs as RU
from cybertron2.engine.features.wild import water as WT
from cybertron2.engine.features.wild import water as WT_
from cybertron2.engine.features.wild.ecology import RAIN_MEAN
from cybertron2.engine.features.wild.ecology import SEASON_T
from cybertron2.engine.features.wild.kinds import CAT
from cybertron2.engine.features.wild.kinds import DISEASES
from cybertron2.engine.features.wild.kinds import FOLLOW_HARVEST
from cybertron2.engine.features.wild.kinds import HUNT
from cybertron2.engine.features.wild.kinds import LEFT_OUT
from cybertron2.engine.features.wild.kinds import LEGENDS
from cybertron2.engine.features.wild.kinds import LIGHT
from cybertron2.engine.features.wild.kinds import LOADS
from cybertron2.engine.features.wild.kinds import MAST
from cybertron2.engine.features.wild.kinds import OPEN_WATER
from cybertron2.engine.features.wild.kinds import OWL
from cybertron2.engine.features.wild.kinds import PUSHED
from cybertron2.engine.features.wild.kinds import REGIMES
from cybertron2.engine.features.wild.kinds import ROB_SETS
from cybertron2.engine.features.wild.kinds import RUN
from cybertron2.engine.features.wild.kinds import SITES
from cybertron2.engine.features.wild.kinds import STORE_KIND
from cybertron2.engine.features.wild.kinds import STORE_STOPS
from cybertron2.engine.features.wild.kinds import TAKEN
from cybertron2.engine.features.wild.kinds import WARY
from cybertron2.engine.features.wild.kinds import WATER_ROBBERS
from cybertron2.engine.features.wild.kinds import WHEN
from cybertron2.engine.features.wild.methods import LOAD_NAMES

KG_PER_FOOD = 10.0             # an engine food (365/Y real person-days, node_ecology.md) as kg of grain or forage (calibrate)
from cybertron2.engine.stores import VERMIN as DRY_STORES             # what wild kinds get at in a store: ITEMS `vermin` (u5 §5)
from cybertron2.engine.features.wild import herd_sickness as WHS
from cybertron2.engine.features.wild import carrion as WCA
from cybertron2.engine.features.wild import groups as WGR
from cybertron2.engine.features.wild import hunting as WHU
EGG_KG = 0.045                  # an egg in shell, kg (a medieval hen's small egg): the egg good is a kg of eggs (D2-258), so an egg is
                                # 0.027 food at its 0.6 a kg (was EGG_FOOD 0.02 an egg on a 0.1-weight good of 0.6 food)
HENS_A_HOUSE = 6                # hens a household keeps, seeded with the wild pack (calibrate)
HISTORY_YEARS = 10              # the history before the run (calibrate)
HISTORY_AHEAD_YEARS = 200       # the climate's days used for it: this many years past the run's start


def on(w) -> bool:
    return "wild" in PK.of(w)


def model(w):
    m = w.__dict__.get("_wild_model")                                     # not state: rebuilt from the land summary on demand
    if m is None:
        knobs = dict((w.spec.get("wild") or {}).get("knobs") or {})
        m = WEC.Model(w.s["wild"]["land"], Y=w.year_days(), knobs=knobs, off=SW.kinds_off(w.spec), runs_off=SW.runs_off(w.spec))
        w.__dict__["_wild_model"] = m
    return m


def weather(w, nodes, day) -> dict:
    """The weather at each node on a day: the climate's values (D4-109) when it is on, else the season's means."""
    from cybertron2.engine import climate as CL
    out = {}
    for nd in nodes:
        if CL.on(w):
            e = CL.env(w, nd, day)
            out[nd] = {"temp": float(e["temp"]), "low": float(e["low"]), "rain": float(e["rain"]), "snow": CL.label(w, nd, day) == "snow"}
        else:
            si = ["spring", "summer", "autumn", "winter"].index(w.calendar(day)["season"])
            t = SEASON_T[si]
            out[nd] = {"temp": t, "low": t - 5.0, "rain": 2.0, "snow": False}
    return out


def eco_day(w, day=None) -> int:
    """The ecology's day count: the calendar's (its seasons begin with spring), so a world that starts in summer steps in summer."""
    return int(w.calendar(day)["year_day"])


def draws(w, day, tag="run") -> dict:
    """Keyed draws for the day's step: the year's mast and the summer's outbreaks per kind and area (replays exactly)."""
    m = model(w)
    y = day // w.year_days()
    out = {"mast": float(w.rng("wild-mast", tag, y).random())}
    if day % w.year_days() == w.year_days() // 4:                        # the summer's first day: outbreaks are drawn
        out["epi"] = {}
        for k in m.names:
            r = w.rng("wild-epi", tag, y, k)
            out["epi"][k] = [r.random() for _ in range(m.n)]
    for name, d in sorted(DISEASES.items()):                              # a disease's season's first day: its seeds are drawn
        if day % w.year_days() == int(d.get("season", 1)) * (w.year_days() // 4):
            r = w.rng("wild-dis", tag, y, name)
            out.setdefault("dis", {})[name] = [r.random() for _ in range(m.n)]
    return out


def seed(w) -> None:
    land = (w.spec.get("wild") or {}).get("land")
    w.s["wild"] = {"land": land}
    if not land:                                                          # a hand-made world without land: nothing lives yet
        w.s["wild"]["state"] = None
        return
    m = model(w)
    st = m.initial()
    Y = w.year_days()
    years = int((w.spec.get("wild") or {}).get("history_years", HISTORY_YEARS))
    off = HISTORY_AHEAD_YEARS * Y
    k0 = eco_day(w, 0)
    rivers = RU.active(m)                                                 # the runs along the river (brief 5 §2), where it has any
    if rivers:
        RU.seed(m, st)
    nodes = sorted(set(m.nodes))
    wx_next = weather(w, nodes, off)
    for d in range(years * Y):                                            # the history before the run, ending on the run's season
        wx = wx_next
        wx_next = weather(w, nodes, off + d + 1)
        WEC.step(m, st, k0 + d, wx, draws(w, k0 + d, "history"), history=True)
        if rivers:
            RU.advance(m, st, k0 + d, wx, wx_next, weather=_runs_cued(w))
    if rivers:                                                            # the run's own nights start with no run under way: the
        RU.land_in_flight(st)                                             # up-runs in flight spawn where bound (W-111)
        st["runs"]["rain"], st["runs"]["tally"] = {}, {}
    st["day"] = -1
    st["mast"]["years"] = {}                                              # the trees' budget carries over; the run's years are its own
    w.s["wild"]["state"] = st
    _seed_plants(w)                                                       # the wild plant kinds in place of `plants` (D2-200)
    _seed_sites(w)                                                        # heronries, rookeries, beaver lodges (wave 5)
    _seed_legends(w)                                                      # the legendary beasts, seldom (D2-195)
    for name, k in w.s["know"].items():                                   # the old hunt is the wild one's basic hunt, renamed (D2-204)
        if "hunt" in k:
            k.setdefault("hunt the wild", dict(k["hunt"]))
    MT.seed_by_land(w)                                                     # methods by upbringing and the land (D2-204 §6)
    for bid, b in w.s["buildings"].items():                               # each household's hens, in its house's store; kept hens
        if not PK.on({"pack": "farming"}, PK.of(w)):                        # are farming's (W-69)
            break
        if (b.get("fittings") or {}).get("beds") and b.get("stock") and b["stock"] in w.s["containers"]:
            GO.kept_from_the_start(w, b["stock"], "hen", float(HENS_A_HOUSE))


def night_part(n) -> None:
    """The wild layer's part of the night (the `night` slot), after the fields'."""
    night(n.w, n.rec)


def night(w, rec) -> None:
    """The ecology's day, then what wild kinds took of the people's crops and stores in each home area."""
    if not on(w) or not (w.s.get("wild") or {}).get("state"):
        return
    import copy
    m = model(w)
    st = copy.deepcopy(w.s["wild"]["state"])
    real = {"crops": {}, "stores": {}}
    for i, aid in enumerate(m.ids):                                       # the wild kinds see a real field and a real store (the
        if m.home[i]:                                                     # food web's crop at real yield); none when the engine
            nd = m.nodes[i]                                               # has none standing or stored
            real["crops"][i], real["stores"][i] = _crop_food(w, nd), _store_food(w, nd)
            for food in ("crops", "stores"):
                if real[food][i] <= 1e-9:
                    st["pulse"][food][i] = 0.0
    harvest = _follow_harvest(w, m, st, real)                             # the vermin come in to full stores
    scale, pools = _shared_pre(w, m, st)                                  # what the land's plants hold for the wild kinds (D2-202)
    scale["stores"] = harvest
    lent = WCA._dead_to_pool(w, m, st)                                        # the dead lying open feed the carrion eaters (brief 3 §3)
    WA.to_wild(w, m, st)                                                  # a water body's fish, as full as its stock (D2-229)
    eff = WEC.step(m, st, eco_day(w), weather(w, sorted(set(m.nodes)), w.d), draws(w, eco_day(w)), scale=scale)
    WCA._dead_from_pool(w, m, st, eff, lent)
    _regime_kills(w, m, st)                                               # a great freeze (L4)
    place = m.nodes[0]
    w.apply("set_wild", place, path=["state"], value=st)
    out = {"mast": st.get("mast_now"), "crops": {}, "stores": {}}
    flock_budget = {}
    out["shared"] = _shared_post(w, m, scale, pools, eff)
    _plant_year(w, m, st)
    for i, aid in enumerate(m.ids):
        if not m.home[i]:
            continue
        node = m.nodes[i]
        for food in ("crops", "stores"):
            year_kg = float(m.res[food][i]) * WK.FOOD[food]["prod"] * WK.SCALE.get(food, 1.0) * m.km2[i]   # the model's year of it
            ate = float((eff["eaten"].get(food) if eff["eaten"].get(food) is not None else [0.0] * m.n)[i])
            share = min(0.5, ate / year_kg) if year_kg > 1e-9 and real[food].get(i, 0.0) > 1e-9 else 0.0   # the year's share, drawn
                                                                                  # from the real crop or store, which is a year's
            if share > 1e-6 and food == "stores":                          # by kind: what each fitting stops (brief 2 §4)
                by = (eff.get("eaten_by") or {}).get("stores") or {}
                tot_k = sum(float(v[i]) for v in by.values()) or 0.0
                shares = {k: share * float(v[i]) / tot_k for k, v in by.items() if float(v[i]) > 0} if tot_k > 0 else {None: share}
                lost = _stores(w, node, shares)
                if lost > 1e-6:
                    out[food][node] = round(lost, 4)
            elif share > 1e-6 and food == "crops":                        # a flock's part is kept for its raid (brief 4 §4.3): a
                by = (eff.get("eaten_by") or {}).get("crops") or {}            # raid takes it where the flock lands, not on top of it
                tot_k = sum(float(v[i]) for v in by.values()) or 0.0
                fl = sum(float(v[i]) for k, v in by.items() if (_near(k) or {}).get("flock")) / tot_k if tot_k > 0 else 0.0
                standing = _crop_food(w, node)
                flock_budget[node] = {"qty": share * fl * standing, "standing": standing}
                lost = _crops(w, node, share * (1.0 - fl))
                if lost > 1e-6:
                    out[food][node] = round(lost, 4)
            elif share > 1e-6:
                lost = (_crops if food == "crops" else _stores)(w, node, share)
                if lost > 1e-6:
                    out[food][node] = round(lost, 4)
    eaten = {nd: dict(v, day=w.d) for nd, v in _shares(out, real, m).items()}
    if eaten or (w.s["wild"].get("eaten") or {}):
        w.apply("set_wild", place, path=["eaten"], value=eaten)
    out["loads"] = _loads(w, m, st)
    out["sick"] = WHS._herds_sick(w, m, st)
    w._flock_budget = flock_budget
    out["groups"] = WGR._groups(w, m, st)
    for node, fb in sorted(flock_budget.items()):                         # what the flock did not take in a raid it grazed as before
        if fb["qty"] > 1e-6 and fb["standing"] > 1e-9:
            lost = _crops(w, node, min(0.5, fb["qty"] / fb["standing"]))
            if lost > 1e-6:
                out["crops"][node] = round(out["crops"].get(node, 0.0) + lost, 4)
    w._flock_budget = {}
    out["sites"] = _sites_night(w, m, st)
    out["set"] = _set_night(w, m, w.s["wild"]["state"])                   # snares and traps set and left (brief 2 §4)
    runs = _runs_night(w, m)                                              # the weirs, the race, the otters, the runs on (brief 5)
    if runs:
        out["runs"] = runs
    _food_out_night(w)                                                    # food left out at the doors (brief 4 §4.1)
    out["store_beasts"] = _store_beasts(w, m, w.s["wild"]["state"])      # a cat at a store, a barn owl in its hole (D2-206; K1)
    out["near"] = {gid: {"n": g["n"], "pos": g["pos"], "what": g.get("what"), **({"at": g["node"], "range": g["range"]} if g.get("range") else {})}
                   for gid, g in sorted((w.s["wild"].get("groups") or {}).items())}
    _hens_lay(w)
    rec["wild"] = out


def _loads(w, m, st) -> dict:
    """The loads' harm on each home's fields tonight (crops of a family at an age, a share for each unit of the level over its
    mark, cut by a guard on the field) and what a load feeds (a parcel resource, up to its cap). Hits kept for the signs."""
    lv = (st.get("loads") or {}).get("level") or {}
    guard = {pid: v for pid, v in ((w.s["wild"].get("guard")) or {}).items() if int(v.get("until", -9)) >= w.d}
    hits, fed = {}, {}
    for i, nd in enumerate(m.nodes):
        if not m.home[i]:
            continue
        for k, spec in sorted(LOADS.items()):
            L = float((lv.get(k) or [0.0] * m.n)[i])
            for pid, par in sorted(w.s["parcels"].items()):
                if par["node"] != nd:
                    continue
                rook = 1.0
                se = spec.get("site_eats")                                    # a colony that works the load off near it (brief 2 K1)
                if se:
                    for s_ in (w.s["wild"].get("sites") or {}).values():
                        d_ = layout_steps(w, s_["parcel"], pid) if s_.get("kind") == se["site"] and s_.get("gone") is None else None
                        if d_ is not None and d_ <= int(se["reach"]):
                            rook *= 1 - float(se["share"]) * min(1.0, float(s_["size"]) / float(SITES[se["site"]]["cap"]))
                for h in spec.get("harm_res") or []:                          # a load on a parcel's stock (moles in the hay grass)
                    r = (par.get("res") or {}).get(h["res"])
                    if not r or par["cover"] not in h["covers"]:
                        continue
                    share = min(0.5, float(h["share"]) * max(0.0, L - float(h["over"])))
                    g = guard.get(pid)
                    if g and g.get("load") == k:
                        share *= 1 - float(g["cut"])
                    q = round(float(r["S"]) * share, 4)
                    if q > 1e-6:
                        w.apply("draw", nd, parcel=pid, key=h["res"], qty=q)
                        was = hits.setdefault(pid, {}).get(k, {}).get("lost", 0.0)
                        hits[pid][k] = {"day": w.d, "share": round(share, 4), "lost": round(q + was, 4)}
                for h in spec.get("harm") or []:
                    share = min(0.5, float(h["share"]) * max(0.0, L - float(h["over"]))) * rook
                    g = guard.get(pid)
                    if g and g.get("load") == k:
                        share *= 1 - float(g["cut"])
                    if share <= 1e-6:
                        continue
                    for hd, _, c in FM.standing(par):
                        age = w.d - int(c.get("sown", w.d))
                        q = round(float(c.get("left", 0.0)) * share, 4)
                        if c.get("crop") in h["crops"] and h["age"][0] <= age <= h["age"][1] and c.get("area_left", 0) > 1e-6 and q > 1e-9:
                            w.apply("reap", nd, parcel=pid, qty=q, **({"holder": hd} if hd is not None else {}))
                            was = hits.setdefault(pid, {}).get(k, {}).get("lost", 0.0)
                            hits[pid][k] = {"day": w.d, "share": round(share, 4), "lost": round(q + was, 4)}
            fd = spec.get("feeds")
            if fd and L > float(fd["over"]):
                for pid, par in sorted(w.s["parcels"].items()):
                    r = (par.get("res") or {}).get(fd["res"])
                    if par["node"] == nd and par["cover"] in fd["covers"] and r:
                        q = round(min(float(r["K"]) - float(r["S"]), float(fd["share"]) * (L - float(fd["over"])) * float(r["K"])), 4)
                        if q > 1e-6:
                            w.apply("add_res", nd, parcel=pid, key=fd["res"], qty=q)
                            fed[pid] = round(q, 4)
    place = m.nodes[0]
    old = w.s["wild"].get("hits") or {}
    keep = {pid: {k: v for k, v in ks.items() if w.d - int(v["day"]) <= 1} for pid, ks in old.items()}
    for pid, ks in hits.items():
        keep.setdefault(pid, {}).update(ks)
    keep = {pid: ks for pid, ks in keep.items() if ks}
    if keep != old:
        w.apply("set_wild", place, path=["hits"], value=keep)
    if guard != (w.s["wild"].get("guard") or {}):
        w.apply("set_wild", place, path=["guard"], value=guard)
    return {"hits": hits, "fed": fed}


def guard(here, pid, y, place_name) -> str:
    """A guard on a field against a load (picking slugs by lantern, topping the beans): cuts its harm there for some days."""
    lit = bool(y.get("night")) and here.carried().get(LIGHT["item"], 0.0) >= 1          # work at night by a tallow light (brief 3
    if lit:                                                                               # §5): it does more, and the light is used
        here.apply("destroy", src=here.hands, item=LIGHT["item"], qty=1, why="burned down")
    cut = min(0.95, float(y["cut"]) * (float(LIGHT["night_work"]) if lit else 1.0))
    here.apply("set_wild", path=["guard", pid], value={"load": y["load"], "cut": cut, "until": here.day + int(y["days"]) - 1,
                                                        "by": here.name})
    for k, share in sorted((y.get("thin") or {}).items()):              # it kills some outright: the load on the land falls
        _thin(here, pid, k, float(share))
    return y.get("done", "You worked over {place}.").format(place=place_name) + (" You worked on into the dark by a tallow light." if lit else "")


def _thin(here, pid, load, share) -> None:
    """A load cut on one field: its village's level falls by the share times the field's part of the village's fields."""
    w = here._w
    land = w.s["wild"]["land"]
    m = model(w)
    aid = land.get("home", {}).get(here.node)
    L = (w.s["wild"].get("state") or {}).get("loads") or {}
    if aid not in m.ids or load not in (L.get("level") or {}):
        return
    i = m.ids.index(aid)
    cover = here.parcels()[pid]["cover"]                                 # its part of the village's ground of its kind
    fields = [p for p in here.parcels().values() if p["cover"] == cover]
    part = min(1.0, float(here.parcels()[pid]["size"]) / max(1.0, sum(float(p["size"]) for p in fields)))
    lv = list(L["level"][load])
    lv[i] = round(float(lv[i]) * (1 - share * part), 4)
    here.apply("set_wild", path=["state", "loads", "level", load], value=lv)


# ---------------------------------------------------------------------- wild plants (wild_plants.md; D2-200, D2-202)
def _seed_plants(w) -> None:
    """At world build: each parcel's single `plants` capacity becomes the wild plant kinds that suit it (engine/features/wild/plants.niche), each
    at its season's level now. A parcel no kind suits keeps its `plants`."""
    season = w.calendar()["season"]
    off = SW.plants_off(w.spec)
    for pid, par in sorted(w.s["parcels"].items()):
        pr = par["res"].get("plants")
        if not pr or float(pr.get("K", 0) or 0) <= 0:
            continue
        from cybertron2.engine.data import ITEMS
        kinds = PL.niche(par, float(pr["K"]), food={k: v.get("food", 1.0) for k, v in ITEMS.items()})
        kinds = {k: K for k, K in kinds.items() if k not in off}            # a plant kind a world switches off (W-69)
        if not kinds:
            continue
        PA.stock_gone(w.s, pid, "plants")
        for k, K in sorted(kinds.items()):
            sp = PL.PLANTS[k]
            PA.stock_made(w.s, pid, k, {"S": round(K * float(sp["seasons"].get(season, 0.0)), 4), "K": K, "r": float(sp["r"]),
                                        "rot": float(sp["rot"]), "seasons": dict(sp["seasons"]), "f": 1.0})


def _plant_target(r, season) -> float:
    return float(r["K"]) * float((r.get("seasons") or {}).get(season, 0.0)) * float(r.get("f", 1.0))


def in_season(here, pid) -> bool:
    """Whether a parcel has any wild plant to gather now (above what is always left: the refuge), through the place's own view."""
    from cybertron2.engine.data import RESOURCES
    par = here.parcels()[pid]
    season = here.calendar()["season"]
    return any(float(r["S"]) > (float(here.p["refuge"]) + 0.02) * float(r["K"]) * max(0.05, float((r.get("seasons") or {}).get(season, 0.0)))
               and float(r["S"]) > 1e-3 for k, r in par["res"].items() if (RESOURCES.get(k) or {}).get("plant"))


def _plant_year(w, m, st) -> None:
    """Each plant kind's year at each village (its `f`): a keyed draw, the trees' mast, the fungus load or the spring's warmth, by
    the kind's data; written to the parcels' stocks when it changes."""
    Y = w.year_days()
    k0 = eco_day(w)
    year, si = k0 // Y, (k0 % Y) // (Y // 4)
    land = w.s["wild"]["land"]
    L = st.get("loads") or {}
    for node, aid in sorted((land.get("home") or {}).items()):
        if aid not in m.ids:
            continue
        i = m.ids.index(aid)
        fs = {}
        for k, sp in PL.PLANTS.items():
            src, amt = sp["swing"]
            if src == "draw":
                f = 1.0 + float(amt) * (2 * w.rng("wild-plant", year, node, k).random() - 1)
            elif src == "mast":
                f = min(2.5, float(st.get("mast_now") or 1.0)) if si >= 2 else 1.0
            elif src == "load":
                f = min(2.5, float(((L.get("level") or {}).get(amt) or [1.0] * m.n)[i]))
            else:
                g = (L.get("spring_gdd") or [None] * m.n)[i]
                f = 1.0 if g is None else 1.0 + float(amt) * 2 * (float(g) / PL.SPRING_GDD - 1)
            fs[k] = round(max(0.0, min(2.5, f)), 3)
        for pid, par in sorted(w.s["parcels"].items()):
            if par["node"] != node:
                continue
            for k, f in fs.items():
                r = par["res"].get(k)
                if r is not None and abs(float(r.get("f", 1.0)) - f) > 0.005:
                    PA.year_swing(w, node, pid, k, f)


def _food_stocks(w, nd, food):
    for pid, par in sorted(w.s["parcels"].items()):
        if par["node"] != nd:
            continue
        for k in PL.SHARED.get(food, []):
            r = par["res"].get(k)
            if r and float(r.get("K", 0)) > 0:
                yield pid, par, k, r


def _shared_pre(w, m, st):
    """D2-202: on a village's own land the wild kinds eat the parcels' stocks. Each shared food's availability there is the share
    of its stocks standing against their level for the season (gathered or grazed down, it is less; none on the land, none): it
    scales what the ecology lets them eat. Returns that scale and the ecology's pools before the step."""
    season = w.calendar()["season"]
    scale, pools = {}, {}
    for food in PL.SHARED:
        a = np.ones(m.n)
        for i, nd in enumerate(m.nodes):
            if not m.home[i]:
                continue
            S = T = 0.0
            for pid, par, k, r in _food_stocks(w, nd, food):
                S += float(r["S"])
                T += _plant_target(r, season) if (r.get("seasons")) else float(r["K"])
            a[i] = 0.0 if T <= 1e-9 and S <= 1e-9 else min(1.5, S / max(T, 1e-9))
        scale[food] = a
        pools[food] = sum(np.asarray((st["stock"].get(key) if key in st["stock"] else st["pulse"].get(key)) or np.zeros(m.n), float)
                          for key in (food, food + "~coarse") if key in st["stock"] or key in st["pulse"])
    return scale, pools


def _shared_post(w, m, scale, pools, eff) -> dict:
    """What the wild kinds ate of the shared foods at a village tonight, as a share of what was there for them, drawn from the
    parcels' stocks (D2-202): foods that are the same stock (grass and sward are both the pasture) drawn once, at most SHARED_MOST a
    night (a village's land is busy: its wild grazers are few and shy), a fence keeping out its share (FENCES' through)."""
    from cybertron2.engine.data import FENCES
    out = {}
    stocks = {}
    for food in pools:
        stocks.setdefault(tuple(PL.SHARED[food]), []).append(food)
    for keys, foods in sorted(stocks.items()):
        ate = sum(np.asarray(eff["eaten"].get(k, np.zeros(m.n)), float) for f in foods for k in (f, f + "~coarse"))
        for i, nd in enumerate(m.nodes):
            if not m.home[i]:
                continue
            there = sum(float(np.asarray(pools[f])[i]) * float(scale[f][i]) for f in foods) * float(m.km2[i])
            share = min(SHARED_MOST, float(np.asarray(ate)[i]) / there) if there > 1e-9 else 0.0
            if share <= 1e-5:
                continue
            for pid, par, k, r in _food_stocks(w, nd, foods[0]):
                fc = par.get("fence") or {}
                through = float(FENCES[fc["kind"]]["through"].get(int(fc.get("level", 0)), 1.0)) if fc.get("built") and fc.get("kind") in FENCES else 1.0
                q = round(float(r["S"]) * share * through, 4)
                if q > 1e-6:
                    w.apply("draw", nd, parcel=pid, key=k, qty=q)
                    for f in foods[:1]:
                        out.setdefault(nd, {}).setdefault(f, {})[pid] = round(out.get(nd, {}).get(f, {}).get(pid, 0.0) + q, 4)
    return out


SHARED_MOST = 0.03


def _wanted_plants(target, kinds) -> set:
    """The plant kinds a gatherer's words name: a kind, its good, or a word of what it is (nuts, berries, mushrooms); none for any."""
    t = str(target or "").strip().lower()
    if not t or t in ("anything", "whatever", "food", "any", "wild food"):
        return set()
    out = set()
    for k in kinds:
        sp = PL.PLANTS.get(k) or {}
        words = {k, sp.get("item", ""), *[x.strip() for x in sp.get("words", "").replace(" and ", ", ").split(",")]}
        if any(t == x or t.rstrip("s") == x.rstrip("s") or (x and t in x.split()) or (x and x in t) for x in words if x):
            out.add(k)
    return out


def forage(here, mind, tech, key, place_name, out, mult, y, a) -> tuple:
    """Gathering wild food (D2-200): what is in season on the parcel, by how much stands and how easy each is, more of what one looks
    for; each kind into its good. Mushrooms gathered by one who does not know them may make one ill (D2-201): by a practised gatherer
    seldom, an expert never."""
    from cybertron2.engine import perceive as PC
    from cybertron2.engine.data import RESOURCES
    par = here.parcels()[key]
    kinds = {k: r for k, r in sorted(par["res"].items()) if (RESOURCES.get(k) or {}).get("plant")}
    want = _wanted_plants(a.get("looking for"), kinds)
    floor = float(here.p["refuge"])
    avail = {k: max(0.0, float(r["S"]) - floor * float(r["K"]) * float((r.get("seasons") or {}).get(here.calendar()["season"], 0.0)))
             for k, r in kinds.items()}
    total = sum(avail.values())
    budget = sum(float(r["K"]) * PL.mean_season(k) for k, r in kinds.items())
    rng = here.rng("wild-forage", here.day, here.name, key)
    if total <= 1e-6 or budget <= 1e-9:
        return 0.0, f"You found nothing in season to gather at {place_name}."
    q = min(0.5 * total, float(y["base"]) * mult * min(1.5, total / budget) * (0.7 + 0.6 * rng.random()))
    wt = {k: v * float(PL.PLANTS[k]["ease"]) * ((3.0 if k in want else 0.4) if want else 1.0) for k, v in avail.items()}
    tw = sum(wt.values())
    got, food = {}, 0.0
    from cybertron2.engine.data import ITEMS
    for k, v in sorted(wt.items()):
        take = round(min(avail[k], q * v / tw * float(PL.PLANTS[k].get("kg", 1.0))), 2)   # kg a unit by kind (D2-258)
        if take <= 1e-6:
            continue
        here.apply("draw", parcel=key, key=k, qty=take)
        item = PL.PLANTS[k]["item"]
        here.apply("create", dst=out, item=item, qty=take, why=tech)
        got[item] = round(got.get(item, 0.0) + take, 2)
        food += take * float(ITEMS[item]["food"])
    PC.remember_land(mind, here.day, key, "wild food", "good" if total / budget > 0.5 else "thin", "found")
    if not got:
        return 0.0, f"You found nothing in season to gather at {place_name}."
    word = f"You gathered {', '.join(f'{v:g} {k}' for k, v in sorted(got.items()))} at {place_name}"
    sick = ""
    for k, take in ((k, got.get(PL.PLANTS[k]["item"], 0.0)) for k in kinds if PL.PLANTS[k].get("poison")):
        if take <= 0:
            continue
        know = PC.practised(mind)
        p = 0.0 if f"expert:{tech}" in know else float(PL.PLANTS[k]["poison"]) * (0.25 if tech in know else 1.0)
        if rng.random() < p * min(1.0, take):
            here.apply("harm", person=here.name, hunger=max(-2, int(here._w.s["people"][here.name].get("hunger", 0)) - 1))
            sick = " Some of them were bad: your belly cramped and you brought up what you had eaten."
            if tech not in know and rng.random() < 0.08:
                here.apply("die", person=here.name, cause=f"poisoned by {PL.PLANTS[k]['item']} gathered at {place_name}")
                sick = " Some of them were deadly."
    return food, word + "." + sick


def _follow_harvest(w, m, st, real) -> dict:
    """Within days of the harvest coming in, rats and mice move from the hedges to the barns (wild_systems.md §6, followers): the
    stores the ecology's kinds find on a village's land follow its real stores against their running mean, so a full barn after the
    harvest feeds (and draws) more of them. Returns that scale for the step."""
    seen = st.setdefault("stores_seen", [0.0] * m.n)
    a = np.ones(m.n)
    for i, nd in enumerate(m.nodes):
        if not m.home[i]:
            continue
        now = float(real["stores"].get(i, 0.0))
        base = float(seen[i]) if seen[i] > 1e-9 else now
        a[i] = 1.0 if base <= 1e-9 else float(np.clip(now / base, 0.2, 1.0 + 2.0 * max(FOLLOW_HARVEST.values())))
        seen[i] = round(0.9 * base + 0.1 * now, 4)
    return a


# ---------------------------------------------------------------------- wave 5: sites, individuals, rare regimes
def _site_candidates(w, node, where) -> list:
    out = []
    for pid, par in sorted(w.s["parcels"].items()):
        if par["node"] != node or par["cover"] not in where["covers"]:
            continue
        river = (par.get("land") or {}).get("river") not in (None, "none")
        beside = any((w.s["parcels"].get(q) or {}).get("cover") in (where.get("beside") or []) for q in par.get("adj") or [])
        if where.get("river") and not river:
            continue
        if where.get("beside") and not (beside or (where.get("or_river") and river)):
            continue
        out.append(pid)
    return out


def _seed_sites(w) -> None:
    """At world build: each village's sites where its land suits them (kinds.SITES), by a keyed draw; a beaver's dam is standing."""
    off = SW.sites_off(w.spec)                                            # sites a world switches off (W-69)
    sites = {}
    for node in sorted({p["node"] for p in w.s["parcels"].values()}):
        if node not in ((w.s["wild"].get("land") or {}).get("home") or {}):
            continue
        for kind, sp in sorted(SITES.items()):
            if kind in off:
                continue
            cand = _site_candidates(w, node, sp["where"])
            r = w.rng("wild-site", node, kind)
            if not cand or r.random() >= float(sp["p"]):
                continue
            pid = cand[int(r.random() * len(cand))]
            lo, hi = sp["size"]
            sites[f"{kind}@{pid}"] = {"kind": kind, "node": node, "parcel": pid, "size": float(lo + int(r.random() * (hi - lo + 1))),
                                      "last": None, "gone": None, "back": None, "dam": bool(sp.get("dam")), "k0": {}}
    w.s["wild"]["sites"] = sites
    for sid, site in sorted(sites.items()):
        if site["dam"]:
            _dam(w, sid, site, True, direct=True)


def _dam(w, sid, site, up, direct=False) -> None:
    """A beaver's dam up or down: the low ground beside it flooded (its grass's capacity cut), the water's fish raised, the drowned
    trees dead wood; down, all as it was."""
    d = SITES[site["kind"]]["dam"]
    par = w.s["parcels"][site["parcel"]]
    near = [q for q in [site["parcel"]] + list(par.get("adj") or []) if q in w.s["parcels"]]
    k0 = dict(site.get("k0") or {})
    seen = set()                                                            # a water body's stock raised once (D2-229)
    for q in near:
        p_ = w.s["parcels"][q]
        for key, mult, covers in ((d["floods"]["res"], d["floods"]["K"], d["floods"]["covers"]), ("fish", d["fish"], ["water"])):
            r = (p_.get("res") or {}).get(key)
            if not r or p_["cover"] not in covers or id(r) in seen:
                continue
            seen.add(id(r))
            base = float(k0.get(f"{q}|{key}", r["K"]))
            k0[f"{q}|{key}"] = base
            K = round(base * (float(mult) if up else 1.0), 4)
            fields = {"K": K, "S": round(min(float(r["S"]), K), 4)} if K < float(r["K"]) else {"K": K}
            if direct:
                PA.stock_seeded(w.s, q, key, **fields)
            else:
                PA.at_most(w, site["node"], q, key, fields["K"], fields.get("S"))
    if up and "dead" in (par.get("res") or {}):
        if direct:
            PA.stock_seeded(w.s, site["parcel"], "dead", S=round(float(par["res"]["dead"]["S"]) + float(d["dead"]), 4))
        else:
            w.apply("add_res", site["node"], parcel=site["parcel"], key="dead", qty=float(d["dead"]))
    site["k0"], site["dam"] = k0, bool(up)


def _sites_night(w, m, st) -> dict:
    """Each site's night (kinds.SITES): at the start of its season it comes back grown toward its cap, or crashed after a hard winter
    (or a great freeze); worked or hunted on in its season it may leave for good; it eats or harms the land about it; a broken dam
    is rebuilt in days while the family lives."""
    import copy
    sites = copy.deepcopy(w.s["wild"].get("sites") or {})
    if not sites:
        return {}
    watch = {pid for pid, v in (w.s["wild"].get("watch") or {}).items() if int(v.get("day", -9)) == w.d}
    worked = {}
    for e in w.s.get("events") or []:
        if e.get("kind") == "work":
            for ab in e.get("about") or []:
                if str(ab).startswith("parcel:"):
                    worked.setdefault(ab[7:], set()).add(e.get("tech"))
    out = {}
    for sid, site in sorted(sites.items()):
        sp = SITES[site["kind"]]
        if site.get("gone") is not None:
            continue
        node, pid = site["node"], site["parcel"]
        si, sd = _season_of(w, w.d)
        win = sp["season"]
        if si in win and sd == win[si][0]:                                # its season begins: back, grown or crashed
            site["last"] = site["size"]
            hw = sp.get("hard_winter")
            if hw and cond(w, node, {"hard_winter": int(hw["frozen"])}):
                site["size"] = round(float(site["size"]) * (1 - float(hw["crash"])), 2)
                site["why"] = "crash"
            else:
                cap = float(sp["cap"])
                fol = (sp.get("eats") or {}).get("follows")
                if fol:                                                    # the heads the village's stock can keep (brief 5 §4)
                    have = _site_stock(w, node, sp["eats"])
                    if have:
                        cap = min(cap, sum(have.values()) / float(fol))
                size0 = float(site["size"])
                site["size"] = round(size0 + float(sp["grow"]) * (cap - size0), 2)
                site["why"] = "grew" if site["size"] >= size0 or cap >= float(sp["cap"]) else "few"
            site["back"] = w.d
        for name, rg in REGIMES.items():                                   # a great freeze takes the herons
            if site["kind"] in (rg.get("site_crash") or {}) and name in REGIMES_ON(w, node) and site.get("froze") != w.d - 1:
                site["size"] = round(float(site["size"]) * (1 - float(rg["site_crash"][site["kind"]])), 2)
                site["froze"], site["why"] = w.d, "freeze"
        trouble = (worked.get(pid) or set()) & set(sp.get("troubled_by") or []) if sp.get("troubled_by") else worked.get(pid)
        if float(sp.get("leaves", 0)) > 0 and _season_window(w, w.d, win) and trouble:
            if w.rng("wild-site-leave", w.d, sid).random() < float(sp["leaves"]):
                site["gone"] = w.d                                          # troubled at the nests: gone for years (D2-198)
                out[sid] = {"gone": True}
                continue
        if sp.get("eats"):                                                 # its need, shared over the village's stock (brief 5 §4)
            e_ = sp["eats"]
            have = _site_stock(w, node, e_)
            tot = sum(have.values())
            need = float(e_["each"]) * float(site["size"])
            for q, S_ in sorted(have.items()):
                qty = round(min(float(e_["most"]) * S_, need * S_ / tot), 4) if tot > 1e-9 else 0.0
                if qty > 1e-6:
                    w.apply("draw", node, parcel=q, key=e_["res"], qty=qty)
        if sp.get("harm") and _season_window(w, w.d, win):
            h = sp["harm"]
            near = set(w.s["parcels"][pid].get("adj") or []) if h.get("beside") else {q for q, p_ in w.s["parcels"].items() if p_["node"] == node}
            for q in sorted(near):
                par = w.s["parcels"].get(q) or {}
                if par.get("node") != node or par.get("cover") != "field" or (h.get("watch_stops") and q in watch):
                    continue
                for hd, _, c in FM.standing(par):
                    age = w.d - int(c.get("sown", w.d))
                    qty = round(float(c.get("left", 0.0)) * min(0.2, float(h["share"]) * float(site["size"])), 4)
                    if c.get("crop") in h["crops"] and h["age"][0] <= age <= h["age"][1] and qty > 1e-9 and c.get("area_left", 0) > 1e-6:
                        w.apply("reap", node, parcel=q, qty=qty, **({"holder": hd} if hd is not None else {}))
                        site["harm_day"], site["harm_at"] = w.d, q
                        out.setdefault(sid, {})["harm"] = round(out.get(sid, {}).get("harm", 0.0) + qty, 4)
        if sp.get("dam") and not site.get("dam") and float(site["size"]) >= 1 and \
                w.d - int(site.get("broken", w.d)) >= int(round(float(sp["dam"]["rebuild_seasons"]) * w.season_len)):   # down a season (brief 5 §4)
            _dam(w, sid, site, True)
            site["rebuilt"] = w.d
    if sites != (w.s["wild"].get("sites") or {}):
        w.apply("set_wild", m.nodes[0], path=["sites"], value=sites)
    return out


def _site_stock(w, node, e_) -> dict:
    """{parcel: stock standing} of a site's `eats` stock on the village's parcels of its covers."""
    out = {}
    for q, par in sorted(w.s["parcels"].items()):
        r = (par.get("res") or {}).get(e_["res"])
        if par["node"] == node and par["cover"] in e_["covers"] and r and float(r["S"]) > 0 and WA.lead(w, q, e_["res"]):
            out[q] = float(r["S"])                                             # a water body's stock once (D2-229)
    return out


def site_work(here, key, y, place_name, mult) -> str:
    """Taking from a site (the young from a heronry or rookery, in their season), trapping at a lodge, or breaking a dam."""
    import copy
    w = here._w
    sid, site = next(((k, v) for k, v in sorted((w.s["wild"].get("sites") or {}).items()) if v["parcel"] == key and v["kind"] == y["site"]
                      and v.get("gone") is None), (None, None))
    if site is None:
        return f"There is no {y['site']} at {place_name}."
    site = copy.deepcopy(site)
    sp = SITES[site["kind"]]
    if y["do"] == "take":
        t = sp["take"]
        if not _season_window(w, here.day, t["season"]):
            return f"There are no young in the nests at {place_name} now."
        k = int(min(float(t["most"]), max(1.0, round(float(site["size"]) * 0.15 * mult))))
        k = min(k, int(site["size"]))
        if k < 1:
            return f"You found nothing to take at {place_name}."
        site["size"] = round(float(site["size"]) - k, 2)
        here.apply("create", dst=here.hands, item=t["item"], qty=round(k * float(t["each"]), 2), why="taken from the nests")
        word = f"You took {k} {t['words']} at {place_name}: {round(k * float(t['each']), 2):g} {t['item']}."
    elif y["do"] == "trap":
        if float(site["size"]) < 1:
            return f"There are no beavers left at {place_name}."
        site["size"] = round(float(site["size"]) - 1, 2)
        tr = sp["trap"]
        here.apply("create", dst=here.hands, item=tr["item"], qty=1, why="trapped")
        for it, q in (tr.get("also") or {}).items():
            here.apply("create", dst=here.hands, item=it, qty=float(q), why="trapped")
        if float(site["size"]) < 1:
            site["gone"] = here.day
        word = f"You trapped a beaver at {place_name}: a pelt and the castoreum." + (" That was the last of them." if site.get("gone") is not None else "")
    else:
        if not site.get("dam"):
            return f"The dam at {place_name} is already down."
        _dam(w, sid, site, False)
        site["broken"] = here.day
        word = f"You broke open the beaver dam at {place_name}; the water runs out of the meadow."
    here.apply("set_wild", path=["sites", sid], value=site)
    return word


def _site_at(w, key, homes) -> tuple:
    return next(((k, v) for k, v in sorted((w.s["wild"].get("sites") or {}).items()) if v["parcel"] == key and v.get("gone") is None
                 and SITES[v["kind"]].get("home") in homes), (None, None))


SET_HOLD_KG = {"trap in water": None, "gill net": {"run": 15.0, "open": 6.0}, "set line": {"run": 3.0, "open": 1.0}}   # u2 §4.4, §4.5
SNARE_NIGHT = {"dead": 0.8, "free": 1 / 3, "scavenged": 0.25, "scavenged_frost": 1 / 3}   # u2 §4.2 (default, est.; calibrate)


def _head_goods(k) -> dict:
    from cybertron2.engine.data import RESOURCES
    return dict((((RESOURCES.get(k) or {}).get("taken") or {}).get("goods")) or {})


def _snare_untended(w, cid, c) -> dict:
    """A snare line's untended night (u2 §4.2): a catch still alive breaks free 1 in 3, tearing its noose; a dead one is taken by a
    fox, crows or a stoat 1 in 4 a night (1 in 3 in a hard frost). Returns {"freed": n, "scavenged": n}."""
    out = {"freed": 0, "scavenged": 0}
    catch = list(c.get("catch") or [])
    if not catch or not any(float(q) > 1e-9 for q in c["goods"].values()):
        return out
    node = c["node"]
    rng = w.rng("snare-night", w.d, cid)
    frost = w.cold(node)
    keep = []
    for x in catch:
        if int(x.get("day", w.d)) >= w.d:
            keep.append(x)
            continue
        gone = None
        if x.get("alive") and rng.random() < SNARE_NIGHT["free"]:
            gone = "freed"
        elif rng.random() < (SNARE_NIGHT["scavenged_frost"] if frost else SNARE_NIGHT["scavenged"]):
            gone = "scavenged"
        if gone is None:
            keep.append(dict(x, alive=False))
            continue
        out[gone] += 1
        for item, q in sorted(_head_goods(x["kind"]).items()):
            have = float(w.s["containers"][cid]["goods"].get(item, 0.0))
            if have > 1e-9:
                w.apply("destroy", node, src=cid, item=item, qty=round(min(have, float(q) * int(x.get("n", 1))), 4),
                        why="taken from the snare in the night" if gone == "scavenged" else "broke free")
    if out["freed"]:                                                      # the noose torn as it broke free
        gear = GE.laid(c)
        gear["snare"] = max(0, int(gear.get("snare", 0)) - out["freed"])
        if not gear["snare"]:
            gear.pop("snare")
        SE.gear_left(w, node, cid, gear)
    if out["freed"] or out["scavenged"]:
        SE.catch_now(w, node, cid, keep)
        SE.lost(w, node, cid, out)
    return out


def _set_night(w, m, st) -> dict:
    """Each set thing draws once a night by the take's rule (brief 2 §4): the kinds in its village's home area and ring, the method's
    table and cue rows, the setter's skill and familiarity, at a lower chance than a hunter there; a catch goes into it as the kind's
    goods. A head met that is one of a run passing is not taken here: the set thing's draws on the run are kept (`w._set_run_wants`,
    {cid: {kind: heads}}, its room kept for them) and shared with the weirs and the race in the river's night (engine/features/wild/gear.py, W-69:
    within a parcel no gear stands before another).

    Placed gear (u2 §2, §4; u1 §4, §6; u3 §3): a set stands until taken up, never springing by age; its `line` is its sound pieces;
    under ice it is idle (takes nothing, robbed by nothing, its pieces' nights still run); a trap meets a run by its parcel's reach
    (the fen beside the river half); a gill net and a set line draw the water's own fish too; a snare line's catch is dead by morning
    4 in 5 and is scavenged or breaks free while untended; each night set is a night of its pieces' lives. A set with no gear record
    (a world saved before this) springs by age as before."""
    from cybertron2.engine import knowledge as KN
    from cybertron2.engine.data import RESOURCES, TECHNIQUES, WATER_WORKS
    land = w.s["wild"]["land"]
    out = {}
    pop = {k: [float(x) for x in v] for k, v in st["pop"].items()}
    run = run_density(w, m, st)                                           # a run passing tonight (brief 5 §2.4)
    wants = {}
    w._set_run_wants = wants
    for cid, c in sorted(w.s["containers"].items()):
        sp = c.get("set")
        if c.get("kind") != "set" or not sp or sp.get("sprung") is not None or sp.get("weir"):   # a weir's traps: its own rule
            continue
        node = c["node"]
        placed = "gear" in sp
        tech = sp["method"]
        if not placed:
            if w.d - int(sp["set_day"]) >= int(sp.get("life", 8)):
                SE.sprung(w, node, cid, w.d)
                continue
            line = int(sp.get("line", 1))
        else:
            if sp.get("state") in ("up", "spent"):
                continue
            line = GE.fishing(c)
            if line <= 0:
                SE.spent(w, node, cid, w.d)
                continue
            if tech in ("trap in water", "gill net", "set line") and WT.iced(w, c.get("parcel")):   # idle under ice (u1 §4)
                if sp.get("state") != "idle":
                    SE.iced(w, node, cid)
                GE.worn_night(w, cid)
                continue
            if sp.get("state") == "idle":
                SE.thawed(w, node, cid)
            if tech == "snare":
                _snare_untended(w, cid, c)
                c = w.s["containers"][cid]
                sp = c["set"]
                line = GE.fishing(c)
                if line <= 0:
                    continue
        y = TECHNIQUES[tech]["yield"]
        areas = [i for i, a in enumerate(m.ids) if land.get("home", {}).get(node) == a
                 or (land["areas"][a]["kind"] == "ring" and land["areas"][a].get("node") == node)]
        ri = next((i for i in areas if land["areas"][m.ids[i]]["kind"] == "ring"), areas[0] if areas else None)
        if ri is None:
            continue
        reach = WT.run_reach(w, c.get("parcel")) if placed and tech != "snare" else 1.0   # a run by the parcel's reach (u1 §6)
        rows = [r for r in (y.get("when") or []) if cond(w, node, r.get("if"), None, m, st, ri)]
        mind = SimpleMind(w, c.get("by"))
        cand = []
        for k, tw in sorted((y.get("takes") or {}).items()):
            if k not in pop:
                continue
            tk = (RESOURCES.get(k) or {}).get("taken") or {}
            tr = tk.get("traits") or {}
            x = 1.0
            for r in rows:
                if all(tr.get(t) == v for t, v in (r.get("for") or {}).items()):
                    x *= float(r.get("x", 1.0))
            for i in areas:                                                # by density on the ground the sets cover (brief 4 §2.10):
                dens = pop[k][i] * SW.resident(w.spec, k) + (run[k][i] * reach if k in run else 0.0)   # the village's own land, and half
                                                                            # that from the ring (no resident fish: a run's only, W-69)
                cnt = dens * float(m.km2[i])
                gr = min(float(m.km2[i]), float(sp.get("ground", 0.2)) * (1.0 if m.home[i] else 0.5))
                wgt = dens * gr * float(tk.get("detect", 0.2)) * float(tw) * x * MT.factor(mind, k)
                if wgt > 0 and cnt >= 1.0:
                    cand.append((k, i, wgt))
        total = sum(x[2] for x in cand)
        rng = w.rng("wild-set", w.d, cid)
        effort = float(TECHNIQUES[tech]["units"]) / 2.0 * float(sp["base"]) * line
        held = int(c.get("caught", 0) or 0) if any(float(q) > 1e-9 for q in c["goods"].values()) else 0   # emptied: room again
        per = int(TECHNIQUES[tech].get("set", {}).get("holds", 1))
        room = (per * line if placed else int(sp.get("holds", 1))) - held   # a snare holds one beast, a wicker trap several
        meet = float(TECHNIQUES[tech].get("set", {}).get("meet", HUNT["set_meet"]))
        tries = _poisson(rng, meet * total * effort, max(0, room)) if total > 0 else 0   # (brief 4 §2.10:
        skill = float(((w.s["know"].get(c.get("by")) or {}).get(tech) or {}).get("skill", KN.curve(tech, w.packs)[0]))   # the run shows)
        got = []
        cap = None
        passing = any(any(v[i] > 0 for i in areas) for k, v in run.items()) and reach > 0
        if tech == "trap in water":                                       # a set trap in water holds about 10 kg (D2-213, D2-258)
            cap = float(WATER_WORKS["trap"]["hold"]) * (line if placed else 1) - held_kg(c)
        elif tech in SET_HOLD_KG and SET_HOLD_KG[tech]:
            cap = float(SET_HOLD_KG[tech]["run"]) * line - held_kg(c)
        cap0 = cap
        for _ in range(tries):
            u, acc = rng.random() * total, 0.0
            for k, i, wgt in cand:
                acc += wgt
                if u < acc:
                    break
            tk = (RESOURCES.get(k) or {}).get("taken") or {}
            p = chance(0.6 * skill * float(sp["base"]) * (1 - float(tk.get("flee", 0.5))) * MT.factor(mind, k))   # brief 4c §3.1 (0.6 keeps brief 4's catch within about 6%)
            if rng.random() >= p:
                continue
            if cap is not None:                                           # no room for it: it swims free
                if _kg_of(k) > cap + 1e-9:
                    continue
                cap -= _kg_of(k)
            r_ = run[k][i] * reach if k in run else 0.0
            if r_ > 0 and rng.random() < r_ / (r_ + pop[k][i] * SW.resident(w.spec, k)):   # one of the run's: drawn on the run in
                wants.setdefault(cid, {})[k] = wants.get(cid, {}).get(k, 0) + 1           # the river's night, shared (gear.py)
                continue
            pop[k][i] = max(0.0, pop[k][i] - 1.0 / float(m.km2[i]))
            w.apply("set_wild", node, path=["state", "pop", k], value=pop[k])
            for item, q in sorted((tk.get("goods") or {}).items()):
                w.apply("create", node, dst=cid, item=item, qty=float(q), why="caught in a set")
            got.append(k)
        drew = 0.0
        if placed and tech in ("gill net", "set line"):                  # the water's own fish (u2 §4.4, §4.5): up to a night's draw
            fr = (w.s["parcels"].get(c.get("parcel")) or {}).get("res", {}).get("fish")   # at full stock, falling with S/K
            if fr and float(fr["K"]) > 0:
                q = float(SET_HOLD_KG[tech]["open"]) * line * max(0.0, min(1.0, float(fr["S"]) / float(fr["K"])))
                q *= 0.5 + rng.random()                                    # a night's luck about its mean
                q = min(q, max(0.0, (cap if cap is not None else q)), max(0.0, float(fr["S"]) - (w.p["refuge"] + 0.02) * float(fr["K"])))
                if q > 0.01:
                    drew = w.apply("draw", node, parcel=c["parcel"], key="fish", qty=round(q, 2))
                    if drew > 0:
                        w.apply("create", node, dst=cid, item="fish", qty=round(drew, 2), why="caught in a set")
                        if cap is not None:
                            cap -= drew
        if got:
            had = list(c.get("catch") or []) if held else []                   # what it holds, by the night caught (brief 4c §4)
            new = [{"kind": k, "day": w.d} for k in got]
            if tech == "snare":                                               # dead by morning 4 in 5 (u2 §4.2)
                new = [dict(x, alive=rng.random() >= SNARE_NIGHT["dead"]) for x in new]
            SE.caught(w, node, cid, had + new, held + len(got))
            out[cid] = got[0] if len(got) == 1 else got
        elif drew > 0:
            out[cid] = "fish"
        if placed:
            sp = w.s["containers"][cid]["set"]
            full = cap is not None and cap0 is not None and cap0 > 0 and cap < 0.5 * min([_kg_of(k) for k, _, _ in cand] or [1.0])
            SE.night(w, node, cid, w.d, passing, full)
            GE.worn_night(w, cid)
    return out


class SimpleMind:
    """A setter's mind store, for familiarity read away from them (a set thing catching by night)."""
    def __init__(self, w, name):
        self.store = (w.s.get("mind") or {}).get(name) or {}


def den_work(here, mind, tech, key, place_name, out, m_skill, y, a) -> tuple:
    """Den work (D2-204): at a lodge, the site's trap; elsewhere a take of the den-dwellers (the fox and her cubs in spring)."""
    sid, site = _site_at(here._w, key, ("lodge",))
    if site is not None:
        from cybertron2.engine import knowledge as KN
        from cybertron2.engine.data import TECHNIQUES
        KN.tried(here, mind, tech, True, units=TECHNIQUES[tech]["units"])   # practised here; a take practises in the hunt (4c §3.3)
        return 0.0, site_work(here, key, {"site": site["kind"], "do": "trap"}, place_name, m_skill), ""
    return WHU.take(here, mind, tech, key, place_name, out, m_skill, y, a)


def young(here, key, place_name, mult) -> str:
    """Gathering young (D2-204): the young from whichever colony is at the parcel (a heronry or a rookery), in its season."""
    sid, site = _site_at(here._w, key, ("colony",))
    if site is None:
        return f"There is no heronry or rookery at {place_name}."
    return site_work(here, key, {"site": site["kind"], "do": "take"}, place_name, mult)


def pest(here, key, place_name, a) -> str:
    """Pest work (D2-204): the pest named with `looking for`, else the worst on this field's village's land: its guard row (on the
    load: cut, days, what it kills) as the old rows had it."""
    from cybertron2.engine.here import Refused
    w = here._w
    crop = [k for k, r in LOADS.items() if r.get("on_crop") and r.get("guard")]
    want = str(a.get("looking for") or "").strip().lower()
    if want:
        named = [k for k in crop if want == k or want in LOAD_NAMES.get(k, ())]
        if not named:
            from cybertron2.engine.data import RESOURCES                       # a raider, not a pest of the crop: say what answers it
            raider = next((k for k, r in sorted(RESOURCES.items()) if r.get("near_people") and (want.rstrip("s") in k
                           or want in (r.get("taken") or {}).get("family", []))), None)
            if raider:
                raise Refused(f"{a.get('looking for')} are not worked off a crop like a pest: a watch on the field (guard the field) "
                              "or something to scare them keeps them off")
            raise Refused(f"you know of no pest called {a.get('looking for')!r} on a crop")
        load = named[0]
    else:
        m = model(w) if (w.s.get("wild") or {}).get("state") else None
        aid = (w.s["wild"].get("land") or {}).get("home", {}).get(here.node) if m else None
        L = ((w.s["wild"].get("state") or {}).get("loads") or {}).get("level") or {}
        i = m.ids.index(aid) if m and aid in m.ids else None
        par = w.s["parcels"].get(key) or {}
        kinds = {c.get("crop") for _, _, c in FM.standing(par)}

        def fits(k):                                                       # a pest of this ground: of its standing crop, or of
            r = LOADS[k]                                                   # its grass (moles on a meadow)
            return any(set(h.get("crops") or []) & kinds for h in r.get("harm") or []) \
                or any(par.get("cover") in (h.get("covers") or []) for h in r.get("harm_res") or [])
        harm = [k for k in crop if LOADS[k].get("harm") or LOADS[k].get("harm_res")]   # never the ladybirds unasked
        harm = [k for k in harm if fits(k)] or harm                        # the worst of those that harm here
        load = max(harm, key=lambda k: float(L.get(k, [0.0])[i]) if i is not None and k in L else 0.0) if harm else crop[0]
    return guard(here, key, {"load": load, **LOADS[load]["guard"]}, place_name)


def _seed_legends(w) -> None:
    """At world build, seldom: a legendary beast of a kind present in the world (D2-195), in the area its kind is thickest."""
    st = w.s["wild"].get("state") or {}
    if not st.get("pop"):
        return
    m = model(w)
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
            m = model(w)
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


def _shares(out, real, m) -> dict:
    """What share of each home's standing crop and store the wild kinds ate tonight, for the signs (engine/features/wild/signs.py eaten)."""
    res = {}
    for i, nd in enumerate(m.nodes):
        if not m.home[i]:
            continue
        for food in ("crops", "stores"):
            lost, have = float(out[food].get(nd, 0.0)), float(real[food].get(i, 0.0))
            if lost > 1e-6 and have > 1e-9:
                res.setdefault(nd, {})[food] = round(lost / have, 4)
    return res


# ---------------------------------------------------------------------- groups near people (wild_layer.md §3.4, D2-197, D2-198)
def _near(kind):
    from cybertron2.engine.data import RESOURCES
    return (RESOURCES.get(kind) or {}).get("near_people")


def _season_window(w, day, seasons) -> bool:
    cal = w.calendar(day)
    si = ["spring", "summer", "autumn", "winter"].index(cal["season"])
    sd = int(cal["day"]) - 1
    return si in seasons and seasons[si][0] <= sd <= seasons[si][1]


# ---------------------------------------------------------------------- conditions and effects (02zq; wild_systems.md §6, §10)
LEVEL_NAMES = None


def _level_name(x) -> str:
    L = MAST["levels"]
    return min(L, key=lambda k: abs(float(L[k]) - float(x)))


def _wx(w, node, day):
    return weather(w, [node], max(0, day))[node]


def _frozen_day(w, node, day) -> bool:
    v = _wx(w, node, day)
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
    from cybertron2.engine import environment as EV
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
            k0 = eco_day(w, day)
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
            k0 = eco_day(w, day)
            start = day - ((k0 % Y) - 3 * S) if (k0 % Y) >= 3 * S else day - (k0 % Y) - S
            if sum(1 for d in range(max(0, start), max(0, start) + S) if d <= day and _frozen_day(w, node, d)) < int(v):
                return False
        elif key == "open_water":
            m_ = m if m is not None else model(w)
            hi = _home_i(w, m_, node)
            f_ = open_water(w, m_, hi, node, day) if hi is not None else 1.0
            if ("frozen over" if f_ <= 0.0 else ("crowded" if f_ > 1.0 + 1e-6 else "open")) != v:
                return False
        elif key == "rain_after_dry":
            if _wx(w, node, day)["rain"] < 1.5 * RAIN_MEAN or any(_wx(w, node, day - k)["rain"] >= 0.5 * RAIN_MEAN for k in range(1, int(v) + 1)):
                return False
        elif key == "tomorrow":
            t = _wx(w, node, day + 1)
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
                here_run = RU.on_river(m if m is not None else model(w), node)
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


def layout_steps(w, a, b):
    from cybertron2.engine import layout as LY
    return 0 if a == b else LY.steps(w, a, b)


                                # a village farther off draws it by exp(-distance / the range's radius, sqrt(range_km2 / pi))


def group_at(w, kind, node):
    """The group of a kind that works a village: its own (kind@node), else a ranging group there tonight, else one whose range
    takes the village in (brief 4c §7.2). (gid, group) or (kind@node, None)."""
    gs = (w.s.get("wild") or {}).get("groups") or {}
    gid = f"{kind}@{node}"
    if gid in gs and not gs[gid].get("range"):
        return gid, gs[gid]
    mine = [(k, g) for k, g in sorted(gs.items()) if g.get("kind") == kind and g.get("range")]
    for k, g in mine:
        if g.get("node") == node:
            return k, g
    for k, g in mine:
        if node in (g.get("villages") or []):
            return k, g
    return gid, gs.get(gid)


def _hens_lay(w) -> None:
    """Kept hens lay (wild_layer.md, wave 2): an engine day is about 11 real days, so a hen lays about five eggs a day (calibrate)."""
    for bid, b in sorted(w.s["buildings"].items()):
        if not b.get("stock"):
            continue
        n = float((w.s["containers"].get(b["stock"], {}).get("goods") or {}).get("hen", 0))
        if n >= 1:
            si = ["spring", "summer", "autumn", "winter"].index(w.calendar()["season"])
            eggs = round(n * (5.0, 4.0, 2.0, 0.5)[si] * EGG_KG, 2)          # kg laid (eggs a hen on the old clock: OPEN L-138)
            if eggs > 0:
                w.apply("create", b["node"], dst=b["stock"], item="egg", qty=eggs, why="laid")


def _reach(m, land, node, rng_word) -> list:
    """The areas a hunt from a node covers: its own land (near), with the ring around (the wood around), and the wild areas that
    border the ring (far)."""
    ix = {a: i for i, a in enumerate(m.ids)}
    out = [ix[land["home"][node]]] if node in land.get("home", {}) else []
    if rng_word in ("the wood around", "far"):
        out += [ix[a] for a, x in land["areas"].items() if x["kind"] == "ring" and x["node"] == node]
    if rng_word == "far":
        ring = {m.ids[i] for i in out}
        out += sorted({ix[b if a in ring else a] for a, b, _ in land["links"] if (a in ring) != (b in ring)
                       and land["areas"][b if a in ring else a]["kind"] == "wild"})
    return sorted(set(out))


def _poisson(rng, lam, most) -> int:
    """A Poisson draw by inversion from the run's keyed random numbers, capped at `most`."""
    lam = max(0.0, float(lam))
    if lam <= 0:
        return 0
    k, p = 0, math.exp(-lam)
    acc, u = p, rng.random()
    while u > acc and k < most:
        k += 1
        p *= lam / k
        acc += p
    return k


def learned(wary) -> float:
    """What a kind's wariness does (brief 4b §2.1): it grows with the wariness and tops out (WARY `most`): game hunted hard is very
    shy, never impossible to come on."""
    x = max(0.0, float(wary))
    return x / (1.0 + x / float(WARY["most"]))


def chance(x) -> float:
    """A chance from the product of a baseline and its multipliers (brief 4c §3.1): 1 - e^(-x), the product itself at low odds,
    never certain, with no clip."""
    return 1.0 - math.exp(-max(0.0, float(x)))


def _a(kind) -> str:
    return ("an " if kind[0] in "aeiou" else "a ") + kind


def _crop_food(w, node) -> float:
    """The standing crop on a node's fields, in its own units (what `_crops` draws a share of)."""
    return sum(float(c.get("left", 0.0)) for pid, par in w.s["parcels"].items() if par["node"] == node
               for _, _, c in FM.standing(par) if c.get("area_left", 0) > 1e-6)


def _store_food(w, node) -> float:
    """The exposed store the ecology reads (u5 §5): each building's vermin goods by where they lie, and what is left at the doors
    (x1.5): grain heaped on floors and at doors feeds and draws the rats; a village of chests starves them down."""
    out = sum(SR.exposed(w, bid) for bid, b in sorted(w.s["buildings"].items()) if b["node"] == node and b.get("stock")
              and b.get("stock") in w.s["containers"] and not b.get("monument"))
    out += sum(float(q) * float(LEFT_OUT["exposure"]) for _, c in _left_out(w, node, vermin=True)
               for item, q in (c.get("goods") or {}).items() if item in DRY_STORES)
    return out


def _crops(w, node, share) -> float:
    """Draw a share of every standing crop on the node's fields (as herds trample, D2-123): what wild kinds ate in the night."""
    total = 0.0
    for pid, par in sorted(w.s["parcels"].items()):
        if par["node"] != node:
            continue
        for hd, _, c in FM.standing(par):
            left = float(c.get("left", 0.0))
            if c.get("area_left", 0) <= 1e-6 or left <= 1e-9:
                continue
            q = round(left * share, 4)
            if q <= 1e-9:
                continue
            w.apply("reap", node, parcel=pid, qty=q, **({"holder": hd} if hd is not None else {}))
            total += q
    return total


def _stops(b, kind, w=None) -> float:
    """What a building's beasts leave of a kind's take from its store (u5 §5; STORE_STOPS, storage §6 from Elton 1953, est.): a cat
    mice x0.4 and rats x0.7, a barn owl in its hole mice x0.6 and rats x0.9, a dog rats x0.5 and mice x0.8 (what the granary and the
    bins stop is in their exposure now, so it is not counted twice)."""
    col = STORE_KIND.get(kind, "other")
    keep = 1.0
    for f_, row in STORE_STOPS.items():
        if row.get("in_store"):                                            # a cat: a beast in the store, not a fitting (D2-206)
            have = w is not None and float((w.s["containers"].get(b.get("stock"), {}).get("goods") or {}).get(f_, 0)) >= 1
        elif row.get("occupied"):                                          # an owl in its hole
            have = w is not None and ((w.s["wild"].get(row["occupied"]) or {}).get(b.get("_id")) is not None)
        else:
            have = bool((b.get("fittings") or {}).get(f_))
        if have:
            keep *= float(row["keep"].get(col, row["keep"].get("other", 1.0)) if kind is not None else min(row["keep"].values()))
    return keep


def _left_out(w, node, vermin=False) -> list:
    """Food lying at the doors of a node's houses (D2-85 things there, D4-89): [(thing id, thing)] (brief 4 §4.1); with `vermin`, the
    piles of the goods vermin take (u5 §5: dry goods at a door too)."""
    items = DRY_STORES if vermin else LEFT_OUT["items"]
    out = []
    for cid, c in sorted(w.s["containers"].items()):
        if c.get("kind") == "pile" and c.get("node") == node and c.get("door") in w.s["buildings"] and not c.get("hidden") \
                and not c.get("lot") and any(float((c.get("goods") or {}).get(i, 0.0)) > 1e-9 for i in items):
            out.append((cid, c))
    return out


def _racks_in(w, node) -> list:
    """Racks of food hanging inside a node's houses, at a hearth (brief 4c §6.2): [(thing id, thing)]. Part of the house: what comes
    for them comes as for its store."""
    return [(cid, c) for cid, c in sorted(w.s["containers"].items()) if c.get("kind") == "pile" and c.get("node") == node
            and c.get("in") in w.s["buildings"] and c.get("lot")
            and any(float((c.get("goods") or {}).get(i, 0.0)) > 1e-9 for i in LEFT_OUT["items"])]


def _food_out_night(w) -> None:
    """Which houses had food left out at the door tonight, for the cats that come to it (brief 4 §4.1)."""
    rec = dict(w.s["wild"].get(LEFT_OUT["record"]) or {})
    for node in sorted(w.s["nodes"]):
        for cid, c in _left_out(w, node):
            rec[c["door"]] = w.d
    if rec != (w.s["wild"].get(LEFT_OUT["record"]) or {}):
        w.apply("set_wild", sorted(w.s["nodes"])[0], path=[LEFT_OUT["record"]], value=rec)


def _store_beasts(w, m, st) -> dict:
    """At a season's turn (D2-206; brief 2 K1): a cat (kinds.CAT) settles at a store with dry food and its prey about (no dog), or
    leaves one with none or with a dog; in its season a barn owl (kinds.OWL) takes an empty owl hole in a building nobody sleeps in."""
    out = {}
    if w.calendar(w.d + 1)["season"] == w.calendar()["season"]:
        return out
    land = w.s["wild"]["land"]
    sleeping = set((w.s.get("today") or {}).get("sleep", {}).values())
    nests = dict(w.s["wild"].get(OWL["record"]) or {})
    beast = CAT["item"]
    for bid, b in sorted(w.s["buildings"].items()):
        cid = b.get("stock")
        if not cid or cid not in w.s["containers"]:
            continue
        goods = w.s["containers"][cid].get("goods") or {}
        dry = sum(float(goods.get(i, 0)) for i in DRY_STORES)
        dog = bool((b.get("fittings") or {}).get("dog"))
        have = float(goods.get(beast, 0)) >= 1
        aid = land.get("home", {}).get(b["node"])
        i = m.ids.index(aid) if aid in m.ids else None
        prey = float(st["pop"][CAT["prey"]][i]) * float(m.km2[i]) if i is not None and CAT["prey"] in st["pop"] else 0.0
        rng = w.rng("wild-cat", w.d, bid)
        fed = w.d - int(((w.s["wild"].get(LEFT_OUT["record"]) or {}).get(bid) or -99)) <= int(CAT["fed_days"])   # food left out lately
        mice = dry > 1e-6 and prey >= float(CAT["prey_least"])
        S = w.year_days() // 4
        if have and (dog or (not mice and w.d - int(((w.s["wild"].get(LEFT_OUT["record"]) or {}).get(bid) or -99)) > S)):
            w.apply("destroy", b["node"], src=cid, item=beast, qty=float(goods[beast]), why="it went off")
            out[bid] = "left"                                               # no mice and no food left out for a season (cats.md §3)
        elif not have and not dog and (mice or fed) and rng.random() < float(CAT["fed_p" if fed else "settle_p"]):
            w.apply("create", b["node"], dst=cid, item=beast, qty=1.0, why="it came in after the prey in the store")
            w.event(b["node"], beast, f"a {beast} has taken up at {b['name']}", about=[f"building:{bid}"], salience=0.3, tags=["animals"])
            out[bid] = "came"
        if (b.get("fittings") or {}).get(OWL["fitting"]) and nests.get(bid) is None and w.calendar(w.d + 1)["season"] == OWL["season"] \
                and bid not in sleeping and w.rng("wild-nest", w.d, bid).random() < float(OWL["take_p"]):
            nests[bid] = w.d
            out[bid] = "nested"
    if nests != (w.s["wild"].get(OWL["record"]) or {}):
        w.apply("set_wild", m.nodes[0], path=[OWL["record"]], value=nests)
    return out


def _stores(w, node, share) -> float:
    """What wild kinds took tonight from a node's stores (u5 §5), kind by kind ({kind: share}): from each portion of each building's
    vermin goods, q x share x its exposure (where it lies: loose 1.0, sacks 0.8 and 0.7, a chest 0.2 and 0.15, hung 0.3; the space's
    factor with it) x what its beasts stop x a plague; at the doors x1.5, dry goods too. Each building keeps where it lost most, for
    its signs (`vermin`)."""
    shares = share if isinstance(share, dict) else {None: share}
    total = 0.0
    plague = 1.0 + sum(float(r.get("stores", 0.0)) for name, r in REGIMES_ON(w, node).items())
    for bid, b in sorted(w.s["buildings"].items()):
        if b["node"] != node or not b.get("stock") or b.get("stock") not in w.s["containers"] or b.get("monument"):
            continue
        cid = b["stock"]
        lost_by, items_by = {}, {}
        racks = {r: c for r, c in _racks_in(w, node) if c["in"] == bid}
        for item, q, kind in SR.vermin_portions(w, bid):
            f = sum(sh * SR.exposure(kind, STORE_KIND.get(k, "other")) * _stops(dict(b, _id=bid), k, w) for k, sh in shares.items())
            take = round(float(q) * f * plague, 4)
            if take <= 1e-6:
                continue
            src = cid
            if kind == "smoke loft" and item not in w.goods(cid):              # hung in a lot inside (u4)
                src = next((r for r, c in racks.items() if float(c["goods"].get(item, 0.0)) > 1e-9), None)
                if src is None:
                    continue
            take = min(take, float(w.goods(src).get(item, 0.0)))
            if take > 1e-6:
                w.apply("destroy", node, src=src, item=item, qty=take, why="eaten in store by wild kinds")
                total += take
                key = "hung" if kind == "smoke loft" else kind
                lost_by[key] = lost_by.get(key, 0.0) + take
                items_by.setdefault(key, set()).add(item)
        if lost_by:
            where = max(sorted(lost_by), key=lambda k: lost_by[k])
            w.apply("set", node, ref=("building", bid), field="vermin", value={"day": w.d, "where": where, "lost": round(sum(lost_by.values()), 4),
                                                                              "what": " and ".join(sorted(items_by[where]))})   # what was at it (W-111)
    door = float(LEFT_OUT["exposure"])
    for pid_, c in _left_out(w, node, vermin=True) + [x for x in _left_out(w, node) if x not in _left_out(w, node, vermin=True)]:
        for item in sorted(set(LEFT_OUT["items"]) | set(DRY_STORES)):
            q = float((c.get("goods") or {}).get(item, 0.0))
            take = round(q * min(1.0, door * sum(shares.values())), 4)
            if take > 1e-6:
                w.apply("destroy", node, src=pid_, item=item, qty=take, why="eaten by vermin at the door")
                total += take
                if c.get("door") in w.s["buildings"]:
                    w.apply("set", node, ref=("building", c["door"]), field="vermin", value={"day": w.d, "where": "door", "lost": round(take, 4)})
    return total


# ---------------------------------------------------------------------- the river: runs, weirs, the mill's gap (brief 5 §2, §3, §3a)
def _climate(w) -> bool:
    from cybertron2.engine import climate as CL
    return bool(CL.on(w))


def _runs_cued(w) -> bool:
    """Whether the runs start on their weather cue (with the climate on) or on their windows' set nights: a world may set
    `runs_set_nights` to keep the climate and still run them on set nights (D2-231: the cue by the river's level, D2-215, not built)."""
    return _climate(w) and not (getattr(w, "spec", None) or {}).get("runs_set_nights")


def _river_parcel(w, pid) -> bool:
    p = w.s["parcels"].get(pid) or {}
    return p.get("cover") == "water" and (p.get("land") or {}).get("river") not in (None, "none")


def is_weir(b) -> bool:
    return (b or {}).get("monument") == "weir"


def weirs(w, node) -> list:
    """The finished weirs at a village, [(bid, building)]."""
    return [(bid, b) for bid, b in sorted(w.s["buildings"].items()) if is_weir(b) and b.get("node") == node and not b.get("unfinished")]


def mill_water(w, b):
    """A water wheel's water: the river parcel at its building, or beside it (the leat's), the first by name; else the village's own
    river water (a leat brought from it); None off a river."""
    par = w.s["parcels"].get(b.get("parcel")) or {}
    for q in [b.get("parcel")] + sorted(par.get("adj") or []):
        if _river_parcel(w, q):
            return q
    return next((q for q, p in sorted(w.s["parcels"].items()) if p.get("node") == b.get("node") and _river_parcel(w, q)), None)


def has_gap(w, b) -> bool:
    """A weir, or a water wheel on a river that a run passes (brief 5 §3a): a gap, open or shut. A mill elsewhere has none."""
    if is_weir(b):
        return True
    if not (b.get("fittings") or {}).get("water wheel") or not on(w) or not (w.s.get("wild") or {}).get("state"):
        return False
    return mill_water(w, b) is not None and RU.on_river(model(w), b.get("node"))


def gap(b) -> str:
    """A gap's state: a new weir's and a new water wheel's are shut (as built to fish, and as a miller builds it)."""
    return str(b.get("gap") or "shut")


def mills(w, node) -> list:
    return [(bid, b) for bid, b in sorted(w.s["buildings"].items()) if b.get("node") == node and not b.get("unfinished")
            and (b.get("fittings") or {}).get("water wheel") and has_gap(w, b)]


def made(b) -> dict:
    """The wild's fields on a building as it is made, seeded or raised (`building.made`): a weir's crew, a weir's or a mill's gap
    (brief 5 §3), a weir's sections (D2-210)."""
    return {k: list(b[k]) if isinstance(b[k], list) else b[k] for k in ("crew", "gap", "sections") if b.get(k) is not None}


def sections_now(w, at, bid, secs) -> None:
    """A weir's sections now (D2-210): worn tonight, mended, built or rebuilt in timber."""
    w.apply("set", at, ref=("building", bid), field="sections", value=secs)


def sections(b) -> list:
    """A weir's sections (D2-210) as [{"m": wattle | timber, "foot": a stone footing, "level": 5 to 0}], first to last: position decides
    share and hold, material wear and cost (engine/features/wild/gear.py, W-69). A material's name alone is a sound section of it at the building's
    level (an old world's list); a weir built before the sections is one wattle section, at the building's level."""
    from cybertron2.engine.features.building import buildings as BL
    if b.get("sections"):
        return GR.normal(b["sections"], BL.level(b))
    return [{"m": "wattle", "foot": False, "level": BL.level(b)}]


def weir_share(b) -> float:
    """What a weir takes of each run passing tonight (D2-210): each section's share by its place and condition, all of it x `open`
    with the gap open (engine/features/wild/gear.py)."""
    return GR.share(sections(b), gap(b))


def weir_hold(b) -> float:
    """What a weir's traps hold a night, in kg (D2-210, D2-258): each section's by its place and condition."""
    return GR.hold(sections(b))


def _upstream(w, pid) -> int:
    """How far up its village's water a parcel lies: the steps along the parcels' `down` to where the water leaves (D2-210: weirs take
    in turn from upstream)."""
    n, q, seen = 0, pid, set()
    while q in w.s["parcels"] and q not in seen:
        seen.add(q)
        q = (w.s["parcels"][q].get("land") or {}).get("down")
        n += 1
    return n


def water_kind(w, m, pid) -> str:
    """A weir's water (D2-210): an upland beck (a brook high up), a large river (the stretch holds big river), else a lowland river."""
    from cybertron2.engine.data import WATER_WORKS
    land = (w.s["parcels"].get(pid) or {}).get("land") or {}
    if land.get("river") == "brook" and float(land.get("elevation", 0.0)) >= float(WATER_WORKS["weir"]["wear"]["beck_m"]):
        return "beck"
    return "large" if float(RU.net(m).big.get(f"v:{w.s['parcels'][pid]['node']}", 0.0)) > 0 else "lowland"


def _kg_of(kind) -> float:
    """What a head of a kind weighs in a trap, in kg: its taken goods that are food (D2-258: holds in kg, not food)."""
    from cybertron2.engine.data import ITEMS, RESOURCES
    return sum(float(q) * float((ITEMS.get(i) or {}).get("weight", 1.0))
               for i, q in ((((RESOURCES.get(kind) or {}).get("taken") or {}).get("goods")) or {}).items()
               if float((ITEMS.get(i) or {}).get("food", 0.0)) > 0)


def held_kg(c) -> float:
    """The kg of food a set thing or a weir's traps hold (D2-258)."""
    from cybertron2.engine.data import ITEMS
    return sum(float(q) * float((ITEMS.get(i) or {}).get("weight", 1.0)) for i, q in c["goods"].items()
               if float((ITEMS.get(i) or {}).get("food", 0.0)) > 0)


def _weir_wear(w, m, bid, b, flow) -> list:
    """A weir's sections worn tonight (D2-210): each loses Poisson(base x material x water x flow x the gap shut in high water x ice)
    levels; the building's level is its best section's. Returns the levels each lost."""
    from cybertron2.engine.features.building import buildings as BL
    from cybertron2.engine.data import WATER_WORKS
    W = WATER_WORKS["weir"]
    E = W["wear"]
    node = b["node"]
    ice = float(E["ice"]) if w.cold(node) else (float(E["thaw"]) if w.d >= 2 and w.cold(node, w.d - 1) and w.cold(node, w.d - 2) else 1.0)
    high = flow in ("high", "spate", "flood")
    x = float(E["base"]) * float(E["water"][water_kind(w, m, b["parcel"])]) * float(E["flow"][flow]) * ice \
        * (float(E["gap_high"]) if high and gap(b) == "shut" else 1.0)
    secs = sections(b)
    lost = []
    for j, sc in enumerate(secs):
        mat = GR.wear_of(sc)                                             # by material (and footing), not position (W-69)
        n = _poisson(w.rng("weir-wear", w.d, bid, j), x * mat, 5) if int(sc["level"]) > 0 else 0
        lost.append(n)
        sc["level"] = max(0, int(sc["level"]) - n)
    if any(lost):
        sections_now(w, node, bid, secs)
        best = max(int(sc["level"]) for sc in secs)
        if best != BL.level(b):
            BL.set_level(w, node, bid, best)
        BD.broke(w, node, bid, level=best, by=[flow] + (["ice"] if ice > 1 else []), sections=lost)
    return lost


def mill_rate(w, b) -> float:
    """A water mill's rate by its gap (brief 5 §3a.1): shut, full; open, `open_rate` (the head of water lost)."""
    from cybertron2.engine.data import WATER_WORKS
    return float(WATER_WORKS["mill"]["open_rate"]) if has_gap(w, b) and gap(b) == "open" else 1.0


def _dam_stops(w, m) -> dict:
    """Each stretch's share of a run going up held below its shut dams tonight: {stretch: share}."""
    from cybertron2.engine.data import WATER_WORKS
    out = {}
    for node in sorted({b.get("node") for b in w.s["buildings"].values()}):
        n = sum(1 for _, b in mills(w, node) if gap(b) == "shut")
        if n:
            out[f"v:{node}"] = 1.0 - (1.0 - float(WATER_WORKS["mill"]["stop"])) ** n
    return out


def weir_trap(w, bid):
    """The weir's own traps (a set thing at its parcel, `weir`: its building), or None."""
    return next((cid for cid, c in sorted(w.s["containers"].items()) if c.get("kind") == "set" and (c.get("set") or {}).get("weir") == bid),
                None)


def _weir_trap_make(w, bid, b) -> str:
    """The weir's traps, made the first night it stands: anyone's set thing by brief 4c's rules, known to its crew."""
    from cybertron2.engine import things as TH
    cid = weir_trap(w, bid)
    if cid is not None:
        return cid
    crew = list(b.get("crew") or [])
    by = crew[0] if crew else None
    cid = w.apply("new_thing", b["node"], node=b["node"], parcel=b["parcel"], kind="set", by=by, crew=crew,
                  set={"method": "trap in water", "weir": bid, "life": 0, "base": 0.0, "set_day": w.d, "line": 1, "holds": 0})
    for n in crew:
        if n in w.s["people"] and w.s["people"][n].get("alive", True):
            TH.remember(w, n, cid, "put")
    return cid


def _catch_into(w, node, cid, kind, heads, why) -> None:
    from cybertron2.engine.data import RESOURCES
    c = w.s["containers"][cid]
    tk = (RESOURCES.get(kind) or {}).get("taken") or {}
    held = any(float(q) > 1e-9 for q in c["goods"].values())
    for item, q in sorted((tk.get("goods") or {}).items()):
        w.apply("create", node, dst=cid, item=item, qty=round(float(q) * heads, 4), why=why)
    had = list(c.get("catch") or []) if held else []
    SE.caught(w, node, cid, had + [{"kind": kind, "day": w.d, "n": int(heads)}], int(c.get("caught", 0) or 0) * held + int(heads))


def _runs_night(w, m) -> dict:
    """The river's night (brief 5): the runs at each village are shared by its gear (engine/features/wild/gear.py, W-69): each weir takes its share of
    the runs into its traps, up to what they hold (D2-210), a trap set in a shut mill's race its share of a run going down, the traps
    set in the water what they met of it; gear in one parcel shares the run passing in proportion, and between parcels a run going
    down meets the upstream gear first, one going up the downstream first; the otters rob the unwatched traps in the
    water; the river's flow wears the weirs and a spate wrecks the traps; and the runs move on (with tomorrow's cue, and the dams shut
    tonight holding a run going up as it arrives)."""
    from cybertron2.engine.data import WATER_WORKS
    import copy
    st = w.s["wild"]["state"]
    if not RU.active(m):
        return {}
    st = copy.deepcopy(st)
    day = eco_day(w)
    out = {}
    nt = RU.net(m)
    before = {nd: RV.passing(m, st, nd, day) for nd in sorted({p_["node"] for p_ in w.s["parcels"].values()}) if f"v:{nd}" in nt.members}
    wants = getattr(w, "_set_run_wants", None) or {}                     # the set things' draws on the run tonight (_set_night)
    w._set_run_wants = {}
    worth = {k: _kg_of(k) for k in RU.runners_of(m)}                       # the holds in kg (D2-258)
    gear_at = {}                                                           # the river's gear by village: weirs, the race, set traps
    for node in sorted({b.get("node") for b in w.s["buildings"].values() if b.get("node") in w.s["nodes"]}):
        for bid, b in weirs(w, node):
            if not _river_parcel(w, b["parcel"]):
                continue
            cid = _weir_trap_make(w, bid, b)
            gear_at.setdefault(node, []).append({"id": ("weir", bid), "parcel": b["parcel"], "pos": _upstream(w, b["parcel"]),
                                                 "share": weir_share(b), "dirs": ("down", "up"), "worth": worth,
                                                 "room": max(0.0, weir_hold(b) - held_kg(w.s["containers"][cid])), "cid": cid})
        for bid, b in mills(w, node):                                     # the race (§3a.2)
            if gap(b) != "shut":
                continue
            water = mill_water(w, b)
            trap = next((cid for cid, c in sorted(w.s["containers"].items()) if c.get("kind") == "set" and c.get("parcel") == water
                         and (c.get("set") or {}).get("method") == "trap in water" and not (c.get("set") or {}).get("weir")
                         and (c.get("set") or {}).get("sprung") is None), None)
            if trap is None:
                continue
            kept = sum(q * worth.get(k, _kg_of(k)) for k, q in (wants.get(trap) or {}).items())   # its own draws' room kept
            gear_at.setdefault(node, []).append({"id": ("race", bid), "parcel": water, "pos": _upstream(w, water),
                                                 "share": float(WATER_WORKS["mill"]["race"]), "dirs": ("down",), "worth": worth,
                                                 "room": max(0.0, float(WATER_WORKS["trap"]["hold"]) - held_kg(w.s["containers"][trap]) - kept),
                                                 "cid": trap})   # a trap's hold in kg (D2-213, D2-258)
    for cid, want in sorted(wants.items()):                               # the set traps: their draws, as a share of the run
        c = w.s["containers"][cid]
        n0 = {}
        for p in RU.today(m, st, day):
            if p["g"] == f"v:{c['node']}":
                n0[p["k"]] = n0.get(p["k"], 0.0) + float(p["n"])
        sh = {k: min(1.0, q / n0[k]) for k, q in want.items() if n0.get(k, 0.0) > 1e-9}
        if sh:
            gear_at.setdefault(c["node"], []).append({"id": ("set", cid), "parcel": c.get("parcel"), "pos": _upstream(w, c.get("parcel")),
                                                      "share": sh, "dirs": ("down", "up"), "worth": worth, "room": None, "cid": cid})
    why = {"weir": "the weir", "race": "the mill race", "set": "caught in a set"}
    for node, gear in sorted(gear_at.items()):
        g = f"v:{node}"
        if g not in nt.members:
            continue
        ic = WT_.stretch_ice(w, node)                                     # under ice (u1 §4): at the edges only the weir's gap fishes,
        if ic == "edges":                                                  # for the fish going up under the ice; frozen over, nothing
            gear = [dict(x, dirs=("up",)) for x in gear if x["id"][0] == "weir"]
        elif ic == "over":
            gear = []
        if not gear:
            continue
        pulses = [p for p in RU.today(m, st, day) if p["g"] == g]          # (the state's own pulses: thinned in place)
        got = GR.share_run(pulses, gear)
        for x in gear:
            for k, q in sorted((got.get(x["id"]) or {}).items()):
                _catch_into(w, node, x["cid"], k, q, why[x["id"][0]])
                out.setdefault(x["id"][0] if x["id"][0] != "set" else "trap", {}).setdefault(x["id"][1], {})[k] = q
    out_ = _robbers(w, m, st)
    if out_:
        out["robbed"] = out_
    nodes = sorted(set(m.nodes))
    wx_today = weather(w, nodes, w.d)                                     # the river's flow tonight (D2-210), from the catchment's rain
    mem = {nd: [float((wx_today.get(nd) or {}).get("rain", 0.0))] + list((st["runs"].get("rain") or {}).get(nd) or [])
           for nd in sorted(set(nodes) | set((st["runs"].get("rain") or {})))}
    flows = {}
    for node in sorted({b.get("node") for b in w.s["buildings"].values() if b.get("node") in w.s["nodes"]} |
                       {c.get("node") for c in w.s["containers"].values() if c.get("kind") == "set"}):
        g = f"v:{node}"
        if g in nt.members:
            flows[node] = RU.flow(nt, g, mem, WATER_WORKS["weir"]["wear"]["flow_at"])
    for node, fl in sorted(flows.items()):
        for bid, b in weirs(w, node):                                     # the river wears the weirs (D2-210)
            lost = _weir_wear(w, m, bid, b, fl)
            if any(lost):
                out.setdefault("wear", {})[bid] = {"flow": fl, "lost": lost}
        wreck = float((WATER_WORKS["trap"]["wreck"]).get(fl, 0.0))
        if wreck > 0:                                                     # placed gear torn away piece by piece, its share of the
            for cid, c in sorted(w.s["containers"].items()):
                sp = c.get("set") or {}
                if c.get("kind") != "set" or c.get("node") != node or "gear" not in sp or sp.get("weir") \
                        or sp.get("state") in ("up", "spent", "idle") or sp.get("method") not in ("trap in water", "gill net", "set line"):
                    continue
                cover = (w.s["parcels"].get(c.get("parcel")) or {}).get("cover")
                rate = wreck if _river_parcel(w, c.get("parcel")) else (WT.fen_wreck(fl) if cover == "fen" and WT.run_reach(w, c["parcel"]) > 0 else 0.0)
                if sp.get("method") == "gill net":                         # a net fouls in a spate, is torn in a flood (u2 §4.4)
                    rate = 0.3 if fl == "flood" and rate > 0 else 0.0
                if rate <= 0:
                    continue
                n0 = sum(GE.laid(c).values())
                lost = GE.tear(w, cid, (rate, w.rng("trap-wreck", w.d, cid)), fl)
                if lost:
                    share = lost / max(1, n0)
                    for item, q in sorted(w.s["containers"][cid]["goods"].items()):
                        if float(q) > 1e-9:
                            w.apply("destroy", node, src=cid, item=item, qty=round(float(q) * share, 4), why=f"swept away in the {fl}")
                    out.setdefault("wrecked", []).append(cid)
            for cid, c in sorted(w.s["containers"].items()):
                sp = c.get("set") or {}
                if c.get("kind") != "set" or c.get("node") != node or "gear" in sp or sp.get("method") != "trap in water" or sp.get("weir") \
                        or sp.get("sprung") is not None or not _river_parcel(w, c.get("parcel")):
                    continue                                              # an older world's trap: all or nothing, as before
                if w.rng("trap-wreck", w.d, cid).random() < wreck:
                    for item, q in sorted(c["goods"].items()):
                        if float(q) > 1e-9:
                            w.apply("destroy", node, src=cid, item=item, qty=float(q), why="swept away in the spate")
                    SE.catch_gone(w, node, cid)
                    SE.sprung(w, node, cid, w.d, wrecked=fl)
                    out.setdefault("wrecked", []).append(cid)
    for cid, c in sorted(w.s["containers"].items()):
        sp = c.get("set") or {}
        if c.get("kind") != "set" or "gear" not in sp or sp.get("weir") or sp.get("state") in ("up", "spent") \
                or sp.get("method") not in ("trap in water", "gill net", "set line"):
            continue
        rate = WT.thaw_wreck(w, c.get("parcel"))
        if rate > 0 and GE.tear(w, cid, (rate, w.rng("thaw-wreck", w.d, cid)), "thaw"):
            out.setdefault("thaw", []).append(cid)
    if flows:
        out["flow"] = flows
    iced = {}                                                             # a run held at an iced stretch (u1 §4)
    for node in sorted({p_["node"] for p_ in w.s["parcels"].values()}):
        ic = WT.stretch_ice(w, node)
        if ic != "open":
            iced[f"v:{node}"] = ic
    if iced:
        out["iced"] = iced
    RV.record(w, m, st, day, before, flows, out)                          # the river's night record (u8 §1), before the runs move on
    eff = RU.advance(m, st, day, wx_today, weather(w, nodes, w.d + 1), stops=_dam_stops(w, m), weather=_runs_cued(w), iced=iced)
    if any(eff.values()):
        out["moved"] = eff
    held = {p["g"]: True for p in RU.today(m, st, day + 1) if p.get("held")}
    if held:
        out["held"] = sorted(held)
    w.apply("set_wild", m.nodes[0], path=["state", "runs"], value=st["runs"])
    before = w.s["wild"]["state"]["pop"]
    for k in sorted(st["pop"]):                                            # the runners that left their areas tonight
        if st["pop"][k] != before.get(k):
            w.apply("set_wild", m.nodes[0], path=["state", "pop", k], value=st["pop"][k])
    return out


def _robbers(w, m, st) -> dict:
    """An otter at the set things in the water at night (brief 5 §4): at a village with otters about (in its home area and ring), each
    set thing in water holding a catch, unwatched tonight, is robbed at 1 - e^(-rob x otters) of `share` of its heads (at most `most`),
    leaving its sign."""
    land = w.s["wild"]["land"]
    robbers = [k for k in WATER_ROBBERS if k in st["pop"]]
    if not robbers:
        return {}
    out = {}
    watch = {pid for pid, v in (w.s["wild"].get("watch") or {}).items() if int(v.get("day", -9)) == w.d}
    for cid, c in sorted(w.s["containers"].items()):
        sp = c.get("set")
        if c.get("kind") != "set" or not sp or sp.get("method") != "trap in water" or c.get("parcel") in watch \
                or sp.get("state") in ("idle", "up", "spent"):                    # nothing robs gear frozen in (u1 §4)
            continue
        caught = [x for x in (c.get("catch") or []) if any(float(q) > 1e-9 for q in c["goods"].values())]
        if not caught:
            continue
        node = c["node"]
        areas = [i for i, a in enumerate(m.ids) if land.get("home", {}).get(node) == a
                 or (land["areas"][a]["kind"] == "ring" and land["areas"][a].get("node") == node)]
        n_ot = sum(float(st["pop"][k][i]) * float(m.km2[i]) for k in robbers if k in st["pop"] for i in areas)
        if n_ot < float(ROB_SETS["least"]):
            continue
        r = w.rng("wild-rob-set", w.d, cid)
        if r.random() >= 1.0 - math.exp(-float(ROB_SETS["rob"]) * n_ot):
            continue
        heads = sum(int(x.get("n", 1)) for x in caught)
        k_ = min(int(ROB_SETS["most"]), max(1, int(round(heads * float(ROB_SETS["share"])))))
        left, gone = [], 0
        for x in caught:                                                  # the freshest first, a head at a time
            n = int(x.get("n", 1))
            t = min(n, k_ - gone)
            gone += t
            for item, q in sorted(((TAKEN.get(x["kind"]) or {}).get("goods") or {}).items()):
                have = float(w.s["containers"][cid]["goods"].get(item, 0.0))
                if have > 1e-9 and t > 0:
                    w.apply("destroy", node, src=cid, item=item, qty=round(min(have, float(q) * t), 4), why="robbed in the night")
            if n - t > 0:
                left.append(dict(x, n=n - t))
        SE.robbed_in_the_night(w, node, cid, left, w.d, gone, robbers[0])
        out[cid] = gone
    return out


def run_density(w, m=None, st=None) -> dict:
    """{kind: [heads a km2 by area]} of the runs at their stretches today, thickened in the water people fish (RUN `dense`)."""
    m = m if m is not None else model(w)
    st = st if st is not None else w.s["wild"]["state"]
    if not st.get("runs"):
        return {}
    return {k: [x * float(RUN["dense"]) for x in v] for k, v in RU.density(m, st, eco_day(w)).items()}


def run_here(w, node, pid) -> bool:
    """A run passes this village's water at this river parcel today (Q-79 bug 1: the edge reaches a run where no resident fish live)."""
    if not on(w) or not (w.s.get("wild") or {}).get("state") or not _river_parcel(w, pid):
        return False
    st = w.s["wild"]["state"]
    if not st.get("runs"):
        return False
    m = model(w)
    i = RU.net(m).area.get(f"v:{node}")
    return i is not None and any(v[i] > 0 for v in run_density(w, m, st).values())


def run_kinds(w, node, pid) -> list:
    """The kinds of a run passing this village's water at a river parcel today (u2 §4.1's water axis)."""
    if not on(w) or not (w.s.get("wild") or {}).get("state") or not _river_parcel(w, pid):
        return []
    st = w.s["wild"]["state"]
    if not st.get("runs"):
        return []
    m = model(w)
    i = RU.net(m).area.get(f"v:{node}")
    return sorted(k for k, v in run_density(w, m, st).items() if i is not None and v[i] > 0)


def flow_tonight(w, node) -> str:
    """The river's flow tonight at a village (normal, high, spate, flood), from the catchment's rain today and before (as
    `_runs_night` reads it); normal where no river runs."""
    from cybertron2.engine.data import WATER_WORKS
    try:
        if not on(w) or not (w.s.get("wild") or {}).get("state"):
            return "normal"
        m = model(w)
        if not RU.active(m):
            return "normal"
        st = w.s["wild"]["state"]
        nodes = sorted(set(m.nodes))
        wx = weather(w, nodes, w.d)
        rain = (st.get("runs") or {}).get("rain") or {}
        mem = {nd: [float((wx.get(nd) or {}).get("rain", 0.0))] + list(rain.get(nd) or []) for nd in sorted(set(nodes) | set(rain))}
        nt = RU.net(m)
        g = f"v:{node}"
        return RU.flow(nt, g, mem, WATER_WORKS["weir"]["wear"]["flow_at"]) if g in nt.members else "normal"
    except Exception:
        return "normal"


def run_take(here, mind, tech, key, units, x=1.0) -> tuple:
    """Fishing by hand where a run is (brief 5 §3a.2: the fish held below a dam, or a run passing): the take's rule at the run's
    density on the village's water (meetings over `units`, a fifth of a km2 a unit; each taken at the method's chance). Returns
    (food, words)."""
    from cybertron2.engine.data import ITEMS, RESOURCES
    w = here._w
    if not on(w) or not (w.s.get("wild") or {}).get("state") or not _river_parcel(w, key):
        return 0.0, ""
    m = model(w)
    st = w.s["wild"]["state"]
    if not st.get("runs"):
        return 0.0, ""
    i = RU.net(m).area.get(f"v:{here.node}")
    rd = run_density(w, m, st)
    if i is None or not any(v[i] > 0 for v in rd.values()):
        return 0.0, ""
    import copy
    st2 = {"runs": copy.deepcopy(st["runs"])}
    rng = here.rng("wild-run-take", here.day, here.name, tech)
    ground = min(float(m.km2[i]), 0.2 * float(units))
    skill = float(((w.s["know"].get(here.name) or {}).get(tech) or {}).get("skill", 1.0))
    got = {}
    for k in sorted(rd):
        tk = (RESOURCES.get(k) or {}).get("taken") or {}
        lam = rd[k][i] * float(tk.get("detect", 0.2)) * ground * float(HUNT["meet"]) * MT.factor(mind, k) * float(x)   # the pinch (u1 §5)
        for _ in range(_poisson(rng, lam, int(HUNT["most"]))):
            if rng.random() >= chance(float(HUNT["take_k"]) * skill * (1 - float(tk.get("flee", 0.5))) * MT.factor(mind, k)):
                continue
            if not RU.take_one(m, st2, eco_day(w), k, i):
                break
            got[k] = got.get(k, 0) + 1
    if not got:
        return 0.0, ""
    food = 0.0
    for k, n in sorted(got.items()):
        for item, q in sorted((((RESOURCES.get(k) or {}).get("taken") or {}).get("goods") or {}).items()):
            here.apply("create", dst=here.hands, item=item, qty=round(float(q) * n, 4), why=tech)
            food += float(q) * n * float((ITEMS.get(item) or {}).get("food", 0.0))
        MT.raise_familiar(here, mind, k, MT.FAMILIAR["take"], tech)
    here.apply("set_wild", path=["state", "runs", "pulses"], value=st2["runs"]["pulses"])
    from cybertron2.engine import things as TH
    words = " and ".join(f"{n} {k if n == 1 else TH._plural(k)}" for k, n in sorted(got.items()))
    return food, f" From the run in the water you took {words}."
