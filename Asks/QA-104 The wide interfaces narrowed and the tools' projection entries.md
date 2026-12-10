---
id: QA-104
kind: ask
state: open
updated: "2026-12-10"
---

# The wide interfaces narrowed and the tools' projection entries (QA-104)

*open · arch*

## The question
**The wide interfaces narrowed and the tools' projection entries ([[DA-25 The second locality queue amends DA-24|DA-25]] items 3 and 4): the defaults taken**: default taken (10 Dec, 09:30 to 12:15 UTC; every step identical on the four hash worlds, and the capacity tool's report.json and summary.md byte-identical on combe, world0b, runs_models, w4 and eelmouth after each item 4 step).
1. Stores (3d): founders.py's import of stores' internals repointed to stores' interface, an import-path rewrite only ([[OA-14 Correct the build plan's seed steps|OA-14]]); stores names 25 -> 23, past interface 1 -> 0.
2. Herding (3c): the wild's groups ask herding where a herd is out (out_at), what a beast herd offers as prey (prey) and whether it is watched (watched), instead of reading s['herds']: herding reads 15 -> 10, names 43 -> 47. Left reading the herds' record, with why: herd sickness (5 reads; herding's own rule reached from the body, a move rather than a narrowing), the wild's renewal (1: the parcel's grazed mark; asking herding adds an importer and a wild import, and the mark's timing is unchecked), the capacity model
2. and landgen (2).
3. Life (3b): who is a minor (people's owner, minor), grown on and failing (life), the stage by birth day: life core 10 -> 9, names 20 -> 23; days_old leaves life's interface (only peoplegen and landgen use it, through people).
4. Farming (3a): claiming plots and a clearing becoming a field moved from verbs into farm.py (claim_plots, field_from_clearing), a thing's holders to Here (holders_people); eight names left the interface (became_field, crop_now, main_rec, possessive, rate, the_crop, the_part, view).
5. R5: names no engine code uses left life's (grows_in, in_gap, on), herding's (at, by_tag, counted_at, find, led, tag_of) and stores' (weight_of) interfaces; names only tests use wait for item 5.
6. Item 4 read as one projection entry per feature, a list the tools ask, not one function: farming's is projection.py (the rotation tool moved there: best_year, crop_work, tool_mult, ripening, first_sowing, and base, ground_mult, frost_kills, which only the capacity model asks); the woods' is year_take (forests.py: a stand's year at the best steady take); shed_a_night, trees_step, young_step, crop_base and weed_gain leave the interfaces. Alternative: one function per feature taking a level and returning the year.
7. Questions the engine asks too (farming's standing, life's ration_factor, building's repair_need, the weather's cold) stay where they are; the tools ask them as the engine does.
8. Raised with cause: farming outside 7 -> 8 (costs and graph import farming's interface where they imported the tool), weather features 22 -> 23 (the projection reads the weather from inside farming), tests' private uses of farming 1 -> 2 (the capacity test's _sowing; item 5), imports inside functions 253 -> 254 and woods imports out of its folder 7 -> 8 (year_take asks renewal inside the function: a top import cycles through the packages).
9. The capacity graph's ELSEWHERE strings still name rotation.py, kept so the outputs stay byte-identical; a later labelled change can rename them.


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]


## Mentioned by
- [[QA-105 Tests behind the interfaces and each feature's ceilings in its folder|Tests behind the interfaces and each feature's ceilings in its folder (QA-105)]]
