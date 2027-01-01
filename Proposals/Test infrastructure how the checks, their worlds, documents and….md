---
id: docs/cybertron2/proposals/test_infrastructure.md
kind: proposal
updated: "2027-01-01"
---
# Test infrastructure: how the checks, their worlds, documents and results are organised

*proposal · discussion (27 Dec 2026). Nothing decided, nothing built. · `docs/cybertron2/proposals/test_infrastructure.md`*

> where the engine's checks, their worlds, documents and results live: checks grouped by the question they answer, rules read from any run's journal, one job per world, cards and trials beside the feature


**Status:** partly accepted: [[D4-128 The checks start with two steps, then stop to be judged|D4-128]] (steps 1 and 2, then stop to judge). The rest is discussion.
**Owner:** 37.4 (drafted). It touches the critic and the builder (checks and CI, [[WR-1 Record-keeping to enforcement redesign|WR-1]]), arch (the overhaul, [[W-112 Priority thread b|W-112]]), bench
(benchmark worlds) and site (the run catalogue, [[DE-1 A run is stored and published in three layers|DE-1]] to [[DE-4 Model comparisons are built in three layers|DE-4]]).
**Thread:** [[W4-5 How the engine's checks, their worlds, documents and results are…|W4-5]], under the enforcement redesign ([[WR-1 Record-keeping to enforcement redesign|WR-1]]).

## Summary

Several plans say which checks the engine should have. None says where the checks, their worlds, their documents and their results
live, or how they fit together. This proposal does.

- **Checks are grouped by the question they answer:** does a mechanic work; did a change alter anything; did anything impossible
  happen; do models use it well.
- **The new part is rules over a run's journal.** One rule ("the dead do nothing") then checks a bot run and a 100-day paid run
  alike. The checks that run today mostly show that behaviour *changed*. A fault present before and after a change passes as unchanged.
- **Every world has one job,** listed in one file.
- **A mechanic's card, trial and tests sit in its feature's folder.** A generated page shows what is covered.
- **Results are data.** Documents interpret them and link to them.

It starts with two pieces that do not wait for the overhaul: the world list and the first journal rules.

## What exists (checked 27 Dec; brought up to date 1 Jan)

| Piece | State |
|---|---|
| Test suite on every code change; whole suite nightly | runs; nightly green every night from 9 to 26 Dec |
| Before-and-after comparison: six worlds played by bots (`tools/arch_checks.py behaviour`), with the act tour and the checkpoint property | runs; reports only; 10 to 15 minutes when last measured ([[LB-3 The behaviour CI job takes 10 to 15 minutes since 9 Dec|LB-3]]) |
| Load check on four worlds | runs |
| Determinism, crash and resume, planted faults ([[WB-4 Direct-proof checks from neon's invariant proposal|WB-4]]) | on `main` since 31 Dec (pull request 138) |
| Ownership ratchets, the event tour, a `tests/` folder in each feature | on `claude/arch-overhaul` only |
| Conservation, society independence, capacity against a bot run | planned (overhaul waves 6, 8 and 4) |
| Card, trial, economy audit, regression suite | proposed (capability_driven_development.md, [[Q4-1 Whether to adopt capability-driven development as the standing process|Q4-1]]) |
| Trial results, the list of mechanics, sorter, investigator | built on `claude/salt-sorter-store` (pull request 206), not merged; `mechanic_trials.md`, `bug_leads.md` |
| Merging | one command, which refuses unless every check passed ([[DR-9 A pull request is merged by one command, which refuses unless every…|DR-9]], pull request 196) |
| Settings count; code no test world reaches (`tools/world_settings.py`, `tools/unreached.py`) | nightly, reports only |
| World list and the first ten journal rules (`checks/`) | on `main` since 1 Jan (pull request 202); results in `docs/review/38_space_engine/82_journal_rules.md` |
| Twenty more journal rules and six mechanic trials | on `claude/blind-rules` (pull request 204, to be merged on Zach's word of 1 Jan); `docs/review/38_space_engine/83_blind_rules.md`, `mechanic_trials.md` |

## The proposal

### 1. Four questions

| Question | Runs | On | Answer |
|---|---|---|---|
| **Trial:** does this mechanic work at all? | every code change | its own tiny world | pass or fail |
| **Change:** did this change alter anything? | every code change | the reference worlds, before and after | the differences, each explained by a trailer or a fault |
| **Rules:** did anything impossible or unexplained happen? | every run, bot or paid | any journal | a list of violations |
| **Use:** do models use it, and well? | each engine version | the benchmark worlds | measures, compared with the version before |

Beside them stay the checks on the code itself: imports, ownership, and planted faults that prove the checks still catch something.

A trial does not replace a run with models. It shows that the engine does what the card says, which is the smoke test [[H-3 Test with LLM agents early, in small worlds|H-3]] leaves to
bots. Whether a person understands the mechanic is the fourth question.

### 2. Code

```
cybertron2/engine/features/<feature>/     (the overhaul's folders)
    card.yaml       one card per mechanic of the feature
    trial.py        the tiny world, the scripted acts, the expected result
    tests/          details of this feature

checks/             top level: it may import the engine; the engine never imports it
    __main__.py     python3 -m checks trial | change | rules | use | structure
    rules/          one function per rule over a journal
    change/         the before-and-after comparison, the act tour, the event tour, the checkpoint property
    structure/      imports, ownership, the load check, changes to the checks themselves
    use/            the economy audit; how often each mechanic is used
    faults/         planted faults, at least one per rule
    worlds.yaml     the world list (section 3)
```

- `tools/arch_checks.py`, `act_tour.py`, `checkpoint_property.py` and `refusals.py` **move** into `checks/`; the old files go ([[DR-1 Substitute, don't layer|DR-1]]).
  `tools/` keeps the records tools.
- `checks/` is a protected path, as `arch_checks.py` is now: a change to a check goes alone, with its cause ([[DV-4 A failed check is evidence|DV-4]]).
- CI calls the same commands a session runs by hand.

**A rule** reads a journal and returns violations: the day, the person, the evidence, and the rule broken. Three conditions:
1. It cites what it rests on: a decision, or a physical fact.
2. It has a planted fault that it catches.
3. It says which engine versions it can read. On any other it reports "not checked", never a pass.

Rules come in two sorts:
- **From rows** (changes, events, replies). Steady across versions; built first.
- **From what people were told** (prompt and result text). Fragile until act results carry a code and data (overhaul step 3.1); most
  wait for that.

The first rules, each general and not written for one bug:

| Rule | Reads |
|---|---|
| Goods are made and used up only by declared processes | rows |
| The dead do nothing, and die once | rows |
| Every death leaves one death event, where the person died | rows |
| What a person asked for is done, or they are told why not ([[D4-126 When an act fails or does not do what the person meant, what they are…|D4-126]]): the bed chosen, the companions named | rows, then text |
| Nobody sets off carrying more than the limit | rows |
| A household's business is shown only to its members | rows |
| A sign shown is true of the state it was drawn from | text |
| A refusal's reason is true ("not here" of someone who is here) | text |
| No internal id appears in what a person reads | text |

### 3. Worlds: one job each

`checks/worlds.yaml` lists every world file: its job, owner, why it is there, and the features a bot run of it was **measured** to
exercise. CI fails on a world file that is not listed, and reports a feature that no world exercises.

| Job | What | Rule |
|---|---|---|
| **Trial** | a few people, built in code in `trial.py`; not a world file | as small as shows the mechanic |
| **Reference** | the six Zach named for the behaviour check: World 0b, m1, m5, w4, the runs world with several models, Eelmouth | changed only in a commit of its own, with the reason |
| **Held-out** | generated each night from a new seed, which is printed | reports, never blocks: a failure may be the generator's. A seed that finds a fault is kept until it is fixed |
| **Calibration** | the twelve generated worlds ([[D2-228 Calibrate across a distribution of worlds|D2-228]]) | as now; owned by 37.2 |
| **Benchmark** | the worlds of the named comparison sets ([[DE-4 Model comparisons are built in three layers|DE-4]]) | pinned to an engine version; never used to debug or tune |
| **Experiment** | everything else | reproduces at its run's commit ([[DR-1 Substitute, don't layer|DR-1]]); removed from `main` once no test or live experiment needs it |

Why it is needed:
- `cybertron2/specs/` holds 52 worlds, and the only list of what any is for is two constants in `arch_checks.py`.
- The world the tests name most, `valley_s5` (33 mentions), has no wild layer. Nor does `ladder_b00`. Both are among the load check's
  four "held-out" worlds, which are fixed, so they stop being held out as soon as someone fixes a fault found on them.

### 4. Documents

| What | Where | Written by |
|---|---|---|
| Why it is built this way | this proposal | hand |
| The rules in force | `spec/architecture/checks.md`, one page | hand, on decisions |
| A mechanic: what it tests, its gate, expected yield, what would remove it | its `card.yaml` | hand, before code |
| How to add a rule, a trial or a world | `checks/README.md`, one page | hand |
| **Coverage:** each mechanic against card, trial, rules, worlds that exercise it, use by models | one generated page | CI |
| Known faults | the register's entries (`records bug`, [[DR-3 The bug register is a set of formatted entries that tools can search…|DR-3]], [[DR-5 Every bug has an identifier and says which engine version it was…|DR-5]]); the **guard** is on the change that fixes one | hand |

- **Cards move from the records to the feature's folder.** capability_driven_development.md (item 2) made them a record kind. Beside the
  code, CI can read them, the trial takes its expected yield from them, and they move with the feature.
- **A fix for a registered bug comes with its guard,** seen to fail before the fix and pass after.

### 5. Results

| From | Goes to | Kept |
|---|---|---|
| A code change | the CI run's summary | as long as GitHub keeps it; nothing committed |
| The nightly | the same; a failure opens or updates one issue | until fixed |
| An engine version | `checks/results/<version>.json`: rule violations, trial yields, use measures | in the repository, small, so the trend is one diff |
| A model run | the Hub, in the layout of [[DE-1 A run is stored and published in three layers|DE-1]]; its rule violations as one more table (`tables/violations.parquet`) | for good |
| What it means | a review note, linking run ids and versions | for good |

- **No new catalogue** (what follows is on `main` since pull request 194). The experiments table ([[DE-2 Runs stay in one flat list on the Hub. An experiments table kept in…|DE-2]]) already names each experiment, its question and each run's role; a regression run is an
  experiment there. The run catalogue ([[DE-1 A run is stored and published in three layers|DE-1]]) already holds world, engine and models; it gains the count of violations.
- **Rules run when a run is published,** and can be rerun on old runs, since the journal is complete.
- A run with violations is still published. The count says how far to trust it.

### 6. Would the rules have caught the known bugs?

The register's 23 entries, sorted by the check that would catch each. This is my reading, not a test:

| Caught by | Entries | Count |
|---|---|---|
| A rule from rows | 6, 9, 10, 12, 13, 14, 15, 17, 23 | 9 |
| A rule that needs the text people read | 2, 7, 8, 11, 20 | 5 |
| A trial, the event tour or a unit test | 1, 3, 19, 21, 22 | 5 |
| Only a reader | 4, 5, 16, 18 | 4 |

**This flatters the rules:** they were written knowing the bugs. The fair test is runs the sweep did not read: how many true faults the
rules find there that nobody had listed, and how many false alarms. The four that need a reader are why the sweep by cheaper models
stays, once an engine version.

### 7. Order

| Step | What | Waits on |
|---|---|---|
| 1 | `worlds.yaml` with every world given a job | nothing |
| 2 | Five or six rules from rows, run on Wealdmarch 10 to 14, then on runs the sweep did not read | nothing; it reads journals, not the engine's internals |
| **Stop and judge** | go on only if step 2 finds true faults outside the register, or re-finds most of its nine, with few false alarms | |
| 3 | The check scripts moved into `checks/` (pull request 138 is merged) | settling the order with arch, whose branch edits the same files |
| 4 | Cards and trials for about ten mechanics: the most used, and those the register shows broken (hunting parties, sleeping, fire, herding) | the overhaul landing |
| 5 | Rules from text; guards for the registered bugs as they are fixed | act results with codes (3.1) |
| 6 | The use suite on real models, each engine version | one engine ([[Q4-2 One engine before any card or test|Q4-2]]); its cost approved |
| 7 | Required checks on `main`: tests, trials, rules on the bot runs | a stretch of the checks being green and trusted; only Zach can switch it on |

**What is left out on purpose:** cards for every mechanic, a dashboard, a database of results, and any check without a named fault or
decision behind it.

## Why

- **Change is not correctness.** Hunting parties never formed in five runs (register, entry 9), and a before-and-after comparison
  could not have shown it: both sides were equally broken.
- **The sweep's best finds were mechanical.** The readers wrote scripts to count beds chosen against beds slept in, and to follow goods
  through the changes. Those scripts are rules, used once and left in a notes folder.
- **The plans are spread over five files,** and `spec/architecture/checks.md` still lists as open what has since been built.

## Alternatives considered

- **Leave the checks in `tools/` and `tests/`.** Cheapest, and right if step 2 fails. But the harness, the records tools and one-off
  readers share a folder, and a paid run gets none of the checks.
- **Rules inside the engine, checked as it runs.** Catches a fault at once, but could stop a paid run on a false alarm, slows every run,
  and cannot be pointed at old runs.
- **Everything inside the feature folders, no `checks/`.** Most rules (goods, deaths, signs) belong to no one feature.
- **Cards as records.** See section 4.
- **Stored reference results in place of before-and-after.** Tried and withdrawn on 8 Dec (builder_review.md §4).

## Risks

- **More machinery than engine.** The stop after step 2 and the list of what is left out are the guard.
- **False alarms.** A rule that cries wolf gets ignored. One with more false alarms than true finds is fixed or removed.
- **Time.** The comparison already takes 10 to 15 minutes. Trials must be seconds each; if the per-change checks pass about 10 minutes,
  something moves to the nightly.
- **Fitting the rules to known bugs.** Section 6 says how that is tested.

## Open questions (for Zach)

1. **Adopt this structure, starting with steps 1 and 2 and stopping there to judge ([[Q4-4 Whether to adopt one structure for the engine's checks, their worlds…|Q4-4]])?** Recommended: yes.
2. Experiment worlds nothing uses: removed from `main` as section 3 says, or only labelled? Recommended: labelled now, removed after
   you have seen the list.

Adopting cards and trials at all is the capability process ([[Q4-1 Whether to adopt capability-driven development as the standing process|Q4-1]]). Steps 1 to 3 do not depend on it.

## Affects

`spec/architecture/checks.md`; `spec/measurement/acceptance.md`; `spec/record/exchange.md` (site's; the violations table);
`tools/arch_checks.py`, `act_tour.py`, `checkpoint_property.py`, `refusals.py`; `.github/workflows/`; `cybertron2/specs/`;
`docs/cybertron2/bugs.md`; capability_driven_development.md (item 2).

## History

- **1 Jan 2027:** steps 1 and 2 built and tried (`docs/review/38_space_engine/82_journal_rules.md`): 7 of the 9 found again, three new
  small faults ([[B4-1 An act planned after the day's units are used up is dropped without a…|B4-1]] to [[B4-3 Company named for work or a walk is dropped without a word|B4-3]]), one false alarm left. A sixth job, **recipe**, was added for the generator's input files. Waits on Zach to
  judge. "What exists" and section 5 brought up to date.
- 1 Jan 2027: accepted in part: [[D4-128 The checks start with two steps, then stop to be judged|D4-128]] (The checks start with two steps, then stop to be judged: a list giving every wor).
- **27 Dec 2026:** drafted by 37.4. Zach: "What would be the best way to organise this infra? both in terms of its code, its worlds to
  run, and its documentation, both in terms of design and run outputs etc."; then "do it" to writing it up. Changed from the version given
  in conversation: the existing experiments table is used for a run's purpose in place of new catalogue fields; the calibration worlds
  have their own job; a stop to judge follows the first rules.

## Sources

- Plans: enforcement_redesign.md and `docs/review/42_enforcement/builder_review.md` ([[WR-1 Record-keeping to enforcement redesign|WR-1]]); overhaul_build_plan.md;
  feature_packages.md §8; `docs/review/41_architecture/contracts.md` §7, §8; capability_driven_development.md; failures_as_evidence.md;
  calibration_worlds.md; run_data_interface.md.
- Evidence: `docs/cybertron2/bugs.md`; `docs/review/38_space_engine/81_bug_sweep/`.
- State on 27 Dec: `.github/workflows/`, `tools/`, `tests/` and `cybertron2/specs/` on `main`; `claude/arch-overhaul` at 115e6968; pull
  request 138; the nightly's runs on GitHub.
