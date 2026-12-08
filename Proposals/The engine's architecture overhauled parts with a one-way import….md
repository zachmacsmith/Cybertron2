---
id: docs/cybertron2/proposals/architecture_overhaul.md
kind: proposal
updated: "2026-12-08"
---
# The engine's architecture overhauled: parts with a one-way import rule, features as data on shared mechanisms, systems owning only their own specifics

*proposal · discussion, accepted in part: DA-2, DA-3, DA-5, DA-6, DA-11; DA-8, DA-12 for its build. Rewritten 8 Dec as one current text (OA-8); supersedes target.md. The parts and import rule are open (QA-1). · `docs/cybertron2/proposals/architecture_overhaul.md`*

> the engine's architecture overhauled, the hub: what counts as engine, six parts and the import rule, kinds of things, registries and load checks, contracts, patterns, the code as measured, what a build plan must carry ([[W-112 Priority thread b|W-112]]); one proposal per part below


**Status:** discussion, accepted in part: [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]], [[DA-3 The architecture's checks|DA-3]], [[DA-5 People enforce|DA-5]], [[DA-6 No abstracted societies run elsewhere in a world, for now|DA-6]], [[DA-11 World generation is a pipeline of stages|DA-11]] ([[DA-1 World generation is a pipeline of stages, each adding to one world…|DA-1]] replaced by [[DA-11 World generation is a pipeline of stages|DA-11]]), with [[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|DA-4]] and [[DA-12 The overhaul's code reaches main one step at a time|DA-12]] for how its
code lands and [[DA-8 The overhaul's build starts with phase 0 of the build plan|DA-8]] for how its build starts (6 to 8 Dec 2026; opened 24 Nov 2026 at Zach's ask). The parts, the import rule,
write ownership, the lifecycle of mechanisms and the redesigns are not decided. What is decided is in
[spec/architecture/](../spec/architecture/README.md).
**Owner:** arch. **Thread:** [[W-112 Priority thread b|W-112]], with the build plan [[WA-7 The overhaul's build plan|WA-7]] under it.

This file is the current design, rewritten on 8 Dec (offer [[OA-8 Write the architecture itself as spec records in specarchitecture|OA-8]]) as one text. It supersedes
`docs/review/41_architecture/target.md` (24 Nov to 8 Dec, sections in date order, later ones overriding earlier ones). Each part has
its own proposal file:

| Part | Proposal |
|---|---|
| the kernel | [architecture_kernel.md](architecture_kernel.md); goods with identity in [goods_with_identity.md](goods_with_identity.md) ([[WA-1 Goods with identity|WA-1]]) |
| the world rules | [architecture_world_rules.md](architecture_world_rules.md): features, shared mechanisms, write ownership, the lifecycle, the promotion queue |
| society | [architecture_society.md](architecture_society.md) ([[WA-4 The society layer and what the engine may know about a society|WA-4]]) |
| minds | [architecture_minds.md](architecture_minds.md); levels of behaviour in [architecture_levels.md](architecture_levels.md) ([[WA-5 Levels of abstraction|WA-5]]) |
| the day | [architecture_day.md](architecture_day.md); the timeline in [time_of_day.md](time_of_day.md) ([[WA-2 Time within a day as a spine seam|WA-2]]), wakes in [within_day_wakes.md](within_day_wakes.md) ([[WA-3 Reacting within the day|WA-3]]) |
| the run harness | [architecture_harness.md](architecture_harness.md), with the experiment as its own layer |
| satellites (outside the engine) | [architecture_satellites.md](architecture_satellites.md) |
| checks and CI | the critic's [enforcement_redesign.md](enforcement_redesign.md) ([[WR-1 Record-keeping to enforcement redesign|WR-1]]; [[WA-6 Checks and CI for the overhaul|WA-6]] folds under it) |

## Summary

Zach (24 Nov): "I seem to keep aiming for supposedly general architectures and then they break and you build around them." The
spine of the engine holds: one state, one chokepoint, keyed draws, the journal and replay. What breaks is the joins. Every session
wrote the field it needed from where it stood; four shapes recur (a hub switching on a row field, a special case by name in a general
path, a feature editing another's table at import, a long procedure naming every feature); and nothing says who owns what.

The design:
- **Six parts inside the engine**, each importing only the parts before it: the kernel, the world rules, society, minds, the day,
  and the run harness. Satellites (builders, analyses, players, readers) sit outside and depend on the engine, never the reverse.
- **Features are data on shared mechanisms** ([[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]], [[D2-354 The architecture is a healthy balance, not a strict one|D2-354]]). A feature adds rows and registers behaviours; it brings its own
  mechanism only where nothing shared fits, and that mechanism is promoted when a second feature needs the same shape.
- **Every record has one owner.** Others change it only through the owner's named operations and read it through its queries.
- **Contracts sit at boundaries only**, each a row schema checked at load, a signature checked at registration and one conformance
  test over every implementation.
- **Three redesigns** found on 8 Dec: goods with identity in the kernel; claims split three ways; agreements as speech and acts.

## The proposal

### 1. What counts as engine

Anything whose change can alter a run's journal or prompts for a given world and seed (target.md §15 item 1). Everything else is a
satellite.

### 2. The parts and the import direction

| Part | Holds | Today, mostly |
|---|---|---|
| **1. Kernel** | the state and its schema, assembled from fragments each feature declares; `apply` and the generic primitives (goods, places, bodies); causes; keyed draws; the calendar; the per-world context (which packs are on); the place-scoped gateway through which an act reads and writes; the journal's writer; a plain registry helper; the goods store, with pieces ([[WA-1 Goods with identity|WA-1]]). Names no feature. | half of `world.py`; `schema.py`, `packs.py`, `journal.py`; part of `here.py` |
| **2. World rules** | features and the shared mechanisms promoted from them. Each contributes rows, a state fragment, named operations, act handlers, pure rules, phases and seed steps. The physical world only. | `farm`, `herds`, the wild (`engine/wild.py` and `wild/`), `waters`, `process`, `stores`, `gear`, `roads`, `life`, `climate`, `buildings`; most of `night.py` and `verbs.py` |
| **3. Society** | habit and a co-resident group's shared belief, at most ([[QA-18 Where the line is for what the engine may know about a society|QA-18]]); institution kinds as rows; its own operations and queries; the answers to ports the physical side declares | parts of `world.py`, `here.py`, `book.py`, `agreements.py`, `life.py` |
| **4. Minds** (the instrument) | signs and the noticing rule, memory, the prompt, the interface registry, the resolver and the parse; it writes only the mind tables | `signs`, `perceive`, `memory`, `converse`, `prompt`, `core`, `view`, `iface`, `shapes`, `tags` |
| **5. The day** | the one hand-ordered list of phases, which the run and branching both read; the act loop; a day context; the player port; the wiring of society's answers into the physical ports | `run.py`'s loop, `night.night`'s order, `evening`, `fuse`, `settle`, `parties` |
| **6. Run harness** | resume, branching, the command line, the run's start, cost | the rest of `run.py`, `branch.py`, `api.py` |

**The import rule, as allowed edges** (an edge not listed is a breach):

| A module in | May import |
|---|---|
| the kernel | nothing else in the engine |
| a feature (world rules) | the kernel; shared mechanisms; the public names of the features its manifest `requires` |
| a shared mechanism | the kernel; the mechanisms it declares |
| society | the kernel; the world rules' public operations and queries |
| minds | the kernel; the world rules' and society's queries |
| the day | every part above |
| the run harness | every part above |
| a satellite | the engine only through its one touch file; the engine imports no satellite |

The physical side never imports society. Where physics needs a social answer (whose store to draw from by default, whom a use
concerns, where a person sleeps, what follows a birth or a death), it declares a port, and the day wires society's answer into it
(dependency inversion; architecture_society.md).

A counter of backward imports may only fall (contracts.md §5). At d2a08834 there are four: `run.py` imports the capacity model and
the gate check, and `wild/areas.py` imports the generator twice. A fifth, `generate.py` importing `peoplegen`, is a builder inside
`engine/` and leaves with the builders.

**Two knots the sources leave open:**
1. **Where features register signs and prompt lines.** target.md §15 has features registering sign rows and prompt lines into minds
   without importing minds. But minds come after the world rules, so a feature cannot import minds' registry. §16 puts these
   registries in the kernel. Then minds owns only the noticing rule and the rendering. Recommended: §16's answer.
2. **Who calls memory.** target.md §19's memory interface is called from feature code today (roads record a landmark crossed;
   things count what was found). Features cannot import minds. Either a feature emits an event and minds' noticing writes the
   memory (as spec/core/architecture.md already has perception write the mind, [[D1-4 proposalsrun_record.md is adopted as the spec area record|D1-4]]), or what physics keeps about a person
   (practice, familiarity) is the feature's own state, not memory. Recommended: both, by case; [[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]].

### 3. The kinds of things

| Kind | Example | Part |
|---|---|---|
| state fragment, owned by one feature | stocks on parcels; `wild` | kernel assembles; feature owns |
| row, static and switchable by pack | a technique; a wild kind | its feature |
| primitive or named operation, the only writer of a record | `transfer`; `herd.lose` | kernel (generic); feature (named) |
| rule, pure | a renewal rule; spoilage | world rules |
| act handler, returning a result object | the yield kind `stock` | world rules |
| phase | regrowth; the wild's night | registered by its feature, ordered by the day |
| seed step | install waters | its feature |
| sign row, named | a run's dawn cue | registered by its feature |
| query, read-only | what a parcel holds | its owner |
| port | default sources | declared by physics, answered by society |
| player | model, bot, person | behind the day's player port |
| stage | ecology; livelihoods | builder (satellite) |
| reader | c2viz | satellite |

### 4. Registries and their load checks

[[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]] already decides that every registry is checked when it loads. The design adds how:
- **Plain registries first.** Each is a dict, a decorator and its own check, as `renewal.py` and `iface.check` are. A common form
  is extracted only after three exist (target.md §15 item 6). The 24 Nov "one registry form" is the expected result, not the first
  build.
- **Every row schema declares** its fields and types, units and clocks for quantities (spec/core/clocks.md already requires
  clocks of rates), links to other rows by name, its required documentation ([[D2-350 Every act and every technique a person can take is registered with…|D2-350]]), and `decided` (the decisions it builds).
- **The load check fails the world build**, naming the row and the field: a missing field, a bad type, a link that does not
  resolve, a behaviour not registered, two names or aliases the resolver can reach that collide.
- **Registration order is fixed and frozen after load.** Replay compares bytes and the engine iterates in insertion order
  (journal.py:41-44), so moving rows must not reorder them silently.
- **No row compares to a literal.** Code reads a row's properties, links and chosen behaviour; it never compares a row's own name
  to a literal ([[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]]). The count of such sites is a report, not a failing guard (§15 item 7); the failing guards are the
  counters of contracts.md §5.

### 5. Contracts

As contracts.md ([[QA-11 Whether the programme's contracts are expressed as row schemas…|QA-11]]): a contract is a row schema checked at load, a signature checked at registration, and one conformance test
over every registered implementation. Contracts sit only at boundaries: between parts, between features, to satellites, and
across time (the state, the journal, the built world, the prompt and the reply). There are none inside a feature. A contract is
frozen at its second implementation and a machine check.

| Bin | Contracts |
|---|---|
| solidify now | the state's shape (`schema.py`, version 16 at d2a08834); the journal; the chokepoint; keyed draws; `iface.check`; touch files; import direction |
| require when each registry is built | act handler (`ctx` in, result `{ok, code, text, data}` out); rule (pure, `ctx` read-only, no `w`); phase (declares what it writes); seed step; row schemas; sign rows; named predicates; feature manifests |
| named, not frozen | player; built-world schema (c2viz's `world_format/`, [[CA-2 The generator redesign's proposal|CA-2]]); builder stage; reply schema and the instrument's version; read model; society's ports; an engine-side model service (forays) |

**Two additions found on 8 Dec (target.md §21):**
1. **A society-independence property test:** an act a person explicitly chooses has the same physical outcome whatever the
   society's records say. It is [[DA-5 People enforce|DA-5]] made checkable for institutions' rules; whether it holds for rights and claims too is [[QA-16 Whether a law decides only what the society layer holds|QA-16]].
2. **Row schemas callable at runtime,** so a definition agents make ([[QA-17 Whether institutions may later define their own named compositions of…|QA-17]]) is checked as a designer's row is. Needed only if [[QA-17 Whether institutions may later define their own named compositions of…|QA-17]]
   is answered yes.

### What the overhaul leaves room for: features beside it (8 Dec)

Some threads are not part of the overhaul, but depend on core mechanisms the overhaul designs. Zach, 8 Dec: "something next to
it, but kinda its own thing, where we should keep it in mind when building the relevant parts of the restructure but mainly for
designing the core mechanisms that it depends on". The overhaul does not build them. When it builds or freezes a contract they
depend on, it checks the contract against what they need, and writes in the contract's entry what it leaves room for and for
whom. A contract that rules one of them out says so, and Zach is asked. **"Leave room" means do not rule out: nothing in this table
is added to a contract until a first implementation needs it** (contracts.md §1: frozen at two implementations). This was reworded
after an outside review (8 Dec) read the table as things to build.

| Contract (contracts.md) | What to leave room for | For |
|---|---|---|
| **The journal's format** (solidify now) | an event's time within the day: a field that may be empty, meaning "that day" | time within a day ([[WA-2 Time within a day as a spine seam|WA-2]]) |
| **Act handler** (`ctx` in, `ActResult` out) | the time budget in `ctx` (the start and the units available); the units spent in the result; a result that stops part-way at a unit boundary or an encounter, with state to resume or end | [[WA-2 Time within a day as a spine seam|WA-2]]; reacting within the day ([[WA-3 Reacting within the day|WA-3]]): the resumable act, such as a hunt's encounter |
| **Phase** (`phase(day)`, one hand-ordered list) | steps at a time inside the day: the work step as slots on the timeline, with a wake step able to run between two slots | [[WA-2 Time within a day as a spine seam|WA-2]], [[WA-3 Reacting within the day|WA-3]] |
| **Player** (prompt in, reply out) | one call form for every continuation (morning, talk, evening, urgent, wake): a situation, the day so far, a menu from the one schema | [[WA-3 Reacting within the day|WA-3]] |
| **Sign row and its delivery** | delivery at a time, not only at evening: the "day so far" block is the same delivery | [[WA-3 Reacting within the day|WA-3]]; noticing within the day ([[L-176 Noticing in parts of the day, so what is seen at mid-morning can…|L-176]]) |
| **Row schema** | the fuse kinds as one registry of situations in the general row form, not a side table | [[WA-3 Reacting within the day|WA-3]] |
| **Calendar reads** | new code reads the season and daylight through a per-place query | [[WA-2 Time within a day as a spine seam|WA-2]] ([[QA-21 Whether new code reads the season and daylight through a per-place…|QA-21]]) |

[[WA-2 Time within a day as a spine seam|WA-2]] and [[WA-3 Reacting within the day|WA-3]] stand beside [[W-112 Priority thread b|W-112]] and bear on it (`bears_on`), rather than sitting under it.

*8 Dec ([[OA-8 Write the architecture itself as spec records in specarchitecture|OA-8]]): [[DA-7 Within a day|DA-7]] has since decided planning within the day (anchors, sleep as a quantity, chosen durations, effort by class).
Once [[DA-7 Within a day|DA-7]] is built, the night reads each act's units spent and its intensity class, so the act result will carry both. The timeline itself ([[QA-20 Whether time within a day goes into the target and its build order as…|QA-20]], [[QA-25 Whether the timeline is always on in one engine|QA-25]]) is still open. Goods with identity ([[WA-1 Goods with identity|WA-1]], under [[W-112 Priority thread b|W-112]]) adds the pieces moved to
the act result and the goods primitives, if [[QA-40 Whether goods with identity is built as proposed|QA-40]] is answered yes.*

### 6. Patterns adopted and rejected

Adopted (each the standard pattern it is, target.md §20): plain registries with load checks; a functional core and an imperative
shell (pure rules called by phases, analyses and bots alike); command and result objects for acts; an explicit phase list with a
day context; ports and adapters for satellites and for society; the generation pipeline ([[DA-11 World generation is a pipeline of stages|DA-11]]); per-world context; state fragments
with owners; stored bot replays, prompt snapshots and the checkpoint-plus-changes property test; counters that only fall.

Rejected: a full entity-component system (few entity kinds; speed is not the constraint); plugin discovery or an event bus (the
order of effects is the stimulus, so registration is one explicit ordered list); full event sourcing (checkpoints and recorded
replies already give replay); phases sorted by dependency; a long-lived refactor branch; abstracted societies run elsewhere in a
world ([[DA-6 No abstracted societies run elsewhere in a world, for now|DA-6]]).

### 7. The code as it stands

Measured on main at d2a08834 (8 Dec, after pull request 20) unless marked. Counts by pattern are approximate.

| Measure | Now | Earlier figure |
|---|---|---|
| `cybertron2/engine/*.py` | 68 modules, 37,500 lines; `wild/` 3,867 | 36,293 (24 Nov) |
| imports inside functions, `engine/` and `wild/` | 1,073 | 1,034 (6 Dec) |
| engine modules in one import loop, counting imports inside functions | 44 of 68; none at module level | 26 of 44 (16 Nov) |
| backward imports (engine to a satellite) | 4, plus `generate.py` to `peoplegen` | 5 (6 Dec, including the prototype's publisher, now gone) |
| `Here`'s private world reached outside `here.py` | 73 | 73 (6 Dec) |
| `packs.CURRENT`, a module global | read directly once (`verbs.py:876`) and by default in 10 calls that pass no packs | |
| calls to `apply`; primitives | 527; 43 | 521; 43 |
| generic `set` and `set_thing` calls | 236, over 99 literal fields, 24 of them written from two or more modules (a herd's `count` from four; a building's `condition` from four) | 187 + 48; 23 of 100 (7 Dec) |
| modules that touch `s["mind"]` directly | 13 | about 10 (7 Dec) |
| a container's `goods`, read or written | 135 sites in 19 engine files | about 149 in 19 ([[OA-7 Revise the overhaul's build plan|OA-7]]) |
| claims read as truth (`rights`, `may_take`, `can_enter`, `holders`, `claims_on`) | 90 calls in 18 modules | about 90 in 18 (8 Dec) |
| keyed draws (`w.rng`) | 97 | 97 |
| broad `except` | 14 | 21 (24 Nov, another method) |
| yield kinds | 35 kinds in 161 technique rows; `verbs._technique` dispatches in 23 branches, one sending 14 farming kinds to `farm.py`, and tests the kind 5 more times after | 22 branches, 21 kinds (24 Nov) |
| `data.py` defines `MODIFIERS` twice | still | |
| world shape (`WORLD_SCHEMA`) | 16 (nodes' positions, [[W4-1 Node positions|W4-1]]); c2viz's pull request 25 takes 17 | 15 |
| world switches that pick a code path | two left: the climate's (`climate.on`, 8 sites) and written craft lines (`craft_lines.on`, 2 sites in `iface.py`) | |

Since 8 Dec: the first prototype is gone (pull request 7); every world uses the core prompt and record learning ([[DA-10 The peoples world w4 and the multi-model runs world move to the core…|DA-10]], pull request
16); the old rule kinds are gone (pull request 19); the evening, tags and the beliefs view are always on (pull request 20). The
evening step is in `branch.STEPS` ([[WB-1 Report-only CI for code|WB-1]], pull request 13), so rewinding a run with an evening no longer fails on it ([[LA-3 Rewinding or forking a run with an evening or a night's urgent call…|LA-3]]). After this text was measured, pull request 31 removed the old morning
message and twelve functions nothing called (phase 1.6), and Zach accepted further trims before the restructure ([[OA-9 Two further cuts for Zach's yes|OA-9]]: unused world
files, and the wild food fallback, a behaviour change). Issues left from past builds are logged in
`docs/review/41_architecture/leftovers.md`.

### 8. What a build plan must carry

The build plan (proposals/overhaul_build_plan.md, [[WA-7 The overhaul's build plan|WA-7]]) is arch's to rebuild after this ([[OA-7 Revise the overhaul's build plan|OA-7]]). It must carry:
1. **The parts and the import rule** ([[QA-1 Whether the engine is split into six parts, each importing only the…|QA-1]]): the counter of backward imports, and the import loop broken.
2. **Per-world context** in place of `packs.CURRENT`.
3. **The place-scoped gateway** for acts, and `Here`'s world reached only inside it (the counter of 73).
4. **Write ownership** ([[QA-12 Whether to record as a rule|QA-12]]): named operations per record kind, the generic `set` counter falling, and the 24 fields with
   several writers given one owner each.
5. **Pure rules apart from phases**, the meal loop first, so the capacity model calls them ([[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]]).
6. **The player port** ([[QA-8 Whether the players and readers keep two contracts|QA-8]]), which the stored replays also use.
7. **The memory interface** ([[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]]) and the two knots in §2.
8. **State fragments with owners** ([[QA-7 Whether each feature declares the state keys it writes and reads…|QA-7]]), `today`'s keys included.
9. **Feature manifests and rows split by feature** ([[QA-5 Whether every feature declares a manifest|QA-5]]; the cut itself waits on [[QA-35 Whether the architecture overhaul Zach opened on 24 Nov|QA-35]]).
10. **The phase list** read by the run and by branching, the night as named phases, seed steps as a list.
11. **Act results** with refusal codes, carrying units spent and intensity ([[DA-7 Within a day|DA-7]]) and pieces moved ([[QA-40 Whether goods with identity is built as proposed|QA-40]]), built in that final
    shape once.
12. **The shared-mechanism queue** paced by content ([[QA-4 Whether the overdue promotions|QA-4]]), and the list of local mechanisms generated from manifests ([[QA-36 Whether a mechanism has a lifecycle|QA-36]]).
13. **The contract additions** (§5), each when its ask is answered.
14. **Goods with identity** sized honestly (135 sites in 19 files), with its questions ([[QA-40 Whether goods with identity is built as proposed|QA-40]] to [[QA-43 Whether every per-unit state becomes explicit pieces|QA-43]]) answered before phase 2.
15. **The diagnostics stream** ([[QA-37 Whether the engine gets one diagnostics stream|QA-37]]) and **the experiment as its own layer** ([[QA-39 Whether the experiment becomes its own layer|QA-39]]).

## Why

- **The evidence, 24 Nov** (the patterns survey, [[W-110 The engine's design patterns surveyed against the whole engine and…|W-110]]): named branches rising in every area; properties in side tables keyed by
  names; parallel systems (five sign-row formats, about 20 subject walkers, nine name resolvers in one area, nine copies of a work
  built up over days); interface text by hand; world content patched outside the pipeline; silent failures; no registry checked at
  load.
- **The history, 6 Dec** (target.md §16): what holds is what a machine checks at the moment of writing. Rules in prose hold until
  the next hand-over. So the design leans on load checks, counters and CI more than a human team would.
- **The coupling, 7 Dec** (target.md §19, recounted above): nothing owns a record, so any module writes any field.
- Every week of content on the current shape adds parallel systems that the next pass must remove. A shape that new features
  extend, with checks that fail loudly, is cheaper than the repeated repair.

## Alternatives considered

- **Feature packages as written** (feature_packages.md, 16 Nov): the folders and manifests without the mechanisms the surveys found
  missing. It moves code without making content into data. Its principles P1 to P8 and `requires` and `unless` are kept.
- **One registry form designed first** (target.md draft 1, 24 Nov): rejected by §15 item 6; a form designed before two registries
  exist is the "general architecture that breaks".
- **A named-branch guard as the failing check:** 1,600 sites, 300 to be argued legitimate. Rejected for objective counters.
- **Three layers** (core, shared mechanisms, features): replaced by the six parts when the minds (§15), society (§18) and the day
  were found to need their own boundaries.
- **A full entity-component system; an event bus:** rejected (§6).
- **Guards without restructuring:** stops the growth, leaves the parallel systems.

## Open questions

All are asks for Zach. The core shape: [[QA-1 Whether the engine is split into six parts, each importing only the…|QA-1]] (the parts and the import rule), [[QA-36 Whether a mechanism has a lifecycle|QA-36]] (the lifecycle), [[QA-4 Whether the overdue promotions|QA-4]] (promotions paced by
content), [[QA-11 Whether the programme's contracts are expressed as row schemas…|QA-11]] (what a contract is), [[QA-12 Whether to record as a rule|QA-12]] (write ownership), [[QA-7 Whether each feature declares the state keys it writes and reads…|QA-7]] (state fragments), [[QA-5 Whether every feature declares a manifest|QA-5]] (manifests and documentation as data),
[[QA-2 Whether conditions that another system reads|QA-2]] (stable names and named predicates), [[QA-37 Whether the engine gets one diagnostics stream|QA-37]] (the diagnostics stream), [[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]] (the memory interface), [[QA-39 Whether the experiment becomes its own layer|QA-39]] (the experiment as
its own layer), [[QA-8 Whether the players and readers keep two contracts|QA-8]] (players, readers and the runner), [[QA-35 Whether the architecture overhaul Zach opened on 24 Nov|QA-35]] (whether the overhaul replaces [[D2-244 The engine's reworking into feature packages|D2-244]]'s postponement). The kernel's
redesign: [[QA-40 Whether goods with identity is built as proposed|QA-40]] to [[QA-43 Whether every per-unit state becomes explicit pieces|QA-43]]. Society: [[QA-10 Whether society is its own thin part between the world rules and the…|QA-10]], [[QA-16 Whether a law decides only what the society layer holds|QA-16]], [[QA-17 Whether institutions may later define their own named compositions of…|QA-17]], [[QA-18 Where the line is for what the engine may know about a society|QA-18]]. Levels: [[QA-19 Whether behaviour|QA-19]], [[QA-24 Whether levels of abstraction|QA-24]]. The day: [[QA-20 Whether time within a day goes into the target and its build order as…|QA-20]], [[QA-21 Whether new code reads the season and daylight through a per-place…|QA-21]], [[QA-25 Whether the timeline is always on in one engine|QA-25]]; wakes [[QA-22 Whether reacting within the day goes into the target as the third use…|QA-22]],
[[QA-23 Whether reacting within the day is designed as the fuse registry made…|QA-23]]; a schema held for a stretch [[QA-28 Whether the reply schema is held fixed for a whole stretch|QA-28]]. Landing and a design pause: [[QA-27 Landing the overhaul's work|QA-27]].

## Affects

The whole engine; spec/architecture/ (arch's); spec/core/ (37.4's: architecture.md, round.md, world_schema.md); spec/process/
how_we_work.md; feature_packages.md (superseded in part: its principles kept); the build plan.

## History

- 7 Dec 2026: accepted in part: [[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|DA-4]] (Code (cybertron2/, c2viz/, tests/, tools/, pyproject.toml) lands on main only th).
- 7 Dec 2026: accepted in part: [[DA-3 The architecture's checks|DA-3]] (The architecture's checks (load check, schema test, counters, conformance and pr).
- 6 Dec 2026: accepted in part: [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]] (Analyses (the capacity model, the gate check) hold no physics of their own: they).
- 6 Dec 2026: accepted in part: [[DA-1 World generation is a pipeline of stages, each adding to one world…|DA-1]] (World generation is a pipeline of stages, each adding to one world file (land, e).
- **24 Nov 2026:** opened by 37.2 at Zach's ask, from the patterns survey ([[W-110 The engine's design patterns surveyed against the whole engine and…|W-110]]: C and D complete, A and B part way), the wave's
  regression audit, the gaps audit and the waters' generality read, as one of two priority threads (with [[W-111 Priority thread a|W-111]]).

- **24 Nov 2026 (later): taken over by session arch.** Surveys A and B, checked against the brief, carry every section it asks
  for (mechanisms, branches, misfits, taxonomy, history, process, verdict, cost); "stopped part way" above was written before their
  last commits. B's two further misfits are capacity and room, and populations with classes (B §3.5, §3.6).
  Zach framed the thread (24 Nov, not a decision): "Your main purpose is not to build, but to design a new target architecture,
  seeing how the engine ACTUALLY works, how this would be better served / ported into a data-central way that is more extensible but
  simultaneously fluid ... Extensibility is key with new things being able to be built and isolated in their new features etc. that
  ideally work through existing shared primitives, or introduce some new basic mechanism or specifics if necessary, that may later be
  generalised into core primitives." arch's reading, to be worked into the target: a mechanism has a **lifecycle** (specific inside
  one package, then promoted into the core when a second feature needs it), so the target is a small core, fixed seams, a
  containment rule for specifics and a promotion rule, not a full set of general mechanisms fixed in advance (the surveys' 25 or so
  missing patterns are candidates to promote, not a list to build); mechanisms stay code with declared extension points and rows
  carry properties, not logic (no rule interpreter: [[D2-354 The architecture is a healthy balance, not a strict one|D2-354]]'s rigid end); and the architecture fixes only the half of the ad hoc code
  that went ad hoc because the primitives could not be extended (A §7.3): the other half needs the guards and the review rules.

- **24 Nov 2026 (later): target architecture, draft 1** (session arch, `docs/review/41_architecture/target.md`), from the code
  (the chokepoint, the act hub, the sign walker, the night, process rows, packs, renewal) and the four surveys. Its questions for
  Zach: the shape; conditions in one grammar where another system reads them; the replay policy; content waiting only for the
  promotion it needs. Not yet done: the map (step 3), the migration and its estimates (step 4) against today's 36,293 engine lines.
- **24 Nov 2026 (later): the map, first pass** (session arch, `docs/review/41_architecture/map.md`): the surveys' 395 rows placed
  in the target by their own pattern labels (36 by hand): about 68 core, 290 shared mechanisms, 38 owned by features. Signs (57)
  and acts (35) are the largest jobs; set gear fits worst (13 of 16 need work) and is proposed as the acceptance test; the
  migration's main move is pulling features' specifics out of the shared paths into their rows, not moving folders. Named
  branches: about 1,600 sites, about 800 to become properties, about 300 legitimate, about 350 side-table entries.
- **24 Nov 2026 (later): the migration and its estimate, first pass** (session arch, `docs/review/41_architecture/estimate.md`):
  phases 0 (golden journals, prompt snapshots, the diagnostics table: none exist in `tests/` today) to 2 change no behaviour and
  stop the growth (9 to 15 builder-days); the promotions (35 to 52) are paced by the content that waits on each; in all 44 to 67,
  against feature_packages.md's 26 to 39 on an engine then 20,400 lines (now 36,293 in `engine/`).
- **24 Nov 2026 (later): two explorations from Zach** (target.md §11, §12; [[D2-277 Every idea explored in conversation is written down before moving on|D2-277]]). A feature's folder: a fixed layout of known
  names (manifest, schema, rows, behaviours, `local/` for private mechanisms, `with_*` integrations, tests); nothing outside a package
  imports its `local/`, which makes promotion mechanical. Documentation as data: each registry's schema names its required
  documentation; pages generated from the registries (the generated half cannot drift), a short written `doc` kept apart from the
  agent-facing `does` ([[D2-350 Every act and every technique a person can take is registered with…|D2-350]]), and `decided: [...]` on every registration, so decisions with no code and code with no decision are
  a query. Ask [[QA-5 Whether every feature declares a manifest|QA-5]].
- **6 Dec 2026: ids renumbered; the systems around the engine; what else to settle** (session arch; target.md §13, §14). After a
  twelve-day gap, the merge with main found this thread's asks [[Q-102 The interface's size|Q-102]] to [[Q-106 The lamprey's second fault|Q-106]] clashing with other sessions' ids; they are now [[QA-1 Whether the engine is split into six parts, each importing only the…|QA-1]]
  to [[QA-5 Whether every feature declares a manifest|QA-5]] ([[DV-1 Every new record id|DV-1]]; session arch has the code `A`), defaults moved to 10 Dec. At Zach's ask ("aren't there some systems that are
  related to the engine but not actually part of it?"), the systems around the engine were read from the imports:
  - builders, analyses, players and readers, with about 4,500 of their lines inside `engine/` and `wild/` outside it;
  - two imports running backwards (`run.py` imports the capacity model and the gate);
  - a capacity model that partly copies the night;
  - c2viz drawing old runs with today's tables.

  Proposed: four contracts in one direction, a runner outside the engine, and the acceptance test widened to "placed, counted,
  drawn and documented with no satellite edited". Also ranked what else to settle before scoping: settings paths ([[QA-6 Whether worlds off the standard settings|QA-6]]), state
  keys ([[QA-7 Whether each feature declares the state keys it writes and reads…|QA-7]]), the satellites' contracts ([[QA-8 Whether the players and readers keep two contracts|QA-8]]), names across registries, re-baselining the map and estimate, and a freeze through
  phases 0 to 2. Keyed randomness was found already held. Phase 0 has not landed.
- **6 Dec 2026 (later): an independent read, and the architecture revised** (target.md §15). At Zach's ask, a reviewer on a
  different model read the code before the draft. It agreed on the spine and the four breaking shapes. Its corrections, checked in
  the code and taken:
  - the minds (senses, prompt, parse) are their own part, the experiment's instrument;
  - pure rules become a first-class kind, so analyses call them ([[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]]);
  - state ownership goes at the centre;
  - `packs.CURRENT` becomes per-world;
  - three plain registries come before any general form;
  - four objective counters replace the named-branch guard as the failing check;
  - readers use an exported read model;
  - the condition grammar, the fixed folder layout and most of §12's trace machinery are deferred;
  - promotions are left to content work.

  The first step is revised to stored bot-played replays and prompt snapshots, as test code needing no freeze (offer [[OA-1 Build the migration's safety net now, as test code only|OA-1]]).
- **6 Dec 2026 (later): a second read, of the history, Zach's concerns and the deferred work** (target.md §16). The read covered all
  2,330 commits, the documentation, and Zach's quoted concerns. It found that what holds is what is checked mechanically when it is
  written, while rules in prose do not hold. No CI runs a test. Changes taken:
  - enforcement (a CI job) comes first, with [[OA-1 Build the migration's safety net now, as test code only|OA-1]] (ask [[QA-9 Whether a CI job on every push runs a small set of stored bot-played…|QA-9]], against [[D2-355 Tests a change runs only the tests of the modules it touches|D2-355]]);
  - the fixtures cover several worlds;
  - the settings-path freeze comes before the registries;
  - the cheap half of the decision trace is restored;
  - no hand-kept lists;
  - names are unique by construction;
  - `data.py` is split early.

  Seven deferred threads were built in the architecture on paper. Five need a missing kind: versioned state fragments, a world-file
  schema, named predicates, an engine-side model call, and units and clocks in every check. Institutions are not shown to fit and
  are named as an open boundary. Corrected: the content freeze held (148 engine lines since 25 Nov). The target is to be rewritten
  as one document.
- **6 Dec 2026 (later): further separations, and the economy as a generated view** (target.md §17). Proposed separations:
  - the words agents read, from the rows' mechanics;
  - calibrated parameters, from structural rows;
  - the experiment (arms, players, seeds), from world files and engine settings;
  - social structure, from the physical world ([[L-106 MAJOR what the engine remembers and settles for agents, and…|L-106]]);
  - physics, from procedures.

  The 13 Nov economy graph no longer runs (a row field changed shape). Patched in a scratch copy, it shows about fifteen flows
  written by hand because they live in procedures. Proposed: an economy atlas generated from the registries and joined to the
  research web, coloured built, decided, deferred or beyond the border, with a run's actual flows from the journal (offer [[OA-2 Build the economy atlas as a reader|OA-2]]).
- **7 Dec 2026: separating the social structure from the physical world** (target.md §18; [[L-106 MAJOR what the engine remembers and settles for agents, and…|L-106]], [[D2-299 Forest law, hunting rights and the woods' other institutions come…|D2-299]]). The spec already says
  physics never refuses for want of a right (`spec/world/holding.md`), but about 400 reads of households and claims sit across 30
  modules, and rights are methods of the world object. Proposed:
  - a social part that physics never imports, meeting it through five declared ports (default sources, concern, home, life
    events, settlement);
  - institution kinds as rows, with the household as the first;
  - a `society` section in the world file, so an arm can change the society on the same land.

  Ask [[QA-10 Whether society is its own thin part between the world rules and the…|QA-10]]. Also corrected §17: of the economy graph's hand-written flows, some are now rows (the rack) and some sit in tables the
  script does not read (the beaver's site). Others are bespoke code (hens laying, bedding, the tallow light, the cat, the pack ox's
  hay, meat rotting by size). What a good is for has no general mechanism; uses as a row field is proposed.
- **7 Dec 2026: the programme's contracts** (`docs/review/41_architecture/contracts.md`, at Zach's ask). With no type checker
  running, a contract here is a row schema checked at load, a signature checked at registration, and one conformance test over
  every registered implementation. Contracts sit only at boundaries (parts, features, satellites, and across time); none inside a
  feature. A contract is frozen when it has two implementations and a machine check. In three bins:
  - solidify now: the state's shape (`schema.py` already does this), the journal, the chokepoint, keyed draws, `iface.check`,
    touch files, import direction;
  - require with each registry: act handlers, rules, phases, seed steps, row schemas, sign rows, predicates, manifests;
  - named, not frozen: player, world-file schema, stages, reply schema, read model, society ports, model service.

  Ask [[QA-11 Whether the programme's contracts are expressed as row schemas…|QA-11]]. Corrected target §14: the state's shape is declared and versioned; it lacks owners, types and units.
- **7 Dec 2026: coupling measured** (target.md §19). Zach asked whether the code is a mess of things written across each other.
  At the joins, yes:
  - 187 of 521 chokepoint calls are the generic `set`, and 23 fields are written from two or more modules;
  - minds are written directly from about ten modules and read by physics;
  - the player is one function with branches, and the bot is handed the world.

  Proposed three encapsulations: owned records with named primitives, a memory interface, and a player port. Each also gets an
  invariant in contracts.md §5.
- **7 Dec 2026: CI decided ([[DA-3 The architecture's checks|DA-3]]); when it runs, and code on branches** (contracts.md §7 to §9). Tools measured (ask [[QA-13 Which dev tools to adopt, run in CI|QA-13]]).
  - **The trigger:** pushes to `main` that touch code, in two tiers. A red `main` is fixed first by its maker.
  - **Zach's suggestion of feature branches:** taken, as short-lived branches with pull requests and required checks for code, and
    records kept straight to `main`. Unfinished features are merged dark behind their pack.
  - **The evidence against long-lived branches:** one session branch is 319 commits off `main` after ten days. Ask [[QA-14 Whether code|QA-14]].
- **7 Dec (the social layer in the engine, target §18b):** Zach: "Can we go back to the institutional machinery... how would this
  layer exist in the engine?"
  - **Read from the code:** the four tables (institutions, claims, books, agreements) exist. One institution kind is ever made, and
    the household's kind is constants spread through world.py, book.py and life.py.
  - **The layer:** institution kinds as rows, named operations as the only writers, queries as the only readers, its own phases,
    and the ports' answers.
  - **Rules:** either 37.4's clause menu or 37.2's widened book grammar fits, through law.md's three channels. That choice stays
    with [[W-86 Households generalised into institutions and laws|W-86]]'s owners.
  - **Correction to §18:** the code meets rights in two places the five ports missed: a barred door (a sixth port, the key) and
    the refusal to put goods into another's store, while taking from it is allowed as theft.
  - **Open:** whether an institution's rule may make the engine refuse its own members ([[D4-23 Holding is a recognised claim|D4-23]] and holding.md say yes; the book and
    [[L-173 Rules as the grammar of norms|L-173]], [[L-174 Remove the engine's automatic detection and telling of breaches and…|L-174]] say no). Ask [[QA-15 Whether an institution's rule may make the engine refuse its own…|QA-15]]. The claims gap stays [[L-106 MAJOR what the engine remembers and settles for agents, and…|L-106]].
- **7 Dec (people enforce; what a law may decide; laws societies write, target §18c):** Zach: "People enforce." Recorded as [[DA-5 People enforce|DA-5]],
  closing [[QA-15 Whether an institution's rule may make the engine refuse its own…|QA-15]] and replacing [[D4-23 Holding is a recognised claim|D4-23]]'s refusal clause. 37.4 is asked to rewrite holding.md ([[CA-1 specworldholding.md|CA-1]]).
  - **Against Cybertron 1's law** (archive tag): Python laws on 15 hooks could block or tax any primitive and move goods at a
    distance, through 180 functions. That needed the Board, the Fixer and gas, and was gamed.
  - **Proposed line:** a law decides only what the society layer holds. Its test: an act a person explicitly chooses has the same
    physical outcome whatever the records say. Two code paths break the test today (the barred door's key; putting goods into
    another's store). Ask [[QA-16 Whether a law decides only what the society layer holds|QA-16]].
  - **Zach's macro question:** institutions may define named compositions of the society operations, with no loops, checked when
    defined, spreading as text, staged after [[W-86 Households generalised into institutions and laws|W-86]]. Ask [[QA-17 Whether institutions may later define their own named compositions of…|QA-17]]. Weak points: over-obedience, defaults as real power, prompt budget.
- **7 Dec (what the engine may know about a society, target §18d; exploration):** Zach asked whether even recording is overreach,
  since record-keeping "should be technology", and where the line should be.
  - **Candidate tests:** the engine compresses only what a group did without a tool or a specialist; it never holds a social fact
    nobody could be wrong about.
  - **What that leaves the layer:** habit (the book) and a co-resident group's shared belief. That is the feasibility floor for the
    night, homes, default draws and succession.
  - **Where the rest goes:** records become objects in the world (documents not yet built), memory stays in minds, and agreements,
    collection and enforcement are speech and acts.
  - **Corrections and holds:** §18c's table is marked as overreaching by these tests. [[DA-5 People enforce|DA-5]]'s text is trimmed to what Zach said. The
    defaults of [[QA-10 Whether society is its own thin part between the world rules and the…|QA-10]], [[QA-16 Whether a law decides only what the society layer holds|QA-16]] and [[QA-17 Whether institutions may later define their own named compositions of…|QA-17]] are put on hold. Ask [[QA-18 Where the line is for what the engine may know about a society|QA-18]], with no default.
  - **Weak points:** LLM memory is not human memory; the cost moves to reading; it loads an unbuilt document system; customs
    already live in minds ([[D4-64 Lines kept for good, passed on through care, replacing customs|D4-64]]); the group's size is unchosen. It may run as a world option ([[L-106 MAJOR what the engine remembers and settles for agents, and…|L-106]]'s direction).
- **7 Dec (institutions as uses of media; what a growing society needs, target §18e; exploration):** Zach asked whether
  institutions living only in the media people use falls short as societies scale.
  - **The answer given:** yes, in four ways: missing media, no medium for common knowledge, time (seed institutions in their
    media, [[D4-21 Worlds are seeded as a society with a past|D4-21]]), and population cost.
  - **The media sorted:** twelve problems of a growing society, each with its medium and whether it is built.
  - **Ranked first:** marks and provenance; documents with seals; common knowledge through gatherings; holding a person;
    signals.
  - **Not to add:** reputation, legitimacy or trust meters. The society layer stays thin.
  - **Recorded:** deferred [[LA-1 The media a growing society needs, as world and information features…|LA-1]].
- **8 Dec (where to draw the line for abstraction, target §18f; exploration):** Zach asked whether to abstract more for higher-level
  behaviour at lower cost, and whether to support several lines.
  - **The split:** compression (the same world, cheaper) against granting (a free capability, which is a different society and an
    arm).
  - **Candidate line:** identity and media always at full resolution; behaviour and production vary.
  - **Rules for many compression levels:** one interface, calibrated against the fine level by a conformance test, one rule for
    changing level.
  - **Granting:** whole-feature packs only.
  - **Limit:** a coarse level cannot originate institutions; emergence needs the fine level.
  - **Recorded:** ask [[QA-19 Whether behaviour|QA-19]], with no default.
- **8 Dec (everything explored, against the architecture, target §21):** Zach ruled out abstracted societies running elsewhere,
  for now ([[DA-6 No abstracted societies run elsewhere in a world, for now|DA-6]]); the question of levels of behaviour and recipes is narrowed to that ([[QA-19 Whether behaviour|QA-19]]).
  - **The check:** every explored item placed in the architecture.
  - **Simplifies:** people enforce ([[DA-5 People enforce|DA-5]]) and the thin society part (four ports, not five).
  - **Fits with additions:** runtime definitions need row schemas callable at runtime; signals need a reach across edges;
    gatherings need events to carry who was present.
  - **Needs redesign:**
    1. goods with identity, in the kernel (documents, marks, seals, keys, provenance; containers hold only counts);
    2. claims and rights as truth (about 90 call sites in 18 modules);
    3. the agreements ledger ([[L-106 MAJOR what the engine remembers and settles for agents, and…|L-106]]).

    Redesign 1 comes first; offer [[OA-4 Design goods with identity|OA-4]].
- **8 Dec (what reality and society are missing; the spine test; time within a day, target §22; exploration):**
  - **The test for "now or later":** a seam goes in now if the aspect changes the shape of what every feature touches (the tick,
    the event record, the act's contract, the location model, the identity of things).
  - **Time within a day passes it.** It is a promotion of nine one-off timings, and it fixes three present faults: acts ordered by
    plan index, not hour; a theft seen by anyone at the node that day; no noticing within the day.
  - **The seam:** a timeline with named parts as rows; act spans from the units spent; events carry their time; an optional
    `when`. Ask [[QA-20 Whether time within a day goes into the target and its build order as…|QA-20]].
  - **Space:** the graph scales, but there is one calendar (47 reads), planar weather fields and one regional weather machinery.
    A per-place season and daylight query for new code. Ask [[QA-21 Whether new code reads the season and daylight through a per-place…|QA-21]].
  - **Named and not built:** information only by carrying; once-a-day decisions; flat containers (goods_with_identity.md open
    question 6).
- **8 Dec (waking people within the day, and what a call costs, target §23; exploration):** Zach asked whether cached
  conversations make small mid-day calls cheap enough to react within the day, and about the body.
  - **Measured** on run water_runs_models_r1's journal, at list prices (script `docs/review/41_architecture/wake_cost.py`):
    - a continued talk call, the nearest thing to a wake, costs $0.027 on Opus 5.5 (a start costs $0.25; with restarts, talk
      calls average $0.05);
    - an agent-day costs $0.26 at 3.8 calls;
    - conversation starts are 65 to 71% of the cost.
  - **Answer:** cheaper, not free. Each wake re-reads the whole conversation (about 33k tokens) and writes its message at the
    1-hour rate. The rate of waking sets the cost. Constraints: the one schema, a barrier per step (98 s median), and [[D2-80 Fuse events are rare|D2-80]]'s rare
    urgent call.
  - **Shape:** three tiers, as the third use of the time seam: standing orders with no call; a gated, capped wake; and a wake that
    continues the conversation in the same schema. Ask [[QA-22 Whether reacting within the day goes into the target as the third use…|QA-22]].
  - **The body** is 37.2's ([[W-87 Health, fatigue and illness|W-87]], [[L-9 Disease (mortality, the sick, immunity, nursing, a healer)|L-9]], [[L-157 Rest days, with health, fatigue and illness|L-157]], [[L-168 Strength as an aptitude|L-168]]). It needs only the time seam and co-presence from the spine.
- **8 Dec (what wakes a person, how a sudden moment is decided, four cases, target §23b; exploration):** Zach asked who sets the
  triggers, whether a sudden moment is decided differently, and how attack, meeting, lookout and hunt would work.
  - **The general form exists:** the fuse registry (sense, detection, fuse, choices, default, by kind). Its limits: night and road
    only, engine kinds only, one call a night.
  - **Shape:** four sources (world events, appointments, the person's own capped watches, stages inside long acts); one gate; one
    decision form, in which situations differ only in what is sensed, the time to respond and what is afforded; and a resumable
    act, the one new and hard piece.
  - **Corrected in §23:** book rules act only with units left over and read four fixed signs, so they do not interrupt a plan today.
  - **Unmeasured:** whether models write conditions. No published run has the rules grammar. Ask [[QA-23 Whether reacting within the day is designed as the fuse registry made…|QA-23]].
- **8 Dec (the records restructured into sub-threads):** Zach asked that this work be recorded with the proper tooling as
  sub-threads, not as sections of one long note. [[D2-277 Every idea explored in conversation is written down before moving on|D2-277]] already required this: an explored idea goes into its own proposal, linked
  to its thread. Under [[W-112 Priority thread b|W-112]]:
  - **Time within a day:** [[WA-2 Time within a day as a spine seam|WA-2]], proposals/time_of_day.md ([[QA-20 Whether time within a day goes into the target and its build order as…|QA-20]], [[QA-21 Whether new code reads the season and daylight through a per-place…|QA-21]]).
  - **Reacting within the day:** [[WA-3 Reacting within the day|WA-3]], proposals/within_day_wakes.md ([[QA-22 Whether reacting within the day goes into the target as the third use…|QA-22]], [[QA-23 Whether reacting within the day is designed as the fuse registry made…|QA-23]]). It waits on [[WA-2 Time within a day as a spine seam|WA-2]], and adds the day so far at
    Zach's point.
  - **The society layer:** [[WA-4 The society layer and what the engine may know about a society|WA-4]] ([[QA-10 Whether society is its own thin part between the world rules and the…|QA-10]], [[QA-15 Whether an institution's rule may make the engine refuse its own…|QA-15]] to [[QA-18 Where the line is for what the engine may know about a society|QA-18]], [[CA-1 specworldholding.md|CA-1]], [[LA-1 The media a growing society needs, as world and information features…|LA-1]]).
  - **Levels of abstraction:** [[WA-5 Levels of abstraction|WA-5]] ([[QA-19 Whether behaviour|QA-19]]).
  - **Checks and CI:** [[WA-6 Checks and CI for the overhaul|WA-6]] ([[QA-9 Whether a CI job on every push runs a small set of stored bot-played…|QA-9]], [[QA-13 Which dev tools to adopt, run in CI|QA-13]], [[OA-1 Build the migration's safety net now, as test code only|OA-1]], [[OA-3 Make DA-4 enforceable|OA-3]]).
  - **Goods with identity:** [[WA-1 Goods with identity|WA-1]], as before.

  [[WA-4 The society layer and what the engine may know about a society|WA-4]] to [[WA-6 Checks and CI for the overhaul|WA-6]] get their own proposal files at the target's rewrite. Their content is in target.md §15 to §18f until then. The
  core asks stay on [[W-112 Priority thread b|W-112]].
- **8 Dec (features beside the overhaul):** at Zach's view that the within-day work is "next to it, but kinda its own thing",
  [[WA-2 Time within a day as a spine seam|WA-2]] and [[WA-3 Reacting within the day|WA-3]] were moved from under [[W-112 Priority thread b|W-112]] to stand beside it (`bears_on` [[W-112 Priority thread b|W-112]]). The proposal gained a section, "What the
  overhaul leaves room for": seven contracts, and what each must not rule out. It turns "keep it in mind" into a check made when
  each contract is built.

- **8 Dec (an outside review, checked against the code: docs/review/41_architecture/review_8dec.md):** of 29 claims, 22 hold, 5
  hold in part, and 2 are false. Found or confirmed:
  - rewinding or forking any run with an evening fails (`branch.order`; [[LA-3 Rewinding or forking a run with an evening or a night's urgent call…|LA-3]], 37.4's);
  - replay is byte-sensitive to dict insertion order;
  - the generator redesign does not cite [[DA-1 World generation is a pipeline of stages, each adding to one world…|DA-1]] ([[CA-2 The generator redesign's proposal|CA-2]]);
  - the asks on the target's shape, conditions and satellites ([[QA-1 Whether the engine is split into six parts, each importing only the…|QA-1]], [[QA-2 Whether conditions that another system reads|QA-2]], [[QA-8 Whether the players and readers keep two contracts|QA-8]]) were stale; their defaults are held;
  - the safety net is scoped ([[OA-1 Build the migration's safety net now, as test code only|OA-1]]);
  - "leave room" is reworded;
  - landing and a design pause are asked ([[QA-27 Landing the overhaul's work|QA-27]]).

- **8 Dec (rewritten as one current text, offer [[OA-8 Write the architecture itself as spec records in specarchitecture|OA-8]]; this entry by a subagent under [[WA-7 The overhaul's build plan|WA-7]]):** Zach: "Get an agent to write the
  architecture, making sure it has the correct context and isn't working from things out of date." The build plan, written from
  target.md, had lost the core of the design: the split into parts with a one-way import rule.
  - **What changed in this file:** the sections "Start here", "What has been going wrong", "The hypothesis and what the surveys
    found missing" and "The proposal (the work of this thread)" are replaced by the current design (§1 to §8). The evidence they
    held is summarised under Why; the 24 Nov text is in git and in target.md. "What the overhaul leaves room for" is kept, with a
    note for [[DA-7 Within a day|DA-7]] and goods with identity. The Status line now names [[DA-11 World generation is a pipeline of stages|DA-11]] ([[DA-1 World generation is a pipeline of stages, each adding to one world…|DA-1]] was replaced) and the Owner is arch.
  - **The parts:** target.md §15's five parts, with §18's society part between the world rules and the minds, §18d and §21's
    shrinking of it, §19's write ownership, §21's goods in the kernel and [[DA-7 Within a day|DA-7]]'s day. Six parts in all, with the import rule written
    as allowed edges. Two knots the sources leave open are named (§2): where features register signs, and who calls memory.
  - **Split into files:** one proposal per part (kernel, world rules, society, minds, levels, the day, the harness, the
    satellites), linked from the table at the top.
  - **Recounted on main at d2a08834** (§7): the engine is 37,500 lines in 68 modules; 44 of them form one import loop through
    imports inside functions; four backward imports remain; generic `set` calls rose from 235 to 236.
  - **Asks:** [[QA-1 Whether the engine is split into six parts, each importing only the…|QA-1]], [[QA-2 Whether conditions that another system reads|QA-2]], [[QA-4 Whether the overdue promotions|QA-4]], [[QA-5 Whether every feature declares a manifest|QA-5]], [[QA-8 Whether the players and readers keep two contracts|QA-8]] and [[QA-10 Whether society is its own thin part between the world rules and the…|QA-10]] rewritten to the current design, keeping their first wording in their bodies;
    new: [[QA-36 Whether a mechanism has a lifecycle|QA-36]] (the lifecycle), [[QA-37 Whether the engine gets one diagnostics stream|QA-37]] (the diagnostics stream), [[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]] (the memory interface), [[QA-39 Whether the experiment becomes its own layer|QA-39]] (the experiment as its own
    layer), [[QA-40 Whether goods with identity is built as proposed|QA-40]] to [[QA-43 Whether every per-unit state becomes explicit pieces|QA-43]] (goods with identity and three of its questions).
  - **Decided parts** were written into spec/architecture/ (kernel, world rules, society, minds, the day, the harness, principles),
    each holding only decisions; target.md gained a pointer line at its top.

## Sources

target.md §1 to §23b (docs/review/41_architecture/), read in full on 8 Dec, later sections taken over earlier ones; contracts.md;
review_8dec.md; legacy_paths.md; estimate.md and map.md (24 Nov, not re-based); how_a_day_runs.md; feature_packages.md;
engine_overhaul.md ([[D4-103 The engine overhaul goes ahead, in phases|D4-103]]); goods_with_identity.md; time_of_day.md; within_day_wakes.md; overhaul_build_plan.md;
enforcement_redesign.md ([[WR-1 Record-keeping to enforcement redesign|WR-1]]); the patterns survey (docs/review/37_growth/02zzzm_patterns/); decisions [[D2-243 The verbs and the livelihood archetypes are reshaped first, as their…|D2-243]], [[D2-244 The engine's reworking into feature packages|D2-244]], [[D2-350 Every act and every technique a person can take is registered with…|D2-350]],
[[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]] to [[D2-357 D2-306 as meant|D2-357]], [[D4-103 The engine overhaul goes ahead, in phases|D4-103]], [[DR-1 Substitute, don't layer|DR-1]], [[DR-2 Shared records and decisions live on main, never stranded on feature…|DR-2]], [[DA-1 World generation is a pipeline of stages, each adding to one world…|DA-1]] to [[DA-12 The overhaul's code reaches main one step at a time|DA-12]]; the code on main at d2a08834.
