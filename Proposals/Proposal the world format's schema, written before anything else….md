---
id: docs/cybertron2/proposals/world_schema.md
kind: proposal
updated: "2026-12-09"
---
# Proposal: the world format's schema, written before anything else that touches it

*proposal · discussion · `docs/cybertron2/proposals/world_schema.md`*

> the world format's schema written first: the world file the engine reads, declared in one module both sides import with one validation (generator, load, a test over every world), unknown keys refused; the built world's layers as the fields each stage owns (no dumps, no diffs); the 19 seed steps sorted into conversion, defaults, installs and generation, the generation moved to stages (a new ecology stage)


**Status:** discussion, revised 9 Dec after an independent review (nothing built). **Owner:** the c2viz session (the world
format: [[CA-2 The generator redesign's proposal|CA-2]], provisionally agreed by arch on 8 Dec; the generator: [[DV-6 All generator code|DV-6]]). **Thread:** [[WV-8 The lean generator rebuild, built|WV-8]] (step A5, the engine reads the built
world), [[OV-24 A5 (the engine reads the built world), schema first|OV-24]], [[OV-26 Fix the holdings and work stage boundary under the schema|OV-26]]; [[QV-24 The world format schema, revised after review|QV-24]] (the choices in this file). **Rule:** [[DV-17 Schema first|DV-17]] (schema first). The engine's side (the load, the state's
shape, the wild layer) is 37.4's and arch's, named on every merge that touches `engine/` ([[D2-237 Code changes live under a thread|D2-237]]).

**Affects:**
- `cybertron2/world_format/` (the schema, assembled from fragments by feature; the doors; the layers' file form);
- `cybertron2/landgen/` (`statement.py`, `layers.py`, `write.py`, `society.py`: layers written as declared reads and writes);
- `cybertron2/engine/world.py` (`load_spec`: a door; `SEED_STEPS`: generation moved out, later), `engine/run.py` (the start's
  door, the two seeds, the run's record), `engine/journal.py` (the format version recorded);
- `engine/schema.py` and `spec/core/world_schema.md` ([[D4-100 The world record's shape is declared and versioned|D4-100]]: extended where the two halves meet, by 37.4 and arch);
- the 53 world files under `cybertron2/specs/` (cleaned before refusal is switched on);
- `docs/review/37_growth/02zzzq_pipeline/design/01_world_format.md`, `03`, `06` (parts kept, marked where this differs).

## Summary

**Zach, 8 Dec:** "the generator should properly be pulled out from the engine, with just shared schema for the input / output".
**Zach, 9 Dec:** "I thought literally step 1 of building anyhting, anything at all or touching anything at all was a schema for the
world format???" (now [[DV-17 Schema first|DV-17]]).

**What exists:**
- **The state's shape is declared** ([[D4-100 The world record's shape is declared and versioned|D4-100]], `engine/schema.py`, version 17), but not where the generator will meet it: `wild` and
  `waters` are top-level names with no fields, and a parcel's `res` is one name.
- **The world file has no declared schema.** It is defined by the code that reads it. And it is not read only at load:
  `World.__init__` keeps it whole as `w.spec` (`world.py:133`), and about 60 lines read it during the run, at resume, in the
  viewer, in the gate and in the generator's own stages. A three-day bot run over three worlds reads 17 top-level keys that the
  load never reads (`incidents`, `llm`, `weather`, ...), and reading the code finds more that no run touched (`tree`, read at every
  birth, `world.py:857`).
- **The split of world from run settings is built and broken.** `world_format.RUN_SETTINGS` lists 13 keys, and the store's
  `world.yaml` is written without them, so the engine cannot load it (`int(spec["days"])`, `world.py:137`); nothing does today. The
  split also leaks: `cast` decides each person's `model`, which is written into `agents` and hashed into the world's id; `memory`
  changes how each person's lines are kept at day 0.
- **The built world's layers have no schema** (`landgen/layers.py`): land and places are object dumps; holdings to minds are
  diffs by whole top-level part, so `agents` is rewritten three times and a layer says nothing about who decided what.
- **Holdings and work are not two stages in the code** ([[OV-26 Fix the holdings and work stage boundary under the schema|OV-26]]): work plans the holdings again with a different input, deletes the
  first draw through the working key `_society` and replaces the whole world; the checks judge the first draw.
- **Most world files hold keys nothing reads:** 44 of the 53 world files (`tags`, `bounds`, `sim`, `learning`, `prompt`,
  `made_by_maker`, `peoples`).
- **Three earlier designs had parts the first draft of this file dropped** (`01_world_format.md`, `03`, `06`): declared reads as
  well as writes, a reader column beyond the load, one door for loading, named migrations, the ecology stage in parts, how a run
  records its world.

**The proposal, in this order:**
1. **The contract** (§1): the world file's schema, with every top-level key in one of five kinds; one declaration assembled from
   fragments each feature registers; versioned in the file; two seeds; validated at named doors, never in the constructor.
2. **The built world** (§2): the directory, the land's arrays split by stage, and each stage's layer as its declared reads and
   writes, measured per stage; the report output only; holdings and work kept as two stages with the barring loop as one named
   exception.
3. **Load as a read** (§3): the seed steps sorted into six classes; generation that is drawn or costly moves to a generator stage
   (a new ecology stage, people, holdings, work); what is a cheap rule over declared fields stays at load, declared as derived.
4. **The run's side** (§4): what a run records of its world, and what resume and the viewer check.

## The proposal

### 0. Principles

- **Two schemas meet at day-0 fragments.** The world file is the format's ([[CA-2 The generator redesign's proposal|CA-2]]). The state (`World.s`) is the engine's ([[D4-100 The world record's shape is declared and versioned|D4-100]]).
  Where the generator writes content that is the state by shape (the wild layer's day-0 state, a parcel's stocks), the format's
  schema names the engine's declared fragment and its version; it does not copy it (§2.4).
