"""From a world file with gaps to a complete world file (stage 1 §1, §6 to §8; D2-173, D2-177, D2-179, D2-180, D2-184, D2-186,
D2-187): the land, settlements and roads become nodes, parcels, roads, buildings, herds, claims and lines in today's format; the
people come from generate.py, unchanged; descriptions are templates from facts, or written once by a model and frozen; the checks
run; the cells are saved beside the world.

What the world file gives is pinned. Under `generate:`: seed, size_km, km, settlements, configuration, configuration_params,
features (primitives), places ({name: pins}; `food_share`/`heat_share` set a village's people against its land exactly), require
(design checks that refuse), allow (economic checks a designed hardship may fail: economy.py, review 02zl), and any default in
vocab.DEFAULTS. Everything else
in the file (calendar, lifespan, children, cast, `base:`) is kept as written and is what the generated parts sit in (stage 1 §11j).
"""
from __future__ import annotations

import copy
from dataclasses import dataclass
import hashlib
import json
import os

import numpy as np
import yaml

from cybertron2.landgen import field as F, keyed, macro as M, names as NM, physical as P, roads as R, settle as ST, vocab as V

SURNAMES = ["Reed", "Barrow", "Hale", "Cole", "Moor", "Webb", "Thorne", "Hunt", "Fenn", "Ash", "Lowe", "Bell", "Wynn", "Cotter",
            "Rook", "Hobb", "Fletcher", "Cooper", "Carter", "Dyer", "Wright", "Brook", "Hayward", "Shepherd", "Gale", "Marsh", "Holt",
            "Ward", "Pike", "Crane", "Hart", "Lamb", "Kemp", "Sayer", "Tanner", "Fowler", "Mason", "Wood", "Field", "Croft"]
FARMING = ["sow", "reap", "hoe", "weed", "milk", "select seed"]
TRADES = {"smith": ["mine", "smelt", "copper tool", "coin"],        # a smith near a seam mines it too (the dry run: none could)
          "mason": ["quarry"], "carpenter": ["medium room"], "trapper": ["hunt"], "miller": ["mill"]}
RES_R = {"plants": 0.3, "grass": 0.32, "game": 0.25}


def _conf(gen: dict) -> dict:
    conf = dict(V.DEFAULTS)
    conf.update({k: v for k, v in gen.items() if k in V.DEFAULTS or k in ("features", "configuration_params", "roads")})   # the shapes a
    return conf                                                            # file adds or changes are not defaults (were dropped)


def _base_settings(spec: dict, path: str | None) -> dict:
    """The settings the generated world sits in: the file's own keys over its `base:` (read, not copied)."""
    if spec.get("base") and path:
        from cybertron2.engine.world import load_spec, merge
        b = spec["base"]
        bp = b if os.path.exists(b) else os.path.join(os.path.dirname(path), os.path.basename(b))
        return merge(load_spec(bp), {k: v for k, v in spec.items() if k not in ("base", "generate")})
    return {k: v for k, v in spec.items() if k != "generate"}


# the land a parcel carries (02zp; agreed with 37.4, D4-112, D4-113): fixed properties under `land:`, read by renewal rules through
# renewal.context. Soil water by texture: plant-available water a metre of soil (mm) and the share of a surplus that drains a day.
AWC_MM = {V.SAND: 70.0, V.LOAM: 170.0, V.CLAY: 150.0, V.CHALK: 140.0, V.PEAT: 300.0}
DRAIN = {V.SAND: 0.5, V.LOAM: 0.25, V.CLAY: 0.08, V.CHALK: 0.4, V.PEAT: 0.05}
NUTRIENT = {V.SAND: 0.7, V.LOAM: 1.0, V.CLAY: 1.05, V.CHALK: 0.85, V.PEAT: 1.1}   # nutrients only: water is soil_water's


def _land_fields(L) -> dict:
    """Fields the parcels' land is read from: exposure (0 sheltered to 1 exposed) and position (hollow, slope, ridge)."""
    local = F.box_mean(L.h, 13)                                            # the ground within about 2 km
    rel = L.h - local
    exposure = np.clip(0.4 + rel / 80.0 + L.slope / 40.0 + np.clip(L.h - 200, 0, None) / 1000.0, 0, 1)
    position = np.where(L.wet >= 0.55, "hollow", np.where(rel > 12.0, "ridge", "slope"))
    return {"exposure": exposure, "position": position}


def _land(L, fields, p, node_rain: float, owner: dict) -> dict:
    """A parcel's fixed land, from its cells."""
    rc = tuple(np.array(p.cells).T) if p.cells else None
    if rc is None:
        return {}
    tex = L.tex[rc]
    t = int(np.bincount(tex.astype(int)).argmax())
    depth_m = float(np.mean(L.depth[rc])) * 1.2
    silt = np.where((L.f[rc] < 2) & (L.near_river[rc] >= 2), 1.15, 1.0)
    high = 1 - np.clip((L.h[rc] - 300) / 600, 0, 0.4)
    nutr = float(np.mean(np.vectorize(NUTRIENT.get)(tex) * silt * high))
    rain = float(np.mean(L.rain_mm[rc])) if getattr(L, "rain_mm", None) is not None else node_rain
    riv = int(L.river[rc].max())
    land = {"elevation": round(float(np.mean(L.h[rc])), 1), "exposure": round(float(np.mean(fields["exposure"][rc])), 2),
            "texture": V.TEXTURE.get(t, "loam"), "held_mm": round(AWC_MM.get(t, 150.0) * depth_m, 1), "drain_rate": DRAIN.get(t, 0.25),
            "depth": round(depth_m, 2), "base_fertility": round(nutr, 3),
            "position": _most_common(fields["position"][rc].tolist()),
            "rain_factor": round(rain / max(node_rain, 1.0), 3), "sea_km": round(float(min(np.mean(L.c[rc]), 99.0)), 1),
            "river": "river" if riv >= 2 else ("brook" if riv == 1 else "none")}
    if p.cover == "water":                                                 # where its water goes: the next river parcel downstream
        land["down"] = _down(L, p, owner)
    return land


def _most_common(vals: list) -> str:
    """The most common value; a tie goes to the first in sorted order (never to a set's order, which moves with the hash seed)."""
    return max(sorted(set(vals)), key=vals.count)


def _down(L, p, owner: dict) -> str:
    """Follow the flow from the parcel's most downstream cell until it reaches another parcel's water, or leaves the node."""
    cells = sorted(p.cells, key=lambda c: -float(L.acc[c]))
    i = cells[0][0] * L.g.nx + cells[0][1]
    for _ in range(4000):
        j = int(L.recv[i])
        if j < 0:
            return "out"
        r, c = divmod(j, L.g.nx)
        q = owner.get((r, c))
        if q is not None and q != p.pid:
            return q
        if q is None and (r, c) not in owner:
            pass
        i = j
    return "out"


