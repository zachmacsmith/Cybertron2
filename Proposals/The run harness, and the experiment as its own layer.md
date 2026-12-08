---
id: docs/cybertron2/proposals/architecture_harness.md
kind: proposal
updated: "2026-12-08"
---
# The run harness, and the experiment as its own layer

*proposal · discussion (8 Dec, OA-8). Open: QA-28, QA-39. · `docs/cybertron2/proposals/architecture_harness.md`*

> the run harness: the runner, record and replay, and the experiment as its own layer


**Status:** discussion (8 Dec 2026). Decided beneath it: [[DR-1 Substitute, don't layer|DR-1]] (1), past runs reproduce at their recorded commit; the run record
(spec/record/, [[D1-1 The run record supports everything cybertron 1's instrument did|D1-1]] to [[D1-5 Storage|D1-5]], 37.1's) (spec/architecture/harness.md).
**Owner:** arch ([[W-112 Priority thread b|W-112]]), for the boundary. The run record is 37.1's; `run.py` and `branch.py` are 37.4's.
**Thread:** [[W-112 Priority thread b|W-112]]. Part 6 of [architecture_overhaul.md](architecture_overhaul.md).

## Summary

The harness runs a world: it resumes, branches, takes the command line, starts a run and counts its cost. It sits after the day and
may import every part. Two things move: the start checks leave the engine for a runner outside it, and the experiment (which world,
which packs, which version of what agents read, which arms) becomes a declared layer instead of engine settings that pick code
paths.

## The proposal

1. **The engine's run is the day loop only.** `engine/run.py` (1,409 lines at d2a08834) holds the day loop, the start checks, the
   command line, prompt assembly and the parallel calls. The start checks (the day-0 capacity baseline, the gate check) move into a
   **runner** outside the engine: it checks the world, opens the journal, wires the players and calls the day loop. That removes two
   of the four backward imports (`run.py` importing `capacity` and `landgen.gate_check`). [[QA-8 Whether the players and readers keep two contracts|QA-8]].
2. **Branching reads the day's phase list** (architecture_day.md), not its own copy of the step order.
3. **Replay as the safety net.** Stored bot replays and prompt snapshots are the critic's and builder's ([[WR-1 Record-keeping to enforcement redesign|WR-1]], [[WB-2 The replay safety net|WB-2]]:
   `tools/arch_checks.py behaviour`), run in CI. Structural steps must match them exactly; a redesign states its invariants, shows the
   changes and saves new references ([[DR-1 Substitute, don't layer|DR-1]] (3)).
4. **The experiment as its own layer** ([[QA-39 Whether the experiment becomes its own layer|QA-39]]). A run is declared as:
   - a **world** (the built world, [[DA-11 World generation is a pipeline of stages|DA-11]]);
   - its **packs** (switchable bundles of rows, [[D4-103 The engine overhaul goes ahead, in phases|D4-103]]);
   - the **instrument's version**: the prompt's frame and lines, sign words, the interface and the parse, recorded per run
     (architecture_minds.md §7);
   - its **arms**, as declared differences from a base (a pack on or off, a society section swapped, a model, a schema held fixed),
     never as engine settings that select code paths.

   The settings that selected whole paths (`CORE.on`, `VW.on`, `EVN.on`) are gone or always on since 8 Dec ([[DA-10 The peoples world w4 and the multi-model runs world move to the core…|DA-10]], pull requests 16
   and 20). Two remain at d2a08834: the climate's switch (`climate.on`, 8 sites) selects the weather's path, and written craft
   lines (`craft_lines.on`, 2 sites in `iface.py`) select what a technique's description says. Under this layer each becomes a pack
   or a declared difference. A schema held fixed for a stretch ([[QA-28 Whether the reply schema is held fixed for a whole stretch|QA-28]]) would be one such difference.
5. **Cost** is counted per call by the model service (`infra/llm.py`); counting it by the feature that wrote each prompt line waits
   on prompt lines being named slots (target.md §14 item 9). Not needed now.
6. **Resumed runs restart conversations.** Measured on water_runs_models_r1, the harness (a stopped run resumed, often under new
   code that changed everyone's schema) caused 18 to 29% of the cost in conversation starts (review_8dec.md part 2). Fixing the
   instrument's version for a run (item 4) is the architecture's answer; the rest is how runs are operated.

## Why

- The engine depended on its own analyses (target.md §13): the day loop imported the capacity model and the gate.
- Experimental confounds: arms were settings flags and code paths (review_8dec.md part 2).
- A run's result is only comparable with another if both declare what agents read.

## Alternatives considered

- **Keep the start checks in the engine:** the engine keeps depending on satellites.
- **Arms as world-file variants only:** what agents read is then not recorded, and a code change between segments silently changes
  the stimulus.

## Open questions

[[QA-8 Whether the players and readers keep two contracts|QA-8]] (the runner); [[QA-39 Whether the experiment becomes its own layer|QA-39]] (the experiment's layer); [[QA-28 Whether the reply schema is held fixed for a whole stretch|QA-28]] (a schema held for a stretch); [[LA-3 Rewinding or forking a run with an evening or a night's urgent call…|LA-3]] is fixed on main for the evening
([[WB-1 Report-only CI for code|WB-1]]) and can be closed by its owner (37.4).

## Affects

spec/record/ (37.1's); `run.py`, `branch.py`, `api.py`, `exchange.py`; `infra/llm.py`; the world file.

## History

- **8 Dec 2026:** written from target.md §13 (contract 2), §14 items 8 and 9, §15 (part 5), §17 (the experiment, from the world) and
  review_8dec.md part 2, as part of the rewrite ([[OA-8 Write the architecture itself as spec records in specarchitecture|OA-8]]). [[W-112 Priority thread b|W-112]]'s next step had named the experiment's layer; [[QA-39 Whether the experiment becomes its own layer|QA-39]] asks it.

## Sources

target.md §13 to §15, §17; review_8dec.md; restart_cause.py; legacy_paths.md; spec/record/; the code at d2a08834.
