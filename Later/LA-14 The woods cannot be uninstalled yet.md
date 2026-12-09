---
id: LA-14
kind: deferred
state: open
updated: "2026-12-09"
---

# The woods cannot be uninstalled yet (LA-14)

*open · arch*

## Later
Milestone 7 moved the woods' code (cybertron2/woods/), not its data. With the woods off, making a world whose parcels carry wood: {kind, ...} fails in world.seed_places (KeyError 'S'): the core reads every state key that names a resource as a stock of its own, and the wood, young and dead resources, the felling and gathering techniques and the FORESTS table are the core's (founders, frozen under [[OA-14 Correct the build plan's seed steps|OA-14]], and the capacity model read FORESTS). To make the woods a package a world can run without: its rows joined through the rows slot, its state key taken by place.stocks and refused by name when the package is off (as a monument is), and founders' and the capacity model's reads of FORESTS through the package. Waits on [[OA-14 Correct the build plan's seed steps|OA-14]] (founders frozen) for the founders part; the rest can go first.


## Linked
- parent: [[WA-12 Overnight run of 9 to 10 Dec on the restructure|Overnight run of 9 to 10 Dec on the restructure (WA-12)]]
- waits on: [[WA-12 Overnight run of 9 to 10 Dec on the restructure|Overnight run of 9 to 10 Dec on the restructure (WA-12)]]


## Mentioned by
- [[QA-69 Whether to carry on making the woods removable|Whether to carry on making the woods removable (QA-69)]]
- [[WA-12 Overnight run of 9 to 10 Dec on the restructure|Overnight run of 9 to 10 Dec on the restructure (WA-12)]]
- [[WA-19 Overnight milestone 7|Overnight milestone 7 (WA-19)]]
- [[WA-20 Overnight milestone 8|Overnight milestone 8 (WA-20)]]