def _state(p, seam: bool = False) -> dict:
    """A parcel's resources in the engine's form, per unit of size from the hand-made worlds (vocab.PER_UNIT, stage 1 §11b)."""
    st = {}
    from cybertron2.landgen import ecology as EC
    for k, v in V.PER_UNIT.get(p.cover, {}).items():
        if k == "plants" and p.cover == "forest":                          # forage by the wood's depth: more at the edge, less in the core
            v = v * EC.PLANTS_BY_BAND.get(p.band, 1.0)
        K = round(v * p.size, 1)
        st[k] = {"K": K, "S": K, "r": RES_R[k]}
    if p.wood_kind:
        st["wood"] = {"kind": p.wood_kind}
    g = V.GAME_PER_UNIT.get(p.wood_kind or "")
    if g:
        g = g * EC.GAME_BY_TYPE.get(p.eco, 1.0) * EC.GAME_BY_BAND.get(p.band, 1.0)   # game by the wood's type and depth
        K = round(g * p.size, 1)
        st["game"] = {"K": K, "S": K, "r": RES_R["game"]}
    if p.cover == "rock":                                                  # stone to quarry wherever there is rock (the dry run: none)
        K = float(V.QUARRY_PER_UNIT * p.size)
        st["quarry"] = {"K": K, "S": K, "r": 0.0}
    if seam and p.cover == "rock":
        st["seam"] = dict(V.SEAM)
    return st


def _words(p) -> dict:
    """A parcel's facts in words, as a model is given them to describe (no numbers; only what is there)."""
    f = p.facts
    out = {"what": _text(p, ""), "land": p.terrain, "soil": {"clay": "heavy clay", "sand": "light sand", "chalk": "thin chalk",
                                                             "loam": "loam", "peat": "black peat"}.get(p.soil, p.soil),
           "lie": {0: "low by the water", 1: "on the level", 2: "on a slope", 3: "up on the tops"}[p.height],
           "size": "small" if p.size <= 2 else ("middling" if p.size <= 6 else "large")}
    wet = f.get("wet", 0)
    if wet > 0.75:
        out["ground"] = "wet underfoot"
    elif wet < 0.3:
        out["ground"] = "dry"
    if f.get("river", 0) >= 2:
        out["water"] = "a river beside it"
    elif f.get("river", 0) == 1:
        out["water"] = "a brook running through it"
    if f.get("spring"):
        out["spring"] = "a spring rises here"
    if f.get("slope", 0) > 8:
        out["slope"] = "steep"
    if p.eco:
        from cybertron2.landgen import ecology as EC
        out["growing"] = EC.ECOSYSTEMS.get(p.eco, ("", p.eco))[1]
    if p.cover == "forest" and p.band:
        out["depth"] = {1: "the wood's edge", 2: "inside the wood", 3: "deep in the forest"}[p.band]
    return out


def _water_words(p) -> str:
    """A water parcel by what its water is: a lake still, a river by its size (37.4's lake runs read "running water, low by the
    water" for the mere)."""
    f = p.facts or {}
    if f.get("lake"):
        return "open water of the mere, still and deep"
    return {3: "a broad slow river", 2: "the river, running between banks"}.get(int(f.get("river", 0) or 0), "a brook, quick and shallow")


def _text(p, node_name: str) -> str:
    """A template description from a parcel's facts (the fallback when no model writes it, D2-179)."""
    from cybertron2.landgen import ecology as EC
    tree = EC.ECOSYSTEMS.get(p.eco, ("", ""))[1] if p.eco in EC.FORESTS else ""
    words = {"built": "houses round a trodden green", "field": "ploughland", "meadow": "hay meadow", "pasture": "grazing",
             "forest": {"old forest": (tree or "old oak and beech") + (", deep and dim" if p.band == 3 else ", old and tall"),
                        "copse": "a small copse of ash and hazel",
                        "managed wood": "coppiced, " + (tree or "hazel under oak standards")}.get(p.wood_kind or "", tree or "woodland"),
             "heath": "heather and gorse on thin sand", "moor": "wet peaty moor", "fen": "reed and sedge over standing water",
             "saltmarsh": "salt grass and creeks", "scrub": "thorn and rough grass", "rock": "bare rock and scree",
             "water": _water_words(p)}.get(p.cover, p.cover)
    soil = {"clay": "heavy clay", "sand": "light sand", "chalk": "thin chalky soil", "loam": "good loam", "peat": "black peat"}.get(p.soil, p.soil)
    where = {0: "low by the water", 1: "", 2: "on the slope", 3: "up on the tops"}[p.height] if p.cover != "water" else ""
    bits = [words] + ([f"on {soil}"] if p.cover in ("field", "meadow", "pasture") else []) + ([where] if where else [])
    return ", ".join(bits)


class Describer:
    """Descriptions written once by a model from facts and frozen (D2-179), cached by the hash of the facts; without a model,
    templates."""

    def __init__(self, model: str | None, backend: str | None, cache_path: str | None):
        self.model, self.backend, self.cache_path = model, backend, cache_path
        self.cache = {}
        if cache_path and os.path.exists(cache_path):
            with open(cache_path) as f:
                self.cache = json.load(f)
        self.calls = 0
        self.failed = 0

    def __call__(self, kind: str, facts: dict, fallback: str) -> str:
        if not self.model:
            return fallback
        key = hashlib.sha256(json.dumps([kind, facts, self.model], sort_keys=True).encode()).hexdigest()[:16]
        if key in self.cache:
            return self.cache[key]
        from cybertron2.infra import llm
        length = "one sentence of at most 25 words" if kind != "node" else "two or three short sentences"
        system = ("You write short descriptions of places for a world of medieval villages, as a local would see them: plain and "
                  "concrete. Say only what is there: never mention what is absent, never give numbers or measurements, no names of "
                  "people, no invented history, nothing the facts do not support.")
        user = f"Describe this {kind} in {length}. Facts: {json.dumps(facts, sort_keys=True)}"
        schema = {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}
        try:
            out, _, _ = llm.call(self.backend or os.environ.get("LLM_BACKEND") or "claude_code", self.model, system, user, schema)
            text = str((out or {}).get("text") or "").strip() or fallback
            self.calls += 1
        except Exception:                                                  # a failed call keeps the template; the report counts it
            text, self.failed = fallback, self.failed + 1
        self.cache[key] = text
        return text

    def save(self):
        if self.cache_path and self.model:
            with open(self.cache_path, "w") as f:
                json.dump(self.cache, f, indent=0, sort_keys=True)


def _place_facts(L, s, roads) -> dict:
    """What a settlement's name may say of it (D2-186), from the land around its site: a village is named before its land is laid
    out (its people are drawn by its name), so the name reads the country, not its parcels."""
    r, c = s.site
    g = L.g
    rad = lambda km: max(1, int(km / g.km))
    win = lambda a, km: a[max(0, r - rad(km)):r + rad(km) + 1, max(0, c - rad(km)):c + rad(km) + 1]
    tn = np.array(P.TERRAIN_NAMES, dtype=object)
    ford = any("ford" in (st.get("landmarks") or []) for rd in roads if s.key in rd[:2] for st in (rd[3].get("stretches") or {}).values())
    return {"ford": ford or bool((win(L.river, 0.5) == 1).any() or (win(L.river, 0.5) == 2).any()),
            "lake": bool(win(L.lake, 1.0).any()), "wood": bool((win(L.cover, 1.5) == "forest").mean() > 0.3),
            "valley": bool(F.box_mean(L.h, 20)[r, c] - L.h[r, c] > 15), "pasture": bool((win(L.cover, 1.5) == "pasture").mean() > 0.3),
            "sea": bool(L.c[r, c] < 2), "high": bool(L.h[r, c] > 250), "stone": bool(np.isin(win(tn[L.terrain], 2.0), ["hills", "rock"]).any()),
            "wet": bool(np.isin(win(tn[L.terrain], 1.5), ["fen", "saltmarsh"]).any()), "meadow": bool((win(L.cover, 1.0) == "meadow").any()),
            "water": bool((win(L.river, 0.5) >= 1).any()), "mill": "mill site" in (s.pin.get("has") or []),
            "hidden": s.kind == "wild"}


