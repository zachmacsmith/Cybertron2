---
id: DA-20
kind: decision
state: live
updated: "2027-01-01"
---

# Every record has one owner with named operations that mean something… (DA-20)

*live · 9 Dec · spec: [[process - how_we_work|process/how_we_work]]*

## The rule
**Every record has one owner with named operations that mean something in the world (herd.lose, herd.calve), not a setter per field; writes from outside the owner are banned; reads from outside are counted and may only fall; each record's defaults are declared once, at load. A job written in several places ([[LR-1 Jobs written several times whose copies disagree, each to be made one…|LR-1]]) becomes one operation under its owner. Piloted on herds, then the body, goods, people, buildings, parcels; no second feature package moves until wild's slots are merged into a few general hooks checked against declared signatures at load, and the body and goods are owned.** (its order amended by [[DA-24 The restructure's goal is locality|DA-24]]: the locality queue; the one-owner rule holds) (partly replaced by [[DA-24 The restructure's goal is locality|DA-24]]: This queue replaces [[DA-20 Every record has one owner with named operations that mean something…|DA-20]]'s order where they differ;)

## Where it came from
conversation (9 Dec: "One owner per record, with named operations. Writes from outside the owner are banned now. Reads from outside are counted and may only fall. Each record's defaults are declared once, at load. Operations must mean something in the world (herd.lose, herd.calve), not a setter per field.")


## Linked
- parent: [[WA-11 Building wave 1 of the overhaul's build plan|Building wave 1 of the overhaul's build plan (WA-11)]]
- decides: [[QR-6 Whether the overhaul builds record ownership|Whether the overhaul builds record ownership (QR-6)]]


## Mentioned by
- [[DA-24 The restructure's goal is locality|The restructure's goal is locality (DA-24)]]
- [[QA-12 Whether to record as a rule|Whether to record as a rule (QA-12)]]
- [[QA-102 The two-way core files|The two-way core files (QA-102)]]
- [[QR-6 Whether the overhaul builds record ownership|Whether the overhaul builds record ownership (QR-6)]]
- [[QR-8 Whether moving features into packages first|Whether moving features into packages first (QR-8)]]
- *and 1 index or audit notes*
