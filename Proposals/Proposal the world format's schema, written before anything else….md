---
id: docs/cybertron2/proposals/world_schema.md
kind: proposal
updated: "2026-12-09"
---
# Proposal: the world format's schema, written before anything else that touches it

*proposal · discussion · `docs/cybertron2/proposals/world_schema.md`*

> the world format's schema written first: the world file the engine reads, declared in one module both sides import with one validation (generator, load, a test over every world), unknown keys refused; the built world's layers as the fields each stage owns (no dumps, no diffs); the 19 seed steps sorted into conversion, defaults, installs and generation, the generation moved to stages (a new ecology stage)


**Status:** discussion (nothing built). **Owner:** the c2viz session (the world format: [[CA-2 The generator redesign's proposal|CA-2]], provisionally agreed by arch on 8 Dec;
the generator: [[DV-6 All generator code|DV-6]]). **Thread:** [[WV-8 The lean generator rebuild, built|WV-8]] (step A5, the engine reads the built world), [[OV-24 A5 (the engine reads the built world), schema first|OV-24]]; [[QV-23 Whether Zach's expectation becomes a rule|QV-23]] (whether schema-first is the rule).
The engine's side (load) is 37.4's and arch's: named on every merge that touches `engine/` ([[D2-237 Code changes live under a thread|D2-237]]).

**Affects:**
- `cybertron2/world_format/` (the schema module, new);
- `cybertron2/landgen/layers.py`, `write.py` (layers written to the schema);
- `cybertron2/engine/world.py` (`World.__init__` and `SEED_STEPS`: validation at load; generation moved out, later);
- `engine/schema.py` and `spec/core/world_schema.md` (the state's shape, [[D4-100 The world record's shape is declared and versioned|D4-100]]: unchanged, and named as the other half);
- `docs/review/37_growth/02zzzq_pipeline/design/01_world_format.md` (marked superseded where this differs).

## Summary

**Zach, 8 Dec:** "the generator should properly be pulled out from the engine, with just shared schema for the input / output".
**Zach, 9 Dec:** "I thought literally step 1 of building anyhting, anything at all or touching anything at all was a schema for the
world format???"

**What exists:**
- **The state's shape is declared** ([[D4-100 The world record's shape is declared and versioned|D4-100]]): `engine/schema.py` lists the fields of `World.s`, the engine's state after load, at
  version 17, with a test. That is the engine's output and its checkpoints.
- **The world file, the engine's input, has no declared schema.** What `World.__init__` and its 19 seed steps read is defined only by
  the code that reads it. A key nothing reads is silently ignored.
- **The built world's directory** (`world_format/`, [[DV-5 The generator is rebuilt now, lean|DV-5]]) has a manifest, the statement, the land, the report and the creation record,
  as built and documented in its docstring.
- **Its stage layers have no schema** (`landgen/layers.py`, [[DV-7 The built world is split into one layer file per generator stage|DV-7]]). Measured on one build (basin in a ring of hills, seed 12):
  - `land` and `places` are the generator's own objects with their fields dumped. `places` also carries the generator's working
    lists (`carry`: settlements, extra places, roads, the picture's road cells, the people's counts by surname).
  - `holdings`, `people`, `work` and `minds` are each a diff of the compiled world file's top-level parts. The diff is by whole part:
    `holdings` sets the whole file (84 KB); `people` sets `agents` whole again (172 KB); `work` sets `agents`, `nodes`, `buildings`
    and `herds` whole again (224 KB); `minds` sets `agents` whole a third time to add lore lines (336 KB).
  - So a layer says nothing about which fields a stage owns, and a stage can change anything an earlier one wrote.
- **A field-by-field design was written on 8 Dec** (`design/01_world_format.md`) and not followed: the lean build kept its directory
  and manifest and dropped the rest without a decision.

**The proposal, in three parts, in this order:**
1. **The world file's schema** (§1): every key the engine reads, declared in one module both sides import, versioned, with one
   validation the generator runs on what it writes, the engine runs on what it loads, and a test runs on every world in the
   repository. Unknown keys refused.
2. **The built world's schema** (§2): the directory, the manifest, the land's arrays, and each stage's layer as the world-file fields
   that stage owns, by an ownership table. No dumps, no diffs.
3. **Load as a read** (§3, A5 proper): the 19 seed steps sorted into conversion (stays in the engine), defaults (stays, declared in
   the schema), runtime installs (stays), and generation (moves to a generator stage, as world-file fields that stage owns). Done
   after 1 and 2, step by step, with arch.

