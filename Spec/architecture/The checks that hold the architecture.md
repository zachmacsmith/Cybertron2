---
id: docs/cybertron2/spec/architecture/checks.md
kind: spec
updated: "2027-01-01"
---
# The checks that hold the architecture

*spec · `docs/cybertron2/spec/architecture/checks.md` · area [[architecture - checks|architecture/checks]]*

> The architecture's checks are run by a machine, not by a session's memory. Only what Zach has decided is written here; the design is in `docs/review/41_architecture/contracts.md`.


## Summary

The architecture's checks are run by a machine, not by a session's memory. Only what Zach has decided is written here; the design
is in `docs/review/41_architecture/contracts.md`.

## Decided

- [[DA-3 The architecture's checks|DA-3]]: The architecture's checks (load check, schema test, counters, conformance and property tests, stored replays, prompt snapshots) run in CI, not by sessions' memory; when CI runs them is open ([[QA-9 Whether a CI job on every push runs a small set of stored bot-played…|QA-9]]).
- [[D4-128 The checks start with two steps, then stop to be judged|D4-128]]: The checks start with two steps, then stop to be judged: a list giving every world one job, and a few rules read from run journals, tried on the runs the bug sweep read and then on runs it did not; nothing more of the proposed structure is built until the rules are seen to find true faults with few false alarms

## Mechanics

- **The architecture's checks run in CI** ([[DA-3 The architecture's checks|DA-3]]). These are the load check, the schema test, the counters, the conformance and property
  tests, the stored replays and the prompt snapshots. When CI runs them, and which tools it uses, are still open ([[QA-9 Whether a CI job on every push runs a small set of stored bot-played…|QA-9]], [[QA-13 Which dev tools to adopt, run in CI|QA-13]]).

*Current as of 1 Jan 2027: [[DA-3 The architecture's checks|DA-3]], [[D4-128 The checks start with two steps, then stop to be judged|D4-128]].*
