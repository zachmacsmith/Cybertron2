---
id: docs/review/37_growth/02zzzq_pipeline/design/01_world_format.md
kind: note
updated: "2026-12-08"
---
# 01: The world format: the built world on disk, field by field

*note · `docs/review/37_growth/02zzzq_pipeline/design/01_world_format.md`*


8 Dec 2026, for the generator redesign's design package ([[WV-7 The generator redesign's design package|WV-7]], under [[WV-6 The generator redesign|WV-6]]). Work-item prefix **F**. Elaborates
`docs/cybertron2/proposals/world_as_built.md` §2.2 to §2.4, §2.6 and §3.

**Status:** design for review. Nothing here is decided. Working assumption, taken from world_as_built.md §11's recommendations:
decision 1 (a statement and a built world complete at day 0), decision 3 (the cells as the base space), decision 6 ([[D2-177 The generator's first stage writes today's world format plus the…|D2-177]] read as
stage 1's scope, so the format may change under a version), decision 8 left open with a default (§3.11). If Zach decides 1 the
other way (the file stays a recipe), §3.1 to §3.3, §3.9 and §3.10 still hold (manifest, versions, ids, the run's link); the
society, livelihoods and ecology layers shrink to what the generator writes today.

## 1. Purpose and scope

This document is the authority on **what is on disk**: every file of a built world, every field's name, type and unit, the stage
that writes it, who reads it, and whether it exists today. It fixes the id rule, the versions and what load checks, the compile
from layers to today's `world.yaml`, how a run records its world, and storage.

It leaves to others:

| Left to | What |
|---|---|
| 02 | the statement's keys (this document stores `statement.yaml` verbatim and names only the parts the compile reads) |
| 03 | the stage interface, the key scheme, the cache, the layout of the packages (`cybertron2/format/` is used here as 00 names it) |
| 04 | how the land, features, climate and places are computed; this document fixes the fields they must fill |
| 05 | how households, people and livelihoods are computed |
| 06 | the ecology stage, the inside of the wild state, and the engine's load; this document fixes what the load may check |

Where this document must name a field whose content another document designs (a lake's sill, the wild state's inside), it gives
the name, type and unit and marks the content "04" or "06".

## 2. What exists today

Read on `main` as checked out on 8 Dec. *checked* means I read the lines or ran the code; *inferred* means I did not.
What I ran: `landgen.write.generate` on `cybertron2/specs/twin_bays_gen.yaml` with people (seed 7), twice; `np.load` on
`cybertron2/specs/nutrition/eelmouth.cells.npz`; `yaml.safe_load` on `specs/nutrition/eelmouth.yaml`; the measurements of §2.6
and §3.11. Nothing in the repository was written.

### 2.1 The three files a generated world is today

`landgen/write.py:718-731` (`write`) writes, beside each other (*checked*):

| File | How | Holds |
|---|---|---|
| `<name>.yaml` | two comment lines, then `yaml.safe_dump(world, sort_keys=False, allow_unicode=True, width=140)` (`:719-723`) | the world in the hand-written format |
| `<name>.cells.npz` | `np.savez_compressed` of 23 arrays (`:725`, built at `:490-494`) | the land |
| `<name>.report.json` | `json.dump(indent=1, default=str)` of the report less its `_` keys (`:726-728`) | checks and sites |

A world made in memory (tests, the 18 scripts that call `generate`) keeps only what its caller saves.

### 2.2 The world file, as generated (twin bays, seed 7; *checked* by running)

Top-level keys, in the order written: the statement's own keys less `generate` (`write.py:430`: here `name, seed, days, calendar,
cold_days, children, lifespan`), then `generated, nodes, roads, buildings, herds, wild, claims`, then either `lines, bounds, sim`
(no people) or `agents, tree, history` (people; `lines`, `bounds`, `sim` popped at `:467-469`). 215,267 bytes of YAML.

| Key | Shape (as written) | Written at | Read by |
|---|---|---|---|
| `generated` | `{by, seed, configuration, people: {seed, try}}` | `write.py:431`, `:466` | `run.py:870` (`keep_land`), `c2viz/ground.py:32,40,288,324` |
| `nodes.<id>` | `{name, text, parcels, unexplored?, xy [km, km], elevation m, rain_mm}` | `:353-361` | `world.py:143` reads `name, text, unexplored` only; `xy`, `elevation` read from `w.spec` by `climate.py:51-57, 71-72`; `rain_mm` read by nothing (*checked*: a grep of `engine/`, `wild/`, `c2viz/` finds `rain_mm` only as a climate parameter, `climate.py:251`, `data.py:1022`) |
| `nodes.<id>.parcels.<pid>` | `{name, cover, size, side, height, text, adj, fertility?, state?, terrain, soil, ecosystem?, depth?, land?, spring?, holder?}` | `:316-335`, `:344`, `:422` | `world.py:144-186`: all but `terrain`, `soil`, `depth`, `spring` (`ecosystem` only with the wild pack, `:168`) |
| `...parcels.<pid>.land` | `{elevation m, exposure 0-1, texture, held_mm, drain_rate, depth m, base_fertility, position, rain_factor, sea_km, river, down?, water_body?}` | `:79-86`, `:442` | copied whole into state (`world.py:166-167`); `base_fertility` also the default `fertility` (`:163`); `water_body` by `waters.py:33` |
| `...parcels.<pid>.state` | `{plants|grass|game|quarry: {K, S, r}, wood: {kind}, seam, brine, crop: {kind, left, ripe_day}, last_crop}` | `:108-129`, `:342`, `:425-427` | `world.py:145-185` (scaled by `spec_unit`, filtered by pack; `FO.seed` makes the woods' stocks from `wood.kind`) |
| `roads[]` | `[a, b, days, {terrain, way, ends: {node: {parcels, side, hidden?}}, stretches: {1: {landmarks}}}]` | `landgen/roads.py:336, 351` | `world.py:190-198`; `engine/roads.py:27-39` (`int(k)` on the stretch keys); `layout.py:161-171` |
| `buildings.<id>` | `{name, parcel, household, structure, size, fittings, stock}` | `write.py:402-417`, resized `:475-479` | `world.py:199-205, 329-358` |
| `herds.<id>` | `{name, kind, parcel, cows, oxen?, bulls?, young, in_milk, holder}` | `:413-420` | `world.py:206-221, 238-242` |
| `wild.land` | `{version: 1, km, ring_km, block_km, areas, links, down, home, waters}` | `wild/areas.py:27-132` | `engine/wild.py:86-89` (copied into `s["wild"]["land"]`), `waters.py:27` |
| `claims` | `[]` (a seeded claim is `{thing, claimant, rights, grounds, plots?, of?, over?, joint?}`) | `write.py:443` | `world.py:235-237` |
| `agents.<name>` | `{household, born, stage, sex, role, relations, parents, partner, born_line, knows, aware_of, concerns, trade, aim, model, holdings, memories, places?, ways?}` (eelmouth, after its script, adds `livelihood, livelihoods, crafts_first, specialism, apprentice, kept, band`) | `engine/generate.py` (`build`, `:201`); `write.py:520-567` (`ways`, `places`) | `world.py:227-234, 301-327`; `knowledge.py` and `perceive.py` seeds (`world.py:280-284`) |
| `tree[]` | `{name, sex, born, died, cause, parents, partner, line, origin, children, left}` | `engine/generate.py` | `engine/generate.py:288`, `world.py:1000` (*inferred* from a grep, not read) |
| `history[]` | `{text, who, day}` | `engine/generate.py` | `engine/generate.py:289, 359` (*inferred*, as above) |

Known faults in this file (all *checked* unless marked):

1. **`generate:` is dropped** (`write.py:430`), so the file cannot say what was asked. `generated` holds three facts and no commit,
   no generator version, no hash of the cells.
2. **Node `xy`, `elevation`, `rain_mm` never reach the state** (`world.py:143` keeps `name, text, unexplored`). `here.py:101-105`
   (`_heading`) reads `w.s["nodes"][n]["xy"]`, so road headings are always empty. The climate reads them from `w.spec`.
3. **Two keys are not strings.** A statement written `children: {on: true}` loads (YAML 1.1) with the boolean key `True`, and the
   generator writes road stretches under the integer key `1`. I found both by passing the generated world through JSON and dumping
   it again: 7 lines differed, all of these two kinds. Any layer stored as JSON must account for them (§3.8).
4. **Parcel ids are positions**: `f"{s.key}_{k}"`, k the index of a cell group (`landgen/settle.py:494-495`). Unpinned node keys
   are `s<n>` by order of siting (`settle.py:208`); area ids are `a<i>` by order of making (`wild/areas.py:88`); lakes are
   `lake:L<k>`, k a connected-component label (`areas.py:151`).
5. **`land.position` breaks a tie by set order** (`write.py:82`: `max(set(...), key=count)`), which differs between processes
   (world_as_built.md §12; found 8 Dec; I did not re-run it).
6. **The cast is written on each person** (`engine/generate.py:410-414`: `model` from `cast`).
7. Fields written and unread: parcel `terrain`, `soil`, `depth`, `spring`; node `rain_mm`. `Parcel.use` and `Settlement.kind` are
   never written to the world (kind is in the report's `nodes` only, `write.py:452`).

### 2.3 The cells file (*checked* by loading twin bays' and Eelmouth's)

23 arrays, 334 x 334 for a 50 km world at 0.15 km (`vocab.DEFAULTS`). No grid spacing, origin, units or version in the file;
`c2viz/ground.py:148-151` recovers the spacing from `x`.

| Array | dtype today | Unit, meaning (`landgen/physical.py:20-49`) | Read by |
|---|---|---|---|
| `x`, `y` | float64 | km; each cell's jittered point; `y` is northing (`ground.py:305-312`) | c2viz `ground.py:198, 210, 334-335` |
| `h` | float64 | m | c2viz `:156, 327` |
| `sea`, `lake`, `spring` | bool | | c2viz `:71, 199, 294` |
| `slope` | float64 | degrees | c2viz `:199` |
| `temp` | float64 | °C, a year's mean | c2viz `:336` |
| `moist`, `wet` | float64 | 0 to 1 | `wet`: c2viz `:332` |
| `acc` | float64 | km² drained, weighted by rain | c2viz `:156-164` |
| `river` | int64 | class 0 to 3 | c2viz `:72, 156, 199, 330` |
| `tex` | int64 | code: 0 sand, 1 loam, 2 clay, 3 chalk, 4 peat (`vocab.py` `TEXTURE`) | none |
| `fert` | float64 | a multiplier on a plot's harvest | none |
| `f` | float64 | m above the nearest river of class 2 or more (99 if none within 3 km) | none |
| `c` | float64 | km to the sea (99 beyond 3 km) | none |
| `terrain`, `terrain_names` | int64, `<U16` (14) | index into the names | c2viz `:291, 329` |
| `cover` | `<U9` | the engine's cover word per cell | c2viz `:199, 290, 328` |
| `eco` | `<U19` | ecosystem word per cell | c2viz `:296-300` |
| `band` | int8 | a wood's depth 0 to 3 | c2viz `:301` |
| `system` | `<U14` | landscape system word | none |
| `place` | `<U9` | the parcel id of each cell, `""` if none (`write.py:593-599`) | c2viz `:69, 193, 274-284` |

**The engine reads none of it** (`run.py:862-883` copies it; its docstring: "The engine itself does not read it yet").
`specs/calibration/make_calibration_worlds.py:270` loads it with `allow_pickle=True` (*checked* by grep only).

**Computed and not saved** (attributes of the land object after `generate`, *checked* by listing them): `recv` (int64, flat index
of the cell each drains to, -1 at an outlet), `depth` (0 to 1; `write.py:73` multiplies by 1.2 for metres), `near_river` (class
within 1.5 km), `rain_mm`, `ore` (bool), `lake_ok` (bool), `laid` (bool), `km_in` (km inside a wood's edge), `wild` (the
frontier's preference; all zero in twin bays), and the scalars `wood_share`, `wood_target`, `anchors` (anchors are in the report).
Road paths exist as `pic["road_cells"]` (`write.py:495-496`) and go only to the picture.

**The cover in the cells is not the parcels' cover.** In twin bays 84 of the 114 cells that lie in parcels carry a cover in the
cells file that differs from their parcel's (measured; research 01 §3 gives 102 of 131 for another world). So `cover` in the
cells is neither the natural cover nor the settled one a parcel has.

**Parcels cover almost none of the land**: 114 of 111,556 cells (0.10%) in twin bays (measured). Every parcel's `size` equalled its
cell count in this fresh world; Eelmouth's file no longer matches its cells (README §1.2; not re-measured by me).

### 2.4 The report (*checked*: keys of twin bays' report and of `eelmouth.cells.report.json`)

`{seed, pins, targets, checks, generated, deviations, descriptions, nodes, anchors, refused}`.

- `pins` and `generated` are initialised empty (`write.py:269`) and never filled: `{}` and `[]` in twin bays.
- `"every pin met"` is `ok: True` always (`write.py:618`; the brief and the README cite `:617`, which is the line above) and
  `"access gates"` is `ok: True` always (`:671`).
- The report says a design check is "required" only through `refused`; `warn_only` removes a check from the required set
  (`:456`) and the report does not say it was waived.
- `nodes.<key> = {name, kind, site_km, parcels}` is the only place a node's kind and exact site are kept; c2viz reads it
  (`ground.py:191-192, 208-211, 318-320, 341`) and `keep_land` picks the right report by looking for this key (`run.py:880`).
- Scripts add their own keys to the same file (Eelmouth's: `fuel, no_farming, larder, design, arm, water_only, craft_gates`).

### 2.5 What a run records (*checked*)

- `run.db` meta, written by `journal.start` (`journal.py:183-195`): `schema`, `world_schema`, `provenance` (`journal.py:57-68`:
  `git`, `tag` matching `engine-runs-*`, `dirty`, `diff_sha`, `modules` (a 16-hex sha per `cybertron2/**/*.py`), `code_sha` over
  all of them, `python`), `spec` (the resolved spec, whole), `seed`, `log_format`; the frozen data tables in table `data`
  (`journal.py:71-76`: every upper-case dict, list or tuple of `engine/data.py` and `signs.py`); a `segments` row with `code_sha`.
- `resume` compares `code_sha` and prints "the code has changed ... resuming anyway" (`journal.py:124-128`). `code_sha` covers
  `landgen/`, `peoplegen/`, `wild/` and `specs/make_*.py` too, since it walks all of `cybertron2/` (`journal.py:64-65`).
- `world_schema` is written at `world.py:138` and `journal.py:187` and compared nowhere; `schema.version` (`schema.py:58-60`) has
  no caller (grep over `cybertron2`, `c2viz`, `tools`: only its definition).
- `run.json` (`run.py:951-952`): `{spec, backend, systems, gate, land, models}`. `land` is `keep_land`'s return (`run.py:862-883`):
  `None` for a hand-made world; `{kept: false, looked_for}`; or `{kept: true, from, sha256}` after copying the cells to
  `land.npz` and the generator's report to `land.report.json`. The sha is of the file's bytes. On resume `land` is read back from
  `run.json` (`run.py:949-950`) and not compared with anything.
- `exchange.py:95-98, 103`: `LAND_FILES = ("land.npz", "land.report.json")` are copied into an export and hashed in its
  manifest; `fetch` downloads them (`:264`).
- `.gitignore:24-26` ignores `specs/water/*.cells.npz`, `specs/nutrition/*.cells.npz` and `specs/*/*.cells.report.json`.

### 2.6 Sizes, measured

Twin bays, seed 7, 334 x 334:

| Cells file | Bytes | Of today |
|---|---|---|
| today (`float64`, `int64`, string arrays), compressed | 6,818,269 (35.7 MB before compression) | 100% |
| the same 23 arrays as `float32`, small integers and coded strings | 3,228,258 | 47% |
| the same, without `x` and `y` | 2,499,579 | 37% |
| the same 23 plus the 9 unsaved arrays | 3,854,728 | 57% |
| the 11 float arrays alone, rounded to their meaningful precision (0.01 m, 0.01°, 0.001) then `float32` | 1,720,134 (against 3,171,641 unrounded) | |

Eelmouth's committed cells file is 7,378,638 bytes. The proposal's "about a third" (world_as_built.md §2.2, marked inferred
there) is **not met by `float32` and codes alone: it is about a half**. The strings were already cheap once compressed (`cover`
33 KB, `eco` 64 KB, `system` 31 KB, `place` 5 KB); the cost is the noise in the low bits of the floats. Rounding before storing
is what reaches a third (§3.11, open question 3). `float32` changed `h` by at most 3e-5 m.

The other layers as compact JSON: `nodes` 22 KB, `wild` 37 KB, `agents` 94 KB (of which `relations` 48 KB), `tree` 10 KB,
`buildings` 3 KB, `history` 4 KB, the report 6 KB.

`np.savez_compressed` gave identical bytes for the same array written twice two seconds apart (one process, one numpy). I did not
test across numpy or zlib versions, so §3.3 hashes array contents, not file bytes.

## 3. The design

### 3.1 The directory

```
<store>/worlds/<world id>/
  manifest.json            orchestrator
  statement.yaml           resolve
  land/grid.json           land        (added by this document: see below)
  land/cells.npz           land
  land/features.json       features
  land/features.npz        features    (added by this document)
  places.json              settlement
  places.npz               settlement  (added by this document)
  climate.json             climate
  society.json             holdings
  people.json              people
  livelihoods.json         livelihoods
  ecology.json             ecology
  report.json              orchestrator (finish)
  creation.jsonl           orchestrator
  world.yaml               finish (compile)
<store>/attempts/<statement hash>.jsonl
```

**Proposal says** the cell groupings are in `places.json` and `land/features.json`; **this document recommends** three small
additions, because:

- `land/grid.json`: an `.npz` cannot carry units and code tables except as string arrays, which is today's fault. The grid, the
  unit and code table of every array go in a small JSON beside it, owned by the same stage.
- `places.npz` and `land/features.npz`: a grouping that **partitions** cells (each cell in at most one parcel, one area, one
  water body) is stored as a label raster, not as lists of cells in JSON. Areas cover all the land (111,556 cells); as lists
  that is most of a megabyte of digits, as a raster it is about 2 KB compressed (measured on a block-shaped stand-in: 2,129
  bytes; the parcel raster: 698 bytes). Each raster belongs to the stage that owns the grouping, so the rule "one owning stage a
  file" holds; the land stage's file is never rewritten. Groupings that are **ordered or may overlap** (a road's path, a reach's
  line) stay as lists of cell indices in the JSON.

**Conventions for every file.**

- JSON: UTF-8, `json.dumps(obj, indent=1, ensure_ascii=False)` and a final newline; **keys in the order the stage made them**,
  never sorted (the engine's iteration depends on order: `journal.py:42-45`).
- A cell is named by its flat index `i = row * nx + col`; row 0 is the lowest northing (as today: `landgen/field.py:53-54`, `y = (row + jitter) * km`; *checked* on twin bays).
- Units are SI in `land/` (00). Engine units appear only in `society.json`, `ecology.json` and the compiled `world.yaml`.
- Every record a stage makes carries `origin`: `stated | drawn | repaired | by_hand | override` (00). In the tables below
  `origin` is not repeated. Where one record mixes origins (a stated place with a drawn site), `origin` is the record's and
  `origins: {field: tag}` lists the fields that differ.
- "Today" columns: **W** written to the world file, **C** in the cells file, **R** in the report, **mem** computed in memory and
  dropped, **load** made by `World.__init__`, **new**.

### 3.2 Ids

**The rule.**

1. An id is a string, never a position, and never changes once the world is written.
2. **A stated thing's id is its stated name, slugged:** lower case; runs of anything outside `[a-z0-9]` become one `-`; trimmed.
   `Northby` -> `northby`, `Mill Meadow` -> `mill-meadow`. The display name is kept beside it in `name`. Two stated names with
   one slug are refused by 02's validation.
3. **A made thing's id is `<kind>:<parent id>:<key>`**, the key chosen per kind so that it does not move when something
   unrelated changes (table below). Where the natural key can collide inside one parent, a suffix `~2`, `~3` is given in the
   order of a **content sort** (by the lowest cell index of each), never in the order of making.
4. A reference is the id as a string. No file refers to another's records by index. Rasters refer by code, and the code table
   (`ids: [...]`, code = position + 1, 0 = none) is in the JSON beside the raster, in the same file pair.

| Kind | Id | Key, and why it is stable |
|---|---|---|
| place (node), stated | `northby` | the stated name |
| place, drawn | `place:<kind>:<cell>` e.g. `place:village:74383` | the flat index of its site cell: moves only if the site moves; another place added or removed changes nothing (today `s3` becomes `s2`) |
| parcel | `parcel:<place>:<cell>` | the lowest cell index among its cells: resizing a neighbour or adding a parcel elsewhere does not rename it; a parcel that loses that one cell is renamed, which is a real change to it |
| area | `area:home:<place>`, `area:ring:<place>`, `area:wild:<block row>.<block col>` | its place; or its block's row and column on the block grid (today `a<i>` shifts when a node is added) |
| water body | `water:lake:<cell>`, `water:reach:<cell>`, `water:sea` | a lake: the lowest cell index of its outlet (sill) cell, else of its cells; a reach: its most downstream cell. 04 may key a stated lake by its stated name instead (`water:lake:meresby-mere` is then a stated id, rule 2) |
| other feature | `wood:<cell>`, `spring:<cell>`, `seam:<cell>`, `ford:<cell>`, `fen:<cell>` | lowest cell index (a point feature: its cell) |
| road | `road:<a>-<b>` | its two places' ids in the order the roads stage gives them: **the engine's own id** (`world.py:194`), kept so nothing in the journal or c2viz changes |
| household | `<surname slug>` stated; `household:<place>:<surname slug>` drawn | the surname, drawn by key per place (05); today the bare surname |
| person | `person:<household>:<given name slug>` | the given name; suffix `~2` by birth order within the household if it repeats |
| building | `building:<household or place>:<what>` e.g. `building:holt:house`, `building:northby:mill` | what it is; `~2` by content sort (today `holt_house`, `holt_forge`, `northby_mill`) |
| herd | `herd:<household>:<kind>` | the kind (today `holt_cattle`) |
| claim | none | claims are a list and are named by `(thing, claimant)` as today |

**The compile keeps today's ids** (step 3 of world_as_built §10 must be byte-identical): each record that has a today-form id
carries it as `legacy_id` (`Northby_3`, `s3`, `a7`, `lake:L1`, `holt_house`, `Lucas`), and the compile writes `legacy_id`
wherever today's file has an id. New-form ids reach the engine only with the format bump that F-14 makes (§4, step D).
Working assumption on world_as_built.md open question 2 ("which identities must survive a rebuild"): stated ids always; made
ids whenever their key (a cell, a name) is unchanged. No stronger promise is made.

### 3.3 `manifest.json`, hashes and versions

```json
{
 "format": 1,
 "world_id": "3f9c2a71d05be846",
 "name": "twin_bays",
 "made": "2026-12-08T14:02:11Z",
 "generator": {"release": 1, "git": "a1b2c3d", "dirty": false, "diff_sha": null, "python": "3.11.9", "numpy": "1.26.4"},
 "definitions": {"sha": "9d1e44c07a2f3b15", "tables": {"ITEMS": "…", "TECHNIQUES": "…", "COVERS": "…"}},
 "engine_checked": {"code_sha": "5b0e…", "tag": null, "world_schema": 15},
 "statement": {"sha": "c41d…", "base": [{"path": "cybertron2/specs/combe_base.yaml", "sha": "77aa…"}]},
 "packs": ["wild", "water"],
 "stages": {
  "land": {"variant": "generated", "status": "done", "code": "e09a…", "key": "seed=7", "inputs": {"statement.setting": "…", "statement.features": "…", "definitions": "9d1e…"}, "cache": "built", "seconds": 21.4},
  "features": {"variant": "generated", "status": "done", "code": "…", "inputs": {"land": "…"}, "cache": "hit", "seconds": 0.0},
  "ecology": {"variant": "none", "status": "absent: the wild pack is off"}
 },
 "layers": {
  "statement.yaml": "c41d…", "land/grid.json": "…", "land/cells.npz": "…", "land/features.json": "…", "land/features.npz": "…",
  "places.json": "…", "places.npz": "…", "climate.json": "…", "society.json": "…", "people.json": "…",
  "livelihoods.json": "…", "ecology.json": "…"
 },
 "aux": {"report.json": "…", "creation.jsonl": "…", "world.yaml": "…"},
 "attempt": {"log": "attempts/c41d….jsonl", "line": 4, "of": 10},
 "migrations": []
}
```

| Field | Type | Meaning | Today |
|---|---|---|---|
| `format` | int | the world format's version (below) | new |
| `world_id` | 16 hex | sha256 over the canonical JSON of `{format, definitions.sha, layers}` | new |
| `name` | str | the statement's `name` | W `name` |
| `made` | ISO time | when written; **not** in any hash | new |
| `generator.release` | int | bumped by hand when a golden world's id changes (§2.4 of the proposal) | new |
| `generator.git, dirty, diff_sha, python` | | as `journal.provenance` gives them (`journal.py:57-68`) | in the run only |
| `definitions.sha` | 16 hex | over `definitions.tables`; each table hashed as the journal's frozen tables are (`journal.dumps`) | the run's `data` table, unhashed |
| `engine_checked` | | the engine code the finish stage loaded the compiled world under, and its `WORLD_SCHEMA` | new |
| `statement.sha` | 16 hex | sha256 of `statement.yaml`'s bytes | new |
| `statement.base[]` | | each `base:` file merged in, with the hash of its bytes at resolve | new (README §5a: nothing records the base today) |
| `packs` | [str] | the packs this world holds content for | W `packs`, `packs_off` |
| `stages.<s>` | | `variant`; `status`: `done`, `by hand`, `absent: <reason>`; `code`: sha over the stage's own modules (03 lists them); `key`; `inputs`: the hash of each input it declared; `cache`: `hit` or `built`; `seconds` | new |
| `layers` | {path: sha} | the content hash of every layer | new (the run's `land.sha256` is the one today) |
| `aux` | {path: sha} | files derived from the layers or describing the build; **not** in `world_id` | new |
| `attempt` | | this world's line in the attempts log (§3.7) | new |
| `migrations` | [{from, to, by, at}] | format migrations applied to this directory since it was made (rare; rebuilding is preferred) | new |

**Hashes.** A JSON, YAML or JSONL file: sha256 of its bytes. An `.npz`: sha256 over, for each array in name order, its name, its
`dtype.str`, its shape and its C-order bytes (so the hash does not depend on zlib or on numpy's zip writing). All hashes are
written as the first 16 hex digits, as `journal.sha` does (`journal.py:53-54`). `seconds`, `cache` and `made` are in no hash.
`report.json` and `creation.jsonl` are `aux` because they hold times and cache hits; `world.yaml` because it is derived.

**The versions, and what load checks.**

| Version | Where | Set | Checked |
|---|---|---|---|
| world format | `manifest.format`; `format.FORMAT` in code | by hand, with a line in the spec and either a migration or a refusal | `format.read`: an unknown number is refused, an older one is migrated if a migration is registered, else refused by name |
| generator, per stage | `manifest.stages.<s>.code` | automatic | the cache key (03); never at load |
| generator release | `manifest.generator.release` | by hand when a golden world's `world_id` moves, with the reason in `gen/RELEASES.md` (03) | the golden test |
| definitions | `manifest.definitions.sha` | automatic | at load: the engine computes the same hash over its own tables; a difference is refused unless the run is started with the waiver `--definitions-differ "<reason>"`, which is written to `run.json` |
| engine | the run's `provenance` | automatic | resume compares it (below) |
| state shape | `WORLD_SCHEMA` (`schema.py:17`) | by hand ([[D4-100 The world record's shape is declared and versioned|D4-100]]) | resume and `continue`: the checkpoint's `world_schema` against the code's; a difference is refused (06 owns any migration) |

`format.read(path)` checks, in order, and refuses by name at the first failure: (1) `manifest.json` parses and `format` is known;
(2) every file in `layers` exists and its hash matches; (3) `world_id` recomputes; (4) every id referenced in any layer exists
in the layer that owns it (§3.6, `format.check_refs`); (5) every raster's shape equals the grid's and every code has an entry.
The definitions check is the engine's, not `read`'s, since `read` must also work for c2viz and for tools with no engine.

**The engine's `code_sha` is split** (F-9): `provenance` gains `engine_sha` (modules under `cybertron2/engine/`, `cybertron2/wild/`
as the engine imports it, `cybertron2/format/`, `cybertron2/defs/`; 03 fixes the list) beside `code_sha`, which stays for old
journals. Resume compares `engine_sha` when the journal has one, so a change to `landgen/` no longer reads as "the code has
changed".

### 3.4 `statement.yaml`

The resolved statement, written by `resolve`: the author's file with every `base:` merged in (and `base` removed), otherwise
verbatim, dumped with `yaml.safe_dump(sort_keys=False, allow_unicode=True, width=140)`. It is YAML, not JSON, so that
non-string keys (§2.2 fault 3) survive. 02 owns its keys. The format needs only that it has: `name`; the run settings today's
worlds carry at top level (everything in today's file that is not `generate`), which the compile copies through (§3.8); and the
generation parts (today `generate:`).

### 3.5 The land: `land/grid.json`, `land/cells.npz`

`land/grid.json`:

```json
{
 "ny": 334, "nx": 334, "km": 0.15, "size_km": 50.0, "origin_km": [0.0, 0.0], "rows": "south to north",
 "seed": 7, "configuration": "twin bays split by a spur", "wind": "west",
 "anchors": {"north_bay.head": [27.48, 32.61]},
 "measures": {"wood_share": 0.3, "wood_target": 0.3, "land_km2": 1893.2},
 "fields": {
  "h": {"dtype": "<f4", "unit": "m", "round": 0.01},
  "tex": {"dtype": "|u1", "codes": ["sand", "loam", "clay", "chalk", "peat"]},
  "cover": {"dtype": "|u1", "codes": ["built", "fen", "field", "forest", "heath", "meadow", "pasture", "scrub", "water"]}
 }
}
```

`fields.<name>.codes[i]` is the word for code `i` (for `tex`, `river`, `band` the codes are today's numbers). `round` is the
step a float was rounded to before storing, if any (open question 3).

`land/cells.npz` (all arrays `(ny, nx)` unless said; written once by `land`, read-only to every later stage):

| Array | dtype | Unit | Meaning | Today | Readers after the redesign |
|---|---|---|---|---|---|
| `x`, `y` | f4 | km | the cell's point (jittered; `landgen/field.py`) | C (f8) | c2viz; settlement (distances) |
| `h` | f4 | m | the land's height as every later stage reads it (after breaching and filling: *inferred*; 04 confirms) | C (f8) | all stages; c2viz |
| `h_raw` | f4 | m | the height before hollows were breached or filled | new (04: only if a stage reads it) | features |
| `level` | f4 | m | the filled water surface: equals `h` on dry land, the water's level on sea and lake cells | new (04) | features, ecology |
| `sea` | bool | | open sea | C | all |
| `slope` | f4 | degrees | | C (f8) | settlement, roads, c2viz |
| `temp` | f4 | °C | a year's mean | C (f8) | climate, ecology, c2viz |
| `rain_mm` | f4 | mm a year | | mem | climate, parcels' `rain_factor` (`write.py:77`) |
| `moist` | f4 | 0 to 1 | | C (f8) | land (terrain) |
| `wet` | f4 | 0 to 1 | wetness of the ground | C (f8) | settlement, areas, c2viz |
| `recv` | i4, `(ny*nx,)` | flat index | the cell each cell drains to; -1 at an outlet | mem (i8) | features (reaches, a lake's outlet), `_down` (`write.py:90-105`), areas' `down` (`areas.py:111-129`) |
| `acc` | f4 | km² | area drained, weighted by rain | C (f8) | features, c2viz |
| `discharge` | f4 | m³ a second | mean flow | new (04) | features, ecology (runs), mills |
| `river` | u1 | class 0 to 3 | 0 none, 1 river, 2 medium, 3 large (`physical.py:31`) | C (i8) | features, settlement, roads, c2viz |
| `near_river` | u1 | class | the largest class within 1.5 km | mem (i8) | terrain; parcels' silt (`write.py:74`) |
| `f` | f4 | m | height above the nearest river of class 2 or more; 99 if none within 3 km | C (f8) | terrain, `write.py:74` |
| `c` | f4 | km | distance to the sea; 99 beyond 3 km | C (f8) | parcels' `sea_km`, names |
| `spring` | bool | | a stream's head | C | features (spring records), c2viz |
| `tex` | u1 | code | soil texture | C (i8) | parcels' `land`, areas |
| `depth` | f4 | 0 to 1 | soil depth as a share of 1.2 m (`write.py:73`) | mem | parcels' `land.depth`, `held_mm` |
| `fert` | f4 | multiplier | on a plot's harvest | C (f8) | settlement |
| `ore` | bool | | an ore belt (`vocab.DEFAULTS.ore_belt`) | mem | features (seams) |
| `lake_ok` | bool | | where a closed hollow may hold a lake | mem | features; the check "lakes where lakes belong" (`write.py:706-710`) |
| `laid` | bool | | cells of a river the statement laid | mem | the check "laid rivers run where laid" (`write.py:612-617`) |
| `terrain` | u1 | code | the base environment (codes = `physical.TERRAIN_NAMES`) | C (i8 + names) | settlement, c2viz |
| `system` | u1 | code | the landscape system | C (str) | checks (`write.py:694-696`) |
| `eco_natural` | u1 | code | the ecosystem before any clearing | new (README §5a: three covers, one saved) | ecology, c2viz |
| `cover_natural` | u1 | code | the engine's cover for `eco_natural` | new | c2viz, settlement |
| `band` | i1 | 0 to 3 | a wood's depth on the natural cover | C | parcels, areas, c2viz |
| `km_in` | f4 | km | distance inside a wood's edge | mem | settlement |

**Moved out of the cells file, by owner:** `lake` (bool) becomes the features stage's `water` raster (§3.6); `eco` and `cover`
after clearing by settled age become the settlement stage's `eco` and `cover` rasters in `places.npz` (§3.7), since settlement
does the clearing (world_as_built.md §4, "Clearing"); `place` becomes `places.npz`'s `parcel`; `wild` (the frontier's
preference) becomes `places.npz`'s `frontier` if 04 keeps it. Until step B of §4 the land stage's file also carries today's
`lake`, `eco`, `cover`, `place` under those names, so c2viz reads it unchanged.

### 3.6 `land/features.json`, `land/features.npz`

`features.npz`: `water` (u2; 0 none, else code into `features.json`'s `water.ids`): one water body a cell. `wood`, `fen` (u2)
likewise if 04 makes those records. `features.json`:

```json
{
 "water": {
  "ids": ["water:sea", "water:lake:51203", "water:reach:40417"],
  "bodies": {
   "water:lake:51203": {
    "legacy_id": "lake:L1", "kind": "lake", "name": "Meresby Mere", "origin": "stated",
    "cells": 133, "km2": 2.99, "level_m": 71.4, "depth_mean_m": 3.1, "depth_max_m": 7.8, "volume_m3": 9270000,
    "sill": {"cell": 51203, "height_m": 71.4}, "inflow_m3s": 0.84, "outlet": "water:reach:40417",
    "asked": {"km2": [2.5, 3.5], "near": "meresby", "within_km": 2.0}
   },
   "water:reach:40417": {
    "legacy_id": "reach:Northby", "kind": "reach", "name": "the Wend", "origin": "drawn",
    "line": [40417, 40751, 41085], "length_km": 4.95, "class": 1, "big_km": 0.0,
    "discharge_m3s": 0.6, "down": "water:sea", "up": ["water:lake:51203"]
   }
  }
 },
 "springs": {"spring:60122": {"cell": 60122, "kind": "fresh"}, "spring:74390": {"cell": 74390, "kind": "brine", "origin": "stated"}},
 "seams": {"seam:88011": {"cells": [88011, 88012, 88345], "ore": "copper", "stock": {"S": 400.0, "K": 400.0}}},
 "fords": {"ford:40751": {"cell": 40751, "water": "water:reach:40417", "class": 1}}
}
```

| Record | Field | Type, unit | Today |
|---|---|---|---|
| water body | `kind` | `sea | lake | reach | brook | pool` | W `wild.land.waters.<b>.kind` (`areas.py:151, 158, 176`), no sea |
| | `name` | str | W: drawn per node (`write.py:305`), so one river has several names (README §1.3) |
| | `cells`, `km2` | int, km² | lake: W `km2` (`areas.py:151`); else mem |
| | `level_m`, `depth_mean_m`, `depth_max_m`, `volume_m3`, `sill`, `inflow_m3s` | m, m³, m³ a second | new (04; README §2: "a lake is never an object") |
| | `outlet`, `down`, `up` | water body ids | W in part: parcel `land.down` (`write.py:85-105`), area `down` (`areas.py:111-129`) |
| | `line` | [cell], head to mouth | recovered by c2viz (`ground.py:154-186`) |
| | `length_km`, `big_km`, `class`, `discharge_m3s` | km, class, m³ a second | W `river_km`, `big_river_km` per reach (`areas.py:158-161`); discharge new |
| | `asked` | what the statement asked (02's outcome) | new |
| spring | `cell`, `kind` | | C `spring`; W parcel `spring: brine` (`write.py:344`) |
| seam | `cells`, `ore`, `stock` | engine units through `defs` | W parcel `state.seam` = `vocab.SEAM` (`write.py:127-128`) |
| ford | `cell`, `water`, `class` | | W as a road landmark word only (`write.py:234`) |

Fish and other living stocks of a body are **not** here: they are day-0 ecology (`ecology.json`, §3.9), keyed by the body's id.
A body's physical facts are here and nowhere else (principle 4).

### 3.7 `places.json`, `places.npz`, `climate.json`

`places.npz`: `parcel` (u2), `area` (u2), codes into `places.json`'s `parcels.ids` and `areas.ids`; `cover` (u1), `eco` (u1): the
settled cover and ecosystem of every cell (today's `cover`, `eco` in the cells file); code tables in `places.json`'s `codes`.

```json
{
 "codes": {"cover": ["built", "fen", "field"], "eco": ["", "alder carr"]},
 "nodes": {
  "northby": {
   "legacy_id": "Northby", "name": "Northby", "kind": "village", "origin": "stated", "origins": {"site": "drawn"},
   "site": 74383, "xy_km": [28.85, 33.5], "elevation_m": 75.7, "rain_mm": 762.0,
   "text": "a village of 3 households in a clay vale", "unexplored": false,
   "pin": {"at": "north_bay.head"}, "facts": {"ford": true, "lake": false},
   "targets": {"households": 3, "people": 9, "food": 0.69, "heat": 0.69}
  }
 },
 "parcels": {
  "ids": ["parcel:northby:74049"],
  "records": {
   "parcel:northby:74049": {
    "legacy_id": "Northby_1", "node": "northby", "name": "Northby Field", "use": "field", "cover": "field",
    "cells": 4, "size": 4, "pieces": 1, "side": "south", "height": 0,
    "adj": ["parcel:northby:74383"], "adj_forced": [],
    "terrain": "river floodplain", "soil": "clay", "ecosystem": "hay meadow", "band": 0, "wood_kind": null,
    "fertility": 1.37, "water": null, "spring": null,
    "land": {"elevation": 75.1, "exposure": 0.35, "texture": "clay", "held_mm": 177.7, "drain_rate": 0.08, "depth": 1.18,
             "base_fertility": 1.208, "position": "slope", "rain_factor": 1.009, "sea_km": 2.9, "river": "none"},
    "text": "ploughland, on heavy clay, low by the water", "text_by": "template"
   }
  }
 },
 "areas": {
  "ids": ["area:home:northby"],
  "meta": {"version": 1, "km": 0.15, "ring_km": 2.5, "block_km": 8.0},
  "records": {"area:home:northby": {"legacy_id": "a0", "kind": "home", "node": "northby", "settled": true,
              "summary": {"km2": 0.5625, "xy_km": [28.96, 33.13], "cover": {"built": 0.1125}, "eco": {"grassland": 0.2025},
                          "old_wood_km2": 0.0, "wood_edge_km2": 0.0, "wet": 0.496, "elevation": 75.7, "temp": 8.24,
                          "texture": {"loam": 0.16, "clay": 0.84}, "rock": 0.0, "river_km": 0.75, "big_river_km": 0.0, "lake_km2": 0.0}}},
  "links": [["area:home:northby", "area:ring:northby", 3.0]]
 },
 "roads": {
  "road:northby-place:village:91204": {
   "a": "northby", "b": "place:village:91204", "days": 1, "track": false, "hidden": false,
   "terrain": "plain", "way": "the open road", "hours": 6.2,
   "cells": [74383, 74718, 75053], "stretch_ends": [0, 143],
   "stretches": [{"landmarks": ["meadow"]}],
   "ends": {"northby": {"parcels": ["parcel:northby:74720"], "side": "east"}, "place:village:91204": {"parcels": ["…"], "side": "south"}},
   "fords": ["ford:40751"]
  }
 }
}
```

| Record | Field | Type, unit | Today | Read by |
|---|---|---|---|---|
| node | `name`, `text`, `unexplored` | | W | `world.py:143` |
| | `kind` | `village | stop | wild | vacant` | R `nodes.<k>.kind` only | c2viz `ground.py:192, 341`; holdings (05) |
| | `site` | cell | R `site_km` (km, rounded) | c2viz `:208-211` |
| | `xy_km`, `elevation_m`, `rain_mm` | km, m, mm a year | W `xy`, `elevation`, `rain_mm` | `climate.py:51-57, 71-72` from `w.spec`; `here.py:101-105` wants `xy` in state (06) |
| | `pin`, `facts`, `targets` | the statement's ask; what a name may say (`write.py:227-241`); the capacity targets | mem; R `targets` (by name) | holdings, people, the report |
| parcel | `node`, `name`, `cover`, `size`, `side`, `height`, `adj`, `text`, `fertility`, `land`, `ecosystem` | `size` in engine units (a unit is one cell today: [[D2-183 The terrain catalogue|D2-183]]) | W | `world.py:144-186` |
| | `use` | `built | field | meadow | pasture | wood | waste | water | mine` | mem (`settle.py:30`) | holdings (trades: `write.py:381`) |
| | `cells`, `pieces` | counts from the raster; `pieces` = connected pieces ([[QV-5 Whether the generator should keep each parcel in one piece|QV-5]]) | mem | checks; c2viz (drops `fit`, `ground.py:60-141`) |
| | `adj_forced` | neighbours named in `adj` that share no cell edge | new ([[QV-5 Whether the generator should keep each parcel in one piece|QV-5]]; proposal §2.2 "named and flagged") | checks, c2viz |
| | `terrain`, `soil`, `band`, `wood_kind` | words; `band` replaces W `depth: edge|interior|core` | W (`write.py:324-328`); `wood_kind` as `state.wood.kind` | ecology (06), holdings |
| | `water` | water body id | W `land.water_body` (`write.py:438-442`) | `waters.py:33` |
| | `spring` | spring id | W `spring: brine` | holdings (the brine stock) |
| | `text_by` | `template` or the model's name | R `descriptions.model` (one for all) | rebuilds (world_as_built open question 5) |
| area | `kind`, `node`, `settled`, `summary.*` | km², shares, °C | W `wild.land.areas.<a>` (`areas.py:88-100`) | `engine/wild.py:36-44` (06) |
| | `links` | [a, b, km of shared edge] | W | the same |
| road | `a`, `b`, `days`, `track`, `terrain`, `way`, `ends`, `stretches` | `stretches` a list, first stretch from `a` | W (stretches as `{1: …}`) | `world.py:190-198` |
| | `cells`, `stretch_ends`, `hours`, `fords` | path cells from `a` to `b`; the index in `cells` where each stretch ends; walking hours | mem (`write.py:496`); recomputed by c2viz (`ground.py:189-263`) | c2viz; forays ([[L-105 Forays as their own track|L-105]]) |

`area.summary` is **derived** from the rasters and is stored only so the compile and today's wild layer can read it; the test
F-12 recomputes it from `places.npz` and `cells.npz` and fails on a difference. Areas' `down` and `home` and the waters' `areas`
and `parcels` lists of today's `wild.land` are not stored: they follow from `recv`, the rasters and `features.npz`, and the
compile derives them (§3.8).

`climate.json` (stage `climate`; 04 owns the model):

```json
{
 "region": {"type": "temperate", "wind": "west", "rain_mm": 900.0, "temperature_c": 9.0, "lapse_c_km": 6.5},
 "params": {"era": "steady"},
 "nodes": {"northby": {"elevation_m": 75.7, "rain_mm": 762.0, "temp_c": 8.5, "xy_km": [28.85, 33.5], "exposure": 0.41}}
}
```

`region` is today's `vocab.DEFAULTS` values as resolved (`wind`, `rain_mm`, `temperature_c`, `lapse_c_km`); `params` is today's
top-level `climate:` block (`climate.py:37-42`); `nodes` is each place's profile ([[D2-220 The weather takes each place's climate from the generated land|D2-220]]). `nodes.<n>.xy_km`, `elevation_m`,
`rain_mm` repeat `places.json` by reference to the same cells and are checked equal (F-12); they are here so a hand-made world
with no land can state a climate per place without stating a land (decision 4).

### 3.8 `society.json`, `people.json`, `livelihoods.json`

`society.json` (stage `holdings`): today's top-level `buildings`, `herds`, `claims`, `households`, `things`, `agreements`, each
record as today's file has it (§2.2), re-keyed by §3.2's ids with `legacy_id`, and:

```json
{
 "households": {"holt": {"legacy_id": "Holt", "name": "the Holts", "place": "northby", "origin": "drawn", "trades": ["smith"], "rules": {}}},
 "lines": {"Holt": {"place": "Northby", "acting": [1, 4], "min_adults": 1, "crafts": ["sow", "reap"], "tools": {"crude tool": 1}, "holdings": {"coin": 2}}},
 "buildings": {"building:holt:house": {"legacy_id": "holt_house", "name": "Holt House", "parcel": "parcel:northby:74383", "household": "holt",
               "structure": "wattle", "size": 4, "fittings": {"beds": 4, "hearth": 1, "bins": 1}, "stock": {"grain": 24, "beans": 6, "timber": 8, "firewood": 18}}},
 "herds": {"herd:holt:cattle": {"legacy_id": "holt_cattle", "name": "the Holt cattle", "kind": "cattle", "parcel": "parcel:northby:74055",
           "cows": 2, "oxen": 2, "bulls": 1, "young": 1, "in_milk": 1, "holder": "holt"}},
 "holders": {"parcel:northby:74049": "holt"},
 "fields": {"parcel:northby:74049": {"crop": {"kind": "barley", "left": 192, "ripe_day": 5}}, "parcel:northby:74061": {"last_crop": "fallow"}},
 "hands": {"person:holt:lucas": {"coin": 2}},
 "claims": [], "things": [], "agreements": []
}
```

- `lines` is the input the people stage reads (`write.py:400-401`), kept as today's shape; today it is deleted once people
  exist (`write.py:467`), so who was meant to practise what is lost.
- `holders` is today's parcel `holder:` (`write.py:421-422`; a seeded claim at `world.py:238-242`).
- `fields` is today's `state.crop`, `state.last_crop`, `state.works`, `state.crops`, `fence` on a parcel: what people have done
  to the ground, so the holdings stage's, not settlement's.
- `hands` is today's agent `holdings` (`world.py:307`).
- A building's fields beyond those shown are today's and optional: `rooms, tier, condition, door, monument, crew, gap, sections,
  description, lines, fitting_work, lasts_until, level, unfinished, keeper, free` (`world.py:329-358`).

`people.json` (stage `people`):

```json
{
 "made": {"variant": "forward", "seed": 7, "try": 0},
 "persons": {"person:holt:lucas": {"legacy_id": "Lucas", "name": "Lucas", "household": "holt", "born": -63, "stage": "adult", "sex": "m",
             "role": "head", "parents": [], "partner": "person:holt:thomasin", "born_line": "Holt",
             "relations": {"person:holt:thomasin": "your wife"}, "memories": [], "model": "claude-opus-5-5"}},
 "tree": [{"name": "Lucas", "sex": "m", "born": -63, "died": null, "cause": null, "parents": [], "partner": "Thomasin",
           "line": "Holt", "origin": null, "children": ["Orabel", "Wymond"], "left": null}],
 "history": [{"text": "Lucas and Thomasin Holt came to Northby and built the first Holt house", "who": ["Lucas", "Thomasin"], "day": -41}]
}
```

- `born` and `day` are days before the run's day 0 (negative), as today (`world.py:302`).
- `tree` and `history` keep today's shape and names in format 1 (the dead have no person record); 05 may give the dead ids.
- Optional person fields as today: `pregnant`, `gap_until`, `widowed_of`, `at` (`world.py:256, 322-327`).
- **`model` is a transitional field.** The proposal (§2.1) takes the cast out of the world; the compile needs each person's
  `model` to stay byte-identical with today. Format 1 keeps `model` as the people stage writes it today; it leaves the format
  when run settings are split from the statement (02), and the compile then takes it from the run's cast by today's rule
  (`engine/generate.py:410-414`).

`livelihoods.json` (stage `livelihoods`):

```json
{
 "households": {"holt": {"rows": ["smith", "farmer"], "experts": []}},
 "persons": {"person:holt:lucas": {
   "knows": {"sow": {"level": "known", "skill": 1.5}}, "aware_of": {"hunt": "you have seen the Woods at it all your life"},
   "concerns": ["harvest"], "trade": "smithing and ploughing", "aim": "",
   "places": ["place:wild:60518"], "ways": [{"road": "road:northby-place:wild:60518", "end": "northby"}],
   "livelihood": null, "livelihoods": [], "crafts_first": [], "specialism": null, "apprentice": null, "kept": null, "band": null}},
 "methods": {"holt": ["snare"]}
}
```

`knows`, `aware_of`, `concerns`, `trade`, `aim` are written today by `engine/generate.py` (around `:400-409`); `places`, `ways`
by `write._seed_ways` (`write.py:520-567`); `livelihood` to `band` by `engine/livelihoods.fill` through one script (eelmouth's
agent keys, §2.2); `households.<h>.rows` is today's top-level `skills.households` (eelmouth); `methods` is made at load
(`wild/methods.py:321`, per research 02 §1.2; *inferred*, not read). Readers: `world.py:324-327`, `knowledge.seed`,
`perceive.seed` (`world.py:280-284`).

### 3.9 `ecology.json`

Stage `ecology`; 06 owns the content. The format fixes the top level and its keys:

```json
{
 "made": {"variant": "spun up", "history_years": 10, "ends_on": {"season": "summer", "day": 3}},
 "parcels": {"parcel:northby:74060": {"res": {"grass": {"S": 27.0, "K": 27.0, "r": 0.32}, "wild greens": {"S": 1.1, "K": 1.3, "r": 0.3}}}},
 "waters": {"water:reach:40417": {"fish": {"S": 61.0, "K": 74.2, "r": 0.3, "renewal": "fast", "unit": "meals"}}},
 "wild": {"state": {}},
 "sites": {}, "runs": {}, "legends": {},
 "stores": {"building:holt:house": {"hen": 6.0}},
 "history": [{"year": -4, "kind": "hard winter", "where": "area:wild:3.4"}]
}
```

| Key | Holds | Today |
|---|---|---|
| `parcels.<p>.res` | every living stock of a parcel at day 0, in engine units after `spec_unit` (`world.py:84-86, 150-153`): `plants` or the wild plant kinds, `grass`, `game`, the woods' `wood, young, dead`, `shallows`, `willow` | part W (`state`: `write.py:108-123`), part load (`world.py:147, 156-160`; `engine/wild.py:118`; `wild/water.py`, `wild/willow.py` at `world.py:298-299`) |
| `waters.<b>.<stock>` | a body's stocks, held once ([[D2-229 One fish stock per water body|D2-229]]) | load: `waters.py:24-48` sums its parcels' `fish`; the parcels' fish come from four scripts (README §1.5) |
| `wild.state` | the food web's state at day 0: exactly today's `w.s["wild"]["state"]` | load (`engine/wild.py:93-117`) |
| `sites`, `runs`, `legends` | heronries, rookeries, lodges; the fish runs; the legendary beasts | load (`engine/wild.py:119-120`, inside `state` today) |
| `stores` | goods the ecology puts in a store (hens) | load (`engine/wild.py:126-131`). 05 and 06 should move hens to holdings; the key is here so step D can be exact first |
| `history` | the spin-up's events worth keeping | not kept |

Mineral stocks (`quarry`, `seam`, `brine`) are not here: `seam` and `brine` belong to their feature (§3.6); `quarry` is per rock
parcel by `vocab.QUARRY_PER_UNIT` (`write.py:124-126`) and is written by settlement into `places.json` as
`parcels.<p>.quarry: {S, K}` until 04 makes rock a feature.

### 3.10 `report.json`, `creation.jsonl`, the attempts log

`report.json` (written by `finish`; kept even when the world is refused, in the attempt's scratch directory and summarised in
the attempts log):

```json
{
 "verdict": "kept",
 "refused": [],
 "checks": {"capacity": {"kind": "design", "stage": "settlement", "required": true, "waived": null,
            "ok": true, "value": {"Northby": 0.69}, "bound": [0.6, 0.7], "detail": "…"}},
 "pins": {"northby.at": {"asked": "north_bay.head", "got": [28.85, 33.5], "status": "met"}},
 "origins": {"stated": 14, "drawn": 412, "repaired": 3, "by_hand": 0, "override": 1},
 "repairs": [{"check": "capacity", "stage": "settlement", "lever": "fields", "before": 0.81, "after": 0.69, "rounds": 2}],
 "overrides": [], "waived": [{"check": "capacity", "reason": "a designed hardship (statement.checks)"}],
 "measures": {"people": 31, "households": 10, "food_margin": 0.31, "heat_margin": 0.31, "lake_km2": 0.0, "repairs": 3},
 "stages": {"land": {"seconds": 21.4, "cache": "built"}},
 "deviations": [], "descriptions": {"model": null, "written": 0, "failed": 0},
 "legacy": {"seed": 7, "targets": {}, "nodes": {}, "anchors": {}, "generated": []}
}
```

- `checks.<name>`: today's `{kind, ok, detail}` (`write.py:602-715`) plus `stage`, `required`, `waived`, `value`, `bound`.
  `kind` is one of [[D2-180 The generator's checks in two kinds|D2-180]]'s kinds as the code has them today: `physics`, `design`, `economy`, `wild`; 03 maps them to "design or
  run".
- `pins`: one entry a pin, `status`: `met | repaired | refused | waived`. Filling this replaces the constant `"every pin met"`
  (`write.py:618`).
- `legacy`: today's report keys (`seed, targets, nodes, anchors, generated`), so that `<name>.report.json` can be written
  unchanged for c2viz and `keep_land` until they read `places.json` (F-6).
- A script's own keys (Eelmouth's `fuel`, `larder`, …) become checks or measures of the stage that owns them (02, 05).

`creation.jsonl`: one JSON object a line, in order. Every line has `n` (line number), `stage`, `event`, and the fields below.

| `event` | Fields | From proposal §2.6 |
|---|---|---|
| `stage` | `variant`, `inputs` {name: sha}, `output` sha, `cache`, `seconds` | "each stage" |
| `origin` | `id`, `field?`, `tag`, `by?` (the statement path or the key that drew it) | "each fact's origin" (only where it is not the record's own `origin`; the records carry theirs) |
| `explored` | `what`, `for` (id), `candidates` (int), `measure`, `scores` (top 5 as `[id or cell, score]`), `chosen`, `rank` | "what was explored" |
| `check` | `check`, `kind`, `value`, `bound`, `verdict`: `pass | warn | refuse | repair | waived`, `reason?` | "each check" |
| `repair` | `check`, `value`, `request`, `to_stage`, `lever`, `after`, `round` | "each repair" |
| `override` | `target`, `field`, `before`, `after`, `statement_path` | "each override" |
| `attempt` | `n`, `of`, `log`, `line` | "the attempt this world was" |
| `migration` | `from`, `to`, `by` | world_as_built §7 |

The attempts log, `<store>/attempts/<statement sha>.jsonl`, one line per build attempt, appended whether or not a world is kept:

```json
{"at": "2026-12-08T14:02:11Z", "statement": "c41d…", "key": "seed=7", "generator": {"release": 1, "git": "a1b2c3d", "stages": {"land": "e09a…"}},
 "reached": "settlement", "outcome": "refused", "by": {"stage": "settlement", "check": "capacity", "pins": ["northby.food_share", "northby.at"]},
 "filter": null, "world_id": null,
 "measures": {"people": null, "food_margin": null, "heat_margin": null, "lake_km2": 0.4, "repairs": 2}, "seconds": 38.0}
```

`outcome` is `kept | refused | set_aside`; `set_aside` names its `filter` (a caller's own wish, such as
`make_water_worlds.py`'s `ok()`); `kept` carries `world_id`. A refused attempt is not stored: under the same `generator.stages`
hashes it rebuilds from statement and key.

### 3.11 The compile to today's `world.yaml`

`format.compile(world: Built) -> (dict, str)` returns the world as today's dict and as the file's exact text. It is a pure
function of the layers. The text is the two comment lines of `write.py:719-720` (which need `seed` and the file's stem: the stem
is `manifest.name`), then `yaml.safe_dump(d, sort_keys=False, allow_unicode=True, width=140)`.

**Order is part of the contract.** `sort_keys=False` means the bytes depend on the insertion order of every dict. The compile
therefore builds each dict in today's order, given below; each layer keeps its records in the order today's code makes them
(nodes: settlements then road-made nodes, `write.py:288`; parcels: group order; buildings and herds: by village, household,
`write.py:375-420`; agents: `generate.build`'s order).

Top level, in order:

| # | Key | From |
|---|---|---|
| 1 | every top-level key of `statement.yaml` except `generate` (and the statement's new generation parts), in the statement's order | `statement.yaml`, parsed as YAML so `children: {True: …}` keeps its key (§2.2 fault 3) |
| 2 | `generated` | `{by: "cybertron2.landgen", seed: grid.seed, configuration: grid.configuration}`, and `people: people.made` less `variant` when people exist (`write.py:431, 466`) |
| 3 | `nodes` | below |
| 4 | `roads` | below |
| 5 | `buildings`, `herds` | `society.json`, keyed by `legacy_id`, references turned to `legacy_id`s; a building's `size`, `fittings.beds`, `stock` are the stored (already resized) values |
| 6 | `wild` | `{land: …}` below |
| 7 | `claims` | `society.claims`; **position:** `write.py:443` uses `setdefault`, so if the statement has `claims` it stays at its statement position (1) |
| 8a | `lines`, `bounds`, `sim` | no people layer: `society.lines`; `bounds` and `sim` from the statement if it has them (then at position 1), else `write.py:446-448`'s defaults over `generate.bounds`, `generate.sim` |
| 8b | `agents`, `tree`, `history` | people layer present: below |

A node, in order: `name` (`nodes.<n>.name`), `text`, `parcels`, `unexplored: true` (only if true, `write.py:355-356`), `xy`
(`xy_km`), `elevation` (`elevation_m`), `rain_mm`.

A parcel, in order (`write.py:316-335`, then later insertions): `name`, `cover`, `size`, `side`, `height`, `text`, `adj`
(`legacy_id`s, sorted as today: `settle.py:499`), `fertility` (fields only), `state`, `terrain`, `soil`, `ecosystem` (if any),
`depth` (`band` 1, 2, 3 -> `edge`, `interior`, `core`; forest only), `land`, `spring` (`"brine"` when its spring's kind is
brine), `holder` (`society.holders`, as the household's `legacy_id`).

- `state`, in order: `plants`, `grass` (the keys `vocab.PER_UNIT[cover]` gives, in its order), `wood: {kind}` (from
  `wood_kind`), `game`, `quarry`, `seam`, then `brine`, then `crop` or `last_crop` (`write.py:108-129, 342, 425-427`). Values:
  in steps A to C the stages are today's code wrapped, so `ecology.json`'s `parcels.<p>.res` is not yet the source; a
  transitional key `places.json: parcels.<p>.state_v0` holds exactly today's `state` less `crop` and `last_crop`, and the compile
  copies it. It is removed at step D, when the engine reads `ecology.json`.
- **`state` and `holder` are inserted late today**: `state` exists at position 9 only if `_state` returned something
  (`write.py:321-323`); a field given `crop` with no earlier `state` gets `state` **after** `holder`-less keys by `setdefault`
  (`:425`), i.e. after `land`/`spring` and, since `holder` is set at `:422` before `:425`, after `holder`. The compile
  reproduces this: if `state_v0` is empty and `society.fields.<p>` is not, `state` goes last. (Northby_1 in twin bays shows it:
  `… land, holder, state`.)
- `land`, in order: `elevation, exposure, texture, held_mm, drain_rate, depth, base_fertility, position, rain_factor, sea_km,
  river`, then `down` (water parcels; the downstream parcel's `legacy_id` or `"out"`), then `water_body` (the body's
  `legacy_id`; inserted last, `write.py:442`). A parcel with no cells has no `land` but may gain `land: {water_body}`.

A road: `[a, b, days, {terrain, way, ends, stretches}]` with `a`, `b` and `ends`' keys and parcels as `legacy_id`s; `ends.<n>`
in order `parcels, side` and `hidden: true` only where today has it; **`stretches` as a dict keyed by the integers `1..days`**
(§2.2 fault 3), each `{landmarks}` (and `terrain` if the stretch has its own). A `"track"` element, if today's road has one,
follows `days` (`world.py:194`; I did not find the generator writing one). The exact key order inside the fourth element is
`landgen/roads.py:336, 351`'s, which I did not read in full: F-4's test is what pins it.

`wild.land`, in order: `version, km, ring_km, block_km` (`areas.meta`), `areas` (each: `kind, node, parcels` (sorted
`legacy_id`s), `km2`, `settled: false` (only vacant homes), then `summary`'s keys from `xy_km` on, in `areas.py:88-100`'s
order), `links`, `down`, `home`, `waters` (each body as `areas.py:151, 158, 176` writes it, with `areas` and `parcels`). Area
and body ids are `legacy_id`s. In steps A to C `down`, `home` and `waters` are copied from a transitional `areas.legacy`
block; from step B on, F-12 also derives them from the rasters and `recv` and compares.

An agent, in order (measured on twin bays, not read from `engine/generate.py` line by line): `household, born, stage, sex,
relations, memories, knows, aware_of, holdings, concerns, partner, role, model, born_line, trade, aim`, then `places`, `ways`
where `_seed_ways` added them (`parents`, `pregnant` and the like where present: position not measured), keyed by `legacy_id`, drawing `household … born_line, relations, memories, model` from `people.json`, `knows,
aware_of, concerns, trade, aim, places, ways, livelihood…` from `livelihoods.json`, `holdings` from `society.hands`; references
back to `legacy_id`s. Because one agent's keys come from three layers, **each layer's person record is stored in today's key
order and the compile uses a fixed order list** (`format/compile_order.py`: one tuple per record kind), not the order of
merging. `tree`, `history`: `people.json`, verbatim.

**Proving it** (F-4): `format.decompose(world: dict, cells: dict, report: dict, land) -> Built` splits today's generator output
into the layers; the test is `compile(decompose(generate(s))).text == the text write() gives`, byte for byte, for every golden
statement. Step 3 of world_as_built §10 then swaps `decompose` for real stages one at a time under the same test. I have not
built `decompose`; what I measured is the JSON round trip of the whole world dict (7 differing lines, both causes handled
above) and that the world holds no numpy scalars or tuples (a walk of the dict found none).

### 3.12 How a run records its world

| Where | Today | Design |
|---|---|---|
| run directory | `land.npz`, `land.report.json` (`run.py:877-882`) | `world/`: a copy of the built world's directory (the layers, `manifest.json`, `report.json`, `creation.jsonl`; `world.yaml` while the engine loads it). About 4 MB (§3.13) |
| `run.json` | `land: {kept, from, sha256}` | `world: {id, format, name, definitions, generator: {release, git}, kept: true, from}`; `land` stays for readers of old runs, filled as today from `world/land/cells.npz` until c2viz reads `world` |
| `run.db` meta | `spec`, `provenance`, `world_schema`, `seed` | adds `world` (the manifest, whole) and `provenance.engine_sha`; `spec` stays (it is what `World(spec)` is built from until 06's load) |
| resume, replay, continue | `land` read back, not compared (`run.py:949-950`) | the `world_id` recomputed from `world/` must equal meta's; a difference or a missing `world/` is refused (land_kept.md item 4), unless the world was hand-made with no directory |
| export | `LAND_FILES` (`exchange.py:103`) | `WORLD_FILES`: every file under `world/` listed in its manifest, each hashed into the export's manifest; `LAND_FILES` kept for importing old exports |
| a hand-made world with no directory | `land: null` | `world: null` and `run.json` says "hand-made, not built"; after F-13 a hand world is built through `resolve` and `finish` and has a directory |

`keep_land` becomes `keep_world(spec, spec_path, out) -> dict | None` (same place, `run.py:862`): it finds the built world by
`spec["generated"]["world"]` (the id, written by the compile from step A as one more key of `generated`; see §4 for why that
alone breaks byte identity and how it is staged), resolves it in the store, verifies it with `format.read`, and copies it.

### 3.13 Storage

- **Content-addressed:** the directory's name is `world_id`. Written to a temporary sibling and renamed, never edited after.
  Building the same statement with the same key and code gives the same id and is a no-op.
- **Size**, twin bays: `land/cells.npz` 3.9 MB with every field as `float32` and codes (measured, §2.6), or about 2.4 MB with
  floats rounded first (estimated from the measured 1.72 MB for the 11 float arrays plus the measured rest; not written out as
  one file); rasters under 10 KB (measured 0.7 KB and about 2 KB); the JSON layers together about 250 KB un-compressed (from the
  measured parts of §2.6); `world.yaml` 215 KB. **About 4.4 MB a world, or about 3 MB rounded**, against 7.0 MB today for the
  three files.
- **Where** (decision 8, [[W-25 Keeping each world's full 150 m land with it|W-25]]'s open question; default taken for this design, to be confirmed): a local store at
  `<repo>/worlds/` (git-ignored; overridden by `CYBERTRON2_WORLDS`), and the published copy in the run dataset
  `zachmacsmith/cybertron2-runs` under `worlds/<world id>/`, beside the runs, pushed by the exchange when a run that uses the
  world is published (so no world is published that no run uses). A run still carries its own copy (§3.12), so a run is whole
  without the store. Git holds statements, and `cybertron2/gen/golden.json`: `{statement path: {key, world_id, release}}`.
- `.gitignore:24-26` and its comment are withdrawn when F-7 lands; the committed `specs/**/<name>.yaml` generated worlds stay
  until their scripts are retired (world_as_built §8).

### 3.14 The package's functions (`cybertron2/format/`)

```python
FORMAT = 1

@dataclass(frozen=True)
class Built:                      # a built world in memory; arrays read-only (ndarray.flags.writeable = False)
    manifest: dict
    statement: dict
    grid: dict | None             # None: a world with no land
    cells: dict[str, np.ndarray] | None
    features: dict; features_r: dict[str, np.ndarray]
    places: dict;   places_r: dict[str, np.ndarray]
    climate: dict; society: dict; people: dict | None; livelihoods: dict | None; ecology: dict | None
    report: dict

def slug(name: str) -> str
def made_id(kind: str, parent: str, key: str | int) -> str
def sha_bytes(b: bytes) -> str                         # 16 hex
def sha_arrays(arrays: dict[str, np.ndarray]) -> str   # name, dtype.str, shape, bytes; name order
def definitions_sha() -> tuple[str, dict[str, str]]    # over cybertron2/defs tables
def write_layer(dir: Path, name: str, obj) -> str      # one layer, by its stage; returns its sha
def seal(dir: Path, stages: dict, attempt: dict | None) -> dict   # the orchestrator: manifest.json, world_id, rename into the store
def read(path_or_id, store: Path | None = None, layers: tuple[str, ...] | None = None) -> Built   # checks of §3.3; `layers` to read a few
def check_refs(b: Built) -> list[str]                  # every reference resolves; every raster code has an id
def compile(b: Built) -> tuple[dict, str]              # today's world dict and world.yaml text
def decompose(world: dict, cells: dict, report: dict, land=None) -> Built   # today's output into layers (steps A to C)
def append_attempt(store: Path, statement_sha: str, line: dict) -> int      # returns the line number
def migrate(dir: Path, to: int = FORMAT) -> Path       # a new directory and id; `migrations` filled
```

**Checks this document owns** (all kind *design* in [[D2-180 The generator's checks in two kinds|D2-180]]'s sense: about the artefact, run at `seal` and at `read`): F-a every
layer hash matches; F-b every reference resolves; F-c every raster's codes are in its table and its shape is the grid's; F-d a
parcel's `cells` equals its raster count and its `size` follows from it by the declared unit; F-e `adj` is symmetric, and every
pair not touching is in `adj_forced`; F-f derived summaries (`areas.summary`, a body's `km2`, a node's `elevation_m`) recompute
from the cells within rounding; F-g no id appears twice; F-h the compiled world loads in the engine (finish; 03). **Repair
levers:** none; a format fault is a bug in a stage, refused by name. **Creation-record events emitted by the format code:**
`stage` (from `seal`), `migration`.

## 4. From today to the design

Each step says whether every world stays byte-identical (meaning: `world.yaml`'s text, and the engine's day-0 state hash, for
the golden statements).

| Step | What changes | Byte-identical? |
|---|---|---|
| **A0. Determinism first** (F-1) | `write.py:82`'s tie broken by a fixed order (`sorted(set(...))` then count, so the first in sorted order wins); a test builds every generated statement in two processes under different `PYTHONHASHSEED` | **No, by design, for worlds that had a tie**: their `land.position` becomes one fixed value. Shown by listing, per statement, the parcels whose value was unstable before; every other byte is unchanged |
| **A. Self-describing, beside today's files** (F-2, F-3, F-5, F-6) | `format/` with ids, hashes, `manifest.json`, `statement.yaml` (the `generate:` block kept), `report.json` with `pins` filled and the two constant checks made real, `creation.jsonl` with `stage` and `check` events, the attempts log written by the three seed loops; written to the store by `landgen.write.write` in addition to today's three files | `world.yaml`: **yes**, with one staged exception: `generated.world` (the id) is **not** added to `world.yaml` in A; `keep_world` finds the world by hashing the statement and key instead. Making the two constant checks real can refuse worlds that pass today: each such refusal is recorded as a finding ([[DV-4 A failed check is evidence|DV-4]]) and listed; the world files of worlds still accepted do not change |
| **B. The land kept whole** (F-7, F-8, F-10) | `land/grid.json`, `cells.npz` with every field of §3.5 as `float32` and codes, `features.npz`/`places.npz` rasters cut from today's arrays; `keep_world`, `run.json: world`, meta `world`, refusal on resume; exchange `WORLD_FILES`; c2viz reads the store | `world.yaml`: **yes** (the generator still computes in `float64`; only what is saved narrows). The cells file is a new file with new bytes; `land.npz` is still written from it for old readers |
| **C. Layers and the compile** (F-4, F-11, F-12) | `decompose` and `compile`; the JSON layers written; `world.yaml` now produced by `compile` | **yes: this is the proof**, on every golden statement |
| **D. New ids and the engine's read** (F-13, F-14; with 06) | `legacy_id` dropped from the compile; the engine loads the layers; `state_v0`, `areas.legacy`, `model` removed; format 2 | **No.** Every id in state changes. Shown by a map `legacy_id -> id` per golden world and a test that the day-0 state under the new load equals the old state with ids mapped |

## 5. Tests and acceptance

Written before the build. "Golden statements" are fixed in 03; this document needs at least: `twin_bays_gen`, the three
`ladder_*_gen` statements, one water world, Eelmouth's statement once it exists, and **two held-out statements never used while
building** (one with a lake, one hand-made with no land), on seeds 1 to 5 each.

| Test | Passes when |
|---|---|
| T1 determinism | each golden statement built in 3 fresh processes with `PYTHONHASHSEED` 0, 1, 2 gives one `world_id` and one `world.yaml` text |
| T2 round trip | `read(seal(...))` returns layers equal to those written; hashes recompute; arrays equal bit for bit |
| T3 compile identity | `compile(decompose(generate(s))).text` equals `write()`'s text byte for byte, for every golden statement and seed, including the held-out ones. No statement is exempted; a statement that fails is a finding to fix in `compile`, not to skip |
| T4 references | `check_refs` is empty on every built world; a world with one reference deleted, one code out of range, and one duplicated id is refused, each by name |
| T5 id stability | adding one unrelated place to a statement (a fifth village far away) leaves the id of every place, parcel, road and household whose cells and names did not change; the test reports how many ids moved and why. It does not assert a number chosen to pass: it asserts that every moved id has a changed key |
| T6 float32 | for every array, `max |f64 - f32|` is below the field's declared precision; the compiled `world.yaml` built from the saved (narrowed) cells equals the one built in memory (this is what lets a land be loaded by hash for a later stage) |
| T7 load refusals | an unknown `format`, a changed layer byte, a definitions hash that differs from the engine's, a `world_schema` that differs on resume, a missing `world/` on resume: each refused with its own message |
| T8 run record | a bot run of a built world has `world/`, `run.json: world.id`, meta `world`; `exchange` export and import keep every file and hash; replay passes |
| T9 declared fields | a table in `format/fields.py` lists every field of every layer with its writer stage and readers; the test fails on a field in a built world not in the table, and on a table field no stage writes. (The proposal's §5 check for unread fields, made mechanical) |
| T10 attempts | a seed loop that keeps its fourth world leaves four lines, three with a reason, and the kept world's manifest points to line 4 |

Acceptance for the document's work as a whole: T1 to T10 pass on the golden and held-out statements; c2viz draws twin bays from
the store with `ground.fit` reporting nothing fitted.

## 6. Open questions

| # | Question | Recommended default | Waits on |
|---|---|---|---|
| 1 | Where built worlds live (decision 8) | a local `worlds/` store and the run dataset's `worlds/<id>/`; each run also carries a copy | Zach ([[QV-12 The generator redesign's ten decisions|QV-12]], [[W-25 Keeping each world's full 150 m land with it|W-25]]) |
| 2 | Does a run copy the world or refer to it? | copy (about 4 MB a run; a run is whole alone, [[D1-1 The run record supports everything cybertron 1's instrument did|D1-1]]/[[D1-3 The inverse of publishing|D1-3]] as land_kept.md cites them) | Zach; dataset size after twenty runs on one world |
| 3 | Round floats before storing (`h` to 0.01 m, shares to 0.001) to reach a third of today's size? | no in format 1: store `float32` unrounded, so a stage reading saved land computes what it did in memory to within `float32`; revisit with T6's numbers | T6 |
| 4 | Do `x`, `y` stay arrays or become `seed` plus the jitter rule? | arrays (0.7 MB): a format should not need generator code to place a cell | none |
| 5 | Ids of the dead in `tree` and `history` | names, as today, in format 1 | 05 |
| 6 | Is `area.summary` stored or derived at load? | stored and checked (F-f) until 06's load reads the rasters | 06 |
| 7 | One file a layer, or `society.json` split (buildings, herds, claims)? | one file a stage: the unit of ownership and of the cache | 03 |
| 8 | LLM-written descriptions (world_as_built open question 5) | kept in the layers as `text` with `text_by`; a rebuild reuses a text when the facts' hash is unchanged (today's `Describer` cache key, `write.py:202`) | 02 |
| 9 | Format migrations or rebuild only | rebuild; `migrate` exists but is written only for a world in use that cannot be rebuilt | Zach (decision 2) |
| 10 | `quarry` as a parcel field or a rock feature | parcel field in format 1 | 04 |

## 7. Work items

Owner sessions as 00 names them. Sizes: S under a day, M a few days, L a week or more.

| Id | Goal | Files | Size | Owner | Depends on | Acceptance |
|---|---|---|---|---|---|---|
| F-1 | Remove the set-order tie in `land.position`; the determinism test over every generated statement | `landgen/write.py:82`; `tests/test_gen_determinism.py` | S | 37.2 | none | T1; the list of parcels whose value was unstable |
| F-2 | `cybertron2/format/`: `slug`, `made_id`, the two hashes, `write_layer`, `seal`, `read`, `check_refs`, `FORMAT = 1` | `cybertron2/format/{__init__,ids,hashes,io}.py`; tests | M | c2viz | 03's package names | T2, T4 |
| F-3 | The manifest written for every generated world (stages as one stage `legacy` until 03's orchestrator), `statement.yaml` kept with `generate:` | `landgen/write.py` (`write`), `format/io.py` | S | c2viz | F-2 | a built twin bays has a manifest whose hashes recompute; `statement.yaml` holds `generate:` |
| F-4 | `decompose` and `compile` with the order lists; the compile-identity test | `format/{compile,decompose,compile_order}.py`; `tests/test_format_compile.py` | L | c2viz | F-1, F-2 | T3 |
| F-5 | `report.json` in the new shape: `pins` filled, "every pin met" and "access gates" computed, `required` and `waived` said; `legacy` block for old readers | `landgen/write.py:269, 456-460, 602-673`; `landgen/settle.py` (pins as placed) | M | 37.2 | F-2; 02's pin names | a world with a pin that cannot be met reports it `refused`; a `warn_only` check reads `waived`; each world newly refused is listed as a finding |
| F-6 | `creation.jsonl` (`stage`, `check`, `attempt`) and the attempts log, written by the three seed loops that exist | `format/creation.py`; `specs/make_water_worlds.py:515`, `make_wild_region.py:319`, `make_nutrition_runs.py:265` | M | c2viz, with 37.2 for the scripts | F-2 | T10; `make_water_worlds`'s silent `ok()` drops appear as `set_aside` |
| F-7 | The land whole: `grid.json`, `cells.npz` with every field of §3.5 as `float32` and codes; rasters `parcel`, `area`, `water`, `cover`, `eco` | `landgen/write.py:490-494, 593-599`; `wild/areas.py` (return its label); `format/land.py`; `.gitignore:24-26` | M | 37.2 | F-2 | T2, T6; sizes reported against §2.6 |
| F-8 | The store: local `worlds/`, content-addressed write, lookup by id; `golden.json` | `format/store.py`; `cybertron2/gen/golden.json` | S | c2viz | F-2; decision 8 | the same statement built twice gives one directory; T1 over the golden list |
| F-9 | `engine_sha` beside `code_sha`; resume compares it; `WORLD_SCHEMA` compared on resume and `continue` | `engine/journal.py:57-68, 118-130`; `engine/run.py:913-945`; `engine/schema.py` | S | 37.4 | 03's module lists | T7 (schema and engine parts); a `landgen/` edit no longer prints "the code has changed" |
| F-10 | The run records its world: `keep_world`, `run.json: world`, meta `world`, refusal on resume, `WORLD_FILES` in the exchange | `engine/run.py:862-883, 949-952`; `engine/journal.py:183-195`; `engine/exchange.py:95-103, 264` | M | 37.4 | F-2, F-8 | T8; T7 (missing world) |
| F-11 | The definitions hash in the manifest and its check at load | `format/hashes.py`; `cybertron2/defs/` (03); `engine/run.py` (start) | S | c2viz with 37.4 | 03's `defs` | T7 (definitions) |
| F-12 | The field table and its test; derived-summary checks (F-d, F-e, F-f) | `format/fields.py`, `format/checks.py`; tests | M | c2viz | F-4, F-7 | T9; F-f passes on every golden world; the `adj_forced` count is reported per world ([[QV-5 Whether the generator should keep each parcel in one piece|QV-5]]'s measure) |
| F-13 | Hand-made worlds through the format: `decompose` for a world with no land (`grid: null`), so every world a run starts from has a directory | `format/decompose.py`; `engine/run.py` | M | c2viz | F-4; decision 4 | T3 on three hand-made worlds (valley, Combe, Wenbridge); T8 on one |
| F-14 | Format 2: new-form ids through the compile and the engine's load; `legacy_id`, `state_v0`, `areas.legacy`, `model` removed | `format/*`; `engine/world.py` (06's load) | L | 37.4 with c2viz | F-4, F-12; 06's load; 02's run settings | the day-0 state under the new load equals the old with ids mapped, on every golden world; T5 |
| F-15 | c2viz reads the store: `ground.find` by `world.id`; parcels and roads from `places.*`; `fit` and `_roads` kept only for old runs | `c2viz/ground.py:26-45, 60-141, 189-263`; `c2viz/ENGINE.md` §12 | M | c2viz | F-7, F-10 | twin bays drawn from the store, nothing fitted; an old run still draws |
| F-16 | The spec pages: `spec/world/format.md` (new) and a version line for the world file in `spec/core/world_schema.md`, once [[QV-12 The generator redesign's ten decisions|QV-12]] is decided | `docs/cybertron2/spec/world/`, `spec/core/world_schema.md`, `spec/record/` | S | c2viz | Zach's decisions | every rule cites its decision |

## Note to the integrator

**The three weakest points.**

1. **The compile's order rules (§3.11) are read from `write.py`, not proved.** I did not build `decompose` or `compile`. The
   late insertions (`state` after `holder`, `water_body` last, `claims` by `setdefault`) are the kind of thing a first run of T3
   will correct; there are surely more (an agent's key order comes from `engine/generate.py`, which I read only around
   `:400-414`; a road's fourth element from `landgen/roads.py`, of which I read two lines). F-4 is sized L for this reason and
   is the item most likely to grow.
2. **Ownership of stocks and transitional fields.** To keep steps A to C byte-identical while stages are still today's code, the
   format carries four fields that contradict its own principles for a while: `places.parcels.<p>.state_v0`, `areas.legacy`,
   `persons.<p>.model`, and `legacy_id` everywhere. Their removal is all in F-14, which depends on 02 (run settings), 05 and 06.
   If F-14 slips, format 1 stays half-old. The split of a parcel's `state` between `ecology.json`, `features.json` (seam,
   brine), `places.json` (quarry) and `society.json` (crop) is my reading of "one owning stage a fact"; 04, 05 and 06 may each
   want it cut differently.
3. **Made ids keyed by cell index.** `parcel:<place>:<lowest cell>` is stable under unrelated changes but not under a change of
   grid (cell size or extent), and a parcel that loses its lowest cell is renamed though it is "the same field". I chose it
   because it needs no draw and no order; T5 measures rather than asserts. If rebuilds under new code must keep parcel identity
   (world_as_built open question 2), this rule is not enough and nothing here replaces it.

**Every place I guessed or did not check.**

- `h` is "the height after breaching and filling": inferred from the proposal's field list and `write.py:607-609`'s comment, not
  read in `physical.py`. `h_raw`, `level`, `discharge` are names for things 04 must confirm exist or can be made.
- That `L.cover`/`L.eco` at save time are after clearing by settled age (so `cover_natural`/`eco_natural` are new): from
  world_as_built.md §4 and README §5a; I did not read `settle.py:565` or `ecology.settled`. My own measurement (84 of 114 parcel
  cells differ from their parcel's cover) shows only that the cells' cover is not the parcels'.
- `tree` and `history` readers, `methods.seed_by_land`, `make_calibration_worlds.py:270`: from greps and research 02, not read.
- I did not read `c2viz/ENGINE.md`, `docs/cybertron2/spec/world/*.md`, `engine/exchange.py` beyond `:80-103` and `:250-265`,
  `engine/run.py` beyond `:835-960`, or research 01 in full (I measured the cells and listed the land object's attributes
  directly instead); research 02 I read to §2.1. The claims I lean on from them are marked where used.
- The brief's `write.py:617` for the hard-coded "every pin met" is `:618` in this tree (`:617` is the check above it).
- Sizes: the 3.9 MB, 3.2 MB, 2.5 MB and 1.72 MB figures are measured on twin bays seed 7 only; "about 2.4 MB rounded" and
  "about 250 KB of JSON layers" are sums of measured parts, not files I wrote. The area raster's 2 KB is from a block-shaped
  stand-in, since `areas.build` does not return its labels.
- `np.savez_compressed` byte stability was tested in one process only.
- The store's location, the run copying its world, `CYBERTRON2_WORLDS`, `gen/golden.json`, `gen/RELEASES.md`, `format/fields.py`
  and `compile_order.py` are names I made up; 03 may rename them.
- The definitions waiver flag (`--definitions-differ`) and refusing on a `world_schema` difference at resume are my defaults;
  06 owns the engine's side and may prefer a warning for old runs.
- `engine_sha`'s module list is left to 03; I assumed `wild/` counts as engine because `world.py:140, 297` imports it.
- The check kinds: the code has four (`physics`, `design`, `economy`, `wild`); 00 says [[D2-180 The generator's checks in two kinds|D2-180]] has two (design, run). I kept the
  code's and left the mapping to 03.
- The scratchpad was shared with other authors (my first pickle was overwritten by another's file of the same name); my
  measurements were re-run from a fresh generation in my own folder, so they do not depend on it.
