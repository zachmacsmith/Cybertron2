---
id: docs/cybertron2/spec/architecture/harness.md
kind: spec
updated: "2026-12-08"
---
# The run harness

*spec · `docs/cybertron2/spec/architecture/harness.md` · area [[architecture - harness|architecture/harness]]*

> The harness runs a world, keeps its record and replays it. A past run reproduces at the commit it was recorded on. How a run is recorded, branched and viewed is in spec/record/ (owner 37.1). These rules are grouped here by the proposed parts, which are not decided ([[QA-1 Whether the engine is split into six parts, each importing only the…|QA-1]]).


## Summary

The harness runs a world, keeps its record and replays it. A past run reproduces at the commit it was recorded on. How a run is
recorded, branched and viewed is in spec/record/ (owner 37.1). These rules are grouped here by the proposed parts, which are not
decided ([[QA-1 Whether the engine is split into six parts, each importing only the…|QA-1]]).

## Decided

- [[DR-1 Substitute, don't layer|DR-1]] (1) (written in spec/process/how_we_work.md): past runs reproduce at their recorded commit, not on HEAD.
- [[DA-10 The peoples world w4 and the multi-model runs world move to the core…|DA-10]]: the next runs of the peoples world w4 and the multi-model runs world are not comparable with past ones; the other
  old-prompt world files are not migrated.

## Mechanics

- **A past run reproduces at its recorded commit,** not on HEAD. No old code path is kept alive so old worlds replay, unless Zach
  names an active comparison arm with a stated removal condition ([[DR-1 Substitute, don't layer|DR-1]] (1)).
- **World files left on the old prompt are not migrated;** they reproduce at their recorded commit ([[DA-10 The peoples world w4 and the multi-model runs world move to the core…|DA-10]]).
- **The record, the runner's steps, branching and views** are as spec/record/ says.

## Open

- Whether the experiment becomes its own layer: a run declared as a world, its packs and the version of what agents read ([[QA-39 Whether the experiment becomes its own layer|QA-39]]).
- Whether the reply schema is held fixed for a stretch ([[QA-28 Whether the reply schema is held fixed for a whole stretch|QA-28]]).
- Whether players and readers keep two contracts ([[QA-8 Whether the players and readers keep two contracts|QA-8]]).
- Whether the engine gets one diagnostics stream ([[QA-37 Whether the engine gets one diagnostics stream|QA-37]]).
- When CI runs the stored replays ([[QA-9 Whether a CI job on every push runs a small set of stored bot-played…|QA-9]], the critic's).

*Current as of 8 Dec 2026: [[DR-1 Substitute, don't layer|DR-1]], [[DA-10 The peoples world w4 and the multi-model runs world move to the core…|DA-10]].*
