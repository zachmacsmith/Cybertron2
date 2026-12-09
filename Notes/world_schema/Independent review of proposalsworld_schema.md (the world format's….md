---
id: docs/review/37_growth/02zzzq_pipeline/world_schema/fable_review.md
kind: note
updated: "2026-12-09"
---
# Independent review of `proposals/world_schema.md` (the world format's schema)

*note · `docs/review/37_growth/02zzzq_pipeline/world_schema/fable_review.md`*


9 Dec 2026. A review asked for by Zach, done by a separate agent from the code and the documents on
`claude/eloquent-cori-2382wu` (main as of 9 Dec merged in). Nothing was edited or committed; this file is the only thing written.
Every claim is marked **read** (I read the lines), **ran** (I ran it) or **inferred**. What I did not check is at the end.

## Verdict in short

The proposal's direction is right and should go ahead: a declared, versioned schema for the engine's input, one validation with
several callers, the layers written as declared fields, and the load's generation named and moved. Its measurement of the load is
real and useful.

It was not designed from looking at everything, and the gaps are not cosmetic. Four of them change the design:

1. **The world file is not only read at load.** The engine keeps the whole file as `w.spec` and reads it all through a run, at
   resume, in the viewer and in the generator's own stages. The proposal's "load converts one into the other" is not true of the
   code, and its schema has no place for the difference.
2. **The split of world from run settings already exists in code and the proposal does not mention it.** The built world's
   `world.yaml` leaves out `days` and eleven other keys, so it is not "complete; the only thing the engine reads": the engine
   cannot load it.
3. **`World(spec)` has about twenty kinds of caller, not one.** Refusing unknown keys inside `World.__init__` would hit resume,
   the viewer on old runs, the generator's own mid-build worlds and 117 test call sites. The validation belongs at named doors,
   not in the constructor.
4. **Ownership by field does not fit two things that are decided or built:** the work stage re-plans the holdings by design
   ([[DV-13 The society is made in two stages|DV-13]]), and the places stage rewrites the land's arrays. The earlier designs (03 and 06) had answers the proposal dropped:
   declared reads as well as writes, the engine's own declared reads, and generation declared by each pack.

Sections 1 to 4 below give the evidence. Section 5 answers the four core choices. Section 6 is the survey table.

## 1. What the proposal misses

### 1.1 The world file is read during the run, and held for the whole run (the largest gap)

`World.__init__` stores the file whole (`engine/world.py:133`, `self.spec = renamed(spec)`), and 60 lines outside the load read
it through `w.spec` (**read**: grep over `cybertron2/`, listed in §6). The proposal gives this one sentence (§1.2, "caught by the
same walk over a one-day bot run") and did not run it.

**I ran it** (`runreads.py` in my scratch folder: the author's walk extended over `run.run(..., bots=True, days=3)` on
`nutrition/eelmouth.yaml`, `combe.yaml` and `barleyfield_a.yaml`):

- 438 key paths read in all; 54 of them only during the run.
- 27 top-level keys read at load; **17 more read only during the run:** `ages`, `bot_livelihood`, `bot_reap`, `bot_travel`,
  `capital_factor`, `children`, `craft_lines`, `evening`, `incidents`, `llm`, `memory_at_evening`, `script`, `seat_models`,
  `signs`, `spells`, `view`, `weather`.
- **A three-day bot run still misses keys that reading the code finds:** `tree` (read at every birth to name the child after a
  forebear, `world.py:857`), `household_models` (`world.py:697`, `life.py:174`), `child_model` (`life.py:176`), `cast`
  (`life.py:169`), `bots` (`life.py:148, 182`; set by the run itself at `run.py:920`), `gate` and `gates`
  (`landgen/gate_check.py:197`, `landgen/gates.py:266`, read by the start gate before the world exists), `generated`
  (`run.py:878`, `c2viz/ground.py:32`). So the walk alone cannot be the method: it needs the static pass beside it (every
  `w.spec`, `here.setting(...)`, `w.setting(...)` and every reader in §6), and a model-backed path the bots never take.

Two of the proposal's findings are wrong because of this:

- **`wild.land.version`, `ring_km`, `block_km` are listed as written and never read (§1.4). They are read during the run**
  (**ran**: all three appear as run-only reads on Eelmouth). The cause is worth knowing: `engine/wild.py:88-89` puts the file's
  own `wild.land` dict into the state (`w.s["wild"] = {"land": land}`), so the state aliases the file. The same happens for a
  weir's `sections` (`world.py:201`, a shallow copy). "Two schemas, one boundary" is not true while the state holds the file's
  objects.
- **`tree[]` is listed with the unread genealogy.** It is read (`world.py:857`).

And the fields the work stage writes that "no seed step reads" (`buildings.*.keeper`, `agents.*.band`, `livelihoods`,
`specialism`, `skills.households`) have readers the proposal does not name: the gate (`gate_check.py:65, 129, 144`;
`gates.py:181`), the founders' lines (`engine/founders.py:84, 309, 720`) and the fill itself, which reads `band` and
`skills.households.*.livelihoods` back as an author's pins (`engine/livelihoods.py:277, 306, 313`). They are inputs as well as
outputs.

**What this means for the schema.** A top-level key is one of five kinds, and the schema should say which, because each has a
different reader, a different owner and a different rule for change:

| Kind | Examples | Read | Whose |
|---|---|---|---|
| seeded content | `nodes`, `roads`, `buildings`, `herds`, `agents`, `claims`, `things`, `agreements` | at load, made state, not read again (apart from the aliases above, which are faults) | the format's |
| standing rules of the world | `calendar`, `physics`, `climate`, `lifespan`, `children`, `ages`, `packs`, `packs_off`, `wild.knobs`, `wild.kinds_off`, `runs_set_nights`, `shelter_levels`, `tree` | at load and all through the run, from `w.spec` | the format's, but live: a change mid-run changes the run |
| the scenario's script | `incidents`, `signs`, `spells`, `weather`, `cold_days`, `script` | by the day, in the run | the experiment's |
| run settings | `days`, `cast`, `llm`, `memory`, `view`, `bots`, `bot_*`, `household_models`, `seat_models`, `child_model`, `evening`, `memory_at_evening` | the run loop, prompts, model calls | the run's (`world_format.RUN_SETTINGS`) |
| the record of the making | `generated`, `history`, `bounds`, `sim`, `lines`, `made_by_maker` | the viewer, `keep_land`, people build | the generator's |

The proposal's `TOP` table has "the seed step that reads it" as its only reader column. That column is empty for three of these
five kinds.

### 1.2 The split of world from run settings is already built, and contradicts §2.1

`cybertron2/world_format/__init__.py:41-42` declares `RUN_SETTINGS` (`days, cast, view, llm, memory, prompt, household_models,
bots, bot_livelihood, bot_travel, bot_reap, script, describe`), and `write` saves `world.yaml` as `world_part(world)`, the world
without them (`:172`). `landgen/statement.py:9-11` says why: one world run for 12 days or 40, or under another cast, is one
world. (**read**)

The proposal's §2.1 says of `world.yaml`: "the world file (§1), complete; the only thing the engine reads". It is neither:

- **The engine cannot load it:** `World.__init__` does `int(spec["days"])` (`world.py:137`), and `days` is not in the file.
  (**read**, not run.) Nothing loads the store's `world.yaml` today: a run takes the world file written beside it
  (`landgen/write.py:892-907`), and `keep_land` only copies the land and manifest from the store (`run.py:881-887`).
- **The author's measurement was not of that file.** `gen_one.py` writes `{statement keys, **world}` itself and never calls
  `world_format.write`, so §1.4's numbers are for a file shape the store does not hold.
- **The split leaks both ways.** `memory` is a run setting, but the load reads it (it is in the author's own `reads_hand.json`),
  and `memory.kept.words` changes how every seeded line is stored at day 0 (`landgen/society.py:433`, `engine/memory.py:156-160`).
  `cast` is a run setting, but the people stage reads it and writes each person's `model` into `agents`
  (`engine/generate.py:266-289`, reached through `write._merged_for_people`, `write.py:770-774`), and `agents` is hashed into
  the world's id (`world_format/__init__.py:117-125`). So the same world under another cast is not one world today, whatever
  the docstring says.

`design/02_statement.md` §3.1 had the rule for this (statement, settings, run: three files; "a key belongs in the statement if
any stage reads it, in the settings if only the run loop, prompts or model calls read it"), and 01 §3.8 named `model` "a
transitional field". The proposal read neither part. The schema cannot be written before this is settled, because it decides
which keys the world file's schema holds at all. My recommendation: three declared parts in the one module (world, run
settings, scenario script), each key in exactly one, with a test; `model` leaves `agents` and is resolved from the cast at the
run's start; `memory.kept.words` either becomes a world key or stops shaping day 0.

### 1.3 `World(spec)` is called from many places, so "refused at `World.__init__`" is the wrong door

§1.3 puts the engine's validation in `World.__init__`, before the first seed step. Callers of `World(...)` (**read**, grep; §6
has the lines):

- a run's start (`run.py:957`);
- **resume, continue and replay**, which take the spec from the journal's meta, build a whole world and replace its state
  (`run.py:934, 957-960`);
- **the viewer**, for every step of every run it shows, old runs from the dataset included (`c2viz/touch.py:45-48`,
  `c2viz/source.py:31`);
- **the generator's own stages, on worlds that are not finished:** three times in the society stages
  (`landgen/society.py:392, 408, 431`), in the checks with `agents: {}` (`landgen/write.py:808`), the predators' check
  (`write.py:709`), the gates (`gates.py:50`, `gate_check.py:171`) and the economy check (`economy.py:58`);
- the capacity model (`capacity/model.py:64`), `fuel_budget.py:109, 117`, four world-making scripts, three tools
  (`tools/checkpoint_property.py:76`, `act_tour.py:56`, `arch_checks.py:344`);
- **117 call sites in 65 test files** (**ran**: grep count), most with a small dict written in the test.

A refusal inside the constructor would stop the viewer on any old run whose spec holds a key since removed, stop a resume across
a schema change, and need the generator's half-built worlds to pass a schema for finished ones. [[DR-1 Substitute, don't layer|DR-1]] says old runs reproduce at
their commit, but the viewer reads old runs on `HEAD` every day, and that is not a replay.

