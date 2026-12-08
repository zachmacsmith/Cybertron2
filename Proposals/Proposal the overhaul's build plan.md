---
id: docs/cybertron2/proposals/overhaul_build_plan.md
kind: proposal
updated: "2026-12-08"
---
# Proposal: the overhaul's build plan

*proposal · discussion · `docs/cybertron2/proposals/overhaul_build_plan.md`*

> the overhaul's build plan (partly accepted: [[DA-8 The overhaul's build starts with phase 0 of the build plan|DA-8]]): phase 0 the safety net (reference bot runs, prompt snapshots, the property test, CI), phase 1 legacy paths removed ([[DR-1 Substitute, don't layer|DR-1]]), phase 2 the joins, then goods with identity, time within a day, reacting within the day


**Status:** partly accepted: [[DA-8 The overhaul's build starts with phase 0 of the build plan|DA-8]] (the build starts with the safety net; cutting code a stated aim), [[DA-12 The overhaul's code reaches main one step at a time|DA-12]] (each step merges on green
CI), [[DA-13 The engine's rework is no longer postponed|DA-13]] (the overhaul is the engine's rework). Rewritten 8 Dec ([[OA-12 Consolidate the architecture into one current text and one build plan|OA-12]]) in waves from `docs/review/41_architecture/order.md`; the
order itself is discussion. **Owner:** arch ([[W-112 Priority thread b|W-112]]), thread [[WA-7 The overhaul's build plan|WA-7]].
**Rests on:** the design in [architecture_overhaul.md](architecture_overhaul.md); [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]] to [[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]], [[DR-1 Substitute, don't layer|DR-1]], [[D2-354 The architecture is a healthy balance, not a strict one|D2-354]], [[D2-355 Tests a change runs only the tests of the modules it touches|D2-355]], [[DV-4 A failed check is evidence|DV-4]].
Replaces the order in docs/review/41_architecture/estimate.md (24 Nov) and this file's own phases 0 to 2 (8 Dec, earlier).

## Summary

The design turned into steps, each the size of one pull request, in waves. A wave starts when the asks that gate it are answered;
steps inside a wave can run in parallel where their files do not collide.

| Wave | What | Kind | Gated by | Rough days |
|---|---|---|---|---|
| done | Clearing the ground: legacy paths removed, trims, leftover fixes | removal | [[DR-1 Substitute, don't layer|DR-1]], [[DA-10 The peoples world w4 and the multi-model runs world move to the core…|DA-10]], [[OA-9 Two further cuts for Zach's yes|OA-9]] | done |
| 0 | The safety net for acts: the act tour, the checkpoint property test | test | answered: arch builds it ([[QA-51 Who builds the missing safety net for acts, before any act code moves|QA-51]]) | 2 to 3 |
| 1 | The joins: per-world context, the scheduler ([[DA-16 Time within the day runs on a more general scheduler with clear…|DA-16]]), seed steps, rows by feature, side tables onto rows | structural | nothing (rows: [[DA-13 The engine's rework is no longer postponed|DA-13]]); manifests [[QA-5 Whether every feature declares a manifest|QA-5]] | 4.5 to 6 before the scheduler and side tables were added; not re-estimated |
| 2 | Ownership, piloted on the person: the mechanism, the mind, the body | structural | [[QA-12 Whether to record as a rule|QA-12]], [[QA-7 Whether each feature declares the state keys it writes and reads…|QA-7]], [[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]] | not estimated |
| 3 | The act contract once; the yield kinds as a registry | structural | [[QA-20 Whether time within a day goes into the target and its build order as…|QA-20]], [[QA-25 Whether the timeline is always on in one engine|QA-25]], [[QA-40 Whether goods with identity is built as proposed|QA-40]]; the refusal codes' words | 3 to 5 |
| 4 | Needs on the body, shelter among them ([[DA-15 Shelter is a need in the needs table|DA-15]]); capacity reads the table | structural | wave 2 | not estimated |
| 5 | One recalibration campaign: the body's conditions, the timeline, heat | redesign | [[QA-48 What a person's unmet heat does once heat is a need of its own|QA-48]], [[DA-7 Within a day|DA-7]]; time_of_day.md's open questions (arch writes the time spec, [[QA-52 Who writes the time-within-a-day spec the timeline waits on, named as…|QA-52]]) | not estimated |
| 6 | Goods with identity | structural, then redesign | [[QA-40 Whether goods with identity is built as proposed|QA-40]] to [[QA-43 Whether every per-unit state becomes explicit pieces|QA-43]] | 3 to 5 (its steps 1 to 3) |
| 7 | Wakes on the scheduler; layers and signs between places | redesign | [[QA-22 Whether reacting within the day goes into the target as the third use…|QA-22]], [[QA-23 Whether reacting within the day is designed as the fuse registry made…|QA-23]], [[QA-47 Whether the world's spreading systems|QA-47]] | not estimated |
| 8 | Society's part, separate from physics ([[DA-17 Society is separate from physics|DA-17]]); confinement enforced; the folder cut and the import rule | both | [[QA-10 Whether society is its own thin part between the world rules and the…|QA-10]], [[QA-16 Whether a law decides only what the society layer holds|QA-16]] to [[QA-18 Where the line is for what the engine may know about a society|QA-18]], [[QA-45 Whether confinement to Here and Mind is enforced by a check rather…|QA-45]], [[QA-8 Whether the players and readers keep two contracts|QA-8]], [[QA-1 Whether the engine is split into six parts, each importing only the…|QA-1]] | not estimated |
| 9 | The experiment's layer; levels | redesign | [[QA-39 Whether the experiment becomes its own layer|QA-39]], [[QA-28 Whether the reply schema is held fixed for a whole stretch|QA-28]], [[QA-19 Whether behaviour|QA-19]], [[QA-24 Whether levels of abstraction|QA-24]] | not estimated |
| throughout | Promotions with their content; the diagnostics stream | both | [[QA-4 Whether the overdue promotions|QA-4]], [[QA-36 Whether a mechanism has a lifecycle|QA-36]], [[QA-37 Whether the engine gets one diagnostics stream|QA-37]] | each with its content |

Day figures are rough guesses, not measured, carried from the earlier plan where a step is the same.

**Why this order** (order.md §3, §4): anything that moves act code needs the act tour first; the body and the mind are the first two
clients of write ownership, so ownership comes with them, not after; the act result is built once, so the decisions on time and
pieces come before it, not their builds; the timeline's behaviour writes tiredness into the body and food into the needs, so it comes
after both; wakes and layers happen at times, so they follow the timeline. Structural waves cost no model calls (CI's behaviour check
plays bots); the redesigns that change food and tiredness share one calibration campaign, since API cost is the constraint (Zach, 8
Dec).

## How every step is built

These are decided; the plan only applies them.

- **One pull request per step**, from a short branch off main, merged when its checks pass, with the area's owner named ([[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|DA-4]]).
  CI now runs the suite and the behaviour check on every pull request; each merges on green ([[DA-12 The overhaul's code reaches main one step at a time|DA-12]]).
- **Each step is structural or a redesign ([[DR-1 Substitute, don't layer|DR-1]]).**
  - **A structural step** moves code without changing behaviour. CI's behaviour check must report the six worlds unchanged (world, prompts, schemas), and the act tour once it exists.
  - **A redesign** changes behaviour. It keeps nothing for byte-identity. It states its invariants, shows the replays' changes,
    and names the change in a `Behaviour-Change:` trailer (re-blessed).
- **Substitute, don't layer ([[DR-1 Substitute, don't layer|DR-1]]).** A redesign removes the path it replaces in the same pull request. Where it must land dark
  behind a switched-off pack ([[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|DA-4]]), its row names the pull request that removes the old path, and when.
- **Acceptance is written before the build** and not loosened to pass. A failed check is evidence: its cause is recorded before
  any fix ([[DV-4 A failed check is evidence|DV-4]]).

## Cutting code ([[DA-8 The overhaul's build starts with phase 0 of the build plan|DA-8]])

Cutting code is an aim of every phase, measured as a result, never a target in lines.
- **Each step states what it deletes,** and the lines removed are reported when it merges. Under [[DR-1 Substitute, don't layer|DR-1]] a redesign removes the
  path it replaces.
- **A deletion step after wave 0:** coverage over the six behaviour worlds with the act tour (0.1) lists the code nothing reaches.
  Zach chooses what goes.
- **A counter of unreached lines that may only fall,** proposed to the critic's counters ([[WR-1 Record-keeping to enforcement redesign|WR-1]]) once that list exists.

## Done: clearing the ground (8 Dec)

The earlier phase 1, and the trims Zach asked for before the restructure ([[OA-9 Two further cuts for Zach's yes|OA-9]]: "I want the engine codebase to be its most
consolidated version before the proper restructure"):
- the first prototype removed (pull request 7); every world on the core prompt and record learning, the old prompt and learning path
  removed ([[DA-10 The peoples world w4 and the multi-model runs world move to the core…|DA-10]], pull request 16); the old rule kinds removed (19); the evening, tags and the beliefs view always on (20); the old
  morning message and twelve uncalled functions removed (31);
- 124 unused world files (34); 40 unused imports and 19 unused locals (36); copies merged and uncalled functions removed (43, 51);
  leftovers 13 to 18 (59): a carried infant counts at a road pick-up, a gift's top-up leaves held-back goods.
- Engine 37,814 to 37,196 lines; the package 58,187 to 55,756. Left: the wild food fallback ([[QA-44 How the 33 worlds without the wild layer|QA-44]]), the cache setting (leftover 21),
  old-prompt data (leftover 22).

**The checks that exist** (builder's [[WB-1 Report-only CI for code|WB-1]], [[WB-2 The replay safety net|WB-2]]; the critic's [[WR-1 Record-keeping to enforcement redesign|WR-1]]): CI runs the suite in four shards, the load check, the guard on
check files, hygiene and ruff against the merge base, and the behaviour check (six worlds played by bots on the change and its base;
world, prompts and reply schemas compared). The behaviour check is the reference for every structural step below.

## Wave 0: the safety net for acts

Bots reach about 36% of `verbs.py`; pull request 59 changed two acts and the behaviour check reported every world unchanged. So
before any step that moves act code:

| Step | What | Acceptance, written before | Days |
|---|---|---|---|
| 0.1 | **The act tour:** a scripted player that tries every registered act and technique in each behaviour world, wherever it can be done, recording results and refusals; played on the change and its base by the behaviour check | every registered verb and technique attempted at least once; `verbs.py` coverage of the check measured and reported (from about 36%); a change to any act's result or refusal text shows as a difference | 1 to 2 |
| 0.2 | **The checkpoint property test:** a checkpoint plus the changes logged after it gives the next checkpoint, over the behaviour worlds; water bodies re-linked after loading ([[D2-229 One fish stock per water body|D2-229]]) | passes on the six worlds; a write outside `apply` to a table `apply` manages fails it, naming the field; the stores written outside it by design (perception's `mind` and `know`, [[D1-4 proposalsrun_record.md is adopted as the spec area record|D1-4]]) and the known leaks (`today`, `fuse_calls`, `transit`, tags) listed by name, each leak with the step that closes it | 1 |

Arch builds them now, in the critic's [[WR-1 Record-keeping to enforcement redesign|WR-1]] layer 3 design ([[QA-51 Who builds the missing safety net for acts, before any act code moves|QA-51]], Zach 8 Dec: "yes").

## Wave 1: the joins

Structural: each step leaves the behaviour check's six worlds unchanged in world, prompts and schemas, and the act tour unchanged.

| Step | What | Where | Days |
|---|---|---|---|
| 1.1 | **Per-world context:** `packs.CURRENT` stops being a module global; every reader gets it from its world | packs.py, here.py, verbs.py, every `CURRENT` | 1 |
| 1.2 | **The scheduler** ([[DA-16 Time within the day runs on a more general scheduler with clear…|DA-16]]): events at a day and a time within it, run in order when due; the day's steps (waking, the work, the evening) and the night's parts moved into it as recurring events at their present places in the order; the run and branching read the same one (branching's own copy goes). Its borders: only the run and branching call it, nothing else reads its queue | run.py, branch.py, night.py, a new scheduler module | 2 to 3 (not measured) |
| 1.3 | **Seed steps:** the installs in `World.__init__` as named steps in a list | world.py | 1 |
| 1.4 | **Rows by feature:** `data.py` split into row files per feature, registered in a fixed order (unblocked by [[DA-13 The engine's rework is no longer postponed|DA-13]]); side tables keyed by a row's name moved onto the row (about 350 entries in map.md, counted again first); each feature's manifest listing its rows, verbs, signs and processes, as [[QA-5 Whether every feature declares a manifest|QA-5]] is answered; each row field marked `decided` or `calibrate` (overhaul §4); the existing branches on a row's own name counted, and a new one fails ([[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]]) | data.py, the side tables | 1 to 2, more with the side tables (not estimated) |
| 1.5 | **The calendar per place**, for new code only, if [[QA-21 Whether new code reads the season and daylight through a per-place…|QA-21]] is yes | a query beside the calendar | 0.5 |

## Wave 2: ownership, piloted on the person

Structural. Gated by [[QA-12 Whether to record as a rule|QA-12]] (one owner per record), [[QA-7 Whether each feature declares the state keys it writes and reads…|QA-7]] (state fragments) and [[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]] (the memory interface).

| Step | What | Acceptance |
|---|---|---|
| 2.1 | **The ownership mechanism:** a record kind declares its fragment and named operations; the generic `set` on its fields is refused outside its owner; a counter of generic `set` calls that may only fall; `today`'s keys each given an owner | the six worlds unchanged; the counter reported (236 at 6bbf4a07); no key of `today` without an owner |
| 2.2 | **The mind behind one memory interface:** record, recall, forget, with entry kinds features register; the two knots of the overhaul's §2 settled by case | no module outside the minds part touches `s["mind"]` (12 today) |
| 2.3 | **The body's fields moved** ([[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]]): hunger, missed meals, wounds, frailty, pregnancy, tiredness from pushing on, into the body's block, changed only by its named operations; nothing changed in play | the six worlds and prompts unchanged; no module writes a body field except through the body's operations (18 modules read or write them today) |
| 2.4 | **The 24 fields with several writers** (a herd's `count`, a building's `condition`, ...) each given one owner | the counter of fields with several writers reaches 0 |
| 2.5 | **Hooks for the places where primitives call features** ([[D4-34 Rebuild the M1 engine on the designed general core|D4-34]]'s hooks): `world.py` imports features inside its methods (farm, life, labour, tags, memory, generate, roads, knowledge, things: about 20 sites after its constructor at main 8 Dec; nine in feature_packages.md §3 on 16 Nov); each becomes a hook the feature registers | the six worlds unchanged; no feature imported inside a primitive, except gear's pieces, which move into the kernel (wave 6) |

2.2 is structure only: target.md §19 had put the memory interface with the signs design ([[W-103 Signs and what people can know of the state of things|W-103]]) and [[L-106 MAJOR what the engine remembers and settles for agents, and…|L-106]], since it changes what
people are shown. Here it wraps what is stored and shown today, and what people are shown still waits for those.

## Wave 3: the act contract, once

Structural. Gated by [[QA-20 Whether time within a day goes into the target and its build order as…|QA-20]] and [[QA-25 Whether the timeline is always on in one engine|QA-25]] (whether acts and events carry time), [[QA-40 Whether goods with identity is built as proposed|QA-40]] (whether acts carry pieces), and the refusal codes'
names and what each tells the person.

| Step | What | Acceptance | Days |
|---|---|---|---|
| 3.1 | **Act results:** `{ok, code, text, data}` with a code from a registered list, the units spent and the effort class ([[DA-7 Within a day|DA-7]]), the pieces moved if [[QA-40 Whether goods with identity is built as proposed|QA-40]] is yes, a time if [[QA-20 Whether time within a day goes into the target and its build order as…|QA-20]] is yes; the work loop reads codes, not sentences | the person reads the same sentence as today (rewording is its own redesign); the six worlds and the act tour unchanged | 2 to 3 |
| 3.2 | **The yield kinds as a registry:** `verbs._technique`'s branches as registered handlers with a check at load | the act tour unchanged; no branch on a kind's name left in `_technique` | 1 to 2 |

## Wave 4: needs on the body

Structural. Rests on wave 2. [[WA-10 A person's needs as a registry|WA-10]]; [[D4-103 The engine overhaul goes ahead, in phases|D4-103]] part 5 carried on.

| Step | What | Acceptance |
|---|---|---|
| 4.1 | **The needs registry:** food (people), fodder (beasts), fuel (hearths), shelter (people, met by a roof, its shortfall a modifier on food's size: [[DA-15 Shelter is a need in the needs table|DA-15]]) as rows on one draw from ordered sources; `needs.food` the food row's size; shortfalls written to body conditions | the six worlds unchanged; the six draw loops (overhaul world rules §5) reduced to one |
| 4.2 | **Capacity reads the table:** `capacity/interface.py`'s `NEEDS` and sizes come from the registry (c2viz's interface, [[DV-11 A4 is the capacity interface only|DV-11]]; the generator unchanged) | capacity's outputs unchanged on the behaviour worlds; a test need added as one row appears in capacity's output without other code; a test compares capacity's prediction with a bot run on a reference world, so drift shows |

## Wave 5: one recalibration campaign

Redesigns, re-blessed together, so food and tiredness are calibrated once. Arch writes the time spec ([[QA-52 Who writes the time-within-a-day spec the timeline waits on, named as…|QA-52]]). Gated by [[QA-48 What a person's unmet heat does once heat is a need of its own|QA-48]] (what unmet heat does), [[QA-20 Whether time within a day goes into the target and its build order as…|QA-20]] and [[QA-25 Whether the timeline is always on in one engine|QA-25]], and time_of_day.md's open questions.

| Step | What | Acceptance |
|---|---|---|
| 5.1 | **The body's conditions as rows:** stages, links, effects, the felt line and the signs others sense | the invariants stated before the build (who starves, how fast, what is seen); felt lines and signs pass the senses guide's checklist |
| 5.2 | **The timeline's behaviour** ([[DA-7 Within a day|DA-7]]): plans with anchors, sleep as a quantity paid as tiredness, chosen durations, effort by class setting food | bots first against the old baseline (food eaten, tiredness, deaths, work done, acts refused); then one model calibration; re-blessed |
| 5.3 | **Heat**, as [[QA-48 What a person's unmet heat does once heat is a need of its own|QA-48]] is answered | as 5.2 |

## Wave 6: goods with identity

goods_with_identity.md §5, gated by [[QA-40 Whether goods with identity is built as proposed|QA-40]] to [[QA-43 Whether every per-unit state becomes explicit pieces|QA-43]]; beside waves 4 and 5 where the files do not collide.
1. gear's per-piece store moves into the kernel (structural, the six worlds unchanged);
2. death and seeding onto the primitives, with the property test (a behaviour change in worlds with gear: a dead person's gear keeps
   its wear, [[LA-2 Gear's wear is lost at death|LA-2]]);
3. identity kinds, the new primitive arguments and the act naming, merged dark behind a pack switched off ([[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|DA-4]]);
4. the first identity item with its owner's design. Estimate for 1 to 3: about 3 to 5 days (unverified).

Acceptance for the wave: a property test that goods are made or used up only by declared processes (conservation, process_model.md).

## Wave 7: on the timeline

Redesigns. Gated by [[QA-22 Whether reacting within the day goes into the target as the third use…|QA-22]] and [[QA-23 Whether reacting within the day is designed as the fuse registry made…|QA-23]] (wakes) and [[QA-47 Whether the world's spreading systems|QA-47]] (layers).
- **7.1 Wakes:** a dry run counting the wakes the gate would give, reported as calls per person-day, before any wake calls a model;
  then wakes through one runner that also takes the four mid-day loops.
- **7.2 Layers:** the existing systems on the shared map's seam first (the climate, the wild, farming, the senses); then signs between
  places ([[D2-74 Some signs carry between nodes|D2-74]]) as spreading signs; fire between places ([[D2-72 Fires spread with the node's conditions, and between nodes|D2-72]]) and disease when a scenario asks for them.

## Wave 8: society, confinement and the cut

- **8.1 Society's part** ([[QA-10 Whether society is its own thin part between the world rules and the…|QA-10]], [[QA-16 Whether a law decides only what the society layer holds|QA-16]] to [[QA-18 Where the line is for what the engine may know about a society|QA-18]]): ports physics declares, answered by society and wired by the day; claims split three
  ways; agreements as speech and acts. A society-independence property test (an act a person chooses has the same physical outcome
  whatever society's records say).
- **8.2 Confinement enforced** ([[QA-45 Whether confinement to Here and Mind is enforced by a check rather…|QA-45]], [[QA-8 Whether the players and readers keep two contracts|QA-8]]): a guard listing the allowed readers of the world behind Here (74 reaches today); bots
  moved onto the player port, which changes the behaviour check's instrument, so the check is re-blessed in the same pull request.
- **8.3 The folder cut and the import rule** ([[QA-1 Whether the engine is split into six parts, each importing only the…|QA-1]]): the six parts as packages, the allowed edges checked, the counter of backward
  imports to 0. One step at the end, not folders moved as touched (target.md draft 1, estimate.md): by then rows, owners and
  contracts sit in their parts, so the move is mechanical.

## Wave 9: the experiment and levels

The experiment as its own layer ([[QA-39 Whether the experiment becomes its own layer|QA-39]]): world, packs, the version of what agents read, arms as declared differences; a reply schema
held for a stretch ([[QA-28 Whether the reply schema is held fixed for a whole stretch|QA-28]]). Levels of behaviour and recipes ([[QA-19 Whether behaviour|QA-19]], [[QA-24 Whether levels of abstraction|QA-24]]), calibrated against the fine level.

## Throughout

- **Promotions with the content that needs them** ([[QA-4 Whether the overdue promotions|QA-4]], [[QA-36 Whether a mechanism has a lifecycle|QA-36]]): works (stage 5), wear and mending, sign names ([[W-103 Signs and what people can know of the state of things|W-103]]), the resolver
  ([[W-109 The prompt's interface restored|W-109]]), keeping, stocks ([[W-108 The waters calibrated across many generated environments|W-108]]), people's records. Each removes the copies it replaces ([[DR-1 Substitute, don't layer|DR-1]]).
- **The diagnostics stream** ([[QA-37 Whether the engine gets one diagnostics stream|QA-37]]), when a step first needs to report a skip or a default.
- **Noticing draws keyed by sign** (overhaul §14), with the sign names' promotion: a redesign, re-blessed.

## What Zach answers, by wave

| Wave | Ask | Recommended |
|---|---|---|
| 2 | one owner per record ([[QA-12 Whether to record as a rule|QA-12]]); state fragments ([[QA-7 Whether each feature declares the state keys it writes and reads…|QA-7]]); the memory interface ([[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]]) | yes to each |
| 3 | acts and events carry time ([[QA-20 Whether time within a day goes into the target and its build order as…|QA-20]]); the timeline always on ([[QA-25 Whether the timeline is always on in one engine|QA-25]]); acts carry pieces ([[QA-40 Whether goods with identity is built as proposed|QA-40]]) | yes; always on; yes |
| 5 | what unmet heat does ([[QA-48 What a person's unmet heat does once heat is a need of its own|QA-48]]) | heat a modifier on food, the hearth's fuel the drawn need |
| 1 | the calendar per place ([[QA-21 Whether new code reads the season and daylight through a per-place…|QA-21]]) | yes, for new code only |
| 8 | the parts and the import rule ([[QA-1 Whether the engine is split into six parts, each importing only the…|QA-1]]); confinement as a check ([[QA-45 Whether confinement to Here and Mind is enforced by a check rather…|QA-45]]) | yes; a guard test and bots on the player port |

The other asks are listed by wave in the overhaul's Open questions.

## Why

- **The order follows what each step rests on** (order.md §3): the act tour before act code moves; ownership with its first two
  clients, the mind and the body; the act contract once, after the decisions on time and pieces; the timeline after the body and the
  needs it writes into; wakes and layers after the timeline.
- **Cost:** the structural waves need no model calls; the redesigns that change food and tiredness share one calibration campaign.
- **Only what can start next is planned in detail.** Waves 0 to 4 have steps with acceptance; later waves have their steps named and
  their acceptance written when their asks are answered.
- **[[DR-1 Substitute, don't layer|DR-1]] makes this smaller.** Without legacy replay to preserve, no compatibility layer; a redesign checks its own invariants.

## Alternatives considered

- **Keep the 24 Nov order** (the registry form and its guard first). Rejected by target.md §15: one registry form designed before
  two exist; a guard of 1,600 sites argued over.
- **Start with goods with identity,** since it is the first kernel redesign. Rejected for now: it changes behaviour, and without
  the reference runs its effect could not be shown.
- **Store whole journals as references.** Simplest, but 4.4 MB for four days of one world; hashes per step are enough to find
  which step changed.
- **Time first** (8 Dec): the timeline right after the joins. Rejected for the order: a redesign on act code with no act tour and
  no owners, and tiredness with no body to write to (order.md §5).
- **Body and mind before ownership** (Zach's first suggestion, 8 Dec): taken in part; they are ownership's first two clients in the
  same wave, so the mechanism is not invented twice.

## Open questions

The asks that gate each wave are in "What Zach answers, by wave" above; the rest are listed by wave in the overhaul's Open questions.

## Affects

tests/ (the act tour, the property test); tools/arch_checks.py (the behaviour check plays the tour); then packs.py, run.py, branch.py,
night.py, world.py, data.py, verbs.py, here.py, the mind's and the body's modules, needs.py, capacity/interface.py (c2viz's); later
waves as listed. Owners: arch builds ([[DA-13 The engine's rework is no longer postponed|DA-13]], [[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]]); 37.4's spec/core files and c2viz's interface are named on the merge.

## History

- **8 Dec 2026 (evening): wave 1's first steps built.**
  - 1.1, per-world packs, merged (pull request 88).
  - 1.2 merged in part (pull request 92): the day's eight steps run as recurring events on the scheduler. Its borders are tested, and the run and branching read one table of the day.
  - The night's parts, which [[DA-16 Time within the day runs on a more general scheduler with clear…|DA-16]] names, were not moved. The night is still one journalled step running about fifteen parts. Putting them on the queue would add step keys, and that changes the journal. Which way to go is asked as [[QA-58 How the night's parts go onto the scheduler|QA-58]].
  - 1.3, seed steps, is up (pull request 93).
  - For 1.4, the pure split goes first: `data.py` keeps being the module readers import, assembling row files in its present order. Manifests wait on [[QA-5 Whether every feature declares a manifest|QA-5]], and `decided`/`calibrate` marks on rows wait on their owners.
- **8 Dec 2026 (later still): Zach's answers.** Arch builds wave 0 ([[QA-51 Who builds the missing safety net for acts, before any act code moves|QA-51]]) and starts wave 1 beside it ([[OA-11 Start wave 1 of the overhaul's order|OA-11]]); step 1.2 is the
  scheduler ([[DA-16 Time within the day runs on a more general scheduler with clear…|DA-16]]), not phase lists; shelter joins 4.1 ([[DA-15 Shelter is a need in the needs table|DA-15]]); wave 8's society is separate from physics ([[DA-17 Society is separate from physics|DA-17]]); 1.4 counts the
  branches on names, a new one failing ([[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]]). The comparison's outdated carries taken back out ([[OA-13 Undo the comparison's carries that are outdated|OA-13]]): 1.2's declared reads,
  5.1's parts, 7.2's grouped places, 8.2's read test, wave 9's count test, 7.0's runner step, and Throughout's prompt slots, speed,
  re-basing and experiments on tags.
- **8 Dec 2026 (later): compared with every earlier phase** (`docs/review/41_architecture/phase_comparison.md`). Carried into
  steps: 0.2's acceptance scoped to the tables `apply` manages, with the known leaks named; 1.2 phases declare reads; 1.4 side
  tables and manifests; 2.1 `today`'s keys; 2.5 hooks for primitives' callouts; 4.2 capacity against a bot run;
  wave 6 conservation of goods; 7.0 the runner, if [[QA-53 Whether time runs as the critic's timeline runner|QA-53]] is yes; 8.3 why the folder cut is one step; Throughout: keyed noticing
  draws, prompt slots, speed, re-basing, experiments on tags; 5.1 a condition may name a part; 7.2 places grouping places; 8.2
  the undeclared-read test; wave 9 a population's count kept; 1.4 fields marked `calibrate`. Wave 1 grew with the side tables and
  manifests and is not re-estimated. 2.2's change of order from target.md §19 stated.
- 8 Dec 2026: accepted in part: [[DA-10 The peoples world w4 and the multi-model runs world move to the core…|DA-10]] (The peoples world w4 and the multi-model runs world move to the core prompt, lea).
- **8 Dec 2026: phase 1's order changed: the old prompt (1.4) before the old rule kinds (1.3).** The old prompt's act list still
  teaches the old kinds (`verbs.py:104`), so they cannot go first. Of the old kinds' conversion, the six kinds go with 1.3; reading
  a condition written as words stays until a model run's journal shows whether core-prompt agents still write one (bots cannot
  show it). Under [[DA-10 The peoples world w4 and the multi-model runs world move to the core…|DA-10]], w4 and the runs world move to the core prompt and record learning; their `skills` table, which rebuilds
  their people, is put to Zach separately (default taken: not rebuilt). Before this, the left-behind fixes landed (pull request 4)
  and the prototype's removal went up (pull request 7).
- 8 Dec 2026: accepted in part: [[DA-9 The overhaul's code reaches main one step at a time|DA-9]] (The overhaul's code reaches main one step at a time: each step's pull request me).
- 8 Dec 2026: accepted in part: [[DA-8 The overhaul's build starts with phase 0 of the build plan|DA-8]] (The overhaul's build starts with phase 0 of the build plan (the safety net: refe).
- **8 Dec 2026:** written at Zach's ask: "Can you turn the design into an actual build plan on its own branch". Built from
  target.md §15, §16, §21, contracts.md §2 to §9, estimate.md, and [[DR-1 Substitute, don't layer|DR-1]], merged from main the same day. One strict replay and one
  rewind were run to check what phase 0 rests on.
- **8 Dec 2026: partly accepted, [[DA-8 The overhaul's build starts with phase 0 of the build plan|DA-8]].** Zach: "yes do this. Please start the build" (answering [[OA-5 Add cutting code to the build plan as a stated aim, not a line-count…|OA-5]], cutting code as an
  aim, and whether to start phase 0). Phase 0's choices were not answered; defaults taken: the reference keeps a hash per step,
  the prompts and the final checkpoint; the counters report and do not fail; branch protection is Zach's to set in GitHub.
- **8 Dec 2026: steps 0.1 and 0.2 withdrawn for builder's harness ([[WB-2 The replay safety net|WB-2]]);** the worlds Zach named passed to it.
- **8 Dec 2026: CI and the counters dropped from this plan.** The critic session builds them ([[WR-1 Record-keeping to enforcement redesign|WR-1]]). Zach: "why are you designing
  the CI? can you not see the other session is building it??" The plan had been written before its pull request was read.
- **8 Dec 2026, revised after checking its own claims:**
  - **Coverage measured:** bot runs reach 36% of the acts, so step 0.1b (an act tour) was added.
  - **The old prompt is the default:** only 2 of 178 worlds set the core prompt. So phase 1's removal of it is tied to [[Q-101 The two priority threads' scope|Q-101]] and
    is not estimated.
  - **Step 2.5 corrected:** it includes the day's step list, where the rewind bug lives.
  - **Step 2.4 cites the postponed cut** ([[D2-244 The engine's reworking into feature packages|D2-244]]).
  - **The total corrected** to 15 to 23 days.
- **8 Dec 2026 (later): the whole overhaul ordered in waves, for the rewrite ([[OA-7 Revise the overhaul's build plan|OA-7]]).** Zach asked for every aspect and an order,
  suggesting the body and mind early and time before features are rebuilt. Proposed (`docs/review/41_architecture/order.md`):
  0 the missing act tour and property test; 1 the joins (context, phase lists, seed steps, rows by feature, unblocked by [[DA-13 The engine's rework is no longer postponed|DA-13]]);
  2 write ownership piloted on the mind and the body ([[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]]); 3 the act contract once, carrying time and pieces; 4 needs on the
  body ([[WA-10 A person's needs as a registry|WA-10]]); 5 one recalibration campaign (timeline, body conditions, heat); 6 goods with identity beside 4 and 5; 7 wakes and
  spreading layers; 8 society, confinement, the folder cut; 9 the experiment's layer and levels. Time is split: its seam in waves
  1 and 3, its behaviour in 5. Measured: body fields in 18 modules, the mind in 12; no act tour or property test on main.
  Discussion; nothing decided.
- **8 Dec 2026 (rewritten in waves, offer [[OA-12 Consolidate the architecture into one current text and one build plan|OA-12]]; Zach: "Do it"):** the plan now follows order.md's waves. The earlier phase 1 and the
  trims are summarised as done; phase 0's steps 0.1b and 0.3, never built, are wave 0; phase 2's steps are waves 1 and 3; the later
  phases are waves 5 to 9; new: wave 2 (ownership with the mind and the body, [[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]]), wave 4 (needs, [[WA-10 A person's needs as a registry|WA-10]]), the layers ([[QA-47 Whether the world's spreading systems|QA-47]]) and a
  digest of the asks that gate each wave. "How every step is built" now names CI's behaviour check as the reference; the Status
  names [[DA-12 The overhaul's code reaches main one step at a time|DA-12]] and [[DA-13 The engine's rework is no longer postponed|DA-13]]; Why, Alternatives, Open questions and Affects rewritten to the waves.

## Sources

target.md §15, §16, §21; contracts.md; estimate.md; review_8dec.md; goods_with_identity.md; time_of_day.md;
within_day_wakes.md; [[DR-1 Substitute, don't layer|DR-1]] and the critic's board post (8 Dec); [[LA-2 Gear's wear is lost at death|LA-2]], [[LA-3 Rewinding or forking a run with an evening or a night's urgent call…|LA-3]]; [[OA-1 Build the migration's safety net now, as test code only|OA-1]], [[OA-3 Make DA-4 enforceable|OA-3]]; [[QA-1 Whether the engine is split into six parts, each importing only the…|QA-1]], [[QA-3 The replay policy|QA-3]], [[QA-6 Whether worlds off the standard settings|QA-6]], [[QA-9 Whether a CI job on every push runs a small set of stored bot-played…|QA-9]], [[QA-13 Which dev tools to adopt, run in CI|QA-13]], [[QA-22 Whether reacting within the day goes into the target as the third use…|QA-22]],
[[QA-23 Whether reacting within the day is designed as the fuse registry made…|QA-23]], [[QA-28 Whether the reply schema is held fixed for a whole stretch|QA-28]].

Added 8 Dec ([[OA-12 Consolidate the architecture into one current text and one build plan|OA-12]]): order.md; architecture_overhaul.md as consolidated; [[DA-12 The overhaul's code reaches main one step at a time|DA-12]], [[DA-13 The engine's rework is no longer postponed|DA-13]], [[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]]; [[WA-10 A person's needs as a registry|WA-10]]; [[QA-45 Whether confinement to Here and Mind is enforced by a check rather…|QA-45]], [[QA-47 Whether the world's spreading systems|QA-47]], [[QA-48 What a person's unmet heat does once heat is a need of its own|QA-48]], [[QA-51 Who builds the missing safety net for acts, before any act code moves|QA-51]],
[[QA-52 Who writes the time-within-a-day spec the timeline waits on, named as…|QA-52]]; the code on main at 6bbf4a07.

*Current as of 8 Dec 2026.*
