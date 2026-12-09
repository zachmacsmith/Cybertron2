---
id: WA-11
kind: thread
state: queued
updated: "2026-12-09"
---

# Building wave 1 of the overhaul's build plan (WA-11)

*queued · arch · touched 9 Dec (today)*

> **Next:** Course corrected after neon's critique (9 Dec): wave 1 so far wrapped the joins instead of cutting them. Now, in order: (1) report-only counters in the checks: here._w reaches outside here.py (69), generic set calls (188 in 18 files), files writing s[mind] (12), imports across a part map (report until [[QA-1 Whether the engine is split into six parts, each importing only the…|QA-1]]); (2) the run's day state as a typed day context instead of one SimpleNamespace; night._RATES, founders._NETS and world's _seed_things removed; (3) the night's parts on the scheduler ([[QA-58 How the night's parts go onto the scheduler|QA-58]], recommend now (b) under [[DR-1 Substitute, don't layer|DR-1]]); (4) 1.4 properly: explicit row order ([[QA-59 Whether the item and craft tables' row order becomes explicit before…|QA-59]]), one registry replacing the four import-time row mutators and the patch loops, side tables onto rows, the named-branch ratchet; then wave 2. Seed steps' input keys frozen until c2viz's world schema ([[OA-14 Correct the build plan's seed steps|OA-14]]).

## What it is
Building wave 1 of the overhaul's build plan: the joins (1.1 per-world context, 1.2 the scheduler of [[DA-16 Time within the day runs on a more general scheduler with clear…|DA-16]], 1.3 seed steps, 1.4 rows by feature), structural, one short branch and pull request per step, each leaving the behaviour check's six worlds and the act tour unchanged

## Done so far, and what is left
started


## Linked
- parent: [[WA-7 The overhaul's build plan|The overhaul's build plan (WA-7)]]
- under it: [[DA-18 The engine's restructure is built on one long-lived branch|The engine's restructure is built on one long-lived branch (DA-18)]] (live)
- under it: [[OA-14 Correct the build plan's seed steps|Correct the build plan's seed steps (OA-14)]] (open)
- under it: [[QA-58 How the night's parts go onto the scheduler|How the night's parts go onto the scheduler (QA-58)]] (open)
- under it: [[QA-59 Whether the item and craft tables' row order becomes explicit before…|Whether the item and craft tables' row order becomes explicit before… (QA-59)]] (open)


## Mentioned by
- [[DA-18 The engine's restructure is built on one long-lived branch|The engine's restructure is built on one long-lived branch (DA-18)]]
- [[QA-58 How the night's parts go onto the scheduler|How the night's parts go onto the scheduler (QA-58)]]
- [[QA-59 Whether the item and craft tables' row order becomes explicit before…|Whether the item and craft tables' row order becomes explicit before… (QA-59)]]
- [[WA-2 Time within a day as a spine seam|Time within a day as a spine seam (WA-2)]]
- [[WA-8 Building phase 0 of the overhaul's build plan|Building phase 0 of the overhaul's build plan (WA-8)]]
- [[OA-14 Correct the build plan's seed steps|Correct the build plan's seed steps (OA-14)]]
