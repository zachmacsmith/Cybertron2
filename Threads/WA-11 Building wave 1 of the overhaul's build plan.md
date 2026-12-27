---
id: WA-11
kind: thread
state: active
updated: "2026-12-09"
---

# Building wave 1 of the overhaul's build plan (WA-11)

*active · arch · touched 9 Dec (18 days ago)*

> **Next:** Zach's overnight order (9 Dec; [[DA-19 On the overhaul branch, a commit that only moves code leaves the…|DA-19]], [[DA-20 Every record has one owner with named operations that mean something…|DA-20]], [[DA-21 While the overhaul works on encapsulation, design work on goods with…|DA-21]]; docs/review/41_architecture/overnight_9dec.md): 1) ratchets on the AST (writes and reads from outside each record's owner, largest import cycle, imports inside functions, each package's imports into the engine, slot kinds per package); 2) cheap cleanups (hoist imports that move without a cycle, fix clashing aliases: PK is packs and packages); 3) the herds owner, then the report; 4) the body and goods owners, unifying their duplicated jobs; 5) people, buildings, parcels; 6) merge wild's slots into a few general hooks checked against declared signatures; 7) the second package

## What it is
Building wave 1 of the overhaul's build plan: the joins (1.1 per-world context, 1.2 the scheduler of [[DA-16 Time within the day runs on a more general scheduler with clear…|DA-16]], 1.3 seed steps, 1.4 rows by feature), structural, one short branch and pull request per step, each leaving the behaviour check's six worlds and the act tour unchanged

## Done so far, and what is left
started


## Linked
- parent: [[WA-7 The overhaul's build plan|The overhaul's build plan (WA-7)]]
- under it: [[CR-2 The build plan against the overhaul branch|The build plan against the overhaul branch (CR-2)]] (open)
- under it: [[DA-18 The engine's restructure is built on one long-lived branch|The engine's restructure is built on one long-lived branch (DA-18)]] (live)
- under it: [[DA-19 On the overhaul branch, a commit that only moves code leaves the…|On the overhaul branch, a commit that only moves code leaves the… (DA-19)]] (live)
- under it: [[DA-20 Every record has one owner with named operations that mean something…|Every record has one owner with named operations that mean something… (DA-20)]] (live)
- under it: [[DA-21 While the overhaul works on encapsulation, design work on goods with…|While the overhaul works on encapsulation, design work on goods with… (DA-21)]] (live)
- under it: [[DA-24 The restructure's goal is locality|The restructure's goal is locality (DA-24)]] (live)
- under it: [[LR-1 Jobs written several times whose copies disagree, each to be made one…|Jobs written several times whose copies disagree, each to be made one… (LR-1)]] (open)
- under it: [[LR-23 Which unused or little-used engine features to delete|Which unused or little-used engine features to delete (LR-23)]] (open)
- under it: [[OA-14 Correct the build plan's seed steps|Correct the build plan's seed steps (OA-14)]] (open)
- under it: [[QA-58 How the night's parts go onto the scheduler|How the night's parts go onto the scheduler (QA-58)]] (open)
- under it: [[QA-59 Whether the item and craft tables' row order becomes explicit before…|Whether the item and craft tables' row order becomes explicit before… (QA-59)]] (open)
- under it: [[QA-60 Which engine features and standalone tools to delete, since the…|Which engine features and standalone tools to delete, since the… (QA-60)]] (closed)
- under it: [[QR-5 Whether commits on the overhaul branch that claim only to move code…|Whether commits on the overhaul branch that claim only to move code… (QR-5)]] (closed)
- under it: [[QR-6 Whether the overhaul builds record ownership|Whether the overhaul builds record ownership (QR-6)]] (closed)
- under it: [[QR-7 Whether design work on goods with identity|Whether design work on goods with identity (QR-7)]] (closed)
- under it: [[QR-8 Whether moving features into packages first|Whether moving features into packages first (QR-8)]] (closed)
- under it: [[WA-12 Overnight run of 9 to 10 Dec on the restructure|Overnight run of 9 to 10 Dec on the restructure (WA-12)]] (done)
- under it: [[WA-21 The locality queue|The locality queue (WA-21)]] (paused)


## Mentioned by
- [[DA-18 The engine's restructure is built on one long-lived branch|The engine's restructure is built on one long-lived branch (DA-18)]]
- [[DA-19 On the overhaul branch, a commit that only moves code leaves the…|On the overhaul branch, a commit that only moves code leaves the… (DA-19)]]
- [[DA-20 Every record has one owner with named operations that mean something…|Every record has one owner with named operations that mean something… (DA-20)]]
- [[DA-21 While the overhaul works on encapsulation, design work on goods with…|While the overhaul works on encapsulation, design work on goods with… (DA-21)]]
- [[DA-24 The restructure's goal is locality|The restructure's goal is locality (DA-24)]]
- [[QA-58 How the night's parts go onto the scheduler|How the night's parts go onto the scheduler (QA-58)]]
- [[QA-59 Whether the item and craft tables' row order becomes explicit before…|Whether the item and craft tables' row order becomes explicit before… (QA-59)]]
- [[QA-60 Which engine features and standalone tools to delete, since the…|Which engine features and standalone tools to delete, since the… (QA-60)]]
- [[QA-92 The hourly scheduled task still wakes this session with the old WA-11…|The hourly scheduled task still wakes this session with the old WA-11… (QA-92)]]
- [[QR-5 Whether commits on the overhaul branch that claim only to move code…|Whether commits on the overhaul branch that claim only to move code… (QR-5)]]
- [[QR-6 Whether the overhaul builds record ownership|Whether the overhaul builds record ownership (QR-6)]]
- [[QR-7 Whether design work on goods with identity|Whether design work on goods with identity (QR-7)]]
- [[QR-8 Whether moving features into packages first|Whether moving features into packages first (QR-8)]]
- [[WA-2 Time within a day as a spine seam|Time within a day as a spine seam (WA-2)]]
- [[WA-8 Building phase 0 of the overhaul's build plan|Building phase 0 of the overhaul's build plan (WA-8)]]
- [[WA-12 Overnight run of 9 to 10 Dec on the restructure|Overnight run of 9 to 10 Dec on the restructure (WA-12)]]
- [[WA-21 The locality queue|The locality queue (WA-21)]]
- [[WR-2 A review of the engine's overhaul against its design and build plan|A review of the engine's overhaul against its design and build plan (WR-2)]]
- [[LR-1 Jobs written several times whose copies disagree, each to be made one…|Jobs written several times whose copies disagree, each to be made one… (LR-1)]]
- [[LR-3 A thread has no log of reports|A thread has no log of reports (LR-3)]]
- [[LR-4 The behaviour check compares against the merge base of --base and…|The behaviour check compares against the merge base of --base and… (LR-4)]]
- [[LR-23 Which unused or little-used engine features to delete|Which unused or little-used engine features to delete (LR-23)]]
- [[OA-14 Correct the build plan's seed steps|Correct the build plan's seed steps (OA-14)]]
- [[CR-2 The build plan against the overhaul branch|The build plan against the overhaul branch (CR-2)]]
- [[Core events answered by their owners a death, a birth, plots…|Core events answered by their owners: a death, a birth, plots…]]
- [[The wild split into packages by what calls what|The wild split into packages by what calls what]]
