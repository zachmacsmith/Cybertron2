---
id: QA-68
kind: ask
state: closed
updated: "2026-12-09"
---

# Which feature is the second package, and how much of it moves (QA-68)

*closed, by default (provisional) · arch*

## The question
Default taken: the woods (engine/forests.py), the plan's 'woods' row (feature_packages.md §7), small and with its own seeding, renewal rules and night, so it tests the hooks. Moved to cybertron2/woods/: the forest stocks seeded on a parcel at a world's making, the three growth steps and their renewal rules (slow, young, dead), dead wood shed, the woods' night. Stays core: the fire's fuel (heat_of, fuel_order, burn, fuel_words), moved first from forests.py to engine/fuel.py, since day, process, prompt, night and verbs use it and fire is core; the woods' tables (FORESTS in engine/rows/woods.py), read by founders (frozen, [[OA-14 Correct the build plan's seed steps|OA-14]]) and the capacity model; the woods' rows in data.py (wood, young and dead resources, the felling and gathering techniques), which the core's goods and verbs name. Animals (the plan's pilot) not chosen: the herds reach farm, signs, verbs and the wild, too large for a test of the hooks tonight.


## Linked
- parent: [[WA-19 Overnight milestone 7|Overnight milestone 7 (WA-19)]]


## Mentioned by
- [[QA-72 Where features live|Where features live (QA-72)]]
