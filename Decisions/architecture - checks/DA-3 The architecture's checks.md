---
id: DA-3
kind: decision
state: live
updated: "2026-12-07"
---

# The architecture's checks (DA-3)

*live · 7 Dec · spec: [[architecture - checks|architecture/checks]]*

## The rule
**The architecture's checks (load check, schema test, counters, conformance and property tests, stored replays, prompt snapshots) run in CI, not by sessions' memory; when CI runs them is open ([[QA-9 Whether a CI job on every push runs a small set of stored bot-played…|QA-9]]).**

## Where it came from
conversation (7 Dec: "Zach, 7 Dec: "I agree this should become CI."")


## Linked
- parent: [[W-112 Priority thread b|Priority thread b (W-112)]]


## Mentioned by
- [[QA-9 Whether a CI job on every push runs a small set of stored bot-played…|Whether a CI job on every push runs a small set of stored bot-played… (QA-9)]]
- [[WA-6 Checks and CI for the overhaul|Checks and CI for the overhaul (WA-6)]]
- [[Record-keeping to enforcement redesign from post-hoc auditability to…|Record-keeping to enforcement redesign: from post-hoc auditability to…]]
- [[Proposal the overhaul's build plan|Proposal: the overhaul's build plan]]
- [[The checks that hold the architecture|The checks that hold the architecture]]
- [[09 The integrator's answer to the critique (08)|09: The integrator's answer to the critique (08)]]
- *and 1 index or audit notes*
