"""Every place c2viz touches the engine, and nothing else does (c2viz/README.md, "Where the engine is touched").

The engine is changing quickly; when it does, this file (and the record builders that read World.s, extract.py and timeline.py)
is what changes, never the renderer. Each name here is one engine function, table or class used by c2viz; `check()` lists any that
the engine no longer has, and the tests run it.
"""
from __future__ import annotations

from cybertron2.engine import data as _DT, environment as _EV, farm as _FM, journal as _JN, layout as _LY, life as _LF, roads as _RD, signs as _SG
from cybertron2.engine import things as _TH, verbs as _VB
from cybertron2.engine.here import Here as _Here
from cybertron2.engine.world import World as _World

# ---------------------------------------------------------------------------------------------------- tables
ITEMS, CLEARING, BLUEPRINTS, THINGS, EVENT_EXTENT = _DT.ITEMS, _DT.CLEARING, _DT.BLUEPRINTS, _DT.THINGS, _DT.EVENT_EXTENT
SEEN = _DT.LAYOUT["seen"]
THING_KINDS = _TH.KINDS


def weight(item) -> float:
    return ITEMS.get(item, {}).get("weight", 1)


def item_seen(item) -> bool:
    return bool(ITEMS.get(item, {}).get("seen"))


def tables() -> dict:
    """The engine's tables the renderer may read (never its own copies)."""
    pick = lambda d, keys: {k: {kk: v.get(kk) for kk in keys if kk in v} for k, v in d.items()}
    return {"covers": pick(_DT.COVERS, ("words", "lots", "sight", "sound", "dig")), "crops": pick(_DT.CROPS, ("seed", "share", "hardy", "names")),
            "fittings": pick(_DT.FITTINGS, ("label", "does", "fire", "needs", "site", "spoil")),
            "blueprints": pick(_DT.BLUEPRINTS, ("label", "units", "size", "structure", "lasts")),
            "fences": pick(_DT.FENCES, ("words",)), "weather": _DT.WEATHER, "seen": SEEN, "height": _DT.LAYOUT["height"],
            "things": {k: v for k, v in THINGS.items() if not isinstance(v, dict)}, "terrain": _DT.TERRAIN,
            "landmarks": {k: {kk: vv for kk, vv in v.items() if isinstance(vv, (str, int, float, bool))} for k, v in _DT.LANDMARKS.items()},
            "event_extent": EVENT_EXTENT, **({"wild": wild_kinds()} if _WL is not None else {})}


# ---------------------------------------------------------------------------------------------------- the world at a step
def checkpoint(db, step) -> dict:
    return _JN.checkpoint(db, step)


def world(spec, state) -> _World:
    w = _World(spec)
    w.s = state
    return w


class NodeHere(_Here):
    """A view of a node with nobody looking: the engine's own reads (parcels, buildings, herds, events, stock), the world as it is.
    Those present are everyone at the node (World.present), as for anyone standing there."""

    def __init__(self, w, nid):
        self._w, self.name, self.node, self.place = w, None, nid, nid

    def people(self, me=True) -> list:
        return self._w.present(self.node)


def node_view(w, nid):
    return NodeHere(w, nid)


def load_spec(path) -> dict:
    """A world file as the engine reads it (`base:` merged)."""
    from cybertron2.engine.world import load_spec as _ls
    return _ls(path)


def fresh_world(spec) -> _World:
    """A world as its file makes it, before its first day: nobody has acted (its day's ledger blank, as run.py starts a day)."""
    from cybertron2.engine.run import blank_today
    w = _World(spec)
    w.s.setdefault("today", blank_today())
    return w


# ---------------------------------------------------------------------------------------------------- what the engine computes
parcel_signs = _SG.context                         # (here, pid): what a parcel is like, as its signs are derived
building_signs = _SG.building_context              # (here, bid)
weather, words, wet, snow_lying = _EV.weather, _EV.words, _EV.wet, _EV.snow_lying
from cybertron2.engine import climate as _CL                                # the weather scheduler (D4-109, D4-110, D4-111)
climate_on, climate_env, climate_region, climate_storms, storm_coming, frost = _CL.on, _CL.env, _CL.region, _CL.storms, _CL.storm_coming, _CL.frost


def climate_layout(w) -> dict:
    """Where the weather scheduler lays the places out (km on a plane, from their road distances): storms move on this plane."""
    st = _CL.state(w)
    return {n: [round(float(x), 2) for x in st.pos[i]] for i, n in enumerate(st.nodes)}
