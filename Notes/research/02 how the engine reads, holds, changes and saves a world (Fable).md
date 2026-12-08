---
id: docs/review/37_growth/02zzzq_pipeline/research/02_engine_use_fable.md
kind: note
updated: "2026-12-08"
---
# 02: how the engine reads, holds, changes and saves a world (Fable)

*note · `docs/review/37_growth/02zzzq_pipeline/research/02_engine_use_fable.md`*


For the world generator's redesign (Zach, 8 Dec). Read-only research on `main` as checked out on 8 Dec 2026; line numbers are of
that tree. Measurements were made by loading committed worlds and by one 2-day bot run of `specs/nutrition/eelmouth.yaml` in a
scratch directory (no model calls). Claims not read directly from code or measured are marked **inferred**.

## 0. The findings that matter most

1. **The world file is a recipe, not the world at day 0.** `World.__init__` finishes it: woods, grass, the wild plant kinds, the
   fish of each water body, shallows, willow, hens, wildlife sites, every household's hunting methods, and (with the wild pack)
   ten years of simulated ecology are all made at load by engine code (`world.py:119-299`, `wild.py:86-130`). On Eelmouth, 13 of
   the 18 kinds of stock in the built state are not named in the file, and two the file does name (`plants`, `game`) are gone.
   Day 0 is therefore a function of file + seed + **today's engine code**; change an ecology rule and every wild world's day 0
   changes with no change to any file.
2. **Load is deterministic and does not alter the spec, but it is not stable across code versions.** Same code: identical state
   across processes and hash seeds (measured on seven worlds). Across versions there is no promise and no check: the file carries
   no format version, no generator version and no hash of its land.
3. **The engine never reads the 150 m cells.** It runs on three coarser things the generator boiled them down to: nodes and
   parcels, per-parcel `land` blocks, and the wild layer's areas summary (`wild.land`). `keep_land` only copies the cells file
   into the run for c2viz (`run.py:862-883`, whose docstring says "The engine itself does not read it yet"). [[D2-208 The world keeps the land it runs on|D2-208]] is one step
   of five built.
4. **Only 14 of 173 committed world files carry any land at all.** 130 are hand-made, 26 are hand-made land with generated people,
   3 landgen worlds (the ladder) predate the `land:` block. Only one (`eelmouth`) has its cells beside it. So most worlds, and
   every run on them, have no land to use: no climate from land, no wild layer, no waters. This is the most likely meaning of
   "the land wasn't being used for some runs" (confidence: medium; see §6).
5. **Static land sits inside the changing state.** `s["wild"]["land"]` (33 to 94 KB of JSON, never written after load) is part of
   `World.s`, so it is in every checkpoint, eight a day. Meanwhile node coordinates, node elevation and rain stay in `w.spec`
   and are read from there (`climate.py:51-57, 71-72`). "The world" at run time is `w.s` plus `w.spec` plus module tables plus
   caches; no one object is it.
6. **Space is fixed at load.** Nodes, parcels and roads are created only in `World.__init__` (`world.py:143, 186, 194`); no
   primitive makes or splits one. A parcel's cover can change (felling, clearing); its size, neighbours, water, height and soil
   cannot. Lakes and rivers exist for people only where a node has a water parcel on them: Eelmouth's land summary lists 47 water
   bodies, the built world holds one.
7. **The schema version is written and never read.** `WORLD_SCHEMA` is at 15 after five weeks (`schema.py:18`), stored in every
   world and journal, and no code branches on it (grep: only the two writers, `world.py:138`, `journal.py:187`). There is no
   migration of worlds or states; the one compatibility shim is a single renamed craft (`world.py:89-102`). The declared shape
   is already out of step: a freshly built Eelmouth holds three building fields the schema does not list.
8. **Replay and resume rebuild the world from the recipe.** `resume` and `replay` call `World(spec)` under the current code and
   then check each step against its checkpoint (`run.py:939`, `journal.py:118-134, 219-231`). So a run's exact replay depends on
   load-time generation being unchanged, as well as on the day's rules. `continue` and `resume_last` restore `w.s` from a
   checkpoint but still build the whole world first (and its ten-year history) only to throw the state away (`run.py:939-945`).

