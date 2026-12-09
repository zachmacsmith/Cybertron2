---
id: WA-11
kind: thread
state: queued
updated: "2026-12-08"
---

# Building wave 1 of the overhaul's build plan (WA-11)

*queued · arch · touched 8 Dec (1 day ago)*

> **Next:** 1.1 merged (PR 88); 1.2 merged in part (PR 92; the night's parts wait on [[QA-58 How the night's parts go onto the scheduler|QA-58]]); 1.3 merged (PR 93); 1.4 first part merged (PR 99: single-feature tables in cybertron2/engine/rows/); next in 1.4: the buildings' tables (WORK_HOURS writes into ROOMS, FITTINGS, MONUMENTS, BLUEPRINTS at import) and the spoilage tables (write into ITEMS); ITEMS and TECHNIQUES wait on [[QA-59 Whether the item and craft tables' row order becomes explicit before…|QA-59]]; manifests on [[QA-5 Whether every feature declares a manifest|QA-5]]

## What it is
Building wave 1 of the overhaul's build plan: the joins (1.1 per-world context, 1.2 the scheduler of [[DA-16 Time within the day runs on a more general scheduler with clear…|DA-16]], 1.3 seed steps, 1.4 rows by feature), structural, one short branch and pull request per step, each leaving the behaviour check's six worlds and the act tour unchanged

## Done so far, and what is left
started


## Linked
- parent: [[WA-7 The overhaul's build plan|The overhaul's build plan (WA-7)]]
- under it: [[OA-14 Correct the build plan's seed steps|Correct the build plan's seed steps (OA-14)]] (open)
- under it: [[QA-58 How the night's parts go onto the scheduler|How the night's parts go onto the scheduler (QA-58)]] (open)
- under it: [[QA-59 Whether the item and craft tables' row order becomes explicit before…|Whether the item and craft tables' row order becomes explicit before… (QA-59)]] (open)


## Mentioned by
- [[QA-58 How the night's parts go onto the scheduler|How the night's parts go onto the scheduler (QA-58)]]
- [[QA-59 Whether the item and craft tables' row order becomes explicit before…|Whether the item and craft tables' row order becomes explicit before… (QA-59)]]
- [[WA-2 Time within a day as a spine seam|Time within a day as a spine seam (WA-2)]]
- [[WA-8 Building phase 0 of the overhaul's build plan|Building phase 0 of the overhaul's build plan (WA-8)]]
- [[OA-14 Correct the build plan's seed steps|Correct the build plan's seed steps (OA-14)]]