- **Declared reads and writes.** A field exists when the schema lists it, with its kind, type, unit, key type, pack, writer and
  readers. A stage declares what it reads and what it writes; a test checks both (03 §3.3).
- **Refused at doors, not in the constructor.** `World(spec)` stays a constructor, called from about twenty kinds of place and 117
  test sites. The doors (§1.5) validate; resume and the viewer check the version only.
- **By feature.** Each field carries its pack, and the schema is assembled from fragments registered by feature in arch's fixed
  order (build plan 1.4), so the later cut into packages moves them whole.
- **The report is output only.** No stage reads anything it needs from the report; a working output a later stage reads is a
  declared field of a layer.
- **Versioned on change, in the file ([[DV-18 Three versions are always kept and recorded with every built world…|DV-18]]).** A `format:` key in every world file, hand-made ones included (absent means 0);
  additive means an older file still validates; a breaking change moves the version, with a line in the spec. The world format
  is one of three versions recorded with every built world and every run, beside the generator's (its own modules' hash and a
  release number) and the engine's (its own modules' hash only).
- **Substitute, don't layer ([[DR-1 Substitute, don't layer|DR-1]]).** A rule that moves to the generator is deleted from the load, never switched off by a key
  (`lore: false` goes). Old worlds are built again or refused whole; old runs are read at their recorded commit.

### 1. The contract

#### 1.1 Five kinds of key, three parts

Every top-level key is one kind, and the kind decides who reads it, who owns it and how it may change:

| Kind | Examples | Read | Owner | Part |
|---|---|---|---|---|
| seeded content | `nodes`, `roads`, `buildings`, `herds`, `households`, `agents`, `claims`, `things`, `agreements` | at load; made state | the format (written by a stage or stated) | world |
| standing rules | `calendar`, `physics`, `climate`, `lifespan`, `children`, `ages`, `packs`, `packs_off`, `wild.knobs`, `wild.kinds_off`, `shelter_levels`, `tree`, `memory.kept` | at load and all through the run | the format | world |
| the scenario's script | `incidents`, `signs`, `spells`, `weather`, `cold_days`, `script` | by the day, in the run | the experiment | script |
| run settings | `days`, `cast`, `llm`, `memory` (but `kept`), `view`, `bots`, `bot_*`, `household_models`, `seat_models`, `child_model`, `evening`, `memory_at_evening`, `prompt`, `describe` | the run loop, prompts, model calls | the run | settings |
| the record of the making | `generated`, `history`, `lines`, `bounds`, `sim`, `made_by_maker` | the viewer, the people build, the record | the generator | world (as record) |

**Three parts, each key in exactly one** (02 §3.1's rule: a key is the world's if any stage or the load reads it; the run's if only
the run loop, prompts or model calls read it). A hand-made world file may hold all three parts in one file, as today; the schema
says which part each key is in. The built world's `world.yaml` holds the world part only; a run is world + settings + script, put
together at the run's start.