def generate(spec: dict, path: str | None = None, people: bool = False, describe: bool = False, out_path: str | None = None) -> tuple[dict, dict, dict]:
    """A world file with gaps in; (the complete world file, the cells as arrays, the report) out. One pass (WV-8): with people,
    they are made for the households sited before any land is laid out, and the land is sized to them (D2-161)."""
    from cybertron2.landgen import statement as SM
    SM.validate(spec)                                                      # a key or word nothing reads is refused, by name (DV-5)
    return _finish(spec, *_generate(spec, path, people, describe, out_path))


def _finish(spec: dict, world: dict, cells: dict, report: dict) -> tuple[dict, dict, dict]:
    """What a built world keeps of its making (DV-5): the statement as given, and each layer's hash as the generator left it, so a
    script's later change to the world is named in the manifest."""
    from cybertron2 import world_format as WF
    report["_statement"] = copy.deepcopy(spec)
    report["_made"] = WF.layer_hashes(world)
    return world, cells, report


def _note(report: dict, event: str, **facts) -> None:
    """One event of the creation record (DV-5; world_as_built.md §2.6): what the generator did and what it found, in order."""
    report.setdefault("_creation", []).append({"event": event, **facts})


def _generate(spec: dict, path, people: bool, describe: bool, out_path) -> tuple[dict, dict, dict]:
    """The stages, forward (DV-5; WV-8 step 4): each takes what the ones before made and adds its own layer; a stage may refuse
    (settle.Refused, or a check), never ask an earlier one to change."""
    st = resolve(spec, path, people, describe, out_path)
    reg = make_land(st)
    pl = make_places(st, reg)
    nodes, desc = make_parcels(st, reg, pl)
    hold = make_holdings(st, reg, pl, nodes)
    world = assemble(st, reg, pl, nodes, hold, desc)
    failed = check_world(st, reg, pl, world)
    if people and not failed:
        make_people(st, pl, world)
        make_livelihoods(st, pl, world)
        check_economy(st, world)
    return finish(st, reg, pl, world, failed)


@dataclass
class Setting:
    """The statement resolved: what every stage reads of it."""
    spec: dict
    path: str | None
    gen: dict
    conf: dict
    seed: int
    settings: dict
    people: bool
    describe: object
    out_path: str | None
    report: dict


@dataclass
class Region:
    """The land: the cell grid and every field of it (physical.Land)."""
    g: object
    L: object


@dataclass
class Places:
    """Sites, their land as parcels, roads and the other nodes, named."""
    settlements: list
    extra: list
    roads: list
    pic: dict
    allnodes: list
    villages: list
    namer: object
    tree: object = None            # the people made before the land (plan_people): the forward tree, or the backward build's sizes


@dataclass
class Described:
    describer: object
    model: object


@dataclass
class Holdings:
    buildings: dict
    herds: dict
    lines: dict


def resolve(spec: dict, path, people: bool, describe, out_path) -> Setting:
    """Stage 0: the statement's settings over the defaults, the seed, the base it sits in; the report begun."""
    gen = dict(spec.get("generate") or {})
    conf = _conf(gen)
    seed = int(gen.get("seed", spec.get("seed", 1)))
    settings = _base_settings(spec, path)
    report = {"seed": seed, "pins": {}, "targets": {}, "checks": {}, "generated": [], "deviations": [
        "cells on a jittered square grid, not Poisson-disc points with Delaunay neighbours (scipy not installed)",
        "cells saved as .npz, not parquet (pyarrow not installed)",
        "people: generate.py once for the region as it stands (no kin between villages yet: 37.4's, later)"]}
    return Setting(spec, path, gen, conf, seed, settings, people, describe, out_path, report)


def make_land(st: Setting) -> Region:
    """Stage 1: the land, from the configuration's shapes and the shapes the pins' words call for."""
    gen, conf, seed, report = st.gen, st.conf, st.seed, st.report
    g = F.grid(seed, conf["size_km"], conf["km"])
    prims = M.primitives(conf)
    kinds = {p_["kind"] for p_ in prims}
    pins = [dict(v or {}) for v in (gen.get("places") or {}).values()]
    if any(p_.get("on") == "sea" or "by the sea" in (p_.get("is") or []) for p_ in pins) and not kinds & {"sea", "coast"}:
        prims.append({"kind": "coast", "name": "coast", "side": gen.get("coast_side", "west"), "at": 0.12})   # words that place a shape
    if any(p_.get("terrain") in ("hills", "upland pasture") or "in the hills" in (p_.get("is") or []) for p_ in pins) \
            and not kinds & {"ridge", "massif", "plateau", "ring"}:
        prims.append({"kind": "massif", "name": "hills", "at": [0.72, 0.62], "r": 0.22, "height": 340})
    if any("on an island" in (p_.get("is") or []) for p_ in pins) and "sea" not in kinds:
        prims = [{"kind": "sea", "name": "sea"}, {"kind": "landmass", "name": "island", "at": [0.5, 0.5], "r": 0.36}] + prims
    _note(report, "statement read", seed=seed, configuration=conf.get("configuration"), size_km=conf["size_km"], km=conf["km"],
          pinned=sorted(str(k) for k in (gen.get("places") or {})), shapes=[p_["kind"] for p_ in prims])
    from cybertron2.landgen import lakes as LK
    stated_places = gen.get("places") or {}
    for p_ in prims:                                                       # a stated lake near a place lies near where the place is
        if LK.is_stated(p_) and p_.get("near") and p_.get("at_km") is None:   # stated to be; near a place with no position, anywhere
            near = p_["near"]                                              # (the place is then sited on it: `on: lake`)
            if near in stated_places:
                pin = stated_places[near] or {}
                if pin.get("at") is not None:                              # the lake and the place are one choice: the lake may lie
                    p_["at_km"] = pin["at"]                                # anywhere the place may, and the place is then sited on
                    if p_.get("within_km") is None:                        # its shore (settle.lakes)
                        p_["within_km"] = max(1.0, float(pin.get("within", 4.0)) - 1.0)
            else:
                p_["at_km"] = near                                         # an anchor's name
    L = P.build(conf, g, prims)
    for m in L.stated_lakes:
        _note(report, "lake made", **{k: v for k, v in m.items() if k != "cells"})
    _note(report, "land made", cells=int(g.x.size), lakes=int(F.components(L.lake)[1]), rivers_laid=len(getattr(L, "rivers", None) or []),
          sea_share=round(float(L.sea.mean()), 3))
    return Region(g, L)