felled, smoky, crop_high, visibility = _EV.felled, _EV.smoky, _EV.crop_high, _EV.visibility
soil_word, herd_head = _FM.soil_word, _FM.head
showing = _LF.showing
spot_of, at_node, body_state, rotting, carcass_fresh = _TH.spot_of, _TH.at_node, _TH.body_state, _TH.rotting, _TH.carcass_fresh
road_position, challenge = _RD.position, _RD.challenge


def clearing_work(cover) -> float:
    return CLEARING.get(cover, 0)


def blueprint_units(bp) -> float:
    return BLUEPRINTS.get(bp, {}).get("units") or 1


def act_units(w, act) -> int:
    """What an act cost (verbs.cost): a verb's own units, else its technique's (a make record is one of its batch)."""
    n = _VB.verb_units(w.p, act.get("verb")) if act.get("verb") in _VB.VERB else None
    if n is not None:
        return int(n)
    tech = _DT.TECHNIQUES.get(act.get("tech") or "")
    return int(tech["units"]) if tech else 1


def route(w, name) -> list:
    """One's day as a chain of parcels by the engine's rule (layout.route, D4-62), for a run made before the engine kept it; [] when
    the engine has no such rule."""
    fn = getattr(_LY, "route", None)
    return list(fn(w, name)) if fn else []


def replay(w, prim, place, kw):
    """One journaled change applied again, through the engine's own chokepoint."""
    return w.apply(prim, place, **kw)


# ---------------------------------------------------------------------------------------------------- the generator's ground truth
# A generated world (cybertron2/landgen, D2-173 to D2-188) keeps the cells it was drawn from beside its world file. Its road rule
# is asked again to recover each road's cells, which the generator does not save (docs/engine_gaps.md).
try:
    from cybertron2.landgen import field as _LGF, roads as _LGR, vocab as _LGV
except ImportError:                                                         # an engine from before the generator
    _LGF = _LGR = _LGV = None


def land_grid(seed, size_km, km, x, y):
    ny, nx = x.shape
    return _LGF.Grid(seed, size_km, km, ny, nx, x, y)


def land_defaults() -> dict:
    return dict(_LGV.DEFAULTS) if _LGV is not None and hasattr(_LGV, "DEFAULTS") else {}


def road_fords(L):
    return _LGR.fords(L)


def road_hours(L, cov, ford):
    return _LGR.hours_grid(L, cov, ford)


def road_reach(L, H, src, limit):
    return _LGR.dijkstra(L, H, src, limit)


def road_path(prev, src, dst):
    return _LGR.path_to(prev, src, dst)


# ---------------------------------------------------------------------------------------------------- the wild layer (D2-199)
# The wild pack (37.2's wild layer, proposals/wild_layer.md): populations of wild kinds in the generator's areas, groups near people,
# their traces, watches. Optional: an engine without it (or a world without the pack) has none.
try:
    from cybertron2.engine import wild as _WL
except ImportError:                                                         # an engine before the wild layer
    _WL = None


def wild_state(w):
    """The world's wild state (`s["wild"]`) when the pack is on and it has populations, else None."""
    s = w.s.get("wild") or {}
    return s if (_WL is not None and s.get("state")) else None


def wild_ids(w) -> list:
    """The engine's own order of the land summary's areas (each population is a list in this order)."""
    return list(_WL.model(w).ids)


def wild_kinds() -> dict:
    """The wild kinds as the engine registers them (RESOURCES rows with renewal "population"): what the renderer may read of each."""
    out = {}
    for name, row in _DT.RESOURCES.items():
        p = row.get("population") if isinstance(row, dict) else None
        if row.get("renewal") == "population" and p:
            out[name] = {"mass": p.get("mass"), "cls": p.get("cls"), "hab": p.get("hab"), "count": p.get("count"), "group": p.get("group"),
                         "migrant": p.get("migrant"), "hibernate": p.get("hibernate"), "uses": p.get("uses"), "near_people": bool(row.get("near_people"))}
    return out


# ---------------------------------------------------------------------------------------------------- published runs (the site)
def import_run(src, out):
    """A published run's journal tables (DIR/journal/*.parquet, manifest.json) made into its run.db, checked against the manifest."""
    from cybertron2.engine import exchange as _EX
    return _EX.import_(src, out)


def published_folder() -> str:
    from cybertron2.engine import exchange as _EX
    return _EX.FOLDER


