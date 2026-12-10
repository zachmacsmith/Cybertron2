---
id: QA-97
kind: ask
state: closed
updated: "2026-12-10"
---

# The interfaces phase (QA-97)

*closed, by zach · arch*

## The question
default taken ([[DA-24 The restructure's goal is locality|DA-24]]'s third phase). [[DA-24 The restructure's goal is locality|DA-24]] names society, minds, the day, the body and needs. Measured at 055443a7d with tools/arch_measure (core_use for imports, access_sites for record sites in feature folders, a feature's own records excluded).
Reads by feature modules of records they do not own:
- parcels: 206, from 9 features (the wild 130, herding 28, farming 27). Most read the land's own fields: the whole record passed on 93, name 24, cover 20, parcel 12, node 12, res 9. These want a parcel interface: named queries.
- people: 76 reads and 9 writes (life 36, roads 16, wild 12, herding 10). The fields are transit 18 (where a person on a road is: part of a person's position with `at`, written by people's owner), alive 14, stage 6 and born 4 (life's), and the whole record 17. The remedy is a position query for transit and, for life's fields, either life's own record (as farming's fields moved off the parcel) or the body's interface.
- containers: 79 reads (the wild 53, roads 14). The whole record 32, stock 10, goods 6.
- Smaller: nodes 26, institutions 14 (plus 6 writes), know 6, claims 4 (plus 9 writes), mind 2.
Imports of core modules by feature modules:
- data: 41 modules, 39 names.
- things: 14 modules, 18 names.
- knowledge: 13 modules, 9 names.
- here: 13 modules, 4 names.
- owners.parcels: 12 modules, 15 names.
- acting: 7 modules, 11 names.
- minds: 5 modules, 4 names.
- No feature imports the day, needs, converse or the scheduler.
Default: start with the body and needs (the people record), which is on [[DA-24 The restructure's goal is locality|DA-24]]'s list, has measured reads, and unblocks life's rule E.2. Transit gets a position query (a person's place: a node, or a road and how far along it). Then society (institutions, claims), then minds (knowledge, know, mind), then the day (no feature imports it: its interface serves the core's own locality). Two more are not on [[DA-24 The restructure's goal is locality|DA-24]]'s list but are what the features read most: the land (parcels, owners.parcels, here) and goods (containers, things). They come last, so this ask can be answered first, and the parcel's schema is 37.4's ground ([[QA-87 A feature's own records declared in the world's shape|QA-87]]). data is the row tables, read-only; the row registry already serves as its interface, so it gets none. To decide: whether the land and goods belong in this phase, and the order.

**Zach's answer:** [[DA-25 The second locality queue amends DA-24|DA-25]]: the second locality queue first; people, containers and parcels get named queries after it, with reports of their read patterns


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]