## 1. Loading

### 1.1 The file and `base:`

`load_spec` (`world.py:105-115`) reads YAML, and if the file names `base:`, loads the base recursively and merges the file over
it. `merge` (`:77-81`) merges tables key by key and replaces lists and scalars whole. `renamed` (`:93-102`) then moves the craft
`drive` to `hunting drive` in each agent's `knows` and `aware_of`. That is the whole compatibility layer for old worlds.

What the file is: one YAML holding everything at once. The engine and the wild layer read 63 distinct top-level or nested spec
keys by `spec.get` (grep over `engine/` and `wild/`): the land (`nodes`, `roads`, `wild`), the people (`agents`, `households`,
`tree`, `skills`), run settings (`llm`, `memory`, `view`, `prompt`, `cast`, `evening`), physics overrides (`physics`, `climate`,
`lifespan`, `calendar`), experiment switches (`packs`, `packs_off`, `wild.kinds_off`), scripts (`script`, `incidents`). A world
file is at once a land, a society, a rule set and an experiment arm. `base:` exists to pull these apart, by hand.

Nine committed files are bases with no `agents` and cannot be built as a `World` (`world.py:227` reads `spec["agents"]`;
measured: `hamlet.yaml` raises `KeyError: 'agents'`).

### 1.2 `World.__init__`, in order

| Step | Lines | From the file | Made at load |
|---|---|---|---|
| Packs | `:122` | `packs`, `packs_off` | sets the module global `packs.CURRENT` (`packs.py:19, 33-36`) |
| Physics, calendar | `:125-129` | `physics` merged over `PHYSICS`; `calendar`; `cold_days` | |
| Empty state | `:134-138` | | `s` with 18 tables; `world_schema` |
| Nodes | `:143` | `name`, `text`, `unexplored` | **dropped from state:** `xy`, `elevation`, `rain_mm` (stay in `w.spec`) |
| Parcels | `:144-186` | `cover`, `size`, `adj`, `side`, `height`, `ground`, `fertility`, `land`, `ecosystem` (wild pack only), `fence`, `state` | woods (`FO.seed`, `:147`: trees, `young`, `dead`); stocks scaled by `spec_unit` and filtered by pack and switch (`:150-154`); default grass on pasture and meadow (`:156-160`); fence units; works; crop normalised. **Dropped:** the parcel's `terrain` and `soil` words |
| Adjacency | `:187-189` | | made two-way |
| Roads | `:190-198` | `[a, b, days, {...}]` | terrain and stretches (`RD.build`), ends (`LY.build_ends`) |
| Buildings | `:199-205` | structure, fittings, stock, rooms | rooms sized to what is in them (`BL.seed_rooms`, `:336`); `_fit_seed_free` shrinks default free floor where a parcel would overflow (`:360-379`); levels from condition |
| Herds | `:206-223` | roles or a bare `count` | default 6 cows; tags |
| Households, people | `:225-235, 301-328` | agents | frailty, attack, defence by keyed draws on the seed (`:318-320`); stage from `born` |
| Claims | `:236-255` | `claims`, `holder:` | field holdings (`FM.sync`); a house claimed by its household |
| Positions, heads | `:256-261` | `at` | else the home's node; the eldest adult as head |
| Things, agreements | `:262-279` | | |
| Knowledge, minds | `:280-287` | `knows`, `aware_of` | `KN.seed_world`, `PC.seed_knowledge` |
| Hooks | `:279, 289, 291` | | `AG.install`, `BL.install`, `BK.install`: behaviour attached to the object, not state |
| Waters | `:293` | `wild.land.waters`, parcel `land.water_body` | one fish record a body, summed from its parcels' own `fish`; parcels alias it (`waters.py:24-59`) |
| Wild layer | `:295-296` | `wild.land`, `wild.knobs`, `wild.history_years` | see below |
| Shallows, willow | `:298-299` | | a `shallows` stock on every water and fen parcel with the water pack (`wild/water.py:86-102`); wild willow |

`WL.seed` (`wild.py:86-130`), with the wild pack:
- copies `spec["wild"]["land"]` into state (`:88-89`); a hand-made world with the pack but no land gets `state: None`, "nothing
  lives yet" (`:90-92`);
