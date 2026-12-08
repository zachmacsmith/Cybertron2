# 02: The statement: the one file an author writes to ask for a world

8 Dec 2026, for the generator redesign's design package (WV-7, under WV-6). Work-item prefix **S**.

**Status:** design for review. Nothing here is decided. Working assumptions, each taken from `world_as_built.md` §11's
recommendation: decision 1 (a statement and a built world), 2 (rebuild from the statement, never patch), 4 (an explicit "no land"
for small hand probes), 5 (linear stages with repair routing). For the place vocabulary it takes generator_fill_repair.md's
recommendations on QV-7 (land shaped for a fact, never a quantity) and QV-8 (livelihoods as the place vocabulary; must, aim,
lean). If Zach rejects QV-8, §3.5's `livelihoods` key and the three strengths fall back to today's pins under the same grammar
(every word a must, numbers as targets) and the rest stands. If he rejects decision 1, the statement is still the validated input
of today's generator and §3.10 to §3.12 (overrides, checks, base) still apply. Q-45's decision 3 (the present population as
input) is not assumed: §3.7 carries both builds.

## 1. Purpose and scope

This document is the authority on **the statement's keys**: every part, its types and defaults; the three strengths; outcome
features and their tolerances; overrides; checks required or waived; `base:` merges; the run's own settings file and how a run
names a world plus settings; validation. It then maps every key today's generator reads to a statement key (§4.1) and rewrites
today's world-making scripts as statements (§4.2, §4.3).

It leaves to others: the built world's fields, ids and the manifest (01); the stage contract, `Pin`, `RepairRequest`, the cache
and how overrides are applied (03); what each stage does with an ask, its checks' algorithms and its levers (04, 05, 06). Where
this document shows a layer field or a lever name it is an example and 01, 03 or the stage's document wins. Names from 01 and 03
are used as they wrote them (`setting.seed`, `setting.seeds`, `layers.<layer>: {from: <world id>}`, `checks.waive`, `Pin.path`,
`optional: true`, ids slugged). Three places where this document differs from them are listed in the closing note.

## 2. What exists today

Read on `4e9dd9b4` unless marked. *Checked* = read or run by me; *inferred* = taken from a note.

### 2.1 What an author can write, and who reads it

There is no one input. A world is asked for in four places at once:

