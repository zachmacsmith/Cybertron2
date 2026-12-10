---
id: QA-87
kind: ask
state: open
updated: "2026-12-09"
---

# A feature's own records declared in the world's shape (QA-87)

*open · arch*

## The question
**A feature's own records declared in the world's shape (schema.NESTED)**: default taken (item 3, landing B). The world's shape (engine/schema.py, [[D4-100 The world record's shape is declared and versioned|D4-100]]) listed only top-level tables of records; farming's records sit one level down (s["farming"]["crops"][pid]), so schema.py gained NESTED, {(key, table): fields}, checked by unknown() and part of the fingerprint (WORLD_SCHEMA 18 on claude/arch-overhaul, 19 in the spec). Their types are declared in the feature (farming/state.py FIELDS and LATER, rule C), checked as each record is seeded, as herding's are. The alternative was a top-level table per feature record (s["crops"]), which spreads a feature's state over several top-level keys. schema.py is 37.4's ([[D4-100 The world record's shape is declared and versioned|D4-100]]): posted on the board. To decide: whether 37.4 keeps NESTED as the way a feature's records enter the shape.


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]


## Mentioned by
- [[QA-97 The interfaces phase|The interfaces phase (QA-97)]]
- [[The world record's shape and its version|The world record's shape and its version]]