- builds the ecology model from the land summary (`:36-44`, cached on the object, not in state);
- **runs `HISTORY_YEARS = 10` years of the food web** (`:28, 105-110`), on weather taken from the world's own climate 200 years
  after the run's start (`:29, 97, 103-106`), with keyed draws tagged `history`;
- replaces each parcel's single `plants` stock by the wild plant kinds its niche suits (`_seed_plants`, `:477-496`);
- draws heronries, rookeries and beaver lodges per village (`_seed_sites`, `:713-736`; a lodge's dam at once changes the grass
  and fish capacity of its parcels, `:739`);
- copies each person's `hunt` to `hunt the wild` (`:120-122`);
- gives each household the methods its land has a target for (`methods.seed_by_land`, `wild/methods.py:321`);
- puts 6 hens in every house with beds (`:125-130`, `HENS_A_HOUSE` `:27`).

Measured on Eelmouth (3 nodes, 15 parcels, 12 people): the file's parcel `state` blocks name `brine, fish, game, grass, plants,
quarry, wood`. The built state holds those less `game` and `plants`, plus `acorns, beech mast, berries, dead, hazel nuts, hedge
fruit, mushrooms, roots, shallows, watercress, wild greens, willow, young`. Three stores gained hens the file does not hold.
Oliver's file lists 14 crafts; his built `know` holds 20 (`den work`, `hunt`, `hunt the wild`, `hunting drive`, `stalk`, `wall`
added).

### 1.3 Determinism, idempotence, cost

- **Deterministic:** yes within one code version. Seven worlds built in two processes with `PYTHONHASHSEED` 1 and 2 gave
  identical state hashes. All chance at load is keyed on the seed (`world.py:318, 397-399`; `wild.py:68-84, 728`).
- **Does not mutate its input:** `World(spec)` left the spec byte-identical (measured on Eelmouth). `renamed` does edit in place
  (`:93-102`), but `load_spec` has already applied it.
- **Not idempotent in the useful sense:** there is no way to write the built world back out as a file that loads to the same
  state. `World.save` dumps `w.s` only (`:675-677`); there is no `World.load`. Building from a saved state is done by hand in
  `run.py:942-944` (assign `w.s`, re-link the fish).
- **Cost:** a wild world takes 3.2 to 4.0 s to build, of which the ten-year history is about 2.2 s (Eelmouth: 3.5 s with history,
  1.3 s with `history_years: 0`); a world without the pack takes under 0.2 s. The generator builds about four Worlds a pass
  (survey §5), the gate builds more (`gate_check.py:170`, `gates.py:50`), and every `continue` builds one to discard.

### 1.4 The answer to "whole world or recipe?"

A recipe. Three kinds of thing are finished at load, and they differ in what a redesign should do with them:

1. **Format conversion** (units, two-way `adj`, road ends, rooms from fittings): harmless, belongs to a loader.
2. **Defaults that are really world content** (grass, woods' young and dead wood, shallows, willow, hens, plant kinds, methods by
   land, sites, a herd of 6 cows): generation that lives in the engine. The survey's finding that fish are stocked by four hand
   scripts (survey §0.5) and [[OV-6 Seed each water body's resident fish at a world's making in the wild…|OV-6]]'s offer to stock them "at a world's making in the wild layer" are the same pattern: each new
   feature adds its own day-0 content inside `World.__init__` because old world files do not hold it.
3. **Simulation** (the ecology's history): the only way the wild state is ever produced. It cannot be inspected, checked or
   pinned before a run, since it exists only inside a built `World`.

The reason for (2) and (3) is good: a new pack must work on worlds written before it, and a pack that is off must leave a world
exactly as it was (`packs.py:1-16`). The cost is that the stored world under-determines the world.

## 2. The live state

### 2.1 Shape

`World.s` is one JSON-plain dict of tables keyed by id (`world.py:5-30, 134-136`; declared in `schema.py:20-37`): `nodes`,
`roads`, `parcels`, `buildings`, `herds`, `containers`, `people`, `institutions`, `claims`, `offers`, `agreements`, per-person
`know` and `mind`, the day's `events`, `acts`, `today`, `log`, and the later top-level keys `waters`, `wild`, `traces`, `life`,
`books`. It is very nearly pure JSON (measured on Eelmouth: no non-string keys, 30 tuples all under `mind/*/places/*/ways`), with
**one aliased object**: a water body's `fish` record is the same Python dict as each of its parcels' `res["fish"]`
(`waters.py:5-8`), restored by `WA.link` after a checkpoint is read (`run.py:944`).

Sizes of a built state (JSON): Eelmouth 196 KB, of which `wild` 80 KB (land summary 34 KB, ecology state 46 KB), `mind` 62 KB,
`parcels` 16 KB. `peoples/w4` (20 nodes, 115 parcels): 761 KB, land summary 94 KB.

### 2.2 The parcel is the unit of land

A parcel holds `node, name, cover, size, adj, side, height, ground, fertility, broken, crop, works, fence, shares, land,
ecosystem` and `res`, a dict of stocks `{S, K, r, ...}` keyed by resource name (`world.py:161-169`). Everything people do to
land goes through a parcel's fields or its `res`. The schema lists parcel fields but not the keys of `res`, `land`, `waters` or
anything under `wild` (`schema.py:22-37`), so the parts of the state that describe the land are the unversioned parts.

The parcel graph: `adj` is the only spatial fact inside a node; `side` and `height` are words; there are no coordinates and no
movement inside a node (`layout.py:1-9`). Between nodes, a road has `days` and one stretch a day.

### 2.3 Changes

Every physical change goes through `World.apply` and a primitive (`world.py:484-504`, primitives `:685-1120`), and the journal
records each (`journal.py:270-275`). Knowledge and minds are written outside it (c2viz/ENGINE.md §0.3). The wild layer writes
through one generic primitive, `set_wild(path, value)` (`world.py:759-769`), often with the whole ecology state as the value:
in the 2-day run, 12 `set_wild` calls carried 101 KB of arguments against 30 KB for the other 537 changes together. The change
log is therefore fine-grained for goods and people and opaque for the ecology.

### 2.4 Packs and data-switched systems

`packs.py`: a data row may carry `pack:`; a world lists `packs:`; rows of a pack that is off do not exist for it
(`:38-47`). `CURRENT` is a module global set by every `World()` and every view (`:19, 33-36`); the survey notes generation
changes it as a side effect. Other systems switch on the presence of a spec block: the weather scheduler on `climate:`
(`climate.py:35-36`), waters on `wild.land.waters` (`waters.py:27-29`), the wild layer on the pack **and** `wild.land`
(`wild.py:88-92`). So whether a subsystem runs is decided by which generator, at which date, wrote the file.

## 3. The land at run time

### 3.1 Three grains, one of them unread

| Grain | Where | Size (Eelmouth) | Read by the engine? |
|---|---|---|---|
| Cells, 150 m, 334 × 334, 23 layers (`h, sea, lake, slope, temp, moist, acc, river, spring, wet, tex, fert, terrain, cover, eco, band, system, place, ...`) | `<world>.cells.npz` beside the file (`landgen/write.py:725`) | 7.4 MB | **No.** Copied to the run as `land.npz` if present (`run.py:862-883`); read only by `c2viz/ground.py` |
| Areas: `home` (a node's parcels), `ring` (2.5 km round it), `wild` blocks of 8 km; with `links`, `down`, `home`, `waters` | `spec["wild"]["land"]` → `s["wild"]["land"]` (`wild/areas.py:1-15, 23-24`) | 55 areas, 47 water bodies, 34 KB | Yes: the food web, signs, hunting range, runs of fish |
| Parcels and their `land` block (`elevation, exposure, texture, held_mm, drain_rate, depth, base_fertility, position, rain_factor, sea_km, river`, and `down`, `ford`, `water_body` where set) | the YAML's nodes | 15 parcels | Partly |

What is read of the parcel `land` block at run time (grep of `engine/`, `wild/`, `capacity/`): `river` (7 places), `water_body`,
`base_fertility`, `down`, `ford`, and at load only `position`, `held_mm`, `sea_km` (`wild/plants.py:105-110`). `elevation`,
`exposure`, `texture`, `drain_rate`, `depth` and `rain_factor` on parcels have no reader that I found (**inferred** from the
grep; `renewal.context` passes the block to renewal rules, whose docstring says "The rules that exist read none of these",
`renewal.py:144-159`). The parcel's `terrain` and `soil` words are dropped at load.

Climate from land: with a `climate:` block, node height comes from the spec's `elevation`, else from the mean of its parcels'
`height` rank through a table (`climate.py:50-65`); node positions from the spec's `xy`, else **invented** from road days by
multidimensional scaling (`:67-104`). So on any world without `xy` the weather's spatial pattern stands on an embedding of the
road graph, not on land.

### 3.2 Two views of the same ground

A village's parcels and its `home` area are the same land held twice: parcels hold `res` stocks people draw on; the area holds
population densities the food web steps. They are bridged case by case: plants shared before and after the night's step
(`wild.py:558-612`), fish by copying the body's fullness into the areas each night, with the food web's own take **not** written
back (`waters.py:10-13, 81-96`; OPEN [[L-116 The wild layer's fish and a water body, two ways|L-116]], "default taken"), and stocks summed over parcels need a `lead` parcel rule so a
shared body is not counted twice (`waters.py:15-17, 70-76`). Each new shared quantity needs its own bridge. feature_packages.md
§2.6 names this ("Two grids") and leaves the choice open: cells as the base space with parcels and areas as groupings, or each
layer on its own grid with declared mappings.

### 3.3 What c2viz reads and what it must invent

Reads: the journal's checkpoints and changes; the engine's data tables through `c2viz/touch.py:9-12, 84, 166, 208-211`; the
cells and the generator's report through `c2viz/ground.py` (its docstring, `:4`: "The only reader of a world's `.cells.npz`").

Invents or recovers, because neither the state nor the files hold it:
- **Road routes.** The generator does not save which cells a road runs through; c2viz re-runs landgen's own road rule
  (`fords, hours_grid, dijkstra, path_to`, `c2viz/touch.py:129-132, 246`; ENGINE.md §12, engine_gaps G-32).
- **River lines**, traced down each river cell's accumulated flow (ENGINE.md §12).
- **Parcel-to-cell fit.** A world edited after generation differs from its cells, so each parcel is fitted to the file's size:
  cells dropped or added (`c2viz/ground.py:61`; ENGINE.md §12). A changed cover is not caught: Eelmouth's alder carr is a fen in
  the file and forest in regenerated cells (c2viz_land_and_water.md, Open questions).
- **Cells themselves** for worlds that have none: `c2viz/land.py remake` re-runs the making script at the commit that wrote the
  file; "regenerating Eelmouth even at its own commit gives cells that differ (three parcels fitted, one cover different)"
  (c2viz_land_and_water.md, Alternatives).
- **Everything inside a parcel:** where a building stands, where a person is (derived by `things.spot_of`, `things.py:20`), a
  weir's place on its water, room layouts (ENGINE.md §3, §4, §9). Hand-made worlds get a wholly derived plan (ENGINE.md §9).

The lesson for storage: the picture needs the link parcel → cells, road → cells and river → cells as stored facts with a
check, and the file and its cells must not be able to drift apart silently.

## 4. Saving and runs

### 4.1 What a run holds

- `run.db` (SQLite, `journal.py:21-37`): `meta` (provenance with a sha per module, the **resolved spec**, seed, `world_schema`),
  the frozen data tables (`:67-72`; written, and read back by nothing in the engine or c2viz that I found, **inferred** from
  grep), every request and answer, every event and change, and **a checkpoint of the whole `World.s` plus the runner's state at
  every committed step** (`:219-246`), eight steps a day (`branch.py:24`).
- `run.json`: the spec again, system prompts, the gate's verdict, and `land: {kept, from, sha256}` (`run.py:949-952`).
- `land.npz`, `land.report.json` when the cells were beside the world file at the start (`run.py:862-883`); the exchange exports,
  checks and fetches them (`exchange.py:95-103, 173, 264`).
- `state.json` at the end (`run.py:1290`).

Measured, 2 days of Eelmouth with bots: 16 checkpoints, 712 KB compressed (a late checkpoint is 356 KB raw: `mind` 132 KB,
`wild` 95 KB, runner 50 KB); `run.db` 1.8 MB; `land.npz` 7.4 MB. The land file is four times the two-day journal, and the
static land summary is re-stored in each of the 16 checkpoints.

There is no checkpoint of the world as built: the first is `d0.dawn`, after the dawn step has run (`run.py:995-1001`). The
built day-0 world exists only as "run `World(spec)` under the same code".

### 4.2 Resume, replay, branching

- `resume`, `replay`: `World(spec)` from the journal's spec, then every step is played again with recorded answers and its state
  compared with the checkpoint (`journal.py:118-134, 219-231`). Replay "is promised within one code version" (spec/record/
  execution.md:44). My replay of the 2-day run checked 16 steps with no mismatch.
- `resume_last`, `continue`: the state is restored from a checkpoint (`run.py:939-945`); `continue` runs under the current code
  "with no claim that a replay would match" (`branch.py:9-10`). Nothing compares the checkpoint's `world_schema` with the
  code's, and nothing migrates the state: new code reads an old-shaped state as it is (**inferred** from the absence of any
  reader of the version). What saves it in practice is defensive reading (`.get` with defaults) throughout.
- `fork` with replicates adds a salt to every later draw (`world.py:397-399`).
- Hand-set things survive a restore only if they are in `s`: the ecology model is rebuilt from `s["wild"]["land"]`
  (`wild.py:36-44`), the weather recomputed from spec and seed (`climate.py:17-18`), hooks reinstalled by `__init__`.

### 4.3 Old worlds and old runs under new code

- **World files** have no version. `generated:` records `by`, `seed`, `configuration` (`landgen/write.py:431`), not the
  generator's commit, not the cells' hash, not the cells' file name (`keep_land` and c2viz both look for `generated.cells`,
  `run.py:873`, `c2viz/ground.py:40`, and nothing writes that key: **inferred** from grep).
- The only rename shim is `RENAMED_TECHNIQUES` (`world.py:89`).
- **What breaks when the engine moves:** an old file loads without complaint and runs a different game. The recorded case is the
  old water worlds ([[Q-100 Old water worlds|Q-100]]): setting a trap came to need wicker traps in the hands; nobody in `water/river`, `water/lake` or
  `water/runs` holds or can make one, so trapping is refused for the whole run; the gate refuses these worlds "but World() runs
  them anyway". The repair was a one-off script (`specs/seed_water_traps.py`). Likely cause: world content (who holds what gear,
  who knows what) frozen in a file while the rules that give it meaning moved; nothing ties a file to the rule set it was made
  for. Confidence: high (it is the item's own account).
- **Schema drift:** a built Eelmouth holds `buildings.crew`, `gap`, `sections` (`world.py:344-346`), none in `schema.FIELDS`.
  The schema test runs five worlds with no weir (spec/core/world_schema.md, "The checks"), so it did not see them. Likely cause:
  the check is by example, not by construction. Confidence: high (measured).

## 5. How the representation constrains the engine

**Cannot be expressed today:**
- **Position inside a parcel or node.** By design (`layout.py:1-9`); everything finer is a presentation choice.
- **New land.** No primitive creates a node, parcel or road; a parcel cannot be split, merged or resized; `adj` never changes.
  Settling vacant land works only on places the generator already wrote as nodes (`landgen/write.py:289`). Clearing changes a
  whole parcel's cover at once (`verbs.py:3051-3058`).
- **Water as a thing with extent.** Water is a parcel's cover, a `river` word and a `water_body` id. A lake no node touches has
  no stock and no place: Eelmouth's three lakes (7.4, 1.0 and 1.3 km²) are only `lake_km2` on wild areas. Flow level is not kept
  in state (OPEN [[L-114 The river high or in spate as a sign|L-114]]). There is no upstream or downstream between nodes except `down` on areas and parcels.
- **Land changing over time, below the parcel.** Felling, draining, a path worn, a dam's pond: land_kept.md step 3 ("changes to
  cells, journaled") has nothing to stand on while the engine holds no cells. The beaver dam shows the workaround: it edits the
  `K` of neighbouring parcels' stocks (`wild.py:739`).
- **More than the fixed three scales.** Home, ring and block are constants of `areas.py` (`:22-23`); a person reaches the ring
  only through acts written for it (the hunt's range). A foray's route, an animal's place inside an area, a camp between nodes
  have no address.
- **A land without its people, or people without their land,** as separate stored things: one file, one merge.

**Where the engine reaches into the generator, and back:**
- engine → landgen: `run.py:847` (the gate), `wild/areas.py:20, 140` (the areas builder is a generator stage living in the wild
  package and importing `landgen.vocab` and `landgen.field`), `capacity/model.py:309, 367` (`landgen.economy`).
- landgen → engine: `settle.py:15-16` (capacity, forests, PHYSICS at module level), `economy.py:38-39, 57`, `gates.py:21-24`,
  `gate_check.py:39-41, 166-171`; and it builds full `World`s to check its own output (`write.py:511, 575, 627`).
- c2viz → landgen: the road rule and the picture's colours (`c2viz/touch.py:132, 248`).

The pattern: the generator cannot know what its world holds without asking the engine to build it, and the engine cannot run
without generator-side checks. The boundary between "making a world" and "loading a world" does not exist in code.

## 6. Failures read as evidence

| Failure | Likely cause in the representation | Confidence |
|---|---|---|
| **"The land wasn't being used for some runs."** | Three things, all real: (a) most worlds have none: 156 of 173 files are hand-made land, so climate falls back to road-graph positions and height ranks, and the wild layer has nothing; (b) the cells were "dropped", "saved beside the world file ... but never loaded", "never part of a run" until 6 Dec (land_kept.md Summary); (c) cells files are git-ignored (`.gitignore`, `specs/water/*.cells.npz`, `specs/nutrition/*.cells.npz`), so a run started on another checkout prints "land: not kept" and carries none. I could not find the specific runs Zach means | medium |
| **Lakes: "the mere was out of reach because the lake world put Meresby by a pond"** ([[Q-57 Fishing, from the lake run|Q-57]]), and "a hollow pinned for a lake is rarely filled, so lake places are meres on a river" ([[L-75 The generator's lakes and heat target|L-75]]) | A lake is engine-real only as a water parcel in a node. Whether a village "is on" a lake is decided once, in the generator, by which cells its parcels take; the engine cannot tell a pond from a mere except by the parcel's size and `water_body`. A wrong pick is invisible until someone fishes. The pin fell back silently (survey §0.3) | high for the mechanism; the generator-side cause is other agents' topic |
| **Fish never generated; four scripts add them** (survey §0.5); a brook "fished out by four people in about ten days" ([[Q-57 Fishing, from the lake run|Q-57]] c) | Stocks are per-parcel numbers in the file with no rule tying them to the body's size; `waters.seed` sums whatever the parcels hold (`waters.py:38-46`) | high |
| **Old water worlds cannot trap** ([[Q-100 Old water worlds|Q-100]]) | §4.3: content frozen, rules moved, no version tie, load never refuses | high |
| **Eelmouth's cells differ from its file** (fitted parcels, a changed cover) | The file is edited by scripts after generation (survey §2: 9 of 18 scripts patch); cells and file have no shared hash | high |
| **Undeclared building fields** | §4.3 | high |

## What a redesign should keep

- **One plain-JSON state behind one chokepoint.** `World.s` as tables, every physical change a journalled primitive
  (`world.py:484`), near-zero aliasing. Replay, forks and c2viz all rest on it, and it worked in my test.
- **Deterministic, seed-keyed draws** named by what they are about (`world.py:397-399`), so pinning one thing leaves the rest.
- **Packs:** a feature that is off leaves a world exactly as it was; the null arm is the same world (`packs.py:1-16`).
- **The run record's design:** resolved spec, provenance, checkpoints, changes with causes, byte-exact export and import.
- **The fine/coarse idea of the areas summary** (home, ring, wild blocks): the engine does not need 111,556 cells a night. Keep
  the summary; change where it lives and how it is tied to the cells.
- **The parcel as the unit people act on.** It is the right grain for prompts and for claims. What needs changing is that it is
  the *only* address and has no stored link to the ground beneath it.
- **Hand-made worlds must still load.** 130 files and most tests depend on it.
- **Driven layers computed, not stored** (weather from seed and spec; feature_packages.md §2.2).

## What it should change

1. **Store the world at day 0, not a recipe for it.** Split today's `World.__init__` into a *build* step that turns a spec into
   a complete day-0 world (stocks, plant kinds, fish, shallows, hens, methods, sites, the ecology's history) and a *load* step
   that only reads one. The build's output is a file that can be inspected, checked by the gate, diffed, hashed and published.
   Then generator changes and engine changes stop moving the day 0 of worlds already made, and `continue` need not rebuild.
2. **Separate static land from changing state.** The land summary, parcel `land` blocks, node `xy`, elevation and rain belong in
   one read-only land object (`World.land`, as land_kept.md step 2 already says), referred to by hash from the state, and out of
   the checkpoints. Today some is in `s`, some in `w.spec`, some in a side file.
3. **Tie the three grains together as stored facts.** Each parcel and area names its cells; each road and river its route; the
   world file carries the land's hash and the generator's version; load refuses a mismatch (land_kept.md step 4). Editing a
   world after generation then either goes through the land or is flagged.
4. **Give the file and the state real versions.** A format version on the world file; a migration (or an explicit refusal) per
   version, replacing `renamed` and the one-off patch scripts; the schema checked by construction (every field written through a
   declared record) and extended to `res`, `land`, `waters` and `wild`.
5. **Make water a first-class body.** A lake or reach is an object with extent, stock and a list of the places that touch it,
   whether or not a node does today; its fish come from its size by rule, at build, not from numbers typed on parcels. One
   source of truth for a quantity that parcels and areas both see, with a general bridge, not one written per stock.
6. **Allow space to change.** Primitives to add or split a parcel and to add a place and a way, addressed against the land, so
   settling, clearing by part, a new camp or a foray's stopping place can exist. This is what "the run's changes are kept on
   top" ([[D2-208 The world keeps the land it runs on|D2-208]]) needs.
7. **Split the file by concern:** land, people, rules and run settings as separate parts composed by reference, in place of one
   YAML and `base:` merges. A land could then be reused under several societies, and an arm differ only in what it means to.
8. **Move day-0 generation out of feature code.** Each pack declares what it needs a world to hold and how to make it for a
   world that lacks it (its *seed* step), run by the build in a known order, in place of calls appended to `World.__init__`.
   This fits feature_packages.md's manifest and keeps the engine's seams ([[D2-244 The engine's reworking into feature packages|D2-244]]).
9. **Cut the import cycle.** The areas builder is a generator stage; the gate is a build-time check. With a build step between
   generator and engine, landgen need not construct `World`s to learn what it made.

## Open questions

1. **How much of day 0 should be frozen?** If the ecology's history is stored, a change to an ecology rule no longer reaches old
   worlds until they are rebuilt. Is that wanted (reproducibility) or not (calibration of rules against fixed lands)? Perhaps
   both: the land frozen, the build re-runnable and versioned.
2. **Cells as the base space, or each layer on its own grid** (feature_packages.md §2.6, open question 6)? The engine's needs
   seen here (parcels, areas, bodies, routes all naming cells) lean to (a) for identity, with layers free to keep coarser values.
3. **Where do cells live?** 7.4 MB a world, git-ignored, against a 1.8 MB journal for two days ([[W-25 Keeping each world's full 150 m land with it|W-25]]'s open question). Which
   layers and what precision does anything downstream need (the file stores `float64` and unicode arrays)?
4. **Hand-made worlds:** do they get a land drawn from their layout (land_kept.md open question 3), or remain a declared second
   class with no climate from land and no wild layer?
5. **Which runs did Zach mean** by the land not being used? Naming them would let the cause in §6 be checked.
6. **Should `World()` refuse** a world the gate refuses ([[Q-100 Old water worlds|Q-100]]'s recommendation), once build and load are separate and the gate
   runs at build?
7. **Are the unread parcel `land` fields** (`exposure`, `drain_rate`, `depth`, `rain_factor`, `texture`, `elevation`) waiting for
   readers (environment_state.md's hidden variables, climate_from_land.md's place response), or should the generator stop
   writing what nothing reads?
8. **The ecology in the change log:** should `set_wild` carry typed changes rather than whole-state values, so the journal says
   what happened to the land as it does for goods?
