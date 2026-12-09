---
id: DA-22
kind: decision
state: live
updated: "2026-12-09"
---

# engine/owners/ keeps only the owners of records the kernel holds for… (DA-22)

*live · 9 Dec · spec: architecture*

## The rule
**engine/owners/ keeps only the owners of records the kernel holds for everyone (goods and containers, parcels, the person's core record, the body as its own part). A feature's record is owned inside that feature, as its state fragment and its operations (herds in herding, holdings in farming, set things and the dead with the feature that makes them), each still a leaf that imports only the store; a feature's writes and its behaviour live in one place. Replaces the default taken on [[QA-61 Where a record's owner lives and how acts reach it|QA-61]] (a leaf per record under engine/owners/). Records are made private to their feature where possible; one shared across many features is either an earlier design to untangle or a shared mechanism to promote (architecture_world_rules.md §4).**

## Where it came from
conversation (9 Dec: "[[QA-61 Where a record's owner lives and how acts reach it|QA-61]] was a default, not my decision. The design says each record kind's owner is its feature (architecture_world_rules.md §2). Keep engine/owners/ only for records the kernel holds for everyone (goods and containers, parcels, the person's core record; the body as its own part). Move feature records' owners into their feature, as its state fragment and operations (herds into herding, holdings into farming, set things and the dead with the feature that makes them), still importing only the store so they stay leaves. A feature's writes and its behaviour should live in one place.")


## Linked
- parent: [[WA-12 Overnight run of 9 to 10 Dec on the restructure|Overnight run of 9 to 10 Dec on the restructure (WA-12)]]


## Mentioned by
- [[DA-23 Every feature lives in one folder under the engine…|Every feature lives in one folder under the engine… (DA-23)]]
- [[QA-70 Where the dead's owner goes|Where the dead's owner goes (QA-70)]]
- [[QA-71 Where the holdings' owner goes|Where the holdings' owner goes (QA-71)]]
- [[QA-72 Where features live|Where features live (QA-72)]]
- [[WA-12 Overnight run of 9 to 10 Dec on the restructure|Overnight run of 9 to 10 Dec on the restructure (WA-12)]]
- [[LA-17 The set things' owner into the wild, with the laid gear and the take…|The set things' owner into the wild, with the laid gear and the take… (LA-17)]]
- [[The world rules features, shared mechanisms, write ownership, and…|The world rules: features, shared mechanisms, write ownership, and…]]
- [[Core events answered by their owners a death, a birth, plots…|Core events answered by their owners: a death, a birth, plots…]]
- [[The kernel|The kernel]]
