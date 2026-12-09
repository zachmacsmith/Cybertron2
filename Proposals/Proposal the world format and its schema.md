---
id: docs/cybertron2/proposals/world_schema.md
kind: proposal
updated: "2026-12-09"
---
# Proposal: the world format and its schema

*proposal · discussion · `docs/cybertron2/proposals/world_schema.md`*

> the world format and its schema, as one design: the world, the run and the making apart; tables of whole records with each field's one writing stage declared; stages land, places, ecology, people, holdings, work, minds talking only through the world; amounts stored, structure and rates derived; rebuild from any stage


**Status:** discussion (nothing built; rewritten 9 Dec as one design, the drafts kept in
`docs/review/37_growth/02zzzq_pipeline/world_schema/drafts_to_9dec.md`). **Owner:** the c2viz session (the format: [[CA-2 The generator redesign's proposal|CA-2]]; the
generator: [[DV-6 All generator code|DV-6]]). **Thread:** [[WV-8 The lean generator rebuild, built|WV-8]]. **Rules it serves:** [[DV-17 Schema first|DV-17]] (schema first), [[DV-18 Three versions are always kept and recorded with every built world…|DV-18]] (three versions), [[DR-1 Substitute, don't layer|DR-1]] (substitute, don't
layer), [[DV-7 The built world is split into one layer file per generator stage|DV-7]] (a layer a stage). **Asks:** [[QV-25 The world format|QV-25]] (take this design), [[QV-27 Whether the world format groups each person|QV-27]] (whole records), [[QV-28 The 53 world files under cybertron2specs|QV-28]] (the 53 world files). The engine's half is arch's and 37.4's,
on arch's branch ([[DA-18 The engine's restructure is built on one long-lived branch|DA-18]]).

