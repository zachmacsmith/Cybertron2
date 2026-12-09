# The locality queue (DA-24; thread WA-21): notes

Zach's redirect of 9 Dec: carve features by rules A to E so an agent changing one feature reads its folder and a few small
interfaces. Before and after numbers for each item go here; the end-of-day report is at the end.

## Baseline (9 Dec, commit 178affd91, before item 1)

Counted with a syntax-tree script (imports of a feature's folder and the names used from it, by importing module; a feature's own
modules are not outside). The review's numbers in brackets.

| feature | core modules importing it | other features importing it | outside the engine | names used from outside | used by one module only |
|---|---|---|---|---|---|
| herding | 7 (7) | 2 (farming's farm, the wild's layer) | 0 | 40 (38) | 34 |
| farming | 16 (17) | 2 (herding's herds, the wild's layer) | 6 (capacity, landgen) | 56 (55) | 38 |
| building | 10 (10) | 3 | 3 | 70 (68) | 46 (46) |
| wild | 1 (founders) | 0 | 3 (landgen, specs) | 27 | 24 |
| woods | 0 | 0 | 2 | 5 | 4 |
| life | 11 | 1 | 2 | 24 | 15 |

Heaviest users: herding's names from farming's farm 22, roads 10, world 6; farming's from signs 17, verbs 13, herding's herds 12,
world 10; building's from verbs 40, night 17, world 14, prompt 9.

Reads of `s["herds"]` outside the herds' state owner: 109, of which 29 are herding's own herds.py; 80 from outside the folder
(farming's farm 18, perceive 11, signs 11, the wild's layer 10, roads 9, here 6, verbs 3, and 12 more of one to two).

Herd husbandry that lives in farming's farm.py: `drive`, `_slaughter`, `_herd_on` (work on a herd), `_herds` (the herds' night:
grazing, fodder, breeding, dung), `herd_capacity`; and the two-sided plough team (`usable_herds`, `beasts_note`,
`team_shortfall`), trampling, grazing and dung, which are item 2's.

## Item 1: herding

(in progress)