def make_places(st: Setting, reg: Region) -> Places:
    """Stage 2: sites (pinned first) and their households; the villages named and their households given surnames; the people
    made for them (plan_people); then each settlement's land, sized to its people, as parcels; roads and the nodes beyond,
    named (D2-186)."""
    gen, conf, seed, settings, report, L = st.gen, st.conf, st.seed, st.settings, st.report, reg.L
    places = {k: dict(v or {}) for k, v in (gen.get("places") or {}).items()}
    settlements = ST.sites(L, conf, places)
    villages = [s for s in settlements if s.kind != "vacant"]                # vacant places: land, no households (pin `vacant`)
    namer = NM.Namer(seed)                                                  # names (D2-186): pinned places keep the name given
    for k in places:
        namer.used.add(k)
    for s in settlements:
        s.name = s.key if s.key in places else namer.place(s.key, _place_facts(L, s, []))
    surnames = list(SURNAMES)                                               # a household's surname is its line (D2-184)
    keyed.rng(seed, "lines").shuffle(surnames)
    for s in villages:
        s.lines = [surnames.pop(0) for _ in range(s.households)]
    tree = plan_people(st, villages) if st.people else None
    ST.lay_out(L, conf, settings, settlements)
    extra, roads, pic = R.build(L, conf, settlements)
    _note(report, "settled", places=[[s_.key, s_.kind, len(s_.parcels), s_.people] for s_ in settlements], wanted=int(conf["settlements"]),
          other_nodes=[[x.key, x.kind] for x in extra], roads=len(roads))
    for s in extra:
        s.name = namer.place(s.key, _place_facts(L, s, roads))
    return Places(settlements, extra, roads, pic, settlements + extra, villages, namer, tree)


def _people_frame(st: Setting, n: int) -> tuple[dict, dict]:
    """The bounds the people are drawn in and the history's settings: the statement's over the generated world's defaults."""
    spec, gen = st.spec, st.gen
    bounds = spec.get("bounds") or {"acting": [2 * n, 5 * n], "children_max": 3 * n, "youths_min": 0, "per_min": 1, "per_spread": 5,
                                     **(gen.get("bounds") or {})}         # a world may narrow them (Zach, 10 Nov: most start working adults)
    sim = spec.get("sim") or {"start": -36, "fertility": 0.24, "leave": 0.5, **(gen.get("sim") or {})}   # as the generated wide world
    return bounds, sim


def plan_people(st: Setting, villages: list):
    """Stage 2b: the people, made for the households before any land is laid out (WV-8: one pass; D2-161). They depend on the
    lines, their places' names and the seed, never the land: forward, the tree simulated and fitted (engine/generate.py);
    backward, the present households drawn (peoplegen). Each village's `people` is then the number living, and its land is sized
    to them. The world is written from the tree once it stands (make_people)."""
    from cybertron2.engine import generate as GEN
    lines = {line: {"place": s.name, "acting": [1, 4], "min_adults": 1} for s in villages for line in s.lines}
    bounds, sim = _people_frame(st, len(lines))
    base = _merged_for_people({"lines": lines, "bounds": bounds, "sim": sim}, st.settings)
    pop = base.get("population") or {}
    if pop.get("build") == "backward":
        from cybertron2.peoplegen import world as PW
        hh = PW.present(base, st.seed, {line: s.name for s in villages for line in s.lines}, pop)
        count = {h["id"]: len(h["members"]) for h in hh}
        tree = {"build": "backward", "count": count}
    else:
        T, hist, k = GEN.tree_forward(base, st.seed)
        count = {line: sum(1 for n in T.p if T.alive(n) and T.p[n]["line"] == line) for line in lines}
        tree = {"build": "forward", "T": T, "hist": hist, "try": k, "count": count}
    for s in villages:
        s.people = sum(count.get(line, 0) for line in s.lines)
    _note(st.report, "people planned", build=tree["build"], people={s.name: s.people for s in villages})
    return tree


def make_parcels(st: Setting, reg: Region, pl: Places) -> tuple[dict, Described]:
    """Stage 3: each node and its parcels in the world's format, with their fixed land and descriptions."""
    settings, describe, out_path, L, allnodes, namer = st.settings, st.describe, st.out_path, reg.L, pl.allnodes, pl.namer
    model = None
    if describe:
        cast = settings.get("cast") or {}
        model = describe if isinstance(describe, str) else ((settings.get("describe") or {}).get("model") or cast.get("middle"))
    out_dir = os.path.dirname(out_path) if out_path else None
    describer = Describer(model, (settings.get("describe") or {}).get("backend"),
                          os.path.join(out_dir, os.path.basename(out_path).split(".")[0] + ".descriptions.json") if out_path else None)
    nodes = {}
    river_name = {s.key: namer.river(s.key) for s in allnodes if any(p.cover == "water" for p in s.parcels)}
    fields = _land_fields(L)
    for s in allnodes:
        pars = {}
        owner = {tuple(c): q.pid for q in s.parcels if q.cover == "water" for c in q.cells}   # the node's water cells
        node_cells = [tuple(c) for q in s.parcels for c in q.cells]
        nrc = tuple(np.array(node_cells).T) if node_cells else None
        node_rain = float(np.mean(L.rain_mm[nrc])) if nrc is not None and getattr(L, "rain_mm", None) is not None else 900.0
        for p in s.parcels:
            p.name = namer.parcel(s.name, p, river_name.get(s.key))
            facts = _words(p)
            entry = {"name": p.name, "cover": p.cover, "size": int(p.size), "side": p.side, "height": int(p.height),
                     "text": describer("parcel", facts, _text(p, s.name)), "adj": list(p.adj)}
            if p.cover == "field":
                lo_hi = V.WORDS["soil"].get(s.pin.get("soil", ""))           # `soil: rich | poor` sets the fields' fertility in range
                entry["fertility"] = float(min(max(p.fertility, lo_hi[0]), lo_hi[1]) if lo_hi else p.fertility)
            st = _state(p, seam=bool(s.facts.get("seam")) or (p.use == "mine" and bool(p.facts.get("seam"))))
            if st:
                entry["state"] = st
            entry["terrain"], entry["soil"] = p.terrain, p.soil              # data for stage 2; the engine ignores them now
            if p.eco:
                entry["ecosystem"] = p.eco                                     # temperate_landscapes.md: data; its stocks already differ
            if p.cover == "forest" and p.band:
                entry["depth"] = {1: "edge", 2: "interior", 3: "core"}[p.band]
            land = _land(L, fields, p, node_rain, owner)
            lo_hi = V.WORDS["soil"].get(s.pin.get("soil", ""))               # `soil: rich | poor`: the land's own fertility in range
            if land and lo_hi and "base_fertility" in land:
                land["base_fertility"] = round(min(max(float(land["base_fertility"]), lo_hi[0]), lo_hi[1]), 3)
            if land:
                entry["land"] = land                                       # fixed land (02zp; D4-112, D4-113)
            pars[p.pid] = entry
        if "brine spring" in (s.pin.get("has") or []):                    # a brine spring (D2-56; brief 5 §4b), pinned: on the place's
            open_ = sorted((p for p in s.parcels if p.cover in ("meadow", "pasture", "scrub", "heath", "fen")),   # lowest open ground,
                           key=lambda p: (p.height, p.pid))                # where springs rise; a stock the engine reads once it knows brine
            if not open_:
                raise ST.Refused(f"{s.name}: a brine spring needs open ground (meadow, pasture or waste) on its land")
            e = pars[open_[0].pid]
            e.setdefault("state", {})["brine"] = dict(V.BRINE)
            e["text"] = (str(e["text"]).rstrip(" .") + ". " + V.BRINE_TEXT).strip()
            e["spring"] = "brine"
        kind_words = {"village": f"a village of {s.households} households", "stop": "a stopping place on the road",
                      "vacant": "land no one lives on or holds",
                      "wild": {"forest": "old forest, far from any village", "hills": "broken hill country, stony"}.get(s.facts.get("wild"), "wild country")}
        terr = max((p.terrain for p in s.parcels), key=[p.terrain for p in s.parcels].count) if s.parcels else ""
        where = {"river floodplain": "on the river flats", "river terrace": "on a terrace above the river", "clay vale": "in a clay vale",
                 "lowland loam": "in rolling lowland", "sandy ground": "on the sand country's edge", "chalk down": "under the downs",
                 "hills": "in the hills", "upland pasture": "up on the tops",
                 "moor": "on the moor", "fen": "in the fens", "coast": "by the sea", "saltmarsh": "by the salt marshes"}.get(terr, "")
        node = {"name": s.name, "text": describer("node", {"kind": s.kind, "terrain": terr, "households": s.households},
                                                  " ".join(x for x in (kind_words.get(s.kind, s.kind), where) if x)), "parcels": pars}
        if s.kind == "wild":
            node["unexplored"] = True                                       # D2-187: wild nodes off the roads start unexplored (D4-47)
        r0, c0 = s.site                                                    # for the climate (D4-109): where the node is, how high,
        node["xy"] = [round(float(L.g.x[r0, c0]), 2), round(float(L.g.y[r0, c0]), 2)]   # and its normal rain
        node["elevation"] = round(float(np.mean(L.h[nrc])) if nrc is not None else float(L.h[r0, c0]), 1)
        node["rain_mm"] = round(node_rain, 0)
        nodes[s.key] = node
    return nodes, Described(describer, model)


