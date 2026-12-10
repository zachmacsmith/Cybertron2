---
id: QA-105
kind: ask
state: open
updated: "2026-12-10"
---

# Tests behind the interfaces and each feature's ceilings in its folder (QA-105)

*open · arch*

## The question
**Tests behind the interfaces and each feature's ceilings in its folder ([[DA-25 The second locality queue amends DA-24|DA-25]] items 5 and 6): the defaults taken**: default taken (10 Dec, 12:15 to 13:10 UTC; behaviour check identical on the four hash worlds at each engine step; collected tests 1055 -> 1059, the four added being two that every test file is in a shard, one that every feature has its ceilings file, and one from splitting a test in two).
1. A feature's own tests live in engine/features/<name>/tests/ (5a's wording); the CI shards, pyproject's testpaths and the root conftest reach them, and a new test holds that every test file is in exactly one shard. c2viz's own test and a session note's model stay outside the suite, as before (named in the test).
2. The measures, the import-first test and the ratchets do not count a feature's tests as engine code; private_uses('tests') counts tests/ and every feature's tests folder, so a feature's test using another feature's underscore names still counts.
3. Tests were moved by function with the helpers they need, not by file, where a file held tests of several features. A function reaching two features went to its subject's folder and its other reach is left, listed: package_b's edge with no landmarks (herding), package_c's herd taken along and pack ox (roads), plot_shares' trampling (herding), stage2's gear with the wild's sets (wild), stage3's sort into bins (building) and its vermin (wild), and life's package_d tests patching the weather's environment module (a patch must reach the real module). stage1_basis' five signs, a reading of three features' sources, stays in tests/.
4. use_by_physics' fences test, which read herding's _fences and farming's _fence, was split in two along that line; each half asserts what the whole did.
5. R5: 26 names only tests used left the interfaces of farming, herding, life, the roads, waters and building; the features' own code that read them through its own interface (the roads' seeding; building's acts, seeding and words) asks its own modules. Kept: names a tool outside the engine reads (c2viz: the roads' challenge, building's building_context), and reads by id that tests in other features' folders observe through (farming's field and records, the bots' setting, building's BUILDING, floor, levels_on, room_for, wear). Alternative: every such test asks a core query instead.
6. Item 6: each feature's ceilings in engine/features/<name>/ceilings.toml ([reached], [private], the record kinds it owns in [records], the wild's and woods' [structure]), with its history comments; the core's numbers stay in tests/test_arch_ownership.py.
7. The wild's tests are on a lane (claude/arch-wild-tests), since they are half of item 5's reaches and share helper modules.
8. The commit moving 88 functions (33ff68fc0) says 81 in its message; the number is 88.
9. R5's second pass (13:30 UTC): 55 names no engine code, tool or c2viz reads left ten features' interfaces (18af2426f; its message says 57, the number is 55), among them building's BUILDING and room_for, which
5. had kept: the tests that needed them moved into building's folder. Seven more tests left tests/ for their features' folders. Still kept until the wild's lane merges, because its files ask them: the bots' Day and setting, farming's field and records, building's wear.
10. A test of one feature that seeds or patches another feature's records (herding's road drift and trampled field, woods' herd moved onto a copse, processing's bot day, gear's river fixtures, life's patched weather, roads' patched life and herds) imports that feature's module directly, against 5b's letter: a seed or a patch has no interface to go through without adding names R5 removes. These are counted by a new ratchet, tests reaching a feature's modules past its interface: 83 (the wild's 66, which its lane works on; 17 others). Alternatives: put seeding names back on the interfaces (contradicts R5), or seed through the engine's own acts (a drive, a sowing), which is slower and tests more than the subject.
11. Item 1 (building's record private), 14:30 UTC: outside reads 149 -> 92 with no name added, by asking existing queries by id where a module already imports building's interface, and in four feature modules that now do (features importing building 15 -> 19). Stopped where a further cut adds a name or makes a core file import a feature: about 60 of the 92 are core files that import no feature (here, things, view, day, state, evening, fuse, settle, ...), and here.py asking building would make it two-way (item 2). Under 30 waits on whether where a building stands and its name are a core fact (a thing at a place) or building's record. Alternative: add the queries and let the core import building.
12. Item 4: building has one projection entry (year_upkeep: breaks over a run of nights from the night's own break_chance, and the repair one takes), since the capacity model's upkeep rebuilt the night's break formula; this replaces
7. of [[QA-104 The wide interfaces narrowed and the tools' projection entries|QA-104]] for building. Capacity outputs and the behaviour check identical. The wild's tests lane (claude/arch-wild-tests) merged: underscore uses from outside 0 for every feature; tests reaching a feature's modules 83 -> 31.
13. 15:00 UTC: item 4 for processing and the wild: each has one projection entry (smoking, for the fuel budget; first_run, for the gates), and the seven names only those tools used left the interfaces. The tools still ask, as the engine asks them, building's id queries, life's ration_factor, lifespan and elder_from, the weather's cold, waters' lead and gear's sound_held, and the gates set a probe house's fittings with building's fitted_as: these are kept as shared questions, extending
7. of [[QA-104 The wide interfaces narrowed and the tools' projection entries|QA-104]], not made projection entries. Alternative: a projection entry per tool question, which would duplicate the engine's own queries. 5b's seven reaches through the wild's river-world helpers stay: the helpers seed the wild's runs, so moving them to a shared file would hide the reach, not remove it.
14. 15:40 UTC: building's names (item 1's second target, under 35) stay at 59. Of the 60 names code outside its folder reads, 44 have one caller module; 12 of those are verbs.py dispatching building's acts (build, build_cost, door, erase, write, write_units, full_note, mend_fitting, work_at, wore, worked, y_repair), and the rest are one question each (a fire's night, shelter, a room's cost, a mill's level). Cutting below 35 takes one of: building's acts wired to verbs through its package manifest, as the wild's are, which moves the names into strings the measure does not count and leaves the interface as wide (rejected: it games the measure); or one act entry taking the verb's name (R2's one question, one call, read the other way, and a new dispatch, R4). Default taken: no cut; the names are counted and held by the ceiling. Also today: tier_words, level_word and stall_share take ids (R1), and herding has a projection entry (beasts) for the economy check and the capacity levels, outputs byte-identical.


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]


## Mentioned by
- [[WA-21 The locality queue|The locality queue (WA-21)]]