**Recommendation:** validate at named doors, and keep the constructor a constructor.

| Door | Validates | On a fault |
|---|---|---|
| the generator's end (`finish`) | the whole world against the schema | the build fails |
| a run's start (`run.py`, where `start_gate` already sits, `:929`) | the world file, the run settings and the script | refused by name |
| the test over the repository's worlds | every file, by its form | fails |
| a statement's top level (see §1.4) | the same schema's stated keys | refused by name |
| resume, continue, replay, the viewer, tools | the **version** only | a different version is named; the run is read by its own version or refused whole, never key by key |

06 §3.8 had this as "one door for a world file" (`engine/load.py: open_world`), with `World(spec)` kept as a name for the 128
call sites it counted. The proposal dropped the door and kept only the refusal.

### 1.4 The statement's top level is world-file keys, and nothing validates them

`assemble` starts the world as every key of the statement except `generate` (`landgen/write.py:568`). `statement.check`
validates only the `generate:` block (`landgen/statement.py:45-55`) plus one rule that `customs` and `lore` may not sit beside it
(`:99`). So a statement with `calender:` at its top level passes [[DV-5 The generator is rebuilt now, lean|DV-5]]'s validation and writes an unknown key into the world.
(**read**) [[DV-5 The generator is rebuilt now, lean|DV-5]] says "the statement is validated and unknown keys refused"; for the top level that is not built.

The proposal names three callers of the validation. This is a fourth, and the cheapest to add: `statement.validate` checks the
top level against the world-file schema's stated keys and the run settings.

### 1.5 Dead keys: what "unknown keys refused" meets on day one

**Ran:** a census of the 53 world files under `cybertron2/specs/` (the proposal counts 26, the top directory only; 27 more are
in `nutrition/`, `water/`, `peoples/`, `ladder/` and other subfolders, and those hold most of the generated worlds).

