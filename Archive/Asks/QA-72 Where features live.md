---
id: QA-72
kind: ask
state: closed
updated: "2026-12-09"
---

# Where features live (QA-72)

*closed, by zach · arch*

## The question
Zach, 9 Dec: 'I feel like it's all part of cybertron 2 engine, so if anything they should all be in a feature folder or something under the engine?' Top-level packages were never decided: cybertron2/wild/ dates from the ecology branch (9 Nov), and the woods followed it by default ([[QA-68 Which feature is the second package, and how much of it moves|QA-68]]); feature_packages.md §4.1 (a proposal) drew one folder of packages. Proposed: engine/features/<name>/ for all; engine/ keeps the core; engine/owners/ the kernel's records ([[DA-22 engineowners keeps only the owners of records the kernel holds for…|DA-22]]); the measures count a feature's imports out of its folder into the core and into other features. Move only, one feature a commit.

**Zach's answer:** I agree on this move into a features folder


## Linked
- parent: [[WA-12 Overnight run of 9 to 10 Dec on the restructure|Overnight run of 9 to 10 Dec on the restructure (WA-12)]]


## Mentioned by
- [[DA-23 Every feature lives in one folder under the engine…|Every feature lives in one folder under the engine… (DA-23)]]
