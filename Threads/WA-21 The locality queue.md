---
id: WA-21
kind: thread
state: queued
updated: "2026-12-09"
---

# The locality queue (WA-21)

*queued · arch · touched 9 Dec (today)*

> **Next:** Items 1, 2, 3, 5 and 6 done (notes: docs/review/41_architecture/locality_queue.md). Item 3: farming's fields in s['farming']['crops'] (world schema 18 here, 19 in the spec), rule E met ([[QA-88 Beasts grazing a field eat down a dead crop standing|QA-88]]), names 46 -> 41; its surface still wide (verbs' 12 names, capacity's 8 formulas): section 3. Item 4 (building) running as lane [[WA-24 Locality queue item 4, a parallel lane|WA-24]]: merge it when it reports (expect a conflict in verbs.py's clearing: landing A's built_over and became_field). Then the remaining physical features, the interfaces on society, minds, the day and the body, section 3, and the end-of-day report. Asks from item 3: [[QA-86 Every parcel has a farming record, whatever its cover and whether…|QA-86]], [[QA-87 A feature's own records declared in the world's shape|QA-87]], [[QA-88 Beasts grazing a field eat down a dead crop standing|QA-88]].

## What it is
Zach's redirect of 9 Dec ([[DA-24 The restructure's goal is locality|DA-24]]), from a review. Worktree scratchpad/ov, branch claude/arch-overhaul. Notes: docs/review/41_architecture/locality_queue.md (before and after numbers per item).

## Done so far, and what is left
started

## Where
- `docs/review/41_architecture/locality_queue.md`


## Linked
- parent: [[WA-11 Building wave 1 of the overhaul's build plan|Building wave 1 of the overhaul's build plan (WA-11)]]
- under it: [[LA-6 Death and birth|Death and birth (LA-6)]] (open)
- under it: [[LA-8 Seven of the buildings' owner's operations set one field whose shape…|Seven of the buildings' owner's operations set one field whose shape… (LA-8)]] (open)
- under it: [[LA-9 Tests set a building's fields straight into the store|Tests set a building's fields straight into the store (LA-9)]] (open)
- under it: [[LA-10 Plots changing hands|Plots changing hands (LA-10)]] (open)
- under it: [[LA-11 A building raised in play|A building raised in play (LA-11)]] (open)
- under it: [[LA-12 The fence is one feature spread over three modules, and several…|The fence is one feature spread over three modules, and several… (LA-12)]] (open)
- under it: [[LA-13 Events several core owners answer|Events several core owners answer (LA-13)]] (open)
- under it: [[LA-15 The woods' signs|The woods' signs (LA-15)]] (open)
- under it: [[LA-16 The woods' table|The woods' table (LA-16)]] (open)
- under it: [[LA-17 The set things' owner into the wild, with the laid gear and the take…|The set things' owner into the wild, with the laid gear and the take… (LA-17)]] (open)
- under it: [[LA-18 Farming is marked required in its manifest only because the core…|Farming is marked required in its manifest only because the core… (LA-18)]] (closed)
- under it: [[QA-70 Where the dead's owner goes|Where the dead's owner goes (QA-70)]] (open)
- under it: [[QA-75 Whether the hook points built today for life and farming|Whether the hook points built today for life and farming (QA-75)]] (closed)
- under it: [[QA-76 How a feature answers the rest of the engine|How a feature answers the rest of the engine (QA-76)]] (open)
- under it: [[QA-77 Where the engine's start checks come from|Where the engine's start checks come from (QA-77)]] (open)
- under it: [[QA-78 Where the generator's society builder and the land format live after…|Where the generator's society builder and the land format live after… (QA-78)]] (open)
- under it: [[QA-79 Grazed stubble once a night per field, not once per herd|Grazed stubble once a night per field, not once per herd (QA-79)]] (open)
- under it: [[QA-80 The wild's willow never sees grazing|The wild's willow never sees grazing (QA-80)]] (withdrawn)
- under it: [[QA-81 Herding's tests stay in tests while its code is carved into its…|Herding's tests stay in tests/ while its code is carved into its… (QA-81)]] (open)
- under it: [[QA-82 A party seen far off shows a pack ox only while the ox lives|A party seen far off shows a pack ox only while the ox lives (QA-82)]] (open)
- under it: [[QA-83 The woods ask herding which parcels are grazed|The woods ask herding which parcels are grazed (QA-83)]] (open)
- under it: [[QA-84 The wild's layer.py split into named modules|The wild's layer.py split into named modules (QA-84)]] (open)
- under it: [[QA-85 The wild's renewal still finds grazed parcels from herd records, not…|The wild's renewal still finds grazed parcels from herd records, not… (QA-85)]] (open)
- under it: [[QA-86 Every parcel has a farming record, whatever its cover and whether…|Every parcel has a farming record, whatever its cover and whether… (QA-86)]] (open)
- under it: [[QA-87 A feature's own records declared in the world's shape|A feature's own records declared in the world's shape (QA-87)]] (open)
- under it: [[QA-88 Beasts grazing a field eat down a dead crop standing|Beasts grazing a field eat down a dead crop standing (QA-88)]] (open)
- under it: [[WA-22 Locality queue item 5, a parallel lane|Locality queue item 5, a parallel lane (WA-22)]] (done)
- under it: [[WA-23 Locality queue item 6, a parallel lane|Locality queue item 6, a parallel lane (WA-23)]] (done)
- under it: [[WA-24 Locality queue item 4, a parallel lane|Locality queue item 4, a parallel lane (WA-24)]] (queued)


