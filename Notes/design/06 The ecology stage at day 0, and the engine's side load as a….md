---
id: docs/review/37_growth/02zzzq_pipeline/design/06_ecology_engine.md
kind: note
updated: "2026-12-08"
---
# 06: The ecology stage at day 0, and the engine's side: load as a read, `World.land`, water bodies, the journal, migrations

*note · `docs/review/37_growth/02zzzq_pipeline/design/06_ecology_engine.md`*


8 Dec 2026, for the generator redesign's design package ([[WV-7 The generator redesign's design package|WV-7]], under [[WV-6 The generator redesign|WV-6]]). Work-item prefix **E**. Elaborates
`docs/cybertron2/proposals/world_as_built.md` §1, §2.3, §4 (stage 8), §7 and §9 "Fish".

**Status:** design for review. Nothing here is decided. Working assumptions, taken from world_as_built.md §11's recommendations:
decision 1 (a built world complete at day 0, the engine only reading it), decision 2 (rebuild, not migrate), decision 3 (cells as
the base space), decision 7 ("yes, after the engine's load split"). If Zach decides 1 the other way, part A shrinks to §3.1's
refactor (the spin-up as a pure function the engine calls at load, cached by its inputs) and part B keeps §3.8 to §3.13 unchanged.
If he decides 7 the other way, §3.11's option B is dropped and option A stands alone. Two further choices are **not** taken by
default and are designed both ways: what a reach is (04's open question 1, which re-reads [[D2-222 The environment's places|D2-222]]), in §3.5; and whether people act
on a body from any place that reaches it ([[QV-12 The generator redesign's ten decisions|QV-12]] point 7), in §3.11.

Names follow 00, 01 (file and field names, ids), 03 (`Ctx`, `Made`, `Finding`, `GenPart`, `Keys`, `defs`, `engine/admission`) and
04 (the water body's facts). Where this document differs from one of them it says so in a line beginning **Differs:**.

## 1. Purpose and scope

**Part A, the ecology stage.** Everything about the wild and the waters that `World.__init__` makes at load today, moved into
stage `ecology`, which writes `ecology.json`: the woods' stocks, grass, the wild plant kinds, shallows, willow, each water body's
fish, the food web's populations by area after its history, the runs, sites, legends, and the history as dated events. It says
what the wild model needs in order to run with no engine `World`, how long the spin-up is and what it costs, and puts fish in one
unit for people and the food web.

**Part B, the engine's side.** `World.__init__` as a read; `World.land` as a read-only object outside `World.s`; water bodies in
state holding their stock; typed primitives for the ecology in place of `set_wild` blobs; the world format version read and
refused when unknown; the few renames as ordered migrations; the run's journal naming its world; resume and replay refusing a
different land; how all of it lands after the stable engine's tag.

| Left to | What |
|---|---|
| 01 | the top level of `ecology.json` and every other layer's fields; ids; the manifest; `keep_world`, `run.json: world` and the journal's `world` meta (F-10); `engine_sha` and the `WORLD_SCHEMA` comparison on resume (F-9); format 2 (F-14, which waits on this document's load) |
| 02 | the statement's keys. This document names what the ecology stage needs stated (§3.2) and what an override may target |
| 03 | the stage contract, keys, cache, `GenPart` and the parted stage, the definitions hash, `engine/admission` and its stamp, `WorldView` and `BuiltWorldView` (O15, which waits on E-4 and E-6 here) |
| 04 | the water body's physical facts, areas as cell groupings, `climate.json`'s content, the parcel's `water` pointer and the shore strip |
| 05 | hens (a holding), `hunt` copied to `hunt the wild`, methods by the land (`wild/methods.py:321`), and the run gate's rules. This document gives them what they read of the ecology (§3.7) |

## 2. What exists today

Read on `main` as checked out on 8 Dec. *checked*: I read the lines or ran the code. *inferred*: I did not. What I ran (all in a
scratch directory, nothing in the repository written): `World(load_spec("cybertron2/specs/nutrition/eelmouth.yaml"))` timed whole
and by part (wrappers round `wild.weather`, `ecology.step`, `runs.advance`), the same on `specs/peoples/w4.yaml` and
`specs/water/lake.yaml`; the same world with `wild.history_years` 0, 1, 2, 5, 10, 20, 40; a two-day bot run of Eelmouth
(`python3 -m cybertron2.engine run ... --days 2 --bots`) and its `run.db` read with sqlite3; a forest parcel's cover set to
`field` through `World.apply` and the wild model read before and after; `Here._heading` called on the built world.

### 2.1 What `World.__init__` makes of the wild and the waters (*checked*, `engine/world.py:119-299`)

| Step | Where | Reads | Makes |
|---|---|---|---|
| Woods | `world.py:147`; `forests.py:19-44` (`FO.seed(cover, size, state, year)`) | the parcel's `cover`, `size`, `state.wood` (`{kind, trees?, young?, dead?}` or an old `{S, K, r}`), `FORESTS` | `res.wood`, `young`, `dead`. Already a pure function of a parcel |
| Stated stocks | `world.py:150-154` | `state.<k>` for `k` in `RESOURCES`; `spec_unit` (`world.py:84-86`; `data.py:251-255`: game ×2.5, wood ×9.6, young and dead ×6); packs; `switches.res_on` | `res.<k>` in goods units; none for a pack that is off |
| Default grass | `world.py:155-160` | `p.cattle.grazing`, `grass_per_plot`, `grass_r`; cover, size | `res.grass` on pasture and meadow that state none |
| Water bodies | `world.py:293`; `waters.py:24-48` | `wild.land.waters`, parcel `land.water_body`, the parcels' own `res.fish` | `s["waters"][b] = {kind, parcels, areas, fish}`: `K` and `S` **summed from the parcels**, the rest from the parcel with the largest `K`; then every parcel's `res["fish"]` is made the **same Python dict** as the body's (`waters.py:51-58`) |
| The wild layer | `world.py:294-296`; `engine/wild.py:86-130` | below | below |
| Shallows | `world.py:298`; `wild/water.py:86-102` | water pack; cover water or fen; `water_type` (`:57-76`: the body's `kind`, `big_river_km`, and `_big_stretch`, which builds the wild model, `:46-54`); `SHALLOWS` | `res.shallows`, full |
| Willow | `world.py:299`; `wild/willow.py:36-49` | cover; a water neighbour in `adj` or `land.river`; `WILLOW` | `res.willow`, full |

`WL.seed` (`engine/wild.py:86-130`, *checked*), in order: copies `spec["wild"]["land"]` into `s["wild"]["land"]` (`:88-89`); a
world with the pack and no land gets `state: None` and returns (`:90-92`); builds the model (`:93`, `model` at `:36-44`);
`m.initial()` (`ecology.py:171-186`: each kind at half a reference density where its habitat suits, foods at 60% of their caps);
seeds the up-runs' spawners (`:100-102`, `runs.py:216-225`); steps the food web `history_years × Y` days (`:104-110`) on the
world's own climate **200 years ahead** (`HISTORY_AHEAD_YEARS`, `:29, :97`), with draws tagged `history` (`:68-83`); lands the
up-runs in flight and clears the runs' rain memory and tally (`:111-113`, [[W-111 Priority thread a|W-111]]'s lamprey fix); sets `day = -1` and empties the
mast's years (`:114-115`); `_seed_plants` (`:477-496`: each parcel's one `plants` stock becomes the plant kinds
`wild/plants.niche` gives it, each at the starting season's level); `_seed_sites` (`:713-736`: a keyed draw a village and site
kind; a lodge's dam at once edits the `K` of grass and fish beside it, `:739-768`, directly, not through a primitive);
`_seed_legends` (`:1194-1211`); copies each person's `hunt` to `hunt the wild` (`:120-122`); `methods.seed_by_land` (`:123-124`);
six hens a house (`:125-130`).

### 2.2 Cost, measured

| World | Areas | Load | `WL.seed` | of which weather | food web steps | runs | everything else in `__init__` |
|---|---|---|---|---|---|---|---|
| `nutrition/eelmouth` (3 nodes, climate on) | 55 | 3.85 s | 3.84 s | 1.56 s | 2.17 s (320 steps, 6.8 ms each) | 0.09 s | 0.01 s |
| `water/lake` (2 nodes, climate on) | 53 | 3.45 s | 3.41 s | 1.33 s | 2.02 s | 0.05 s | 0.04 s |
| `peoples/w4` (20 nodes, climate off) | 184 | 3.59 s | 3.49 s | 0.01 s | 3.18 s (9.9 ms each) | 0.27 s | 0.10 s |

Research 02 §1.3 says "the ten-year history is about 2.2 s (Eelmouth: 3.5 s with history, 1.3 s with `history_years: 0`)". The
2.2 s is right for the food web's steps. **The other 1.3 s is not load: it is the history too.** `seed` asks the climate for day
6,400 (200 years × 32) before its loop (`wild.py:103`), and the scheduler computes days one at a time from day 0 and caches them
(`climate.py:180-185`; profile: 6,401 calls of `_next`, 47,572 keyed generators). It is paid even with `history_years: 0`, which
is why that case measured 1.3 s. So on a climate world **3.8 of 3.85 s of load is the spin-up**, and a load that only reads is
about 0.01 to 0.1 s. A world without the wild pack loads in under 0.2 s (research 02, not re-measured).

Spin-up length, Eelmouth, totals over the region at day 0 (heads):

| Years | Load | red deer | roe deer | wolf | otter | eel | all kinds |
|---|---|---|---|---|---|---|---|
| 1 | 1.6 s | 4,514 | 9,171 | 17.8 | 216 | 10,009 | 2.4 M |
| 2 | 1.8 s | 4,740 | 12,126 | 33.0 | 295 | 11,531 | 0.9 M |
| 5 | 2.5 s | 4,993 | 16,767 | 59.5 | 342 | 13,523 | 0.7 M |
| 10 (today) | 3.8 s | 5,101 | 17,308 | 59.6 | 336 | 14,052 | 7.5 M |
| 20 | 5.3 s | 5,055 | 16,983 | 59.6 | 341 | 13,972 | 0.9 M |
| 40 | 10.4 s | 5,052 | 17,357 | 59.6 | 338 | 14,102 | 1.8 M |

The large kinds are within about 3% of their long-run level by year 5 and within 2% by year 10. The total over all kinds swings
tenfold between years: the small kinds cycle, so **there is no fixed point to converge to**, only a band. One world, one seed:
this says ten years is not too short for Eelmouth and nothing about other lands.

### 2.3 What the built state holds (Eelmouth, JSON bytes, *checked*)

`s` 223 KB, of which `s["wild"]` 91 KB: `land` 38 KB (55 areas, 47 water bodies; never written after load), `state` 53 KB (`pop`
9.2, `loads` 8.3, `cond` 5.7, `stock` 5.1, `wary` 4.9, `smooth` 2.8, `pulse` 2.4, `runs` 2.3, the disease tables 5.6, the rest
under 2 each), `sites` and `legends` empty. `s["waters"]` holds **one** body of the land's 47: `reach:Eelmouth`, the only one with
a water parcel on it. The land's three lakes (7.36, 1.01 and 1.28 km²) are in the summary and have no stock and no place.

### 2.4 Faults in this area

1. **Day 0 is made by the engine's code, not stored** (README §1.1; §2.1 above). Change `ecology.step` and every wild world's
   day 0 moves with no file changed; nothing of it can be read, checked or pinned before a `World` exists.
2. **Fish are in two units that never meet** ([[L-116 The wild layer's fish and a water body, two ways|L-116]]; *checked* by running). `reach:Eelmouth` holds `S = K = 8.8` fish goods for
   people, summed from one parcel a script stocked (`make_nutrition_runs.py:159`). The food web holds fish in the same reach's two
   areas at 23,862 kg against a cap of 24,903 kg (`ecology.py:156`: water share × `FOOD.fish.cap` 40,000 × `SCALE` 1.2136 a km²;
   `kinds.py:104, 121`). The ratio of the caps is 2,830. The link is one way: each night the areas' fish are set to the cap times
   the body's fullness (`waters.py:81-93`), and what the otters, herons and eels eat is not taken from the body (`waters.py:10-13`).
   A body's `K` never sees the body's size (`waters.py:38-46`); research 03 Opus B5's lake of 38 km² at 9,627 against about 285,000
   is the same fault (not re-measured).
3. **A body's stock is an aliased object.** The body's `fish` dict and each parcel's `res["fish"]` are one Python object; a saved
   state holds the values twice and `WA.link` must be called after every restore (`run.py:943-944`). `night._grow`, the capacity
   model, a site's share and the beaver's dam each carry a special rule to count it once (`waters.py:15-17, 70-76`;
   `wild.py:747-753`'s `id(r) in seen`).
4. **The ecology cannot see a clearing** (README §5a marks this *inferred*; now **checked by running**). `EC.Model` is built from
   `s["wild"]["land"]` (`wild.py:42`) and cached on the world object (`:37, :43`; the only two references to `_wild_model` in the
   repository). Nothing writes `s["wild"]["land"]` (grep: no primitive, no `set_wild` path begins `land`). A parcel's cover changes
   through `set` (`verbs.py:3030, :3057`, clearing to built or field; `forests.py:104, :108`, forest to scrub and back). I set
   Eelmouth_5 from forest to field: the model was the same object, its wood share unchanged, the home area's cover table unchanged,
   and a model rebuilt from scratch gave the same wood share. A wood felled to nothing still feeds and shelters the deer.
5. **The road heading is always empty** (README, method; *checked*). `here.py:101-103` reads `s["nodes"][n]["xy"]`;
   `world.py:143` puts only `name`, `text`, `unexplored` in a node. `Here._heading(other)` on Eelmouth returns `''` though the
   file gives `xy` on all three nodes. The climate reads `xy` and `elevation` from `w.spec` (`climate.py:55-57, :70-72, :113`).
6. **Static land is in the changing state and in every checkpoint** (*checked* on the two-day run). 16 checkpoints, 4.76 MB raw,
   712 KB compressed. `s["wild"]["land"]` is 545 KB of the raw total (11%); compressed alone it is 6.5 KB a checkpoint, about 103
   KB of the 712 (14%).
7. **`set_wild` journals whole-state values** (*checked*). 549 changes with 134,848 bytes of arguments; 12 are `set_wild` with
   101,507 bytes, of which two writes of `["state"]` (`wild.py:160`) are 91,896. **The `result` column stores the value again**
   (`p_set_wild` returns it, `world.py:769`): another 101,169 bytes. `set_wild` has 28 call sites in `engine/wild.py`; a hunt
   writes a kind's whole population array (`:2631`), the runs' night the whole runs state (`:3379`).
8. **Versions are written and never read.** `WORLD_SCHEMA` is 15 (`schema.py:17`), written at `world.py:138` and
   `journal.py:187`; `schema.version` has no caller (grep, *checked*). The world file has no version. `resume` prints "the code
   has changed ... resuming anyway" (`journal.py:126-128`).
9. **Three renames live in three places.** `RENAMED_TECHNIQUES` (`world.py:89-102`, applied by `load_spec` and again by
   `World.__init__`); `spec_unit` (`world.py:84-86`, applied to every stated stock of every world at every load, so a world file's
   numbers are in old units for good); `hunt` copied to `hunt the wild` (`wild.py:120-122`). None is recorded on the world.
10. **A run's land is copied and never compared.** `keep_land` (`run.py:863-883`) writes `land: {kept, from, sha256}`; on resume
    the block is read back from `run.json` and nothing recomputes the hash (`run.py:949-950`). The run in §2 recorded
    `generated: {by, seed: 5, configuration: None, people: {...}}`: no cells name, no hash in the world file.
11. **`continue` and `resume_last` build a whole world to throw its state away** (`run.py:939-945`): 3.8 s of spin-up each time.
12. **A hand-made world with the wild pack and no land runs with nothing alive, silently** (`wild.py:90-92`).
13. **The generator's stocks are not the engine's** (03 §3.13): the capacity model needs `s["parcels"]` as load finishes it, so
    the generator builds engine `World`s to read its own output (O15 waits on this document).
14. **The history's weather is the run's future weather.** Day 0 of the history is day 6,400 of the world's climate; a run of
    200 world years would meet it. Harmless today, and the reason for fault 2.2's 1.3 s.

## 3. The design

### 3.1 The wild model without an engine `World`

**What is already pure** (*checked* by reading signatures and bodies): `EC.Model(land, kinds, Y, knobs, off, runs_off)`
(`ecology.py:155-169`), `Model.initial()`, `EC.step(m, st, day, wx, draws, scale=, history=)`, `runs.Net(land, ids)`,
`runs.seed(m, st)`, `runs.advance(m, st, day, wx, ahead, stops=, weather=, iced=)`, `runs.land_in_flight(st)`,
`plants.niche(par, total, food)`, `forests.seed(cover, size, state, year)`. They take plain dicts and numpy arrays. 03 moves
`ecology`, `runs`, `loads`, `diseases` to `defs/rules/wild/` and `kinds`, `plants`, `switches` to `defs/wild/`; this document
uses those homes.

**What reaches into a `World` today, and what each really needs:**

| Function | Takes from `w` | Really needs |
|---|---|---|
| `wild.model(w)` (`:36-44`) | `w.s["wild"]["land"]`, `w.year_days()`, `w.spec.wild.knobs`, the switches | the area summaries, `Y`, knobs, switches |
| `wild.weather(w, nodes, day)` (`:47-60`) | `CL.on(w)`, `CL.env(w, nd, day)`, `CL.label`, `w.calendar(day)` | a function `(node, day) -> {temp, low, rain, snow}` |
| `wild.eco_day(w, day)` (`:63-65`) | `w.calendar(day)["year_day"]` | the calendar: `season_len` and the start (`world.py:401-405`) |
| `wild.draws(w, day, tag)` (`:68-83`) | `w.rng(...)`, `w.year_days()`, the model | a keyed uniform source |
| `wild._runs_cued(w)` (`:3035-3038`) | `CL.on(w)`, `spec.runs_set_nights` | one flag |
| `_seed_plants` | `w.s["parcels"]`, `w.calendar()`, `ITEMS`, `plants_off` | parcel records, the starting season, `defs` |
| `_seed_sites`, `_dam` | parcels (`node`, `cover`, `adj`, `land.river`, `res`), `land.home`, `w.rng` | parcel records and their stocks, keys |
| `_seed_legends` | the state, the model, `w.rng`, `spec.wild.legend_scale` | the state, the model, keys |
| `water.water_type`, `seed_shallows`, `willow.K_of`, `seed` | parcels, the body's kind, `_big_stretch` (the model) | parcel records, the body's facts |
| the climate (`climate.py:39-138`, `:187-189`) | `w.spec["climate"]`, `w.spec["nodes"][n].xy / elevation`, `w.s["nodes"]`, parcels' `height`, roads' `days`, `w.seed`, `w.calendar`, `w.year_days` | params, each node's position and height, the seed, the calendar |

**The refactor** (E-2, E-3; no behaviour change):

```python
# cybertron2/defs/rules/wild/spinup.py     (numpy only; imports defs.rules.wild.{ecology, runs}, defs.wild.kinds)
@dataclass(frozen=True)
class Clock:
    season_len: int                 # days a season; Y = 4 * season_len
    start: tuple[int, int]          # (season index, day in season) of day 0, as World.start
    def year_days(self) -> int: ...
    def year_day(self, day: int) -> int: ...      # World.calendar(day)["year_day"]
    def season(self, day: int) -> str: ...

Weather = Callable[[Sequence[str], int], dict]    # (node ids, day) -> {node: {"temp", "low", "rain", "snow"}}
Uniform = Callable[..., float]                    # (*key parts) -> one uniform in (0, 1); and .many(n, *parts) -> list

def day_draws(m: Model, clock: Clock, day: int, tag: str, uniform: Uniform) -> dict:
    """wild.draws without a world: the year's mast, the summer's outbreaks, each disease's seeds, on their days."""

def spin_up(m: Model, clock: Clock, weather: Weather, uniform: Uniform, *, years: int, offset_days: int,
            runs_cued: bool, on_year: Callable[[int, dict], None] | None = None) -> dict:
    """The history before day 0: exactly engine/wild.py:93-116. Returns the food web's state at day -1.
    on_year(year_index, state) is called at each year's end (the history's events are read from it, §3.6)."""
```

- `engine/wild.py` keeps `model`, `weather`, `draws`, `eco_day` as three-line wrappers that build a `Clock` from the world and
  pass `w.rng` and `CL.env`; `seed` becomes a call to `spin_up` (until E-6 removes it). `night` is unchanged.
- **The climate without a world** (E-3; 04's [[L-18 An institution's stamp on coin|L-18]] is the reader of `climate.json`, this is the constructor):
  `defs/rules/climate.py: Scheduler(params: dict, nodes: {id: {"xy_km", "elevation_m"}}, seed: int, clock: Clock)` with
  `env(node, day)` and `label(node, day)`; `engine/climate.py`'s `_State(w)` builds one from `w.land` (§3.9) and its
  `on / env / label` wrappers stay. 03 §3.13 already asks that "its pure core must be a `defs` rule" for `BuiltWorldView`; this
  is that. For a world with no `climate:` block the weather is the season's means (`wild.py:57-59`), a four-line function.
- **Keys.** `w.rng(*parts)` is `random.Random("|".join([seed, salt?, *parts]))` (`world.py:397-399`). Under 03's key scheme 1 the
  stage calls the same construction (`format/keys.py`'s legacy mode), so the stage's history is bit-equal to today's. Scheme 2
  (`ctx.keys.u("area:...", "outbreak", kind, year)`) comes with step 11 of §4, as 03's O20 asks, and changes every wild world.

After E-2 and E-3 the spin-up needs: the area summaries (`places.json: areas.records.<a>.summary`, `links`; 01 §3.7), the
reaches' `down` (for the runs' net), the node list with positions and heights (`climate.json`), the calendar, the seed, the
definitions. No `World`.

### 3.2 The stage, its parts and their order

Stage `ecology` is a **parted stage** (03 §3.5): the generic variant `gen/stages/parted.py` orders the parts by `after`, calls
each, joins their sections, runs each part's check. Each pack's seed step is one declared `GenPart`, written beside the pack's
code (`cybertron2/wild/gen.py` for the wild and water packs until the feature-package cut; `forests` and `grass` in
`cybertron2/gen/stages/ecology_core.py` since they belong to no pack). This is feature_packages.md §4.2's `seed=[Seed(...)]`
slot, moved to generation as 03 §3.15 proposes.

| Part (`GenPart.name`) | Requires | After | Section it owns in `ecology.json` | Reads | Today |
|---|---|---|---|---|---|
| `core.woods` | none | | `parcels.<p>.res.{wood, young, dead}` | `places.parcels.<p>.{cover, size, wood_kind}`, statement `layers`/overrides, `defs.FORESTS`, the clock | `forests.seed`, `world.py:147` |
| `core.stated` | none | `core.woods` | `parcels.<p>.res.<k>` for a stock an author stated (`plants`, `game`, `grass`, a hand world's `fish`) | statement `layers.parcels.<p>.state`, `defs.RESOURCES`, packs, switches | `world.py:150-154` |
| `core.grass` | farming (as the default grazing is its) | `core.stated` | `parcels.<p>.res.grass` where none is stated | cover, size, `defs.physics.cattle` | `world.py:155-160` |
| `water.bodies` | water | `core.stated` | `waters.<b>.fish` | `features.water.bodies.<b>` (§3.4's facts), `climate`, `defs.WATER` | `waters.seed` and four scripts |
| `water.shallows` | water | `water.bodies` | `parcels.<p>.res.shallows` | parcel cover, size, `water`; the body's `kind`, `big_km` | `water.seed_shallows` |
| `water.willow` | none (as today: `world.py:299` is unconditional) | `core.stated` | `parcels.<p>.res.willow` | cover, `adj` covers, `land.river` | `willow.seed` |
| `wild.populations` | wild | `water.bodies` | `wild.state`, `runs`, `history`, `made` | `places.areas`, reaches, `climate.json`, the clock, switches (`kinds_off`, `runs_off`, `knobs`), `waters` (the fish it shares) | `WL.seed:93-116` |
| `wild.plants` | wild | `core.stated`, `core.woods` | `parcels.<p>.res.<plant kind>` in place of `plants` | the parcel's record and its `res` so far, the starting season, `defs.ITEMS`, `plants_off` | `_seed_plants` |
| `wild.sites` | wild | `wild.plants`, `water.bodies`, `core.grass`, `core.woods` | `sites`; and, for a standing dam, declared edits under `parcels.<p>.res.grass.K`, `waters.<b>.fish.K`, `parcels.<p>.res.dead.S` | parcels, `defs.SITES`, `sites_off`, keys | `_seed_sites`, `_dam` |
| `wild.legends` | wild | `wild.populations` | `legends` | `wild.state.pop`, areas, `defs.LEGENDS`, `legend_scale`, keys | `_seed_legends` |

- **A part writes only its section, with one named exception:** a beaver's standing dam changes stocks other parts made. It is
  declared: `wild.sites.writes` lists those three fields, each edit emits a creation event (`ecology.dam`, the value before and
  after), and the record carries `origins: {"K": "drawn"}`. Without this the dam is a patch after the fact, the pattern the
  redesign removes.
- **What leaves the wild layer's seed for other stages** (05): hens (`holdings`; 01 keeps `ecology.json: stores` so step D can be
  exact first, and it empties when 05's holdings part lands); `hunt` → `hunt the wild` (a migration for old files, §3.13, and
  `livelihoods` for new ones); `methods.seed_by_land` (`livelihoods`, 03 §3.12).
- **Differs from the plan order in 00 and the proposal §4:** `livelihoods` must run **after** `ecology`, not before.
  `seed_by_land` gives a household the methods whose main kinds have at least one head in its home area or ring
  (`methods.py:346-353`, `_present` `:382-392`) and the ones its sites allow (`:354-357`): it reads the populations and the
  sites. `ecology` reads nothing of `livelihoods` or `people` (the history runs with no people, `EC.step(..., history=True)`), and
  of `society.json` only which homes are settled (already on the area as `settled`). So the default plan becomes `... holdings,
  people, ecology, livelihoods, finish`, and `ecology` can share a cache across every people-seed on one land. 03's orchestrator
  does not assume an order; this is a change to `Stage.reads` only.
- **The statement's needs** (02 owns the keys; today's are `wild.*` in the world file, `wild/switches.py`): `history_years`,
  `kinds_off`, `runs_off`, `resident_fish`, plant kinds and sites off, `knobs`, `legend_scale`, `runs_set_nights`, and
  `ecology: none` for a world that states it has no ecology (§3.3). **Override targets** (03 §3.7): any field under a section,
  by id, applied before that part's check: `ecology.waters.<body>.fish.K: {times: 0.5}`, `ecology.sites: {remove: "..."}`,
  `ecology.wild.state.pop.wolf: {set: 0}` (a kind present in the definitions and absent here, where `kinds_off` would also
  remove its row).

**Variants** (03 §3.2): `generated` (the parted variant above; `made.variant: "spun up"`), `by_hand` (a statement gives
`layers.ecology` or parts of it: a part whose section is given whole is skipped and its facts take origin `by_hand`; the rest
run), `loaded` (the layer from another built world on the same land and places, verified by the areas' and bodies' ids), and
`absent`.

### 3.3 A world with no land

`ecology` reads `places.areas` as optional. With no areas: `core.*`, `water.shallows` (by the parcel's stated water type, as
`water_type` falls back today, `water.py:72-76`) and `water.willow` run on the parcels alone; `water.bodies` makes one body a
stated water parcel group (a hand layer's `waters`, or each water parcel its own `pool`/`brook`) from the parcel's stated size;
`wild.*` cannot run. Then:

- the wild pack off: `ecology.json` holds `parcels` and `waters`; nothing else changes;
- the wild pack on and no land: **refused at plan time by name** ("the wild pack needs areas; this world has no land: give it a
  land or state `ecology: none`"), replacing today's silent empty layer (`wild.py:90-92`). With `ecology: none` stated the part
  writes `wild: {"absent": "stated"}` and the engine's wild layer is off for that world, said in the run's first lines. README
  §6 question 4 (did any hand-made world run with the pack on and nothing alive) is then answerable from the attempts log.

### 3.4 `ecology.json`

01 §3.9 fixes the top level (`made`, `parcels`, `waters`, `wild`, `sites`, `runs`, `legends`, `stores`, `history`); this is the
inside. Ids are 01's.

```json
{
 "made": {"variant": "spun up", "history_years": 10, "ends_on": {"season": "summer", "day": 1},
          "weather": "the world's climate, days 6400 to 6719", "steps": 320, "settled": {"measure": 0.018, "kinds": 14, "window_years": 5},
          "key_scheme": 1},
 "parcels": {
  "parcel:eelmouth:74060": {"res": {
    "wood":  {"S": 96.0, "K": 96.0, "r": 0.0094, "kind": "copse", "origin": "drawn"},
    "young": {"S": 60.0, "K": 60.0, "r": 0.0625}, "dead": {"S": 40.0, "K": 40.0, "r": 0.0},
    "hazel nuts": {"S": 0.0, "K": 3.1, "r": 0.3, "rot": 0.02, "seasons": {"autumn": 1.0}, "f": 1.0},
    "willow": {"S": 20.0, "K": 20.0, "K0": 20.0, "r": 0.0, "renewal": "willow"}}},
  "parcel:eelmouth:75102": {"res": {"shallows": {"S": 6.0, "K": 6.0, "r": 0.1, "renewal": "shallows"}}}
 },
 "waters": {
  "water:reach:40417": {"fish": {"unit": "kg", "S": 2140.0, "K": 2480.0, "r": 0.05, "renewal": "threshold",
     "origin": "drawn", "from": {"water_km2": 0.248, "kg_ha": 100.0, "zone": "lowland river", "temp_c": 8.6, "richness": 1.0, "turnover": 0.4}}},
  "water:lake:51203": {"fish": {"unit": "kg", "S": 27900.0, "K": 29900.0, "r": 0.05, "renewal": "threshold",
     "origin": "stated", "from": {"water_km2": 2.99, "kg_ha": 100.0, "zone": "lowland lake", "richness": 1.0, "turnover": 0.4}}}
 },
 "wild": {"state": {"pop": {"red deer": [0.0, 1.9, 2.4]}, "cond": {}, "stock": {}, "pulse": {}, "carrion": [], "mast": {}, "wary": {},
                    "loads": {}, "dis": {}, "day": -1},
          "areas": ["area:home:eelmouth", "area:ring:eelmouth", "area:wild:0.0"]},
 "sites": {"site:parcel:eelmouth:74061:lodge": {"kind": "lodge", "node": "eelmouth", "parcel": "parcel:eelmouth:74061", "size": 4.0,
           "dam": true, "k0": {"parcel:eelmouth:74062|grass": 27.0}, "origin": "drawn", "candidates": 2}},
 "runs": {"spawned": {"salmon": {"water:reach:20011": 412.0}}, "years": [{"year": -1, "kind": "salmon", "entered": 1310.0, "spawned": 402.0}]},
 "legends": {"red deer": {"name": "the White Hart", "area": "area:wild:3.4", "alive": true, "origin": "drawn"}},
 "stores": {},
 "history": [
  {"year": -7, "season": "winter", "kind": "freeze", "where": "eelmouth"},
  {"year": -4, "season": "summer", "kind": "outbreak", "what": "brown hare", "where": "area:ring:eelmouth", "fell": 0.62},
  {"year": -3, "kind": "mast", "level": "heavy"},
  {"year": -2, "kind": "gone", "what": "wolf", "where": "area:wild:1.2"},
  {"year": -1, "kind": "run", "what": "salmon", "entered": 1310.0}
 ]
}
```

| Key | Content | Notes |
|---|---|---|
| `made` | the variant, the years, the season the history ends on (the run's start), which weather it ran on, the number of steps, the settling measure (§3.6), the key scheme | `seconds` is not here (it is in the manifest, outside every hash) |
| `parcels.<p>.res.<k>` | a living stock at day 0 **exactly as `s["parcels"][p]["res"][k]` holds it**: `S, K, r` and the rule's own fields | in goods units; `spec_unit` is applied by the stage for a hand-stated stock, never by the load |
| `waters.<b>.fish` | the body's one stock ([[D2-229 One fish stock per water body|D2-229]]) in kg, with the facts it was sized from under `from` | **Differs from 01 §3.9's example** (`"unit": "meals"`, `renewal: "fast"`): the unit is kg and the rule is the year clock's, §3.5 |
| `wild.state` | the food web's state at day −1, exactly today's `s["wild"]["state"]` through step D; arrays are indexed by `wild.areas` | **Added to 01:** `wild.areas`, the area ids in array order. Today the order is the sort of `a<i>` by `i` (`ecology.py:33`); stored, it stops depending on an id's form, which F-14 changes |
| `sites` | today's `s["wild"]["sites"]` records, re-keyed | |
| `runs` | the up-runs' spawners by spawning reach or stretch, and each history year's run by kind | through step D the live runs state stays inside `wild.state.runs` (exactness); `runs` here is the readable record and, at format 2, the source |
| `legends` | today's `s["wild"]["legends"]` | |
| `history` | dated events before day 0, `year` counted back from 0, origin `drawn` | §3.6 |

Mineral stocks are not here (01 §3.9: `seam` and `brine` on their feature, `quarry` on the parcel).

### 3.5 Fish in one unit

**The rule** ([[D2-229 One fish stock per water body|D2-229]]: one stock a body, sized by the whole body; waters_general.md items 0 to 2; catch_and_lakes.md's "the stock
is fish in the water now and only flows are compressed"):

1. **Unit:** kilograms of live fish in the body. One number a body. People and the food web both draw on it.
2. **Capacity:** `K = water_km2 × 100 × kg_ha(zone, temp_c) × WATER_RICHNESS`, where
   - `water_km2` is the body's water surface: a lake's `km2`; a reach's `length_km × width_m / 1000` (04's hydraulic geometry
     from discharge); a fen's open water share of its `km2`; a pool or brook stated by hand, its parcel's size by the declared
     unit;
   - `kg_ha` is a table in `defs/wild/waters.py` by ecosystem zone and warmth (waters_general's "Huet-style zonation, nine
     ecosystems", 37.2's `c_ecosystems/ecosystems.md`), each row with its source; `calibrate`, 37.2's ([[D2-228 Calibrate across a distribution of worlds|D2-228]]);
   - `WATER_RICHNESS` is **the one named lever** (waters_general item 1), in `defs`, default 1.0, so the fitting [[D2-348 A water-only village is made able to last the year by|D2-348]] may need
     is in one visible place and in the definitions hash.
   - Depth enters only as an optional modifier of `kg_ha` and only where the body has one: 04 records that a natural lake's
     `depth_*` is `null` until its [[L-9 Disease (mortality, the sick, immunity, nursing, a healer)|L-9]] (`physical.py:178` stores the water surface as the height under a lake), and this rule
     must not invent one.
3. **Renewal:** the year clock ([[D2-273 Three clocks, each system on one|D2-273]]). A night's growth is logistic at `r = 4 × turnover(zone) / Y`, so the most the stock
   can give for good is `turnover × K` a world year ([[D4-120 A lake's fish by its size|D4-120]]'s rule for the lake, made general), under the `threshold` rule
   (`renewal.py`; no regrowth below a refuge share). The same number is what the food web's fish grew by: one growth, not two.
4. **Day 0:** `S` is what the spin-up leaves, since the fish-eaters have been at it for the history (§3.6 step 4). With the
   wild pack off, `S = K`.
5. **People take goods; the body loses kilograms.** One conversion, declared in `defs`: `FISH.kg_per_good` (the `fish` good is
   "about 1 kg gutted", `make_peoples.py:282`; the live weight behind it is a `calibrate` number with its source). The run
   kinds keep their own rows (`kinds.py:657-659`); they are not resident stock.
6. **The food web reads and writes the same body.** For an area `a` and a body `b` with `share[b][a]` of `b`'s water inside `a`
   (derived from the two rasters; 04 §3.4.6: "each area lists the bodies it overlaps with the area or length inside it"):
   before the night's step, `fish_view[a] = Σ_b S_b × share[b][a] / km2[a]`; after it, what the web ate in `a` is drawn from the
   bodies in proportion to what each contributed. `st["stock"]["fish"]` stops being state: it is a view. [[L-116 The wild layer's fish and a water body, two ways|L-116]] closes.
7. **A stated stock wins:** a statement's `fish` on a body (a hand layer, or an override) is kept with origin `stated` or
   `override` and is still held on the body, not the parcel; a stated per-parcel `fish` of an old file is summed to its body by
   the migration (§3.13), which is today's `waters.seed`.

**What this changes, said plainly.** On Eelmouth the body's stock goes from 8.8 goods to something of the order of the web's
24,900 kg (the zone table decides; the web's own cap, about 485 kg a hectare of water, is above the 50 to 300 real lakes hold by
catch_and_lakes.md's open question 1). The stock no longer limits a village; **extraction does** (the method's most × fullness ×
skill and gear, `yields.py`; Zach, 17 Nov: "would not the limit on fishing be the extraction not the store itself?"). [[D2-316 A runs world means a water-only world|D2-316]]
("the shallows and resident fish alone are not enough to support the population") and [[D2-348 A water-only village is made able to last the year by|D2-348]] ("at their best about a quarter of
the village") then have to hold through the catch rates and gear, not through a small `K`. That is a calibration across worlds
([[W-108 The waters calibrated across many generated environments|W-108]], 37.2), not a constant to set here; this stage emits the measure (§3.7, E-c6) and the admission rules (05) hold it.

**The grain of a reach: both designs** (04's open question 1; a decision for Zach, not taken here).

| | R1: a reach is a village's home and ring, or one wild area ([[D2-222 The environment's places|D2-222]] as built, `areas.py:148-161`) | R2: a reach is cut from the river at confluences, class changes and 8 km (04 §3.2.1) |
|---|---|---|
| Bodies | one a village on a river, one a wild river area | several along a river; a village fronts one or more |
| `K` | this section's rule on the reach's `length_km` and width: the same function | the same function |
| Area ↔ body | one to one, or one body over two areas | many to many; `share[b][a]` handles it without change |
| A parcel's `water` | its village's reach | the reach its cells are most on |
| What people deplete | the whole village reach | the reach of the parcel fished |
| Fish moving along the river | none needed between a village and its neighbours 8 km off | **needed**, or a short reach is a small private pool: a nightly exchange between bodies joined by `down`/`up`, `flux = x × min(K_a, K_b) × (S_a/K_a − S_b/K_b)`, `x` a `calibrate` rate on the year clock in `defs`. It is harmless under R1 and can be on in both |
| The runs' net (`runs.Net`, built from areas' `down` with `v:<node>` grouping, `runs.py:49-60`) | unchanged | must be rebuilt on the reaches (`features.water.bodies.<r>.down / up / length_km`), a stretch a reach; `run_here(node, pid)` resolves by the parcel's body (E-17) |
| Byte-identity with today | kept through step D | not kept: every run and every fish stock moves |

Everything in this document but the runs' net and the exchange term is the same under both. Recommendation to the decision: R2
is the better record of a river (one river, one name; a reach exists before any village), and costs E-17 and one more calibrated
rate; R1 can be built first because it changes nothing about the runs. If Zach chooses R1, E-17 is dropped.

### 3.6 The spin-up and the history

**Algorithm** (`wild.populations.make(ctx, sections)`):

1. Build the land summary the model reads from `places.areas` (01's `summary`, `links`), the reaches' `down`, and `home`, in
   `wild.areas` order. (Through step C this is today's `wild.land` dict rebuilt key for key; 01's F-12 compares.)
2. `m = Model(land, Y=clock.year_days(), knobs, off, runs_off)`; `st = m.initial()`; if a river has a running kind,
   `runs.seed(m, st)`.
3. Weather: `Scheduler(climate params, nodes, seed, clock)` (§3.1) where the world has a climate, else the season's means.
4. With the water pack on, bind the fish view (§3.5 item 6) to the bodies `water.bodies` made, so the history's fish-eaters
   draw the bodies down. (Not before step 8 of §4: until then the web's own `stock.fish` runs as today.)
5. `spin_up(m, clock, weather, uniform, years, offset_days, runs_cued, on_year)`.
6. From `on_year`'s yearly snapshots and the draws, derive `history` and `runs.years`; compute the settling measure.
7. Write `wild.state`, `runs`, `history`, `made`.

**Length.** Default 10 years, as today (`HISTORY_YEARS`, marked `calibrate` in the code). The stage **measures** whether that was
enough, in place of asserting it: over the last two windows of `window_years` (5), for each kind with at least one head in the
region, the relative change of the window's mean total; `made.settled.measure` is the largest. Windows of several years because
the small kinds cycle (§2.2) and a single year's total means nothing. The check (E-c3) is kind *design*, level `warn`, with the
bound a definition in `defs` (`SPINUP.settled`, `calibrate`), never tuned to a world; its repair lever is `spinup.extend` (five
more years, up to `SPINUP.most`, both in `defs`), recorded as a repair. Whether 10 is the right default is for the range report
across [[D2-228 Calibrate across a distribution of worlds|D2-228]]'s core worlds to say (E-20): one world's table in §2.2 is not evidence for a default.

**What is kept.**

| Kept | Size (Eelmouth) | Why |
|---|---|---|
| the day-0 state, whole | 53 KB | the engine runs from it; nothing less reproduces day 0 |
| `history`: one event a notable thing | a few KB (tens of events for 10 years) | what a person could remember or a later stage could use: a great freeze, an outbreak that felled a kind in an area, a mast year, a kind gone from or come to an area, each year's runs, a dam built. It is the ecology's part of "one past" ([[Q-45 The generation redesign|Q-45]] decision 4; README §3.4) and what the knowledge stage may draw on (05) |
| `runs.years` | under 1 KB | the fisher's lore reads fields nothing writes today (waters_general: FI6, FI7) |
| **not** the daily or yearly states | (530 KB for ten yearly snapshots) | rebuilt exactly from the statement, key and stage hash (03's cache) when wanted |

Events are read from state differences at year ends and from the draws, by rules in `defs` (an outbreak: a kind's area count
falling by more than the disease's own kill share in its season; gone and came: crossing one head). No event is an invented
story: each names the state fact it was read from (CLAUDE.md, senses: "grounded in state").

**Cost.** 2.2 to 3.2 s a world for the steps (§2.2), once per (land, places, climate, definitions, ecology statement, key), then
a cache hit. Load loses 3.4 to 3.8 s for every wild world, every test that builds one, every `continue`. The 1.3 to 1.6 s of
climate walk disappears at step 11 of §4, when the history takes its own weather stream: `Scheduler(..., seed, clock)` keyed
under `("ecology/wild.populations", "history")` and started at its own day 0, in place of the run's climate 200 years ahead. Same
statistics, no walk, and the run can never meet its own history's weather (fault 14). It changes every wild world's day 0, so it
goes with the release that moves the keys.

**The proposal's open question 1** (is the history worth storing against re-calibrating ecology rules on fixed lands):
recommended yes, both. The state is stored; a rule change gives a new stage hash, so a rebuild re-runs only `ecology` and what
follows on the cached land (seconds a world); the golden worlds show the change; old runs keep their day 0 by hash.

### 3.7 Checks, levers, events, and what other stages read

**Checks** (kind per [[D2-180 The generator's checks in two kinds|D2-180]]; names as `Finding.check`). Bounds are definitions or stated, never set to pass a world (03 rule 7).

| Check | Kind, level | Passes when |
|---|---|---|
| `ecology.refs` (E-c1) | design, refuse | every parcel, body, area and node id named exists in its owning layer; every array in `wild.state` has `len(wild.areas)` entries |
| `ecology.stocks_sane` (E-c2) | design, refuse | every stock has `0 ≤ S ≤ K`, finite; a body with water has `K > 0` unless stated 0; no body's fish also sits on a parcel |
| `ecology.settled` (E-c3) | design, warn; request `spinup.extend` | the settling measure is under `defs.SPINUP.settled` |
| `ecology.none_lost` (E-c4) | design, warn | no kind with suitable land and a non-zero starting density has fewer than one head region-wide at day 0, unless switched off. (The lamprey that died out at world build, waters_general, would have failed here: evidence about the model, [[DV-4 A failed check is evidence|DV-4]]) |
| `ecology.runs_return` (E-c5) | design, warn | every up-run kind whose river reaches the sea has spawners above zero at day 0 |
| `ecology.water_food` (E-c6) | run, report | reports, for each village, the yearly sustainable food from resident fish and shallows (`turnover × K × food`) against the village's need. **No bound here**: [[D2-316 A runs world means a water-only world|D2-316]] and [[D2-348 A water-only village is made able to last the year by|D2-348]] are held by the admission rules (05) on this measure |
| `ecology.fish_one` (E-c7) | design, refuse | summed over a body's areas, the fish view equals the body's `S` (from step 8 of §4) |
| `ecology.dam_declared` (E-c8) | design, refuse | every stock whose `K` differs from its part's value has a `dam` event and a site's `k0` entry for it |

Determinism (same bytes in any process) is 03's test over every stage, not repeated here.

**Levers** (`GenPart.levers`): `spinup.extend` (`wild.populations`; moves `wild.state`, `runs`, `history`, `made`). None for
stocks: a body that cannot carry what a village needs is a fact about the land, and the request goes to its owner, as a
`RepairRequest` to `settlement` ("a water parcel for `<place>` on a body within reach", 04's [[L-14 Clothing|L-14]]; waters_general counted 59 of
167 river villages with no parcel a run can reach) or to `features` (a lake of a stated outcome, 04 §3.2.4). 04 §3.1.4 already
says a "lake big enough to feed forty" is an aim on this stage's stock; the finding that carries it is E-c6's value with the
pin attached.

**Creation-record events** (03 stamps stage and order): `ecology.part` (name, cache hit or built), `ecology.stock` for each body
(`K`, the rule's inputs, origin), `ecology.spinup` (years, steps, weather source, settling measure), `ecology.site` (kind,
candidates, which was drawn), `ecology.dam` (target, before, after), `ecology.legend`, `ecology.extended` (a repair), and each
override's before and after (03's own event).

**What later stages read of this layer:**

- `livelihoods` (05): `present(node) -> set of kinds` (a kind with at least one head in the node's home area or ring,
  `methods._present`) and `sites` by node. A function in `defs/rules/wild/` over `ecology.json`, so 05 needs no model.
- `finish` and the capacity model (03's O15): `parcels.<p>.res` and `waters.<b>` are the stocks `BuiltWorldView` presents as
  `s["parcels"][p]["res"]`; with them the view is "a renaming", as 03 §3.13 says. The view shows a body's fish on its lead
  parcel only, which is what `waters.lead` does today.

### 3.8 Load as a read

**One door for a world file, in the engine, importing only `format` and `defs`:**

```python
# cybertron2/engine/load.py
def open_world(source: str | Path | dict | Built, *, store: Path | None = None) -> World:
    """A built world (a directory, an id, or format.Built) or a legacy world.yaml / spec dict, as a World at day 0."""

def read_built(b: Built) -> World:            # format >= 1 with every layer: a pure read
def read_legacy(spec: dict) -> World:         # format 0: migrations (§3.13), then engine/legacy_seed.py, then the same read
```

**What `World.__init__` keeps** (format conversion; nothing drawn, nothing simulated):

| Kept | Lines today |
|---|---|
| packs, physics merged, calendar, the empty tables, `world_schema` | `:122-138` |
| nodes and parcels as records; `adj` made two-way | `:143-189` less the stocks made there |
| roads: terrain and stretches, ends | `:190-198` |
| buildings, rooms sized from fittings, levels from condition | `:199-205` |
| herds, tags; households; people (frailty, attack and defence are keyed draws at `:318-320`: they move to `people`, 05; until then kept) | `:206-235` |
| claims, field holdings, positions, heads, things, agreements | `:236-279` |
| knowledge and minds from the layer; hooks installed (`AG`, `BL`, `BK`) | `:280-291` |
| water bodies: `s["waters"]` filled from `ecology.waters` | `:293`, changed |
| the wild layer: `s["wild"]` filled from `ecology.wild / sites / legends / runs` | `:294-296`, changed |
| `w.land` built (§3.9) | new |

**What leaves:**

| Leaves | To |
|---|---|
| `FO.seed`, default grass, `spec_unit` scaling, pack and switch filtering of stocks (`:147-160`) | parts `core.woods`, `core.grass`, `core.stated`; the scaling to migration m2 |
| `WA.seed`'s summing; `WA.link`'s aliasing | `water.bodies`; §3.11 |
| `WL.seed` whole (`wild.py:86-130`) | `wild.*` parts; hens and methods to 05; `hunt the wild` to migration m3 |
| `seed_shallows`, `willow.seed` (`:298-299`) | `water.shallows`, `water.willow` |
| `renamed` (`:89-102, :121`) | migration m1 |
| `_fit_seed_free` (`:360-379`) and the default herd of 6 cows (`:209`) | 05 (holdings); kept until then |

**A legacy file still loads** (130 hand-made files and most tests depend on it; research 02, "what to keep"). `read_legacy`
applies the migrations, then runs exactly the code that left `__init__`, moved to `engine/legacy_seed.py`, calling the same pure
functions the stage's parts call (`spin_up`, `forests.seed`, `niche`, the shallows and willow rules), then reads. So there is
one implementation of every rule and two callers, and a legacy world's day 0 is what it is today. `World(spec)` stays as a
name that calls `read_legacy` for a dict with no `format` key, so the 128 call sites in 74 files (grep `World(`, *checked*) do
not change. `legacy_seed.py` imports `engine` and `defs` only; it is engine code that finishes an old recipe, on 03's
allow-list by name, and it is deleted when the last legacy file has a statement (world_as_built §8).

**Differs from the proposal §7** ("old worlds without these layers are built through the pipeline once, not finished at every
load"): that is the end state. Until every script is retired the engine cannot import the generator (03 §3.14) and tests cannot
wait for a build, so the legacy finish stays in the engine, isolated and named, with the spin-up cached on disk by the hash of
its inputs (`<store>/legacy_spinup/<sha>.json`: 3.8 s once a world, then 0.05 s). The cache is an optimisation only; a miss
recomputes the same bytes.

**Refusals at load** (each by name; 01 §3.3 fixes what `format.read` checks before the engine sees a world):

1. an unknown or newer `manifest.format`: refused. An older one: migrated if a migration is registered (§3.13), else refused
   with "rebuild this world from its statement";
2. a stage the engine needs with status `absent` and no declared rule for it (§3.3);
3. the definitions hash: the engine computes 03's `defs` hash (not `frozen_tables()`: 03 §2.5 found 35 of its 91 tables hold
   functions and hash differently per process) and compares with `manifest.definitions`. **On a difference at a run's start:**
   re-admit and warn, as 03 §3.16 designs (`stamp_ok` fails, `admit` runs under this engine, the run records the stale stamp and
   the tables that differ). **Differs from 01 §3.3** (refuse unless `--definitions-differ`): a definitions change is the common
   case after any engine commit, and decision 2's answer to it is a rebuild, which a run should prompt, not require. **On resume,
   replay and `continue`:** refused, since the run already began under other definitions (§3.14);
4. `admission`: 03 §3.16, unchanged.

### 3.9 `World.land`

```python
# cybertron2/engine/land.py        (imports format and defs; no other engine module)
class Land:
    """The fixed land of one world: read-only, outside World.s, never journalled, never in a checkpoint."""
    id: str | None                    # the built world's id; for a legacy world, sha over the canonical JSON of what is below
    cells_sha: str | None             # land/cells.npz; None when the world has no land
    nodes: Mapping[str, NodeLand]     # xy_km | None, elevation_m | None, rain_mm, temp_c, sea_km, exposure, positions: "land" | "invented: ..."
    parcels: Mapping[str, ParcelLand] # km2, n_cells, the static `land` block, terrain, soil, water (a body id), band, adj kinds
    areas: Mapping[str, AreaLand]     # kind, node, settled, summary, bodies {id: share}
    area_order: tuple[str, ...]       # ecology.wild.areas
    links: tuple[tuple[str, str, float], ...]
    bodies: Mapping[str, BodyLand]    # 04's facts: kind, km2, length_km, width_m, depth_*, level_m, down, up, temp_c; reach: {node: [via]}
    roads: Mapping[str, RoadLand]     # cells, stretch_ends, hours, fords
    def cells(self, name: str) -> np.ndarray: ...      # lazy; the npz is opened on first use; arrays not writeable
    def cells_of(self, kind: str, id: str) -> np.ndarray: ...   # from the rasters

    @classmethod
    def from_built(cls, b: Built) -> "Land": ...
    @classmethod
    def from_spec(cls, spec: dict) -> "Land": ...      # a legacy world: nodes' xy, elevation, rain_mm; parcels' land; wild.land
```

- `World.__init__` sets `self.land` and `s["land"] = {"id": ..., "cells": ...}`: **two short strings in state**, so every
  checkpoint names the land it stands on and a restored state can be checked against the land in hand. Nothing else of the land
  is in `s`.
- **What moves out of `s`:** `s["wild"]["land"]` (38 to 94 KB) to `land.areas / links / bodies`; the static fields of
  `s["waters"][b]` (`kind`, `parcels`, `areas`) to `land.bodies`. `s["parcels"][p]["land"]` (the static block, [[D4-112 The land's base fertility, multiplicative|D4-112]]) moves in
  a later step of its own (§4 step 6b): it is small, and seven readers take `land.river` from the parcel (research 02 §3.1).
- **What moves in from `w.spec`:** node `xy`, `elevation`, `rain_mm`. `here._heading` (`here.py:101-103`) reads
  `w.land.nodes[n].xy_km`; `climate._heights`, `_distances` and `:113` read `w.land.nodes` (04's [[L-18 An institution's stamp on coin|L-18]] then reads the profile).
  The multidimensional scaling for a world with no positions (`climate.py:87-104`) is computed once in `Land.from_spec`, stored
  as `positions: "invented: mds of road days"`, and read; 04 §3.3 does the same at build. **`_heading` returns `''` for invented
  positions**: a direction no one stated must not be told to a person as a fact (README §5a).
- **The heading bug's own fix is E-1 and does not wait for any of this:** `Land.from_spec` with only `nodes`, and the one-line
  change in `here.py`. It changes prompts where two ways from a place share a name (`here.py:92-98`), not state.
- **Readers of the old paths:** 18 lines of `engine/wild.py` read the wild layer's `land` (grep), plus `wild/methods.py`,
  `wild/water.py`, three scripts. They change to `w.land`. A test (03's O11, `engine/reads.py`) lists the engine's reads of the
  land so a new one is declared.
- **The run's changes on top** ([[D2-208 The world keeps the land it runs on|D2-208]]; land_kept.md item 3). The land object never changes. What a run changes is already in
  state as parcel fields written by primitives (`cover`, `was`, `clearing`, works, a dam's `K`). So "the land at any day" is
  `w.land` plus `s`, and the missing piece is that **derived habitat must read both**:

```python
# cybertron2/engine/wild.py
def habitat(w) -> dict:
    """The area summaries the model reads: w.land.areas, with each settled home area's cover and ecosystem re-summed from its
    parcels' current cover in s (km2 from w.land.parcels[p].km2), as wild/areas.py:79-85 sums them at the world's making."""
```

  `model(w)` builds from `habitat(w)`; an after-hook on `set` with `field == "cover"` on a parcel drops the cached model and
  the next night rebuilds it (about a millisecond). It is a function of state, so replay is exact. A cleared wood then loses
  its deer over the following seasons by the model's own dynamics; nothing is forced. Ring and wild areas cannot change today
  (no act reaches them: [[L-33 Growth to towns fixed nodes, faster edges, reach by place|L-33]], [[L-104 MAJOR the descendants benchmark|L-104]], [[L-153 Clearing a plot at a time|L-153]]), and when one can, its change is a primitive on an area or on cells and `habitat`
  gains a term. This is fault 4's fix (E-13), a behaviour change only in runs where a cover changes.

### 3.10 Typed primitives for the ecology

`set_wild(path, value)` stays only for the small tables that are records by key; the state's arrays stop travelling through it.
Each primitive returns a short result, never its argument (fault 7's doubling).

| Primitive | Arguments | Replaces (`engine/wild.py`) | Journal holds |
|---|---|---|---|
| `wild_night` | `day`, `inputs: {scale, real crops and stores by node, lent carrion}`; applied by running `EC.step` on state | `:160` `set_wild(["state"], st)` | the inputs the step cannot rederive, and as result `{sha of the new state, totals by kind, deaths by cause, mast, events}`: about 1 KB against 46 KB |
| `wild_take` | `kind`, `area`, `n`, `how` (hunt, snare, den, raid answered) | `:1094`, `:2631` (a whole `pop[k]` array) | who took how many of what, where: the land's change said as goods' changes are |
| `wild_mark` | `table` (`wounded`, `wary`, `pressure`, `loads.level`), `kind`, `area`, `value` | `:392`, `:2557`, `:2795` | one cell |
| `wild_carrion` | `area`, `delta` | `:2652` | one number |
| `run_night` | `day`, `inputs: {stops, iced, flow}`; applied by `runs.advance` | `:3379`, `:3383` | inputs and a summary (pulses moved, taken, spawned) |
| `run_take` | `kind`, `stretch`, `n` | `:2633`, `:3535` (the whole pulse list) | one take |
| `wild_site` | `site`, `fields` | `:851` (all sites), `:905` | one site's change |
| `wild_group` | `group`, `fields` or `None` | `:2238` (all groups), `:2595` | one group |
| `wild_legend` | `kind`, `fields` | `:2585` | one record |
| `body_draw`, `body_add`, `body_set` | `body`, `key`, `qty` or `fields` | `draw`, `add_res`, `set_res` reaching a body through an aliased parcel | §3.11 |
| `set_wild` (kept, restricted) | `path` whose first key is in `{guard, watch, shut, hits, eaten, traces, river, wary_seen}` and the two records `LEFT_OUT`, `OWL` name; any other path raises | `:196, :287, :289, :370, :2233, :2236, :2240, :2264, :2638, :2836, :2934, :2975` | as today (small) |

- **`wild_night` and `run_night` journal inputs and a digest, not the result,** because the step is a pure function of state,
  land, weather and keyed draws (`ecology.py`'s docstring), and the checkpoint already holds the result. Replay recomputes and
  compares the digest at the primitive, which localises a mismatch to the night's step where today it surfaces only at the
  checkpoint. `night` no longer deep-copies the state and writes it back whole; the primitive steps it in place.
- **Seams** ([[D2-244 The engine's reworking into feature packages|D2-244]]): these are the `wild` unit's primitives (and `body_*` the `water` unit's), registered beside the unit's
  code, the `primitives=` slot of feature_packages.md §4.2. `world.py`'s `PRIMITIVES` table gains their names by registration
  from `engine/wild.py` and `engine/waters.py`, not by new functions in `world.py` (one of the six files that cut will split,
  feature_packages §9.1). `place_of` for an area or a body: the node of `land.areas[a].node`, or the acting node for a body in
  its reach (§3.11).
- The state under `s["wild"]["state"]` keeps its shape in this step: the change is in how it is written. `schema.FIELDS` gains
  declared keys for `wild` and `waters` (research 02: "the parts of the state that describe the land are the unversioned
  parts"), under [[D4-100 The world record's shape is declared and versioned|D4-100]]'s rule.

### 3.11 Water bodies in state, and acting on one: both options

**Common to both** (E-10; no behaviour change beyond the fish unit of §3.5):

```
s["waters"][body] = {"fish": {"S", "K", "r", "renewal", ...}, "ice": ..., "level": ...}     # stocks and changing facts only
w.land.bodies[body] = kind, km2, length_km, depth, down, up, parcels (derived), reach        # static
```

- **No aliasing.** A parcel on a body holds no `res["fish"]`. One resolver, `waters.stock(w, parcel, key) -> (holder, record)`,
  answers "this parcel's `fish`" with the body's record; `p_draw`, `p_set_res`, `p_add_res` call it and, for a body's stock,
  record the body in the change (`body_draw` and the like, called within). `WA.link`, `WA.lead`, `night._grow`'s "renewed once"
  guard and `_dam`'s `id(r) in seen` go. Readers that iterate `par["res"]` for fish (the capacity model, `Here`'s stock lines,
  signs) go through `waters.stocks_at(w, parcel)`, which yields the parcel's own stocks and its body's. A grep-driven change;
  the test is that the day-N state of every golden world is equal with `fish` read through the resolver.
- A body no parcel touches is still in state with its stock (Eelmouth: 47, not 1), because the food web draws on it (§3.5 item
  6). It is simply not reachable by people under option A.
- The river's level and ice become a body's changing facts when they are built ([[L-114 The river high or in spate as a sign|L-114]] waits on "the flow level being kept in
  state"; this is where it will be kept). Not designed here.

**Option A: through a parcel only.** People act on a body from a water parcel that points at it (`land.parcels[p].water`).
Nothing in verbs, prompts or perception changes. A village's access to a lake is 04's shore strip (§3.4.3, [[L-14 Clothing|L-14]]; its open
question 10): Meresby holds a few hectares of shore pointing at the whole mere, and the mere's 29,900 kg is fished from there.
The lake world's failure (38.74: the mere in the ring, out of reach) is then a **settlement** check: "a place stated on a lake
holds a parcel on it", repaired by 04's lever, not by the engine.

**Option B: from any place that reaches it.** A body has a reach list, made by `settlement` (it owns places and their links)
and stored on the body's place facts: `reach: {node: [{"via": "parcel:…" | "area:ring:…", "units": 1}]}`, a body being in a
node's reach when its cells lie within the node's home or ring. Then:

1. A technique whose `at` names water (`TECHNIQUES[t]["at"]`) resolves against `waters.reachable(w, node)` as well as the
   node's water parcels. The act names the body by its name (`fish at the Mere`), and where `via` is the ring it costs the
   walk in units, the way the hunt's range does (`wild.py:2272-2283`, `_reach`).
2. `place_of(("body", b))` for the place check in `World.apply` (`world.py:487-489`): the acting node, if the body's reach has
   it; else `PlaceError`.
3. Things set in the water (a trap, a net, a weir) need a spot. Under B they hold `{"node", "parcel": None, "body": b}`:
   `containers` and `buildings` gain `body` (a `WORLD_SCHEMA` bump), `things.spot_of` and c2viz's placing gain a case, and
   weirs stay parcel-bound (they are buildings on a bank).
4. `Here` lists the waters in reach with their signs (`fish rising`, ice); the senses guide's checklist applies to each
   (`docs/cybertron2/guides/senses.md`): a sign of a body is grounded in the body's state and shown only to those at a place
   that reaches it.
5. Claims on a body, or on a stretch of its shore, are **not** designed here (a body has no holder today; a parcel on it has).
   Under B an unowned mere is a commons by construction. That is a design consequence Zach should see before choosing B
   (scenario_design.md: leverage and dependence): under A the shore parcel's holder controls access; under B nobody does.

**Recommendation.** Build the common part and A first: it is the smaller change, it is what [[D2-229 One fish stock per water body|D2-229]] as written needs ("fished
from every water parcel on it"), and with 04's shore strip it already makes the mere fishable. B is the right model for a body
no village's parcels touch (a tarn in the ring, the sea off a strand) and for forays ([[L-105 Forays as their own track|L-105]]); it should follow the load split, as
[[QV-12 The generator redesign's ten decisions|QV-12]]'s recommendation says, and be decided together with the claims question in item 5. Under A, 04's [[L-14 Clothing|L-14]] is required; under
B it becomes optional and the `reach` list required.

### 3.12 The format version at load, and `WORLD_SCHEMA`

- **The world format** (01's `format.FORMAT`): read in `open_world` and refused or migrated as §3.8 says. A legacy file with no
  `format` key is format 0 by definition, the one version that is "known and absent".
- **`WORLD_SCHEMA`** (the shape of `s`; [[D4-100 The world record's shape is declared and versioned|D4-100]]): 01's F-9 adds the comparison on resume and `continue`; this document fixes
  what happens. `engine/schema.py` gains `MIGRATIONS: dict[int, Callable[[dict, Land], dict]]`, a step from version `n` to
  `n + 1` of a **state**. On `continue` and `resume_last` a checkpoint older than the code is stepped forward if every step
  exists, else refused naming the version and the engine tag the run began under. Replay and resume-from-start are never
  migrated: they rebuild day 0 and compare, which is promised only within one code version (spec/record/execution.md:44), so a
  schema difference refuses them outright with the tag to check out.
- The steps this document needs are few and mechanical: 15 → 16 (`s["wild"]["land"]` and the bodies' static fields out,
  `s["land"]` in; §3.9), 16 → 17 (fish off parcels onto bodies only; §3.11), 17 → 18 (`body` on containers, option B only). Each
  is a line in spec/core/world_schema.md and a new fingerprint, as the rule already asks.

### 3.13 Migrations for old world files

```python
# cybertron2/format/legacy.py      (03 names the module; shared: the generator's decompose and the engine's read_legacy both call it)
@dataclass(frozen=True)
class Migration:
    id: str            # "m1-techniques-renamed"
    since: str         # the decision or commit that made it necessary
    applies: Callable[[dict], bool]
    apply: Callable[[dict], dict]      # a world dict in, a world dict out; pure; never in place
    says: str          # one line for the manifest and the run's first lines

MIGRATIONS: tuple[Migration, ...] = (m1, m2, m3)      # ordered; applied in order; each idempotent
def migrate_legacy(spec: dict) -> tuple[dict, list[str]]: ...     # the world and the ids applied
```

| Id | Does | Today |
|---|---|---|
| `m1-techniques-renamed` | in each agent's `knows` and `aware_of`, `drive` → `hunting drive` (`RENAMED_TECHNIQUES`) | `world.py:89-102`, on every load, in place |
| `m2-stock-units` | every stated stock times its `spec_unit` (game ×2.5, [[D2-261 The older generic game stocks are counted in the new meat unit|D2-261]]; wood ×9.6 and young, dead ×6, [[D2-288 Bulk goods are counted in handling units of a stated weight and every…|D2-288]]), and the file marked `stock_units: goods` so it is never applied twice | `world.py:84-86, :150`; `forests.py:34`; on every load |
| `m3-hunt-the-wild` | with the wild pack, each person who knows `hunt` also knows `hunt the wild` ([[D2-204 People answer the wild by general methods, not a technique per kind|D2-204]]) | `wild.py:120-122`, at load |
| `m4-parcel-fish-to-body` | a parcel's stated `fish` summed onto its body (`K`, `S`; the rest from the largest), in goods, then to kg by `FISH.kg_per_good` | `waters.py:24-48`, at load |

- The ids applied are recorded where a reader looks: `manifest.migrations` for a built world made by decomposing an old file
  (01), and for a legacy run the journal's `world` meta and the run's first lines ("world: legacy file, migrated: m1, m2").
- They are kept **only while a world still in use needs them** (proposal §7; decision 2: rebuild is the answer). A new rename
  is a new `Migration`, never a line in `World.__init__`.
- [[D2-314 The eleven act shapes are the verb list|D2-314]]'s promise that "old worlds keep the 38" techniques has no mechanism today (README §5a). With the definitions hash in
  the manifest it has one: an old built world names the definitions it was made under, and the load says which tables differ.
  Whether the engine should carry old definitions to honour the promise is a question for Zach (§6, question 8), not something
  a migration can do.

### 3.14 The run names its world, and refuses another

01 §3.12 owns the record (`world/` in the run directory, `run.json: world`, the journal's `world` meta, `keep_world`). This
document fixes the engine's behaviour around it.

| Mode | Today | Design |
|---|---|---|
| start | `World(spec)`; `keep_land` copies the cells if beside the file | `open_world(...)`; `keep_world`; meta `world = {id, format, definitions, land: {id, cells_sha}, migrations, day0_sha}` where `day0_sha` is the hash of `s` as loaded |
| resume, replay | `World(spec)` from the journal's spec, under today's code; hash of the land never compared (`run.py:949-950`) | `open_world(run/world)`: the world's id is recomputed from its files (`format.read`) and must equal meta's; `day0_sha` must equal the loaded state's hash. A different id, a missing `world/`, or a different day 0 is **refused**, each with its own message (land_kept.md item 4) |
| `continue`, `resume_last` | `World(spec)` built and its state replaced (`run.py:939-945`) | `open_world` reads (0.05 s, no spin-up), the state is restored, and `s["land"]["id"]` in the checkpoint must equal `w.land.id` |
| a legacy run (no `world/`) | as above | as today, plus: the legacy land's id (`Land.from_spec`) and, where `land.npz` was kept, its sha256 are compared with `run.json`'s and meta's; a difference is refused |
| fork | copies the journal | copies `world/` (or links it); the fork's meta names the same world id |

- `day0_sha` is the cheap guard against the engine's **read** drifting: the world's bytes can be equal and the state still
  differ if `World.__init__`'s conversion changed. It is what "replay within one code version" silently relied on.
- **A pinned run does not resume under another engine.** Where the journal's provenance carries an `engine-runs-*` tag and the
  code in hand is not at it (01's `engine_sha` differs), `resume` refuses unless `--engine-changed "<reason>"` is given, and
  the reason is written to the new segment. Today it prints and goes on (`journal.py:126-128`).
- The definitions: `frozen_tables()` keeps being written to the journal for readers, but its hash is not the check (03 §2.5);
  the check is 03's definitions hash in meta `world.definitions` against the engine's.

### 3.15 Feature seams ([[D2-244 The engine's reworking into feature packages|D2-244]]) and the stable engine ([[W-111 Priority thread a|W-111]])

**Seams.** Read against feature_packages.md §9 and §10. Each change above is one unit's, listed with its data, state,
primitives, process and signs, so the later cut moves it whole:

| Unit | Data | State | Primitives | Process | Generation |
|---|---|---|---|---|---|
| land (core) | none | `s["land"]` (two ids); `w.land` | none | none | 04's stages |
| wild | `defs/wild/` | `s["wild"]` | `wild_*`, `run_*` | `wild.night` | `wild.populations`, `wild.plants`, `wild.sites`, `wild.legends` |
| water | `defs/wild/waters.py` (`kg_ha`, `WATER_RICHNESS`, `FISH`), `SHALLOWS`, `WILLOW` | `s["waters"]` | `body_*` | renewal `threshold`; the exchange term | `water.bodies`, `water.shallows`, `water.willow` |
| forests, grazing | `FORESTS`, `physics.cattle` | parcel `res` | none new | none new | `core.woods`, `core.grass` |

- New code goes in new modules (`engine/load.py`, `engine/land.py`, `engine/legacy_seed.py`, `defs/rules/wild/spinup.py`,
  `wild/gen.py`); `world.py` only loses lines. That is §9.1's "small steps on main, not a long branch" and keeps out of the way
  of the six files the cut will split.
- The parts table of §3.2 is feature_packages phase 1's `seed` registry for these units, built early; `habitat(w)` is §2.6's
  bridge between the two grids written once, under working assumption (a) (cells as the base space).
- Not done here: populations in one form (§2.3 there), layers first-class. `waters` as a population on a body is a step toward
  both and commits to neither.

**The stable engine.** `engine-runs-1` is not yet pushed ([[W-111 Priority thread a|W-111]]'s next step is Zach's; `git tag` shows only
`archive/cybertron1-inherited`, *checked*). The rules this document's work keeps to:

1. **Nothing here lands before the tag**, and the maintenance branch cut from it takes none of it. A pinned experiment runs
   the tag's code on its own world files and is untouched by definition.
2. **Every step in §4 is classed** as state-identical (the day-N state of the experiment worlds, World 0b's arms and Eelmouth,
   hashes equal before and after on a recorded bot run), shape-changing (state equal under a declared transform, `WORLD_SCHEMA`
   bumped), or behaviour-changing. The class is in the commit and in the step's test.
3. **A later tag** (`engine-runs-2`) may take state-identical steps without invalidating anything, and says so. It takes a
   shape-changing or behaviour-changing step only with the list of runs it invalidates (stable_engine_for_runs.md §6): for a
   shape change, runs in flight cannot be resumed across it except by `continue` through §3.12's state migration; for a
   behaviour change (fish in one unit, clearing reaching habitat, the history's weather), every comparison must sit wholly on
   one side.
4. **A run cannot cross a tag silently** (§3.14's refusal).
5. **The experiment worlds keep their day 0** across the load split: they are legacy files, `read_legacy` gives today's state
   (the equivalence test of §5), and when they are rebuilt from statements they are new worlds with new ids, by decision 2.

## 4. From today to the design

"Identical" means: for every golden statement (03) and the legacy files a test loads, the day-0 state's hash, and on the
experiment worlds the state after a recorded two-day bot run, equal before and after.

| # | Step | Items | State | If not identical, what changes and how it is shown |
|---|---|---|---|---|
| 1 | `Land.from_spec` for nodes only; `_heading` and the climate read it | E-1 | identical | prompts gain a heading where two ways share a name; shown by the prompt snapshot's diff on a world that has such ways (`water/runs.yaml`, per the README) |
| 2 | The spin-up, weather and draws as pure functions; the engine calls them | E-2, E-3 | identical | |
| 3 | The ecology parts (key scheme 1), `ecology.json` written by the stage; the engine still seeds at load; the test compares the two | E-4, E-5 | identical | the comparison **is** the proof: stage output equals load output, field for field |
| 4 | `engine/load.py`; `read_built` reads the layer; the seed code moves to `legacy_seed.py`; `open_world` | E-6, E-7 | identical | load time falls (3.8 s → about 0.05 s for a built world; legacy with a warm cache the same) |
| 5 | Format refusals, migrations m1 to m3 as a list, `day0_sha`, refusal on resume and on a tag change | E-8, E-9, E-18 | identical | worlds and runs that were accepted silently and are now refused are listed as findings ([[DV-4 A failed check is evidence|DV-4]]) |
| 6 | The land out of `s` (`WORLD_SCHEMA` 16); 6b the parcel's `land` block | E-11 | **shape** | a transform `as_15(s, land)` restores the old shape; the test is `as_15(new) == old` on every golden world at day 0 and after the bot run. Checkpoints shrink by the land (11% raw on Eelmouth) |
| 7 | Typed wild primitives | E-12 | identical | the journal's `changes` differ (journal `SCHEMA` 2): on the two-day run, 203 KB of `set_wild` arguments and results become a few KB. Old journals replay as before (replay compares checkpoints, not changes) |
| 8 | Fish in one unit; bodies hold stocks, no alias (option A) | E-10, E-14, E-15 | **behaviour** (`WORLD_SCHEMA` 17, generator release) | every water world's fish change. Shown by the range report over the waters sweep's worlds (51 generated worlds, 296 villages, [[W-108 The waters calibrated across many generated environments|W-108]]): per village, the year's food from resident fish and shallows before and after against need; and by E-c6 on the golden worlds |
| 9 | Clearing reaches habitat | E-13 | **behaviour**, only where a cover changes | a test world with a wood felled: the home area's wood share and its deer before and after over two years |
| 10 | Reaches from the river (R2), if decided: the runs' net on reaches, the exchange term | E-17 | **behaviour** | every run's timing and size; the sweep's tables (villages reached, years with no run) before and after |
| 11 | Key scheme 2 for the parts; the history's own weather stream; the settling measure and `spinup.extend` | E-16, E-19 | **behaviour** (generator release) | every wild world's day 0 moves. The range report: each kind's day-0 total across [[D2-228 Calibrate across a distribution of worlds|D2-228]]'s core worlds before and after; a single world's change says nothing (03 step 10) |
| 12 | Option B, if decided | E-21 | **shape and behaviour** (`WORLD_SCHEMA` 18) | new acts appear to people in reach of a body; the interface coverage test ([[W-109 The prompt's interface restored|W-109]]) extended to them |
| 13 | New ids through the engine's read | 01's F-14 | not identical | 01's id map test |

Steps 1 to 5 and 7 change no state and can go into a pinned tag. Step 3 is what unblocks 03's O15; step 4 is what 01's F-14
waits on.

## 5. Tests and acceptance

Written before the build. Golden statements are 03's; **held-out** here means two statements never loaded while building this
(one on a big river with a lake, one hand-made with water parcels and no land), on seeds 1 to 5, and the waters sweep's 51
worlds for anything about fish. No bound below is set so that one world passes.

| Test | Passes when |
|---|---|
| T1 spin-up equality | for every wild world a test loads, `spin_up(...)` called with a `Clock`, the climate scheduler and the legacy keys gives a state byte-equal (canonical JSON) to `WL.seed`'s at the commit before E-2 |
| T2 stage equals load | for every golden and held-out statement, each of `ecology.json`'s sections equals the corresponding part of the state `World(compiled world.yaml)` builds today: every parcel's `res`, `waters`, `wild.state`, `sites`, `legends` |
| T3 read equals legacy | `read_built(b).s` equals `read_legacy(compile(b)).s` on every golden and held-out world; and `World(spec).s` after E-6 equals it before, for every legacy file under `cybertron2/specs/` that builds today |
| T4 no `World` in the stage | the import test (03 §3.14) finds no engine import in `wild/gen.py`, `defs/rules/wild/`, `gen/stages/ecology_core.py`; the purity guard (03 §3.4) sees no `World` constructed during `ecology` |
| T5 parts independent | with the water pack off, the bytes of every other part's section are unchanged; with `wild.sites` off, only `sites` and the dam's three declared fields differ (03's O16 test, on real parts) |
| T6 load is a read | a counter on `ecology.step`, `forests.seed`, `niche` and every keyed draw reads zero during `read_built`; load of a built Eelmouth takes under a tenth of the legacy load (a ratio, not a time) |
| T7 land out of state | no checkpoint of a new run holds an area summary; `as_15(s, w.land)` equals the old state at day 0 and after two days; `_heading` gives the compass direction between two nodes with stated positions and `''` for invented ones |
| T8 refusals | each refused with its own message: an unknown format; a missing layer; the wild pack on with no land and no `ecology: none`; a resume with a changed `world/`; a resume with a missing `world/`; a `continue` whose checkpoint names another land; a `WORLD_SCHEMA` the code has no step for; a tagged run resumed off its tag without the flag |
| T9 migrations | each migration is idempotent and pure (input unchanged); the three old water worlds and one pre-rename world load to today's state; the applied ids are in the run's meta |
| T10 primitives | after E-12, the day-N states are equal to before; `set_wild` with a path under `state` raises; replay of a new journal compares `wild_night`'s digest and a deliberately corrupted step is reported at that primitive |
| T11 fish conservation | over a ten-year run with no people on each sweep world, for every body: `S` at the end equals `S` at the start plus growth minus what the web ate (the journal's `body_draw` sums), within rounding; the fish view summed over a body's areas equals its `S` every night (E-c7) |
| T12 fish scale with the water | across the sweep's bodies, `K` is monotone in `water_km2` within a zone (today's correlation of stock with reach length is −0.07, waters_general) and no body's `K` is a constant shared by bodies of different size |
| T13 clearing | on a held-out world, felling a home wood to scrub lowers that area's wood share the same night and, with no other change, its woodland kinds over the following two years; an untouched world's states are equal to before E-13 |
| T14 settling is measured, not assumed | `made.settled` is written for every world; on [[D2-228 Calibrate across a distribution of worlds|D2-228]]'s core worlds the report lists the measure at 5, 10 and 20 years. The test asserts the measure exists and that `spinup.extend` lowers it or is refused at `SPINUP.most`; it asserts no value |
| T15 the reach grain | (if R2) on the sweep's worlds every river village's parcel points at a reach that exists; a run reaches every village on a running river that R1 reached, each exception named |

**Acceptance for part A:** T1 to T5 and T11 to T14 on golden and held-out worlds; a generated water world built with no script
holds fish on every body ([[OV-6 Seed each water body's resident fish at a world's making in the wild…|OV-6]]'s aim, met at build); E-c4 and E-c5 report nothing on the sweep's worlds, or each report is an
open finding with an owner. **For part B:** T3, T6 to T10; a two-day bot run of Eelmouth replays with no mismatch; `continue`
on a wild world starts without a spin-up; World 0b's arms and Eelmouth give equal day-N states across steps 1 to 5 and 7.

## 6. Open questions

| # | Question | Recommended default | Waits on |
|---|---|---|---|
| 1 | What a reach is (04's question 1): the village's home and ring (R1, [[D2-222 The environment's places|D2-222]] as built) or cut from the river (R2)? | not taken by default; build the grain-agnostic stock first, R1's net unchanged; R2 with E-17 if Zach chooses it | Zach (it re-reads [[D2-222 The environment's places|D2-222]] and [[D2-229 One fish stock per water body|D2-229]]'s "per reach"); 37.2 |
| 2 | People acting on a body from any place that reaches it ([[QV-12 The generator redesign's ten decisions|QV-12]] point 7)? | A now, B after the load split, decided with whether a body can be held (§3.11 item 5) | Zach |
| 3 | Fish in kg with extraction as the limit: is [[D2-316 A runs world means a water-only world|D2-316]] ("not enough alone") to be held by catch rates and gear, or by `WATER_RICHNESS` under 1? | by catch rates; `WATER_RICHNESS` 1.0 until the sweep says otherwise | Zach; [[W-108 The waters calibrated across many generated environments|W-108]]'s calibration (37.2) |
| 4 | Spin-up length | 10 years, measured per world, extended by repair; revisit the default from E-20's report | E-20 |
| 5 | The history on its own weather stream (not the run's climate 200 years on) | yes, at step 11 | none; it rides the key-scheme release |
| 6 | A definitions mismatch at a run's start: refuse (01) or re-admit and warn (03)? | re-admit and warn at start; refuse on resume | Zach; 01 and 03 to agree |
| 7 | Does the wild pack on a world with no land refuse (here) or run empty (today)? | refuse unless `ecology: none` is stated | Zach (decision 4); README §6 question 4 |
| 8 | [[D2-314 The eleven act shapes are the verb list|D2-314]]'s "old worlds keep the 38": should the engine carry old definitions for old built worlds? | no; an old world names its definitions and is rebuilt (decision 2); the promise is restated as "old runs keep their record" | Zach |
| 9 | Is `history` only the ecology's, or the first part of one past ([[Q-45 The generation redesign|Q-45]] decision 4)? | the ecology's own events in the shape a shared past could take (`year`, `kind`, `where`); nothing else assumed | [[Q-45 The generation redesign|Q-45]] |
| 10 | The static parcel `land` block: out of `s` (step 6b) or left? | out, in its own step after the land | 03's O11 (the engine's declared reads) |
| 11 | Should `continue` across a `WORLD_SCHEMA` step be allowed at all for a pinned experiment? | no: `continue` already makes no replay claim, but a pinned run should stay on its tag | Zach; session stable |
| 12 | Hens, the default herd, frailty draws: when do they leave the load? | with 05's holdings and people parts; `ecology.json: stores` carries hens until then | 05 |

## 7. Work items

Owner sessions as 00 names them: **37.4** engine and ecology, **37.2** land and generator stages (and the waters' calibration,
[[D2-228 Calibrate across a distribution of worlds|D2-228]]), **c2viz** the orchestrator and format seam. F, O, L, P: items of 01, 03, 04, 05. All engine items land after the
`engine-runs-1` tag (§3.15).

| Id | Goal | Files | Size | Owner | Depends on | Acceptance |
|---|---|---|---|---|---|---|
| E-1 | The road heading: `Land.from_spec` (nodes), `_heading` and the climate read `w.land`; no heading from invented positions | `engine/land.py` (new), `engine/here.py:101-103`, `engine/climate.py:55-57, :70-72, :113` | S | 37.4 | none | T7's heading part; day-0 states equal |
| E-2 | The spin-up, the day's draws and the wild's weather as pure functions with a `Clock`; the engine's wrappers call them | `defs/rules/wild/spinup.py` (new; `wild/spinup.py` until O19), `engine/wild.py:36-116` | M | 37.4 | none | T1 |
| E-3 | The climate scheduler constructible without a `World` | `defs/rules/climate.py` (new), `engine/climate.py:39-138, :180-189` | M | 37.4 | E-1; [[L-17 Aims (cybertron 1's goals, edited)|L-17]] for the layer it will read | the scheduler's `env` equals `CL.env` for every node and 400 days on four climate worlds; T1 with it |
| E-4 | The ecology parts for stocks: `core.woods`, `core.stated`, `core.grass`, `water.shallows`, `water.willow`, `wild.plants`, on parcel records (pure `K` rules split from their `w`-taking wrappers) | `gen/stages/ecology_core.py`, `wild/gen.py` (new), `wild/water.py:57-102`, `wild/willow.py:27-49`, `engine/wild.py:477-496`, `engine/forests.py` | M | 37.4 | O16 (`GenPart`), F-2, F-4 (layers) | T2 for `parcels`; T5 |
| E-5 | The parts `wild.populations`, `wild.sites` (with the dam's declared edits), `wild.legends`, `water.bodies` as today's summing (scheme 1); `ecology.json` written; the checks E-c1, E-c2, E-c8 | `wild/gen.py`, `engine/wild.py:698-768, :1194-1211`, `engine/waters.py:24-48` | M | 37.4 | E-2, E-3, E-4, [[L-11 Fences, hedges and walls for herds|L-11]] (areas), [[L-6 Overlapping fuse events in depth|L-6]] (bodies) | T2 whole; T4 |
| E-6 | `engine/load.py`: `open_world`, `read_built`; `World.__init__` reads the ecology layer; the seed code moved to `engine/legacy_seed.py` with a disk cache for the legacy spin-up; `World(spec)` kept as a name | `engine/load.py`, `engine/legacy_seed.py` (new), `engine/world.py:119-299`, `engine/wild.py:86-130`, `engine/run.py:938` | L | 37.4 | E-5, F-4 | T3, T6; unblocks O15 and F-14 |
| E-7 | `present(node)` and sites by node as a `defs` rule over `ecology.json`; the plan order `ecology` before `livelihoods` | `defs/rules/wild/present.py`, `gen/plan.py` (reads only) | S | 37.4 with c2viz | E-5; O13, 05 | 05's methods part gives today's methods on the golden worlds |
| E-8 | The format version read at load; refusals of §3.8; the wild pack with no land refused unless stated | `engine/load.py`, `format/` (01) | S | 37.4 | E-6, F-2 | T8 (format parts) |
| E-9 | Migrations m1 to m4 as an ordered list, recorded; `renamed`, `spec_unit` at load and the `hunt` copy removed from the engine's path | `format/legacy.py`, `engine/world.py:84-102`, `engine/wild.py:120-122`, `engine/forests.py:34` | S | 37.4 | E-6 | T9 |
| E-10 | Bodies in state without aliasing: the resolver, `body_draw / add / set`, every body of the land in `s["waters"]`; `link`, `lead` and the count-once guards removed | `engine/waters.py`, `engine/world.py:721-735, :957-975`, `engine/night.py`, `capacity/`, `engine/here.py`, `engine/run.py:943-944` | M | 37.4 | E-6 | day-N states equal with fish read through the resolver; no two keys of a saved state hold the same stock |
| E-11 | `World.land` whole (`from_built`, `from_spec`); `s["wild"]["land"]` and the bodies' static fields out of state; `WORLD_SCHEMA` 16 with its state step; `wild` and `waters` declared in `schema.FIELDS`; then the parcel's `land` block (6b) | `engine/land.py`, `engine/wild.py` (18 read lines), `wild/methods.py`, `wild/water.py`, `engine/schema.py`, spec/core/world_schema.md | M | 37.4 | E-6, F-7 | T7 |
| E-12 | Typed primitives for the ecology; `set_wild` restricted; results as digests; journal `SCHEMA` 2 | `engine/wild.py` (28 call sites), `engine/world.py:759-769` (registration only), `engine/journal.py:20` | M | 37.4 | none (E-11 first eases it) | T10; the two-day run's `set_wild` bytes fall from 203 KB to under 10 KB |
| E-13 | Habitat from the land and the state: `habitat(w)`, the model rebuilt when a parcel's cover changes | `engine/wild.py:36-44`, a hook on `set` | S | 37.4 | E-11 | T13 |
| E-14 | The water stock rule: `defs/wild/waters.py` (`kg_ha` by zone with sources, `turnover`, `WATER_RICHNESS`, `FISH.kg_per_good`), `water.bodies` sizing every body from its facts; m4 | `defs/wild/waters.py`, `wild/gen.py`, the three makers' `water_stocks` retired (`make_peoples.py:273`, `make_water_worlds.py:130`, `make_nutrition_runs.py:127`) | M | 37.2 (the table, [[D2-228 Calibrate across a distribution of worlds|D2-228]]) with 37.4 | [[L-6 Overlapping fuse events in depth|L-6]] (width, discharge), E-10; [[W-108 The waters calibrated across many generated environments|W-108]] | T12; [[OV-6 Seed each water body's resident fish at a world's making in the wild…|OV-6]] closed as this item |
| E-15 | The food web reads and writes the bodies: the fish view, the web's take drawn from bodies, `stock.fish` out of state; the history binds it; `WORLD_SCHEMA` 17; E-c6, E-c7 | `defs/rules/wild/ecology.py` (the fish stock's hook), `engine/waters.py:81-93`, `engine/wild.py:154`, `wild/gen.py` | M | 37.4 | E-14 | T11; [[L-116 The wild layer's fish and a water body, two ways|L-116]] closed |
| E-16 | Key scheme 2 for the ecology parts; the history's own weather stream; a generator release | `wild/gen.py`, `defs/rules/wild/spinup.py` | S | 37.4 | O4, O10, E-5 | the range report of step 11; the 1.3 to 1.6 s of climate walk gone from the build |
| E-17 | (If R2 is decided) the runs' net on the features' reaches; `run_here` by the parcel's body; the exchange term between joined bodies | `defs/rules/wild/runs.py:49-150`, `engine/wild.py:3434-3470`, `defs/wild/waters.py` | M | 37.4 with 37.2 | [[L-6 Overlapping fuse events in depth|L-6]], [[L-14 Clothing|L-14]], E-15; Zach on question 1 | T15 |
| E-18 | The run and its world: `day0_sha`; `open_world` on resume, replay, `continue`; refusals of §3.14; no silent resume off a tag | `engine/run.py:913-952`, `engine/journal.py:118-134, :183-196`, `engine/branch.py` | M | 37.4 | F-9, F-10, E-6 | T8 (run parts); `continue` on Eelmouth starts in under a second |
| E-19 | The settling measure, E-c3 to E-c5, the `spinup.extend` lever, `history` and `runs.years` read from the yearly snapshots | `wild/gen.py`, `defs/rules/wild/history.py` (new) | M | 37.4 | E-5, O6 (repair) | T14; every event names the state fact it was read from |
| E-20 | The ecology's range report: day-0 totals by kind, the settling measure at 5, 10, 20 years, E-c6 by village, over [[D2-228 Calibrate across a distribution of worlds|D2-228]]'s core worlds and the waters sweep | `gen/report.py` or `tools/` | S | 37.2 | E-5; [[L-20 The catalogue's later kinds|L-20]] | one command writes it; committed with each generator release that moves the ecology |
| E-21 | (If B is decided) acting on a body in reach: the `reach` list from settlement, technique resolution, `place_of`, things on a body, `Here` and signs; `WORLD_SCHEMA` 18 | `engine/verbs.py`, `engine/here.py`, `engine/world.py` (`place_of`), `engine/things.py`, `engine/signs.py`, `gen/stages/settlement.py`, `c2viz/` | L | 37.4 with 37.2 and c2viz | E-10, E-11; Zach on question 2; the senses guide | a mere in a village's ring is fished from the village on a held-out world; the coverage test shows the act to those in reach and no one else |
| E-22 | The spec pages once decided: the ecology stage in `spec/world/generation.md`; the load, `World.land` and the bodies in `spec/core/`; the journal's primitives and the world link in `spec/record/` | `docs/cybertron2/spec/` | S | 37.4 | Zach's decisions | every rule cites its decision |

## Note to the integrator

**The three weakest points.**

1. **Fish in one unit is a model change with no calibration behind it.** I measured the gap (8.8 goods against 24,900 kg in one
   reach) and designed the join, but the `kg_ha` table, the turnover, `kg_per_good` and the exchange rate between reaches are all
   `calibrate` with no values, and the claim that [[D2-316 A runs world means a water-only world|D2-316]] and [[D2-348 A water-only village is made able to last the year by|D2-348]] can be held by extraction (catch rates and gear) is argued
   from Zach's 17 Nov words, not tested. I ran no world with a kilogram stock. E-14 and E-15 are where this design is most
   likely to come back changed, and they change every water world, so they should not be scheduled as if they were mechanical.
2. **The legacy finish stays inside the engine.** The proposal wants load to be a pure read and old worlds built once through
   the pipeline. I keep `engine/legacy_seed.py` (one implementation, two callers, a disk cache) because 130 hand-made files and
   128 `World(...)` call sites cannot wait for the scripts to be retired and the engine may not import the generator. It is a
   named exception on 03's allow-list with no date for its removal, and while it exists "day 0 is a function of today's code"
   stays true for every legacy world. T3 holds the two paths equal; it does not make the legacy path go away.
3. **Byte-identity of the stage against the load (T1, T2) is designed, not shown.** I did not build `spin_up` or any part. The
   order of operations inside `WL.seed` matters (plants are split before sites are drawn; the dam edits stocks made earlier;
   `_big_stretch` builds the model while shallows are seeded), and `w.rng` strings must be reproduced exactly under key scheme
   1. The first run of T2 will find what I missed. E-6 is sized L for that reason.

**Every place I had to guess.**

- **Names and shapes that are mine:** `Clock`, `Weather`, `Uniform`, `spin_up`, `day_draws`, `Scheduler`, `Land` and its
  fields, `open_world`, `read_built`, `read_legacy`, `habitat`, `Migration`, every primitive name in §3.10, the part names in
  §3.2, `defs/wild/waters.py`, `SPINUP`, `FISH.kg_per_good`, `day0_sha`, the event kinds of `history`, the site id form
  (`site:<parcel>:<kind>`; 01's id table has no row for a site).
- **Additions to 01's `ecology.json`:** `wild.areas` (the array order), `made.weather / steps / settled / key_scheme`,
  `waters.<b>.fish.from`, `runs.spawned / years`. And one disagreement: the fish unit is `kg`, not 01's example `meals`.
- **Field names of a body:** I used 01's (`km2`, `length_km`, `discharge_m3s`, `depth_mean_m`) and need three that only 04
  names: `width_m`, `temp_c`, and a zone or ecosystem for the `kg_ha` table. 01 and 04 also differ on a body's id
  (`water:lake:<cell>` against `lake:meresby-mere`) and on `climate.json`'s key (`nodes` against `places`); I followed 01.
- **The plan order.** I moved `ecology` before `livelihoods` against 00 and the proposal. I checked that `seed_by_land` reads
  the populations and sites and that the history takes no people; I did not check every livelihoods and people function for a
  read of something this stage makes, nor whether 05 needs ecology to see holdings beyond `settled`.
- **Disagreements with other documents:** 01 §3.3 refuses a definitions mismatch, 03 re-admits; I sided with 03 at start and
  with refusal on resume. 03's O3 and 01's F-9 are the same work (`engine_sha`); E-18 depends on whichever is kept. 03 says a
  `GenPart` joins one of the ten stages; I needed nothing more.
- **Not read:** `engine/renewal.py` (I name the `threshold` rule from catch_and_lakes.md), `engine/yields.py` (extraction),
  `engine/night.py`'s `_grow`, `engine/branch.py`, `engine/exchange.py`, most of `engine/wild.py` between lines 260 and 3030
  beyond the `set_wild` call sites (so the mapping of §3.10 is by line and argument, not by reading each caller), 02 and 05.
  The counts of 18 lines reading the wild layer's `land` and 28 `set_wild` call sites are from grep.
- **Not measured:** the size of `history` (estimated); the load time of a built world (0.05 s is the measured non-wild part of
  today's `__init__`, 0.01 to 0.10 s, plus reading 53 KB of JSON); the cost of rebuilding the model on a cover change ("about a
  millisecond" is `EC.Model`'s measured 0.00 s at two decimals); whether a bot run's state is truly unchanged by E-1 (bots may
  read way names); anything on World 0b, which I did not load. The spin-up table is one world and one seed.
- **`water.willow` requires no pack** because `world.py:299` seeds it unconditionally today; whether that is intended (the
  module's docstring ties it to the withies chain) I did not establish.
- **Option B's claims question** (§3.11 item 5) is raised, not designed; so are a body's level and ice as state.