- 44 of the 53 hold at least one top-level key that I could find no reader for: `tags` (26 files), `bounds` and `sim` (20 each),
  `learning` (4), `prompt` (4; it is in `RUN_SETTINGS` and I found no reader), `made_by_maker` (2), `peoples` (2).
  (**Inferred** dead: grep for the quoted key over `cybertron2/`, `c2viz/`, `tools/` found no read of them as a world's key.)
- `calibration/expectations.yaml` is not a world at all.

So S2's acceptance ("every world file validates, or its problems are listed and each answered") is mostly a clean-up of 44
files, and the journals of every past run hold these keys too. That is fine under [[DR-1 Substitute, don't layer|DR-1]], and it is the right thing to do, but
it should be said, sized, and done before S3 switches the refusal on.

### 1.6 Field ownership does not fit the work stage, and [[DV-13 The society is made in two stages|DV-13]] decided why

§2.2 says "two stages owning one field is a schema error" and §2.3 treats `work` rewriting `buildings`, `herds` and `nodes` as
an accident to settle ("either holdings decides keepers, or keepers become a work-owned field"). It is not about keepers.
`society.make` (`landgen/society.py:484-511`, **read**) runs up to `ROUNDS` rounds of plan the livings, **write the holdings
again**, fill, gate; a household the gate refuses has its living barred and the round is redone; the round with the fewest
refusals is kept. `make_work` then replaces the whole world with it (`write.py:632-633`). [[DV-13 The society is made in two stages|DV-13]] decided exactly this: "then the
run gate, whose refusal of a living goes back to holdings".

So after `work`, the holdings layer on disk is not what the world holds, by decision. S4's test "the union of layers equals
`world.yaml`" cannot pass with holdings and work as two owners of disjoint fields.

**The two stages are not separate in the code at all** (a second reviewer's finding, passed on by the coordinator; I checked
each line, **read**):

- `make_holdings` (`write.py:528-548`) calls `society.plan(...)` with no `known` and writes buildings, herds, holders, crops
  and the working key `_society` (`society.write`, `society.py:331-343`).
- `make_work` calls `society.make`, which plans **again with a different input**, `known = by_land(world, settings)`
  (`society.py:491, 493`): the methods each household knows by its land, read from an engine `World` built once the people
  exist (`society.py:386-398`). `known` feeds what a living needs (`society.py:119-124, 145, 180`), so round 0 of the redraw
  can already differ from the holdings stage's draw, before any gate refusal.
- Each round, `society.write` first calls `clear` (`society.py:346-360`), which uses `_society` to remove every building,
  herd, holder and crop the earlier write put there, then writes the new draw. `_society` exists in the holdings layer for
  this purpose only: it is the list of what to delete.
- `world.clear(); world.update(filled)` (`write.py:632-633`) then replaces the world.
- **The people stage is a third writer of `buildings`:** it raises each house's beds and size to its mouths and scales its
  stock (`engine/generate.py:325-332`), and the redraw then discards that too.
- **The checks are on the wrong draw.** `check_world` runs after holdings (`write.py:299-301, 587-603`) and its failures
  refuse the world there (`failed`), on a draw the finished world may not hold. Nothing runs those checks again after work.
  The report's `targets` and the "holdings made" event describe the first draw as well.

So the ownership table's row "holdings: buildings, herds, claims, each parcel's holder and its crop state" cannot be true of
the code as it stands, and no assignment of keepers fixes it.

**What the stage boundary should be.** Three choices:

| Choice | What it means | For | Against |
|---|---|---|---|
| **A. One stage, `society`, until the gate's barring loop is redesigned** | the draw of livings, the holdings, the fill and the gate rounds are one stage with one layer (the kept round); the rounds, the bars and each round's draw go in the report; `_society` is no longer written anywhere | it is what the code does; [[DV-13 The society is made in two stages|DV-13]] says "solved together"; the layer is true; `check_world` moves to after the kept round, so it judges the world that is kept; no field has two owners | the stage is large; an experiment arm cannot keep the holdings and vary only the work (today it cannot either: work redraws) |
| B. Holdings after people | order places, people, holdings, work | the first draw would have the people | it does not remove the redraw: the gate's bars still send work back to holdings; and the people stage needs houses first (`peoplegen/world.py:42`, `generate.py:325`), so a "homes" part must be split from holdings |
| C. Work never redraws | the gate's P3 and M1 refusals become constraints inside the draw, so holdings is final when written | the clean end state; 05 designed it ("the run gate's rules as constraints"); layers by field then hold | a redesign of the draw, not a schema change; [[DV-13 The society is made in two stages|DV-13]] as decided has the refusal go back to holdings, so it needs Zach |

**I recommend A now, C as the named later step, and not B.** Reasons:

1. [[DV-17 Schema first|DV-17]] asks for a schema that built worlds are tested against. Under A that test can pass today. Under the proposal's two
   owners it cannot pass without first redesigning the draw, which puts a generator redesign in front of the schema.
2. The two causes of the redraw are different, and one of them goes away for free. The `known` difference exists only
   because the methods by the land need an engine world with people in it. Once the ecology stage runs before the society
   (§5 c) the populations are a layer, `known` is computed from them before the first draw, and `by_land`'s engine load goes.
   What remains is the gate's bars, which is C's subject. So A plus the ecology stage already makes the first draw and the
   redraw's round 0 the same draw.
3. B moves a stage and keeps the fault. It also needs the houses split from the rest of the capital, which is a real design
   question (a house is sized to its people, `generate.py:328-329`) that should be asked on its own: who owns a house's beds,
   size and starting stock. Today three stages write them.
4. Under A the people stage still sits between the two halves. The least change is: holdings' first draw becomes a **part**
   of the society stage that writes only what the people stage needs (a house a household, and `lines`), declared as such;
   the full draw happens once, after people. That is B's useful half without the reorder.

Whichever is chosen, the proposal's S4 acceptance ("every stage writes only the fields it owns; the union of layers equals
`world.yaml`") should be kept as the test, and the choice made so that it can pass.

**The minds stage reads the work stage's report, which the proposal does not mention.** `make_minds` takes
`st.report["living"]["fill"]` (`write.py:650`) and gives its `households` to `founders.seed_world` (`write.py:653`), which
renders every founder's lines from it: each household's livelihoods, what it holds and who keeps what
(`engine/founders.py:82-84, 720, 2072-2080`). So the keepers the lines are written from are the report's, not
`buildings.*.keeper` in the world. (**read**) When a build starts at minds, that report comes from the work layer's copy of
it (`write.py:284-285`), which `layers._report` has passed through `json.dumps(..., default=str)` (`layers.py:199-201`): any
value JSON cannot hold is silently turned into text, and nothing checks that the fill's report comes back as it went in. I
did not test whether it does. Two faults follow, and both are the schema's business:

- **A stage's input is hidden in a report.** The fill's result per household (livelihoods, experts, bands, holds, keepers) is
  a working output of work that minds reads. Under §2.2's own rule it must be a declared field of the work layer with a named
  reader, not a part of the report. Better still, most of it is already in the world (`agents.*.band`, `livelihoods`,
  `specialism`, `buildings.*.keeper`, `skills.households`): minds should read those, and the test of §3 item 1 (what a stage
  read is within what it declared) would then hold. Two copies of who keeps what, one in the world and one in a report, is
  the kind of drift a schema exists to stop.
- **The report is a channel between stages.** It is carried forward layer to layer, written by five stages, and read back by
  later ones (`living.fill` here; `living.gate`, `checks`, `refused` elsewhere in `write.py:659-660, 678`). The schema should
  say the report is output only: nothing a stage needs may come from it. That one rule would have caught this.

Two more ownership facts the table misses:

- **The places stage changes the land's arrays** (cover, eco, band: `landgen/layers.py:150-163`, `land_changed`, **read**). The
  table gives `land/cells.npz` to `land` alone. Either `cover`, `eco` and `band` are places' arrays in a file of their own (01
  §3.1 did this: `places.npz`, so "the land stage's file is never rewritten"), or the land is not finished until places has run.
- **Every layer also holds the report as the stage left it** (`layers.py:186-190, 199-201`), and a build started at a stage
  takes its report from the layer before (`write.py:284-285`). The report is a working output with five writers; the proposal's
  layers ("exactly the world-file fields ... plus declared working outputs") do not mention it.

### 1.7 The generator builds the engine's world to find out what the load will add

The work stage builds a `World` to read what the load would add to each person's knowledge and writes it into the file "so the
load finds them there and adds nothing" (`society.known_at_load`, `society.py:401-417`); the minds stage does the same for
customs and lore and then sets `lore: false` "so the load adds none" (`society.py:420-444`); `by_land` does it for the methods
by the land (`society.py:392`). (**read**) Each of those is a full load: all 19 seed steps, the ten-year wild history
included.

The proposal's seed-step table sees one corner of this ("for a generated world the work and minds stages already write what
this adds"). What it means for the schema:

- **The generation at load has not moved, it has been duplicated and then silenced by a flag.** `lore: false` is a world-file
  key whose meaning is "the generator already did this". The schema should not bless that: once a field is a stage's, the
  load's rule for it is deleted ([[DR-1 Substitute, don't layer|DR-1]]), not switched off by the file.
