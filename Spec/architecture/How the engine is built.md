---
id: docs/cybertron2/spec/architecture/principles.md
kind: spec
updated: "2026-12-08"
---
# How the engine is built

*spec · `docs/cybertron2/spec/architecture/principles.md` · area [[architecture - principles|architecture/principles]]*

> Everything new in the engine is data on general, shared mechanisms, built within the agreed architecture without being asked. A system may own what truly belongs to it. A new mechanism replaces the old one; it is not added beside it.


## Summary

Everything new in the engine is data on general, shared mechanisms, built within the agreed architecture without being asked. A
system may own what truly belongs to it. A new mechanism replaces the old one; it is not added beside it.

## Decided

- [[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]] (written in spec/process/how_we_work.md): everything new is built within the agreed architecture without being asked.
- [[D2-354 The architecture is a healthy balance, not a strict one|D2-354]] (written in spec/process/how_we_work.md): the architecture is a healthy balance, not a strict one.
- [[DR-1 Substitute, don't layer|DR-1]] (written in spec/process/how_we_work.md): substitute, don't layer; no default byte-identity with legacy code.
- [[D4-24 The world grows by data, and agents explore and learn it|D4-24]] (written in spec/core/architecture.md): the world grows by data, and agents explore and learn it.
- [[DA-12 The overhaul's code reaches main one step at a time|DA-12]] (written in spec/process/how_we_work.md): the overhaul's code reaches main one step at a time.
- [[DA-8 The overhaul's build starts with phase 0 of the build plan|DA-8]]: the overhaul's build starts with phase 0, the safety net; cutting code is a stated aim, not a line-count target.

## Mechanics

- **Features are data on the core's general mechanisms.** Behaviour attaches to declared properties of rows, never to a thing's
  name. Interface and signs are rendered from data. Every registry is checked when it loads ([[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]]).
- **Every brief states this and every review checks it.** A guard test fails on a new branch on a named thing ([[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]]).
- **Most of the world is data on general, shared primitives**, extended when a new feature needs it. A system may own its
  specifics where they truly belong to it ([[D2-354 The architecture is a healthy balance, not a strict one|D2-354]]).
- **When a new mechanism replaces an old one, the old path is removed** by default. Byte-identity with old outputs is a guard
  only for pure structural refactors ([[DR-1 Substitute, don't layer|DR-1]] (2), (3)).
- **New actions are added as data** on a small set of verbs; agents come to know them in the world, not from a manual ([[D4-24 The world grows by data, and agents explore and learn it|D4-24]]).
- **The overhaul's build starts with phase 0:** reference bot runs, an act tour, prompt snapshots, the checkpoint property test,
  CI, and counters as a report ([[DA-8 The overhaul's build starts with phase 0 of the build plan|DA-8]]).
- **Each phase states what it deletes and reports the lines removed.** Once the standard worlds are chosen, the act tour's
  coverage over them lists the unreached code for Zach to choose what goes. A counter of unreached lines may only fall ([[DA-8 The overhaul's build starts with phase 0 of the build plan|DA-8]]).
- **The overhaul's code reaches main one step at a time,** each pull request merging on green checks ([[DA-12 The overhaul's code reaches main one step at a time|DA-12]], written in
  spec/process/how_we_work.md).

## Open

- Whether the overhaul replaces the postponement of the feature-package cut ([[QA-35 Whether the architecture overhaul Zach opened on 24 Nov|QA-35]]).
- Whether a mechanism has a lifecycle: local first, shared at its second user ([[QA-36 Whether a mechanism has a lifecycle|QA-36]]).
- Whether the overdue promotions are paced by content ([[QA-4 Whether the overdue promotions|QA-4]]).
- Whether every feature declares a manifest ([[QA-5 Whether every feature declares a manifest|QA-5]]).

*Current as of 8 Dec 2026: [[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]], [[D2-354 The architecture is a healthy balance, not a strict one|D2-354]], [[DR-1 Substitute, don't layer|DR-1]], [[D4-24 The world grows by data, and agents explore and learn it|D4-24]], [[DA-8 The overhaul's build starts with phase 0 of the build plan|DA-8]], [[DA-12 The overhaul's code reaches main one step at a time|DA-12]].*
