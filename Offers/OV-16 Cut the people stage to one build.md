---
id: OV-16
kind: offer
state: open
updated: "2026-12-08"
---

# Cut the people stage to one build (OV-16)

*open · c2viz*

## The offer
Offered 8 Dec after Zach: 'I thought the whole point of what you are doing right now is removing legacy code and infinite routes for doing each individual thing?' The generator has two people builds (forward: engine/generate.py tree_forward, simulated and fitted; backward: peoplegen, opt-in). Both end in the same writer (spec_from_tree). Recommended: backward (the present is what a world states; generation_redesign.md §4.3). Waits on Zach's go (it settles [[Q-45 The generation redesign|Q-45]]'s third part). Cost: 11 hand-written specs in cybertron2/specs/ build their people forward through generate.build; under [[DR-1 Substitute, don't layer|DR-1]] they move to the backward build or are regenerated; generate.py is engine code (37.4 named on the merge).


## Linked
- parent: [[WV-8 The lean generator rebuild, built|The lean generator rebuild, built (WV-8)]]


## Mentioned by
- [[07 The build plan (short)|07: The build plan (short)]]
