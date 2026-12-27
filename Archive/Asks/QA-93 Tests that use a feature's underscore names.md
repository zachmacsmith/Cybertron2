---
id: QA-93
kind: ask
state: closed
updated: "2026-12-27"
---

# Tests that use a feature's underscore names (QA-93)

*closed, by zach · arch*

## The question
default taken ([[DA-24 The restructure's goal is locality|DA-24]] section 3, underscore uses). Measured on the syntax tree: the engine and the tools use none of a feature's underscore names from outside its folder; the tests use 106 (the wild 88, herding 9, life 8, farming 1), mostly white-box tests of the wild's helpers (_on_road, _road_carcass, _fences, _river_parcel). Default: a ratchet (tests/test_arch_ownership.py PRIVATE) holds them so they only fall, and none is rewritten now. Adding test-only names to a feature's interface would widen it for no caller. To decide: whether white-box tests of a feature move into its folder (against [[QA-81 Herding's tests stay in tests while its code is carved into its…|QA-81]]'s default that tests stay in tests/), or each is rewritten onto the public path.

**Zach's answer:** the rest look fine too. (27 Dec, on the list of questions to close; spelling corrected)


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]
