---
id: DA-19
kind: decision
state: live
updated: "2026-12-09"
---

# On the overhaul branch, a commit that only moves code leaves the… (DA-19)

*live · 9 Dec · spec: [[process - how_we_work|process/how_we_work]]*

## The rule
**On the overhaul branch, a commit that only moves code leaves the behaviour check identical; a commit that changes behaviour says so first and shows the fields that differ. If a move changes output, its cause is found first: order of events only, relabelled with the cause and the differing fields recorded; an old bug exposed, fixed in its own behaviour-change commit; otherwise the move is wrong and is fixed. Never relabelled without a stated cause. Tests for an owned record go through its operations and queries; a move commit changes no expected value; tests are rewritten in their own commits, not mixed with code.**

## Where it came from
conversation (9 Dec: "Commits that only move code leave the behaviour check identical. Commits that change behaviour say so first, then show the fields that differ. If a move changes output, find the cause before anything else ... Never relabel without a stated cause.")


## Linked
- parent: [[WA-11 Building wave 1 of the overhaul's build plan|Building wave 1 of the overhaul's build plan (WA-11)]]
- decides: [[QR-5 Whether commits on the overhaul branch that claim only to move code…|Whether commits on the overhaul branch that claim only to move code… (QR-5)]]


## Mentioned by
- [[DA-24 The restructure's goal is locality|The restructure's goal is locality (DA-24)]]
- [[QR-5 Whether commits on the overhaul branch that claim only to move code…|Whether commits on the overhaul branch that claim only to move code… (QR-5)]]
- [[WA-11 Building wave 1 of the overhaul's build plan|Building wave 1 of the overhaul's build plan (WA-11)]]
- [[How we work the process and its mechanisms|How we work: the process and its mechanisms]]
