---
id: docs/cybertron2/proposals/world_as_built.md
kind: proposal
updated: "2026-12-09"
---
# Proposal: a world as a built artefact: what a world is, how it is stored, and the pipeline that makes it

*proposal · partly accepted: DV-5 (the lean rebuild; the orchestrator and backward repair not taken) · `docs/cybertron2/proposals/world_as_built.md`*

> a world as a built artefact: the statement kept, a built world complete at day 0 and hashed, the cells as the base space, natural features as records, stages that own their layers under a thin orchestrator, the engine only reading it


**Status:** partly accepted: [[DV-5 The generator is rebuilt now, lean|DV-5]] (8 Dec 2026) and [[DV-18 Three versions are always kept and recorded with every built world…|DV-18]] (9 Dec 2026: §2.4's three versions, kept and recorded with every built world and run): the lean rebuild (deterministic, the built world as a directory, the statement
validated, stages forward; no byte-identity gate). The orchestrator, the definitions hash and cross-stage repair are not taken
(design/09 §5). **Owner:** the c2viz session, at Zach's request ([[WV-6 The generator redesign|WV-6]], the
generator redesign). The land and its stages would be built by 37.2; the load and the state by 37.4; both named on any merge
([[D2-237 Code changes live under a thread|D2-237]]). **Research:** `docs/review/37_growth/02zzzq_pipeline/` (`README.md`, `survey.md`, `research/`).

**Folds in, without overriding:** the generation redesign's frame (generation_redesign.md, [[Q-45 The generation redesign|Q-45]]), fill and repair
(generator_fill_repair.md, [[WV-4 The land generator redesigned, scoped|WV-4]], [[QV-6 What the world generator is for|QV-6]] to [[QV-10 Whether every person is meant to set wicker traps at known once a…|QV-10]]), the land kept with each world (land_kept.md, [[W-25 Keeping each world's full 150 m land with it|W-25]]), fish seeded at a world's
making ([[OV-6 Seed each water body's resident fish at a world's making in the wild…|OV-6]]), and the engine's seams (feature_packages.md, [[D2-244 The engine's reworking into feature packages|D2-244]]). Where this proposal touches a choice those make, it says so
and leaves the choice to them.

## Summary

Zach (8 Dec): "Is there anything about how a world is currently stored that we would want to redesign at this point?"

**Yes, and most of the redesign is already decided.** [[D2-173 The generator fills in around what a world file gives|D2-173]] asked for "a complete world file, frozen with the run"; [[D2-174 A world under the graph|D2-174]] for the
cells "kept as the ground truth, and nodes, parcels and roads derived from it"; [[D2-208 The world keeps the land it runs on|D2-208]] for the land "loaded by the engine at build,
and the run's changes to the land kept on top of it"; [[D2-229 One fish stock per water body|D2-229]] for the water body to hold its stock. What was built instead followed
[[D2-177 The generator's first stage writes today's world format plus the…|D2-177]], a rule for the generator's first stage ("today's world format plus the mesh, with no engine change") that became the
contract by default. So today a world is a recipe in the hand-written format, the land is an optional side file the engine never
reads, a lake is never an object, and the world is finished by 18 scripts and by the engine at load.

The proposal, in one line: **a world is made by stages that each own one layer, into one built artefact that is complete at day 0,
self-describing and hashed; the engine only reads it; the statement that asked for it is kept beside it, and a world is rebuilt
from its statement, never patched.**

Ten principles (§1), the artefacts (§2), identity and grain (§3), the stages (§4) and their contract (§5), the orchestrator (§6),
the engine side (§7), hand-made worlds and the scripts (§8), four cases worked through (§9), an order of work in which each step is
useful alone (§10), and the decisions it needs (§11).

## 1. Principles

1. **Two artefacts: the statement and the built world** ([[D2-173 The generator fills in around what a world file gives|D2-173]]; every surveyed generator that changes its code stores both,
   research 05 §1). The statement is what an author asks for, kept verbatim. The built world is what was made from it, complete and
   frozen. A run names its built world by hash. Nothing is reproduced by regenerating ([[D2-208 The world keeps the land it runs on|D2-208]]; regenerating Eelmouth at its own commit
   already gives different land: research 02 §3.3).
2. **The built world is complete at day 0.** Everything a run starts from is in it: the land, natural features and their stocks,
   the ecology after its history, places, households, holdings, people and their past, livelihoods and what each person knows, the
   climate. Loading is a pure read: no stage of generation lives in `World.__init__` ([[D2-173 The generator fills in around what a world file gives|D2-173]]; research 02 §1.4: 13 of Eelmouth's 18
   stock kinds are made at load today).