def make_holdings(st: Setting, reg: Region, pl: Places, nodes: dict) -> Holdings:
    """Stage 4: households, houses, herds and lines (D2-184); farming under way; each village's targets in the report."""
    seed, report, roads, extra, villages = st.seed, st.report, pl.roads, pl.extra, pl.villages
    # households, houses, herds, claims, lines (D2-184)
    buildings, herds, lines = {}, {}, {}
    near_seam, near_forest = {}, {}
    for rd in roads:
        a, b = rd[0], rd[1]
        for x, y in ((a, b), (b, a)):
            if any(w.key == y and w.facts.get("seam") for w in extra):
                near_seam[x] = True
            if any(w.key == y and w.facts.get("wild") == "forest" for w in extra):
                near_forest[x] = True
    for s in villages:
        built = next((p for p in s.parcels if p.cover == "built"), s.parcels[0])
        fields = [p for p in s.parcels if p.cover == "field"]
        pastures = sorted((p for p in s.parcels if p.cover == "pasture"), key=lambda p: -p.size)
        heavy = any(p.soil == "clay" for p in fields)
        trades = []
        if near_seam.get(s.key) or any(p.use == "mine" and p.facts.get("seam") for p in s.parcels):
            trades.append("smith")
        if any(p.cover in ("rock",) or p.terrain in ("hills", "chalk down") for p in s.parcels) or near_seam.get(s.key):
            trades.append("mason")                                         # stone on its land, or in the hill country a day off
        if any(p.wood_kind == "managed wood" for p in s.parcels):
            trades.append("carpenter")
        if "mill site" in (s.pin.get("has") or []):
            trades.append("miller")
        if near_forest.get(s.key):
            trades.append("trapper")
        by_hh = {i: [t for j, t in enumerate(trades) if j % max(1, s.households) == i] for i in range(s.households)}   # every trade
        hh_lines = s.lines                                                 # held by some household, two to one if need be
        for i, line in enumerate(hh_lines):
            crafts = list(FARMING) + (["plough"] if heavy or i == 0 else [])
            for trade in by_hh.get(i, []):
                crafts += [c for c in TRADES[trade] if c not in crafts]
            trade = "smith" if "smith" in by_hh.get(i, []) else (by_hh.get(i) or [None])[0]
            lines[line] = {"place": s.name, "acting": [1, 4], "min_adults": 1, "crafts": crafts, "tools": {"crude tool": 1},
                           "holdings": {"coin": 2}}
            buildings[f"{line.lower()}_house"] = {"name": f"{line} House", "parcel": built.pid, "household": line, "structure": "wattle",
                                                  "size": 6, "fittings": {"beds": 6, "hearth": 1, "bins": 1},
                                                  "stock": {"grain": 30, "beans": 6, "timber": 8, "firewood": 30}}
            if trade == "smith":
                buildings[f"{line.lower()}_forge"] = {"name": f"{line}'s Forge", "parcel": built.pid, "household": line, "structure": "timber",
                                                      "size": 4, "fittings": {"hearth": 1, "anvil": 1}, "stock": {"charcoal": 4}}
            if trade == "miller":
                buildings[f"{s.key}_mill"] = {"name": f"{s.name} Mill", "parcel": built.pid, "household": line, "structure": "stone",
                                              "size": 4, "fittings": {"millstones": 1, "water wheel": 1, "bins": 1}, "stock": {}}
        if pastures:
            first = hh_lines[0]
            herds[f"{first.lower()}_cattle"] = {"name": f"the {first} cattle", "kind": "cattle", "parcel": pastures[0].pid,
                                                "cows": 2, "oxen": 2, "bulls": 1, "young": 1, "in_milk": 1, "holder": first}
            buildings[f"{first.lower()}_byre"] = {"name": f"the {first} Byre", "parcel": built.pid, "household": first, "structure": "wattle",
                                                  "size": 4, "fittings": {"bins": 1},
                                                  "stock": {"hay": 20, "straw": 10, "dung": 10, "wooden plough": 1, "harness": 2}}
            for line in hh_lines[1:]:
                herds[f"{line.lower()}_cattle"] = {"name": f"the {line} cows", "kind": "cattle", "parcel": pastures[-1].pid, "cows": 2,
                                                   "young": 1, "in_milk": 1, "holder": line}
        for i, p in enumerate(sorted(fields + [p for p in s.parcels if p.cover == "meadow"], key=lambda p: p.pid)):
            nodes[s.key]["parcels"][p.pid]["holder"] = hh_lines[i % len(hh_lines)]
        for i, p in enumerate(fields):                                      # farming under way (D2-13): the first field in crop
            if i == 0:
                nodes[s.key]["parcels"][p.pid].setdefault("state", {})["crop"] = {"kind": "barley", "left": 48 * p.size, "ripe_day": 5}
            else:
                nodes[s.key]["parcels"][p.pid].setdefault("state", {})["last_crop"] = "fallow" if i % 2 else "legumes"
        report["targets"][s.name] = {"households": s.households, "people": s.people, **{k: round(v, 2) for k, v in s.targets.items()},
                                     **s.facts}
    return Holdings(buildings, herds, lines)


