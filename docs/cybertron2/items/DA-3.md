---
id: DA-3
kind: decision
owner: arch
state: live
by: zach
created: "2026-12-07"
seq: 498
parent: ["W-112"]
area: architecture/checks
date: 7 Dec
source: "conversation (7 Dec: \"Zach, 7 Dec: \"I agree this should become CI.\"\")"
---
**The architecture's checks (load check, schema test, counters, conformance and property tests, stored replays, prompt snapshots) run in CI, not by sessions' memory; when CI runs them is open (QA-9).**