**The rule asked ([[QV-23 Whether Zach's expectation becomes a rule|QV-23]]):** no stage, generator change or engine change that touches the world format is built before the schema
it reads and writes is written, with a test that checks built worlds against it.

## The proposal

### 0. Principles

- **Two schemas, two owners, one boundary.** The world file (input) is the format's, c2viz's ([[CA-2 The generator redesign's proposal|CA-2]]). The state (`World.s`) is the
  engine's ([[D4-100 The world record's shape is declared and versioned|D4-100]]). Load converts one into the other. Neither side reads the other's code to know a shape.
- **Declared, not inferred.** A field exists when the schema lists it, with its type, unit, meaning and owner. Code that writes or
  reads a field not listed fails a test.
- **Refused, not ignored.** An unknown key in a world file is refused by name at load, as the statement already refuses unknown
  words ([[DV-5 The generator is rebuilt now, lean|DV-5]], `landgen/statement.py`).
- **One validation, three callers:** the generator's last step (it never writes what fails), the engine's load (it never reads what
  fails), the test over every world in the repository.
- **Versioned on change.** Any change to a field (added, removed, renamed, a meaning or unit changed) moves the format's version,
  with a line in the spec, as [[D4-100 The world record's shape is declared and versioned|D4-100]] does for the state. Additive changes and breaking changes are told apart ([[OV-19 Propose to 37.4 and arch|OV-19]]'s proposal for
  the state, applied here too).
- **Substitute, don't layer ([[DR-1 Substitute, don't layer|DR-1]]).** No legacy ids, no byte-identical compile to today's file as a goal; old worlds are built again
  or refused, never migrated silently.

### 1. The world file's schema

#### 1.1 What it declares

One module, `cybertron2/world_format/schema.py`, importing nothing of the engine or the generator:

| Part | Holds |
|---|---|
| `FORMAT` | the version |
| `TOP` | each top-level key: its kind (table, list, record, value), required or optional, its owner, the seed step that reads it |
| `TABLES` | for each table (nodes, parcels within a node, roads, buildings, herds, households, agents, things, claims, agreements, customs, lore, wild, ...), each field: type, unit, allowed values, required or optional, default if optional, owner, meaning in one line, the decision it comes from |
| `REFS` | which fields refer to which table's ids (a parcel's `adj`, a building's `parcel`, an agent's `household`), so dangling references are refused |
| `validate(world) -> list[problem]` | every problem, each naming its path (`nodes.s1.parcels.s1_3.cover: 'feild' not a cover`) |

**Owner** is one of: `stated` (written by hand in a world file), or a generator stage (`land`, `places`, `holdings`, `people`,
`work`, `minds`, and the new ones §3 adds). A field may have both (a hand world states what a stage would make).

**Definitions are not repeated.** Allowed values that come from the engine's tables (covers, items, techniques, fittings, building
kinds, livelihood rows) are named by table (`cover: one of COVERS`), and the validation reads those tables through the shared
definitions, not copies of them. Where the definitions live is the package question (world_as_built.md §2.5, [[CR-1 Package cut and gate placement conflict between generator redesign|CR-1]]); until it is
settled the validation imports `engine/data.py`'s tables and the engine's `rows/` files read-only, the one exception to "imports
nothing of the engine", named in the module.

#### 1.2 How it is written: measured from the load, then read

The first draft is measured, not remembered:
1. **Every key the load reads.** `World(spec)` run on worlds whose dicts record each key read, step by step (`02zzzq_pipeline/world_schema/reads.py`, to be kept as a tool). On the repository's 13 hand-made world files that load, it
   records 310 distinct key paths, by seed step. On generated worlds: §1.4.
2. **Every key the generator writes.** The same walk over generated worlds' files.
3. **Read each seed step** for meaning, unit and default (the code: `engine/world.py` 1047 to 1296 on main).
4. **The difference between 1 and 2** is the first finding: keys written that nothing reads (refused from then on, or given a reader),
   and keys read that no generator stage writes (stated only, or a gap).