Two leaks are mended at the source:
- **`model` leaves `agents`.** It is resolved from the cast at the run's start (01 §3.8 called it transitional). Then one world
  under two casts has one world id.
- **`memory.kept.words` becomes a world key** (`memory.kept`), because it shapes each person's lines at day 0
  (`society.py:433`, `memory.py:156-160`). The rest of `memory` stays a run setting.

`days` moves to the settings part and `World` takes it from them, so the store's `world.yaml` is loadable with any run's settings.

#### 1.2 Two seeds

One `seed` key does two jobs today (`world.py:136`): it keys the world's draws (the climate, `climate.py:128`; the wild history,
`wild.py:46-83`; sites, legends and plant amounts, `wild.py:528, 725, 1206`; each person's frailty, attack and defence,
`world.py:172-174`) and the run's own draws (`w.rng`). Replicates (`rep<k>`, forks with a salt, `branch.py:116-118`) already share
the world's draws; `--seed` (`run.py:915`) changes both and so makes, in effect, another world from the same file.

- **`world_seed`**, a world key, fixed in the built world: keys the climate, the history, sites, legends, plant amounts and bodies.
  For a generated world it is the generator's seed (`generate.seed`, falling back to the top-level `seed`, `write.py:367`).
- **`run_seed`**, a run setting: keys the run's own draws. `--seed` sets it and nothing else.

So replicates of one built world share its history and its people's bodies, and vary only the run. That is today's behaviour for
proper replicates; what changes is that `--seed` no longer makes a different world. A different world is built.

#### 1.3 What the schema declares

The schema lives in `cybertron2/world_format/schema/`: a core (the parts, the five kinds, the version, `validate`) and one fragment
a feature, registered in arch's feature order. Each fragment declares, for its top-level keys and tables:

| For each | Declares |
|---|---|
| key | kind (§1.1), part, required or optional, pack |
| table | key type (text, integer, boolean: `children: {true: ...}`, a road's `stretches`, `weather` by day; the layers refuse non-text keys today, `layers.py:44-54`), id form |
| field | type, unit, allowed values (by the engine's table: `cover: one of COVERS`), required or optional with its default, pack, writer (`stated` or a stage), readers (`load`, `run`, `gate`, `viewer`, `record`, a stage), derived-by-rule (§3) with the rule named, the decision it comes from |
| reference | which fields name which table's ids, so a dangling reference is refused |

**Units.** Stated stocks are in the file's units and scaled at load (`_unit`, `world.py:97, 1063`). The schema declares the file's
unit for each stock, and the scaling becomes a named migration (06 §3.13), until a format version puts the file in the engine's
units.

**Packs.** A field of a pack switched off is refused (recommended: a world that switches the wild off and states wild fields is
contradicting itself), or ignored by rule; this is [[QV-24 The world format schema, revised after review|QV-24]] (4).

**Imports.** The fragments name the engine's tables for allowed values, through the shared definitions ([[CR-1 Package cut and gate placement conflict between generator redesign|CR-1]], world_as_built.md
§2.5). The dependency today runs the wrong way (`world_format` imports `engine.journal` and `landgen.layers`); the layers' file form
moves into `world_format`, the stage objects stay in `landgen`.

#### 1.4 How it is written: measured, then read

Measurement first, then reading, because the walk alone misses keys:
1. **The load walk** (exists: `02zzzq_pipeline/world_schema/reads.py`): `World(spec)` on dicts that record each key read, by seed
   step. Made exact (keys read by whole-dict copies at the C level are missed today) and kept as a tool.
2. **The run walk** (the reviewer's `runreads.py`, to be rebuilt beside it): the same over bot runs.
3. **The static pass:** every `w.spec`, `spec.get`, `here.setting(...)`, `w.setting(...)`, and the readers outside the engine (the
   gate, capacity, the viewer, the founders' lines, the people build; `fable_review.md` §6), for the paths no bot run takes (a
   birth's `tree`, the model calls' `cast` and `household_models`).
4. **The stage walk:** the same recording over each generator stage, giving each stage's measured reads and writes (§2.2).
5. **Read each step's code** for meaning, unit and default (`engine/world.py` 1047 to 1296).

The walks become tests (§2.2), not one-off measurements.

#### 1.5 Where it is validated: the doors

| Door | Validates | On a fault |
|---|---|---|
| `load_spec` (`world.py:118-128`), after the `base:` merge | the file against the schema, by its form | refused by name; covers the run, capacity, `fuel_budget`, the viewer on a world file, the world-making scripts |
| the run's start (`run.py`, where `start_gate` sits) | again, after the run's own edits (`run.py:915-928`: the seed, `days`, `bots`, the models), which become declared settings it may set | refused by name |
| the generator's end (`finish`), `world_format.write`, `landgen.write.write` | the whole built world; the writers validate what they are given, since scripts patch the dict after generating (`specs/make_*.py`) | the build or write fails, naming the field and the stage that wrote it |
| the statement's top level (`statement.py`) | the stated keys and the settings, against the same schema (today only `generate:` is checked, so `calender:` passes into the world) | refused by name |
| the test | every world file in `cybertron2/specs/` (53, subfolders included), every built world in the tests | fails, naming file and path |
| resume, continue, replay, the viewer on runs, tools | the version only; a journal from before the schema is "version absent", a named case | a different version is named; read by its own version or refused whole, never key by key |

Worlds built from dicts in tests, and the generator's half-built worlds, pass no door. They are not world files.

#### 1.6 The clean-up before refusal

The order is: the schema; the test over every world, listing faults; the files cleaned; then refusal on. 44 of the 53 world files
hold keys nothing reads; each is cut or given a reader. `calibration/expectations.yaml` is not a world and leaves the world test.
No warning release is needed with this order.

#### 1.7 Migrations

Named, each with its version: the renames applied on every load (`renamed`, `world.py:106-115`, which also changes the caller's
dict in place, so `run.json` records the renamed spec) and the stocks' unit scaling (§1.3). A migration is a function from one
version to the next, run at `load_spec`; nothing else changes a file's keys.

### 2. The built world

#### 2.1 The directory

```
<store>/<world id>/
    manifest.json       format, world id, hashes of every file, the code that made it, layers a script changed, the attempt
    statement.yaml      the statement as given
    world.yaml          the world part (§1.1), with format and world_seed; loadable with any run's settings
    land/grid.json      the grid and each array's dtype, unit and code table               (01 §3.5)
    land/cells.npz      the land stage's arrays; never rewritten by a later stage
    places/cells.npz    the arrays places changes (cover, eco, band; layers.py:150-163)   (01 §3.1)
    stages/<stage>.json each stage's layer (§2.2)
    report.json, creation.jsonl, picture.png
```

`world_format.FORMAT` (3 today) versions the directory and the layers and is hashed into the world id; the file the engine reads
has no version today. Under [[DV-18 Three versions are always kept and recorded with every built world…|DV-18]] the world format is one number for what the engine reads, in the world itself; if the target
shape of [[QV-25 Whether the world format's schema declares today's file as the engine…|QV-25]] is taken (the sections are the world), the directory's number and the file's number are the same number.

#### 2.2 A stage's layer: declared reads and writes

Each stage declares the paths it reads (from the statement and the layers before it) and the paths it writes; its layer holds its
writes, as world-file fields keyed by id, plus declared working outputs, each with a named later reader. Three tests (03 §3.3):
what a stage read is within what it declared (the stage walk, §1.4); every read has an earlier writer and every write a later
reader or a declared reader outside the generator; a layer holds exactly its declared writes. And the union of the layers'
world-file fields is `world.yaml`.

The table is measured per stage by the walk, not written from memory. Its expected shape, from the code:

| Stage | Reads | Writes to the world | Working outputs |
|---|---|---|---|
| land | statement | (none) | `land/`; the anchors; the resolved settings |
| places | land | `nodes`, each parcel's place fields, `roads`, `wild.land`; `places/cells.npz` | each place's site cell, kind, targets; the households planned with surnames |
| ecology (new, §3.3) | land, places, the world's rules, `world_seed` | the day-0 wild state, plant kinds, sites, legends, water bodies' types and fish (§2.4) | the static stocks and capacities holdings reads |
| holdings | places, ecology; and `bars` when re-run by work (§2.3) | `buildings` (houses sized by planned mouths, `society.py:294-306`), `herds`, `claims`, each parcel's holder and crops, `households`, `lines`; hens in each store | the livings drawn |
| people | holdings (houses, `lines`), the world's rules | `agents`' person fields, frailty, attack, defence (drawn from `world_seed`), `tree`, `history` | |
| work | holdings, people, ecology | `agents`' work fields (`knows`, `aware_of`, `trade`, `band`, `livelihoods`, `specialism`, ...), `buildings.*.keeper`, `skills`; and the holdings layer whole, when the gate bars a living (§2.3) | the fill per household, as declared fields |
| minds | work's declared fields (not its report) | `agents.*.kept` lines (lore and customs, [[DV-15 The minds stage reads its own words in the statement, under…|DV-15]]), each person's known places | the run gate's verdict |

`lore` and `customs` as top-level keys are stated-only (refused in a statement with `generate:`, `statement.py:99`); for a
generated world they are in each person's kept lines, and the load adds none because its rule for generated worlds is deleted,
not because `lore: false` says so.

**Minds reads the work stage's report today** (`st.report["living"]["fill"]`, `write.py:650`), and the report passes through
`json.dumps(default=str)` (`layers.py:199-201`). Under "the report is output only" it reads the declared fields instead: most are
already in the world (`agents.*.band`, `livelihoods`, `specialism`, `buildings.*.keeper`, `skills.households`). The report is still
written per stage, for people and the viewer.

#### 2.3 Holdings and work: two stages, one named exception

Kept as [[DV-13 The society is made in two stages|DV-13]] decided: holdings, people, work, minds. The barring loop is written down as an exception, not hidden in a rewrite:

- **Ecology runs before holdings** (§3.3), so the methods each household knows by its land (`known`) come from the ecology layer
  before the first draw, and `by_land`'s engine load goes. Holdings' draw and the work stage's round 0 are then the same draw.
- **Holdings declares an input `bars`**, empty when it runs as a stage. `plan` already takes `barred` (`society.py:201, 493`).
- **Work re-runs holdings with the bars** when the gate refuses a living, and replaces the holdings layer whole with the kept
  round's. The kept round is the one with the fewest refusals, not the last (`society.py:505-510`); a build started at minds
  reads that layer.
- **`check_world` runs on the kept draw**, not only after round 0 (`write.py:299-301`); the report's targets describe the kept
  draw.
- **`_society` goes.** It is the list of what to delete before a redraw (`society.py:333, 346-360`); a whole-layer replace needs none.
- **The people stage writes no buildings** in the generated path (`make_people` copies back only `agents`, `tree`, `history`,
  `generated`, `write.py:616-618`). `generate.py:325-332`'s house sizing applies only to the hand `lines` form, and is retired: one
  sizing rule, holdings'.

The later step, named and not proposed here: the gate's refusals as constraints inside the draw, so holdings is final when written
and the exception goes (05's design). That changes [[DV-13 The society is made in two stages|DV-13]] and is Zach's.

#### 2.4 Where the built world is the state

Once ecology runs in the generator, part of the built world is day-0 state by shape (`wild.state`, a parcel's `res` stocks in
engine units, a water body's stock). Those are declared once, by the engine's schema ([[D4-100 The world record's shape is declared and versioned|D4-100]]), extended by 37.4 and arch to give
`wild`, `waters` and `res` their fields; the format's schema names the fragment and its version. The ecology stage writes them by
calling the engine's own functions ([[DV-16 The generator may simulate an economy|DV-16]], [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]]), never a copy. The state must also stop aliasing the file (`wild.land` is put into
the state by reference, `wild.py:88-89`; a weir's `sections`, `world.py:201`).

### 3. Load as a read (A5)

#### 3.1 Six classes

| Class | Meaning | Where it goes |
|---|---|---|
| conversion | the file's records into the state's | stays in the load |
| default | a value the file may omit | stays; the default declared in the schema |
| derived by rule | a cheap, deterministic function of declared fields | stays in the load, declared as derived, with the rule named and callable by the generator and the capacity model ([[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]]) |
| install | the engine's own processes and rules | stays |
| migration | renames, unit scaling | named, versioned, at `load_spec` (§1.7) |
| generation | drawn, costly, or a choice to read and check before a run | moves to a generator stage; deleted from the load ([[DR-1 Substitute, don't layer|DR-1]]) |

#### 3.2 What stays and what moves

From `engine/world.py`'s `SEED_STEPS` (arch's wave 1.3) and `engine/wild.py:86-130`, with the line each claim rests on in
`fable_review.md` §1.7 and the reviewer's answers of 9 Dec:

| Content now made at load | Class | Goes to |
|---|---|---|
| woods' stocks (`forests.py:19-44`) | derived | stays: a rule of cover, size, kind and the year's length; a world's `physics` reaches it |
| default grass (`world.py:1068-1073`) | derived | stays |
| rooms, size, free floor (`world.py:190-192, 1124`; `buildings.py:363-377`) | derived | stays |
| willow (`wild/willow.py:36-49`) | derived | stays |
| shallows (`wild/water.py:86-102`) | derived, once the body's water type is a declared field | stays, once ecology writes each water body's type; today the rule builds the wild model at load and `_big_stretch` swallows every exception |
| frailty, attack, defence (`world.py:172-174`) | generation (drawn) | people, from `world_seed` |
| the wild history and starting populations (3.8 of 3.85 s of Eelmouth's load) | generation | ecology |
| plant kinds on parcels, sites (a dam's edits to grass and fish declared), legends | generation | ecology |
| a water body's fish | generation | ecology |
| six hens in every house's store | generation | holdings |
| the knowledge the load invents: dibbling, the mason's walling, the methods by the land, `hunt` copied to `hunt the wild`, the customs to those they fit, family lore, places known by distance | generation | work and minds (they already write it for generated worlds, by building an engine world to see what the load would add, `society.py:392, 401-444`; that load and the load's own rule both go) |
| renames, stocks' units | migration | §1.7 |

The generator's engine loads go with this: `by_land`, `known_at_load` and `customs_and_lore` each build a whole `World`, ten-year
history included; with ecology a layer and the load's knowledge rules moved, the work and minds stages read layers instead.

#### 3.3 The ecology stage

[[DA-11 World generation is a pipeline of stages|DA-11]] already names it; this proposal places it. [[DA-11 World generation is a pipeline of stages|DA-11]]'s list puts ecology before settlement (places). The code needs it after:
the wild land summary is built from the nodes (`write.py:575`), and the history reads no holdings (settled areas only), as the
critic's review and its reply argued (08 §2.4, 09 item 5). So: land, places, ecology, holdings, people, work, minds. That differs
from [[DA-11 World generation is a pipeline of stages|DA-11]]'s order and is put to Zach ([[QV-24 The world format schema, revised after review|QV-24]]).

It is built in parts, each owning its section (06 §3.2): stated stocks, water bodies, populations and history, plants, sites,
legends. Its reads (`engine/wild.py:41-42, 96, 1205`): land, places, the packs, `wild.knobs`, `kinds_off`, `runs_off`,
`history_years`, `legend_scale`, the calendar, the climate, `world_seed`, and the roads where nodes have no positions
(`climate.py:75-`). It runs the engine's wild model, which today needs a `World` (`model(w)`, `weather(w, ...)`, `w.rng`): making it
callable on the layers is the engine's side of the move (37.4, arch: [[OA-14 Correct the build plan's seed steps|OA-14]]).

#### 3.4 Hand-made worlds

53 hand files and 65 test files build worlds without the generator, and a test cannot wait for a ten-year history. Recommended:
hand world files are built through the stages from places onward once, and their built form is what runs; a test's small dict
world with the wild pack off needs no ecology. The alternative (hand files state the moved content) puts numbers a rule would
give into every file. [[QV-24 The world format schema, revised after review|QV-24]] (5).

### 4. The run's side

A run writes the spec whole into `run.json` and the journal's meta (`run.py:969`, `journal.py:189`); resume rebuilds from it; the
export carries the land only (`exchange.py:153`); nothing is compared on resume.

- The run records ([[DV-18 Three versions are always kept and recorded with every built world…|DV-18]]): the world's id, the world format's version, the generator's hash and release, the engine's hash,
  `world_seed`, `run_seed`, and the three parts as given (01 §3.12, 06 §3.14). Today the engine's `code_sha` covers all of
  `cybertron2/`, the generator's hash includes `wild/`, and resume only prints a line when the code differs: each is split and
  compared.
- Resume and the viewer check the versions and the world id, and read an old run by its own version or refuse it whole (§1.5).
- A run started from the store's built world records which built world it is; a world file edited after the generator is marked
  in the manifest, as today (`world_format/__init__.py:179-183`).

### 5. Order of work and acceptance (each written before the step)

| Step | What | Accepted when |
|---|---|---|
| S0 | Zach's decisions: [[QV-24 The world format schema, revised after review|QV-24]] (the parts, the seeds, the stage order, packs, hand worlds) | answered, or defaults stated and taken |
| S1 | The walks (load, run, stage) exact and kept; the static pass | run on all 53 world files, three bot runs and two generated worlds; output committed; every key placed in a kind and a part |
| S2 | The schema core and fragments; the test over every world, listing faults | every file and built world validates, or each fault is listed |
| S2b | The clean-up (§1.6), `model` out of `agents`, `memory.kept`, the two seeds | the test passes on every world |
| S3 | The doors (§1.5), the migrations (§1.7), the run's record (§4) | an unknown key or dangling reference is refused at each door, by name; resume of a run from another version is named |
| S4 | The layers as declared reads and writes; `places/cells.npz`; the report output only; holdings and work as §2.3 | the three tests of §2.2 pass; layers read back give the same world ([[DV-7 The built world is split into one layer file per generator stage|DV-7]]'s test, kept) |
| S5 | The moves of §3.2, one at a time, with arch and 37.4 | each: the field declared first, written by its stage, the load's rule deleted, the behaviour worlds checked as arch's wave rules ask |

S1 to S3 are format work and need nothing from the engine's owners but review. S5 is shared.

## Why

- Zach asked for it as the first thing, and made it a rule ([[DV-17 Schema first|DV-17]]).
- Two sessions changed the same boundary in two directions in one day (the generator's layers and arch's seed steps), with no
  document to check against.
- What an undeclared format allows is already in the code: whole parts rewritten by later stages; a stage reading another's
  report; generation duplicated in the generator and silenced at load by a key; a store file the engine cannot load; a world id
  that changes with the cast; most of a build's time spent rebuilding the engine's world to learn what the load would add.

## Alternatives considered

- **The built world as the day-0 state (`World.s`).** Removes a schema, but the state holds engine detail (containers, hands,
  processes' records) the generator should not make, and people write world files by hand. Taken in part: where the built world is
  state by shape, the engine's declaration is used (§2.4).
- **Validation inside `World.__init__`** (this file's first draft). Stops the viewer on old runs, resume across a version, the
  generator's half-built worlds and 117 test sites. Rejected for the doors.
- **One flat schema module owned by the format** (the first draft). The overhaul moves to features contributing their own rows;
  a flat list of about 900 paths would have to be cut up again. Rejected for fragments by feature.
- **One `society` stage** for holdings and work (the review's first recommendation). True to the code, but drops [[DV-13 The society is made in two stages|DV-13]]'s two
  stages. With ecology first, the redraw's only cause is the gate's bars, which §2.3 names as one exception; the reviewer withdrew
  it on that ground.
- **Holdings after people.** Keeps the redraw (the bars still send work back) and needs houses split from holdings. Rejected.
- **Moving every load-time content into the file as numbers,** the derived stocks included. A world's `physics` would stop
  reaching them, the capacity model and the engine could disagree, and every hand world would state numbers a rule gives.
  Rejected for the derived class.
- **`01_world_format.md` as written** (a file format per stage, legacy ids, a byte-identical compile). Its field tables, grid file,
  `places.npz`, manifest and run record are reused; the legacy ids and byte-identity are dropped ([[DR-1 Substitute, don't layer|DR-1]]).
- **A JSON Schema file.** Possible later as an export; the module is first because allowed values come from the engine's tables.

## Open questions (for Zach: [[QV-24 The world format schema, revised after review|QV-24]])

1. The three parts (world, run settings, scenario script), each key in one; `model` out of `agents`; `days` a run setting.
2. Two seeds: the built world fixes the world's draws (history, bodies, climate); `--seed` varies only the run.
3. The stage order land, places, ecology, holdings, people, work, minds: ecology after places, not before as [[DA-11 World generation is a pipeline of stages|DA-11]] lists it.
4. A pack's field in a world with that pack off: refused (recommended) or ignored.
5. Hand-made worlds built through the stages once (recommended), or stating the moved content.
6. Ids kept as today for now (recommended), or 01's stable ids as a separate change.

## History

- **9 Dec 2026:** written after Zach asked why the format had no schema and what had happened to A5. Built on `01_world_format.md`,
  `world_as_built.md` §2.5, §7 and §8, the layers as built (measured) and main's `SEED_STEPS`.
- **9 Dec 2026, revised after an independent review** (`02zzzq_pipeline/world_schema/fable_review.md`, asked for by Zach), its
  main claims checked against the code, and four points argued back and settled:
  - the world file is read through the run, not only at load: five kinds of key and three parts, in place of one reader column;
  - the run-settings split already existed and the store's `world.yaml` is unloadable: `days` to the settings, `model` out of
    `agents`, `memory.kept` a world key;
  - validation moved from `World.__init__` to named doors, the engine's at `load_spec` (the reviewer's answer: every file path
    passes it) and again at the run's start after its edits; resume and the viewer check the version only;
  - the clean-up of 44 of 53 files put before refusal (the first draft counted 26 files, the top folder only);
  - the schema assembled from fragments by feature, each field with its pack, key type and readers;
  - two seeds: the review raised the replicate question; argued back that fixing the world's draws in the built world is the right
    default; the reviewer agreed and found the single key's double job, hence `world_seed` and `run_seed`;
  - the ownership table replaced by declared reads and writes measured per stage, with three tests; the report output only;
  - holdings and work: the review recommended one `society` stage; argued back for [[DV-13 The society is made in two stages|DV-13]]'s two with ecology first and the barring
    loop as one exception (work re-runs holdings with `bars` and replaces its layer whole); the reviewer withdrew its choice and
    named four conditions (§2.3). Its claim that the people stage writes buildings in the generated path was withdrawn on reading
    `write.py:616-618`;
  - six classes of load content in place of four; what is derived by rule stays at load; frailty moves (drawn), the review having
    first placed it as derived; shallows stays derived only once water bodies' types are declared;
  - the ecology stage placed after places, citing [[DA-11 World generation is a pipeline of stages|DA-11]] and the order it lists;
  - `places/cells.npz` for the arrays places changes; the run's record of its world (§4); migrations named;
  - minds' lore and customs as kept lines ([[DV-15 The minds stage reads its own words in the statement, under…|DV-15]]), not top-level keys; `lore: false` deleted, not kept as a switch;
  - errors of fact fixed: `_society` is never in the finished world file; `wild.land.version`, `ring_km`, `block_km` and `tree` are
    read; the work stage's fields are read by the gate, the founders' lines and the fill.

- **9 Dec 2026:** [[DV-18 Three versions are always kept and recorded with every built world…|DV-18]] (Zach: "Yes definitely"): the world format, the generator and the engine are three versions always kept
  and recorded with every built world and run (world_as_built.md §2.4, proposed 8 Dec and dropped from the lean build without a
  decision). Written into §0, §2.1 and §4.

## Sources

- Code: `cybertron2/world_format/__init__.py`; `landgen/statement.py`, `layers.py`, `write.py`, `society.py`; `engine/world.py`
  (`load_spec`, `World.__init__`, `SEED_STEPS`), `engine/run.py`, `engine/wild.py`, `engine/climate.py`, `engine/branch.py`,
  `engine/journal.py`, `engine/generate.py`; `engine/schema.py`, `spec/core/world_schema.md` ([[D4-100 The world record's shape is declared and versioned|D4-100]]).
- Designs: `docs/review/37_growth/02zzzq_pipeline/design/01_world_format.md`, `02_statement.md` §3.1, `03` §3.3 and §3.5, `05`, `06`
  §2.1, §3.2, §3.8, §3.12 to §3.14, `08` §2.4, `09` item 5; `proposals/world_as_built.md` §2.5, §7, §8;
  `proposals/architecture_overhaul.md` §3, `overhaul_build_plan.md` 1.4.
- The measurement and the review: `docs/review/37_growth/02zzzq_pipeline/world_schema/` (the walks, their output, `fable_review.md`).
- Decisions and records: [[DV-5 The generator is rebuilt now, lean|DV-5]], [[DV-6 All generator code|DV-6]], [[DV-7 The built world is split into one layer file per generator stage|DV-7]], [[DV-13 The society is made in two stages|DV-13]], [[DV-14 After work, a last stage, minds, writes what each person knows of the…|DV-14]], [[DV-15 The minds stage reads its own words in the statement, under…|DV-15]], [[DV-16 The generator may simulate an economy|DV-16]], [[DV-17 Schema first|DV-17]], [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]], [[DA-11 World generation is a pipeline of stages|DA-11]], [[D4-100 The world record's shape is declared and versioned|D4-100]], [[DR-1 Substitute, don't layer|DR-1]], [[CA-2 The generator redesign's proposal|CA-2]], [[CR-1 Package cut and gate placement conflict between generator redesign|CR-1]], [[OA-14 Correct the build plan's seed steps|OA-14]], [[OV-19 Propose to 37.4 and arch|OV-19]],
  [[OV-24 A5 (the engine reads the built world), schema first|OV-24]], [[OV-26 Fix the holdings and work stage boundary under the schema|OV-26]], [[QV-24 The world format schema, revised after review|QV-24]].
