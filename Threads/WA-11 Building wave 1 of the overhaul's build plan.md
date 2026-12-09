---
id: WA-11
kind: thread
state: queued
updated: "2026-12-09"
---

# Building wave 1 of the overhaul's build plan (WA-11)

*queued · arch · touched 9 Dec (today)*

> **Next:** On claude/arch-overhaul ([[DA-18 The engine's restructure is built on one long-lived branch|DA-18]]), each commit checked against the one before (behaviour check: six worlds, prompts, schemas, act tour; 128 checkpoint hashes and run logs of four worlds identical to main). Done 9 Dec: the night as 23 named parts over a context (_RATES gone); the day out of run.py into day.py with typed Day and Run contexts and steps as scheduler events; data.py's patch loops folded into its rows (WORK_HOURS gone); ratchet test on six counts; the old prompt's craft notes, manual texts, note texts and second rendering removed (leftover 22); six uncalled functions removed; the minds' record given one owner (minds.py, files touching it 12 to 2). Coverage: only 48 statements are uncalled anywhere; the engine's size is features. Next: the feature registrations in data.py (gear, process, stores, wild) as pure rows composed at one place; then views reaching through to the world (._w 74).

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
- under it: [[QA-60 Which engine features and standalone tools to delete, since the…|Which engine features and standalone tools to delete, since the… (QA-60)]] (open)


## Mentioned by
- [[DA-18 The engine's restructure is built on one long-lived branch|The engine's restructure is built on one long-lived branch (DA-18)]]
- [[QA-58 How the night's parts go onto the scheduler|How the night's parts go onto the scheduler (QA-58)]]
- [[QA-59 Whether the item and craft tables' row order becomes explicit before…|Whether the item and craft tables' row order becomes explicit before… (QA-59)]]
- [[QA-60 Which engine features and standalone tools to delete, since the…|Which engine features and standalone tools to delete, since the… (QA-60)]]
- [[WA-2 Time within a day as a spine seam|Time within a day as a spine seam (WA-2)]]
- [[WA-8 Building phase 0 of the overhaul's build plan|Building phase 0 of the overhaul's build plan (WA-8)]]
- [[OA-14 Correct the build plan's seed steps|Correct the build plan's seed steps (OA-14)]]