def assemble(st: Setting, reg: Region, pl: Places, nodes: dict, hold: Holdings, desc: Described) -> dict:
    """Stage 5: the world in the engine's format, with the wild layer's land summary and the bounds the people are drawn in."""
    spec, gen, conf, seed, report, L = st.spec, st.gen, st.conf, st.seed, st.report, reg.L
    roads, allnodes, buildings, herds, lines = pl.roads, pl.allnodes, hold.buildings, hold.herds, hold.lines
    describer, model = desc.describer, desc.model
    world = {k: v for k, v in spec.items() if k != "generate"}
    world["generated"] = {"by": "cybertron2.landgen", "seed": seed, "configuration": conf.get("configuration")}
    world["nodes"] = nodes
    world["roads"] = roads
    world["buildings"] = buildings
    world["herds"] = herds
    from cybertron2.wild import areas as WA                                 # the land summary for the wild layer (wild_layer.md
    world["wild"] = {"land": WA.build(L, allnodes, float(conf["km"]))}       # §3.1, D2-199); read only by a world with the wild pack
    for body, wb in world["wild"]["land"]["waters"].items():               # each water parcel names its water body (D2-229)
        for pid in wb["parcels"]:
            for nd in nodes.values():
                if pid in (nd.get("parcels") or {}):
                    nd["parcels"][pid].setdefault("land", {})["water_body"] = body
    world.setdefault("claims", [])
    world["lines"] = lines
    world["bounds"], world["sim"] = _people_frame(st, len(lines))
    describer.save()
    report["descriptions"] = {"model": model, "written": describer.calls, "failed": describer.failed}
    return world


def check_world(st: Setting, reg: Region, pl: Places, world: dict) -> list:
    """Stage 6: the checks (D2-180); the ones that refuse, by name."""
    gen, conf, settings, report, g, L = st.gen, st.conf, st.settings, st.report, reg.g, reg.L
    settlements, extra, roads, allnodes = pl.settlements, pl.extra, pl.roads, pl.allnodes
    report["checks"] = checks(L, conf, gen, settlements, extra, roads, world, settings)
    report["nodes"] = {s.key: {"name": s.name, "kind": s.kind, "site_km": [round(float(g.x[s.site]), 2), round(float(g.y[s.site]), 2)],
                               "parcels": len(s.parcels)} for s in allnodes}
    report["anchors"] = {k: [round(v[0], 2), round(v[1], 2)] for k, v in L.anchors.items()}
    failed = [k for k, v in report["checks"].items() if v["kind"] == "physics" and not v["ok"]]
    required = (set(gen.get("require") or []) | {"capacity"}) - set(gen.get("warn_only") or [])   # a world may
                                                                           # make a default check a warning (its own check stands in)
    failed += [k for k, v in report["checks"].items() if v["kind"] == "design" and not v["ok"] and k in required]
    report["refused"] = failed
    _note(report, "checks", **{k: {"kind": v["kind"], "ok": bool(v["ok"])} for k, v in report["checks"].items()})
    if failed:
        _note(report, "refused", checks=failed)
    return failed


def make_people(st: Setting, pl: Places, world: dict) -> None:
    """Stage 7: the people (engine/generate.py), the ways they know, houses sized to them, and the economic checks on the world
    as it will run (review 02zl)."""
    gen, seed, settings, report, villages, tree = st.gen, st.seed, st.settings, st.report, pl.villages, pl.tree
    from cybertron2.engine import generate as GEN
    base = _merged_for_people(world, settings)
    if tree["build"] == "backward":
        from cybertron2.peoplegen import world as PW
        built = PW.build(base, seed)
    else:
        built = GEN.spec_from_tree(base, seed, tree["T"], tree["hist"], {"seed": seed, "try": tree["try"]})
    made = {}
    for a in built.get("agents", {}).values():
        made[a.get("household")] = made.get(a.get("household"), 0) + 1
    if made != {k: v for k, v in tree["count"].items() if v}:              # the land was sized to these people: a difference is a fault
        raise RuntimeError(f"the people written differ from the people the land was sized to: {made} against {tree['count']}")
    for k in ("agents", "tree", "history", "generated"):
        if k in built:
            world[k] = built[k] if k != "generated" else {**world["generated"], "people": built[k]}
    world.pop("lines", None)
    world.pop("bounds", None)
    world.pop("sim", None)
    members = {}
    for a in world.get("agents", {}).values():
        members[a.get("household")] = members.get(a.get("household"), 0) + 1
    _seed_ways(world, villages, seed)
    for b in world["buildings"].values():                              # a house holds its household: a bed each and one spare
        n = members.get(b.get("household"), 0)                         # (D4-86), and stores for a week or so (D2-13)
        if (b.get("fittings") or {}).get("beds") and n:
            b["size"] = b["fittings"]["beds"] = max(4, n + 1)
            b["stock"] = {"grain": 8 * n, "beans": 2 * n, "timber": 8, "firewood": 6 * n}
    _note(report, "people made", people=len(world.get("agents") or {}), households=len(members))


def make_livelihoods(st: Setting, pl: Places, world: dict) -> None:
    """Stage 7b: each household's living drawn from its village's land and the places' needs, the fill, and the run gate inside
    the stage (landgen/living.py; WV-8 A3). The gate's verdict is a design check, `run gate`."""
    from cybertron2.landgen import living as LIV
    mills = {s.key for s in pl.villages if "mill site" in (s.pin.get("has") or [])}
    filled, rep = LIV.make(world, st.settings, st.seed, mills)
    world.clear()
    world.update(filled)
    st.report["living"] = rep
    g = rep["gate"]
    st.report["checks"]["run gate"] = {"kind": "design", "ok": g["verdict"] == "pass", "detail": {"refuse": g["refuse"], "warn": g["warn"],
                                                                                              "text": g["refuse_text"]}}
    _note(st.report, "livelihoods drawn", drew={k: v for k, v in rep["drew"].items()}, rounds=len(rep["rounds"]),
          gaps=len(rep["gaps"]), gate=g["verdict"], refuse=g["refuse"])


def check_economy(st: Setting, world: dict) -> None:
    """Stage 7c: the economic checks, on the world as it will run (review 02zl): a refuse-level failure refuses the world unless the
    file allows it as a designed hardship (`allow: [carrying burden]`); the rest are warnings in the report."""
    gen, report = st.gen, st.report
    from cybertron2.landgen import economy as EC
    allowed = set(gen.get("allow") or [])
    for k, v in EC.check(world).items():
        report["checks"][f"economy: {k}"] = {"kind": "economy", "level": v["level"], "ok": v["ok"], "detail": v["detail"]}
        if not v["ok"] and v["level"] == "refuse" and k not in allowed:
            report["refused"].append(f"economy: {k}")
    _note(report, "economy checked", economy={k: bool(v["ok"]) for k, v in report["checks"].items() if k.startswith("economy: ")},
          refused=[k for k in report["refused"] if k.startswith("economy: ")])


