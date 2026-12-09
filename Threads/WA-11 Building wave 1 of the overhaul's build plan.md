---
id: WA-11
kind: thread
state: queued
updated: "2026-12-09"
---

# Building wave 1 of the overhaul's build plan (WA-11)

*queued · arch · touched 9 Dec (today)*

> **Next:** Zach (9 Dec): he never asked for identical checkpoint hashes; we are restructuring. The bar for the branch is now: the suite passes (tests updated where behaviour is meant to change, said in the commit), runs stay deterministic, worlds run end to end and a few days of output are read. Hashes are information, not a gate. Next: the package loader and wild as the first package, once Zach confirms.

## What it is
Building wave 1 of the overhaul's build plan: the joins (1.1 per-world context, 1.2 the scheduler of [[DA-16 Time within the day runs on a more general scheduler with clear…|DA-16]], 1.3 seed steps, 1.4 rows by feature), structural, one short branch and pull request per step, each leaving the behaviour check's six worlds and the act tour unchanged

## Done so far, and what is left
started


## Linked
- parent: [[WA-7 The overhaul's build plan|The overhaul's build plan (WA-7)]]
- under it: [[CR-2 The build plan against the overhaul branch|The build plan against the overhaul branch (CR-2)]] (open)
- under it: [[DA-18 The engine's restructure is built on one long-lived branch|The engine's restructure is built on one long-lived branch (DA-18)]] (live)
- under it: [[LR-1 Jobs written several times whose copies disagree, each to be made one…|Jobs written several times whose copies disagree, each to be made one… (LR-1)]] (open)
- under it: [[OA-14 Correct the build plan's seed steps|Correct the build plan's seed steps (OA-14)]] (open)
- under it: [[QA-58 How the night's parts go onto the scheduler|How the night's parts go onto the scheduler (QA-58)]] (open)
- under it: [[QA-59 Whether the item and craft tables' row order becomes explicit before…|Whether the item and craft tables' row order becomes explicit before… (QA-59)]] (open)
- under it: [[QA-60 Which engine features and standalone tools to delete, since the…|Which engine features and standalone tools to delete, since the… (QA-60)]] (open)
- under it: [[QR-5 Whether commits on the overhaul branch that claim only to move code…|Whether commits on the overhaul branch that claim only to move code… (QR-5)]] (open)
- under it: [[QR-6 Whether the overhaul builds record ownership|Whether the overhaul builds record ownership (QR-6)]] (open)
- under it: [[QR-7 Whether design work on goods with identity|Whether design work on goods with identity (QR-7)]] (open)
- under it: [[QR-8 Whether moving features into packages first|Whether moving features into packages first (QR-8)]] (open)


## Mentioned by
- [[DA-18 The engine's restructure is built on one long-lived branch|The engine's restructure is built on one long-lived branch (DA-18)]]
- [[QA-58 How the night's parts go onto the scheduler|How the night's parts go onto the scheduler (QA-58)]]
- [[QA-59 Whether the item and craft tables' row order becomes explicit before…|Whether the item and craft tables' row order becomes explicit before… (QA-59)]]
- [[QA-60 Which engine features and standalone tools to delete, since the…|Which engine features and standalone tools to delete, since the… (QA-60)]]
- [[QR-5 Whether commits on the overhaul branch that claim only to move code…|Whether commits on the overhaul branch that claim only to move code… (QR-5)]]
- [[QR-6 Whether the overhaul builds record ownership|Whether the overhaul builds record ownership (QR-6)]]
- [[QR-7 Whether design work on goods with identity|Whether design work on goods with identity (QR-7)]]
- [[QR-8 Whether moving features into packages first|Whether moving features into packages first (QR-8)]]
- [[WA-2 Time within a day as a spine seam|Time within a day as a spine seam (WA-2)]]
- [[WA-8 Building phase 0 of the overhaul's build plan|Building phase 0 of the overhaul's build plan (WA-8)]]
- [[WR-2 A review of the engine's overhaul against its design and build plan|A review of the engine's overhaul against its design and build plan (WR-2)]]
- [[LR-1 Jobs written several times whose copies disagree, each to be made one…|Jobs written several times whose copies disagree, each to be made one… (LR-1)]]
- [[LR-3 A thread has no log of reports|A thread has no log of reports (LR-3)]]
- [[OA-14 Correct the build plan's seed steps|Correct the build plan's seed steps (OA-14)]]
- [[CR-2 The build plan against the overhaul branch|The build plan against the overhaul branch (CR-2)]]
