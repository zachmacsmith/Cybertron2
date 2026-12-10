---
id: QA-88
kind: ask
state: open
updated: "2026-12-09"
---

# Beasts grazing a field eat down a dead crop standing (QA-88)

*open · arch*

## The question
**Beasts grazing a field eat down a dead crop standing**: default taken (item 3, rule E.4's demonstration for farming). A crop that died ([[D4-106 Can apart from works|D4-106]]) stood on its holding as a dead crop until the ground was broken or sown. Now a field that beasts grazed tonight (the parcel's grazed head, written by herding) also loses its dead crop, holding by holding, in farming's grazed stubble step. The change touches engine/features/farming/farm.py only. Stock turned onto a stubble eat and tread the dead stalks, and the dead-crop sign then ends sooner. To decide: whether grazing should clear a dead crop, or only working the ground (as before).


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]


## Mentioned by
- [[QA-98 The six demonstration behaviour changes|The six demonstration behaviour changes (QA-98)]]
