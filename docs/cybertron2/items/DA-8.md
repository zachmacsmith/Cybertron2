---
id: DA-8
kind: decision
owner: arch
state: live
by: zach
created: "2026-12-08"
seq: 503
parent: ["WA-7"]
decides: ["OA-5", "OA-1", "OA-3"]
date: 8 Dec
source: "conversation (8 Dec: \"conversation (8 Dec: \"yes do this. Please start the build\"), answering OA-5 and whether to start phase 0\")"
---
**The overhaul's build starts with phase 0 of the build plan (the safety net: reference bot runs, an act tour, prompt snapshots, the checkpoint property test, CI, counters as a report). Cutting code is a stated aim, not a line-count target: each phase states what it deletes and reports the lines removed; after the standard worlds are chosen, coverage over them with the act tour lists the unreached code for Zach to choose what goes; a counter of unreached lines may only fall.**
