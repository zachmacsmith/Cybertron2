---
id: QA-100
kind: ask
state: open
updated: "2026-12-10"
---

# Processing's carve: the defaults the lane took (QA-100)

*open · arch*

## The question
default taken (processing containers' carve, merged 1bd569ac9; [[DA-24 The restructure's goal is locality|DA-24]] with [[DA-25 The second locality queue amends DA-24|DA-25]], E.4 not tried).
1. The folder is named processing (smoking, drying, retting, salting).
2. The rows stay in the rows registry.
3. verbs' lot helpers (_load_lot, _load_units, _take_down, _container_at, CONTAINER_WORDS, the tend branch) and night's two step wrappers stay outside.
4. The lot description (from things) and the smokehouse sign context (from building's signs) moved in.
5. Rule C: a lot is checked when load or lay_ground makes it; a fitting row when process.py first loads; a lot made by a bare new_thing is not checked.
6. R1 not met: the named queries that replaced 15 field reads take records (is_lot, lot_into, lot_words, decay, done_kg on a thing; lots, room, fuel_tonight, fuel_have, take_down_units, done_on on tables; is_smokehouse, sets_fit, work_floor on a building).
7. R3 partly met: process.py still imports night (spoil_rate), knowledge and verbs (salting) inside functions.
8. The lane force-pushed its own branch once, to split a build commit holding tests. The keeping tests passed at every step; no lot is hung in the four hash worlds in 4 days, so the hashes prove little here. To decide: whether any of these is wrong.


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]
