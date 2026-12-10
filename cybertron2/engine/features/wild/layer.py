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
from cybertron2.engine.owners import goods as GO

import math


from cybertron2.engine import packs as PK
from cybertron2.engine.features.building import api as BL
from cybertron2.engine.features.wild import switches as SW
from cybertron2.engine.features.waters import api as WA
from cybertron2.engine.features.wild import ecology as WEC
from cybertron2.engine.features.wild import kinds as WK
from cybertron2.engine.features.wild import methods as MT
from cybertron2.engine.features.wild import runs as RU
from cybertron2.engine.features.wild.ecology import SEASON_T
from cybertron2.engine.features.wild.kinds import DISEASES
from cybertron2.engine.features.wild.kinds import WARY

KG_PER_FOOD = 10.0             # an engine food (365/Y real person-days, node_ecology.md) as kg of grain or forage (calibrate)
from cybertron2.engine.features.wild import herd_sickness as WHS
from cybertron2.engine.features.wild import carrion as WCA
from cybertron2.engine.features.wild import groups as WGR
from cybertron2.engine.features.wild import riverside as WRS
from cybertron2.engine.features.wild import setgear as WSG
from cybertron2.engine.features.wild import vermin as WVE
from cybertron2.engine.data import RESOURCES
from cybertron2.engine.features.wild import conditions as WCN
from cybertron2.engine.features.wild import foraging as WFO
from cybertron2.engine.features.wild import sites as WSI
from cybertron2.engine.features.wild import pests as WPE
from cybertron2.engine.features.weather import api as CL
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
            RU.advance(m, st, k0 + d, wx, wx_next, weather=WRS._runs_cued(w))
    if rivers:                                                            # the run's own nights start with no run under way: the
        RU.land_in_flight(st)                                             # up-runs in flight spawn where bound (W-111)
        st["runs"]["rain"], st["runs"]["tally"] = {}, {}
    st["day"] = -1
    st["mast"]["years"] = {}                                              # the trees' budget carries over; the run's years are its own
    w.s["wild"]["state"] = st
    WFO._seed_plants(w)                                                       # the wild plant kinds in place of `plants` (D2-200)
    WSI._seed_sites(w)                                                        # heronries, rookeries, beaver lodges (wave 5)
    WCN._seed_legends(w)                                                      # the legendary beasts, seldom (D2-195)
    for name, k in w.s["know"].items():                                   # the old hunt is the wild one's basic hunt, renamed (D2-204)
        if "hunt" in k:
            k.setdefault("hunt the wild", dict(k["hunt"]))
    MT.seed_by_land(w)                                                     # methods by upbringing and the land (D2-204 §6)
    for bid in BL.ids(w):                                                  # each household's hens, in its house's store; kept hens
        if not PK.on({"pack": "farming"}, PK.of(w)):                        # are farming's (W-69)
            break
        st = BL.store_of(w, bid)
        if BL.fitted(w, bid, "beds") and st and st in w.s["containers"]:
            GO.kept_from_the_start(w, st, "hen", float(WVE.HENS_A_HOUSE))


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
            real["crops"][i], real["stores"][i] = WVE._crop_food(w, nd), WVE._store_food(w, nd)
            for food in ("crops", "stores"):
                if real[food][i] <= 1e-9:
                    st["pulse"][food][i] = 0.0
    harvest = WVE._follow_harvest(w, m, st, real)                             # the vermin come in to full stores
    scale, pools = WFO._shared_pre(w, m, st)                                  # what the land's plants hold for the wild kinds (D2-202)
    scale["stores"] = harvest
    lent = WCA._dead_to_pool(w, m, st)                                        # the dead lying open feed the carrion eaters (brief 3 §3)
    WA.to_wild(w, m, st)                                                  # a water body's fish, as full as its stock (D2-229)
    eff = WEC.step(m, st, eco_day(w), weather(w, sorted(set(m.nodes)), w.d), draws(w, eco_day(w)), scale=scale)
    WCA._dead_from_pool(w, m, st, eff, lent)
    WCN._regime_kills(w, m, st)                                               # a great freeze (L4)
    place = m.nodes[0]
    w.apply("set_wild", place, path=["state"], value=st)
    out = {"mast": st.get("mast_now"), "crops": {}, "stores": {}}
    flock_budget = {}
    out["shared"] = WFO._shared_post(w, m, scale, pools, eff)
    WFO._plant_year(w, m, st)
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
                lost = WVE._stores(w, node, shares)
                if lost > 1e-6:
                    out[food][node] = round(lost, 4)
            elif share > 1e-6 and food == "crops":                        # a flock's part is kept for its raid (brief 4 §4.3): a
                by = (eff.get("eaten_by") or {}).get("crops") or {}            # raid takes it where the flock lands, not on top of it
                tot_k = sum(float(v[i]) for v in by.values()) or 0.0
                fl = sum(float(v[i]) for k, v in by.items() if (_near(k) or {}).get("flock")) / tot_k if tot_k > 0 else 0.0
                standing = WVE._crop_food(w, node)
                flock_budget[node] = {"qty": share * fl * standing, "standing": standing}
                lost = WVE._crops(w, node, share * (1.0 - fl))
                if lost > 1e-6:
                    out[food][node] = round(lost, 4)
            elif share > 1e-6:
                lost = (WVE._crops if food == "crops" else WVE._stores)(w, node, share)
                if lost > 1e-6:
                    out[food][node] = round(lost, 4)
    eaten = {nd: dict(v, day=w.d) for nd, v in WVE._shares(out, real, m).items()}
    if eaten or (w.s["wild"].get("eaten") or {}):
        w.apply("set_wild", place, path=["eaten"], value=eaten)
    out["loads"] = WPE._loads(w, m, st)
    out["sick"] = WHS._herds_sick(w, m, st)
    w._flock_budget = flock_budget
    out["groups"] = WGR._groups(w, m, st)
    for node, fb in sorted(flock_budget.items()):                         # what the flock did not take in a raid it grazed as before
        if fb["qty"] > 1e-6 and fb["standing"] > 1e-9:
            lost = WVE._crops(w, node, min(0.5, fb["qty"] / fb["standing"]))
            if lost > 1e-6:
                out["crops"][node] = round(out["crops"].get(node, 0.0) + lost, 4)
    w._flock_budget = {}
    out["sites"] = WSI._sites_night(w, m, st)
    out["set"] = WSG._set_night(w, m, w.s["wild"]["state"])                   # snares and traps set and left (brief 2 §4)
    runs = WRS._runs_night(w, m)                                              # the weirs, the race, the otters, the runs on (brief 5)
    if runs:
        out["runs"] = runs
    WVE._food_out_night(w)                                                    # food left out at the doors (brief 4 §4.1)
    out["store_beasts"] = WVE._store_beasts(w, m, w.s["wild"]["state"])      # a cat at a store, a barn owl in its hole (D2-206; K1)
    out["near"] = {gid: {"n": g["n"], "pos": g["pos"], "what": g.get("what"), **({"at": g["node"], "range": g["range"]} if g.get("range") else {})}
                   for gid, g in sorted((w.s["wild"].get("groups") or {}).items())}
    WVE._hens_lay(w)
    rec["wild"] = out


# ---------------------------------------------------------------------- groups near people (wild_layer.md §3.4, D2-197, D2-198)
def _near(kind):
    return (RESOURCES.get(kind) or {}).get("near_people")


# ---------------------------------------------------------------------- conditions and effects (02zq; wild_systems.md §6, §10)
LEVEL_NAMES = None


def _wx(w, node, day):
    return weather(w, [node], max(0, day))[node]


def layout_steps(w, a, b):
    from cybertron2.engine import parcel_graph as PG
    return 0 if a == b else PG.steps(w, a, b)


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