Keys read during a run (not at load), through `w.spec` (the climate, the calendar, the wild layer's settings), are caught by the
same walk over a one-day bot run.

#### 1.3 What validates, and when

| Caller | When | On a problem |
|---|---|---|
| the generator | its last stage, before writing | the build fails, naming the field and the stage that wrote it (a generator fault, never a statement's) |
| the engine | `World.__init__`, before the first seed step | refused by name; a run never starts on a world that fails |
| the test | every world file in `cybertron2/specs/`, every world the tests build, every golden world | fails, naming the file and the path |

**Four forms of file sit in `cybertron2/specs/` today** (26 files): 13 full world files (they load); 9 people-less files in the
`lines` form, which `engine/generate.build` turns into full files (most `_s<n>` files are their outputs: hamlet_s1, hollins_s7, valley_s5); 3 parts merged over a
`base:`; 1 generate statement. Only the first is a world file. The schema names the other three as inputs (to the people build,
to the merge, to the generator), each validated by its own reader: the statement by `landgen/statement.py`, the `lines` form and
the `base:` merge to be given theirs, or folded into the statement (02_statement.md §4).

#### 1.4 The generated world's file, measured

Two generated worlds (basin in a ring of hills and coast, seed 12, with people), walked as written and as loaded (record
ids generalised to `*`):

- **They write 358 key paths; the load reads 256 of them.**
- **102 written and not read at load:**
  - the generator's own record (`generated.*`, 35 paths: its seed, configuration, the people build's foundings and forms);
  - the genealogy (`tree[]`, `history[]`, 17);
  - fields the work stage writes that no seed step reads: `buildings.*.keeper`, `buildings.*.size`, `agents.*.band`,
    `agents.*.livelihoods`, `agents.*.specialism`, `skills.households`;
  - `nodes.*.rain_mm`, `wild.land.version`, `ring_km`, `block_km`.

  Some are read later in a run through `w.spec` (the walk's next pass) and some are read by nothing: each gets a reader, moves to
  the report, or is cut.
- **96 paths the load asks for that generated worlds never write:** optional fields with defaults, among them a building's
  condition, level, rooms, door and tier; a parcel's fence and ground; a stock's run settings; `physics`, `lifespan`, `memory`,
  `customs`, `cold_days`, `shelter_levels`; the wild layer's `knobs`, `kinds_off`, `history_years`. Each needs its default declared,
  or its owner named.
- **The 13 hand-made world files** that load read 310 paths; 130 of them appear in no generated world (claims, agreements,
  customs, fences, seeded works, road ends at named places): the hand-made half of the schema.

**The walk's limits:** it misses keys copied wholesale at the C level (`dict(a["relations"])` reads no key through Python), so a
few fields shown as unread are read; and road ends keyed by place ids are not yet generalised. Making the walk exact is step S1.

### 2. The built world's schema

#### 2.1 The directory and the manifest

As built (`world_format/__init__.py`), now declared in the same module:

```
<store>/<world id>/
    manifest.json       format, world id, hashes of every file, the code that made it, layers a script changed, the attempt
    statement.yaml      the statement as given
    world.yaml          the world file (§1), complete; the only thing the engine reads
    land/grid.json      the grid and each array's dtype, unit and code table           (new: from 01 §3.5)
    land/cells.npz      the land's arrays, each declared in grid.json                    (as built; declared)
    stages/<stage>.json each stage's layer (§2.2)
    report.json, creation.jsonl, picture.png
```

The manifest's fields are declared (from 01 §3.3, cut to what is built: no per-stage cache, no release numbers, [[DV-5 The generator is rebuilt now, lean|DV-5]]).

#### 2.2 A stage's layer: the fields it owns

Each stage's layer holds exactly the world-file fields the schema gives that stage as owner, as records keyed by their ids, plus
the stage's own declared working outputs that later stages read and the world file does not hold (a settlement's site cell, its
household targets, the surnames planned). Nothing else.

**The ownership table** (first cut, to be completed from §1.2):

| Stage | Owns in the world file | Owns as working outputs |
|---|---|---|
| land | (nothing in the world file) | `land/cells.npz` and `grid.json`; the anchors; the resolved settings |
| places | `nodes` (name, text, unexplored, xy, elevation, rain_mm), each parcel's place fields (name, cover, size, side, height, adj, text, terrain, soil, ecosystem, land, fertility, spring), `roads`, `wild.land` | each place's site cell, kind, targets; the households planned with their surnames |
| holdings | `buildings`, `herds`, `claims`, each parcel's `holder` and its crop state, `households`, `lines` | the livings drawn and why |
| people | `agents`' person fields (household, born, stage, sex, role, parents, partner, relations, memories, born_line), `tree`, `history` | |
| work | `agents`' work fields (knows, aware_of, trade, concerns, aim, livelihood, crafts_first, kept, band), `skills` | the fill's report |
| minds | `agents`' minds fields (places, ways, the seeded lines), `lore`, `customs` | the run gate's verdict |

**Composition is by field, not by part:** `world.yaml` is the union of the layers' fields; two stages owning one field is a schema
error, caught by the test. A later stage that needs to change an earlier stage's field (today: `work` rewriting `buildings` and
`herds`; `minds` rewriting all of `agents`) is either given that field as owner, if it is really its decision, or asks for it as an
input and leaves it alone. Each such case today is listed and settled one by one (§2.3).