def finish(st: Setting, reg: Region, pl: Places, world: dict, failed: list) -> tuple[dict, dict, dict]:
    """Stage 8: the predators' check, the cells as arrays, the picture's inputs."""
    settings, report, g, L, allnodes, pic = st.settings, st.report, reg.g, reg.L, pl.allnodes, pl.pic
    if not failed and "wild" in (({**settings, **world}).get("packs") or []):
        report["checks"]["predators within range"] = _predators(world, settings)
    cells = {"x": g.x, "y": g.y, "h": L.h, "sea": L.sea, "lake": L.lake, "slope": L.slope, "temp": L.temp, "moist": L.moist,
             "acc": L.acc, "river": L.river, "spring": L.spring, "wet": L.wet, "tex": L.tex, "fert": L.fert, "f": L.f, "c": L.c,
             "terrain": L.terrain, "terrain_names": np.array(P.TERRAIN_NAMES), "cover": L.cover.astype(str),
             "eco": L.eco.astype(str), "band": L.band, "system": L.system.astype(str),
             "place": _place_grid(g, allnodes)}
    report["_picture"] = {"cover_of": {rc: p.cover for s in allnodes for p in s.parcels for rc in p.cells},
                          "sites": [s.site for s in allnodes], "road_cells": pic["road_cells"]}
    report["_land"] = L
    return world, cells, report


def _predators(world: dict, settings: dict) -> dict:
    """The predators within range of each village (brief 4c §7.3): a check, never a refusal. On the world as it will run, after the
    ecology's history: each kind that comes near people, its grown heads within its range (or reach) of the village against its
    least group."""
    import contextlib
    import io
    from cybertron2.engine import wild as WL
    from cybertron2.engine.world import World
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            w = World({**settings, **copy.deepcopy(world), "days": int(settings.get("days", 24))})
        rows = WL.within_range(w)
    except Exception as e:                                                 # noqa: BLE001 (reported, not raised)
        return {"kind": "wild", "ok": True, "detail": f"not checked: {e}"}
    said = {v: ", ".join(f"{k} {x['heads']:g} (a group needs {x['least']})" for k, x in sorted(row.items(), key=lambda kv: -kv[1]["heads"])
                         if x["heads"] >= 0.05) or "none" for v, row in rows.items()}
    return {"kind": "wild", "ok": True, "detail": {"said": said, "by village": rows}}


def _seed_ways(world: dict, settlements: list, seed: int) -> None:
    """Each hidden way known at the start to one or two grown people of the village at its end, those whose crafts would take them
    there first (a hunter, a woodcutter), by keyed draws (D2-187)."""
    keys = {s.key for s in settlements}
    by_node = {}
    for name, a in world.get("agents", {}).items():
        if a.get("stage") in ("adult", "elder", "youth"):
            house = next((b for b in world["buildings"].values() if b.get("household") == a.get("household")), None)
            node = next((k for k, n in world["nodes"].items() if house and house["parcel"] in n["parcels"]), None)
            if node:
                by_node.setdefault(node, []).append(name)
    for rd in world["roads"]:
        for node, end in rd[3]["ends"].items():
            if not end.get("hidden") or node not in keys or not by_node.get(node):
                continue
            rg = keyed.rng(seed, "ways", rd[0], rd[1], node)
            folk = sorted(by_node[node], key=lambda n: (-int("hunt" in (world["agents"][n].get("knows") or {})), rg.random()))
            for name in folk[: rg.choice([1, 2])]:
                world["agents"][name].setdefault("ways", []).append({"road": [rd[0], rd[1]], "end": node})
    # a wild place is known from the start to the households whose trade uses it (D2-187): the miners the hill where the ore is,
    # the trappers the forest; everyone else finds it as an unexplored way (D4-47)
    def crafts_for(n):                                                     # the trades a wild place serves
        out = set()
        for p in n["parcels"].values():
            if p.get("cover") == "rock":
                out.add("quarry")
                if (p.get("state") or {}).get("seam"):
                    out.add("mine")
            if p.get("cover") == "forest":
                out.add("hunt")
        return out

    for rd in world["roads"]:
        for wild, home in ((rd[0], rd[1]), (rd[1], rd[0])):
            n = world["nodes"].get(wild)
            if not n or not n.get("unexplored") or home not in keys:
                continue
            need = crafts_for(n)
            houses = {world["agents"][x].get("household") for x in by_node.get(home, [])
                      if need & set(world["agents"][x].get("knows") or {})}
            knowers = [x for x in by_node.get(home, []) if world["agents"][x].get("household") in houses]
            if not knowers:                                                 # no such trade: one or two who range furthest
                rg = keyed.rng(seed, "wild-knowers", wild, home)
                knowers = sorted(by_node.get(home, []), key=lambda x: rg.random())[: rg.choice([1, 2])]
            for x in knowers:
                pl = world["agents"][x].setdefault("places", [])
                if wild not in pl:
                    pl.append(wild)


def _merged_for_people(world: dict, settings: dict) -> dict:
    """What generate.build reads: the world's nodes and houses with the base's settings (lifespan, calendar, cast)."""
    m = copy.deepcopy(settings)
    m.update(copy.deepcopy(world))
    return m


def _place_grid(g, allnodes) -> np.ndarray:
    out = np.full(g.shape, "", dtype=object)
    for s in allnodes:
        for p in s.parcels:
            for rc in p.cells:
                out[rc] = p.pid
    return out.astype(str)


