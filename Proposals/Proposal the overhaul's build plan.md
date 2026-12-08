---
id: docs/cybertron2/proposals/overhaul_build_plan.md
kind: proposal
updated: "2026-12-08"
---
# Proposal: the overhaul's build plan

*proposal · discussion · `docs/cybertron2/proposals/overhaul_build_plan.md`*

> the overhaul's build plan (partly accepted: [[DA-8 The overhaul's build starts with phase 0 of the build plan|DA-8]]): phase 0 the safety net (reference bot runs, prompt snapshots, the property test, CI), phase 1 legacy paths removed ([[DR-1 Substitute, don't layer|DR-1]]), phase 2 the joins, then goods with identity, time within a day, reacting within the day


**Status:** partly accepted: [[DA-8 The overhaul's build starts with phase 0 of the build plan|DA-8]] (phase 0 started; cutting code a stated aim). **Owner:** arch ([[W-112 Priority thread b|W-112]]), thread [[WA-7 The overhaul's build plan|WA-7]], branch `claude/overhaul-build-plan`.
**Rests on:** [[DA-1 World generation is a pipeline of stages, each adding to one world…|DA-1]] to [[DA-7 Within a day|DA-7]], [[DR-1 Substitute, don't layer|DR-1]], [[D2-354 The architecture is a healthy balance, not a strict one|D2-354]], [[D2-355 Tests a change runs only the tests of the modules it touches|D2-355]], [[DV-4 A failed check is evidence|DV-4]]. Replaces the order in docs/review/41_architecture/estimate.md (24 Nov), which
predates the revised architecture (target.md §15, §16) and [[DR-1 Substitute, don't layer|DR-1]].

## Summary

The design turned into steps, each the size of one pull request. The first two phases are given in full; later phases have one
row each, with what they wait on.

| Phase | What | Kind | Rests on | Can start |
|---|---|---|---|---|
| 0 | The safety net: reference bot runs, an act tour, prompt snapshots, the checkpoint property test (CI is the critic's, [[WR-1 Record-keeping to enforcement redesign|WR-1]]) | test code | [[DA-3 The architecture's checks|DA-3]], [[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|DA-4]], [[DR-1 Substitute, don't layer|DR-1]]; offers [[OA-1 Build the migration's safety net now, as test code only|OA-1]], [[OA-3 Make DA-4 enforceable|OA-3]] | now, on Zach's go |
| 1 | Clear the ground: remove the legacy paths [[DR-1 Substitute, don't layer|DR-1]] lets go | removal | [[DR-1 Substitute, don't layer|DR-1]] | after phase 0, with two choices of Zach's (one is [[Q-101 The two priority threads' scope|Q-101]]) |
| 2 | The joins: per-world context, act results, row files, the night as a list | structural | the parts of the target it builds ([[QA-1 Whether the engine is split into six parts, each importing only the…|QA-1]] is held) | after phase 1 |
| 3 | Goods with identity | redesign | [[WA-1 Goods with identity|WA-1]]'s proposal (discussion) | after phase 2 and Zach's answers |
| 4 | Time within a day | redesign | [[DA-7 Within a day|DA-7]], decided; the spec from 37.4 and 37.2 | after phase 2 |
| 5 | Reacting within the day | redesign | [[QA-22 Whether reacting within the day goes into the target as the third use…|QA-22]], [[QA-23 Whether reacting within the day is designed as the fuse registry made…|QA-23]], open | after phase 4 |
| later | Promotions, each with the content that needs it; the society's redesigns; the experiment's own layer | redesign | their own threads and asks | when their content comes due |

Phases 0 to 2 are about 15 to 23 builder-days, not counting the old prompt's removal (phase 1). The day figures are rough
guesses, not measured. The later phases are not estimated here; each is estimated when its design is answered.

## How every step is built

These are decided; the plan only applies them.

- **One pull request per step**, from a short branch off main, merged when its checks pass, with the area's owner named ([[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|DA-4]]).
  Until CI exists, the touched modules' tests are run before merging ([[D2-355 Tests a change runs only the tests of the modules it touches|D2-355]]).
- **Each step is structural or a redesign ([[DR-1 Substitute, don't layer|DR-1]]).**
  - **A structural step** moves code without changing behaviour. The stored replays must match exactly.
  - **A redesign** changes behaviour. It keeps nothing for byte-identity. It states its invariants, shows the replays' changes,
    and saves the new runs as the new reference ("re-blessed").
- **Substitute, don't layer ([[DR-1 Substitute, don't layer|DR-1]]).** A redesign removes the path it replaces in the same pull request. Where it must land dark
  behind a switched-off pack ([[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|DA-4]]), its row names the pull request that removes the old path, and when.
- **Acceptance is written before the build** and not loosened to pass. A failed check is evidence: its cause is recorded before
  any fix ([[DV-4 A failed check is evidence|DV-4]]).

## Cutting code ([[DA-8 The overhaul's build starts with phase 0 of the build plan|DA-8]])

Cutting code is an aim of every phase, measured as a result, never a target in lines.
- **Each step states what it deletes,** and the lines removed are reported when it merges. Under [[DR-1 Substitute, don't layer|DR-1]] a redesign removes the
  path it replaces.
- **A deletion step, once the standard worlds are chosen ([[Q-101 The two priority threads' scope|Q-101]]):** coverage over those worlds, with the act tour (0.1b), lists
  the code nothing reaches. Zach chooses what goes.
- **A counter of unreached lines that may only fall,** proposed to the critic's counters ([[WR-1 Record-keeping to enforcement redesign|WR-1]]) once that list exists.

## Phase 0: the safety net

**8 Dec, later: phase 0 is built by builder and critic, not here.** The bot runs and prompt comparison are builder's
`tools/arch_checks.py behaviour` ([[WB-2 The replay safety net|WB-2]]): it plays the worlds on the change and on its merge base, stores nothing, and runs in CI.
This plan's steps 0.1 and 0.2 were built the same day as stored references (`tests/reference/`) and are withdrawn so there is
one harness (outside review relayed by Zach: "don't maintain two separate implementations"). Passed to builder: the worlds Zach
named ("the ones used for monocultural runs or very big shared runs": World 0b, Fallowmere m1, the Scattering m5, the peoples
world w4, the multi-model runs world, Eelmouth) and the reply schema comparison. The property test and the coverage of acts are
in the critic's design ([[WR-1 Record-keeping to enforcement redesign|WR-1]], layer 3). The table below is kept as what phase 0 must cover.

Test code and CI only; no engine code changes. **Checked on 8 Dec:** a four-day bot run of `nutrition/eelmouth.yaml` (evening
included) replays strictly under the same code: 32 steps, no mismatches, in 8 seconds. So the replay the safety net rests on
works today. Rewind does not: it fails on the first evening step ([[LA-3 Rewinding or forking a run with an evening or a night's urgent call…|LA-3]], 37.4's).

**What bot runs reach, measured on 8 Dec with coverage.py.** Four bot runs of 8 days each were measured: Eelmouth with the plain
bots, Eelmouth with the runs livelihood's bots, `combe_evening.yaml` and `wenbridge.yaml`. Together they execute:
- 54% of the engine's lines;
- 81% of the night (`night.py`);
- 69% of the prompt (`prompt.py`);
- 36% of the acts (`verbs.py`).

One four-day Eelmouth run alone reaches 40% of the engine and 22% of the acts. So the bot runs guard the night and the prompts
fairly well, but most acts not at all. Step 0.1b closes that gap before phase 2 changes the acts.

| Step | What | Acceptance, written before | Days |
|---|---|---|---|
| 0.1 | **Bot runs as a reference.** Three worlds, played by bots for about 8 days each, with no model cost: Eelmouth (core prompt, evening), a generated world, and a farming world with an evening. A test plays each again and compares every step's checkpoint with the reference. A command re-blesses the reference, printing what changed. | Passes on main. Fails when one yield number is changed on purpose. Under a minute in all. Coverage reported per module. | 1.5 to 2 |
| 0.1b | **An act tour.** A scripted player that tries every registered act and technique in each reference world, wherever it can be done, so that refusals and results are recorded too. | Coverage of `verbs.py` rises well above 36%. The figure reached becomes the floor. | 1 to 1.5 |
| 0.2 | **Prompt snapshots.** The system prompt, two turn prompts and the reply schema for three people per world, from those runs, saved as text files and compared in the same test. The schema is included because moving rows can reorder its lists, which a checkpoint compared by value would miss. | A change to one prompt line shows as a readable diff of that line. | 0.5 |
| 0.3 | **The checkpoint property test.** A checkpoint plus the changes logged after it gives the next checkpoint. Water bodies are re-linked after loading ([[D2-229 One fish stock per water body|D2-229]]). | Passes on the three runs. Writes outside `apply` are named as known leaks (tags, `fuse_calls`), not hidden. | 1 |

About 4 to 5 days.

**CI and the counters are the critic session's,** in its enforcement redesign ([[WR-1 Record-keeping to enforcement redesign|WR-1]], `proposals/enforcement_redesign.md`, its
pull request 1): one required check on pull requests, ruff, import layers, the counters as ratchets. They were in this plan as
steps 0.4 and 0.5 and were dropped on 8 Dec at Zach's word ("can you not see the other session is building it"). This phase gives
that CI what it runs: `python3 tests/reference_runs.py check` and the property test. [[OA-1 Build the migration's safety net now, as test code only|OA-1]] is done when this phase lands; [[OA-3 Make DA-4 enforceable|OA-3]] and [[QA-9 Whether a CI job on every push runs a small set of stored bot-played…|QA-9]] go with the critic's CI.

**Zach's choice in phase 0, default taken:** what the reference keeps. The whole journal is 4.4 MB for four days of one world, too
much for git; the reference keeps a hash of each step's state, the final state in full, and the prompt snapshots (832 kB for
three worlds). A failure names the first step that changed and the fields that differ at the end.

**Engineering defaults, stated so they can be overruled:**
- **The reference compares checkpoints by value, and the journal is left alone.** Replay compares bytes, so moving rows can change
  key order and fail a structural step with no value changed (journal.py:41-44). The journal cannot simply sort its keys: the
  engine iterates in insertion order, and "a world built from a key-sorted copy is not the same world" (journal.py:42). So the
  reference hashes a key-sorted copy. If a move changes the order in which the engine iterates, the run itself changes, and the
  test shows it as a behaviour change, which is right.
- **The `random` allowed list:** climate's, the views' layout and the generator's seeded uses (climate.py:131, views.py:149,
  generate.py:239). They are keyed by strings and are not a shared stream (contracts.md's "now 0" was wrong).

## Phase 1: clear the ground

[[DR-1 Substitute, don't layer|DR-1]] says past runs reproduce at their own commit, and old paths are not kept so old worlds replay. The critic session listed
the paths (board, 8 Dec): the old prompt with its 38-verb list, the book's `OLD_KINDS`, the old learning path in
`knowledge.py`, and the wild food fallback. 46 of the 178 world files have no evening.

**Two of the worlds Zach named on 8 Dec use the old prompt:** the peoples world w4 and the multi-model runs world. World 0b, m1, m5
and Eelmouth use the core prompt. Removing the old prompt moves those two to the core prompt, a change of what their agents read.

**The old prompt is the default, not a legacy corner.** A world that names no prompt gets the old one (core.py:54,
here.py:798). Only 2 of the 178 world files set `prompt: core`. Removing it means moving every other world to the core prompt or
freezing it at a commit. That is a choice of which worlds are the experiment worlds, [[Q-101 The two priority threads' scope|Q-101]], still open. The other paths' reach is
not yet counted; step 1.1 counts it.

| Step | What | Acceptance | Days |
|---|---|---|---|
| 1.1 | **List what each legacy path serves:** the worlds that use it, and whether any run or experiment still needs it. | A table, one row a path, read by Zach before any removal | 0.5 |
| 1.2 to 1.n | **Remove one path per pull request,** with its worlds marked as frozen at a named commit. | The reference runs still match exactly, for the paths they do not use; where a reference world uses a removed path, the change is a redesign and is re-blessed. The removed worlds fail to load with a message naming the commit to use. | 2 to 4 for the paths few worlds use; the old prompt not estimated until [[Q-101 The two priority threads' scope|Q-101]] is answered |

**Zach's choices in phase 1:**
1. **Which worlds are the standard ones ([[Q-101 The two priority threads' scope|Q-101]]),** and so whether the old prompt goes. The reference runs are chosen from them.
2. Whether Eelmouth's old-prompt arm (`eelmouth_old.yaml`, [[D2-331 Live run 1 has a comparison arm|D2-331]]) is still an active comparison arm.
   [[DR-1 Substitute, don't layer|DR-1]] keeps a path only for an arm Zach names, with the condition for removing it.

[[QA-3 The replay policy|QA-3]] (the replay policy) and [[QA-6 Whether worlds off the standard settings|QA-6]] (worlds off the standard settings) are answered by [[DR-1 Substitute, don't layer|DR-1]]; both are closed provisionally,
citing it.

## Phase 2: the joins

Structural: every step must leave the reference runs matching exactly. They are the parts of the target that every later phase
uses. A go on this phase approves these parts, not the whole target ([[QA-1 Whether the engine is split into six parts, each importing only the…|QA-1]] is held until the target is rewritten).

| Step | What | Where | Days |
|---|---|---|---|
| 2.1 | **Per-world context.** `packs.CURRENT` stops being a module global; every reader gets it from its world. | packs.py:19, here.py:17, verbs.py:878, and every `PK.CURRENT` | 1 |
| 2.2 | **Act results.** An act returns `{ok, code, text, data}` with a code from a registered list, not a sentence the work loop reads with `startswith`. | `verbs._technique` (verbs.py:874), the work loop's string tests | 2 to 3 |
| 2.3 | **The yield kinds as a registry:** a dict and a decorator, with a check at load, in place of `_technique`'s branches. | verbs.py | 1 to 2 |
| 2.4 | **Rows in files by feature,** split out of `data.py`, registered in a fixed order. The engine's cut into feature packages is postponed ([[D2-244 The engine's reworking into feature packages|D2-244]], [[L-133 The engine as feature packages postponed, kept in mind|L-133]]); this step proposes lifting that for the rows only. That is Zach's call. | data.py (the most-edited file) | 1 to 2 |
| 2.5 | **The day and the night as lists.** The day's steps (dawn, decide, talk, work, evening, settle, night, memory, the urgent call) become one list that the run and branching both read. Branching today keeps its own copy without the evening (`branch.STEPS`), which is the rewind bug ([[LA-3 Rewinding or forking a run with an evening or a night's urgent call…|LA-3]]). The night's parts become one hand-ordered table of named phases in place of the inline sequence. | night.py:20-260, run.py, branch.py:24 | 1.5 to 2 |
| 2.6 | **Seed steps:** the installs inline in `World.__init__` become named steps in a list. | world.py:119-300 (`World.__init__`; the installs at :279-291) | 1 |

About 7.5 to 11 days.

**Zach's choices in phase 2:**
1. **The refusal codes:** their names and what each tells the person. The words change the stimulus; a code alone does not.
2. **Whether an act result reaches the person** as the same sentence today, or as text built from the code. Recommended: the
   same sentence in this phase, since the phase is structural; any rewording is its own redesign step.

## Later phases

| Phase | What | Waits on | Kind |
|---|---|---|---|
| 3 | **Goods with identity** ([[WA-1 Goods with identity|WA-1]]): pieces with fields beside counts, handled by transfer, take, spoiling and wear. It also fixes the lost wear at death ([[LA-2 Gear's wear is lost at death|LA-2]]). | Zach's answers to the proposal's open questions; phase 2 | redesign |
| 4 | **Time within a day** ([[WA-2 Time within a day as a spine seam|WA-2]], [[DA-7 Within a day|DA-7]]): plans as an order with anchors; sleep drawn by dawn, evening and night work; chosen durations; effort by class. Recalibration runs with bots first. | the spec text from 37.4 and 37.2; the three open questions in time_of_day.md; phase 2.5 | redesign |
| 5 | **Reacting within the day** ([[WA-3 Reacting within the day|WA-3]]): a dry run counting would-be wakes, then wakes through one runner that also takes the four mid-day loops. | [[QA-22 Whether reacting within the day goes into the target as the third use…|QA-22]], [[QA-23 Whether reacting within the day is designed as the fuse registry made…|QA-23]]; phase 4 | redesign |
| — | **Promotions, each with the content that needs it:** works (stage 5), wear and mending, sign names ([[W-103 Signs and what people can know of the state of things|W-103]]), the resolver ([[W-109 The prompt's interface restored|W-109]]), keeping, stocks ([[W-108 The waters calibrated across many generated environments|W-108]]), people's records. Each removes the copies it replaces ([[DR-1 Substitute, don't layer|DR-1]]). | their content's threads | redesign |
| — | **The society's redesigns:** claims split three ways; agreements as speech and acts. Owned by 37.2 and 37.4 ([[L-106 MAJOR what the engine remembers and settles for agents, and…|L-106]], [[W-86 Households generalised into institutions and laws|W-86]]). | [[QA-10 Whether society is its own thin part between the world rules and the…|QA-10]], [[QA-18 Where the line is for what the engine may know about a society|QA-18]]; phase 3 | redesign |
| — | **The experiment as its own layer:** world, packs, the words agents read (with a version per run), experiments with arms as declared differences. A schema fixed per stretch ([[QA-28 Whether the reply schema is held fixed for a whole stretch|QA-28]]) belongs here. | its design, at target.md's rewrite | redesign |

## Why

- **The order follows what each step needs.** Every step from phase 1 on needs the reference runs, so they come first. Removals
  come before restructuring, so dead paths are not moved twice. Every later redesign uses the act results and the phase list.
- **Only what can start next is planned in detail.** The 24 Nov estimate planned every promotion; the content that paces them has
  moved since.
- **[[DR-1 Substitute, don't layer|DR-1]] makes this smaller.** Without legacy replay to preserve, the first phases need no compatibility layer, and a redesign
  checks its own invariants against the old behaviour rather than matching it.

## Alternatives considered

- **Keep the 24 Nov order** (the registry form and its guard first). Rejected by target.md §15: one registry form designed before
  two exist; a guard of 1,600 sites argued over.
- **Start with goods with identity,** since it is the first kernel redesign. Rejected for now: it changes behaviour, and without
  the reference runs its effect could not be shown.
- **Store whole journals as references.** Simplest, but 4.4 MB for four days of one world; hashes per step are enough to find
  which step changed.

## Open questions

Zach's choices are listed under each phase. None is a new ask; each is asked when he says go on that phase.

## Affects

tests/ (new: reference runs, snapshots, the property test); .github/workflows/; later, packs.py, verbs.py,
data.py, night.py, world.py, branch.py, and the legacy paths. Owners: 37.4 (kernel, journal, run harness), 37.2 (the interface).

## History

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

## Sources

target.md §15, §16, §21; contracts.md; estimate.md; review_8dec.md; goods_with_identity.md; time_of_day.md;
within_day_wakes.md; [[DR-1 Substitute, don't layer|DR-1]] and the critic's board post (8 Dec); [[LA-2 Gear's wear is lost at death|LA-2]], [[LA-3 Rewinding or forking a run with an evening or a night's urgent call…|LA-3]]; [[OA-1 Build the migration's safety net now, as test code only|OA-1]], [[OA-3 Make DA-4 enforceable|OA-3]]; [[QA-1 Whether the engine is split into six parts, each importing only the…|QA-1]], [[QA-3 The replay policy|QA-3]], [[QA-6 Whether worlds off the standard settings|QA-6]], [[QA-9 Whether a CI job on every push runs a small set of stored bot-played…|QA-9]], [[QA-13 Which dev tools to adopt, run in CI|QA-13]], [[QA-22 Whether reacting within the day goes into the target as the third use…|QA-22]],
[[QA-23 Whether reacting within the day is designed as the fuse registry made…|QA-23]], [[QA-28 Whether the reply schema is held fixed for a whole stretch|QA-28]].

*Current as of 8 Dec 2026.*
