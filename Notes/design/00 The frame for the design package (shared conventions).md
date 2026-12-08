---
id: docs/review/37_growth/02zzzq_pipeline/design/00_frame.md
kind: note
updated: "2026-12-08"
---
# 00: The frame for the design package (shared conventions)

*note · `docs/review/37_growth/02zzzq_pipeline/design/00_frame.md`*


8 Dec 2026, the c2viz session, for the generator redesign's design package ([[WV-7 The generator redesign's design package|WV-7]], under [[WV-6 The generator redesign|WV-6]]). Zach (8 Dec): "Work with fable to
design everything. Scope it out and write strong documentation we could use to go and develop everything now."

**Status:** design for review. Nothing here is decided; the decisions are [[QV-12 The generator redesign's ten decisions|QV-12]] (ten points) and [[Q-45 The generation redesign|Q-45]]. Where a document needs a
decision to go on, it takes the recommendation in `docs/cybertron2/proposals/world_as_built.md` §11 as its working assumption, says so
in one line, and says what changes if Zach decides otherwise.

## What the package is

Six design documents, each detailed enough to build from, and a build plan that orders their work items. They elaborate
`docs/cybertron2/proposals/world_as_built.md` (read it first, all of it) and must not contradict it silently: a disagreement is
written as "proposal says X; this document recommends Y because Z".

| Doc | Covers | Owns (is the authority on) |
|---|---|---|
| 01_world_format.md | the built world on disk: every file, every field, types, units, ids, the manifest, the creation record and attempts log, versions, the compile to today's `world.yaml`, the run's link to its world | field names and types of every layer |
| 02_statement.md | the statement: grammar of every part, must / aim / lean, outcome features, overrides, checks, `base:` merges, validation, and today's worlds and 18 scripts rewritten as statements | the statement's keys |
| 03_orchestrator.md | the stage contract, keys, cache, checks and repair routing, the report, determinism and golden worlds, versions, the package cut (shared, generator, engine) and its import rules with feature packages | stage interface, package layout, key scheme |
| 04_land_features_places.md | stages land, features (water bodies and the lake on stated outcome), climate, settlement (nodes, parcels, areas, roads as cell groupings) | the land and place layers' algorithms |
| 05_society.md | stages holdings, people (forward, backward, by hand), livelihoods and knowledge; the run gate's rules as constraints | the society layers' algorithms |
| 06_ecology_engine.md | stage ecology at day 0 (wild populations, fish per body, runs, spin-up, history); the engine side: load as a read, `World.land`, water bodies in state, journal, migrations | the ecology stage and the engine's load |
| 07_build_plan.md | (written last, by the integrator) every work item, ordered, with owner, size, depends-on and acceptance | |

## Names used across all documents (provisional; 03 may rename, and then every document follows)

- **Packages.** `cybertron2/format/`: the world format, its version, reading and writing built worlds, ids. `cybertron2/defs/`: the
  definitions (today `engine/data.py`'s tables and the like) and the shared models (capacity, yields, heat, stock per unit; today's
  `cybertron2/capacity/` moves or is re-exported here). `cybertron2/gen/`: the generator (statement, orchestrator, `gen/stages/`).
  Existing `landgen/`, `peoplegen/`, `wild/` stay as libraries the stages call at first. `cybertron2/engine/`: the engine.
  (`cybertron2/world.py` is an old file; do not use `world` as a package name.)
- **Stages, in plan order, and the layer each owns:** `resolve` (statement.yaml, the definitions snapshot), `land`
  (land/cells.npz), `features` (land/features.json), `climate` (climate.json), `settlement` (places.json), `holdings`
  (society.json), `people` (people.json), `livelihoods` (livelihoods.json, with knowledge), `ecology` (ecology.json), `finish`
  (report verdict, world.yaml). Files as in world_as_built.md §2.2.
- **Ids:** strings, never positions. A stated thing keeps its stated name as id (slugged); a made thing takes
  `<kind>:<parent id>:<key>` where key is stable under unrelated changes (01 fixes the exact rule).
- **Keys:** every draw from `landgen/keyed.py`'s sha256 scheme, as `key(seed, stage, entity_id, purpose)`; never Python's `hash`,
  never set order, never a shared sequence.
- **Units:** SI in the land and features (m, km², mm a year, m³ a second, °C); engine units only through a conversion declared in
  `defs/`.
- **Origin tags** on every made fact: `stated | drawn | repaired | by_hand | override` (world_as_built.md §2.6).

## How each document is written

Sections, in this order:

1. **Purpose and scope** (what it covers and what it leaves to which other document).
2. **What exists today**, from the code, read, not summarised: file:line for every claim; mark each claim *checked* (you read or
   ran it) or *inferred*. Include the faults the research found in this area (`docs/review/37_growth/02zzzq_pipeline/README.md` and
   `research/`).
3. **The design:** concrete data shapes (an example in JSON or YAML for every layer or part it owns), function signatures in
   Python, algorithms in numbered steps, the checks it runs and their kind ([[D2-180 The generator's checks in two kinds|D2-180]]: design or run), the repair levers it offers, the
   creation-record events it emits.
4. **From today to the design:** the order of change, and for each step whether it leaves every world byte-identical, and if not,
   what changes and how that is shown.
5. **Tests and acceptance,** written before the build (failures_as_evidence.md): what passes means, on which worlds and seeds,
   including held-out ones; never a threshold set so one world passes.
6. **Open questions,** each with a recommended default and what it waits on.
7. **Work items:** numbered with the document's prefix (F for 01, S for 02, O for 03, L for 04, P for 05, E for 06), each with a
   one-line goal, the files it touches, size (S under a day, M a few days, L a week or more), owner session (37.2 land and generator
   stages, 37.4 engine and ecology, c2viz orchestrator and people seam; [[D2-237 Code changes live under a thread|D2-237]]), depends-on (other items, any document's), and its
   acceptance test.

## Rules for the authors

- Read the code and the documents named in your brief yourself. Do not rely on another note's summary of code you can open; where you
  cite research notes, check the claim you lean on.
- General, not fitted ([[DV-4 A failed check is evidence|DV-4]], `docs/cybertron2/proposals/failures_as_evidence.md`): no constant chosen so one world passes; a failed check
  is a finding about the model; seed loops replaced by repair and recorded.
- Grounded in the engine: anything the generator makes must be something the engine's state holds and reads (CLAUDE.md, "Visuals are
  drawn from the engine" applies to the world too). Keep to the feature seams ([[D2-244 The engine's reworking into feature packages|D2-244]]).
- Write only your own document file. Do not edit any other file, do not commit. Scratch work in your scratchpad. You may run code
  (read-only on the repository) and should measure where a number matters; say what you ran.
- Plain, direct prose; tables where they help; no filler. Length: as long as it must be to build from, no longer.
- Finish with a short note to the integrator: the three weakest points of your design, and every place you had to guess.