def checks(L, conf, gen, settlements, extra, roads, world, settings) -> dict:
    """The checks in two kinds (D2-180; stage 1 §7, §11i). Physics fail: the world is refused. Design: a warning unless the world
    file requires it (`require:`); capacity is required by default. The access gates are checked at a run's start (run.start_gate)."""
    out = {}
    # physics: every river runs downhill (each cell's receiver no higher on the filled surface), every laid river is a river
    Zf = L.h.ravel()
    riv = np.flatnonzero((L.river.ravel() >= 1))
    up = [i for i in riv if L.recv[i] >= 0 and Zf[L.recv[i]] > Zf[i] + 25.0]   # filled flats may rise a little; a climb is a fault
    out["rivers run downhill"] = {"kind": "physics", "ok": len(up) == 0, "detail": f"{len(up)} river cells drain uphill"}
    laid_ok = True
    laid = getattr(L, "laid", None)
    if L.rivers and laid is not None and laid.any():                      # along the channel as carved, in the shapes' bent space
        near = F.box_mean((L.river >= 1).astype(float), 3) > 0             # (the straight line drawn in the file can lie a km off it)
        wet_ok = near | L.lake | L.sea
        laid_ok = bool(wet_ok[laid].mean() >= 0.7)
    out["laid rivers run where laid"] = {"kind": "physics", "ok": bool(laid_ok), "detail": f"{len(L.rivers)} laid"}
    # design
    want = int(conf["settlements"])
    out["settlements placed"] = {"kind": "design", "ok": len(settlements) >= want,
                                 "detail": f"{len(settlements)} of {want} at {conf['spacing_km']} km apart"}
    caps = {}
    try:
        from cybertron2.engine import capacity as CAP
        from cybertron2.engine.world import World
        w = World({**settings, **{k: v for k, v in world.items() if k not in ("lines", "bounds", "sim")}, "agents": {},
                   "days": int(settings.get("days", 24))})
        for s in settlements:
            if s.kind == "vacant":                                         # held by no one: no people to feed
                continue
            cap = CAP.node(w, s.key)
            caps[s.name] = round(s.people / max(1e-9, min(cap["food_people"], cap["heat_people"])), 2)
    except Exception as e:                                                 # noqa: BLE001 (reported, not raised)
        caps = {"error": f"{type(e).__name__}: {e}"}
    want = {s.name: max(s.targets.values()) for s in settlements}        # the scarcest flow's target (D2-161, or the pin's)
    small = {s.name for s in settlements if s.people <= 10}                # one or two households: a plot or a wood unit rounds their land
                                                                           # up by a tenth or more (the lower bound only: too much land)
    cap_ok = "error" not in caps and all((want[k] - max(0.15, 0.1 * want[k]) <= v or k in small)     # within a plot or so: a tenth of a
                                         and v <= want[k] + max(0.05, 0.1 * want[k]) for k, v in caps.items())   # high target; a little
                                                                                                            # more slack below
    out["capacity"] = {"kind": "design", "ok": bool(cap_ok), "detail": caps}
    lacks = {}
    for s in [s_ for s_ in settlements if s_.kind != "vacant"]:
        has_stone = any(p.cover == "rock" for p in s.parcels)
        has_metal = any(p.use == "mine" and p.facts.get("seam") for p in s.parcels)
        lacks[s.name] = [x for x, ok in (("stone", has_stone), ("metal", has_metal)) if not ok]
    metal = any(w.facts.get("seam") for w in extra) or any(p.use == "mine" and p.facts.get("seam") for s in settlements for p in s.parcels)
    out["dependence"] = {"kind": "design", "ok": all(lacks.values()) and metal, "detail": lacks}
    keys = [s.key for s in settlements]
    adj = {}
    for rd in roads:
        adj.setdefault(rd[0], set()).add(rd[1])
        adj.setdefault(rd[1], set()).add(rd[0])
    seen, todo = ({keys[0]}, [keys[0]]) if keys else (set(), [])
    while todo:
        for y in adj.get(todo.pop(), ()):
            if y not in seen:
                seen.add(y)
                todo.append(y)
    out["reachable by land"] = {"kind": "design", "ok": all(k in seen for k in keys), "detail": sorted(set(keys) - seen)}
    choke = [f"{rd[0]}-{rd[1]}: {lm}" for rd in roads for st in (rd[3].get("stretches") or {}).values() for lm in st["landmarks"]
             if lm in ("ford", "pass", "narrows")]
    out["chokepoint"] = {"kind": "design", "ok": bool(choke), "detail": choke}
    days = [rd[2] for rd in roads if not any((e or {}).get("hidden") for e in rd[3]["ends"].values())]
    out["roads about a day"] = {"kind": "design", "ok": bool(days) and max(days) <= 2 and sum(d == 2 for d in days) <= len(days) / 5,
                                "detail": {d: days.count(d) for d in sorted(set(days))}}
    plo, phi = conf["parcels"]
    counts = {s.name: len(s.parcels) for s in settlements}
    out["parcels per node"] = {"kind": "design", "ok": all(plo <= n <= phi for n in counts.values()), "detail": counts}
    out.update(landscape_checks(L, conf))
    return out


def landscape_checks(L, conf) -> dict:
    """Does the land make sense (temperate_landscapes.md §3): the configuration makes its own landscape, lakes only where this
    landscape makes them, and the wood share matches how long the region has been settled."""
    tn = np.array(P.TERRAIN_NAMES, dtype=object)[L.terrain]
    land = ~L.sea & (tn != "water") | L.lake
    n = max(int(land.sum()), 1)
    area = n * L.g.km ** 2
    out = {}
    got = {}
    for key, want in V.PROMISES.get(conf.get("configuration") or "", {}).items():
        kind, _, what = key.partition(":")
        if kind == "eco":
            v = float(np.isin(L.eco[land], what.split("|")).sum() / n)
            got[key] = (round(v, 3), want, v >= want)
        elif kind == "terrain":
            v = float((tn[land] == what).sum() / n)
            got[key] = (round(v, 3), want, v >= want)
        elif kind == "system":
            v = float((L.system[land] == what).sum() / n)
            got[key] = (round(v, 3), want, v >= want)
        elif kind == "band":
            v = float((L.band[land] == int(what)).sum() / n)
            got[key] = (round(v, 3), want, v >= want)
        elif kind == "lake_share":
            v = float(L.lake[land].sum() / n)
            got[key] = (round(v, 3), want, v <= want)
    out["makes its own landscape"] = {"kind": "design", "ok": all(x[2] for x in got.values()),
                                      "detail": {k: f"{v[0]} ({'at least' if not k.startswith('lake') else 'at most'} {v[1]})"
                                                 for k, v in got.items()} or "no promise for this configuration"}
    lab, k = F.components(L.lake)
    stray = sum(1 for i in range(1, k + 1) if not L.lake_ok[lab == i].mean() > 0.5)
    per = stray / area * 1000
    out["lakes where lakes belong"] = {"kind": "design", "ok": per <= V.PROMISE_ALL["lakes"],
                                       "detail": f"{k} lakes; {stray} outside fen or upland systems ({per:.1f} a 1,000 km2)"}
    target, share = getattr(L, "wood_target", None), getattr(L, "wood_share", None)
    if target is not None:
        out["wood share by how long settled"] = {"kind": "design", "ok": abs(share - target) <= 0.05,
                                                 "detail": f"{share:.2f} of the land in wood (settled: {conf.get('settled')}, {target:.2f})"}
    return out


def write(world: dict, cells: dict, report: dict, out_path: str, picture: str | None = None, attempt: dict | None = None,
          store: bool = True) -> str | None:
    """The world beside out_path as before (the world file, its cells, its report), and as a built world in the store (DV-5;
    cybertron2/world_format): the world file then names it (`generated.world`), and a run of it keeps that id. Returns the id."""
    wid = None
    if store and report.get("_statement") is not None:
        from cybertron2 import world_format as WF
        if picture:
            from cybertron2.landgen import picture as PIC
            PIC.render(report["_land"], picture, report["_picture"], scale=2)
        wid, _ = WF.write(report["_statement"], world, cells, report, made=report.get("_made"), attempt=attempt, picture=picture)
        world = {**world, "generated": {**(world.get("generated") or {}), "world": wid}}
        picture = None
    head = (f"# Generated by cybertron2.landgen (stage 1; docs/cybertron2/proposals/generator_stage1.md), seed {report['seed']}.\n"
            f"# The cells it was drawn from: {os.path.basename(out_path).rsplit('.', 1)[0]}.cells.npz; the report: .report.json.\n"
            + (f"# The built world: {wid} in the world store (cybertron2/world_format).\n" if wid else ""))
    with open(out_path, "w") as f:
        f.write(head)
        yaml.safe_dump(world, f, sort_keys=False, allow_unicode=True, width=140)
    stem = out_path.rsplit(".", 1)[0]
    np.savez_compressed(stem + ".cells.npz", **cells)
    rep = {k: v for k, v in report.items() if not k.startswith("_")}
    with open(stem + ".report.json", "w") as f:
        json.dump(rep, f, indent=1, sort_keys=False, default=str)
    if picture:
        from cybertron2.landgen import picture as PIC
        PIC.render(report["_land"], picture, report["_picture"], scale=2)
    return wid
