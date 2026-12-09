# The locality queue: end of day, 9 Dec 2026 (arch, WA-21)

Zach's goal (DA-24): "An agent changing one feature should need to read that feature's folder and a few small interfaces, and
nothing else." Detail, commit by commit: `locality_queue.md` in this folder. Measures: `tools/arch_measure.feature_use`; the
ceilings: `tests/test_arch_ownership.py`. Branch: claude/arch-overhaul.

## Per feature, before and after

"Names" is how many distinct names code outside the folder uses from it. "Past interface" is how many outside modules import any
of its modules other than the interface. "Reads" is how many places outside the folder read its records directly.

| feature | names | past interface | reads | rule E |
|---|---|---|---|---|
| herding (item 1) | 40 -> 37 (peak 48) | (no interface) -> 0 | 80 -> 16 | 1, 3, 4 met; 2 not: 16 reads left (LA-19) |
| farming (items 2, 3) | 56 -> 41 | 23 -> 0 | (not countable) -> 0 | all four met; the surface is still wide |
| building (item 4, lane) | 68 -> BUILDING_NAMES | 16 -> BUILDING_PAST | 347 -> BUILDING_READS | BUILDING_E |
| the wild (item 5, lane) | 27 -> 21 | -> 0 | 0 | layer.py 3,477 lines -> 311, split by named modules (QA-84) |
| woods (after the queue) | 5 -> 4 | 2 -> 0 | none of its own | all four met (QA-89) |
| life (after the queue) | 24 -> 23 | 14 -> 0 | not countable | rule A only |

Whole engine, from the queue's start (178affd91): largest import cycle 38 -> 42 (each new interface joins it); imports inside
functions 392 -> 306; the wild's imports out of its folder 141 -> 107.
Item 6 (the engine's imports of its tools) is done.

## Herding against the bar you set

You said herding's name count is the one to hold the carve to: "if that stays near 46 when the carve is declared done, the carve
has not achieved what it was for."
- It is 37: below 46, but not far below the 40 it started at.
- The names came down from a peak of 48 only by merging queries that answered one question. They were not pushed below 37, because
  what is left is real use: Here's herd forwarders 9, the verbs 6, farming 5, and the rest.
- What the carve did achieve is the reads: 80 places read herd records directly, now 16.
- Of those 16, 12 are the wild's herd sickness and predators, and 4 are tools. The sickness is herding's own behaviour in the
  wild's folder (LA-19).
- So by your bar herding's carve has made the boundary real but not narrow. The same holds for farming: its names fell 56 -> 41,
  and 8 of those 41 are farming's own formulas, which capacity's planning model computes with.

## What was harder than expected

- **Farming's state move.** The engine read the crop fields in more shapes than it seemed: the parcel, a Here, a view, a saved
  state. It took two landings: first one accessor with identical hashes, then the flip.
  - The flip was checked with a tripwire on every parcel and by folding the new state back to the old shape: 128 of 128
    checkpoints matched, and the change journal and events were byte-identical.
  - The whole suite with the tripwire failed 39 tests, all through five test sites writing crops onto parcels, and no engine path. Without the tripwire those
    tests had failed quietly, as the raiders' and the range digest's did.
- **The measures needed fixing as the work went:**
  - Farming's record kind was invisible until it existed.
  - Its primitives counted as parcels writes.
  - A view's `table(key)` hid a read until the measure learned to see it.
  - Rule E.2 holds by the measure but not fully in substance: `standing()` and `sign_view` hand live crop records to 13 outside
    modules.
- **CI failures I caused:** two red runs, both found by CI and not by my local runs: a test that read sign text only from signs.py,
  and the `._w` ratchet. Both fixed the same hour.
- **Pushes rewrite commit hashes** on this branch. Notes written before a push cited eight hashes that don't exist; they are
  corrected.

## Defaults taken (asks, each "default taken")

- QA-76: a feature answers with named queries returning ids, names and places, not its records.
- QA-79: grazed stubble is once a night per field; herding records the head that grazed on the parcel.
- QA-80: the wild's willow never saw grazing (it asked for a herd field that does not exist).
- QA-81: herding's tests stay in tests/ for now.
- QA-82: a party seen far off shows a pack ox only while the ox lives.
- QA-83: the woods ask herding which parcels are grazed.
- QA-84: the wild's layer.py is split into named modules.
- QA-85: the wild's renewal still finds grazed parcels from herd records.
- QA-86: every parcel has a farming record, whatever its cover and whether farming is on.
- QA-87: schema.NESTED declares a feature's records in the world's shape (37.4's file: posted on the board).
- QA-88: beasts grazing a field eat down a dead crop standing (farming's rule E.4).
- QA-89: dead wood rots slower in winter (the woods' rule E.4).
- LANE4_DEFAULTS

## What is left

- **Herding:** 16 reads (LA-19). The herds' sickness should move into herding, the predators should go through herding's queries,
  and the tools' head counts should use one aggregate query.
- **Farming's surface:**
  - The verbs use 12 of its names (its acts and their words). A narrower boundary wants farming's acts in farming, as building's
    lane does for its acts.
  - The live crop records handed out by `standing()` and `sign_view` should become copies or named queries.
- **Life:** its state is on the people records, so rule E.2 waits on the body and needs interfaces; E.4 was not tried.
- **Building:** BUILDING_LEFT
- **After the queue, not started:** interfaces on society, minds, the day and the body.
- **Section 3, not started:**
  - Tests rewritten onto the interfaces: herding's and farming's tests still import their modules.
  - Underscore uses removed.
  - Inner imports hoisted: life's were, 316 -> 306.
  - Ratchets lowered.
- **World schema numbering:** this branch is at 18. The spec lists 18 as the grazing field and 19 as farming's record, pending
  WV-8's 17 reaching main.
- **The hourly scheduled task** for the old WA-11 run still points at it, and it needs your word to stop or move.
