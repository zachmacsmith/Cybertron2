---
id: docs/cybertron2/proposals/architecture_overhaul.md
kind: proposal
updated: "2026-12-08"
---
# The engine's architecture overhauled: general mechanisms over typed rows, with systems owning only their own specifics

*proposal · discussion (24 Nov); target draft 1 with Zach (QA-1 to QA-5). Nothing decided, nothing built. · `docs/cybertron2/proposals/architecture_overhaul.md`*

> the engine's architecture overhauled: one registry form checked at load, core, shared mechanisms and features, a feature's own mechanism promoted at its second user; built on feature_packages.md and engine_overhaul.md ([[W-112 Priority thread b|W-112]])


**Status:** discussion, accepted in part: [[DA-1 World generation is a pipeline of stages, each adding to one world…|DA-1]], [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]], [[DA-5 People enforce|DA-5]], [[DA-6 No abstracted societies run elsewhere in a world, for now|DA-6]] (6 to 8 Dec 2026; opened 24 Nov 2026), opened at Zach's ask. Builds on `feature_packages.md` (16 Nov, ready for a decision, not
built). Nothing decided beyond the decisions it cites.
**Owner:** to be assigned (a new session takes it; 37.2 hands over). **Thread:** [[W-112 Priority thread b|W-112]] (priority thread b), with the patterns
survey [[W-110 The engine's design patterns surveyed against the whole engine and…|W-110]] under it.

## Start here (for the agent taking this thread)

1. Read CLAUDE.md, `docs/cybertron2/spec/process/how_we_work.md` ([[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]] to [[D2-357 D2-306 as meant|D2-357]]), `engine_overhaul.md` (37.4's process model,
   [[D4-103 The engine overhaul goes ahead, in phases|D4-103]], accepted 7 Nov: the earlier overhaul this one must fit), `feature_packages.md` in full (the earlier
   plan: six categories, the kind registry, packages with manifests, `requires` and `unless`, phases 0 to 5, 26 to 39 builder-days)
   and its inventory (`docs/review/40_feature_packages/inventory_A.md` to `inventory_E.md`).
2. The patterns survey ([[W-110 The engine's design patterns surveyed against the whole engine and…|W-110]]), `docs/review/37_growth/02zzzm_patterns/`: `brief.md` (the hypothesis and the questions),
   `C_people.md` and `D_senses.md` (complete), `A_physics.md` and `B_making.md` (stopped part way: their summaries are written,
   the rest is to finish), and the branch counters beside them.
3. The evidence of how things broke: `docs/review/37_growth/02zzzh_hunt_fish/wave_regressions.md`, `prompt_compare.md`,
   `build_gaps.md`; `docs/review/37_growth/02zzzl_waters_calib/generality.md`.
4. `python3 tools/records.py surface [[W-112 Priority thread b|W-112]]` and `surface [[W-110 The engine's design patterns surveyed against the whole engine and…|W-110]]`.
5. Coordinate with [[W-111 Priority thread a|W-111]] (the stable engine for runs, `stable_engine_for_runs.md`): experiments run on a pinned tag; this thread
   changes `main` in small merges after the tag and never under a running experiment.

## Summary

Zach (24 Nov): "I seem to keep aiming for supposedly general architectures and then they break and you build around them.
Building upon the previous proposed architectural reshuffle, I need to dig into everything and figure out how I should shuffle to
support the new processes." The engine has general parts that work (the primitives and chokepoint, the renewal registry, the food
web over kinds' rows, techniques as rows, the sign row and the noticing rule), but each content wave has added mechanisms beside
them rather than through them, faster than the clean-up passes remove them. This thread designs the target architecture and the
way to reach it, so that most of the world is data on shared, extendable mechanisms, systems own their specifics inside
themselves ([[D2-354 The architecture is a healthy balance, not a strict one|D2-354]]), and the process keeps it so without Zach having to ask ([[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]]).

## What has been going wrong (the evidence so far)

- **Branches on named things are rising:** in area A from about 0.7 to 1.2 per 100 lines (23 Oct to 14 Nov) to 3.4 to 3.9 in the wave
  (A_physics §8); in area D from 24.7 to 33.4 per 1,000 lines at every snapshot (D_senses §6). Counted by the surveys: A 393 sites
  (about 250 should be properties), B 345 (about 265), C 375 (282 added in the wave), D 508 (about 150 in functions should be
  properties).
- **Properties transposed into side tables keyed by names:** about 45 in A, about 30 in B, 192 entries in C's modules (e.g.
  `learning.CLASS_OF`, the book's `KIND_GOODS` and `SEEN`, three disagreeing lists of verb names), so "the row" is assembled nowhere
  and checked nowhere.
- **Parallel systems instead of extensions:** five sign-row formats; about 20 subject walkers; nine name resolvers in area C alone
  that disagree; seven separate matchers of intentions; three familiarity curves; condition logic in four modules; nine copies of
  "a work built up in units over days".
- **Interface and text by hand:** the act table replaced by eleven hand-written sentences ([[W-100 Build stage 4, signs, people and worlds|W-100]]), 95 hand-written event lines in
  the act handlers, word-list parsing of replies and of the book's "seen" conditions (false firings: "few fish rising" fires a rule
  on "the river rising").
- **World content patched outside the pipeline:** resident fish stocked by makers, runs on set nights, households pinned, the
  river's size lost at the land-to-world write.
- **Half-built decisions and silent failures:** [[D2-306 Material got at the site of a work|D2-306]] and [[D2-304 An unnamed act on several of one's own things at a place|D2-304]] built in half; the founders' skipped ids, an unknown cue key,
  raising sign conditions, an attend's fallback, all silent; no registry checked at load.
- **Process:** briefs named feature units ([[D2-244 The engine's reworking into feature packages|D2-244]]) but not the rule against names; reviews checked behaviour and tests, not shape;
  replay kept old paths alive with no rule for when they may go; infrastructure passes came one to two weeks after the spread they
  repair (D_senses §7, C_people §6).

## The hypothesis and what the surveys found missing

The survey's hypothesis (brief.md): typed rows checked at load; behaviour on properties, never names; general mechanisms (stocks,
pulses, processes, set gear, lives and wear, acts, signs, the book); one name resolver; generated worlds entire. The surveys find
its centre right and the set **too few and partly wrongly cut**. Patterns they say are needed:

| From | Missing pattern |
|---|---|
| A | habitat (where a stock lives and its K); couplings (one population acting on another); coupled populations (the food web); movement along a network (runs, ranging, storms); driven layers and conditions derived from their memory (frost, snow, spate, ice); type transitions (forest to scrub, a dam, ice, a site); places that group places (a water body over parcels, areas, stretches); analyses that re-derive the physics (capacity, gate checks) |
| B | works (a change built up in units over days, then an effect); bodies with parts (rooms, storeys, fittings, weir sections, strips); keeping by risk and remedy; drawing a need from ordered sources (eating, fodder, fuel, inputs); (two more in B's unfinished part) |
| C | records with terms and a settling step (agreements, offers, claims, offices, the book); matched intentions (partner, try, teach and learn, join and admit, care, parties, offers); familiarity with a curve (crafts, places, kinds, landmarks); one condition grammar shared by rules, pulses, signs and the founders' lines; the day's order as a phase list; seeded lines as template rows; one resolver |
| D | the observer (what a person's knowledge, stage, office and holding let them see); the mind's dated records; a subject registry with walkers and contexts; signs split into state rows, act and craft bundles, and the noticing rule; lines known without a roll; the reply schema built from the act registry |

Several of these are feature_packages.md's object model (records, layers, populations, minds) not yet built; others are new.

## The proposal (the work of this thread)

1. **Finish the survey:** areas A and B to the brief's end (mechanisms, branches, misfits, taxonomy, history, process).
2. **The target architecture** (draft 1, 24 Nov, for Zach: [41_architecture/target.md](../../review/41_architecture/target.md): one registry
   form checked at load, three layers (core, shared mechanisms, features), and a lifecycle in which a feature's own mechanism is
   promoted to the shared layer at its second user), reconciling the surveys with feature_packages.md: the categories of thing (its six, revised), the
   general mechanisms and what each reads, the shared core every mechanism uses (one registry schema with required fields checked
   at load, one condition grammar, one name resolver, the phase list, stable sign names), the extension points each mechanism offers
   so a feature extends it instead of bypassing it, and what a system may own as its specifics and where they live ([[D2-354 The architecture is a healthy balance, not a strict one|D2-354]]).
3. **The map** (first pass, 24 Nov: [41_architecture/map.md](../../review/41_architecture/map.md), generated table beside it):
   every mechanism the surveys list (about 390) to its home in the target, and every named branch and side table to the
   property it becomes; what stays legitimately by name.
4. **The migration** (first pass, 24 Nov: [41_architecture/estimate.md](../../review/41_architecture/estimate.md): about 44 to 67
   builder-days; the cheap first tier 9 to 15): phases on `main` in small merges (feature_packages §9.1), each against golden journals and prompt
   snapshots; the replay policy (when an old path may go, and which old runs it ends); the order (the shared core first: registry
   checks, conditions, resolver, phase list; then the mechanisms; then the content moved onto them), with estimates.
5. **Guards and process,** written into `how_we_work.md` on Zach's word: the brief template's architecture section; the review
   checklist (named branches, hand text, word lists, silent skips, maker patches, coverage); load checks; the named-branch guard (a
   list that only shrinks); the interface coverage test; a sign-row check; tests by module ([[D2-355 Tests a change runs only the tests of the modules it touches|D2-355]]); an architecture audit at each
   wave's end with its findings recorded.
6. **How it meets [[W-111 Priority thread a|W-111]]:** experiments on the tag; the overhaul after it; fixes to the tag merged forward.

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

## Why

Every week of content on the current shape adds parallel systems that the next pass must remove, and each break hides acts or
knowledge from the agents whose behaviour the experiments measure. A shape that new features extend, with checks that fail loudly,
is cheaper than the repeated repair.

## Alternatives considered

- **Feature packages as written** (feature_packages.md): the folder and manifest structure, without the mechanisms the surveys find
  missing; it moves code without making content data ("It does not make content into data by itself", its own weakness).
- **Phase 1 only** (registries and cycles broken): cheap, keeps most coupling.
- **A full entity-component system:** rejected in feature_packages.md for cost.
- **Guards without restructuring:** stops the growth, leaves the parallel systems.

## Open questions for Zach

1. How strict ([[D2-354 The architecture is a healthy balance, not a strict one|D2-354]]): which systems keep their own specifics (the founders' prose, the bots, memory and the journal, others)?
2. Package granularity, the grid, weather driven or coupled, keyed notice draws (feature_packages.md's open questions 1 to 7).
3. The replay policy: may old runs stop replaying when a mechanism is replaced, and with what record?
4. The order against content: does all new content wait for the shared core, or only content in the areas being moved?

## Affects

The whole engine; `feature_packages.md` (to be revised or replaced by this); `spec/core/`; `how_we_work.md`.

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
  a query. Ask [[QA-5 Whether documentation becomes required data|QA-5]].
- **6 Dec 2026: ids renumbered; the systems around the engine; what else to settle** (session arch; target.md §13, §14). After a
  twelve-day gap, the merge with main found this thread's asks [[Q-102 The interface's size|Q-102]] to [[Q-106 The lamprey's second fault|Q-106]] clashing with other sessions' ids; they are now [[QA-1 Whether the target architecture's shape is right|QA-1]]
  to [[QA-5 Whether documentation becomes required data|QA-5]] ([[DV-1 Every new record id|DV-1]]; session arch has the code `A`), defaults moved to 10 Dec. At Zach's ask ("aren't there some systems that are
  related to the engine but not actually part of it?"), the systems around the engine were read from the imports:
  - builders, analyses, players and readers, with about 4,500 of their lines inside `engine/` and `wild/` outside it;
  - two imports running backwards (`run.py` imports the capacity model and the gate);
  - a capacity model that partly copies the night;
  - c2viz drawing old runs with today's tables.

  Proposed: four contracts in one direction, a runner outside the engine, and the acceptance test widened to "placed, counted,
  drawn and documented with no satellite edited". Also ranked what else to settle before scoping: settings paths ([[QA-6 Whether worlds off the standard settings|QA-6]]), state
  keys ([[QA-7 Whether each feature declares the state keys it writes and reads…|QA-7]]), the satellites' contracts ([[QA-8 Whether the systems around the engine|QA-8]]), names across registries, re-baselining the map and estimate, and a freeze through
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

  Ask [[QA-10 Whether the social structure|QA-10]]. Also corrected §17: of the economy graph's hand-written flows, some are now rows (the rack) and some sit in tables the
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
    defaults of [[QA-10 Whether the social structure|QA-10]], [[QA-16 Whether a law decides only what the society layer holds|QA-16]] and [[QA-17 Whether institutions may later define their own named compositions of…|QA-17]] are put on hold. Ask [[QA-18 Where the line is for what the engine may know about a society|QA-18]], with no default.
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
  - **The society layer:** [[WA-4 The society layer and what the engine may know about a society|WA-4]] ([[QA-10 Whether the social structure|QA-10]], [[QA-15 Whether an institution's rule may make the engine refuse its own…|QA-15]] to [[QA-18 Where the line is for what the engine may know about a society|QA-18]], [[CA-1 specworldholding.md|CA-1]], [[LA-1 The media a growing society needs, as world and information features…|LA-1]]).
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
  - the asks on the target's shape, conditions and satellites ([[QA-1 Whether the target architecture's shape is right|QA-1]], [[QA-2 Whether a condition another system reads|QA-2]], [[QA-8 Whether the systems around the engine|QA-8]]) were stale; their defaults are held;
  - the safety net is scoped ([[OA-1 Build the migration's safety net now, as test code only|OA-1]]);
  - "leave room" is reworded;
  - landing and a design pause are asked ([[QA-27 Landing the overhaul's work|QA-27]]).

## Sources

`engine_overhaul.md` ([[D4-103 The engine overhaul goes ahead, in phases|D4-103]]); `feature_packages.md`; `docs/review/40_feature_packages/`; `docs/review/37_growth/02zzzm_patterns/`; `wave_regressions.md`;
`prompt_compare.md`; `build_gaps.md`; `generality.md`; decisions [[D2-244 The engine's reworking into feature packages|D2-244]], [[D2-350 Every act and every technique a person can take is registered with…|D2-350]] to [[D2-357 D2-306 as meant|D2-357]], [[D5-2 The prompt's interface shows every act a person can take, each with a…|D5-2]].
