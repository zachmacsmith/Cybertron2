---
id: QA-99
kind: ask
state: open
updated: "2026-12-10"
---

# Gear's carve: the defaults the lane took (QA-99)

*open · arch*

## The question
default taken (gear's carve, merged cd4dd30cc; [[DA-24 The restructure's goal is locality|DA-24]] with [[DA-25 The second locality queue amends DA-24|DA-25]], E.4 not tried).
1. Gear's rows stay in the rows registry (rows/layers/gear.py): in the folder they put data.py and 11 more modules in the largest cycle and raised data's feature imports 1 -> 2.
2. The mending act moved into gear/acts.py, loaded lazily; it imports knowledge, a caller file (R3 not met there).
3. verbs resolves the named item and passes it to mend_gear.
4. Reads of gear's fields on other records counted by a new arch_measure.field_reads (FEATURE_FIELDS), skipping the field's FACETS owner.
5. things.py's 'gear in set' became placed(c).
6. Gear's record check runs at a world's restore only (pieces are made in play).
7. R1 not met for placed, fishing, laid, broken_laid (they take container records the wild and things.py loop over).
8. Then, on the main lane (87b2003b5): gear is a required package and the goods' owner reaches pieces through a new 'goods' hook point (created, destroyed, moved, wear, life), lending its own container records to the hook: the owner names no feature (two-way core files 17 -> 16). This trades [[DA-24 The restructure's goal is locality|DA-24]]'s rule D (no new slot for a feature every world has; gear is required) and [[DA-25 The second locality queue amends DA-24|DA-25]]'s R4 (a new mechanism with one user) for R3 (a floor file names no feature). The alternative: the container's pieces bookkeeping (making, moving, destroying and wearing pieces) moves down into the goods' owner, which owns the container record, and gear reads pieces through the owner's queries; that undoes part of gear's carve and touches goods with identity ([[DA-21 While the overhaul works on encapsulation, design work on goods with…|DA-21]]). Hashes on the four worlds unchanged throughout. To decide: whether any of these is wrong
8. adds a hook point to packages.py.


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]
