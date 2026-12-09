---
id: QA-80
kind: ask
state: withdrawn
updated: "2026-12-09"
---

# The wild's willow never sees grazing (QA-80)

*withdrawn, by agent (provisional) · arch*

## The question
found while uncoupling farming and herding (item 2): engine/features/wild/renewal.py:29 decides 'grazed' with int(h.get('count', 0)) > 0, but a herd's head is the sum of its roles (cows, bulls, oxen, young; herding's head()), so the test is always false and willow on a grazed parcel always regrows in full (WILLOW['grazed'] 0.5 never applies). Left as it is (the wild is lane 2's; fixing it is a behaviour change). Proposed fix: read the parcel's 'grazed' head that herding now records (PA.grazed), which also removes the wild's read of herd records. Zach: fix it in the wild's lane, with the behaviour change stated?


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]
