---
id: QA-94
kind: ask
state: open
updated: "2026-12-09"
---

# Which engine modules are the remaining physical features, and their… (QA-94)

*open · arch*

## The question
default taken ([[DA-24 The restructure's goal is locality|DA-24]]: the remaining physical features carved one at a time, smallest import count first). Counted by importing modules at 20c2fcf3b: wear (1; a fitting's wear, its field on the building record, so it goes into building, which also takes one of [[LA-20 Building's last outside reads|LA-20]]'s foreign fields), keeping (2, salt inland), fuel (5), waters (6), roads (6), climate (7), stores (9), gear (14), process (14), things (23). Not counted as physical features: renewal, clocks, outcomes, yields, labour, needs (shared models every feature computes with, which become small interfaces), and society, minds, the day and the body (the interfaces phase). To decide: the list, and whether renewal and the other shared models count as features.


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]


## Mentioned by
- [[QA-95 A water body's fish grow at its parcels' rates weighted by their size|A water body's fish grow at its parcels' rates weighted by their size (QA-95)]]
- [[QA-96 Roads' carve the defaults the lane took|Roads' carve: the defaults the lane took (QA-96)]]