# ---------------------------------------------------------------------------------------------------- the water, gear and making (W-113)
# the waters (D2-229: one stock per water body), the river's year (wild.river: flow, ice, the runs), monuments and their levels (a
# weir in sections), processing lots (process.py: what hangs in a smokehouse), set gear (things.KINDS "set"), livelihoods
from cybertron2.engine import buildings as _BL, process as _PC
BUILDING_LEVELS = _BL.LEVELS                                                # 5 sound .. 0 ruined
building_level, level_word, lots = _BL.level, _BL.level_word, _PC.lots
from cybertron2.wild import water as _WW
ice, water_type = _WW.ice, _WW.water_type                                   # a water or fen parcel's ice (open, edges, over) and its type


def river_of(w) -> dict:
    """The river's year at each place (wild.river: flow, ice, the runs passed, taken and turned), as the engine keeps it."""
    return dict(((w.s.get("wild") or {}).get("river") or {}))


def default_repo() -> str:
    from cybertron2.infra import publish as _P
    return _P.default_repo()


# ---------------------------------------------------------------------------------------------------- the contract with the engine
TOUCHPOINTS = {
    "tables": ["ITEMS", "CLEARING", "BLUEPRINTS", "THINGS", "EVENT_EXTENT", "COVERS", "CROPS", "FITTINGS", "FENCES", "WEATHER", "LAYOUT", "TERRAIN",
               "LANDMARKS", "TECHNIQUES"],
    "functions": [(_SG, "context"), (_SG, "building_context"), (_EV, "weather"), (_EV, "words"), (_EV, "wet"), (_EV, "snow_lying"), (_EV, "felled"),
                  (_EV, "smoky"), (_EV, "crop_high"), (_EV, "visibility"), (_FM, "soil_word"), (_FM, "head"), (_LF, "showing"), (_TH, "spot_of"),
                  (_TH, "at_node"), (_TH, "body_state"), (_TH, "rotting"), (_TH, "carcass_fresh"), (_TH, "KINDS"), (_RD, "position"), (_RD, "challenge"),
                  (_VB, "verb_units"), (_VB, "VERB"), (_JN, "checkpoint"), (_LY, "route"),
                  (_CL, "on"), (_CL, "env"), (_CL, "region"), (_CL, "storms"), (_CL, "storm_coming"), (_CL, "frost"), (_CL, "state"),
                  (_BL, "LEVELS"), (_BL, "level"), (_BL, "level_word"), (_PC, "lots"), (_WW, "ice"), (_WW, "water_type")],
    "world": ["apply", "calendar", "cold", "units_for", "agents_acting", "present", "holders", "household_of", "homes"],
    "state": ["parcels", "buildings", "herds", "containers", "people", "nodes", "roads", "events", "acts", "log", "today"],
}


def check(state: dict | None = None) -> list:
    """What c2viz uses that the engine (or a state) no longer has: empty when all is well."""
    missing = [f"data.{t}" for t in TOUCHPOINTS["tables"] if not hasattr(_DT, t)]
    missing += [f"{m.__name__}.{f}" for m, f in TOUCHPOINTS["functions"] if not hasattr(m, f)]
    missing += [f"World.{f}" for f in TOUCHPOINTS["world"] if not hasattr(_World, f)]
    if _LGR is not None:                                                    # the generator's road rule and grid
        missing += [f"landgen.{m.__name__.rsplit('.', 1)[-1]}.{f}" for m, fs in ((_LGR, ("fords", "hours_grid", "dijkstra", "path_to")),
                                                                             (_LGF, ("Grid",)), (_LGV, ("DEFAULTS",))) for f in fs if not hasattr(m, f)]
        from cybertron2.landgen import ecology as _EC, picture as _PI                 # the generator's picture's colours
        missing += [f"landgen.{n}" for n, ok in (("ecology.ECOSYSTEMS", hasattr(_EC, "ECOSYSTEMS")), ("picture.COLOURS", hasattr(_PI, "COLOURS"))) if not ok]
    if state is not None:
        missing += [f"World.s[{k!r}]" for k in TOUCHPOINTS["state"] if k not in state and k != "today"]
    return missing


# ---------------------------------------------------------------------------------------------------- the generator's own colours
def land_colours() -> dict:
    """The generator's picture of its land (landgen/picture.py, ecology.ECOSYSTEMS): each ecosystem's and terrain's colour, so the
    map's ground is the land as its maker draws it, not c2viz's own palette."""
    from cybertron2.landgen import ecology as _EC, picture as _PI
    return {"eco": {k: list(v[2]) for k, v in _EC.ECOSYSTEMS.items()}, "terrain": {k: list(v) for k, v in _PI.COLOURS.items()},
            "shade": {"per_m": 0.08, "lo": 0.7, "hi": 1.3}, "band": {"2": 0.85, "3": 0.7}}