**Affects:** `cybertron2/world_format/` (the schema, the loader, validation), `cybertron2/landgen/` (the stages write their
fields), `cybertron2/engine/world.py` and `run.py` (the load reads the format; on arch's branch), the 53 world files under
`cybertron2/specs/` (migrated once), the tests that build worlds.

## Summary

The world file today has no declared shape: the engine reads what it finds, every generator stage rewrites whole parts of it,
the load invents content (woods' stocks, a ten-year wild history, bodies, knowledge), and run settings sit beside the world.

This design gives the generator and the engine one declared, versioned format:
- **Three things apart:** the world (the day-0 world; the only thing the load plays), the run (how it is played), and the
  world's provenance (how it was built: statement, pins and edits, versions, seeds, the creation record and the attempts log;
  [[DV-5 The generator is rebuilt now, lean|DV-5]]), a required part of every built world that travels with it into every run's record.
- **Made by the generator; shaped by pins and edits.** A statement can pin any record or field; an edit to a built world is a
  stated layer kept with it. There is no hand-written world form.
- **The format is assembled from fragments each feature declares** (as arch's kernel assembles the state's schema), versioned
  MAJOR.MINOR by the core and by each fragment; content the engine's registries add (a cover, an item) is not a format change.
- **The world is tables of whole records** (places, parcels, people, buildings, ...) plus the standing rules and the land's
  arrays. **Every field declares the one stage that writes it**, its feature and its readers. A built world stores each stage's
  fields as that stage's layer; the loader puts the records together.
- **Stages run land, places, ecology, people, holdings, work, minds,** each reading only the fields written before it and writing
  only its own. Then the gate keeps or refuses the build; it never redraws.
- **The world stores every amount it starts with;** the load only converts it and derives structure and rates.
- **Any stage and everything after it can be rebuilt** on the stages before it: another society on the same land, another
  ecology on the same places, other founders' lines on the same people.

## 1. Principles

Derived from what the format is for: a run's input; the object of experiments (arms, null arms, ranges across seeds); something
Zach and the tests write; something the generator's stages build and rebuild; something people, the viewer and analyses read and
check; something shared by sessions and kept with every run; something that changes as the engine does. A principle here must
rule something out; what each rules out is said. Every choice below traces to one; a change that breaks one is a change of
design, said as such.

1. **The world is what the engine plays, complete, and it carries how it was made.** Every amount at day 0 is in it; the load
   converts and derives, and makes nothing; nothing is in the played records that nothing reads. Its provenance (the statement
   with its pins, every edit, the three versions, the seeds, each layer's hash, the creation record and the attempts log: [[DV-5 The generator is rebuilt now, lean|DV-5]],
   [[DV-18 Three versions are always kept and recorded with every built world…|DV-18]]) is a required part of every built world, kept beside the played records and copied into every run's record. The
   engine checks the versions and the id from it and plays nothing from it. The run's settings are not part of the world.
   *Rules out:* generation at load; run settings in the world; dead keys; a world without its provenance; play that depends on
   how the world was made.
2. **Named by the engine's registries, shaped by its features.** Values name rows of the engine's registries (covers, items,
   techniques, kinds) in their units, and are resolved at load against the registries of the engine loading them; the format
   never lists them. The format's shape is assembled from fragments, one a feature, as arch's kernel assembles the state's schema
   from fragments each feature declares (`architecture_overhaul.md` §2): a new feature or registry adds its fragment and touches
   nothing else. *Rules out:* generator-only categories; rescaling at load; copied tables ([[DV-16 The generator may simulate an economy|DV-16]]); a format that enumerates the
   engine's content; a format-wide change to add a feature.
3. **Declared, and refused when not.** A field exists only when a fragment declares it: type, unit, writer, readers. What is not
   declared, or names a registry row the engine does not have, is refused at the doors, by name. *Rules out:* learning the shape
   from the code that reads it; keys silently ignored.
4. **Each fact once, by one author.** A fact has one place and one writing stage (or `stated`); an append-only log is owned by
   row. *Rules out:* a holder beside its claim; a stage rewriting another's work; one fact kept in two places.
5. **Shaped like the world, legible without the engine.** Its structure is the world's things, read whole, with readable ids,
   names before codes and declared units; generator stages and engine features are facts about a field, not the shape of the
   file. A person or a tool can read and check a world before any run. *Rules out:* a person spread over five files; a layout
   that follows code being restructured; content visible only after load.
6. **Every difference has a stated cause.** The same statement under the same versions gives the same world in any process; each
   stage draws from its own key, so one stage can vary alone; any stage can be rebuilt on those before it. Two worlds differ only
   in what their statements, variants or versions say. *Rules out:* one seed driving everything; hidden nondeterminism; an arm
   that differs in more than it says.
7. **The world is the only interface.** The engine, the generator's later stages, the viewer, the capacity model and analyses
   read the world; nothing passes beside it. Reports are output only; the generator's scratch holds no world fact. *Rules out:*
   a stage reading another's report; facts passed in scratch files; the generator building an engine world to learn what the load
   would add.
8. **Made by the generator, shaped by pins and edits.** A statement can pin any record or field; an edit to a built world is a
   stated layer kept in its provenance, replayed after the stage it follows. The stages fill the rest and honour every pin, or
   refuse it by name. Pins are already a stage ([[DA-11 World generation is a pipeline of stages|DA-11]]: "a maker's pins"; [[DV-3 A seeded population may be young, with few or no elders|DV-3]]: pinned households). *Rules out:* a second,
   hand-written world form; edits that leave no record; a pin silently overridden.
9. **Versions say what changed; change replaces.** The format's version is the core's and each fragment's, MAJOR.MINOR. A minor
   step adds what every older world still satisfies (a new optional field, a new feature's fragment); a major step changes a
   meaning or a unit, removes or renames, or requires a new field of the worlds that have that feature, and comes with a one-time
   migration or a rebuild. A new registry row is not a format change; it is the engine's, under its hash. Old runs replay at
   their commit; the three versions are recorded with every world and run. *Rules out:* renames at load, legacy fields,
   compatibility shims ([[DR-1 Substitute, don't layer|DR-1]], [[DV-18 Three versions are always kept and recorded with every built world…|DV-18]]); a format version for content. **This contradicts [[DV-18 Three versions are always kept and recorded with every built world…|DV-18]] as decided** ("one number for what
   the engine reads ... hand-made world files included"); written 9 Dec without checking it, kept only as a proposal to change
   [[DV-18 Three versions are always kept and recorded with every built world…|DV-18]], for Zach.

**Tensions, and how the design settles them:** 1 against 8 (complete, yet shaped by hand): the stages fill whatever the pins
and edits do not state. 2 against 9 (extensible, yet versioned): fragments version on their own, so one feature's change does
not move worlds without it; a world records the version of each fragment it holds. 4 against 5 (one author, yet read whole): whole records, with each field's writer declared
as a fact about it. 6 against cost (a key a stage): accepted. 1 against 9 (stored amounts, yet rules that change): amounts
stored, rates derived from the engine's rows by kind.

## 2. Three things

| | Holds | Read by | In the id |
|---|---|---|---|
| **the world** | the rules, the land's arrays, and the records of §3: everything true at day 0 | the load and the run; the generator's later stages; the viewer and analyses | yes: the id is the world's content |
| **the run** | settings: `days`, the cast and every model setting, bots and their policies, view, memory (but `memory.kept`), `run_seed`, gates waived. The script: incidents, signs, spells, scripted weather, `cold_days` | the run loop, prompts, model calls; the script is given to `World` with the run (`cold_days` is read at its construction, `world.py:142`) | no |
| **its provenance** (required in every built world) | `manifest.json` (the format's versions, core and by fragment; the world id; each layer's hash; the generator's hash and release; the seeds and variants), `statement.yaml` (pins included), `edits/` (each edit a stated layer, after the stage it follows), `creation.jsonl`, `attempts.jsonl` (every seed tried and why it was kept or refused; [[DV-5 The generator is rebuilt now, lean|DV-5]]), `report.json`, `picture.png`, `gen/` (§5) | the generator, the viewer, people, analyses; a run copies the manifest into its record | no; the load reads only the versions and id, to check them |

One world under two casts, two weathers or two run seeds is one world, played differently.

## 3. The world's records

Each table is keyed by id. The columns say which stage writes each group of fields; `rules` is stated (by the statement, a pin or an edit). The lists are the groups, not yet every field: the field tables are step 3 of §9.

### 3.1 The rules and the land

| Record | Fields | Writer |
|---|---|---|
| `rules` | `format`, `world_seed`, calendar, physics overrides, climate settings, lifespan, `children: {active, dial}`, ages, packs and packs off, shelter levels, `memory.kept`, `runs_set_nights`; the wild's switches (`knobs`, `kinds_off`, `runs_off`, `resident_fish`, `history_years`, `legend_scale`, `methods_known`) | stated |
| the land's arrays | `grid.json` (the grid; each array's dtype, unit and code table) and `cells.npz` (height, water, soil, temperature, rain, rivers, springs), SI units | land |
| the places' arrays | `places/cells.npz`: each cell's parcel and area, the settled cover and ecosystem | places |

No key is named `on`, `off`, `yes` or `no` (YAML reads them as booleans: today's `children: {on: true}` loads as `{True: True}`).

### 3.2 The world's things

| Record | places | ecology | people | holdings | work | minds |
|---|---|---|---|---|---|---|
| **place** | name, text, unexplored, xy, elevation, rain | | | | | |
| **parcel** | place, name, cover, size, side, height, adjacency, text, terrain, soil, ground, ecosystem, land properties, base fertility, spring, water body, minerals (quarry, seam, brine) | trees, young growth, dead wood, grass, plants, game, willow, shallows | | crop and shares, last crop, fallow, broken ground, fertility moved from the base, fence, works | | |
| **water body** | kind, water type (from the land), parcels | fish (held here, on none of its parcels: [[D2-229 One fish stock per water body|D2-229]]) | | | | |
| **road** | ends, days, track, way, terrain, stretches | | | | | |
| **area** (the wild land's) | cells, summary, links | | | | | |
| **wild** | | the state after the spin-up: populations, sites, legends, runs; the spin-up's history worth keeping | | | | |
| **household** | | | name, place, members, head, rules | livings (its livelihood rows) | | |
| **person** | | | name, sex, born, parents, partner, household, role, born line, widowed of, starting place (optional), frailty, attack, defence, pregnancy, gap, wounds, hunger | | knows (every method; the load adds none), aware of, livelihood and livelihoods, crafts first, trade, concerns, aim, band, specialism, apprentice; carries (coin, food, tools, gear) | kept lines (founders' lines, customs, family lore), places, hidden ways and things known, relations, memories, interests, notes, pinned |
| **building** | | | | parcel, name, structure, tier, rooms, fittings, condition, door, crew, sections, unfinished work, inscriptions, description; its store's goods (hens included); household (until [[QA-18 Where the line is for what the engine may know about a society|QA-18]], §10) | keeper | |
| **herd** | | | | parcel, home, kind, cows, oxen, bulls, young, in milk; household (until [[QA-18 Where the line is for what the engine may know about a society|QA-18]]) | keeper | |
| **thing** (lying on a parcel or road) | | | | kind, where, goods, wear, hidden, age, of | | |
| **claim** | | | | thing, claimant, rights, grounds, since: every claim, a feud's disputed claim included | | |
| **agreement** | | | | parties, legs, status: every seeded debt | | |
| **the dead** (`tree`) | | | the genealogy | | | |
| **history** (owned by row) | | | foundings, births, marriages, deaths | feuds, debts | | |

**One shape for goods.** A store, a thing and what a person carries hold goods in one declared sub-schema
(`{goods: {item: amount}, wear, pieces}`, today's container shape), so a conservation check sums one shape.

**Each fact once:** a holder only as a claim; fish only on the water body; customs only as kept lines (a pinned custom is
rendered by minds); a parcel's base fertility in places, its moved fertility in its farming
fields.

## 4. The stages

```
statement ─► land ─► places ─► ecology ─► people ─► holdings ─► work ─► minds ─► the gate
```

| Stage | Reads (declared) | Writes | Why here |
|---|---|---|---|
| land | the statement | the land's arrays | first |
| places | land | places, parcels' place fields, water bodies, roads, areas, the places' arrays; in `gen/`, the plan (site cells; households planned with surname, place and size) | needs the land |
| ecology | land, places, rules, `world_seed` | parcels' living stocks, water bodies' fish, the wild | the history reads no holdings (settled areas only); every later stage reads the stocks, and the methods each household knows by its land come from here, so no stage builds an engine world to learn them |
| people | the places plan, rules, `world_seed` | households (but livings), people's body and kin fields, the dead, history's family rows | needs only each household's place and size, which the plan holds |
| holdings | places, ecology, people | households' livings, parcels' farming fields, buildings, herds, things, claims, agreements, history's feud and debt rows | feuds and debts are about property, so the stage that makes claims and agreements draws them |
| work | everything before | people's work fields and what each carries; keepers | the fill needs the people and their holdings |
| minds | everything before | people's minds fields | last, so an arm on lines, customs, lore or ways rebuilds only this |
| the gate | the whole world | nothing: keeps the build or refuses it | |

**Holdings bars a living inside its own draw.** The two checks that bar a living today need no person's knowledge: a living's fit
to the land (P3, `gate_check.py:72-84`) and its inputs within a day (M1, over the crafts of the household's own livelihood rows,
`gates.py:176-190, 279-286`); today only these bar (`society.py:500-502`). Holdings applies them to its draw, redraws inside its
rounds, keeps the round with the fewest refusals, and writes it. Work fills from the holdings as written. The gate after minds
refuses the build and sends nothing back.

This changes [[DV-13 The society is made in two stages|DV-13]]'s clause "the run gate, whose refusal of a living goes back to holdings" ([[QV-25 The world format|QV-25]]). It is measured before it is
decided (§9 step 1): if a check that should bar a living needs a person's knowledge, holdings and work are one stage, `economy`,
and an arm that varies work on fixed holdings is given up.

**Relations and memories are written by minds from the world:** "your wife" from the partner field, bad blood from a feud's
claim and history row, "you owe them" from an agreement. Today the people build writes them, and the generated path drops the
debts' agreements and the feuds' claims behind them (`landgen/write.py:617-618`; [[OV-27 Fix two faults found in the second schema review|OV-27]]).

**What a person carries is work's,** coin and tools included, from the household's livings. The `lines` form (planned crafts,
tools and coin per household) is retired: its place and size are the places plan, its kit is work's.

## 5. What the generator keeps for itself

`gen/` holds the generator's working data that is not a world fact and that a build started at a later stage needs: the places
plan (each place's site cell and kind; the households planned with surname, place and size). Each item is declared with the
stage that writes it and the stage that reads it. A test fails if anything in `gen/` is a world fact (a field some engine reader
would want), if the load reads `gen/` or a report, or if a stage reads a report.

Each stage's report (checks, measures, what it drew and why) is output only, for people and the viewer.

## 6. Stored and derived

- **Stored:** every amount the world starts with: each stock's `S` and `K` (and the willow's `K0`), the wild state, the bodies'
  draws, every person's knowledge and lines.
- **Derived at load:** structure and rates only: a building's size from its rooms and fittings, a person's stage from `born`, a
  herd's head count, a building's or herd's place from its parcel, two-way adjacency, container ids, the state's runtime
  scaffolding, and each stock's growth rate and renewal (`r`, `renewal`) from its kind and the world's physics. Today's stock
  records carry `r` and growth reads it from them (`forests.py:36-46`, `renewal.py:38-97`); the load attaches it.
- **Why stored:** one implementation of each stock, read by holdings and the capacity model from the world without building an
  engine world (today the capacity model lays woods with a 24-day year, the engine with four seasons' length:
  `capacity/interface.py:69`, `world.py:1060`; [[OV-27 Fix two faults found in the second schema review|OV-27]]); a world that can be read and checked before a run; an id that is the
  content.
- **Test worlds:** the engine's tests build small worlds from dicts (117 sites). They are the engine's test fixtures, not a
  world form. Such a world still needs stocks. `world_format.default_ecology(world)` lays the woods,
  grass, willow and shallows (no history) for a test to call; a wild-off world needs it too (the willow is unconditional,
  `world.py:1296`). Not yet sized: how many of the 117 test sites need it (§9 step 3 counts them).

## 7. Ids, seeds, versions, forms, validation

- **Ids:** readable, unique in the world, never a position or a cell index: a stated thing by its stated name, slugged; a made
  thing by kind and parent, then a name or a number in content order (`holt.lucas`, `holt.house`, `northby.field-2`). A number may
  move when a parcel is added; that is accepted because a rebuild keeps the stages before it, ids included. Ids are not promised
  across rebuilds under new code ([[DR-1 Substitute, don't layer|DR-1]]).
- **Seeds:** `world_seed` (in `rules`) keys the world's draws; `run_seed` (the run) keys the run's. Each stage draws from
  (`world_seed`, its name, its `variant` if the statement gives one), so another society on the same land is a new `variant` of
  people onward, not a new seed that would also mean a new land. `--seed` sets only `run_seed`.
- **Versions ([[DV-18 Three versions are always kept and recorded with every built world…|DV-18]]):** the format's version is the core's and each fragment's, MAJOR.MINOR (principle 9); the manifest records
  them, the generator's hash and release and each layer's hash; the run records the engine's hash, the world's id and format
  versions, and both seeds. A world loads when its core and each fragment it holds share the engine's major and are at or below
  its minor.
- **One form:** a built world is a directory: `rules.yaml`, the arrays, `stages/<stage>.json` (each holding exactly the fields
  that stage writes, keyed by table and id), `edits/`, and its provenance. `world_format.load(path)` reads it and returns the
  validated records, edits applied. A person shapes a world by a statement's pins or by an edit, never by writing the file.
- **Units:** engine units everywhere but the land's arrays (SI, declared). The renames (`systems` for `packs` among them) and
  `_unit` are deleted. The 53 world files under `cybertron2/specs/` (hand-written scenarios such as Combe and Wenbridge, and
  worlds written by `make_*.py` scripts) are moved once into built worlds, their content kept as a stated layer, so the
  experiments that used them keep their worlds; rebuilding any of them from a statement with pins is a new world ([[QV-28 The 53 world files under cybertron2specs|QV-28]]).
- **Validation at the doors:** `world_format.load`, a run's start, the generator's end and every writer, the statement, the test
  over every world. Not in `World.__init__`, which tests, resume, the viewer on old runs and the generator call with worlds that
  are not finished files. Resume and the viewer check the version and the world's id.
- **The gate is the build's:** it runs at the generator's end, on the statement's words (the minds stage's `lines: off` arm
  included); a pinned or edited world is gated as any other, and an edit after the gate is gated again. A run's start validates and checks the version and id;
  it does not run the generator's design checks again, so no world key has to say how the world was made.

## 8. Rebuilding from a stage

Built today ([[DV-7 The built world is split into one layer file per generator stage|DV-7]]): `python -m cybertron2.landgen --from WORLD --start STAGE [--layer STAGE=FILE]`.
- **What can be varied:** a stage and everything after it, on the stages before it, kept with their ids: another society on the
  same land (start at people); another ecology on the same places (start at ecology, or give an edited ecology layer; everything
  after is rebuilt, since it reads the stocks); other founders' lines, customs or lore on the same people and holdings (start at
  minds). Arch's society swap (`architecture_society.md` §1) is the first of these.
- **Pins and edits on a rebuild:** an edit is replayed after its stage; it is kept if what it names still exists and refused by
  name if not, so a rebuild never drops an edit silently.
- **What cannot:** keeping a later stage while changing one it reads. Each layer's hash covers its declared reads, so a change
  rebuilds only the stages that read what changed (a `physics.labour` arm leaves the ecology).

## 9. Order of work

Arch restructures the engine on one long-lived branch ([[DA-18 The engine's restructure is built on one long-lived branch|DA-18]]), and no one else works on the engine meanwhile.

0. **On Zach's answer to [[QV-25 The world format|QV-25]]:** PR #25 split first ([[OV-25 Split PR 25 before any merge|OV-25]]), so this is not built on the prototypes' dumps.
1. **Measure the bars:** on five generated worlds (fen with islands, twin bays, highlands, inlets, gates), the livings barred by
   P3 and M1 from the households' rows against those today's full gate bars, and the end refusals (M2, M6, P1, P2) both ways. It
   decides two stages or one.
2. **Agree the records and their writers with arch and 37.4** in one pass (37.4 for the wild state's shape, which [[D4-100 The world record's shape is declared and versioned|D4-100]] declares
   only by name today).
3. **c2viz builds, from arch's branch, with no engine code:** the field tables (from today's reads: the first review's survey,
   walked again), the schema module by feature, `world_format.load`, validation and its test, the move of the 53 files into built
   worlds ([[QV-28 The 53 world files under cybertron2specs|QV-28]]), `default_ecology` (counting the test sites that need it), and the generator writing its layers by field in §4's order.
4. **Arch, at the same time:** `World` built from `world_format.load`; the old loader, renames, `_unit` and the load's generation
   deleted; the migrated files committed. Nothing converts the new format back to today's file.
5. **Then** the range tool ([[WV-11 The ensemble tool|WV-11]]) and the rest of the lean build go on against the format.

## 10. What waits on others, and what is open

- **Waits on arch:** where claims and agreements sit in the society ([[QA-18 Where the line is for what the engine may know about a society|QA-18]]; [[DA-17 Society is separate from physics|DA-17]]), and so whether a building's and herd's
  `household` field goes for a claim alone. Several readers use it today (`seed_houses`, `world.py:1199-1205`; the gate; the fill;
  the people build). Until then it stays, written by holdings.
- **Waits on 37.4:** the wild state's fields, declared once in the engine's schema and named here.
- **Not checked:** whether the ecology's spin-up reads scripted weather or `cold_days` (if so, they are also the ecology stage's
  declared reads); a world's size and load time with every stock stored.
- **For Zach:** [[QV-25 The world format|QV-25]] (this design, with the change to [[DV-13 The society is made in two stages|DV-13]] after the measurement); [[QV-27 Whether the world format groups each person|QV-27]] (whole records with field ownership,
  as written here); the stage order against [[DA-11 World generation is a pipeline of stages|DA-11]]'s list (ecology after places, not before); [[OV-27 Fix two faults found in the second schema review|OV-27]] (the two faults found).

## Why

Zach asked for the schema first ([[DV-17 Schema first|DV-17]]) and for the three versions ([[DV-18 Three versions are always kept and recorded with every built world…|DV-18]]). The undeclared format has let stages rewrite each
other's work, a report carry one stage's input to another, the load invent content that the generator then rebuilds an engine
world to learn, a stored world the engine cannot load, and a world id that changes with the cast.

## Alternatives considered

- **Declare today's file and mend it** (the first drafts, §1 to §5 of `drafts_to_9dec.md`). Quicker to a test; enshrines the
  accidents (whole-part rewrites, `holder` beside claims, units scaled at load) only to delete them later. Rejected under [[DR-1 Substitute, don't layer|DR-1]].
- **Records spread across sections by aspect** (a person in `kin`, `bodies`, `work`, `minds`; drafts §6.2). Gives one writer a
  section but splits each thing for every reader, and needed a router for hand files. Rejected for whole records with field
  ownership ([[QV-27 Whether the world format groups each person|QV-27]]).
- **One section a feature file.** Ties the format's layout to arch's files, which are still being cut. Rejected for whole records
  whose fields are declared by feature fragments.
- **A hand-written world form** (the first nine principles, 9 Dec: a test or scenario as one readable YAML of whole records,
  built through the stages). A second form to keep valid for worlds too complex to write by hand. Rejected after Zach (9 Dec)
  for pins and edits on generated worlds.
- **One format number for everything** (`rules.format`, as [[D4-100 The world record's shape is declared and versioned|D4-100]] numbers the run's state). Every feature's change moves every
  world. Rejected for the core and each fragment, MAJOR.MINOR.
- **Validation in `World.__init__`.** Breaks resume, the viewer on old runs, the generator's unfinished worlds and the tests.
- **Stocks derived at load.** Two implementations (the engine and the capacity model already disagree) and an id that is not the
  content. Rejected for stored amounts with derived rates.
- **The work stage re-running holdings,** or holdings running the fill as a check: a second writer, or one stage under two names.
  Rejected for the bars in holdings' own draw, or one stage if the measurement says so.
- **Working data passed between stages in `gen/`** (the people's ties, holdings' purse; drafts §6.2). The report's fault under
  another name. Rejected: the stage that decides a fact writes it in the world.
- **`01_world_format.md`** (files by stage, legacy ids, a compile to today's file). Its entity split by id, rasters, manifest and
  run record are kept; the compile and the legacy fields are not ([[DR-1 Substitute, don't layer|DR-1]], [[DV-5 The generator is rebuilt now, lean|DV-5]]).

## History

- **9 Dec 2026:** first written, after Zach asked why the format had no schema: today's file declared and mended.
- **9 Dec 2026:** revised after an independent review (`fable_review.md`): the world read through the run, the run settings split,
  validation at the doors, the clean-up of 44 of 53 files, two seeds, declared reads and writes.
- **9 Dec 2026:** the target shape added ([[QV-25 The world format|QV-25]]) after Zach asked what the ideal schema would be and how 01 stands; revised
  against neon's critique (pasted by Zach, [[DV-9 Text Zach pastes from another model|DV-9]]), a second review (`fable_review_2.md`) and neon's final notes.
- **9 Dec 2026:** Zach asked whether spreading a person across sections had been decided (it had not), then which other
  criticisms had been patched rather than solved; an audit found five (drafts §6.11).
- **9 Dec 2026:** three principles changed after Zach: "Did u just rule out things that record how the world was made? was
  provenance and details about generation not something I explicitly asked for?" (it was: [[DV-5 The generator is rebuilt now, lean|DV-5]]); "I don't think they need to be
  that writeable by hand ... enough of a hand to pin and edit, but if they are complex enough it probably makes sense I would only
  use [worlds] outputted by the generator"; "I don't think we should tie format as strongly ... one of the core redesigns is
  allowing things to be built quickly, extensibility ... maybe it just means sub versions e.g 1.1 rather than 2.0". Principle 1
  now makes provenance a required part of a built world (the attempts log, decided in [[DV-5 The generator is rebuilt now, lean|DV-5]], had been left out of the making's
  list); 2 resolves names against the engine's registries at load and assembles the format from feature fragments; 8 is pins and
  edits, the hand-written form dropped; 9 versions the core and each fragment MAJOR.MINOR. §2, §3, §6, §7, §8 and §9 follow.
- **9 Dec 2026:** the principles redone after Zach asked what they should be: derived from what the format is for, each with what
  it rules out (nine, against seven before). Added: the engine's terms (2), declared and refused (3, lost from the drafts' first
  §0), every difference has a stated cause (6), small worlds by hand through the same path (8). The first set's "three things
  apart" is a consequence of 1; "stages talk only through the world" widened to every reader (7); "versioned, validated,
  migrated" split into 3 and 9; "whole records" and "one writer" separated into 5 and 4.
- **9 Dec 2026: rewritten as one design** at Zach's word ("fix those in the design, then show me the whole thing"): whole records
  with field ownership; no stage-to-stage channel in `gen/` (feuds and debts drawn by holdings, relations and memories by minds,
  what a person carries by work, `lines` retired); `skills.depth` gone, the gate kept to the build; the bars inside holdings' draw
  stated as the design, measured before deciding; the test-world ecology named and to be counted; the ids' renumbering accepted
  with its reason. The drafts, §1 to §6.11, moved whole to `drafts_to_9dec.md`.

## Sources

- Code: `cybertron2/world_format/__init__.py`; `landgen/write.py`, `society.py`, `layers.py`, `statement.py`, `gate_check.py`,
  `gates.py`; `peoplegen/world.py`; `engine/world.py`, `run.py`, `generate.py`, `forests.py`, `renewal.py`, `wild.py`,
  `waters.py`; `capacity/interface.py`; `engine/schema.py` ([[D4-100 The world record's shape is declared and versioned|D4-100]]).
- Reviews and drafts: `docs/review/37_growth/02zzzq_pipeline/world_schema/` (`fable_review.md`, `fable_review_2.md`,
  `drafts_to_9dec.md`, the walks); `design/01_world_format.md`, `02_statement.md`, `03`, `06`, `08`, `09`.
- Proposals: `world_as_built.md`, `architecture_overhaul.md`, `architecture_society.md`.
- Decisions and records: [[DV-5 The generator is rebuilt now, lean|DV-5]], [[DV-7 The built world is split into one layer file per generator stage|DV-7]], [[DV-13 The society is made in two stages|DV-13]], [[DV-15 The minds stage reads its own words in the statement, under…|DV-15]], [[DV-16 The generator may simulate an economy|DV-16]], [[DV-17 Schema first|DV-17]], [[DV-18 Three versions are always kept and recorded with every built world…|DV-18]], [[DA-11 World generation is a pipeline of stages|DA-11]], [[DA-17 Society is separate from physics|DA-17]], [[DA-18 The engine's restructure is built on one long-lived branch|DA-18]], [[DR-1 Substitute, don't layer|DR-1]], [[D2-229 One fish stock per water body|D2-229]], [[D4-100 The world record's shape is declared and versioned|D4-100]], [[CA-2 The generator redesign's proposal|CA-2]], [[QA-18 Where the line is for what the engine may know about a society|QA-18]],
  [[QV-24 The world format schema, revised after review|QV-24]], [[QV-25 The world format|QV-25]], [[QV-27 Whether the world format groups each person|QV-27]], [[OV-25 Split PR 25 before any merge|OV-25]], [[OV-27 Fix two faults found in the second schema review|OV-27]].