- **The knowledge step is more generation than the table says.** Besides dibbling (`knowledge.seed_world`, `world.py:1259`):
  the mason's walling (`knowledge.py:133-137`), the methods by the land and the copy of `hunt` to `hunt the wild`
  (`wild.py:120-124`), the customs to those they fit (`perceive.py:71-75`), the family lore (`lore.py:91-110`), the places
  each person knows of by distance and what is hidden (`perceive.py:92-100`), the kin and the beasts each remembers, and
  coming-of-age counts. 06 §3.2 and §3.8 listed these; the proposal's table has one row for all of it.
- **The wild step is five things, not one** (`engine/wild.py:86-130`, **read**; 06 §2.1 has it line by line): the history; the
  plant kinds put on parcels in place of `plants`; the sites (a beaver's dam edits the grass and fish stocks other steps made);
  the legendary beasts; the methods by the land (which read the people); six hens in every house's store (which reads the
  buildings). The table's row says "land summary and starting populations: ten years of history". Hens belong to holdings and
  methods to work; neither is ecology.
- **Missing from the table altogether:** the renames applied on every load (`renamed`, `world.py:106-115`, which also changes
  the caller's dict in place, so the renamed spec is what `run.json` records); the unit scaling of every stated stock
  (`_unit`, `world.py:97, 1063`: the file's stock numbers are not in the engine's units, and the schema must say which unit a
  stock is in); the default free floor (`_fit_seed_free`, `world.py:1124`); the pack and switch filter on stocks
  (`world.py:1065`). 06 §3.13 made the renames and the scaling named migrations. A schema that declares units has to settle the
  scaling first.

### 1.8 The pack is missing from the schema

Many fields are read only with a pack on: a parcel's `ecosystem` only with the wild pack (`world.py:1078`), stocks only when
their pack is on (`world.py:1065`), all of `wild.*`, the works and crops only with farming (`world.py:1051, 1090, 1096`).
Arch's overhaul has each feature contribute its rows, its state fragment and its seed steps (`architecture_overhaul.md` §3,
the table of kinds: "seed step ... its feature"), 03 §3.5 had each pack declare its generation part, and CLAUDE.md asks that
every engine change keep to the feature seams ([[D2-244 The engine's reworking into feature packages|D2-244]]). The proposal's `TABLES` is one flat list with an owner stage and no
pack.

**Recommendation:** each field carries `pack` (or none), and the schema is assembled from fragments registered by feature, in
the same fixed order as arch's rows by feature (build plan 1.4). Then a pack switched off means its fields are refused or
ignored by rule, a new feature adds its fields in its own unit, and the later cut into packages moves them whole. One flat
module of about 900 paths owned by the format is the shape the overhaul is moving away from.

### 1.9 The version has nowhere to live in a hand-made file

"Versioned on change" (§0), `FORMAT` in the module (§1.1). But `world_format.FORMAT` is already 3, it versions the directory and
the layers, and it is hashed into every world's id (`world_format/__init__.py:36, 121`). The proposal does not say whether the
world file's version is that number or a new one, and a hand-made world file has no manifest to hold either. 06 §3.12 had the
answer (a `format:` key in the file; a file without one is version 0). It also matters who pays for a bump: a built world is
built again, but the 53 files and the tests' dicts are edited by hand. Additive against breaking (the proposal cites [[OV-19 Propose to 37.4 and arch|OV-19]])
should be defined here: additive means an older file still validates.

### 1.10 Key types

The layers refuse any key that is not text (`layers.py:44-54`), because JSON would change it. The world file has such keys:
`children: {true: ...}` loads from YAML with a boolean key, a road's `stretches` are keyed by integers, `weather` by day number
(`environment.py:29` tries both). 01 §2.2 found this ("fault 3"). The schema has to declare the key type of every table, and
the layers either carry them or the format changes them once, under a version.

## 2. Conflicts with decided rules

| Decision | The proposal | Conflict or gap |
|---|---|---|
| **[[DA-11 World generation is a pipeline of stages|DA-11]]** (stages: land, ecology, settlement, society, livelihoods, the founders' lines, a maker's pins; a stage writes only into the one artifact) | calls `ecology` "the one new stage" and asks Zach whether to have it (open question 3) | [[DA-11 World generation is a pipeline of stages|DA-11]] already names an ecology stage, and puts it before settlement. The proposal does not cite [[DA-11 World generation is a pipeline of stages|DA-11]]. The real open point is the order: the wild land summary is built from the nodes (`write.py:575`), so ecology cannot come before places; that difference from [[DA-11 World generation is a pipeline of stages|DA-11]]'s order should be put to Zach as such. "A maker's pins" has no row in the ownership table. |
| **[[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]]** (analyses read the world file and call the engine's own functions) | not cited; the gate and capacity are not in the reader survey | They are readers of the world file in their own right (§6), and the gate reads keys the load does not (`gate`, `gates`, `keeper`, `skills`). The schema must list them as readers or S2 will mark their inputs unread. |
| **[[DV-7 The built world is split into one layer file per generator stage|DV-7]]** (each stage reading only the layers before it) | declares who writes a field, not what a stage reads | Half of [[DV-7 The built world is split into one layer file per generator stage|DV-7]] is untested. 03 §3.3 had both, with three tests. See §3. |
| **[[DV-13 The society is made in two stages|DV-13]]** (the gate's refusal goes back to holdings) | "two stages owning one field is a schema error" | §1.6. |
| **[[DV-15 The minds stage reads its own words in the statement, under…|DV-15]]** (minds writes lore and customs into each person's kept lines, so the load adds none) | the ownership table gives minds the top-level `lore` and `customs` | For a generated world those keys are refused in the statement (`statement.py:99`) and the lines are in `agents.*.kept`; `lore` is then set to `false` as a switch (`society.py:443`). The table's row is wrong for generated worlds; the keys are stated-only. |
| **[[DV-17 Schema first|DV-17]]** (schema first, with a test that checks built worlds against it) | S5 moves generation with "the field declared first" | Consistent. But the moved content (`wild.state`, the parcels' stocks in engine units) is the engine's state by shape; see §5 (a). The test [[DV-17 Schema first|DV-17]] asks for should cover the layers and the land's arrays as well as `world.yaml`. |
| **[[D4-100 The world record's shape is declared and versioned|D4-100]]** (the state's shape declared and versioned) | "unchanged, and named as the other half" | [[D4-100 The world record's shape is declared and versioned|D4-100]]'s lists do not cover what S5 would move: `wild` and `waters` are top-level names only, with no fields (`engine/schema.py`: neither is in `FIELDS`, **ran**), and a parcel's `res` is one name. So the "other half" is undeclared exactly where the two halves meet. |
| **[[DR-1 Substitute, don't layer|DR-1]]** | no legacy ids, no byte-identical compile | Consistent, and the right reading. One slip the other way: keeping `lore: false` as a file switch for a rule the generator now does is layering (§1.7). |
| **[[DV-5 The generator is rebuilt now, lean|DV-5]]**, **[[DV-6 All generator code|DV-6]]**, **[[DV-14 After work, a last stage, minds, writes what each person knows of the…|DV-14]]**, **[[DV-16 The generator may simulate an economy|DV-16]]** | | No conflict found. [[DV-16 The generator may simulate an economy|DV-16]] supports the ecology stage calling the engine's wild model rather than a copy. |

## 3. What `01`, `03` and `06` had that should be kept

The proposal says it reuses 01's field tables and drops its legacy ids, byte-identical compile and separate files. That drop is
right ([[DR-1 Substitute, don't layer|DR-1]]). These should not have gone with it:

1. **Declared reads, not only writes** (03 §3.3). Each stage declares the paths it reads and writes; the engine declares the
   paths its load reads (`engine/reads.py`); three tests: what a stage actually read is within what it declared; every read has
   an earlier writer and every write a later reader; a layer holds exactly its declared writes. The proposal has the third only.
   The author's read walk is already the recording half of the first test; it should become that test rather than a one-off
   measurement.
2. **A reader column with more than the load** (01 §1, "who reads it"; T9's `for: report | viewer | record`). The proposal's
   answer to a written-and-unread field is "gets a reader, moves to the report, or is cut"; 01's field table let a field name the
   viewer or the record as its reader, which is what `generated.*`, `history` and `xy` need.
3. **How a run records its world** (01 §3.12, 06 §3.14). The spec is written whole into `run.json` and the journal's meta
   (`run.py:969`, `journal.py:189`), resume rebuilds from it, the export carries `land.npz` and `land.report.json` only
   (`exchange.py:153`), and nothing compares anything on resume. The proposal does not mention the run's side of the format at
   all. A schema version that the journal does not record and resume does not check is half a version.
4. **One door for loading** (06 §3.8), and the three migrations named (06 §3.13). §1.3 and §1.7 above.
5. **The ecology stage in parts, each owning a section** (06 §3.2): woods, stated stocks, grass, water bodies, shallows,
   willow, populations, plants, sites, legends, with the dam's edits to other parts' stocks declared. The proposal's "moves to"
   table has six rows for this and two of them say "places (or a new ecology stage)".
6. **`land/grid.json` with units and code tables.** Kept by the proposal (§2.1). Good. 01's rasters for partitions
   (`places.npz`) answer §1.6's land question and should come with it.
7. **Hand-made worlds through the format** (01 F-13, `world_as_built.md` §8). The proposal leaves it as open question 4. With
   53 hand files and 65 test files building worlds from dicts, it decides how large S5 is, and the critic's point (08 §2.2)
   applies: tests cannot wait for a ten-year history per world.

Things the proposal rightly dropped: legacy ids and the byte-identical compile, the per-stage cache, release numbers, the
content of 02's selector grammar.

## 4. Smaller errors of fact

- §Summary: "`_society`: a working key in the world file". It is in the holdings layer only; `society.make` and `finish` pop it
  (`society.py:511`, `write.py:686`), so the finished world file never holds it. (**read**)
- §1.1: the module "importing nothing of the engine or the generator". `world_format` today imports `engine.journal`
  (`definitions`, `:139`) and `landgen.layers` (`write_stages`, `read_stages`). The dependency already runs the wrong way and
  S4 should turn it: the layers' file form belongs in `world_format`, the stage objects in `landgen`.
- §1.3: "26 files". 53, in subfolders (§1.5).
- §3 table, people: "frailty, attack and defence, drawn by name" as generation to move. They are keyed by the **run's** seed
  (`world.py:172-174`), which `--seed` overrides at the start of a run (`run.py:915`); so is the whole wild history
  (`wild.py:68-83`, `w.rng`). Moving either into the built world means replicate seeds of one world share one history and one
  set of bodies. That may be what is wanted (the climate is already "exogenous, no replicate's salt", `climate.py:128`), but it
  changes what a seed varies in an experiment and is a decision for Zach, not a consequence of a schema.
- §3 table, buildings: "shelter level from condition" as the only default. Also the rooms and the size are derived from the
  fittings and the stock (`world.py:190-192`), which is why the generator's `size` is read by nothing; and the free floor is
  fitted to the parcel (`:1124`).

## 5. The four core choices

### (a) The world file's schema as the shared contract, separate from the state's shape: sound, with one correction

Right as the contract between the author or the generator and the engine. The alternative (the generator writes the day-0
state) is correctly set aside: `World.s` holds containers, hands and process records, and people write world files by hand.

The correction: once S5 moves the wild history and the stocks, part of the built world **is** day-0 state by shape (01 §3.9:
"`wild.state`: exactly today's `w.s["wild"]["state"]`", in engine units). Declaring that a second time in the format's schema
makes two declarations of one shape with two owners. So say it plainly: the built world is the world file (the format's
schema) **plus day-0 state fragments** (the engine's schema, [[D4-100 The world record's shape is declared and versioned|D4-100]], extended to give `wild`, `waters` and a parcel's `res`
their fields), each fragment written by an engine function the ecology stage calls ([[DV-16 The generator may simulate an economy|DV-16]], [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]]) and declared by its feature.
The format's schema refers to those fragments by name and version; it does not copy them. 37.4 and arch own their inside.

And the schema needs the five kinds of key of §1.1, with the run settings and the script as parts of the contract in their own
right.

### (b) A layer is the world-file fields its stage owns: half right

Right against what is built: whole-part diffs that rewrite `agents` three times say nothing about who decides what. Wrong in
three places: holdings and work are one fixed point by decision (§1.6); places changes the land (§1.6); and ownership without
declared reads leaves [[DV-7 The built world is split into one layer file per generator stage|DV-7]]'s "reading only the layers before it" untested (§3 item 1). Also, "plus the stage's own declared
working outputs" is where the present dump will come back unless each working output is a declared field with a named later
reader, under the same test.

I would also not start from "the ownership table, first cut, to be completed". Start from the read and write walk run **per
stage** (the walk exists): for each stage, the paths it read from the layers before and the paths it wrote. The table is then
measured, and the conflicts (work on holdings' fields, minds on `agents`, places on the land) come out as a list to settle
rather than a rule to break.

### (c) The 19 seed steps sorted, generation moved, a new ecology stage: right direction, the sorting is too coarse

The four classes are useful but two are missing, and they decide what moves:

- **Derived by rule** from declared fields, cheap and deterministic: the woods' stocks from cover, size and kind
  (`forests.seed`, `world.py:1060`), default grass from the world's `physics` (`world.py:1068-1073`), rooms from fittings,
  shallows and willow from cover and neighbours, frailty from the seed and the name. These are not "content the file does not
  state"; they are functions of what it states. If they move into the file as numbers, a world's `physics:` override stops
  reaching them, the capacity model and the engine can disagree about a stock, and every hand-made world must state numbers a
  rule gives. Keep them at load, declared in the schema as derived, with the rule named and callable by the generator and the
  capacity model ([[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]]).
- **Migration**: the renames and the unit scaling (§1.7).

**What should move** is what is expensive, drawn, or a choice someone should be able to read and check before a run: the wild
history and populations (3.8 of 3.85 s of Eelmouth's load, 06 §2.2; and the generator pays it three or more times a build,
§1.7), the plant kinds, the sites and legends, a water body's fish, the knowledge the load invents (dibbling, methods, walling),
hens. That is a shorter list than the proposal's, and each item is something the generator already needs before it can finish.

**On the ecology stage:** yes, and not folded into places. But "after places (it reads only land, places, calendar, climate
and the seed)" is incomplete. By reading `engine/wild.py`: it also reads the packs, `wild.knobs`, `kinds_off`, `runs_off`,
`history_years`, `legend_scale` (`:41-42, 96, 1205`), the roads when nodes have no positions (`climate.py:75-`), and it needs an
engine `World` to run at all (`model(w)`, `weather(w, ...)`, `w.rng`). The critic's review (08 §2.4) and the reply (09 item 5)
already argued this order out: the history reads no holdings (settled areas only), the methods by the land read the
populations, so ecology sits after places and before work, and the static stocks and capacities are a separate, fast part the
holdings stage can read. The proposal should take that result rather than reopen it, and should say that the work stage's three
engine loads go away when it does.

### (d) Unknown keys refused at load: right rule, wrong place, and not yet

Refuse, do not ignore: yes, and the statement already does it for `generate:`. But:

- at the doors of §1.3, not in `World.__init__`;
- for the generator's output and a run's start first; for resume and the viewer, the version only;
- after the clean-up of §1.5, or the first effect is 44 of 53 worlds refused;
- with the pack rule of §1.8 decided (is a wild field in a world with the wild pack off an error, or ignored?);
- and with the schema knowing all five kinds of key, or it will refuse `incidents` and `llm`.

A warning for one release (the proposal's open question 2) is not needed if the order is: schema, test over every world listing
the faults, clean the files, then refuse.

## 6. Survey: every writer and reader of the world format that I found

"World file" is the dict `World(spec)` takes. Lines are on this branch. **read** unless marked.

### Writers

| Writer | What | When | Where |
|---|---|---|---|
| a person | whole world files; parts over a `base:`; the `lines` form; statements | by hand | `cybertron2/specs/**/*.yaml` (53 files, **ran**) |
| `load_spec` | merges a `base:` file under the file's keys; renames techniques in place | every read of a file | `engine/world.py:118-128`, `106-115` |
| the generator, stage by stage | `resolve` copies every top-level statement key; `assemble` writes `generated`, `nodes`, `roads`, `buildings`, `herds`, `wild.land`, `claims`, `lines`, `_society`, and `land.water_body` on parcels | a build | `landgen/write.py:564-584` |
| the people stage | `agents` (with `model` from the cast), `tree`, `history`, `generated.people`; removes `lines` | a build | `write.py:606-621`; `engine/generate.py:115-330`; `peoplegen/` |
| the work stage | the whole world again (holdings re-planned), each person's work fields, `skills`, keepers, gear; what the load would add to `knows` | a build | `write.py:624-638`; `landgen/society.py:401-417, 484-515`; `engine/livelihoods.py:277-474` |
| the minds stage | seeded lines, ways and places known, customs and lore into `agents.*.kept`; `lore: false`; `skills.depth` | a build | `write.py:641-666`; `society.py:420-444`; `engine/founders.py` |
| `finish`, `write` | removes `_society`; the cells; `generated.world`; the file beside, and the store's directory | a build's end | `write.py:683-698, 892-907`; `world_format/__init__.py:145-198` |
| the layers | `stages/<stage>.json` and `.npz`: the land's objects, `land_changed` and `carry`, then whole-part diffs, each with the report | a build | `landgen/layers.py:112-190`; `world_format/__init__.py:200-217` |
| the world-making scripts | generate, then patch the dict (fish stocks, weirs, traps, herds), then write | by hand | `specs/make_*.py` (16 files; not read one by one) |
| the run | `seed`, `days`, `bots`, `bot_livelihood`, each `agents.*.model` set on the spec before the world is built | a run's start | `engine/run.py:913-928` |
| the gate | `gates.M8: false` on its own copy | the start gate | `landgen/gate_check.py:176` |
| `fuel_budget` | adds buildings, sets `seed`, `bot_travel` | an analysis | `fuel_budget.py:74-108` |

### Readers

| Reader | What it reads | When | Where |
|---|---|---|---|
| `World.__init__` | `seed`, `days`, `physics`, `calendar`, `cold_days`, `packs`, `packs_off`, `systems` | load | `world.py:132-142`; `packs.py:25-31` |
| the 19 seed steps | `nodes`, `roads` or `edges`, `buildings`, `herds`, `households`, `agents`, `claims`, `things`, `agreements`, `customs`, `lore`, `skills`, `memory`, `lifespan`, `shelter_levels`, `climate`, `runs_set_nights`, `wild.*` (27 top-level keys in all; **ran**) | load | `world.py:1047-1296` |
| the wild seed | `wild.land` (kept in state by reference), `knobs`, `kinds_off`, `runs_off`, `resident_fish`, `history_years`, `methods_known`, `legend_scale` | load | `engine/wild.py:41-42, 88-96, 1205`; `wild/switches.py`; `wild/methods.py:329` |
| the climate | `climate.*`, `nodes.*.xy`, `nodes.*.elevation` | load (the history) and every day | `engine/climate.py:37, 53, 68, 111, 136` |
| the weather and the scheduler | `spells`, `weather`, `incidents`, `signs`, `script` | each day | `engine/environment.py:19-37`; `run.py:426, 473, 1089` |
| life | `children`, `lifespan`, `ages`, `seat_models`, `bots`, `cast`, `household_models`, `child_model` | births, coming of age, each day | `engine/life.py:25-182` |
| a birth | `tree` (forebears' names) | a birth | `world.py:857` |
| memory, the evening, prompts | `memory.*`, `memory_at_evening`, `evening`, `view`, `children`, `households`, `craft_lines`, `capital_factor`, `llm.*` | each day | `engine/memory.py:45, 142`; `evening.py:177`; `core.py:113`; `craft_lines.py:25`; `clocks.py:88-90`; `run.py:158-163, 244, 534, 1038` |
| perceive, lore | `customs`, `agents.*.kept`, `ways`, `places`, `skills`, `lore` | load | `engine/perceive.py:71-97`; `lore.py:93-100` |
| the river's runs | `runs_set_nights` | each night | `wild/river.py:342, 420` |
| bots | `bot_reap`, `bot_travel`, `bot_livelihood`, `script` | each day | `run.py:71-83` |
| the run's start | `agents.*.model`, `gate`, `gates`, the settings line (`evening`, `ages`, `lifespan`, `packs`, `children`, `memory`, `llm`, `wild.*`), `generated` | before the world is built | `run.py:838-888` |
| `run.json` and the journal | the whole spec, as given to the world | a run's start; read back at resume, continue, replay | `run.py:934, 969, 987`; `engine/journal.py:182-189` |
| resume, continue | the spec from the journal; a world built from it and its state replaced | resume | `run.py:957-960` |
| branching | copies the journal and `run.json` | a fork | `engine/branch.py:40-49` |
| the export | `run.json` (the spec), `land.npz`, `land.report.json`; names and counts from the spec | export, publish, fetch | `engine/exchange.py:143-153, 221, 281-283, 312` |
| the gate check | `skills`, `agents`, `buildings` (`keeper`, `crew`, `household`), `nodes`, `customs`, `cast`, `gate.waive`, `gates`; builds a `World` | a build; a run's start | `landgen/gate_check.py:44-197`; `gates.py:50-52, 181, 266` |
| the economy check | `agents`, `days`, `children`, `lifespan`; builds a `World` | a build | `landgen/economy.py:58, 138-273` |
| the capacity model | a `World` built from the file; `days`, `nodes`, `agents` | a build, a run's start (`day0_capacity`), analysis | `capacity/model.py:59-64`; `capacity/__main__.py:77-81`; `capacity/retro.py:42-90`; `run.py:817-823` |
| the generator's stages | a `World` built from the world so far | three or more times a build | `landgen/society.py:392, 408, 431`; `write.py:709, 808` |
| the people build | the `lines` form: `lines`, `cast`, `household_models`, `lifespan`, `calendar`, `stock_mouths`, `buildings`, `claims`, `agreements` | a build | `engine/generate.py:115-331` (keys by grep; body not read in full) |
| the founders' lines and the fill | `agents`, `buildings`, `nodes`, `herds`, `calendar`, `skills`, `wild`, `tree`, `history`, `roads`, `runs_set_nights` | a build | `engine/founders.py`, `engine/livelihoods.py` (by grep) |
| the statement's validation | `generate.*`; whether `customs` or `lore` sit at the top level | a build's start | `landgen/statement.py:45-118` |
| the layers' reader | `stages/*.json` and `.npz`, checked against the manifest | a build started at a stage | `world_format/__init__.py:219-244`; `landgen/__main__.py:36-38` |
| the built world's reader | `manifest.json`, `world.yaml`, `statement.yaml`, `land/cells.npz`, `report.json` | tests, `tools/range_report.py:90` | `world_format/__init__.py:252-272` |
| `keep_land` | `generated.by`, `generated.world`, `generated.cells`; the store's land, report and manifest | a run's start | `run.py:871-900` |
| the viewer | the spec from the journal or a file; a `World` built from it for every step shown; `name`, `seed`, `days`, `nodes`, `agents`, `calendar`, `generated`; the cells and the generator's report | viewing a run or a world | `c2viz/source.py:27-31`; `c2viz/touch.py:45-76`; `c2viz/model.py:63-127`; `c2viz/ground.py:26-52, 288, 324`; `c2viz/site/server.py:102-105, 322` |
| tools | a `World` from `run.json`'s spec | checks | `tools/checkpoint_property.py:76`; `act_tour.py:56`; `arch_checks.py:344` |
| tests | 117 `World(...)` calls in 65 files (**ran**: count only) | CI | `tests/` |

## 7. What I checked, and what I did not

**Ran:** the census of top-level keys over the 53 world files; the read walk extended over three three-day bot runs (Eelmouth,
Combe, Barleyfield a), giving the load-only and run-only lists in §1.1; the grep counts; that `wild` and `waters` have no entry
in `engine/schema.py`'s `FIELDS`.

**Read:** `proposals/world_schema.md`; `engine/world.py` lines 97-220 and 1040-1319; `engine/wild.py:36-130`; `engine/waters.py:15-60`;
`engine/climate.py:30-140`; `engine/perceive.py:38-100`; `engine/lore.py:85-110`; `engine/knowledge.py:121-160`;
`engine/run.py:836-990`; `engine/schema.py`; `world_format/__init__.py`; `landgen/layers.py`; `landgen/statement.py`;
`landgen/write.py:247-320, 559-700, 770-775`; `landgen/society.py:388-444, 484-515`; `wild/switches.py:1-80`; the measurement
folder's scripts; design `00_frame.md`, `01_world_format.md` §1, §2.1, §2.5, §3.1 to §3.4, §3.8, §3.9, §3.11 to §7;
`03_orchestrator.md` §3.3, §3.5; `06_ecology_engine.md` §2.1 to §2.4, §3.2, §3.8, §3.12 to §3.14; `08_critic_review.md`;
`09_response_to_critique.md` item 5; `world_as_built.md` §7, §8; `02_statement.md` §3.1; the decision items [[DV-5 The generator is rebuilt now, lean|DV-5]] to [[DV-7 The built world is split into one layer file per generator stage|DV-7]], [[DV-13 The society is made in two stages|DV-13]] to
[[DV-17 Schema first|DV-17]], [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]], [[DA-11 World generation is a pipeline of stages|DA-11]], [[DR-1 Substitute, don't layer|DR-1]], [[D4-100 The world record's shape is declared and versioned|D4-100]], [[CA-2 The generator redesign's proposal|CA-2]], [[CR-1 Package cut and gate placement conflict between generator redesign|CR-1]], [[OA-14 Correct the build plan's seed steps|OA-14]], [[OV-19 Propose to 37.4 and arch|OV-19]], [[OV-24 A5 (the engine reads the built world), schema first|OV-24]], [[QV-12 The generator redesign's ten decisions|QV-12]], [[QV-23 Whether Zach's expectation becomes a rule|QV-23]]; `spec/architecture/satellites.md`, `kernel.md`;
`41_architecture/contracts.md` §4; `architecture_overhaul.md` §3 and the lines on seed steps and the world file;
`overhaul_build_plan.md` step 1.3.

**Inferred, not verified:** that `tags`, `learning`, `prompt`, `bounds`, `sim`, `made_by_maker` and `peoples` have no reader
(grep for the quoted key only; a reader that builds the key's name would be missed); that the store's `world.yaml` fails to load
(two lines read, not run); the keys `engine/generate.py`, `founders.py` and `livelihoods.py` read (grep, bodies not read in full).

**Not checked:**
- I did not run the generator, so the proposal's 358, 256, 102, 96 and 130 path counts and its layer sizes are not re-measured,
  nor its "13 of 26 load".
- No model-backed run: reads on the model path only (prompts, the cast in use, `llm` beyond three keys) are from grep.
- `c2viz` beyond grep of its Python: not the site's JavaScript, `c2viz/SCHEMA.md`, `c2viz/schema.py`'s own format, or what the
  viewer does with a parcel's `land`.
- The capacity package's inside (what it reads of the state it builds), `world_checks.py`, `peoplegen/` beyond grep.
- The 16 `make_*.py` scripts one by one; `engine/branch.py` and `exchange.py` beyond the lines cited.
- Designs `02` (all but §3.1), `03` (all but §3.3, §3.5), `04`, `05`, `07`, `07z`; `world_as_built.md` outside §7 and §8;
  `41_architecture/target.md`; `spec/architecture/world_rules.md`, `society.md`, `day.md`; `spec/core/world_schema.md`'s change
  log; `proposals/architecture_satellites.md`.
- Whether arch's branch has changed `SEED_STEPS` since the merge of 9 Dec.
- The tests: counted, not read; I do not know how many build worlds through a shared helper that one edit would fix.

## 8. Answers to the four points argued back (9 Dec, later)

The coordinator argued four points back: keep [[DV-13 The society is made in two stages|DV-13]]'s two stages with ecology first; which load-time items are pure rules and which are draws; whether fixing the history and bodies in the built world is the right default; whether validating at the run's start is enough. The answers, as given:

**1. Stage boundary: your alternative works; I withdraw the single `society` stage.**

It keeps [[DV-13 The society is made in two stages|DV-13]]'s two stages and mine does not. Nothing in the code breaks under "ecology first, holdings writes round 0, work re-runs holdings with bars and replaces the holdings layer whole". Four things have to be written down for it to pass the layer test:

- **Holdings gains a declared input, `bars`.** After the loop the holdings layer is no longer a function of the layers before it alone ([[DV-7 The built world is split into one layer file per generator stage|DV-7]]); it also depends on the people and the gate. `plan` already takes `barred` (`society.py:201, 493`), so this is only a declaration.
- **The kept round is the best, not the last** (`society.py:505-506, 510`). The replaced layer must be the kept round's, and a build started at `minds` must read that one.
- **`check_world` runs again on the kept draw.** Today it runs once, after round 0 (`write.py:299-301`).
- **`_society` goes.** It exists only so `society.write` can delete the earlier draw (`society.py:333, 346-360`). A whole-layer replace needs no delete list.

Beds, size and stock: I was wrong to call the people stage a third writer in the generated path.
- `make_people` copies back only `agents`, `tree`, `history` and `generated` (`write.py:616-618`), and it works on a deep copy (`write.py:770-774`), so any building edit there is dropped.
- Holdings already sizes the house from the planned mouths: beds `max(4, mouths + 1)` and food stock by mouths (`society.py:294-306`, fed from `_mouths`, `write.py:550-556`).
- So nothing needs moving. `generate.py:325-332` matters only for the hand `lines` form, where its `mouths / stock_mouths` scaling is a second, different sizing rule to retire.

**2. Derived at load: frailty moves; the other five are pure.**

| Item | Draws? | Evidence |
|---|---|---|
| woods' stocks | no | `forests.py:19-44`: cover, size, `state.wood`, `KINDS`, the year's length |
| default grass | no | `world.py:1068-1073`: `physics.cattle`, cover, size |
| rooms | no, as far as I read | `buildings.py:363-377` (first 15 lines only): structure, given rooms, fittings, goods |
| willow | no | `wild/willow.py:36-49`: full at `K_of` (cover and water beside it per 06 §2.1; I did not read `K_of` itself) |
| shallows | no, but not a function of the parcel alone | `wild/water.py:86-102`: `water_type` reads the body's kind and `big_river_km`, and `_big_stretch` builds the wild model (`water.py:46-54, 57-76`) |
| frailty, attack, defence | **yes** | `world.py:172-174`: keyed by seed and name |

- Frailty is drawn, so by my own criterion it moves to the people stage. I had it in the wrong class.
- Shallows stays derived only if the body's water type is a declared field of the body, written by ecology. Otherwise the rule needs the wild model at load. `_big_stretch` also swallows every exception and returns False (`water.py:53-54`).
- The other four stay as declared derived fields.

**3. The run seed: you are right, and the code already agrees for proper replicates.**

- Replicates are forks with a salt (`branch.py:116-118`). `w.rng` adds the salt only once it is set after the fork point (`world.py:257-259`, `branch.py:141-142`).
- Frailty is keyed by the bare seed (`world.py:172-174`), and so is the climate (`climate.py:128`, "no replicate's salt"). The history runs at load, before any salt.
- So `rep<k>` replicates already share the history and the bodies. Only `--seed` (`run.py:915`) varies them, by making what is in effect another world from the same file.

What reads the seed for the history: `draws(w, day, "history")` through `w.rng` for mast, outbreaks and disease (`wild.py:68-83`), and the weather through the climate's own seed-keyed streams (`wild.py:46-58`). Sites, legends and plant amounts are also keyed by it (`wild.py:725, 1206, 528`).

One thing breaks: today a single `seed` key does both jobs (`world.py:136`). If the history is fixed in the built world and a run is started with another `--seed`, the run's climate differs from the climate the history was spun up under. The schema therefore needs two seeds:
- a world seed, fixed in the built world, keying the climate, history, sites and frailty;
- a run seed, keying the run's own draws.

`--seed` should set only the run seed, or be refused for a built world. `generate.seed` against top-level `seed` (`write.py:367`) is nearly this split already.

**4. Validation doors: nearly enough; move the engine's door from the run's start into `load_spec`.**

Paths that build a `World` from a file without passing a run's start:
- `capacity/__main__.py:77-81` (via `model.py:64`);
- `fuel_budget.py:105-117`, which also adds buildings to the dict after loading;
- the viewer on a world file with no run (`c2viz/model.py:118`, then `touch.py:75`);
- `specs/render_eelmouth.py:26`.

All of them, and the run (`run.py:913`), read through `load_spec` (`world.py:118-128`). Validating there, after the `base:` merge, covers every file path with one door.

Three gaps remain after that:
- **The run changes the spec after loading** (`run.py:915-928`: seed, days, `bots`, `bot_livelihood`, models), so the run's start validates again after its own edits, or those keys are declared run settings it may set.
- **The scripts generate, patch the dict and then write** (`specs/make_*.py`; the manifest only notes "edited after the generator", `world_format/__init__.py:179-183`). `world_format.write` and `landgen.write.write` must validate what they are given, not only the generator's `finish`.
- **Journals from before the schema** were never validated at a start. For those, "version absent" has to be a named case for resume and the viewer.

With those, "the start validates; resume checks the version and the world id" is enough. What is left is dict-built worlds in tests and the generator's half-built ones.
