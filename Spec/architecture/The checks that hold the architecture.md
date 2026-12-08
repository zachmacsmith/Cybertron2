---
id: docs/cybertron2/spec/architecture/checks.md
kind: spec
updated: "2026-12-07"
---
# The checks that hold the architecture

*spec · `docs/cybertron2/spec/architecture/checks.md` · area [[architecture - checks|architecture/checks]]*

> The architecture's checks are run by a machine, not by a session's memory. Only what Zach has decided is written here; the design is in `docs/review/41_architecture/contracts.md`.


## Summary

The architecture's checks are run by a machine, not by a session's memory. Only what Zach has decided is written here; the design
is in `docs/review/41_architecture/contracts.md`.

## Decided

- [[DA-3 The architecture's checks|DA-3]]: The architecture's checks (load check, schema test, counters, conformance and property tests, stored replays, prompt snapshots) run in CI, not by sessions' memory; when CI runs them is open ([[QA-9 Whether a CI job on every push runs a small set of stored bot-played…|QA-9]]).

## Mechanics

- **The architecture's checks run in CI** ([[DA-3 The architecture's checks|DA-3]]). These are the load check, the schema test, the counters, the conformance and property
  tests, the stored replays and the prompt snapshots. When CI runs them, and which tools it uses, are still open ([[QA-9 Whether a CI job on every push runs a small set of stored bot-played…|QA-9]], [[QA-13 Which dev tools to adopt, run in CI|QA-13]]).

*Current as of 7 Dec 2026: [[DA-3 The architecture's checks|DA-3]].*