## Mentioned by
- [[QA-70 Where the dead's owner goes|Where the dead's owner goes (QA-70)]]
- [[QA-75 Whether the hook points built today for life and farming|Whether the hook points built today for life and farming (QA-75)]]
- [[QA-76 How a feature answers the rest of the engine|How a feature answers the rest of the engine (QA-76)]]
- [[QA-77 Where the engine's start checks come from|Where the engine's start checks come from (QA-77)]]
- [[QA-78 Where the generator's society builder and the land format live after…|Where the generator's society builder and the land format live after… (QA-78)]]
- [[QA-79 Grazed stubble once a night per field, not once per herd|Grazed stubble once a night per field, not once per herd (QA-79)]]
- [[QA-80 The wild's willow never sees grazing|The wild's willow never sees grazing (QA-80)]]
- [[QA-81 Herding's tests stay in tests while its code is carved into its…|Herding's tests stay in tests/ while its code is carved into its… (QA-81)]]
- [[QA-82 A party seen far off shows a pack ox only while the ox lives|A party seen far off shows a pack ox only while the ox lives (QA-82)]]
- [[QA-83 The woods ask herding which parcels are grazed|The woods ask herding which parcels are grazed (QA-83)]]
- [[QA-84 The wild's layer.py split into named modules|The wild's layer.py split into named modules (QA-84)]]
- [[QA-85 The wild's renewal still finds grazed parcels from herd records, not…|The wild's renewal still finds grazed parcels from herd records, not… (QA-85)]]
- [[QA-86 Every parcel has a farming record, whatever its cover and whether…|Every parcel has a farming record, whatever its cover and whether… (QA-86)]]
- [[QA-87 A feature's own records declared in the world's shape|A feature's own records declared in the world's shape (QA-87)]]
- [[QA-88 Beasts grazing a field eat down a dead crop standing|Beasts grazing a field eat down a dead crop standing (QA-88)]]
- [[WA-12 Overnight run of 9 to 10 Dec on the restructure|Overnight run of 9 to 10 Dec on the restructure (WA-12)]]
- [[WA-22 Locality queue item 5, a parallel lane|Locality queue item 5, a parallel lane (WA-22)]]
- [[WA-23 Locality queue item 6, a parallel lane|Locality queue item 6, a parallel lane (WA-23)]]
- [[WA-24 Locality queue item 4, a parallel lane|Locality queue item 4, a parallel lane (WA-24)]]
- [[LA-6 Death and birth|Death and birth (LA-6)]]
- [[LA-8 Seven of the buildings' owner's operations set one field whose shape…|Seven of the buildings' owner's operations set one field whose shape… (LA-8)]]
- [[LA-9 Tests set a building's fields straight into the store|Tests set a building's fields straight into the store (LA-9)]]
- [[LA-10 Plots changing hands|Plots changing hands (LA-10)]]
- [[LA-11 A building raised in play|A building raised in play (LA-11)]]
- [[LA-12 The fence is one feature spread over three modules, and several…|The fence is one feature spread over three modules, and several… (LA-12)]]
- [[LA-13 Events several core owners answer|Events several core owners answer (LA-13)]]
- [[LA-15 The woods' signs|The woods' signs (LA-15)]]
- [[LA-16 The woods' table|The woods' table (LA-16)]]
- [[LA-17 The set things' owner into the wild, with the laid gear and the take…|The set things' owner into the wild, with the laid gear and the take… (LA-17)]]
- [[LA-18 Farming is marked required in its manifest only because the core…|Farming is marked required in its manifest only because the core… (LA-18)]]
- [[The world record's shape and its version|The world record's shape and its version]]
