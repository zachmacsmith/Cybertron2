---
id: LA-18
kind: deferred
state: open
updated: "2026-12-09"
---

# Farming is marked required in its manifest only because the core… (LA-18)

*open · arch*

## Later
engine/features/farming/package.py says required=True, which the field documents as a feature every world needs; worlds do switch farming off (-farming). The real reason is that world.py imports farming's state for the reap, set_share and shares primitives, and seed_fields imports farm for seeded crops. Unplugging it: those primitives registered from farming's manifest (a primitives slot), the seeding as a seed step, then required=False and an unplug test for a world without fields.


## Linked
- parent: [[WA-12 Overnight run of 9 to 10 Dec on the restructure|Overnight run of 9 to 10 Dec on the restructure (WA-12)]]
- waits on: [[WA-12 Overnight run of 9 to 10 Dec on the restructure|Overnight run of 9 to 10 Dec on the restructure (WA-12)]]
