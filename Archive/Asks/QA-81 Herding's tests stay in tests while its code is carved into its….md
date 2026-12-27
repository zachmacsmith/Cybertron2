---
id: QA-81
kind: ask
state: closed
updated: "2026-12-27"
---

# Herding's tests stay in tests/ while its code is carved into its… (QA-81)

*closed, by zach · arch*

## The question
default taken (item 1 of [[DA-24 The restructure's goal is locality|DA-24]], rule B says carve whole, its tests included): the herding tests stay in tests/ for now. They share files and helpers with farming, the roads and the wild (test_cybertron2_package_c, use_by_physics, slaughter_signs and others), so moving them means splitting those files first. Section 3 of the queue (tests onto interfaces) is where they move. Rule E.4's demonstration change (94fcd8a3b) therefore touched only herding's folder in code; its test (e83f4afc4) is in tests/. Zach: is that acceptable for item 1, or should the herding tests move before item 3?

**Zach's answer:** the rest look fine too. (27 Dec, on the list of questions to close; spelling corrected)


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]


## Mentioned by
- [[QA-93 Tests that use a feature's underscore names|Tests that use a feature's underscore names (QA-93)]]