**The land and places layers stop dumping objects.** Each is written as declared fields (the land as arrays in `grid.json`, the places
as their world-file records plus the declared working outputs); reading them back builds the generator's objects from those fields.
The `carry` block goes: what later stages read from it becomes declared working outputs, the rest (the picture's road cells) moves
to the report.

#### 2.3 What changes in today's code, found by the measurement

- `work` writes `nodes`, `buildings`, `herds` (the keepers of buildings and herds, and parcels' works): either `holdings` decides
  keepers, or keepers become a `work`-owned field, not a rewrite of the parts.
- `minds` rewrites all of `agents` to add each person's seeded lines and lore: these become `minds`-owned person fields.
- `holdings` writes `days`, `calendar`, `climate`, `packs`, `generated`: run settings and statement facts, owned by `stated` (the
  statement), copied by the generator's first stage, not by holdings.
- `_society`: a working key in the world file, to move to the holdings layer's working outputs.

### 3. Load as a read (A5): the 19 seed steps sorted

From `engine/world.py` on main (`SEED_STEPS`, arch's wave 1.3, PR 93). **Conversion** turns the file's records into the state's.
**Default** fills a field the file may omit, with a declared default. **Install** sets up the engine's own processes. **Generation**
makes content the file does not state (stocks, draws, histories), which the principle (world_as_built.md §7) moves to a generator
stage.

| Step | Conversion | Default | Install | Generation |
|---|---|---|---|---|
| places | nodes, parcels, units (`_unit`), adjacency both ways, fences' need, works, crops normalised | `side`, `height`, `fertility` from the land | | forest stocks (`forests.seed`: trees, young growth, dead wood); grass on pasture and meadow |
| roads | roads, ends (`layout.build_ends`) | terrain, stretches (`roads.build`), `way` | | |
| buildings | buildings, free floor that fits | shelter level from condition | | |
| herds | herds by role, lost herds | six cows when none given | tags (H1, H2) | |
| households | households | name, rules | | |
| people | people, hands | stage from `born` | | each person's frailty, attack and defence, drawn by name |
| claims | claims; `holder` as a claim | | | |
| fields | a field's holdings, crops by holding | | | |
| houses | | a house claimed by its household | | |
| starting places | | a person at their house's place | | |
| heads | | the eldest adult member | | |
| things | things lying at a spot | | | |
| agreements | seeded debts | | agreements' processes | |
| knowledge | what each person knows (`knowledge.seed`), noticing (`perceive.seed`) | | | dibbling known to someone (`seed_world`); for a generated world the work and minds stages already write what this adds ([[DV-13 The society is made in two stages|DV-13]], [[DV-14 After work, a last stage, minds, writes what each person knows of the…|DV-14]]) |
| stores | | | the store's overflow rule | |
| book | | | the household's book | |
| waters | one fish stock a water body, summed from its parcels | | | (the parcels' fish are generation today: four scripts) |
| wild | | | | the wild layer's land summary and starting populations: ten years of history (the 79 to 86% of a build, `ranges/profile.md`) |
| shallows and willow | | | | the shallows on water and fen parcels by water type; wild willow |

**What moves, and to which stage** (each a new world-file field, owned by the stage named; a hand world either states it or is
built through the stages once, as world_as_built.md §8 proposes):

| Generation now at load | Moves to | As |
|---|---|---|
| forest stocks, grass | places (or a new `ecology` stage after places) | each parcel's `state` stocks, at day 0 |
| shallows, willow | the same | each parcel's `state` stocks |
| the wild history and starting populations | a new `ecology` stage after places (it reads only land, places, calendar, climate and the seed) | `wild.state` at day 0 |
| a water body's fish | the same | the body's stock |
| frailty, attack, defence | people | person fields |
| dibbling known to someone | work (already, for generated worlds) | a person's `knows` |

The `ecology` stage is the one new stage: 01 §3.9 designed its layer (`ecology.json`); its content is 37.4's wild layer, run by the
generator instead of at every load.

**Order with arch.** arch offered ([[OA-14 Correct the build plan's seed steps|OA-14]]) to mark these steps in its build plan. This table is that marking from the format's side;
arch checks it against the engine and the moves are made one step at a time, each with its owner named ([[D2-237 Code changes live under a thread|D2-237]]).

### 4. Order of work and acceptance (each written before the step)

| Step | What | Accepted when |
|---|---|---|
| S1 | The read and write walk as a kept tool; the measured key lists | run on every world file in the repository and two generated worlds; its output committed as the evidence |
| S2 | `world_format/schema.py`: the world file's schema, the validation; the test over every world | every world file in `cybertron2/specs/` and every generated world validates, or its problems are listed and each is answered (fixed, or the schema changed with a reason); a key not in the schema fails the test |
| S3 | Validation at the generator's end and at the engine's load | a world with an unknown key or a dangling reference is refused at load, by name; the generator refuses its own faulty output |
| S4 | The built world's schema: manifest, `grid.json`, the ownership table; layers written as owned fields | every stage writes only the fields it owns (test); the union of layers equals `world.yaml`; layers read back give the same world ([[DV-7 The built world is split into one layer file per generator stage|DV-7]]'s test, kept) |
| S5 | The moves of §3, one step at a time, with arch and 37.4 | each move: the field declared first, written by its stage, the seed step's generation deleted ([[DR-1 Substitute, don't layer|DR-1]]), the six behaviour worlds checked as arch's wave rules ask |

**Size:** S1 small (the walk exists as a scratch script); S2 the largest (about 900 key paths to declare, most in tables of the same
shape); S3 small; S4 medium; S5 one short branch a move.

## Why

- Zach asked for it, twice, as the first thing.
- Without it, two sessions changed the same boundary in two directions in one day (the generator's layers and arch's seed steps),
  and neither had a document to check against.
- The measurement already shows what an undeclared format lets happen: whole parts rewritten by later stages, a working key
  (`_society`) in the world file, the generator's internals in the layers, and load-time generation that costs most of a build.

## Alternatives considered

- **The built world as the day-0 state (`World.s`), already declared by [[D4-100 The world record's shape is declared and versioned|D4-100]].** The generator would write the state directly and
  load would be a plain read. It removes a schema, but the state holds engine detail (containers, hands' ids, processes' records)
  the generator should not make, and hand-made worlds are written as world files. Kept as a later possibility once load is only
  conversion.
- **01_world_format.md as written** (separate files per stage: places.json, society.json, people.json, livelihoods.json,
  ecology.json, legacy ids, a byte-identical compile). Its field tables are the best starting point and are reused; its legacy ids and
  byte-identical compile are dropped ([[DR-1 Substitute, don't layer|DR-1]]), and its separate file formats are replaced by "a layer is the world-file fields its stage
  owns", so there is one schema, not six.
- **A JSON Schema file** instead of a Python module. Possible later as an export for other tools; the module is first because the
  validation reads the engine's tables for allowed values.

## Open questions (for Zach)

1. Schema-first as the rule ([[QV-23 Whether Zach's expectation becomes a rule|QV-23]]).
2. Unknown keys refused at load (recommended), or warned for a release first.
3. A new `ecology` stage after places for the wild history and stocks (recommended), or folded into places.
4. Hand-made worlds: state what the moved generation made, or be built through the stages once (world_as_built.md §8).
5. Ids: keep today's (recommended for now), or 01's stable ids (a separate change, with its own version).

## History

- **9 Dec 2026:** written after Zach asked why the format had no schema, and what had happened to A5. Built on `01_world_format.md`
  (8 Dec), `world_as_built.md` §2.5 and §7, the layers as built (measured), and main's `SEED_STEPS`.

## Sources

- `cybertron2/world_format/__init__.py`, `landgen/layers.py`, `landgen/write.py`; `engine/world.py` (`SEED_STEPS`, main);
  `engine/schema.py`, `spec/core/world_schema.md` ([[D4-100 The world record's shape is declared and versioned|D4-100]]).
- `docs/review/37_growth/02zzzq_pipeline/design/01_world_format.md`; `proposals/world_as_built.md` §2.5, §7, §8.
- The measurement: `docs/review/37_growth/02zzzq_pipeline/world_schema/` (the walk and its output).
- Decisions and records: [[DV-5 The generator is rebuilt now, lean|DV-5]], [[DV-6 All generator code|DV-6]], [[DV-7 The built world is split into one layer file per generator stage|DV-7]], [[DV-13 The society is made in two stages|DV-13]], [[DV-14 After work, a last stage, minds, writes what each person knows of the…|DV-14]], [[D4-100 The world record's shape is declared and versioned|D4-100]], [[DR-1 Substitute, don't layer|DR-1]], [[CA-2 The generator redesign's proposal|CA-2]], [[CR-1 Package cut and gate placement conflict between generator redesign|CR-1]], [[OA-14 Correct the build plan's seed steps|OA-14]], [[OV-19 Propose to 37.4 and arch|OV-19]], [[OV-24 A5 (the engine reads the built world), schema first|OV-24]], [[QV-12 The generator redesign's ten decisions|QV-12]], [[QV-23 Whether Zach's expectation becomes a rule|QV-23]].
