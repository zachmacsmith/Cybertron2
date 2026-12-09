---
id: docs/review/37_growth/02zzzq_pipeline/world_schema/decision_check.md
kind: note
updated: "2026-12-09"
---
# The world format against Zach's decisions (9 Dec 2026)

*note · `docs/review/37_growth/02zzzq_pipeline/world_schema/decision_check.md`*


Session note, c2viz ([[WV-8 The lean generator rebuild, built|WV-8]], [[OV-28 Before the world format's design is changed again|OV-28]]). Checks `docs/cybertron2/proposals/world_schema.md` as it stands at 2329ad7c against every
live decision that bears on the world format. The design is not changed here. Part 4 is for Zach; nothing in the design moves
until he answers it.

Method: every live row in `DECISIONS.md` searched for the world file, the format, the generator, statements, pins, seeds,
provenance, schema, layers, stages, loading, settings, arms, reproduction and checks; each hit read in full in its item file.
About 45 bear on the format; those that only set content (a crop's numbers, a bed's rule) are left out unless they say where a
fact lives.

## 1. The decisions

Zach's words where the item quotes them. "Live" for all; none listed here is marked replaced.

**What a world is and what it keeps**
- **[[D2-173 The generator fills in around what a world file gives|D2-173]]** (3 Nov): "The generator fills in around what a world file gives": the file is input with gaps; whatever it gives is
  pinned (values, ranges, or words mapped to ranges); the rest is generated layer by layer around the pins, draws keyed per
  element so a change touches only what depends on it; targets met by adjusting what is unpinned, **not by searching seeds**; a
  pin the physics cannot meet is refused with the reason; descriptions written once by a model and frozen; **the output is a
  complete world file, frozen with the run**; the land first, pins for people second. ("1. I agree with this ...")
- **[[D2-174 A world under the graph|D2-174]]** (3 Nov): a mesh of small cells is the ground truth; nodes, parcels and roads derive from it.
- **[[D2-208 The world keeps the land it runs on|D2-208]]** (10 Nov): the world keeps the land at full grain; it goes with the world file into every run's directory and its
  published record, is loaded by the engine, and a run is reproducible from what it kept, not by regenerating. ("WTF would we
  throw it away?")
- **[[D4-21 Worlds are seeded as a society with a past|D4-21]]** (22 Oct): worlds are seeded as a society with a past: the full family tree, relationships, debts, holdings,
  standing, institutions and a short history, written into each agent's knowledge from its own position.
- **[[D2-13 Worlds start with farming under way|D2-13]]** (22 Oct): worlds start with farming under way: crops in the ground, last year's grain and seed in store.
- **[[DV-15 The minds stage reads its own words in the statement, under…|DV-15]]** (8 Dec): minds writes lore and customs into each person's kept lines, "so the engine's load adds none".
- **[[DV-5 The generator is rebuilt now, lean|DV-5]]** (8 Dec): the same statement gives the same world in any process; a generated world is a directory: manifest with
  hashes and provenance, the statement, the land whole, the report, a creation record, **an attempts log of every seed tried
  and why it was kept or refused**; the statement validated, unknown keys refused; stages run forward.
- **[[D2-179 Descriptions|D2-179]]** (3 Nov): place descriptions written once by a model (a world setting, `describe.model`) at temperature 0; **the
  model and the facts' hash are recorded with the world**.
- **[[D1-4 proposalsrun_record.md is adopted as the spec area record|D1-4]]** (24 Oct; spec `record/journal.md`): the run's journal holds the resolved spec (the world), the seed, the code version
  and the frozen data tables the run read.

**Pins and editing by hand**
- **[[D4-22 The landscape is generated physical-first|D4-22]]** (22 Oct): the landscape generated physical-first, "every layer overridable by hand". ("I like this")
- **[[D2-175 Land use in rings round a settlement|D2-175]]** (3 Nov): land use in rings is the default layout, overridable.
- **[[D4-118 The land generator takes a designed world|D4-118]]** (13 Nov): the land generator takes a designed world: places pinned by position, soil, resources, water; vacant
  places; named roads only; `warn_only`. ("yes, use generator with places pinned. It should support this if not then I will
  want to improve it")
- **[[DV-3 A seeded population may be young, with few or no elders|DV-3]]** (8 Dec): an older society is asked for "through its household mix or its pinned households".
- **[[D5-19 Seeded lines are never trimmed silently|D5-19]]** (28 Nov): lines added by hand are pinned and tagged and do not count toward the founders' cap.
- **[[DA-11 World generation is a pipeline of stages|DA-11]]** (8 Dec): generation is a pipeline of stages "(land, ecology, settlement, society, livelihoods, the founders' lines,
  **a maker's pins**)", each adding to one built world, "which may be a folder of files and may carry the reports of how each
  stage went"; a stage writes only into that artifact.

**Stages**
- **[[DV-7 The built world is split into one layer file per generator stage|DV-7]]** (8 Dec): one layer file per stage "(land, places, society, people, livelihoods)", each reading only the layers before
  it; a runner that starts from any stage. ("I agree")
- **[[DV-12 The people stage has one build, backward|DV-12]]** (8 Dec): the people stage is one build, backward.
- **[[DV-13 The society is made in two stages|DV-13]]** (8 Dec): the society in two stages, holdings then work, "then the run gate, **whose refusal of a living goes back to
  holdings**"; knowledge of work written in work only. ("This sounds good. Can u build?")
- **[[DV-14 After work, a last stage, minds, writes what each person knows of the…|DV-14]]** (8 Dec): "After work, a last stage, minds, writes what each person knows of the world: the founders' seeded lines,
  the hidden ways and wild places known, **and the run gate's verdict on the whole**. Nothing before it reads what it writes."
  Its proposal (`knowledge_seeding.md` §6) puts minds "outside the loop" of the gate and keeps "the memories of the past ... in
  the people stage, since they are written from the tree".
- **[[DV-15 The minds stage reads its own words in the statement, under…|DV-15]]** (8 Dec): minds reads its own statement words (`generate.minds`: lines, lore, customs, ways); an arm varying them is
  built from the layers before minds, unchanged.
- **[[DV-16 The generator may simulate an economy|DV-16]]** (8 Dec): the generator may simulate an economy "as long as the economy being simulated is one read and built
  directly from the engine content".
- **[[DV-8 Where a world falls on abundance|DV-8]]** (8 Dec): where a world falls on abundance is an input of the statement.
- **[[DV-10 A4b (one layer file per stage, a runner that starts from any stage)…|DV-10]], [[DV-11 A4 is the capacity interface only|DV-11]]** (8 Dec): the generator asks capacity through `capacity/interface.py` only.

**Checks**
- **[[D2-180 The generator's checks in two kinds|D2-180]]** (3 Nov): two kinds: physics checks (rivers downhill, terrains fit, every pin met) refuse; design checks (capacity,
  dependence, supply chains, chokepoints, access gates, parcels a node) **warn, unless the world file requires them
  (`require: [...]`), so a null arm can break them on purpose**; by default access gates and capacity are required. ("yes")
- **[[DV-2 A craft a person brought by marriage from their birth house|DV-2]]** (24 Nov), **[[D5-4 The gate's all-Haiku check|D5-4]]** (25 Nov): two named checks are warnings, not refusals.

**Draws and arms**
- **[[D2-70 Paired draws|D2-70]]** (23 Oct): every draw keyed by kind, place and day, independent of what agents do, so arms with the same seed differ
  only where their states differ.
- **[[D4-4 External change is separate from internal consequences|D4-4]]** (22 Oct): eras, cycles and incidents drawn from the seed, **the same in every arm**, one central scheduler.
- **[[D2-73 Eras are starting conditions in the first worlds|D2-73]]** (23 Oct): eras are starting conditions; "shorter eras and scripted shifts are **world settings** for long runs and
  experiments".

**Settings named as the world's**
- **[[D4-13 A round is a day|D4-13]]** year length, **[[D2-145 A child's total cost before it becomes an agent is a world setting|D2-145]]** the child-cost dial, **[[D2-153 The lifespan is a world setting that scales every part of a life|D2-153]]** lifespan: "a world setting".
- **[[D4-69 Each person is told their age and what lies ahead|D4-69]]** `ages: true`, **[[D4-78 The morning message built from beliefs|D4-78]]** `view: beliefs`, **[[D4-80 The memory is asked in its own call after the night, not at the…|D4-80]]** `memory_at_evening`: "a world setting".
- **[[D4-117 A youth's model is its household's|D4-117]]** (13 Nov): "in a world that gives its households models (`household_models`)" a youth takes its household's model.
- **[[D4-79 Runs stop before the weekly usage limit, and can be played on|D4-79]]**: the run stops at "the world's `llm.week_stop`".

**Shape, registries, versions, change**
- **[[D4-100 The world record's shape is declared and versioned|D4-100]]** (4 Nov): the world record's shape (the engine's state) is declared and versioned, one number, `world_schema`, in
  every world, checkpoint and the journal's meta; a test fails on an undeclared field.
- **[[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]]** (24 Nov): features are data on the core's general mechanisms; behaviour attaches to declared properties of rows;
  every registry checked when it loads.
- **[[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]]** (6 Dec): analyses (the capacity model, the gate check) hold no physics of their own: "they read the world file and the
  registries and call the engine's own functions".
- **[[D4-104 Renewal and packs; each stock its own rule|D4-104]]** (7 Nov): `packs` (was `systems`; "`systems:` still read").
- **[[DR-1 Substitute, don't layer|DR-1]]** (8 Dec): past runs reproduce at their commit; substitute, don't layer; no byte-identity for redesigns.
- **[[DA-10 The peoples world w4 and the multi-model runs world move to the core…|DA-10]]** (8 Dec): two worlds move to the core prompt; "**the other old-prompt world files are not migrated and reproduce at
  their recorded commit**".
- **[[DV-17 Schema first|DV-17]]** (9 Dec): schema first, with a test that checks built worlds against it.
- **[[DV-18 Three versions are always kept and recorded with every built world…|DV-18]]** (9 Dec): three versions with every built world and run: the world format "(**one number** for what the engine reads,
  carried in the world itself, **hand-made world files included**, and refused at validation when unknown)", the generator, the
  engine.
- **[[D2-177 The generator's first stage writes today's world format plus the…|D2-177]]** (3 Nov): "The generator's first stage writes **today's world format** plus the mesh, **with no engine change**"; every
  number in the generator is a world setting with a default.
- **[[DA-18 The engine's restructure is built on one long-lived branch|DA-18]]** (9 Dec): the engine's restructure on one long-lived branch; no one else works on the engine.

Not decided, though the design leans on it: arch's kernel "assembled from fragments each feature declares"
(`architecture_overhaul.md` §2, status discussion; its accepted parts, [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]] to [[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]], do not include it).

## 2. The design's parts, and what each rests on

| Part of the design | Rests on | Mine (no decision) |
|---|---|---|
| The world complete at day 0; the load makes nothing | [[D2-173 The generator fills in around what a world file gives|D2-173]] ("complete world file"), [[DV-15 The minds stage reads its own words in the statement, under…|DV-15]] ("the load adds none"), [[D2-13 Worlds start with farming under way|D2-13]], [[D4-21 Worlds are seeded as a society with a past|D4-21]] | "nothing nothing reads" |
| Provenance required, kept with the world | [[DV-5 The generator is rebuilt now, lean|DV-5]], [[D2-179 Descriptions|D2-179]] (describing model recorded), [[DA-11 World generation is a pipeline of stages|DA-11]] (reports alongside) | |
| Run settings out of the world (cast, view, memory, script) | | all of it; against the settings decisions (§3) |
| The run keeps the world | [[D1-4 proposalsrun_record.md is adopted as the spec area record|D1-4]], [[D2-208 The world keeps the land it runs on|D2-208]], [[D2-173 The generator fills in around what a world file gives|D2-173]] | the design says only that the run copies the manifest (gap, §3) |
| Pins on any record or field; edits as a stated layer | [[D2-173 The generator fills in around what a world file gives|D2-173]], [[D4-22 The landscape is generated physical-first|D4-22]], [[D2-175 Land use in rings round a settlement|D2-175]], [[D4-118 The land generator takes a designed world|D4-118]], [[DV-3 A seeded population may be young, with few or no elders|DV-3]], [[D5-19 Seeded lines are never trimmed silently|D5-19]], [[DA-11 World generation is a pipeline of stages|DA-11]] | edits after the gate, replayed on a rebuild |
| No hand-written world form | | against [[DV-18 Three versions are always kept and recorded with every built world…|DV-18]]'s "hand-made world files included" (§3); Zach's remark of 9 Dec is not a decision |
| Values named by the engine's registries, checked at load | [[DV-16 The generator may simulate an economy|DV-16]], [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]], [[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]] | |
| The format assembled from feature fragments | | arch's undecided §2; mine |
| Every field declared; undeclared refused | [[D4-100 The world record's shape is declared and versioned|D4-100]] (for the state), [[DV-5 The generator is rebuilt now, lean|DV-5]] (statement keys), [[DV-17 Schema first|DV-17]], [[DV-18 Three versions are always kept and recorded with every built world…|DV-18]] | per field "writer, readers" |
| A stage writes only its own; reads only earlier | [[DV-7 The built world is split into one layer file per generator stage|DV-7]], [[DA-11 World generation is a pipeline of stages|DA-11]], [[DV-13 The society is made in two stages|DV-13]] ("knowledge of work written in work only"), [[DV-14 After work, a last stage, minds, writes what each person knows of the…|DV-14]] ("nothing before it reads") | one writer per *field* (the decisions say per stage) |
| Tables of whole records, field ownership as metadata | | all of it ([[QV-27 Whether the world format groups each person|QV-27]] open) |
| Stages: land, places, ecology, people, holdings, work, minds | [[DV-7 The built world is split into one layer file per generator stage|DV-7]], [[DA-11 World generation is a pipeline of stages|DA-11]], [[DV-12 The people stage has one build, backward|DV-12]], [[DV-13 The society is made in two stages|DV-13]], [[DV-14 After work, a last stage, minds, writes what each person knows of the…|DV-14]] | the order and the names; the decisions disagree (§4) |
| The gate keeps or refuses, never redraws | | against [[DV-13 The society is made in two stages|DV-13]] ("goes back to holdings"); silent on [[D2-180 The generator's checks in two kinds|D2-180]]'s two kinds (§3) |
| Holdings bars a living inside its own draw | | mine; changes [[DV-13 The society is made in two stages|DV-13]] (said in the design, [[QV-25 The world format|QV-25]]) |
| Relations and memories written by minds | | mine; [[DV-14 After work, a last stage, minds, writes what each person knows of the…|DV-14]]'s proposal keeps memories in people |
| Feuds and debts drawn by holdings | [[D4-21 Worlds are seeded as a society with a past|D4-21]] (debts seeded) | which stage: mine |
| What a person carries is work's | [[DV-13 The society is made in two stages|DV-13]] ("the gear each carries") | coin in it: mine |
| `lines` form retired; `gen/` holds only the places plan | | mine |
| Amounts stored, rates derived at load | [[D2-173 The generator fills in around what a world file gives|D2-173]], [[DV-15 The minds stage reads its own words in the statement, under…|DV-15]] | rates derived: mine |
| `default_ecology` for tests | | mine |
| Readable ids, numbered in content order | | mine |
| Seeds: `world_seed`, `run_seed`, a key per stage | [[D2-70 Paired draws|D2-70]], [[D2-173 The generator fills in around what a world file gives|D2-173]] (keyed per element), [[DV-5 The generator is rebuilt now, lean|DV-5]], [[D4-4 External change is separate from internal consequences|D4-4]] | the split into two seeds and the stage key |
| A directory, a file per stage | [[DV-5 The generator is rebuilt now, lean|DV-5]], [[DV-7 The built world is split into one layer file per generator stage|DV-7]], [[DA-11 World generation is a pipeline of stages|DA-11]] | |
| Validation at the doors, not in `World.__init__` | [[DV-5 The generator is rebuilt now, lean|DV-5]], [[DV-17 Schema first|DV-17]], [[DV-18 Three versions are always kept and recorded with every built world…|DV-18]] | where not: mine |
| Renames and `_unit` deleted | [[DR-1 Substitute, don't layer|DR-1]] | against [[D4-104 Renewal and packs; each stock its own rule|D4-104]]'s "`systems:` still read" (§3) |
| Rebuild from a stage | [[DV-7 The built world is split into one layer file per generator stage|DV-7]], [[DV-15 The minds stage reads its own words in the statement, under…|DV-15]] | |
| Versions MAJOR.MINOR by core and fragment | | mine; against [[DV-18 Three versions are always kept and recorded with every built world…|DV-18]] (§3) |
| The 53 world files moved once into built worlds ([[QV-28 The 53 world files under cybertron2specs|QV-28]]) | | mine; against [[DA-10 The peoples world w4 and the multi-model runs world move to the core…|DA-10]] (§3) |

## 3. Where the design contradicts a decision, or leaves one out

**Contradicts:**
1. **Versions** (principle 9, §7): MAJOR.MINOR by core and fragment. [[DV-18 Three versions are always kept and recorded with every built world…|DV-18]]: one number. Flagged in the design at 2329ad7c.
2. **No hand-written world form** (principle 8, §7): [[DV-18 Three versions are always kept and recorded with every built world…|DV-18]] says the format number is carried in "hand-made world files included".
3. **The gate's refusal** (§4): [[DV-13 The society is made in two stages|DV-13]] sends it back to holdings; the design refuses the build. Already stated in the design as a
   change, for [[QV-25 The world format|QV-25]].
4. **The 53 world files** (§7, [[QV-28 The 53 world files under cybertron2specs|QV-28]]): the design moves them all once. [[DA-10 The peoples world w4 and the multi-model runs world move to the core…|DA-10]]: the old-prompt world files "are not migrated and
   reproduce at their recorded commit". [[QV-28 The 53 world files under cybertron2specs|QV-28]]'s recommendation is wrong under [[DA-10 The peoples world w4 and the multi-model runs world move to the core…|DA-10]]: only a world used again would be rebuilt.
5. **Settings moved to the run** (§2): [[D2-73 Eras are starting conditions in the first worlds|D2-73]] (scripted shifts), [[D4-69 Each person is told their age and what lies ahead|D4-69]], [[D4-78 The morning message built from beliefs|D4-78]], [[D4-80 The memory is asked in its own call after the night, not at the…|D4-80]], [[D4-117 A youth's model is its household's|D4-117]], [[D4-79 Runs stop before the weekly usage limit, and can be played on|D4-79]] call these world settings.
   The design moves view, memory, the cast, household models and the script to the run. Whether "world setting" in those
   decisions meant "kept in the world file" or "a setting of a run of this world" was never asked.
6. **`systems:` alias deleted** (§7): [[D4-104 Renewal and packs; each stock its own rule|D4-104]] says it is still read. [[DR-1 Substitute, don't layer|DR-1]] (later, general) says remove old paths by default; the
   design follows [[DR-1 Substitute, don't layer|DR-1]] but does not say it changes [[D4-104 Renewal and packs; each stock its own rule|D4-104]].
7. **Memories in minds** (§4): `knowledge_seeding.md` §6, which [[DV-14 After work, a last stage, minds, writes what each person knows of the…|DV-14]] accepted, keeps the memories of the past in people. The
   design moves them to minds without saying so.

**Left out:**
8. **[[D2-180 The generator's checks in two kinds|D2-180]]'s two kinds of checks.** The design's gate "keeps the build or refuses it". It must say: physics checks and required
   design checks refuse; other design checks warn; `require:` and `warn_only` ([[D4-118 The land generator takes a designed world|D4-118]]) are statement words; a null arm can
   break a design check on purpose.
9. **The run keeps the whole world** ([[D1-4 proposalsrun_record.md is adopted as the spec area record|D1-4]], [[D2-208 The world keeps the land it runs on|D2-208]], [[D2-173 The generator fills in around what a world file gives|D2-173]]), not only the manifest.
10. **The describing model and the facts' hash** ([[D2-179 Descriptions|D2-179]]) are not in the provenance list.
11. **Which seed drives the eras, the weather and incidents** ([[D4-4 External change is separate from internal consequences|D4-4]]: "the same in every arm"). The design gives the run's draws
    to `run_seed` and does not say where external change draws from.
12. **Institutions and standing** ([[D4-21 Worlds are seeded as a society with a past|D4-21]]): the records list households only. No world seeds another kind today, so it is a gap,
    not a fault.
13. **[[D4-100 The world record's shape is declared and versioned|D4-100]]'s number and [[DV-18 Three versions are always kept and recorded with every built world…|DV-18]]'s number.** The state's shape (`world_schema`) and the world format are two numbers; the design
    does not say how they relate (is the day-0 world the state at day 0, under one schema?).

**Said wrongly in conversation, 9 Dec:** I told Zach the design contradicts [[DV-14 After work, a last stage, minds, writes what each person knows of the…|DV-14]] by putting the gate after minds. [[DV-14 After work, a last stage, minds, writes what each person knows of the…|DV-14]]'s
wording ("minds writes ... the run gate's verdict on the whole") is ambiguous: its proposal puts minds outside the gate's loop and
says nothing of the gate writing into minds. It is a question of wording (§4, Q6), not a clear contradiction.

## 4. Where the decisions disagree with each other (for Zach)

- **Q1. Seed search.** [[D2-173 The generator fills in around what a world file gives|D2-173]] (3 Nov) replaced "seed searches for a world that fits" with adjusting what is unpinned. [[DV-5 The generator is rebuilt now, lean|DV-5]]
  (8 Dec) keeps "an attempts log of every seed tried and why it was kept or refused", and the world-making scripts today try
  worlds and log each (`world_format/attempts.py`, kept under the store by series, not in the world's directory).
  Which holds: no seed search, or a search kept and logged?
- **Q2. Where pins act.** [[D2-173 The generator fills in around what a world file gives|D2-173]]: pins are the input and everything is generated around them. [[DA-11 World generation is a pipeline of stages|DA-11]]: "a maker's pins" is the
  last stage. The design follows [[D2-173 The generator fills in around what a world file gives|D2-173]] and adds edits after the build. Which, or both (pins in, edits after)?
- **Q3. The stages' list.** [[DA-11 World generation is a pipeline of stages|DA-11]]: land, ecology, settlement, society, livelihoods, founders' lines, pins. [[DV-7 The built world is split into one layer file per generator stage|DV-7]]: land, places,
  society, people, livelihoods. [[DV-13 The society is made in two stages|DV-13]] and [[DV-14 After work, a last stage, minds, writes what each person knows of the…|DV-14]]: holdings, work, minds. Ecology is before settlement in [[DA-11 World generation is a pipeline of stages|DA-11]] and absent from
  [[DV-7 The built world is split into one layer file per generator stage|DV-7]]. One list is needed; the design proposes land, places, ecology, people, holdings, work, minds.
- **Q4. The format's number.** [[DV-18 Three versions are always kept and recorded with every built world…|DV-18]] (one number; hand-made files included) against your remarks of 9 Dec (minor versions for
  extension; worlds from the generator, pinned and edited). Keep [[DV-18 Three versions are always kept and recorded with every built world…|DV-18]] as it is, or replace it?
- **Q5. "World setting".** [[D2-73 Eras are starting conditions in the first worlds|D2-73]], [[D4-69 Each person is told their age and what lies ahead|D4-69]], [[D4-78 The morning message built from beliefs|D4-78]], [[D4-80 The memory is asked in its own call after the night, not at the…|D4-80]], [[D4-117 A youth's model is its household's|D4-117]] and [[D4-79 Runs stop before the weekly usage limit, and can be played on|D4-79]] name settings as the world's. The design (and [[DV-18 Three versions are always kept and recorded with every built world…|DV-18]]'s
  id, which should not change with the cast) wants them in the run. Move them, or keep some in the world?
- **Q6. [[DV-14 After work, a last stage, minds, writes what each person knows of the…|DV-14]]'s "the run gate's verdict on the whole".** Does minds write the gate's verdict into what people know, or does the
  gate judge the whole after minds?
- **Q7. [[D2-177 The generator's first stage writes today's world format plus the…|D2-177]]'s "today's world format ... with no engine change".** Overtaken by [[DV-17 Schema first|DV-17]] and [[DA-18 The engine's restructure is built on one long-lived branch|DA-18]] (the format changes with the
  engine on arch's branch). Mark it replaced?
- **Q8. The old world files.** [[DA-10 The peoples world w4 and the multi-model runs world move to the core…|DA-10]] says old-prompt world files are not migrated. Does that hold for all 53 under the new
  format (each reproduces at its commit; a world used again is rebuilt), or are some moved?

## 5. What follows

The principles, once Q1 to Q8 are answered, are the decisions above grouped, each citing its rows; what rests on no decision
stays marked as a proposal. The design then changes once, against that list. Until then nothing in `world_schema.md` moves and
nothing is built ([[DV-17 Schema first|DV-17]]).
