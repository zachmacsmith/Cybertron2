---
id: docs/cybertron2/proposals/engine_version.md
kind: proposal
updated: "2027-01-01"
---
# The engine's version, recorded with every run

*proposal · retrospective, accepted: D5-34 · `docs/cybertron2/proposals/engine_version.md`*

> The engine carries a version, `cybertron2.engine.ENGINE_VERSION`, written into every run's `run.json` (`engine_version`) and its journal provenance (`version`), and bumped with every change to what the engine does. `docs/cybertron2/engine_versions.md` logs each version's commit, its changes and the 


**Status:** retrospective, accepted: [[D5-34 The engine carries a version|D5-34]]
**Owner:** bench (code in `cybertron2/engine/__init__.py`, `run.py`, `journal.py`; the record's spec is 37.1's)

## Summary

The engine carries a version, `cybertron2.engine.ENGINE_VERSION`, written into every run's `run.json` (`engine_version`) and its
journal provenance (`version`), and bumped with every change to what the engine does. `docs/cybertron2/engine_versions.md` logs
each version's commit, its changes and the decisions behind them.

## The proposal (as built)

- v0.0 = 00c8cb9b (the Scattering's engine), v0.1 = 008566eb, v0.1.1 = 7ead9565 (twenty changes, [[D5-15 Vermin's sudden illness is scaled to the worlds' own rat densities|D5-15]] to [[D5-31 seat_models may be a list of blocks {head, rest, households}|D5-31]]), v0.1.2 = the
  overnight calibration ([[D5-32 Every world seeds each person's inherited knowledge with every…|D5-32]], [[D5-33 Calibration v0.1.2|D5-33]]).
- A patch number for a calibration or a fix; a minor number for a new mechanism or a change to what a person is told.

## Why

Zach, 14 Dec: "Actually build the necessary engine changes on this branch with the appropriate version bumps." Runs on the
dataset could not be told apart by the engine that ran them except by commit.

## Alternatives considered

- The git commit alone: kept as well (provenance already has it), but a commit says nothing of what changed.

## Open questions

- Whether the dataset card should group runs by engine version (37.1's area).

## Affects

`engine/__init__.py`, `engine/run.py`, `engine/journal.py`, `engine_versions.md`; 37.1's `record/execution.md` (asked on the board).

## History

- 14 Dec 2026: built overnight at Zach's request; written up as a retrospective proposal; [[D5-34 The engine carries a version|D5-34]] recorded.

## Sources

Zach's overnight message, 14 Dec 2026.