3. **One land, and the cells are its source** ([[D2-174 A world under the graph|D2-174]], [[D2-208 The world keeps the land it runs on|D2-208]], [[D2-222 The environment's places|D2-222]]). Places, parcels, the wild layer's areas, water bodies and
   roads are stored as groupings of cells, each with a stable id. Nothing spatial exists only as a summary.
4. **Natural features are records that own their facts and stocks.** A lake, a reach, a fen, the sea's edge, a wood, a spring, a
   seam: an id, its cells, its physical facts (a lake's area, level, depth, sill, inflow and outlet), and its stocks. Parcels and
   areas point at it; nothing sums parcels to make it ([[D2-229 One fish stock per water body|D2-229]], generalised).
5. **Each fact has one owning stage and one stored place.** A stage writes its layer once; later stages read it and never edit it.
   A later stage that needs an earlier fact changed asks its owner (§6), so the world that is checked is the world that runs.
6. **Intent and consequence both stored, and rebuilding is the answer to change.** The statement holds intent ("this household
   traps", "a lake of 3 km² here"); the built world holds consequences (who holds which traps, the lake's cells and fish). When the
   engine's rules change, a world in use is **rebuilt from its statement** under the new code, giving a new built world with a new
   hash; old runs keep the old one. (The trap failure, [[Q-100 Old water worlds|Q-100]], is the case: the file froze who held what with no intent and no version,
   so an engine change broke it silently; Eelmouth, built from livelihood rows, carried the change. Research 03 Fable §6.1.)
7. **Self-describing.** The built world carries its format version, the hashes of its statement, its definitions and its land, the
   code commit, each stage's status and variant, and a report of what was pinned, drawn, repaired, refused, waived and retried.
8. **One set of definitions**, read by generator and engine alike, and bound to the world by hash (Dwarf Fortress's raws copied
   into the world, Factorio's prototype versions in the save: research 05 A7). Today the generator keeps its own trades, per-unit
   stocks, heat rule and capacity models beside the engine's.
9. **Hand-made worlds through the same door.** A hand-written layer is a stage's "by hand" variant; the stages after it run on it as
   on any other ([[D4-22 The landscape is generated physical-first|D4-22]]: "every layer overridable by hand"). A world with no land says so, and each land-reading system has a declared
   rule for it.
10. **General, not fitted.** A failed check is evidence ([[DV-4 A failed check is evidence|DV-4]]); a stage's check is not loosened to pass a world; seed loops are
    replaced by repair and their tries recorded; the generator's range across seeds is measured, not one world at a time (research
    05 M1, M2).

## 2. The artefacts

### 2.1 The statement

What an author writes, and all of it (today `generate:` is dropped from the output, `landgen/write.py:430`). In named parts:

| Part | Holds | Today |
|---|---|---|
| `setting` | extent, cell size, configuration, the envelope's climate type, seed, richness if [[Q-45 The generation redesign|Q-45]] decision 2 is taken | `generate:` defaults and `vocab.DEFAULTS` |
| `features` | natural features asked for, as outcomes: "a lake of about 3 km² within 2 km of Meresby", "a big river through the south", "copper in the hills" | macro primitives (a bowl to dig, not a lake to hold) |
| `places` | each place with what it must, should and may have (musts, aims, leans: fill and repair §3, [[QV-8 Whether a place is stated by its livelihoods|QV-8]]), and links between places | pins (`at`, `on`, `has`, ...) |
| `society` | the present population as an input or a mix (generation_redesign §4.3), households' livelihoods where stated, history span | `lines`, `bounds`, `sim`, `population:` |
| `packs` | which features of the engine this world holds | `packs`, `packs_off` |
| `layers` | any layer given by hand (§8): nodes and parcels, a household, a person, a stock | the whole hand-written file |
| `overrides` | typed, targeted changes applied at the stage that owns the data, before its checks: "this lake's fish ×0.5", "no smith in Northby" | the 18 scripts |
| `checks` | design checks required or waived, each with its reason ([[D2-180 The generator's checks in two kinds|D2-180]], [[D2-270 Household skills|D2-270]]) | `require`, `warn_only`, `allow` |

Run settings (days, the cast, view, prompts, memory, bots) are **not** part of a world: they go in the run's own settings, so a
world can be run under several casts and a cast is not written on each person (`engine/generate.py:410-414` today).

`base:` merges stay as a way to write statements, resolved before stage 0 (§4), so a variant's built world never changes when its
base is edited: it changes when it is rebuilt.

### 2.2 The built world

A directory, named by its content hash, never edited after it is written:

| File | Holds | Written by |
|---|---|---|
| `manifest.json` | format version; hashes of statement, definitions, land and every layer; code commit; for each stage its variant, status (`done`, `by hand`, `absent: reason`), input hashes and keys | orchestrator |
| `statement.yaml` | the resolved statement, verbatim | stage 0 |
| `land/cells.npz` | every field any stage or the engine reads, at the cell grain: height, the filled water surface, sea, flow direction and accumulation, river class and discharge, depth, texture, wetness, fertility, rain, temperature, ore, natural and settled cover, ecosystem; categorical fields as integer codes with their tables; `float32` | land |
| `land/features.json` | natural features (§1.4) with their cells and facts, and links (a reach's downstream, a lake's outlet) | features |
| `places.json` | nodes (id, name, xy, cells), parcels (id, node, cells, cover, derived fields), the wild layer's areas (home, ring, block as cell groupings), roads (path cells, days, stretches, fords), and adjacency derived from cells, with any link that is not touching named and flagged | settlement |
| `climate.json` | the region's climate and each place's profile ([[D2-220 The weather takes each place's climate from the generated land|D2-220]]) | climate |
| `society.json` | households, buildings, herds, stores, gear, holdings, claims | holdings |
| `people.json` | persons, the family tree, the past as dated events | people |
| `livelihoods.json` | each household's rows, each person's crafts, what each knows of kin, places and ways (research 05 M9) | livelihoods and knowledge |
| `ecology.json` | the day-0 populations by area and by water body, sites, runs, legends, and the history as events | ecology |
| `report.json` | per stage: checks with their kind ([[D2-180 The generator's checks in two kinds|D2-180]]), every pin met, repaired, refused or waived, tries and their reasons, the measures that describe the world | orchestrator |
| `world.yaml` | today's world format, compiled from the layers, for the engine as it is until §7 is built | compile |

Two measures of size: today's cells file is 6.8 to 7.4 MB as `float64` with string arrays (research 01 §2.2, 02 §4.1); as `float32`
with codes it should be about a third of that (inferred, not measured). The layers are small.

**Where it lives** ([[W-25 Keeping each world's full 150 m land with it|W-25]]'s open question). Built worlds are stored outside git, content-addressed (the run dataset or a world store
beside it); git holds statements, and a short list of "golden" worlds whose hashes a test checks (research 05 M3). Today's
`.gitignore` comment ("the fine land is remade exactly from the seed") is withdrawn.

### 2.3 The run

A run names its built world by hash and keeps a copy (or a reference the exchange can resolve) with its journal, as `keep_land`
does for the cells today. The engine loads the built world, holds the land read-only outside `World.s` (so it is not in every
checkpoint: 33 to 94 KB of static land summary is today, research 02 §0.5), and keeps the run's changes on top of it as primitives
([[D2-208 The world keeps the land it runs on|D2-208]]). A different land on resume or replay is refused (land_kept.md item 4).

### 2.4 Provenance and versions (added 8 Dec, Zach's question)

**What a run keeps today** (`engine/journal.py:57-66, 183-196`, in `run.db`'s `meta`): the git commit, a dirty flag and the diff's
hash, a hash of every module under `cybertron2/` and one over all of them (`code_sha`), an `engine-runs-*` tag if one exists (none
does yet: stable_engine_for_runs.md), Python's version, the frozen data tables, the resolved spec and seed, and `WORLD_SCHEMA`. The
day-0 state is in the first checkpoint. So a run records the code it **ran** under well.

**What it cannot say:** the code the world was **made** under. The world file holds only `generated: {by, seed, configuration}`
(`landgen/write.py:431`): no commit, no generator version, no statement, no land hash. And `code_sha` covers the generator's modules
too, so a change to `landgen/` alone marks every resume as "the code has changed" though the engine did not.

**Three versions, kept apart:**

| Version | Of | How it is set | Checked where |
|---|---|---|---|
| world format | the built world's shape (the contract) | a number, bumped by hand with a migration or a refusal | at load: unknown is refused |
| generator | the code that made the world | a hash per stage over its own modules (automatic), and a generator release number bumped when a golden world's hash changes, with a line saying why | recorded in the manifest; the cache keys on the stage hashes |
| engine | the code that runs it | `code_sha` over the engine's modules only, and the `engine-runs-*` tag ([[W-111 Priority thread a|W-111]]) | recorded in the run; resume compares it |

The definitions (§1.8) are shared, so their hash is in both the world's manifest and the run, and a mismatch between them is the one
compatibility check that matters at load besides the format version. The run records the built world's hash and copies its
manifest, so one file answers "made by what, run by what".

The golden worlds (§2.2) give the release number its meaning: a change to the generator that moves no golden hash needs no bump; one
that does fails the test until the number is bumped and the reason written.

### 2.5 The generator as its own package (added 8 Dec, Zach's question)

Zach (8 Dec): "the generator should properly be pulled out from the engine, with just shared schema for the input / output, and
really is a separate ... piece of software in the same repo". Proposed: three packages in this repository, with imports in one
direction only, enforced by a test.

| Package | Holds | May import |
|---|---|---|
| shared (`cybertron2/world_format/` or similar) | the world format and its version; the definitions (items, techniques, trades, covers, fittings: today `engine/data.py`); the quantitative models both sides use (capacity, yields, heat, stocks per unit: one model per quantity, [[D4-102 Carrying capacity is measured, by level, from the engine's own rules|D4-102]]) | nothing of the others |
| generator (`landgen`, `peoplegen`, `wild/`, the stages, the orchestrator) | the stages of §4; the run gate as stage 9 | shared; the engine only through its public load call, in stage 9's check that the built world loads |
| engine | load, state, verbs, processes, the run | shared; never the generator |

A schema alone is not enough to share: the generator must check a world against the engine's rules (can these people live here, can
they do their work), so the definitions and the models those checks use are shared too. Without that the generator either keeps its
own copies (five capacity models and three heat rules today) or imports the engine.

**Today the dependence runs both ways:** 9 of 29 modules in `landgen` and `peoplegen` import the engine (its data, `World`,
`generate`, `capacity`, `livelihoods`, `knowledge`, `packs`); 4 of them build an engine `World` to learn what their own output holds;
the engine imports the generator twice (`run.py:847`, the gate; `generate.py:206`, the backward people build); and generation lives
inside the engine (`engine/generate.py`'s forward people, `founders.py`, `livelihoods.fill`, the stocks made in `World.__init__`).

**A tension with feature packages** ([[D2-244 The engine's reworking into feature packages|D2-244]], feature_packages.md): that cut is by feature (a pack holds its data, verbs, signs and
processes); this one is by phase (making a world, running one). Both hold if a pack's folder has a generation part and an engine part,
each importing only shared, and the generator discovers each pack's generation step (§4, Packs). The two cuts should be designed
together, not one after the other.

**Not a git submodule:** the definitions change with both sides, often in one commit; a submodule would split those commits. The
generator is versioned on its own by §2.4's stage hashes and release number, which need no separate repository.

### 2.6 The creation record (added 8 Dec, Zach's question)

Zach (8 Dec): "I didn't just mean provenance, but also a record of the creation, like how many worlds were explored, rejected, etc.
whatever is relevant from the generation fill and explore process". Provenance (§2.4) says what code made a world; the creation
record says **how it came to be this world and not another**. It is the generator's journal, as `run.db` is the run's.

**Today nothing of this is kept.** The seed loops (`make_water_worlds.py:515`, `make_wild_region.py:319`, `make_nutrition_runs.py:265`)
print each refused seed to the terminal and write the first world that passes; the kept world says nothing of the others.
`make_water_worlds.py` also drops seeds whose world passed every check but missed the script's own wish (`ok()`: a lake of at least
1 km² at home) without printing anything. That is selection on the very measure a run then studies (research 05 M1). fill and
repair already asks for a report "always written, refused or not" with every repair and every default drawn
(generator_fill_repair.md §8); this places it.

**Two levels, because a refused world has no directory of its own:**

1. **In each built world, `creation.jsonl`** (events in order, small) and its summary in `report.json`:
   - each stage: variant, input hashes, time, cache hit or built;
   - **each fact's origin**: stated, drawn, repaired, by hand or overridden, so a reader can tell what an author asked for from what
     the generator chose (a lake of 3 km² stated, against one that happened to form);
   - **what was explored**: where a stage chose among candidates (sites for a place, livelihoods for a household, a lake's level), how
     many it considered, the measure each scored, and where the chosen one ranked;
   - **each repair**: the failed check and its value, the request, the stage and lever it went to, the value after, rounds used;
   - each override: its target, the value before and after;
   - each check: its kind ([[D2-180 The generator's checks in two kinds|D2-180]]), value, bound, and verdict, including those waived and why;
   - the attempt this world was, of how many (below).
2. **For each statement, an attempts log** (`attempts/<statement hash>.jsonl`, beside the world store): one line per build attempt,
   kept or not: seed or key, generator hash, the stage it reached, the outcome (kept; refused at stage S by check C with the pins in
   conflict; set aside by an outcome filter, with the filter named), and the headline measures (people, food and heat margins, the
   lake's area, the number of repairs). A kept world's manifest points to its line.

Failed attempts are logged by their measures and reasons, not stored whole: under the same generator hash they rebuild exactly from
statement and key (§6's cache), so the record is enough to bring one back.

**What it is for:**
- **Selection is visible.** "Kept at attempt 4 of 10; 3 refused by capacity, 2 set aside for a small lake" tells a reader the world
  is from a conditioned draw, and the attempts log gives the distribution it was drawn from. A finding in a run can then be read
  against the worlds that were not kept.
- **Generator faults show across builds.** A stage that misses its outcome in 40% of attempts is a fault in its model, not bad luck
  ([[DV-4 A failed check is evidence|DV-4]]: a failed check is evidence). The attempts logs of many statements are the generator's range report (research 05 M2).
- **Repair replaces seed loops but is not free of selection.** With repair, fewer whole worlds are refused; the choices move inside
  the stages, and that is why the explored candidates and repairs are recorded per world, not only the refusals.
- **A run cites its world's creation.** The run copies the manifest (§2.4), so a report on a run can say which of its world's facts
  were stated and which were drawn or repaired.

## 3. Identity and grain

- **Ids are names, not positions.** A thing the statement names keeps that name as its id. A thing a stage makes takes its id from
  its parent and its key (stage, parent id, a keyed draw), never from the order it was made in. Today parcel ids are the index of a
  group (`settle.py:495`), so a remake renumbered them and 15 tests broke at once (research 03 Opus E3); the people were once keyed
  by a place name a later stage chose ([[W-53 Floodplains in the generator|W-53]]).
- **The cells are the base space** (feature_packages.md §2.6 option a). Each parcel, area, feature and road stores its cells; its
  size, contiguity and adjacency are derived from them and checked. This settles [[Q-50 One grid or several|Q-50]]'s open "how" (closed in triage as "in effect
  answered by [[D2-222 The environment's places|D2-222]]", 02zzr §1 A, without the mapping being chosen) and is what [[D2-208 The world keeps the land it runs on|D2-208]]'s "changes kept on top" needs: a change to a
  place is a change to known cells.
- **Grains by system, one source.** Each system reads the land at its own grain (the parcel for people, the area for the food web,
  about 500 m for routes: land_kept.md open question 1), all derived from the one cell set. No grain is stored as an independent
  copy.
- **Real units in the land, one declared conversion to engine stocks** ([[W-96 Space unified everywhere|W-96]], Zach 23 Nov: "unifying all space everywhere ... This
  is def needed"). A lake's area is in km² and its stock follows by a rule in the definitions, not by a constant in a script.

## 4. The stages

Each stage owns one layer. Variants share one interface (§5). The order below is the default plan; the orchestrator does not
assume it (§6).

| # | Stage | Owns | Reads | Variants | Owner (today's code) |
|---|---|---|---|---|---|
| 0 | Resolve | the resolved statement; the definitions snapshot | statement, `base:` | | orchestrator |
| 1 | Land | cells | setting, features (as control points) | generated (`physical.build`); loaded (a built world's land by hash); by hand (a coarse land drawn under a hand layout, or none) | 37.2 (`landgen/macro.py`, `physical.py`) |
| 2 | Features | water bodies, woods, springs, seams, fords | cells | generated, with outcome primitives (a lake of a stated area on the breached land); by hand | 37.2 (new: the lake stage, [[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] fault 9) |
| 3 | Climate | the region's climate, each place's profile | cells, features | generated; by hand | 37.2 with 37.4 ([[D2-220 The weather takes each place's climate from the generated land|D2-220]], [[Q-56 How the weather should follow each place's climate from the generated…|Q-56]]) |
| 4 | Settlement | nodes, parcels, areas, roads | cells, features, climate, places | sited (today's `settle`); joint fill ([[WV-4 The land generator redesigned, scoped|WV-4]]); by hand | 37.2 (`settle.py`, `roads.py`, `wild/areas.py`) |
| 5 | Holdings | households, buildings, herds, stores, gear | places, society | today's fixed tables; sized to the ground (generation_redesign §4.4); by hand | 37.2 (`write.py:363-429`) |
| 6 | People | persons, tree, past | households, places, society | forward (`tree_forward`); backward (`peoplegen`); by hand | 37.4 and c2viz (`engine/generate.py`, `peoplegen/`) |
| 7 | Livelihoods and knowledge | rows, crafts, knowledge of kin, places and ways | people, holdings, places, definitions | `livelihoods.fill`; the use-stage draw ([[WV-4 The land generator redesigned, scoped|WV-4]] §8.1); by hand | 37.2 (`engine/livelihoods.py`, `founders.py`, `_seed_ways`) |
| 8 | Ecology | day-0 populations, fish per body, runs, shallows, sites, legends, history | features, places, climate, holdings | spun up from the definitions (today's `WL.seed` and `waters.seed`, moved); by hand | 37.4 and 37.2 (`engine/wild.py`, `waters.py`, `wild/`) |
| 9 | Finish | the run gate's verdict; `world.yaml` | everything | | orchestrator with the gate (`landgen/gate_check.py`) |

Notes on the order:
- **Clearing.** Today clearing by settled age happens inside settlement (`settle.py:565`, `ecology.settled`) and overwrites the
  natural cover. Both covers are kept: the natural one in the land, the settled one in the settlement stage's layer (research 01 §3:
  three covers exist and one is saved).
- **Ecology after holdings.** The wild populations need the settled land and the households' take. If the ecology's history should
  shape the settlement (wolves gone a generation ago, woods cleared), that is the one-history question (§11, decision 5).
- **One history** ([[Q-45 The generation redesign|Q-45]], decision 4). If Zach chooses one history, stages 4 to 8 become one stage that owns several layers and
  steps them together over the past (Crusader Kings applies dated history to a static base; Qud draws events first: research 05 §5).
  The artefacts and the contract do not change; only the plan does.
- **Packs.** Each pack that holds world content declares its part of stage 8 (or its own stage) with its inputs, outputs and
  checks: the generation half of feature_packages.md's manifest, kept to [[D2-244 The engine's reworking into feature packages|D2-244]]'s seams.

## 5. The stage contract

A stage is a function of declared inputs:

```
make(statement part, upstream layers (read-only), definitions, keys) -> (layer, findings)
check(layer, upstream layers)                                         -> findings, each refuse | warn | repair request
repair(request) -> (changed layer, findings)                          # only for the levers the stage declares
```

- **Declared inputs and outputs.** Each stage lists the fields it reads and writes. A test then finds fields no one reads and reads
  of fields no one writes (today: node rain and five parcel `land` fields unread; farming's `ground`, the lore's `river_class` and
  `lampreys` read and never written: research 03 Opus A4).
- **Keys.** All randomness is `key(seed, stage, entity, purpose)`: one scheme in place of five (survey §0.6), so adding a stage or
  reordering one shifts nothing else.
- **Pure.** A stage reads nothing global and writes nothing global (`packs.CURRENT`, `founders._NETS` today), and never builds an
  engine `World` to learn what its own output holds (today the generator builds about four a pass).
- **One model per quantity.** A stage that needs capacity, heat or a stock reads the one model in the definitions ([[D4-102 Carrying capacity is measured, by level, from the engine's own rules|D4-102]]), not its
  own copy (five capacity models, three heat rules today).

## 6. The orchestrator

Thin: about the size of one module, with no knowledge of land, people or fish.

1. **Plan:** the stages and each one's variant, from the statement (a layer given by hand selects the "by hand" variant).
2. **Run:** each stage in order; its checks after it; findings to the report.
3. **Repair:** a repair request names the stage that owns the fact and the lever ("features: a lake of at least 2 km² within
   1.5 km of cell r, c"). The orchestrator calls that stage's `repair`, then re-runs the stages downstream of it. Bounded rounds;
   then refusal **by name**, with the pins in conflict ([[D2-173 The generator fills in around what a world file gives|D2-173]], generation_redesign §4.5). No seed loops.
4. **Overrides:** applied at the stage that owns their target, before that stage's checks; an override whose target is missing
   fails loudly (research 05 A5).
5. **Cache:** a stage's output keyed by the hash of its inputs, so twenty people-seeds on one land build the land once (research 05
   M7).
6. **Record:** status, variant, input and output hashes per stage; tries and their reasons; the report; the manifest.
7. **Compile:** `world.yaml` for today's engine.

What it does not do: decide anything about the world. The decision graph of generation_redesign §4.5 lives inside the stages that
use it (people today), with the orchestrator's repair routing between stages.

## 7. The engine side

- **Load is a read.** `World.__init__` keeps format conversion (units, two-way adjacency, road ends, rooms from fittings) and loses
  generation: forest stocks, default grass, plant kinds, shallows, willow, hens, sites, methods by land, the ecology's history and
  water bodies' stocks move to stages 5, 7 and 8. Old worlds without these layers are built through the pipeline once (§8), not
  finished at every load.
- **The land is a read-only object** (`World.land`, land_kept.md step 2), outside `World.s` and its checkpoints, referred to by
  hash. Node `xy`, elevation and rain move there from `w.spec` (today the climate reads `w.spec`, and road headings read state where
  `xy` is never put: a bug found by this research, put to Zach as its own task).
- **Water bodies in the state hold their stock**; parcels on a body point at it; people can act on a body from any place that
  reaches it, not only from a parcel cut from it (the lake world's mere, 38.74). That is an engine change (37.4) and a design
  question (§11, decision 7).
- **Versions.** The world file's format version is read at load; an unknown version is refused; the few renames that remain
  (`RENAMED_TECHNIQUES`, game ×2.5, "hunt" copied to "hunt the wild") become ordered migrations recorded in the manifest, kept only
  for worlds still in use (research 05 A10 and N3). `WORLD_SCHEMA` is read on resume and a mismatch refused or migrated.
- **The ecology's changes as typed primitives**, not whole-state `set_wild` blobs (101 KB of 131 KB of changes in a two-day run:
  research 02 §2.3), so the journal says what happened to the land.
- **Space that changes** (new places, split parcels, works on the land) becomes possible because places are cell groupings, but is
  not part of this proposal: it waits on [[L-33 Growth to towns fixed nodes, faster edges, reach by place|L-33]], [[L-104 MAJOR the descendants benchmark|L-104]], [[L-153 Clearing a plot at a time|L-153]].

Until this side is built, the engine runs on the compiled `world.yaml` (§2.2) and nothing in it changes: the redesign can be built
generator-first, with byte-identical compiled worlds as the proof (§10).

## 8. Hand-made worlds and the 18 scripts

- **A hand-made world** is a statement whose `layers` give nodes, parcels, households or people by hand. The stages it does not give
  still run: livelihoods, knowledge, ecology, the gate. Land under a hand layout is a choice (§11, decision 4): a coarse land drawn
  to fit the layout (land_kept.md open question 3), or an explicit "no land", with each land-reading system's rule for it declared
  (the climate's invented positions from road days, `climate.py:67-104`; the empty wild layer, `wild.py:90-92`).
- **The scripts:**

| Scripts (patch_scripts.md, survey §2) | Become |
|---|---|
| 9 hand-built probes (fishing, wenbridge, takeover, goal, food, harm, violent probes, frontier, plenty) | statements with hand layers; their probes unchanged |
| 5 generate-then-patch (ladder, water worlds, nutrition runs, peoples, wild region) | statements with features, places and overrides; fish from the ecology stage; seed loops gone (tries recorded) |
| 4 load-and-patch (eelmouth, eelmouth_small, runs_models, wild_tests) | statements built on a loaded land; `livelihoods.fill` is stage 7 |
| `make_calibration_worlds.py` | a list of statements, and the generator's range report (research 05 M2) |
| `seed_water_traps.py` | gone: the water worlds rebuilt from their statements |

## 9. Four cases, worked through

**The lake** ([[L-75 The generator's lakes and heat target|L-75]], [[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] fault 9, the tarn, 38.74). Statement: `features: a lake of about 3 km² within 2 km of Meresby`. Stage 2
makes it on the breached land as an outcome: a hollow kept (or deepened locally, if [[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]] allows) to a level, with its sill, area,
depth and outlet; its cells and facts are a feature record. Its check: area within the stated band, else a repair request to stage
1 (a local control point) or a refusal by name. Stage 4 sites Meresby with the lake in reach; the parcel on its shore points at the
body. Stage 8 stocks the body by its area and depth from the definitions ([[D2-229 One fish stock per water body|D2-229]]: about 285,000 for a 38 km² lake where the parcel
sum gave 9,627: research 03 Opus B5). Every later system (fish, ice, a mill dam, a beaver pond, a flood) reads one level on one
record. The lake's size remains a hydrology problem (both failure readings agree); what changes is that the outcome is stated,
checked at the stage that makes it, and owned.

**Fish** ([[OV-6 Seed each water body's resident fish at a world's making in the wild…|OV-6]]). Not seeded at `World()` build as [[OV-6 Seed each water body's resident fish at a world's making in the wild…|OV-6]] proposes (that moves a fact further into load: research 03 Opus B6), but in
stage 8, from each body's facts, stored, checked (a body that cannot carry its fish fails there, not in a run), and read by people and
the food web as one stock ([[L-116 The wild layer's fish and a water body, two ways|L-116]]'s two units joined in the definitions).

**Old water worlds that cannot trap** ([[Q-100 Old water worlds|Q-100]]). Their statements say which households fish and trap; when trapping came to need
wicker traps, rebuilding them from their statements under the new code gives each trapper traps and a maker within reach (stage 7);
old runs keep their old built worlds by hash. Nothing patches five files in place.

**A controlled arm** (the dependence ladder; [[D2-70 Paired draws|D2-70]]; research 05 M10). Two statements differing in one line ("Minehead's fields")
build two worlds that share every cached stage upstream of settlement and every keyed draw outside Minehead; the manifests show
which layers differ. The null arm is the same statement without the line.

## 10. Order of work

Each step is useful alone. The first three change no world: the proof is that every compiled `world.yaml` is byte-identical to
today's output for the golden statements.

1. **Self-describing worlds:** the manifest (format version, hashes, code commit, packs), the attempts log written by the seed
   loops that exist (one line per seed tried, kept or not, with the reason), `generate:` kept as the statement, the
   report's `pins` and `generated` filled, the two always-true checks made real ("every pin met", "access gates"); each refusal
   they add recorded as a finding ([[DV-4 A failed check is evidence|DV-4]]).
2. **The land kept whole:** every field a stage reads saved, `float32` and codes, hashed; built worlds stored by hash outside git;
   a run of a generated world refuses a missing land ([[W-25 Keeping each world's full 150 m land with it|W-25]], land_kept.md items 1 and 4).
3. **Stages and the orchestrator around today's code:** each stage wrapped with declared inputs and outputs, one key scheme
   behind a flag that keeps today's draws, the cache; worlds byte-identical.
4. **Livelihoods and knowledge as stage 7:** a generated world is runnable without a script (today the gate refuses all 18
   default seed-1 worlds: 02zzzo §1).
5. **Water bodies as features, and fish from them** (stage 2 and the fish part of stage 8; [[OV-6 Seed each water body's resident fish at a world's making in the wild…|OV-6]] rewritten as this step).
6. **Places as cell groupings** with stable ids and checked contiguity ([[QV-5 Whether the generator should keep each parcel in one piece|QV-5]]); c2viz reads them directly and drops its fitting and
   pixel reassignment ([[OV-5 c2viz a generated world's river claims its own ground close up|OV-5]], [[OV-8 c2viz draw a generated world's river on its own cells and drop…|OV-8]]).
7. **The ecology's day 0 out of `World.__init__`** into stage 8, with the load and build split (37.4).
8. **The scripts retired** one by one into statements and overrides (§8).
9. **The engine reads the land** (`World.land`; climate per place, [[D2-220 The weather takes each place's climate from the generated land|D2-220]]), and water bodies act as places (§7): 37.4's work, after
   the stable engine's needs ([[W-111 Priority thread a|W-111]]) are met.

## 11. Decisions for Zach

1. **What a world is:** the statement and a built world complete at day 0, the engine only reading it (recommended); or the file
   stays a recipe the engine completes at load, with the code version recorded.
2. **Rebuild, not patch:** when the engine changes, a world in use is rebuilt from its statement (a new built world, new hash) and
   old runs keep theirs (recommended); or old worlds are kept and migrated.
3. **The cells as the base space:** parcels, areas, features and roads stored as groupings of cells (recommended; [[Q-50 One grid or several|Q-50]]'s "how");
   or each layer on its own grid with declared maps (feature_packages.md §2.6 b).
4. **Hand-made worlds:** a coarse land drawn under each hand layout, or an explicit "no land" with each system's rule declared
   (recommended for the small probes; land for anything ecological).
5. **The order of generation:** linear stages with repair routing (this proposal's default), or one history owning stages 4 to 8
   ([[Q-45 The generation redesign|Q-45]]'s decision 4). The artefacts serve both.
6. **[[D2-177 The generator's first stage writes today's world format plus the…|D2-177]]'s "no engine change":** read as stage 1's scope, so the format may change under a version (recommended); the compiled
   `world.yaml` keeps today's engine running meanwhile.
7. **Water bodies as places people act on** (the mere in the ring), or only through parcels cut from them.
8. **Where built worlds live** ([[W-25 Keeping each world's full 150 m land with it|W-25]]): the run dataset, a world store beside it, or Git LFS.
9. **Who builds what:** 37.2 the land, features, climate, settlement and holdings stages; 37.4 the load split and the ecology's move;
   the orchestrator and the manifest by one owner (proposed: the c2viz session, which holds the people seam and this thread).
10. **The generator as its own package** (§2.5, Zach's direction 8 Dec): shared format, definitions and models; generator and
    engine each importing only shared, the generator touching the engine only to check that a built world loads; designed together
    with the feature-package cut ([[D2-244 The engine's reworking into feature packages|D2-244]]).

## 12. What must be designed before it is built (8 Dec, Zach: "is this new generator ready to build?")

Not as a whole. Steps 1 and 2 of §10 are ready once decision 1 is taken; the rest waits on design not yet done:

1. **The world format, field by field.** §2.2 names the files, not their fields; this is the contract every stage and the engine
   test against. Start from what `World.__init__` reads (research 02 §1) and what the generator writes.
2. **The statement's language:** outcome features ("a lake of about 3 km² within 2 km of Meresby") and must, aim and lean ([[QV-8 Whether a place is stated by its livelihoods|QV-8]]).
3. **The features stage:** a lake of a stated outcome on the breached land. A model problem, not solved by the fill-and-repair
   prototype (which shaped land by control points, not lakes); bounded by [[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]].
4. **Repair across stages:** which failed check goes to which stage and lever, and how rounds end. fill and repair §5 covers land
   and use; not the rest.
5. **The ecology stage:** the wild model run without an engine `World`, its spin-up length, what of its history is kept; fish in
   one unit ([[L-116 The wild layer's fish and a water body, two ways|L-116]]). Needs 37.4.
6. **The shared models:** one capacity model (the package, [[D4-102 Carrying capacity is measured, by level, from the engine's own rules|D4-102]]), one heat rule, one stock per unit; the generator's copies go.
7. **Places as cells in the engine:** parcels carrying cells; contiguity ([[QV-5 Whether the generator should keep each parcel in one piece|QV-5]]). Needs 37.4.
8. **The package cut with feature packages** (§2.5, [[D2-244 The engine's reworking into feature packages|D2-244]]): at least designed now, though [[D2-244 The engine's reworking into feature packages|D2-244]] postponed it.
9. **Identity across rebuilds** (open question 2); **hand-made worlds' land** (decision 4); **the knowledge stage**.

**Determinism, measured 8 Dec.** Built twice in fresh processes under three hash seeds: `twin_bays_gen` gave the same world
each time; `ladder_b13_gen` gave the same land but a world that differs in one parcel's `land.position` ("slope" or "hollow").
Cause: `landgen/write.py:82` takes the commonest position with `max(set(...), key=count)`, so a tie is broken by Python's string-hash
order, which changes per process. Only two worlds were tried; a determinism test over all generated statements is the first thing
to build, before any "byte-identical" proof in §10 can mean anything.

## Why

- The failures traced to storage (research 03, both readings): the land not used in five senses; the mere that could not be fished;
  fish with no home; water counted twice; old worlds broken silently; positional ids; the world that runs not the world checked; a
  generated world that cannot run.
- The decided intent (research 04, both readings): [[D2-173 The generator fills in around what a world file gives|D2-173]], [[D2-174 A world under the graph|D2-174]], [[D2-208 The world keeps the land it runs on|D2-208]], [[D2-220 The weather takes each place's climate from the generated land|D2-220]] to [[D2-222 The environment's places|D2-222]], [[D2-229 One fish stock per water body|D2-229]] describe this world; today's
  does not meet them.
- The future threads (research 04 §2): ecology over time, climate from the land, land that changes, villages that grow, forays,
  one past, controlled arms: each needs one land, features as records, and a complete, versioned world.
- Other generators (research 05): two artefacts, stage statuses, definitions as data bound to the world, features owning their
  slice, logged rejection, recorded migrations.

## Alternatives considered

- **Tidy in place** ([[WV-6 The generator redesign|WV-6]]'s first scope): dedupe helpers and cycles, keep one mutable dict. Cheaper, and leaves every storage fault
  above (Zach, 8 Dec: "should it be kept mostly as is or properly restructured into a good pipeline?").
- **The recipe kept, with the code version recorded.** Smallest change to the engine; the same file still starts differently under
  new code, and nothing can be checked or drawn before a `World` is built.
- **Seed-only reproduction.** Rejected by land_kept.md and by every surveyed system that changes its generator; already shown to
  fail here (Eelmouth at its own commit).
- **One file, not a directory.** Simpler to move; mixes arrays with records and makes layer hashes and caching harder. A zipped
  directory can be one file in transit.
- **A full migration chain** (Minecraft's DataFixerUpper). Too costly for a research engine; rebuild from statement instead, and
  migrate only worlds still in use.
- **Lazy, chunked generation.** For worlds too big to build; ours are a few villages.

## Open questions

1. Is the ecology's spun-up history worth storing (a few hundred KB) against the freedom to re-calibrate ecology rules on fixed
   lands? Rebuilding from the statement keeps both, at the cost of a rebuild per rule change.
2. Which identities must survive a rebuild under new code: stated names only, or generated parcels too?
3. How far stage 2's outcome primitives may reshape the land ([[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]]: facts, never quantities).
4. Whether the generator's range report (many seeds of one statement) becomes a standing check on generator changes.
5. Whether a built world records the LLM-written descriptions ([[D2-186 Names from parts, descriptions by the model|D2-186]]: written once and frozen) as part of a layer, so a rebuild
   reuses them.

## Affects

`docs/cybertron2/spec/world/generation.md` (the stages, the artefacts; [[L-101 Compile the generator into specworldgeneration.md|L-101]] compiles the generator into it);
`spec/core/world_schema.md` (a version for the world file); `spec/record/journal.md` and `exchange.md` (a run names its world by hash);
`spec/seeding/populations.md` (the people stage's place). Code: `cybertron2/landgen/`, `engine/generate.py`, `engine/world.py`,
`engine/wild.py`, `engine/waters.py`, `engine/livelihoods.py`, `cybertron2/peoplegen/`, `cybertron2/specs/make_*.py`, `c2viz/ground.py`.

## History

- 9 Dec 2026: accepted in part: [[DV-18 Three versions are always kept and recorded with every built world…|DV-18]] (Three versions are always kept and recorded with every built world and every run).
- **8 Dec 2026:** built in part under [[DV-5 The generator is rebuilt now, lean|DV-5]] ([[WV-8 The lean generator rebuild, built|WV-8]]): determinism (1baf57d2); the built world as a content-addressed directory with manifest, statement, land, report, creation record, and an attempts log from the seed loops (`cybertron2/world_format/`); the statement checked and run settings kept out of a world's id (`landgen/statement.py`). Not built, by Zach's call: the orchestrator, the cache, cross-stage repair, byte-identity with the old generator. Plan: `docs/review/37_growth/02zzzq_pipeline/design/07_build_plan.md`.
- 8 Dec 2026: accepted in part: [[DV-5 The generator is rebuilt now, lean|DV-5]] (The generator is rebuilt now, lean: the same statement gives the same world in a).
- **8 Dec 2026:** the layers built ([[DV-7 The built world is split into one layer file per generator stage|DV-7]], first by [[DV-10 A4b (one layer file per stage, a runner that starts from any stage)…|DV-10]]; A4b): `landgen/layers.py` keeps each stage's output as data (the land's arrays and facts; the places with their parcels, roads, the people planned and the land's fields the stage changed; from society on, the world's parts each stage set); `world_format` (format 2) writes them as `stages/<stage>.yaml` and `.npz` with their hashes in the manifest; `generate(..., start, before)` and `python -m cybertron2.landgen --from WORLD --start STAGE [--layer STAGE=FILE]` build from a stage. A build from any stage gives the world, cells and report a whole build gives (tests/test_cybertron2_layers.py; fen with islands and twin bays checked by hand). The layers are YAML, not JSON: the world's roads key their stretches by number. Starting late saves less than hoped (fen with islands: 26 s whole, 17 s from livelihoods): the livelihoods stage and the finishing checks are the slow part.
- **8 Dec 2026:** the layers are JSON, not YAML ([[OV-18 Write the stage layers as JSON, as planned, not YAML|OV-18]]; Zach had not agreed the YAML switch): the generator now writes a road's stretch numbers as text keys, which the engine already reads with `int(k)`, and a layer part with a key that is not text is refused by name rather than coming back changed.
- **8 Dec 2026:** the society's two stages, holdings and work ([[DV-13 The society is made in two stages|DV-13]]; Zach: "This sounds good. Can u build?" on
  `knowledge_seeding.md` §5): built as A4c (`07_build_plan.md`), with the world file now holding what the load added to what
  people know of work.
- **8 Dec 2026:** the people stage has one build, backward ([[DV-12 The people stage has one build, backward|DV-12]]; Zach: "Keep only backward and delete forward"): the forward
  simulation and its fit are deleted from `engine/generate.py` and the generator, with the statement's `generate.bounds` and
  `generate.sim` (the forward build's only words). The knowledge stage (item 9) answered at Zach's question ("when is the
  knowledge seeding stage? Really isn't that it's own stage...?"): `02zzzq_pipeline/knowledge_seeding.md`, asked as [[QV-16 Whether knowledge|QV-16]].
- **8 Dec 2026:** written by the c2viz session for [[WV-6 The generator redesign|WV-6]] at Zach's ask ("Bring this together into both research writeups and a design
  spec"), from the research in `docs/review/37_growth/02zzzq_pipeline/`: seven notes (Fable and Opus on failures and on intent;
  Fable on the stages, the engine's use and other generators), read in full and spot-checked in code and records.
- **8 Dec 2026:** §2.4 added at Zach's question ("a log saved for each run ... or maybe stuff like generator version should be
  included in the world file? I imagine the generator should start being versioned separately from the engine?"): what a run's journal
  keeps today, what the world file lacks, and three versions kept apart (world format, generator, engine).
  Zach: "I agree with the trigger etc." (a generator release number bumped when a golden world's hash changes); recorded as his
  agreement with the direction, not as a decision.
- **8 Dec 2026:** §2.5 and decision 10 added at Zach's question ("the generator should properly be pulled out from the engine, with
  just shared schema for the input / output"): three packages, one direction of imports, and the tension with feature packages.
- **8 Dec 2026:** §2.6 added at Zach's question ("a record of the creation, like how many worlds were explored, rejected, etc."): the
  creation record in each built world (each fact's origin, what was explored, repairs, checks) and an attempts log per statement,
  kept or not.
- **8 Dec 2026:** §12 added at Zach's question ("is this new generator ready to build, what holds it back"): the design still to do,
  and a determinism check that found one cross-process difference (`write.py:82`).

## Sources

- `docs/review/37_growth/02zzzq_pipeline/README.md` (the synthesis), `survey.md`, `research/01` to `05`.
- Decisions: [[D2-173 The generator fills in around what a world file gives|D2-173]], [[D2-174 A world under the graph|D2-174]], [[D2-177 The generator's first stage writes today's world format plus the…|D2-177]], [[D2-180 The generator's checks in two kinds|D2-180]], [[D2-208 The world keeps the land it runs on|D2-208]], [[D2-220 The weather takes each place's climate from the generated land|D2-220]] to [[D2-222 The environment's places|D2-222]], [[D2-229 One fish stock per water body|D2-229]], [[D2-244 The engine's reworking into feature packages|D2-244]], [[D4-22 The landscape is generated physical-first|D4-22]], [[D4-100 The world record's shape is declared and versioned|D4-100]], [[D4-118 The land generator takes a designed world|D4-118]], [[DV-4 A failed check is evidence|DV-4]].
- Proposals: generation_redesign.md, generator_fill_repair.md, land_kept.md, feature_packages.md, waters_general.md, catch_and_lakes.md.
- Zach, 8 Dec, in conversation: "should it be kept mostly as is or properly restructured into a good pipeline? I feel like each proper
  thing should be its own steps with us deciding properly what type of object a world should be, what should everything stored in
  relation to it, how should this be passed on at each stage and saved etc? Are there different possible variants for each stage? What
  is the thin overall orchestrator?"; "Is there anything about how a world is curently stored that we would want to redesign at this
  point?"
