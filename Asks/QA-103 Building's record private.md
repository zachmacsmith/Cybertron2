---
id: QA-103
kind: ask
state: open
updated: "2026-12-10"
---

# Building's record private (QA-103)

*open · arch*

## The question
default taken (building lane, merged b4de37e21; full suite 1025 passed, 16 skipped; four worlds identical). Not met: outside reads 282 -> 149 (target under 30), names 52 -> 59 (target under 35; each read turned into a named query adds a name, so the two goals pull apart: meeting both needs fewer, broader queries, a design choice), structure types still tested by name in settle.py (left: moving it made settle two-way, since roads imports settle.duel), iface.py, acting.py STRUCTURE_WORDS, fuse.py, rows/conflict.py, life (camp), processing (wattle fallback), founders (frozen); a new structure type would still touch data.py's ROOMS, SPACE order, breaks and wear tables, processing's smokehouse fire, conflict rows and acting. Defaults
1. named queries added in building's state, buildings, fitting_wear, night and signs (exists, ids, structure_of, lit, level, kept, name_of, store_of, node_of, parcel_of, fitted, built, room, space_of, space_cap, raid_context and others); kept reads facets only and refuses core fields.
2. Package hooks take building ids (monuments upgrade, sound, broke_signs, building.line, fitting_rate).
3. The night's 'camps fall' and 'breaks' parts became one part, 'buildings' (26 -> 25 parts; behaviour identical).
4. needs.py's food context has inside and camp flags, not the structure.
5. GAPS moved from the wild into building; the fire's fuel and its going out moved from night into the weather (weather names 24 -> 26); a store's weights into stores.
6. founders.py (frozen, [[OA-14 Correct the build plan's seed steps|OA-14]]) changed in its building import and SR._cap -> BL.space_cap.
7. R3 not met in building's folder: acts imports knowledge and processing, buildings imports stores and processing, signs imports processing. R5 not met: FIELDS, SPEC, boiled, fittings_worked, is_worn, wear_by_use, wear_factor, wear_on, worn_words unused by engine code. Commit f9a410e5f's message names an iface.py change carried by cf6130f0c. To decide: whether the item's two targets should be read as fewer, broader queries; whether
3. and
6. stand.


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]
