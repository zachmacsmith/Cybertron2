---
id: WA-13
kind: thread
state: done
updated: "2026-12-09"
---

# Overnight milestone 1 (WA-13)

*done, by agent (provisional) · arch · touched 9 Dec (12 days ago)*

> **Next:** write tests/test_arch_ownership.py

## What it is
Overnight milestone 1: ratchets on the AST (writes and reads of each record from outside its owner, largest import cycle, imports inside functions, each package's imports into the engine, slot kinds per package)

## Done so far, and what is left
done 9 Dec: Done (a5ac7d3f5): tools/arch_measure.py counts on the syntax tree; tests/test_arch_ownership.py holds ceilings that may only fall. Start counts: writes outside the owner containers 175, parcels 105, people 86, buildings 83, herds 42 (all kinds 581); reads parcels 382, buildings 352, people 221, containers 196, herds 85; largest import cycle 44; imports inside functions 1135; wild into the engine 146 statements, 27 modules; wild slot kinds 44. Owners today: herds (herds.py), wild, mind (minds.py).

**Next:** milestone 2, hoisting imports and fixing clashing aliases.


## Linked
- parent: [[WA-12 Overnight run of 9 to 10 Dec on the restructure|Overnight run of 9 to 10 Dec on the restructure (WA-12)]]


## Mentioned by
- [[WA-14 Overnight milestone 2|Overnight milestone 2 (WA-14)]]