1. **A `generate:` block** in a spec file (`landgen/write.py:263`). *Checked.* `_conf` (`write.py:34-37`) keeps only the keys
   that are in `vocab.DEFAULTS` (51 keys, `vocab.py:7-60`) plus `features`, `configuration_params` and `roads`; `_generate` reads
   eleven more straight from the block: `seed` (`:267`; else the file's `seed`, else 1), `places` (`:276`, `:285`), `coast_side`
   (`:278`), `bounds` (`:446`), `sim` (`:448`), `require` and `warn_only` (`:456`), `allow` (`:483`), and the two private keys
   pass 1 writes for pass 2, `_people` and `_names` (`:265-266`). **Any other key under `generate:` is dropped with no message.**
2. **The rest of the same file** (calendar, lifespan, cast, packs, days, `population:`, ...), merged over its `base:`
   (`_base_settings`, `write.py:40-47`), handed whole to the engine `World`s the checks build (`:511`, `:575`, `:626-628`) and to
   the people build (`_merged_for_people`, `:586-590`). The generator itself reads `calendar.season_days` (`settle.py:62`, `:318`),
   `days` (default 24, `write.py:511`), `packs` (`:488`), `cast.middle` and `describe` (`:299-302`). *Checked.*
3. **A Python script** that builds the block, calls `write.generate`, and then edits the world it gets back (survey §2; 18
   scripts and the calibration maker, 3,400 lines by `wc`). *Checked* for the four rewritten in full in §4.2 and for
   `make_ladder`, `make_nutrition_runs`, `make_peoples`; the rest by docstring and function list.
4. **Run-time keys in the world file** that the engine or the gate reads later: `gate.waive` (`landgen/gate_check.py:190-198`,
   each waiver needing a reason), `skills` (`engine/livelihoods.py:259-304`, `:453`), `wild.kinds_off`, `runs_off`,
   `resident_fish` (`wild/switches.py:6-16`), `packs`, `packs_off`, `systems` (`engine/packs.py:25-30`). *Checked.*

Because `generate:` is dropped from the output (`write.py:430`), only 4 of the 178 spec files that load as YAML still hold one
(ran: a walk of `cybertron2/specs/**/*.yaml`: `twin_bays_gen.yaml` and three under `ladder/`). For every other generated world
the statement exists only as the arguments of a script.

**What is in use** (ran: the `spec()` functions of the five generate-then-patch scripts, 11 statements in all, their blocks
counted). `generate` keys: `seed`, `settlements`, `features`, `places` (11 each), `household_size`, `warn_only`, `bounds`, `sim`
(10), `spacing_km`, `wild_nodes` (6), `size_km`, `settled`, `roads` (5), `configuration` (2), `wild_shore` (1). Feature kinds:
system 29, massif 18, river 16, wild 8, ore 7, geology 6, coast 5, basin 5, lake 1, inlet 1, ridge 1, ring 1. Pin keys: `within`
86, `at` 82, `soil` 80, `vacant` 70, `room` 70, `land` 67, `on` 28, `fish` 27, `households` 26, `food_share` 24, `resources` 16,
`has` 12, `heat_share` 12, `mix` 3, `days_out` 3, `plenty_of` 3, `lake_km2` 1. None of the 11 blocks holds a key `_conf` drops,
so the silent drop has not bitten these scripts; it bites anyone who writes the designed `region:` or `targets:` (*inferred*:
spec_and_checks.md §A). `warn_only: [capacity]` is in 10 of the 11.

### 2.2 The grammar as built, part by part

| Part | As built | Where | Faults |
|---|---|---|---|
| Land settings | 51 defaults, any overridable by name; about 36 are constants of the land model (`stream_km2` ... `lakes_per_1000km2`), the rest sizes and counts; `incision_m` is read by nothing (ran: no reader outside `vocab.py`) | `vocab.py:7-60` | intent (extent, climate) and calibration constants share one flat table; a world may quietly change a model constant |
| Configuration | one of 18 names; `configuration_params` overrides a named shape's values; an unknown or waiting name raises | `macro.py:241-257`, `vocab.py:137-216` | |
| Features | macro primitives in window fractions: sea, coast, inlet, landmass, ridge, ring, massif, plateau, scarp, basin, lake, fen, geology, ore, wild, system, river; an unknown kind raises | `macro.py:101-238` | a shape to lay, not an outcome to hold: `lake` digs 25 m and sets `lake_ok` (`:191-195`) and nothing later checks that a lake stands there or how large |
| Words that add shapes | `on: sea` or `is: [by the sea]` adds a coast; `terrain: hills` or `is: [in the hills]` a massif at a fixed point; `is: [on an island]` a sea and a landmass | `write.py:276-283` | special cases in the writer; the massif's place is a constant |
| Siting pins | `at` (anchor name or km) with `within` (4 km); `terrain`; `on` river, big river, sea, lake (with `lake_km2`, default 1.0); `resources`; `soil`; `wet`, `dry`, `sheltered`, `exposed`; `has` ford, mill site, brine spring; `days_out`; `at a crossroads`; `remote` | `settle.py:94-159`, `:162-230` | `on` with any other value: no test, no message (`:115-126`); `resources`: anything but `copper` is read as stone ground (`:128`); `has` with any other word: nothing (`:147-156`); `kind: wild`: the place is left out (`:178-179`); a soil no site holds is dropped from siting and clamped onto the land instead (`:187-190`); `days_out` is a straight-line band (`:215-217`) |
| Size and land pins | `households`; `vacant`, `room`, `land`, `mix`, `cells`, `fish`; `land: land-pressed | land-rich`; `short_of`, `plenty_of`; `food_share`, `heat_share` | `settle.py:562-597`, `:352-397` | `short_of` and `plenty_of` read only `wood` and `food` (`:579-588`); `take()` returns a short count with no finding (`:269-297`); a village gets at most two water cells (`:328-336`) |
| Roads | `roads: [[a, b], ...]`: only these are built; a named place that is missing raises | `roads.py:263-271` | no length in days can be stated |
| People, forward | `bounds` (`acting`, `children_max`, `youths_min`, `per_min`, `per_spread`), `sim` (`start`, `fertility`, `leave`), written over defaults by the generator (`write.py:446-448`); per line `acting`, `min_adults`, `crafts`, `tools`, `holdings`, `head_model`, `aim` | `engine/generate.py:215-262`, `:392-467` | bounds are a filter over up to 600 × 300 simulated histories, not a statement of who lives there |
| People, backward | `population: {build: backward, span, households: {<line>: {members | form}}, forms, size, off, off_days, found}` | `peoplegen/world.py:8-18`, `:76-100`, `:226-242` | opt-in; no committed spec sets it (survey §2) |
| Livelihoods | `skills: {depth, households: {<hh>: {livelihoods, experts, experts_n}}, agents: {<n>: {band}}, couple: {...}, cast}`; filled only when a script calls `livelihoods.fill` | `engine/livelihoods.py:259-304`; `specs/make_eelmouth.py:39-46`, `:86` | never called by the generator (survey §0.1) |
| Packs | `packs: [...]`, `packs_off: [...]` (only a default-on pack), old files `systems`; `wild: {kinds_off, runs_off, resident_fish}`, each name checked | `engine/packs.py:25-30`; `wild/switches.py` | |
| Checks | `require` raises a design check to a refusal; `capacity` and `access gates` are required by default; `warn_only` takes a check out of that set; `allow` lets a refuse-level economy check fail; `gate.waive: {P20: "why"}` at the run's start | `write.py:456`, `:483-487`; `gate_check.py:190-198` | four mechanisms; only `gate.waive` asks for a reason; "every pin met" and "access gates" are constants (`write.py:618`, `:671`); a waived check is reported as if it had run as required (README §5a) |
| Base | `base: <path>`; maps merge, lists replace; resolved when the file is read, and again at every run | `engine/world.py:77-81`, `:105-115`; `write.py:40-47` | nothing records which base bytes a variant was built from (README §5a); a key cannot be removed in a variant |
| Run settings | `days`, `cast`, `household_models`, `view`, `evening`, `tags`, `ages`, `llm`, `memory`, `prompt`, `learning`, `bot_travel`, `bot_reap`, `script`, in the same file as the world; the cast is written onto each person at generation | `engine/run.py:827-838`; `engine/generate.py:410-433` | one world cannot be run under two casts without a second world file |

### 2.3 Faults the research found in this area

- **Nothing of the ask survives** (README §1.4; *checked*, `write.py:430`); the report's `pins` and `generated` are created empty
  and never filled (`write.py:267`; *checked* by 03).
- **Much of what can be said is dropped silently** (generator_fill_repair §1; each drop *checked* above in §2.2).
- **The scripts are the real statement language** (survey §2, patch_scripts.md): of the patch kinds, crafts are set by 12
  scripts, buildings by 13, stores by 13, gear by 14, kept lines by 13.
- **Selection by filter.** `make_water_worlds.py` keeps a lake world only if `ok()` holds: `lake_km2_at_home >= 1.0` (`:505`),
  measured in the village's home and ring areas (`lake_check`, `:416-428`). A seed that passed every check and misses this is
  skipped with `continue` and no line printed (`:526-527`). *Checked.* The world kept is the first of ten seeds that passes
  (`:510`, `:531`).
- **Checks run before the patches** (`make_water_worlds.py:461` then `:463-479`; *checked*).
- **Bases drift** (README §5a; *inferred* for the count of nine unbuildable bases).
- **Two keys are not strings** (01 §2.2 fault 3: `children: {on: true}` loads with the boolean key `True`; *checked* by me on
  `hollins_s7.yaml`, whose `children` holds `{True: True, 'dial': 'low'}`).
- **Determinism.** 03 §2.5 found the `write.py:82` fault in 2 of 11 hash seeds. Nothing in this document's "byte-identical"
  steps is a claim until it is checked under 03's 16-seed process test (O1).

## 3. The design

### 3.1 Three files, and the rule that divides them

| File | Says | Read by | Kept |
|---|---|---|---|
| **statement** (`statements/<name>.statement.yaml`) | what world is wanted | the generator only | resolved, in the built world as `statement.yaml` (01 §3.4) |
| **settings** (`statements/settings/<name>.settings.yaml`) | how a world is run: days, cast, view, prompts, memory, bots, kept lines, scripted acts | the engine only | resolved, in the run |
| **run** (a file or the command line) | which built world, which settings, where the output goes | the run command | `run.json` (01 §3.12) |

**The dividing rule, which is a test and not a list:** a key belongs in the statement if any stage's `make`, `check` or `repair`
reads it (03 §3.3's declared reads decide this); it belongs in the settings if only the engine's run loop, prompts or model
calls read it. A key both would read is a statement key, and the engine reads its value from the built world. So the calendar
(the season the world starts in, the year's length) and the lifespan are statement keys: holdings, people and ecology are made
for a date and a year. Days, cast, view, prompt and memory are settings: no stage reads them.

One thing crosses the line today and is handled explicitly: checks "over the run" (economy's food and heat over the run, the
runway) read `days` (`write.py:511`; `make_ladder.py:72`). They are **run checks** (D2-180's second kind, 03's `CheckKind =
"run"`). The statement may say what run it is built for (`checks.for_run`, §3.11); those checks are evaluated at build against
that, and again at a run's start against the run's own settings if they differ.

Statements live in a new top-level `statements/` (03's open question 10: agreed, so hashes over `cybertron2/` stop moving when
a statement is edited).

### 3.2 The statement at a glance

```yaml
statement: 1                    # the grammar's version; required
name: water_lake                # a label; not part of the build key (§3.12)
notes: "Brief 5's lake world."  # free text; never read by a stage
base: water_base.statement.yaml # optional; resolved before stage resolve (§3.12)

setting: {...}                  # §3.3  the region: extent, seed, configuration, climate, calendar, how long settled
features: {...}                 # §3.4  natural features asked for as outcomes, keyed by id
places: {...}                   # §3.5  each place: must, aim, lean, not, households, livelihoods, things
links: [...]                    # §3.6  what holds between two places: a road, days apart, a good that flows
society: {...}                  # §3.7  the population: its build, the present as input or a mix, the history's span
packs: {...}                    # §3.8  which features of the engine this world holds
layers: {...}                   # §3.9  any layer given by hand, loaded from a built world, or declared absent
overrides: {...}                # §3.10 typed changes at the owning stage, before its checks
checks: {...}                   # §3.11 design checks required or waived, each waiver with its reason
```

Nine keys under the proposal's eight parts: `links` is the proposal's "links between places", written beside `places` because a
link belongs to two places. Every part is optional; the empty statement `{statement: 1}` asks for the default world of seed 1.

**Types used throughout.**

| Type | Written | Meaning |
|---|---|---|
| `Name` | a string | a stated name; its id is its slug (01 §3.2 rule 2); two names with one slug are refused |
| `Point` | `[x, y]` | km from the window's south-west corner, x east, y north |
| | `{frac: [fx, fy]}` | window fractions, exactly as today's primitives (kept so a legacy block converts without a rounding) |
| | a `Name` | a stated place or feature (its site, once made), or an anchor `<feature id>.<anchor>` (`north_bay.head`: `macro.py:100`) |
| `Region` | `north`, `south`, `east`, `west`, `centre`, `north-east`, ... | a third of the window on that side (a ninth for a corner) |
| | `{box: [x0, y0, x1, y1]}` in km, or `{frac_box: [...]}` | |
| | a feature id | inside that feature ("in the hills": `in: east_hills`) |
| `Quantity` | a number `3` | about 3, within the word's default tolerance (a definition, `calibrate`) |
| | `{about: 3, within: 1}` or `{about: 3, within_pct: 25}` | a band |
| | `{min: 2}`, `{max: 6}`, `{min: 2, max: 6}` | bounds |
| `Count` | an integer, or `{min, max}` | |
| `Word` | a string `on a big river`, or a one-key map `{on: the_mere}`, `{copper: {within_km: 2}}` | a place word from the registry (§3.5) with its argument |
| `Reason` | a non-empty string | why; required wherever a check is waived or a fact overridden |
| `Selector` | an id, or `{kind, where, pick}` | §3.10 |

A map's keys are always strings. A non-string key (YAML 1.1 reads a bare `on:` as the boolean `True`) is refused in a version-1
statement with the line and the fix ("write 'on'"); 01 keeps `statement.yaml` as YAML so that the two legacy cases survive in
version-0 files (§4.1).

### 3.3 `setting`

```yaml
setting:
  seed: 7
  seeds: {people: 11}             # one stage's seed, by stage name (03 §3.10 rule 4): same land, other people
  extent_km: 50                   # the window's side
  cell_km: 0.15
  configuration: twin bays split by a spur
  configuration_params: {spur: {height: 420}}
  climate: {type: temperate, rain_mm: 900, temperature_c: 9.0, lapse_c_km: 6.5, wind: west, era: steady}
  sea_level_m: 0.0
  relief: {base_m: 60, relief_m: 100, tilt_m_km: 0.8, datum_m: 0}
  settled: settled                # frontier | settled | long settled | a wood share 0..1
  calendar: {season: summer, day: 3, season_days: 8}
  lifespan: 64
  settlement:
    count: 4                      # places in all, stated and drawn
    spacing_km: 17                # a lean (fill and repair §6: it gives to 10 km)
    households: [2, 3]            # an unstated village's households
    household_size: 5
    parcels: [6, 15]
    reach_km: 2.5
    road_day_hours: 8
    people_to_capacity: [0.6, 0.7]     # D2-161
    wild_places: {min_km2: 10, min_hours: 4, most: null, shore: false}
  richness: 1.0                   # reserved (Q-45 decision 2): refused as "not built" until the richness field exists
  model: {lake_min_km2: 0.5}      # a land-model constant changed for this world: see below
  definitions: {physics: {heat: {cold: 5}}}   # today's top-level `physics:`: changes the definitions snapshot (01 §3.3)
```

| Key | Type | Default | Read by (stage) |
|---|---|---|---|
| `seed` | int | 1 | every generated variant |
| `seeds.<stage>` | int | `seed` | that stage |
| `extent_km`, `cell_km` | km | 50, 0.15 | land |
| `configuration` | one of `vocab.CONFIGS` | none (plain land) | land |
| `configuration_params` | `{shape name: {field: value}}` | | land; a shape name the configuration lacks is refused (today it is ignored: `macro.py:252-254`) |
| `climate.type` | `temperate` | `temperate` | land, climate; another value is refused until an envelope exists |
| `climate.rain_mm`, `temperature_c`, `lapse_c_km`, `wind` | mm a year, °C, °C a km, a side | 900, 9.0, 6.5, west | land, climate |
| `climate.era` | as `engine/climate.py` | none | climate, ecology (the history's years) |
| `sea_level_m`, `relief.*` | m | 0; 60, 100, 0.8, 0 | land |
| `settled` | word or share | `settled` | settlement |
| `calendar`, `lifespan` | as today | season_days 6; `life.lifespan()` | holdings, people, ecology |
| `settlement.*` | as shown | as shown (today's `DEFAULTS`) | settlement, holdings |
| `model.<constant>` | by constant | the definition | land, settlement |
| `definitions.<table>` | a merge over the definitions | | resolve (the snapshot) |

**`setting.model` is the honest home of the 36 land-model constants** (`stream_km2`, `breach_max_m`, `lake_m`, `clay_n`, ...:
§4.1). They are definitions with `calibrate` status, not intent. A statement may still change one (the calibration suite does),
but each change is recorded as an override-origin fact and listed in the report under "model constants changed", and a golden
statement may not hold one. That keeps DV-4 visible: a constant moved so one world passes shows in that world's report.

### 3.4 `features`: natural features asked for as outcomes

A map keyed by the feature's id (so a variant can change one feature through `base:`, and 03's pin path `features.<id>.<key>`
is unique). The id is a `Name`; the built feature record takes it as its stated id (01 §3.2: `water:lake:<cell>` for a drawn
lake, the stated slug for a stated one).

```yaml
features:
  the_mere:
    kind: lake
    area_km2: {about: 3, within: 1}
    near: {place: Meresby, within_km: 2}
    fed_by: the_brook               # another feature id
    outlet: south                   # a Region the outflow leaves by
  the_river:
    kind: river
    class: large                    # stream | river | medium | large (vocab's classes by drained area)
    in: south                       # "a big river through the south"
    through: [Saltwell, Millham]    # passes within each place's reach, in this order downstream
    from: north_fells
    to: {edge: south}
  lode:
    kind: seam
    ore: copper
    in: east_hills                  # "copper in the hills"
  east_hills:
    kind: hills
    at: {frac: [0.72, 0.62]}
    height_m: {about: 340, within_pct: 20}
  saltings:
    kind: saltmarsh
    area_km2: {min: 0.3}
    near: {place: Weirford, within_km: 12}
    strength: aim                   # default must; an aim is reported with its gap, never refused
```

**Common keys of every feature.**

| Key | Type | Default | Meaning |
|---|---|---|---|
| `kind` | see the table below | required | |
| `strength` | `must` or `aim` or `lean` | `must` | as §3.5's strengths; a feature is a fact, so a `must` may shape the land locally (QV-7) |
| where: one of `at`, `near`, `in`, `through`, `between` | `Point`; `{place or feature, within_km}`; `Region`; a list of `Point`; two `Name`s | none: the stage chooses, by the land (fill and repair §7.1: "where the land comes nearest to holding the fact") | |
| `shape` | the kind's primitive parameters, exactly `macro.py`'s (`r`, `width`, `gaps`, `gap_depth`, `side`, ...) | none | laid as given; its origin is `by_hand`; the outcome is still measured and checked |
| `absent` | `true` | | the feature must not exist in its region ("no lake in the vale"); only for kinds with an outcome check |

**Kinds, what each asks, and how it maps to the stages.** "Control" is what stage `land` receives (today's primitive); "record"
is the record stage `features` must bind the ask to (01 §3.6); "outcome" is what stage `features` measures on that record
after the land is made, and so what its check holds against the ask (04 owns the check's algorithm and the levers).

| `kind` | Keys with a tolerance (`Quantity`) | Control (land) | Record (features) | Outcome check | Today |
|---|---|---|---|---|---|
| `lake` | `area_km2`, `depth_m`; `fed_by`, `outlet` | none in the raw land by default: the lake is made on the breached land (fill and repair §7.3); with `shape`, a `lake` primitive | water body, `kind: lake` | `km2` in the band; within `near`; has an outlet unless `closed: true` | `lake` primitive, never checked |
| `river` | `class`, `discharge_m3s`; `through`, `from`, `to`, `meander` | a laid river along the land's own drainage through the points (fill and repair §7.1) | the reaches on its course, one `name`, linked by `down` | each `through` point within reach of a reach of at least `class`; course continuous to `to` | `river` primitive; "laid rivers run where laid" (`write.py:612-617`) |
| `sea`, `coast` | `side`; `share` of the window | `sea`, `coast` | `water:sea` | sea cells on that side; share in band | `sea`, `coast`; `on: sea` adds a coast |
| `inlet`, `estuary` | `from`, `to`, `width_km`, `tidal` | `inlet` | part of `water:sea`; saltmarsh beside it if `tidal` | sea reaches within 1 km of `to` | `inlet` |
| `island`, `landmass` | `at`, `radius_km` | `sea` and `landmass` | none (land) | land at `at`, sea all round | `landmass`; `is: [on an island]` |
| `hills`, `ridge`, `ring`, `plateau`, `scarp` | `height_m`; `passes: Count` | `massif`, `ridge`, `ring`, `plateau`, `scarp` | none (land); passes become `ford`-like point features if 04 records them | the terrain share `hills` or higher in the feature's footprint; each stated pass lower than its flanks by `PASS_M` | the same primitives; `terrain: hills` adds a massif |
| `basin` | `depth_m` | `basin` | none | lower than its rim | `basin` |
| `fen` | `area_km2` | `fen`, `system: fen` | `fen:<cell>` | ecosystem fen, reedbed, carr or wet grassland over the band | `fen`, `system` |
| `saltmarsh` | `area_km2` | a tidal inlet to the place (fill and repair §7.1) | (cover) | ecosystem saltmarsh over the band, in a parcel-reachable place if `near` names a place | none (QV: "rarely reaches a village's parcels", fill and repair History 8 Dec) |
| `wood`, `wildwood` | `area_km2`, `depth: edge|interior|core` | `wild` | `wood:<cell>` | forest cover over the band; core band present if asked | `wild` |
| `geology` | `texture`: sand, loam, clay, chalk, peat | `geology` | none | texture share in the footprint | `geology` |
| `system` | `system`: one of `macro.SYSTEMS` | `system` | none | the system's promise (`vocab.PROMISES`) in the footprint | `system` |
| `seam` | `ore` (`copper`); `stock: Quantity` in engine units | `ore` box on the nearest slope; a knoll first where there is none | `seam:<cell>` | ore cells inside `in` or `near` | `ore` |
| `stone` | | a massif or rock outcrop | (cover rock) | rock, hills or chalk terrain within `near` | `resources: [stone]` |
| `spring` | `water`: `fresh` or `brine` | none | `spring:<cell>` | a spring cell within `near` | `has: [brine spring]`, put on a parcel by the writer |
| `ford`, `pass` | `on`: a road `[A, B]` or a river id | none | `ford:<cell>` | a ford on that road or river | found by roads, never asked |

Rules:

1. **An ask is measured where the engine will read it.** A feature near a place is met only if the place's own ground holds
   it (fill and repair History 8 Dec: 43 of 72 by parcels against the fill's own masks). So the `near: {place}` form compiles
   to two checks: the feature's own (stage `features`) and the place's (stage `settlement`: the feature's cells within the
   place's home or ring area, or in a parcel). The second is the place word of §3.5; writing either gives both.
2. **Tolerances are stated or come from the word.** `area_km2: 3` means about 3 within the default tolerance of `lake.area_km2`
   in the definitions (a working value of 25%, `calibrate`: a guess, to be set from the range report, not from one world).
3. **A `must` feature may shape land near where it is wanted; an `aim` or `lean` never does** (QV-7). A `must` with a quantity
   (`area_km2`) shapes the land for the fact "a lake of about this size here"; this is the one place a number rides on a fact,
   and the proposal's lake case (§9) is exactly it. The stage's lever is 04's (`features/lake_level` in 03's example).
4. **A region fact** (a `sea` when the configuration has none) is a statement about `setting`: with no `configuration` stated
   it selects among configurations; against a stated configuration that cannot hold it, it is refused by name at stage
   resolve, before any land is made (QV-7's second half).
5. **Every ask gets a verdict:** `met`, `met by repair`, `refused`, `waived`, or for an aim `gap: <value>` (01's `pins` in
   `report.json`, with status values `met | repaired | refused | waived`; this document adds `gap` for aims and `ranked` for
   leans, and asks 01 to admit them).
6. **Features the statement does not name still exist** (drawn rivers, hollows that hold water): their records carry origin
   `drawn`. `setting.model` and the configuration govern them; the statement governs only what it names.

**The lake asked as an outcome, in place of `ok()`.** Today: a `lake` primitive in hope, `on: lake` with `lake_km2: 2.0` to
site by it, then a script filter on a third measure (at least 1 km² of lake in the village's home and ring). As a statement:

```yaml
features:
  the_mere: {kind: lake, area_km2: {min: 2}, near: {place: Meresby, within_km: 2}}
places:
  Meresby:
    must: [{on: the_mere}, {water in reach: {of: the_mere, km2: {min: 1}}}]
```

The first line is checked by `features` (`km2 >= 2`, within 2 km of Meresby's site), the place words by `settlement` (the
site beside it; at least 1 km² of its cells in Meresby's home and ring areas, which is `lake_check`'s measure). A seed whose
land cannot hold it is repaired (the lake's level, then the site) or **refused by name**, and that line is in the attempts log
with its measures; no seed is dropped by a filter, so nothing needs `keep_if`. If an author still wants selection on a measure
no word states, 03's `keep_if` with a named filter stays available and is logged as `set_aside`; a golden statement may not use
one.

### 3.5 `places`

A map keyed by the place's `Name`.

```yaml
places:
  Eelmouth:
    kind: village                 # village | vacant | wild | off_map ; default village
    at: {frac: [0.5, 0.36]}       # optional: a Point, with within_km (default 4)
    within_km: 1.5
    founded: -16                  # years before day 0; optional
    must: [on a big river, by the sea, {has: brine spring}]
    aim: {food_share: 0.6, heat_share: {about: 0.7, within: 0.1}}
    lean: [rich soil, sheltered]
    not: [farming]                # a livelihood, a thing or a word that must not hold here
    households: 3                 # a Count, or a map of households (below)
    livelihoods: {fisher: 2, salter: 1}      # by household count; the rest drawn from what the land affords
    things: {weir: 1, salt house: 1}         # holdings of livelihoods.HOLDINGS, or a building kind
    stores: to the harvest        # or {days: 8}; default: the holdings stage's rule
    room: 2                       # vacant only: households it could hold
    land: {open: 0.35, wood: 0.45, waste: 0.05, rock: 0.15}   # vacant only: a mix, or one of open | wood | waste | rock
```

**Strengths** (fill and repair §3.1; they are 03's `Pin.strength` values `must`, `aim`, `lean`):

| Key | Holds | Unmet |
|---|---|---|
| `must` | a list of `Word`s | repaired by the word's levers, the land included if the word is a fact; else refused by name with the musts in conflict |
| `aim` | a map `word: Quantity` | repaired by use and people within bounds, never by land; else reported with the gap and the levers that would close it |
| `lean` | a list of `Word`s, optionally `{word: ..., weight: 2}` | a weight in the candidates' order; reported with the rank of the choice; never refused |
| `not` | a list of livelihood names, thing names or `Word`s | a forbid at the stage that decides it; a must (refused by name if it cannot hold) |

The dedicated keys carry a default strength so the common case is short: `at`, `households`, `livelihoods`, `things`, `kind`,
`founded` are musts; `stores` is an aim. To hold one at another strength write it as a word under the other key
(`lean: [{livelihood: fisher}]`). A word may appear once in each list of a place; its `Pin.path` is
`places.<Name>.<strength>.<word>` (03's `places.Meresby.must.water` form), so every pin has one path.

**A word under a strength its registry row does not allow is refused**: a quantity under `must` only if the row says the
number is part of a fact (a lake's area); an adjective under `must` only if the row has a test with a threshold.

**The place vocabulary** (`cybertron2/gen/words.py`, one row a word: `name`, `arg` schema, `scope`, `stage`, `fact`,
`strengths`, `test`, `levers`, `outcome`, `status`; the four parts of fill and repair §4 with a schema and a status added). The
words, with their status today: **built** = some code tests it now; **partly** = sited by, not checked on the parcels;
**new** = the registry row is this design's.

| Word | Argument | Default | Stage | Today |
|---|---|---|---|---|
| `on a river`, `on a big river` | `{feature: id}` optional | must | settlement (site); features if unmet | built (`on: river`, `on: big river`) |
| `on: <lake id>` / `on a lake` | `{km2: Quantity}` | must | settlement; features | partly (`on: lake`, `lake_km2`) |
| `by the sea` | | must | settlement; resolve (region) | built (`on: sea`; adds a coast) |
| `on an island` | | must | resolve, land | built as a shape |
| `in the hills`, `terrain: <name>` | a terrain of `physical.TERRAIN_NAMES` | must | settlement; land | built |
| `water in reach` | `{of: feature, km2: Quantity}` | must | settlement | new (the script's `ok()`) |
| `copper`, `stone` | `{within_km}` (default the reach) | must | settlement; features (`seam`, `stone`) | built (`resources`); any other resource word is refused, not read as stone |
| `fen`, `downs`, `woods`, `salt marsh` | `{within_km}` | must | settlement; features | new (fill and repair §7.1; measured on parcels) |
| `has: ford`, `has: mill site`, `has: brine spring` | | must | settlement; features (`spring`) | built; brine partly (no effect on the site) |
| `fish` | | must | settlement (water cells in the place's ground) | built for vacant places only (`settle.py:394`) |
| `days from` | `{place, days: Quantity}` | must | settlement, roads | partly (`days_out`, a straight line) |
| `at a crossroads`, `remote` | | lean (must if written under `must`) | settlement | built |
| `rich soil`, `poor soil`, `fair soil` | | lean | settlement | built as a pin with a silent clamp (`soil`); as a lean it ranks sites and nothing is clamped; under `must` the site must hold it or the place is refused (the clamp goes: a quantity is never met by editing land, QV-7) |
| `wet`, `dry`, `sheltered`, `exposed` | | lean | settlement | built |
| `land-pressed`, `land-rich` | | aim on `people_to_capacity` | settlement | built (`land`) |
| `short of`, `plenty of` | `wood`, `food`; later `stone`, `grazing`, `water` | aim | settlement, holdings | built for wood and food; any other is refused |
| `food_share`, `heat_share` | `Quantity` | aim | settlement, holdings, livelihoods | built (`food_share` met "as near as a plot allows") |
| `burden` | `Quantity` (share of people on the road for food) | aim | settlement, livelihoods | new (the ladder's search) |
| `livelihood` | a row of `livelihoods.ROWS` with `status: built` | must | livelihoods; its `fits` a site must (settlement), its `depends.needs` a reach must (livelihoods, links) | new in the generator (QV-8) |

A word whose status is not `built` in the code that runs is **refused by name as "not built"**, never accepted and ignored
(the rule `livelihoods.fill` already applies to a livelihood row, P15, `livelihoods.py:281`). The registry is the single list
validation reads; a stage that tests a word declares it there, and a test asserts every row has a stage that claims it.

**Households of a place.** `households: 3` is a count. A map states them:

```yaml
    households:
      Marsh:   {livelihoods: [fisher], experts: [weir_and_nets], holds: [weir], size: 5}
      Brook:   {livelihoods: [salter, fisher], experts: [the_pan], holds: [salt house, {parcel: brine spring}]}
      Shepherd: {livelihoods: [fisher], experts: [keeping],
                 members: [{age: 42, sex: m, role: head}, {age: 38, sex: f, role: spouse}, {age: 9, sex: f}]}
      "*": {count: 1}             # one more, drawn
```

| Key | Type | Meaning | Today |
|---|---|---|---|
| `livelihoods` | list of row names, the first the core | | `skills.households.<hh>.livelihoods` |
| `experts`, `experts_n` | specialism names; int | D2-270: follows household size unless set | `skills.households.<hh>.experts`, `experts_n` |
| `holds` | things (`HOLDINGS` keys), `{parcel: <cover or feature>}`, `{herd: {oxen: 2}}`, `{goods: {coin: 30}}` | what it holds at day 0; D2-270: two chokepoints in one household only when stated | scripts |
| `size`, `form`, `members` | Count; a form of `peoplegen` (`couple_children`, `couple_old`, `three_generations`, `widow_alone`); members with `age`, `sex`, `role`, `name` | the present, pinned | `population.households.<line>` |
| `crafts` | `{technique: {level, skill}}` | a craft stated outright (an arm's skill) | scripts |
| `memories` | list of text | part of the household's past, true of the world; checked only for length | scripts |

A household is stated once, here, under its place. `society` (§3.7) holds only what is true of the whole population.

### 3.6 `links`

```yaml
links:
  - {between: [Brookend, Hollins], road: true, days: {max: 1}}
  - {from: Brookend, to: Hollins, gives: grain}        # a dependence, stated
  - {between: [Saltwell, Millham], on: the_river, order: downstream}   # Saltwell above Millham on the river
only_stated_roads: false          # true: no road but those links with road: true (today's `roads:`)
```

| Key | Type | Check (stage) | Today |
|---|---|---|---|
| `between` or `from`, `to` | two place `Name`s | both exist (resolve) | |
| `road` | bool | a road joins them directly (settlement) | `generate.roads` |
| `days` | `Quantity`, by road | the road's days in the band (settlement; lever: another site pair, fill and repair §6) | `days_out`, straight line |
| `gives` | a good | `to` needs it and `from`'s livelihoods give it within the days (livelihoods) | none |
| `on`, `order` | a river id; `downstream` | `from`'s water is upstream of `to`'s on that river (features, settlement) | `river_check` in a script |
| `strength` | must, aim, lean | default must | |

### 3.7 `society`

```yaml
society:
  build: backward                 # backward | forward | by_hand ; default: see below
  span_years: 80                  # the history's length (Q-45 asks 80 or 200; 80 is the bridge's default taken)
  mix: {couple_children: 0.7, couple_old: 0.1, three_generations: 0.2}   # shares below 1; counts of 1 or more are exact
  household_size: [3, 7]
  off_map: {name: Kingsmarket, days: 2}      # the only place outside spouses and founders may come from
  kin_between_places: true
  people:                         # a pin on a named person, wherever they live
    "Marsh.0": {name: Peter, band: expert}
  skills: {depth: full}
  couplings: {capital_knowledge: true, livelihood_land: true, crafts_capital: true, gates: true}
  forward: {bounds: {per_min: 2, per_spread: 3, children_max: 4}, sim: {start: -26}}
```

| Key | Type | Default | Notes |
|---|---|---|---|
| `build` | variant of stage `people` | `forward` while Q-45 decision 3 is open (it is what every committed world uses); `backward` once it is taken | `by_hand` is selected by `layers.people` |
| `span_years` | int | 80 | backward only; Q-45 |
| `mix`, `household_size` | forms and shares; `[lo, hi]` | `peoplegen.world.FORMS`; `[3, 7]` | backward only; the mix is drawn into an explicit list by keyed draws, and that list is in `people.json` |
| `off_map` | `{name, days}`, or the `Name` of a place with `kind: off_map` | none: everyone is from the map | Q-45's question 4 |
| `kin_between_places` | bool | true | Q-45's question 3 |
| `people.<id>` | `{name, band, age, sex, role}` | | `skills.agents`; `population.households.*.members[].name` |
| `skills.depth` | `full` or `none` | `full` | `skills.depth` |
| `couplings.<name>` | bool; false needs `checks.waive` naming it | all true | D2-270: "may be turned off one by one, only by an explicit setting" |
| `forward.bounds`, `forward.sim` | today's maps | today's generator defaults (`write.py:446-448`) | forward only |

**Validation across the two builds.** Under `build: forward`, a `members`, `form` or `mix` is refused ("the forward build
cannot pin the present: set `society.build: backward`"); under `backward`, `forward.*` is refused. So no key is read by one
build and silently ignored by the other.

What the people stage receives is therefore, in both builds: the households (from `places.*.households` and the holdings
layer), each one's place, the road days between places (from the settlement layer, replacing `peoplegen.world.road_days`'s own
graph walk), the calendar and lifespan, and this part. It is `peoplegen.world.build`'s input with the land's layers in place of
a half-written world dict (05 owns the stage).

### 3.8 `packs`

```yaml
packs:
  wild: {kinds_off: [game], runs_off: false, resident_fish: false, runs_set_nights: true}
  water: true
  farming: false                  # a default-on pack switched off (today packs_off)
```

A map from pack name to `true`, `false` or its options. A pack name not in `defs.PACKS`, an option the pack does not declare,
or `false` for a pack that is not on by default with nothing depending on it being stated, is refused (`engine/packs.py:26-29`
and `wild/switches.py` already check names). Packs select the definitions snapshot (03 §3.13) and which `GenPart`s join the
plan (03 §3.5), so this part is read by stage resolve and by every stage through `ctx.defs`.

### 3.9 `layers`: by hand, loaded, absent

One key per layer, by 00's layer names: `land`, `features`, `climate`, `places`, `society`, `people`, `livelihoods`,
`ecology`. Each selects 03's variant for the owning stage.

```yaml
layers:
  land: {absent: "a three-house probe; nothing in it reads the land"}     # variant absent (decision 4)
  places: {by_hand: {nodes: {...}, roads: [...]}}                         # variant by_hand, the layer inline in 01's fields
  people: {by_hand: {file: fishing_people.yaml}}                          # or from a file beside the statement
  society: {add: {buildings: {...}}}                                      # hand records beside the made ones (below)
---
layers:
  land: {from: "w:3fa9c1…"}        # variant loaded: that built world's layer, verified by hash (03 §3.2)
  features: {from: "w:3fa9c1…"}
  legacy: {file: ../cybertron2/specs/wenbridge.yaml}   # a whole world in today's format, split into layers by 01's decompose
```

| Form | Variant | Meaning |
|---|---|---|
| `{by_hand: <layer> or {file}}` | `by_hand` | the whole layer as given; validated against 01's schema; nothing filled; every fact `by_hand` |
| `{add: <records>}` | the generated variant, with hand records | records given by hand that the stage must keep and fill around (a household, a building, a parcel, a stock): origin `by_hand`; a stage that cannot fill around a kind of record refuses it by name |
| `{from: <world id>}` | `loaded` | 03's form; the id is a built world's content id, or `{statement: <path>}` resolved to the id of that statement's kept world for the same generator release (the id found is written into the resolved statement, so the built world never depends on a lookup) |
| `{absent: Reason}` | `absent` | the layer does not exist; a stage that needs it refuses at plan time (03 §3.9 `plan`) |
| `legacy: {file}` | `by_hand` for every layer the file holds | the door for the 130 hand-made world files: `format.decompose` (01 §4, step C) cuts today's file into layers; a layer the file cannot give is `absent` with the reason "legacy file" unless stated otherwise |

`add` against `overrides`: an `add` gives a whole record **before** the stage runs, and the stage builds round it; an override
changes a field of a record the stage made, **after** `make`. A thing that could be written either way should be an `add` or,
better, a statement in `places` (intent), because a rebuild under new code re-derives consequences from intent and copies
hand records as they are (the trap failure, proposal principle 6).

### 3.10 `overrides`

A map keyed by a name the author gives each override (so a variant can replace or remove one through `base:`, and the report
can cite it). Shape:

```yaml
overrides:
  mere_fish_half:
    target: {kind: water_body, where: {feature: the_mere}}
    field: fish.K                 # a field of the owning layer that 01 marks overridable
    op: scale                     # set | scale | add | remove | move
    value: 0.5
    reason: "the low-fish arm of the lake pair"
  no_oxen_minehead:
    target: {kind: herd, where: {place: Minehead}, pick: all}
    field: oxen
    op: set
    value: 0
    reason: "the ladder measures carrying on foot (dependence_ladder.md)"
  spring_to_brook:
    target: building:marsh:salt-house          # an id, when the author knows it
    field: household
    op: set
    value: Brook
    reason: "C1 of D2-330"
    optional: false               # the default: a missing target stops the build
    expect: 1                     # how many records the selector must find; default 1, or "any" with pick: all
```

| Key | Type | Rule |
|---|---|---|
| `target` | an id (01 §3.2) or a `Selector` | the kind names the layer and so the stage (03 §3.7: "the kind prefix of an id names its layer") |
| `field` | a path inside the record | must be in the stage's `writes` and marked overridable in 01's field table; cells and anything derived from cells are never overridable (a parcel's cells are a settlement lever, 03 §3.7; land is changed only through `features`, QV-7) |
| `op` | `set` (any type), `scale` and `add` (numbers), `remove` (a record, or a key of a map), `move` (a record's parent: a building's parcel, a herd's parcel) | an op the field's type does not allow is refused at resolve |
| `value` | by op | |
| `reason` | `Reason` | required |
| `optional` | bool, default false | 03: a missing target raises `OverrideTargetMissing` unless optional; then it is recorded as skipped |
| `expect` | int or `any` | the count of records a selector must find; a different count stops the build, naming what was found |
| `at` | a stage name | optional; if given it must equal the owning stage, else refused (a guard against an author's wrong picture) |

**Selectors**, because an author cannot know a drawn thing's id (`parcel:meresby:74383`) and the scripts never do: they say
"the village's smallest household", "its largest water parcel".

```
Selector := id | {kind: <record kind>, where: {<fact>: <value>, ...}, pick: first | all | largest | smallest | keyed, by: <field>}
```

`where` facts are a closed list per kind, each resolved from the owning layer or one upstream of it: `place`, `household`,
`feature`, `cover`, `holds`, `livelihood`, `role`, `stage`, `fittings`. `pick` defaults to requiring exactly one match;
`largest`/`smallest` need `by` (`members`, `size`, `km2`) and break ties by id; `keyed` draws by `key(seed, stage, <override
name>, "pick")`. A selector is resolved by `gen/overrides.py` when the stage's layer exists, and the ids it found are written in
the `override` event with `statement_path: overrides.<name>` (01's field). This differs from 03's wording ("each names a target
id"): the override reaches the orchestrator as ids, but the statement may write a selector.

**When, exactly.** As 03 fixes it: after the owning stage's `make`, before its `check`, and again after each `repair` of that
stage. So the world that is checked is the world that runs, and every stage downstream reads the overridden value. Two
overrides on one `(record, field)` in one resolved statement are refused at apply time with both names.

**Failing loudly, in three places.** At resolve: unknown kind, field, op, or `where` fact; a field not overridable; a missing
reason. At plan: the owning stage's variant is `absent`. At apply: no target, or a count other than `expect`
(`OverrideTargetMissing`, with the nearest ids). None is a warning.

**What an override is for.** Experiment arms and named levers on a made world ("this lake's fish × 0.5", "no oxen at
Minehead"). It is not the way to say what a world is: a livelihood, a holding, a store rule or a feature goes in its own part
so that a rebuild keeps it. Validation warns (a finding, level `report`) when an override touches a field that a statement key
could have stated, naming the key.

### 3.11 `checks`

```yaml
checks:
  require: [dependence, chokepoint]
  waive:
    capacity: "the capacity ladder (D4-102) is this world's check; the allocator's band is narrower than a plot"
    P20: "the graded goal line, D5-1"
    economy.carrying burden: "a designed hardship: the rung's burden is the treatment"
  for_run: {days: 40}
```

| Key | Type | Meaning | Today |
|---|---|---|---|
| `require` | list of check names | a design check whose default level is `warn` refuses for this world (D2-180: "warn, unless the world file requires them") | `generate.require` |
| `waive` | `{check name: Reason}` | a check whose default level is `refuse` does not refuse this world. **It still runs**, its value and bound are recorded, and the finding carries the reason (03's `Finding.waived`) | `generate.warn_only`, `generate.allow`, `gate.waive` |
| `for_run` | `{days: int}`, later other settings a run check reads | what run the world is built for; read only by checks of kind `run` | the file's `days` |

Rules:

1. **One name space.** Check names are 03's stable names (`features.lake_area`, `people.P3`); today's names are accepted as
   aliases through the transition (table in §4.1). An unknown name is refused, with the nearest known.
2. **A reason is required for every waiver** (D2-270's "only by an explicit setting", applied to checks; `gate.waive` already
   refuses a waiver without one). `warn_only` and `allow` have none today: converting a legacy block writes
   `"(legacy: no reason given)"`, which a version-1 statement's validation refuses, so each is written once by a person.
3. **Physics checks cannot be waived** (D2-180: they refuse). The registry marks them; a waiver naming one is refused.
4. **A waiver that did nothing is reported:** if the waived check passed, the finding says "waiver unused". That is how the 31
   files with `warn_only: [capacity]` get cleaned without anyone reading each.
5. **A stated `must` is not a check to waive.** To stop holding a fact, change its strength to `aim` or `lean`, where the
   author can see it. `waive` names checks, never pins.
6. **Run-time waivers** (a gate check that depends on the cast, such as P21's prompt) are in the settings file's `gate.waive`
   (§3.13), since the statement cannot know the cast. Waivers of the admission checks that depend only on the world are here
   (03 §3.16: `admit(compiled, waive=statement.checks.waive)`).

### 3.12 `base:` and what a variant records

```yaml
statement: 1
name: ladder_b13
base: ladder.statement.yaml
places: {Minehead: {aim: {burden: 0.15}}}
overrides: {no_oxen_minehead: null}        # null removes the base's key
```

**Resolution** (`gen/statement.py: resolve`, run before stage resolve builds its plan; it is what stage resolve stores):

1. Read the file as YAML. If it has `base`, resolve the base first (a chain; a cycle is refused), relative to the file's own
   directory. A base must itself be a valid statement of the same grammar version (a version-0 base under a version-1
   variant is converted first).
2. Merge: maps merge key by key; a scalar or a list replaces (today's `world.merge`); **a `null` value removes the key**
   (new). This is why `features`, `places`, `overrides` and `households` are maps: an arm changes one entry without restating
   the rest. `must`, `lean`, `not` and `links` are lists and are replaced whole; to add one word an arm restates the list
   (kept simple on purpose: a list merge by position is how arms drift).
3. Remove `base`. Validate the result (§3.14).
4. Write the resolved statement with the key order of the base, then new keys in the variant's order (`sort_keys=False`, as
   01 §3.4).

**What is recorded.** The manifest's `statement.base[]` (01 §3.3) holds, for each file in the chain, its path as written
and the sha256 of its bytes at resolve. This document adds to that entry `changed`: the list of statement paths whose value
in the resolved statement differs from the base's (`["places.Minehead.aim.burden", "overrides.no_oxen_minehead"]`), computed
at merge. Two arms' manifests then say what distinguishes each from the shared base, and a diff of two built worlds can be read
against it (proposal §9, "a controlled arm").

**What the build keys on.** The resolved statement's content, and not `name`, `notes` or the base's path: two files that
resolve to the same parts ask for the same world. (01 hashes `statement.yaml`'s bytes for `statement.sha`; this document asks
that the attempts log and the cache key on the hash of the parts, as 03 §3.8 already does per stage, so that renaming an arm
does not start a new attempts log. A difference from 01, listed in the note.)

A variant's built world never changes when its base is edited: the resolved statement is in the built world. It changes when
it is rebuilt, and the new manifest shows the base's new hash.

### 3.13 The settings file, and how a run names a world plus settings

```yaml
settings: 1
name: live1_main
base: standard.settings.yaml
days: 40
seed: 5                           # the run's own seed (today the world's `seed` serves both)
cast:
  seats: {head: claude-opus-5-5, keeper: claude-opus-5-5, capable: claude-sonnet-5-5, rest: claude-haiku-5-5, youth: claude-haiku-5-5}
  extra: {head: 0, capable: 2}    # today's opus_extra, sonnet_extra
  households:                     # one model a household, by name or selector (today's household_models)
    - {who: {kind: household, where: {place: Holtham}, pick: smallest, by: members}, model: claude-haiku-5-5}
  people: {Peter: claude-opus-5-5}
  draw: {per: place, over: households, models: [strong, middle, weak], key: 17}   # a keyed draw (make_runs_models)
view: beliefs
evening: true
tags: true
ages: true
prompt: core
learning: record
memory: {kept: {words: 40, schedule: every, every: 3, most: 30}}
llm: {week_stop: 0.99}
children: {enabled: true, dial: low}
bots: {policy: runs, travel: false, reap: ripe}
kept:                             # lines kept for good: goals and other treatments (never part of the world)
  - {who: {kind: person, where: {household: Mason, role: head}}, text: "...", fixed: true}
script: {...}                     # scripted acts, as today
incidents: []
gate: {waive: {P21: "the old prompt is this arm's treatment (D2-331)"}}
```

- **Seats.** The cast maps **seats** to models; a person's seat (`head`, `keeper` of a chokepoint holding, `capable`, `rest`,
  `youth`) is a fact of the world, written by stage `livelihoods` into `livelihoods.json` (05; it is what
  `livelihoods.fill`'s cast rule already computes, `livelihoods.py:453-467`). So scenario_design §2 ("Opus at every pole of
  leverage") is checked on the world (every chokepoint has a keeper seat) and applied by the settings, and one world runs
  under a weak, standard and strong cast with three settings files.
- **Selectors** are §3.10's, resolved against the built world at the run's start; a selector that finds nothing stops the run
  before any model call.
- **`kept` against a household's `memories`.** If it is true of the world and part of someone's past, it is the statement's
  (`memories`). If it is what an arm is given to want, or differs between arms that must share a world, it is a kept line in
  the settings. The goal probe's three arms are one world and three settings files.
- **Unknown keys are refused** as in §3.14. `base:` merges as §3.12.

**A run names a built world by its id and a settings file:**

```
python -m cybertron2.engine.run --world w:3fa9c1… --settings statements/settings/live1_main.settings.yaml --out runs/…
python -m cybertron2.engine.run --world statements/eelmouth.statement.yaml --settings … --out …
```

or a run file `{world: <id or statement path>, settings: <path or inline map>, out: <dir>}`. A statement path is resolved once,
at the start, to the id of its kept world in the store for the current generator release (built first if there is none, and
then the attempts log gains a line); the run records the id, never the path alone. `run.json` gains `settings: {name, sha,
base: [...]}` beside 01 §3.12's `world: {id, ...}`, and `run.db`'s meta holds the resolved settings whole.

**Until the engine reads a built world** it is given one dict, as today: `spec = settings.apply(compile_world(world),
settings)` (`cybertron2/engine/settings.py`), which writes `days`, the view keys, each person's `model` from seats, the kept
lines, and the rest at the top level where `World` and `run.py` read them. 01 keeps `persons.<p>.model` as a transitional
field for byte identity (01 §3.8); it leaves when this function writes it (S-9, with 01's F-14).

### 3.14 Validation: unknown words refused, nothing read silently

`gen/statement.py`:

```python
@dataclass(frozen=True)
class Problem:
    path: str                  # "places.Northby.must.salt marsh"
    kind: str                  # unknown_key | unknown_word | bad_type | bad_ref | not_built | not_allowed | unread | conflict
    text: str                  # what is wrong, the nearest known name, and the fix
    line: int | None           # in the author's file, when known

def read(path: str | Path) -> dict                               # YAML to a dict; non-string keys kept, reported by validate
def resolve(path) -> tuple[dict, list[dict]]                     # the resolved statement, and the base chain [{path, sha, changed}]
def validate(resolved: dict, defs: Definitions) -> list[Problem] # static; no land needed
def pins(resolved: dict) -> list[Pin]                            # every must, aim, lean, by_hand and override as 03's Pin
def asks(resolved: dict, stage: str) -> list[Ask]                # the compiled asks a stage receives (features, words, links)
def parts_hash(resolved: dict) -> str                            # the content key of §3.12 (name, notes excluded)
def from_legacy(spec: dict) -> tuple[dict, dict, list[Problem]]  # a version-0 file -> (statement, settings, what could not be placed)
def to_legacy_generate(resolved: dict) -> dict                   # the `generate:` block today's landgen reads (the bridge, S-3)

@dataclass(frozen=True)
class Ask:
    path: str                  # the statement path, = Pin.path
    word: str                  # the registry row
    arg: Mapping               # validated against the row's schema, quantities as (lo, hi, about)
    strength: str
    about: str                 # the id of the place, feature, household or link it is about
```

**Static validation** (at resolve, before any stage; every problem is collected and reported together, and any problem
stops the build):

1. Every key at every level is in the grammar (`unknown_key`, with the nearest known key by edit distance).
2. Every `Word`, feature kind, livelihood, thing, pack, pack option, check name, configuration, terrain, good and form is in
   its registry (`unknown_word`), and built (`not_built`).
3. Types and units; a `Quantity`'s bounds in order; a strength the word's row allows (`not_allowed`).
4. References: every place, feature, household and base file named exists; ids are unique after slugging; an anchor's feature
   exists and has that anchor (`macro.py`'s anchor names per kind are a table). An anchor on a drawn feature can only be
   checked once the land is made: such a reference is listed as **late** and checked by the stage that reads it.
5. Conflicts that need no land: a word under `must` and under `not`; `only_stated_roads` with a place no road reaches; more
   stated households than `households: Count` allows; `society` keys of the other build (§3.7); an override whose owning
   stage is `absent`.

**Nothing read silently** (fill and repair §10 step 1), in both directions:

- **Every stated leaf is read.** A stage reads the statement through 03's recording `View`. At the end of a build the
  orchestrator compares the paths read (by any stage, or by resolve) with the leaves of the resolved statement; a leaf no one
  read is a problem of kind `unread` and **refuses the build** ("stated and never read: places.Holtham.lean.sheltered; the
  settlement stage's variant `by_hand` reads no leans"). `name` and `notes` are exempt. This is the same mechanism as 03
  §3.3's test 1, run on every build and not only on golden statements.
- **Every pin gets a verdict.** `finish` checks that each `Pin` from `pins(resolved)` has one outcome in `report.json`'s
  `pins` (01 §3.10). A pin with none is a bug in the stage that claimed its word, and the build is refused with the pin's
  path. This replaces the constant "every pin met" (`write.py:618`).
- **Every default drawn is recorded** with origin `drawn` and, in the report, the count of facts by origin (01).

### 3.15 What each part hands to the stages, and the events

| Part | Stage that reads it | Becomes | Creation events |
|---|---|---|---|
| `setting` | resolve, land, climate, settlement, holdings, people, ecology | `ctx.statement` paths under `statement.setting` | `origin` (stated) per fact the stage copies |
| `features` | land (controls), features (outcomes), settlement (place words) | `Ask`s; 01's `asked` on each feature record | `explored` (where it was placed), `check`, `repair` |
| `places`, `links` | settlement, holdings, livelihoods | `Ask`s; 01's `pin` on each place | `explored` (sites), `check`, `repair` |
| `society` | people, livelihoods | the people stage's input | `explored`, `origin` |
| `packs` | resolve (`ctx.defs`), plan (parts) | the definitions snapshot | `stage` |
| `layers` | plan (`Stage.choose`) | the variant | `stage` (variant) |
| `overrides` | the owning stage, through `gen/overrides.py` | ids and field edits | `override` |
| `checks` | every stage's check, `finish` | `Finding.level`, `Finding.waived` | `check` (verdict `waived`, with the reason) |

**Checks this document's code runs itself** (stage resolve; all kind `design`, level `refuse`, none waivable):
`statement.valid` (static validation), `statement.read` (no unread leaf), `statement.pins` (every pin has a verdict),
`statement.region` (a region fact against a stated configuration). **Repair levers:** none; a statement is never repaired,
only refused with what to change.

