---
id: docs/cybertron2/proposals/ranges.md
kind: proposal
updated: "2026-12-08"
---
# Proposal: the range tool: what worlds a statement makes, read over many seeds

*proposal · discussion · `docs/cybertron2/proposals/ranges.md`*

> the range tool: one statement built over many seeds (30 by default, paired, with a held-out set) and read as distributions from one table of measures; coverage of the engine's content, vary and compare, targets and the envelope, worlds kept to look at; step 0 computes the wild layer's history once a build (79 to 86% of a build today)


**Status:** discussion (scope only; nothing built). **Owner:** the c2viz session ([[WV-11 The ensemble tool|WV-11]], at Zach's request, 8 Dec). Built by the
c2viz session on the generator's branch; step 0 touches the engine's wild layer, so its owner is named on that merge.
**Thread:** [[WV-11 The ensemble tool|WV-11]] (the ensemble tool), with [[LV-3 Make generation fast|LV-3]] (making generation fast) and [[QV-21 The generator's knobs|QV-21]] (the generator's knobs).

**Affects:**
- `tools/range_report.py`: replaced by the tool;
- `cybertron2/world_format/attempts.py`: read, as now;
- `cybertron2/landgen/write.py`, `society.py`, `economy.py`, `gate_check.py`: the engine World built once a build (step 0);
- `cybertron2/engine/wild.py`: its history computed once and shared (step 0);
- `cybertron2/capacity/interface.py`: read, for pressure;
- `c2viz`: opening a kept world (§7).

## Summary

**What Zach asked:**
- 8 Dec: "My favourite idea is making a common tool to generate like 30 seeds to see what kinda of worlds are produced and making this a
  common thing. Ideally later we should also do an optimisation dig so we can either parallelize or just make each generation much
  faster".
- On population: "approximate population ranges should be thought about from the start so we don't get another instance of spending 20
  years sweeping seeds to always be refused because the desired population barely even exists in the possible distribution".
- Then: "Scope out this build properly now."

**What exists.** The range report (`tools/range_report.py`, [[DV-5 The generator is rebuilt now, lean|DV-5]]) builds one statement over many seeds, in parallel. It logs each
build in the attempts log, resumes an interrupted sweep, and prints which checks failed on which seeds. It answers "how often does
each check fail". It does not say what the worlds are like. The two 100-world sweeps ([[WV-9 A sweep of about 100 generated worlds, looked over for gaps|WV-9]]; `sweep_gaps.md`) measured that with
one-off scripts.

**The proposal:** grow the range report into the common tool for seeing and calibrating the generator. It adds seven things:

1. **One table of measures.** Each row is a named reading of a built world: livings, people, ages, pressure, sites, buildings,
   checks. Every sweep's readings live in it, so no script writes its own.
2. **Distributions, not rows.** Each measure is summarised over the seeds, with the limits of 30 seeds printed on the report.
3. **Coverage.** Content the engine defines that no world ever made, or that appeared only when pinned.
4. **Vary and compare.** A grid over knob values, and paired comparisons of two results on the same seeds (two statements, two knob
   values, or two versions of the code).
5. **Targets and the envelope.** Where a wanted value ("about 200 people") sits in what a statement makes, before anyone designs
   around it.
6. **Worlds to look at.** The typical, the extreme and the failed, kept as built worlds to open.
7. **Speed.**
   - Profiles of three builds found that 79 to 86% of each is the engine's World constructed eight to ten times, each re-running the wild layer's ten
     years of history (`02zzzq_pipeline/ranges/profile.md`).
   - Computing that history once a build makes a build about 2.7 times faster, with nothing built differently.
   - 30 seeds would take about 3 minutes on this container's 4 cores, against about 8 now.

**What it is not.** It does not solve for a pinned population; that belongs in the generator ([[QV-21 The generator's knobs|QV-21]]). It shows whether the generator
can reach a value, and later tests the generator's solving.

## The proposal

### 1. What it answers

| Question | How | Example |
|---|---|---|
| What worlds does this statement make? | distributions of every measure over the seeds | `ranges run lowland.yaml` |
| Can it make the world I want? | a target's share and percentile; the envelope | `--want people=150..250` |
| What does this knob do? | a grid over its values; whether each measure moves one way as it rises | `--vary generate.settlements=2,4,6` |
| Did this change to the generator change the worlds? | a paired comparison of two results on the same seeds | `ranges compare <a> <b>` |
| What never appears? | coverage against the engine's content | (always in the report) |
| Why does it fail? | refusals grouped by check (and later by pin), each reproducible | (always in the report) |
| What do these worlds look like? | typical, extreme and failed worlds kept | `--keep typical,extremes:people,failed` |

### 2. Inputs

```
python3 -m cybertron2.ranges run <statement.yaml> [--seeds 1-30] [--jobs 4] [--upto <stage>] [--from <world> --start <stage>]
        [--vary <path>=<v1>,<v2>,...] [--want <measure>=<lo>..<hi>] [--keep ...] [--run <days>] [--name <name>]
python3 -m cybertron2.ranges set <list of statements>          # the calibration worlds ([[D2-245 The calibration suite is all twelve worlds of…|D2-245]]) and other sets
python3 -m cybertron2.ranges compare <result a> <result b>
```

**Seeds.**
- **The default set is 1 to 30, the same for every statement and every version.** Comparisons are then paired seed by seed, which
  needs far fewer seeds than comparing two unrelated samples.
- **A held-out set is 101 to 130.** A knob tuned on seeds 1 to 30 is checked on it before the setting is kept. This is the
  held-out practice of `failures_as_evidence.md`.

**Stages.**
- `--upto <stage>` stops each build at that stage. A land question costs about 3.5 s a world.
- `--from <world> --start <stage>` holds a built world's earlier layers fixed ([[DV-7 The built world is split into one layer file per generator stage|DV-7]]) and varies only the stages after. "The same
  land, 30 peoples" separates what the land causes from what the people draw causes. It needs one thing verified: a statement's
  seed must re-key only the stages run, not the layers read back.

**Knobs.**
- `--vary` takes a dotted path into the statement: `generate.settlements`, `generate.places.Northby.food_share`, or any
  `vocab.DEFAULTS` key under `generate:`.
- The statement's own validation refuses a path nothing reads ([[DV-5 The generator is rebuilt now, lean|DV-5]]).
- It can only vary the knobs that exist today: size, settlements, configuration and its parameters, the climate defaults, a
  place's `food_share` and abundance ([[DV-8 Where a world falls on abundance|DV-8]]), and span.
- Population, development and richness as knobs wait on [[QV-21 The generator's knobs|QV-21]] and on generation_redesign §4.2.

**Engine runs.** `--run <days>` loads each world into the engine and runs that many days with bots, as the first sweep did. It
reports deaths, refused acts by kind (`tools/refusals.py`'s reading) and the load's errors. It is off by default: it adds the
engine's load and the days to every seed.

### 3. Measures: one table

Each measure is one row:

| Field | Holds |
|---|---|
| `name` | the measure's name, as the report and `--want` use it |
| `stage` | the latest layer it reads (land, places, holdings, people, work, minds); a build stopped earlier skips it |
| `kind` | `number`, `counts` (a count for each category), or `flag` |
| `read` | the function: (world, report, cells) → value |
| `says` | one line on what it tells you |

**The first rows,** covering everything the two sweeps measured:

| Stage | Measures |
|---|---|
| land | area; the share of each terrain and ecosystem; waters present (river, big river, lake, coast, estuary, fen); sites present (each site the engine's livings need: mill water, brine, clay, ore, flax ground; from the sites table once built, `sites_and_pins.md` §1) |
| places | villages, vacant and wild places; roads; hidden road ends; mean and longest days between villages |
| holdings | households; buildings by kind; fittings by kind (mills, kilns, salt pans); herds; claims |
| people | people; household sizes; ages by band (child, youth, adult, elder) and each band's share; sex ratio; household forms; lines; incomers |
| work | livings by kind (first and second); households whose living was barred, and why; the living's gaps (flour, copper, salt...); the run gate's verdict and its refusals |
| minds | ways; what people know, by level; grown people knowing nothing |
| all | pressure for each village (people against what the land keeps, from `capacity.keeps`) and the need that binds; each check's pass or fail; the build's time by stage |

**The rule for measures:** a measure reads the built world, its report and its cells. It holds no physics of its own ([[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]]). Pressure
is asked of the capacity interface, as the generator asks it ([[DV-11 A4 is the capacity interface only|DV-11]]). A measure that needs something the world does not hold is a
finding about the world format, not a reason for a measure to compute it.

**Each world's measures are one line** of `data.jsonl`, and the same values go into its attempts-log line. A finished result can be
read back and summarised again without building anything.

### 4. Reading a distribution

**How each kind is summarised:**
- **Numbers:** n, min, 10th percentile, median, 90th percentile, max, and a small text histogram.
- **Counts:** for each category, the share of worlds where it appears and the mean count where it does. Example: "fisher: in 4 of
  30 worlds, 2.3 households where present".
- **Flags and checks:** the share failing and the seeds that fail.

**The limits of 30 seeds, printed at the head of every report:**
- 0 of 30 means the true share is probably under about 10% (the rule of three), not zero.
- The 10th and 90th percentiles are rough at n = 30.
- A difference between two results is read only when paired on the same seeds.

**Coverage,** the list that would have found the sweeps' biggest gaps at once:
- each living, building, fitting and site the engine defines, marked never seen, seen only when pinned, or seen;
- for those seen, the share of worlds they appear in.

This is the coverage test from the conversation on needs and likelihoods, run as a report: content the generator never makes is named
as soon as it exists.

**Failures:**
- Refusals are grouped by the check that refused them, the physics or design kind, and the stage.
- Once the refusal names its pins (`sites_and_pins.md` §4.1), they are also grouped by the pin set.
- Each failure is reproducible from its line: the statement's hash, the seed and the code's hash.
- Each failure is evidence ([[DV-4 A failed check is evidence|DV-4]]): the report lists it and does not explain it away.

### 5. Varying and comparing

**`--vary`** builds the seeds at each value (a grid when two paths are given). For each measure it shows the distribution at each
value side by side, and flags whether its median rises, falls or does neither as the value rises. Rising richness or pressure must
move food the one way: that is the monotone test of `generation_redesign.md` §4.2 item 5, run as a report.

**`compare a b`** takes two results built on the same seeds. For each measure it shows:
- the median of the paired differences;
- the share of seeds where the measure went up, went down or stayed the same;
- a flag where the difference is larger than the spread between seeds.

What it is for:
- a change to the generator judged by its distributions, not by byte-identity ([[DR-1 Substitute, don't layer|DR-1]]);
- the arms of an experiment compared on the same land.

It refuses to compare results built on different seed sets.

### 6. Targets and the envelope

`--want people=150..250` (any measure, any range; several allowed) reports, for each value of any `--vary`:
- the share of worlds that meet every target;
- where the target sits in the distribution (its percentile);
- the knob values that bracket it.

When no world meets a target, it says so in numbers: "no world of 30 reached 150 people; the most was 96, at seed 17".

This is the answer to the 20-year seed sweep. A designer sees at once whether the generator can reach a value, and how far off it is,
before designing a world around it.

It does not search for a setting that meets the target. Searching belongs in the generator, where population becomes a pinned knob
with land, richness or pressure solved to meet it ([[QV-21 The generator's knobs|QV-21]]). Once that exists, the tool is its test: across 30 seeds, a pinned
population should be met in every world or refused by name.

### 7. Worlds to look at

**What `--keep` writes.** The chosen worlds go to the store as built worlds (`world_format`), each manifest pointing to its
attempts-log line:
- `typical`: the world nearest the medians of the report's leading measures (each scaled by its spread);
- `extremes:<measure>`: the worlds at that measure's lowest and highest;
- `failed`: one world for each kind of failure.

Refused worlds are not kept today (the attempts log remakes them from statement and seed). A failed world kept for looking at is
built again and written anyway, its manifest marking it refused.

**Viewing.** c2viz reads a run's journal (`c2viz/source.py`: `run.db`), not a built world. Two ways to open a kept world, and which
one is open:
- (a) a run of the shortest length the engine allows, made by the tool;
- (b) a c2viz reader of a built world's layers at day 0.

(b) is the better one, and is c2viz's own work ([[WV-3 The c2viz map caught up to the engine|WV-3]]).

### 8. Output

```
<store>/ranges/<name>/<code hash>/
    data.jsonl      one line a world: statement hash, seed, vary values, outcome, measures, time by stage
    report.md       the distributions, coverage, failures, targets, comparisons
    page.html       (step 5) the same as charts
```

Results are cached by statement family, seed, code hash and options, as `--resume` does now. A second run of the same question
builds nothing.

### 9. Speed (the first part of [[LV-3 Make generation fast|LV-3]]'s dig)

**The profile** (`02zzzq_pipeline/ranges/profile.md`): basin in a ring of hills, seeds 11 and 12, 61.5 s and 63.5 s; coast, seed 13, 64.6 s.

**Where the time goes:**
- **79 to 86% is the engine's `World` built eight to ten times inside one build** (more when the run gate goes more rounds), by seven callers: the run gate (twice), the society's land
  and knowledge readings, customs, the economy check, the world checks, and the predators check.
- **Each construction re-runs the wild layer's ten years of history** (`engine/wild.py: seed`), about 5.8 s each.
- **That history reads** only the wild land, its settings, the calendar, the climate and the seed. It does not read people or
  holdings. So within one build it is the same history eight to ten times over, if nothing between the callers changes its inputs.

**Step 0:**
- Compute the history once a build, keyed on exactly what it reads, and hand it to each construction.
- Test that a world built with the shared history is identical to one built without (the same world id for 5 seeds of 3
  configurations). This is a pure refactor, where byte-identity is the right guard ([[DR-1 Substitute, don't layer|DR-1]]).
- Expected: about 23 s a build. Thirty seeds in about 3 minutes on 4 cores.
- Engine runs gain too: each run's load pays the same history (3.4 to 5.9 s in the sweep), and would pay it once per world, not per
  run, if the history were kept with the built world. That second part waits on the engine reading the built world (A5).

**Left for [[LV-3 Make generation fast|LV-3]] after that:**
- roads' shortest paths, 5.6 s;
- the climate's random draws, seeded 400,000 times a build;
- the other engine constructions, which may not each need a whole World.

Running beyond one container (a pool of machines) is not part of this proposal.

### 10. Where it lives

**The package** `cybertron2/ranges/`:
- `measures.py`: the table;
- `build.py`: the worker, which builds one seed and reads its measures;
- `summary.py`: distributions, coverage, targets, the report;
- `compare.py`;
- `__main__.py`.

**What it replaces:** `tools/range_report.py` is deleted (substitute, don't layer). The sweep scripts stay only as the copies in the
session notes.

**Why a package and not a tool:** the measures are wanted beyond the tool. The generator's report could carry them, the viewer could
show them, and an experiment's arms could be read by them.

**Tests:**
- each measure on one small built world;
- the same statement, seeds and code give the same `data.jsonl`, apart from times;
- varying `generate.settlements` over 2, 4, 6 moves villages up;
- coverage marks the miller and the salter never seen unpinned, as the sweeps found;
- step 0's identity test.

### 11. Order of work, each step's acceptance written before it is built

| Step | What | Accepted when |
|---|---|---|
| 0 | The wild history once a build | the same world ids for 5 seeds × 3 configurations with and without it; basin seed 12 builds in under 30 s |
| 1 | Measures table, distributions, `data.jsonl`; replaces `range_report.py` | on sweep 1's 108 statements at sweep 1's commit, it gives that sweep's headline numbers (25 fishers in 1,105 households; no miller or salter; the flour, copper and salt gaps) from its own output |
| 2 | Coverage and failures grouped | it names the miller, salter and every other living never seen in sweep 1, and groups sweep 2's 44 siting refusals |
| 3 | `--vary` and `compare` | a grid over settlements is monotone in villages; two runs of the same code compare as no change on every measure |
| 4 | `--want`, the envelope, `--keep`, held-out seeds | a population target outside the range is reported with its distance; kept worlds open in the viewer (by §7's (a) until (b) exists) |
| 5 | `--run` (engine days with bots) and a page of charts | the page shows the report's distributions; the run's deaths and refused acts match a hand run of one seed |

**Size:**
- step 0: small, about 50 lines across the engine and the generator's callers, plus the test;
- steps 1 to 4: about 600 to 900 lines with tests;
- step 5: about 300.

## Why

- **Judging a world by one draw has failed repeatedly.** A seed that passes is chosen from draws nobody saw ([[DV-4 A failed check is evidence|DV-4]], [[DV-5 The generator is rebuilt now, lean|DV-5]]). The range
  report already moved the judgement to the range. This makes the range readable.
- **The sweeps' biggest findings were found by reading distributions, not checks.** Every village farms first; no miller or salter
  ever appears; no fishers on coasts; most stated lakes are refused. Each took a one-off script. With the tool, each would be one
  line of a standard report.
- **Calibration needs it** (the conversation on knobs, [[QV-21 The generator's knobs|QV-21]]). A knob is only usable if you can see the worlds it makes. A wanted
  population is only designable if you can see whether it exists in the distribution.
- **Speed decides whether it gets used.** Eight minutes for 30 seeds is a coffee; three is a glance. Step 0 is nearly free.

## Alternatives considered

- **Keep writing a script for each question,** as the sweeps did. Each reinvents its measures and reads them slightly differently
  (the two sweeps already disagreed on what counted as a village). Rejected.
- **A notebook.** Good for one exploration, bad as the common way: it is not tested, and it is not what a statement's range is
  judged by. A notebook can read `data.jsonl`.
- **A general experiment framework** (an optimiser or a hyper-parameter sweeper). It searches before we can see. The search for a
  knob setting that meets a target belongs in the generator ([[QV-21 The generator's knobs|QV-21]]), and any outside optimiser comes after the tool exists and only
  if hand-tuning proves too slow.
- **Ranges as a nightly check on the calibration worlds** ([[D2-245 The calibration suite is all twelve worlds of…|D2-245]]), failing when a distribution moves. Worth doing once step 3
  exists. It changes CI, so it is not part of this proposal.
- **Step 0 by building one World and sharing it** across the seven callers, instead of sharing its history. The world grows between
  the callers (holdings, people, work), so a shared World would read the wrong state. Sharing the history, which does not depend on
  what grows, is the safe cut.

## Open questions (for Zach; [[QV-22 The range tool's scope|QV-22]])

1. **Home:** a package `cybertron2/ranges/` (recommended), or keep growing `tools/range_report.py`.
2. **Seeds:** 30 by default, the same set (1 to 30) for every statement, and a held-out set (101 to 130) for checking a tuned knob.
3. **Step 0 changes the engine's wild layer.** It is a pure refactor with an identity test. Go, with its owner named on the merge?
4. **The page:** markdown and `data.jsonl` first, with charts at step 5 (recommended); or a page from step 1.
5. **Engine runs off by default** (recommended), or on for a short run because the run gate's verdict is only a proxy for a run.
6. **The report's leading measures:** which few lead and choose the "typical" world. Default: people, households, villages,
   livings by kind, pressure, elders' share, refusals.

## History

- **8 Dec 2026:** written at Zach's request ("Scope out this build properly now"), after the conversation on knobs ([[QV-21 The generator's knobs|QV-21]]). It builds
  on the range report ([[DV-5 The generator is rebuilt now, lean|DV-5]]) and the two sweeps ([[WV-9 A sweep of about 100 generated worlds, looked over for gaps|WV-9]]). Profiles of three builds found the World constructed eight to ten times
  inside a build (step 0).

## Sources

- `tools/range_report.py`; `cybertron2/world_format/attempts.py`; `cybertron2/landgen/write.py` (`generate`, `_generate`, the
  stages); `cybertron2/engine/wild.py` (`seed`, `model`, `weather`); `cybertron2/capacity/interface.py`; `c2viz/source.py`.
- `docs/review/37_growth/02zzzq_pipeline/ranges/profile.md` (the profile); `docs/review/37_growth/02zzzq_pipeline/sweep_gaps.md`
  and `sweep/` (the two sweeps).
- `proposals/failures_as_evidence.md` ([[DV-4 A failed check is evidence|DV-4]], held-out seeds); `proposals/world_as_built.md` (the attempts log);
  `proposals/generation_redesign.md` §4.2 (richness, monotone test, tuning by capacity); `proposals/sites_and_pins.md` (sites,
  refusals by pin); `proposals/calibration_worlds.md` ([[D2-245 The calibration suite is all twelve worlds of…|D2-245]]).
- Decisions: [[DV-4 A failed check is evidence|DV-4]], [[DV-5 The generator is rebuilt now, lean|DV-5]], [[DV-7 The built world is split into one layer file per generator stage|DV-7]], [[DV-8 Where a world falls on abundance|DV-8]], [[DV-11 A4 is the capacity interface only|DV-11]], [[DV-16 The generator may simulate an economy|DV-16]], [[DR-1 Substitute, don't layer|DR-1]], [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]]. Asks: [[QV-21 The generator's knobs|QV-21]], [[QV-22 The range tool's scope|QV-22]]. Deferred: [[LV-3 Make generation fast|LV-3]].
