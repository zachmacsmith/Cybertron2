---
id: docs/cybertron2/proposals/engine_lines.md
kind: proposal
updated: "2026-12-27"
---
# Engine lines: a frozen version for benchmark runs beside the one being rebuilt

*proposal · discussion · `docs/cybertron2/proposals/engine_lines.md`*

> a frozen engine for benchmark runs beside the one being rebuilt; every version a published run used tagged and runnable; runs labelled by what they are for; the published runs' versions measured


**Status:** discussion (27 Dec 2026). Nothing decided, nothing built.

**Owner:** critic wrote it up from Zach's remarks ([[LR-9 Engine lines|LR-9]]); for arch ([[W-112 Priority thread b|W-112]]) and bench ([[W-201 Monocultural benchmark worlds|W-201]]) to take on.

## Summary

Two copies of the engine are kept on purpose. One is frozen, so that every model in a benchmark plays the same rules. The other is being
rebuilt for later runs. Today both exist as long branches, with no rule for either, and no command that runs an old version. The runs
themselves turn out to be well recorded: versioning is not too messy to start now.

## What the published runs show (measured 27 Dec)

Read from the journals of the 179 published runs that keep one (of 232 folders):

- **All 179 record their commit and a hash of every engine file.** They used 61 commits and 56 distinct engines.
- **Society Eval's worlds need few engines.** In each of the Scattering and Fallowmere, the repeats and 5.6 runs differ from the first
  runs in two files (`life.py` and `run.py`: who plays a household's head), and a few in a third (`verbs.py`: a crash fix). An earlier
  try at Opus heads and its Haiku controls ran on a later engine, 24 files different, and was rerun for that reason ([[O-221 Rerun the Opus-heads arms on the code their worlds' 5.5 arms ran on|O-221]]).
- **Four commits, behind 25 of those runs, are not on GitHub.** Each was made on a session's machine. Every version of those 25 runs was rebuilt here
  from what the repository holds (the two base commits, `heads_backport_*.patch`, and the fix 0ac02b0f) and matches the recorded hashes
  file for file. Nothing is lost, but only because the patches were kept.
- **18 runs started with uncommitted edits.** Four of them, in Fallowmere and the Scattering, were rebuilt above; the rest, nine of them in Narrowdale,
  were not checked.
- **Limit:** this reads the code at a run's start. A run resumed on newer code records that in its segments, which were not read.

## The proposal

### 1. Two lines, each with a name

| Line | For | May change |
|---|---|---|
| **Frozen** (`society-eval-0.1`) | runs compared with earlier runs | crash fixes and publishing only; a clearer message or a new world is a new 0.x.y; anything that changes how hard a world is starts a new 0.x ([[DE-6 One numbering for benchmarks and engines. A benchmark is numbered 0.x…|DE-6]]) |
| **Next** | the restructured engine and all new mechanics | freely; calibrated on test worlds, never compared with the frozen line |

- A known fault in the frozen line stays, and is written in the bug register with the version it was found on. It is fixed on the next line.
- Society Eval 0.1 spans three engines, one a world (v0.0, v0.1 and v0.2.x). That is sound within a world, which is where models are compared.
- Neither line needs to be on `main` until the next line is ready. `main` then becomes the next line, and the frozen line stays a branch.

### 2. Every version can be found and run

- **A tag for each engine that a published run used,** pushed before the run starts. A run on an untagged or edited engine says so.
- **The four missing commits put back** as tags, from the patches.
- **One command:** `run --engine 0.1.1 <world>` checks out that tag in its own folder and runs there. The run record's design has this already
  (spec/record/branching.md); sessions do it by hand today.

### 3. What a run is for

One word on each run and experiment: **benchmark**, **calibration** (test worlds on the next line), **pilot**, or **probe** (one question about
the engine or a prompt). It sits in the experiments table ([[DE-2 Runs stay in one flat list on the Hub. An experiments table kept in…|DE-2]]), so nothing on Hugging Face moves or is renamed. Only `benchmark` runs
on one line may be compared by default.

## Why

Zach, 27 Dec: "I HAVE to run on the same engine version and worlds because I need comparability, so even tho I know the world has
calibration issues and bugs it was what I compared prev models on". And: "It makes sense to have two copies, because one is the older
one that is frozen for run comparability (while allowing some small bug fixes etc ...)".

## Alternatives considered

- **One engine with old behaviour behind switches.** Rejected already for good reason ([[DR-1 Substitute, don't layer|DR-1]]): old paths would live on in the new code.
- **Move the benchmark to the new engine and rerun everything.** Clean, but every earlier model is paid for again.

## Open questions

1. Whether a new model is compared on the frozen line for good, or Society Eval 0.2 replaces it once the next line is calibrated.
   Recommended: 0.2 starts fresh, with a few models run on both to link them.
2. What counts as a small fix. Recommended: it only touches a case that crashed before.
3. How this meets the ask for one engine before any card or test ([[Q4-2 One engine before any card or test|Q4-2]]): that ask is about the next line only.

## Affects

spec/record/; `engine_versions.md` (on the benchmark's branch); the bug register; [[DE-2 Runs stay in one flat list on the Hub. An experiments table kept in…|DE-2]]; [[W4-5 How the engine's checks, their worlds, documents and results are…|W4-5]]'s world list (one job per world).

## History

- **27 Dec 2026:** written from Zach's remarks while comparing rebuilt threads with his memory; the runs' versions measured the same day.
- 27 Dec 2026: Zach asked whether this links with the new engine version registry. It does: the registry ([[W-28 The Cybertron 2 website|W-28]], pull request 194) gives each version a file, a tag and the match from a run to its version, which is most of part 2. Left here: naming one version as the frozen line, the one command that runs an old version, and a purpose word on each run. To discuss later, at Zach's word.

## Sources

[[LR-9 Engine lines|LR-9]], [[LR-10 Bugs searched for in runs automatically and regularly, each noted…|LR-10]], [[LR-11 Runs on Hugging Face labelled by what they are for|LR-11]]; [[Q-110 The engine-runs-1 tag could not be pushed|Q-110]]; [[W-223 Engine versions and a running log of every engine change and why, on…|W-223]]; [[D5-34 The engine carries a version|D5-34]]; [[W-218 Opus-heads arms rerun on the code their worlds' 5.5 arms ran on|W-218]], [[O-221 Rerun the Opus-heads arms on the code their worlds' 5.5 arms ran on|O-221]]; run_record.md; the published runs' journals.
