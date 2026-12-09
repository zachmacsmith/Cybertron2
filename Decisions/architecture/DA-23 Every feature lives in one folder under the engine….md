---
id: DA-23
kind: decision
state: live
updated: "2026-12-09"
---

# Every feature lives in one folder under the engine… (DA-23)

*live · 9 Dec · spec: architecture*

## The rule
**Every feature lives in one folder under the engine, cybertron2/engine/features/<name>/ (the wild, the woods, herding, farming, building, and each feature carved out later); engine/ keeps the core and engine/owners/ the kernel's records ([[DA-22 engineowners keeps only the owners of records the kernel holds for…|DA-22]]). Whether a feature can be switched off is said by its manifest and checked by the unplug test, not by its location. The structure measures count each feature's imports out of its folder, into the core and into other features.**

## Where it came from
conversation (9 Dec: "I agree on this move into a features folder")


## Linked
- parent: [[WA-12 Overnight run of 9 to 10 Dec on the restructure|Overnight run of 9 to 10 Dec on the restructure (WA-12)]]
- decides: [[QA-72 Where features live|Where features live (QA-72)]]


## Mentioned by
- [[QA-72 Where features live|Where features live (QA-72)]]
- [[WA-12 Overnight run of 9 to 10 Dec on the restructure|Overnight run of 9 to 10 Dec on the restructure (WA-12)]]
- [[Core events answered by their owners a death, a birth, plots…|Core events answered by their owners: a death, a birth, plots…]]
- [[The kernel|The kernel]]
