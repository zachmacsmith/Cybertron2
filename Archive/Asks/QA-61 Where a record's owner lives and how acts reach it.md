---
id: QA-61
kind: ask
state: closed
updated: "2026-12-09"
---

# Where a record's owner lives and how acts reach it (QA-61)

*closed, by default (provisional) · arch*

## The question


**Zach's answer:** (a): a leaf module per record (engine/owners/herds.py), imported by anything, importing only the store's helpers (tags); acts call it through here.do so act code does not reach the world behind Here. Taken because it keeps the owner out of the import cycle (44 stays 44) and adds nothing to World, which every module already reaches.


## Linked
- parent: [[WA-15 Overnight milestone 3|Overnight milestone 3 (WA-15)]]


## Mentioned by
- [[DA-22 engineowners keeps only the owners of records the kernel holds for…|engine/owners/ keeps only the owners of records the kernel holds for… (DA-22)]]
- [[WA-15 Overnight milestone 3|Overnight milestone 3 (WA-15)]]
