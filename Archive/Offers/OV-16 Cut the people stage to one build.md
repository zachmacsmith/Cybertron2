---
id: OV-16
kind: offer
state: closed
updated: "2026-12-08"
---

# Cut the people stage to one build (OV-16)

*closed, by zach · c2viz*

## The offer
Offered 8 Dec after Zach: 'I thought the whole point of what you are doing right now is removing legacy code and infinite routes for doing each individual thing?' The generator has two people builds (forward: engine/generate.py tree_forward, simulated and fitted; backward: peoplegen, opt-in). Both end in the same writer (spec_from_tree). Recommended: backward (the present is what a world states; generation_redesign.md §4.3). Waits on Zach's go (it settles [[Q-45 The generation redesign|Q-45]]'s third part). Cost: 11 hand-written specs in cybertron2/specs/ build their people forward through generate.build; under [[DR-1 Substitute, don't layer|DR-1]] they move to the backward build or are regenerated; generate.py is engine code (37.4 named on the merge).

**Zach's answer:** Zach, 8 Dec: 'Keep only backward and delete forward.'


## Linked
- parent: [[WV-8 The lean generator rebuild, built|The lean generator rebuild, built (WV-8)]]


## Mentioned by
- [[DV-12 The people stage has one build, backward|The people stage has one build, backward (DV-12)]]
- [[OV-20 Evaluate the two people builds|Evaluate the two people builds (OV-20)]]
- [[07 The build plan (short)|07: The build plan (short)]]
- [[The two people builds, side by side (OV-20, for Q-45 and OV-16)|The two people builds, side by side (OV-20, for Q-45 and OV-16)]]
