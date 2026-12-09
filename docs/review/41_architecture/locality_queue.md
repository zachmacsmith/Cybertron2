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

State on 9 Dec, evening (claude/arch-overhaul; the per-feature measure is tools/arch_measure.feature_use, the ratchet
tests/test_arch_ownership.py FEATURES).

| measure | before (ef8ccf157) | now (5af24d864) |
|---|---|---|
| core modules importing herding | 9 (7 by the baseline script) | 11 (knowledge and layout ask its queries) |
| other features importing herding | 2 (farming, the wild) | 2 (the same: item 2's pair, the wild's layer) |
| outside the engine | 0 | 0 |
| names used from outside | 38 | 48 (the queries, register_fuse, the act rows, not_ready, unready, remember, leading) |
| modules imported past its interface | 0 (no interface) | 0: everything outside imports `herding.api` only |
| outside direct reads of `s["herds"]` | 80 | 21 |

What moved into engine/features/herding/ (each move only, behaviour check identical):
- `api.py`: the one interface; the records at the top, behaviour loaded on first use.
- `husbandry.py`: the acts on a herd (herd, milk, slaughter), driving, herd capacity, the herds' feeding, the herd readiness checks
  (from farming's farm.py and knowledge.py).
- `signs.py`: the herd, fence and slaughter sign rows and contexts, and the driven signs (from engine/signs.py).
- `road.py`: herds met on the road, groups breaking off a driven herd, their fuse kinds and calls (from roads.py).
- `rows.py`: the drive act's verb row and act shape (from verbs.py).
- `state.py`: named queries answering ids, names and places (QA-76), finding a herd by a word (from Here.herd).
- `herds.py`: remembering one's beasts (from perceive.py), the beasts one leads (from Here.led).

The 21 reads left: the wild's layer 10, renewal 1 and signs 1 (after the wild's split, lane 2); farming's plough team (2) and
grazing (1), the woods' grazing (1), the night's stray into a crop in day.py (1): item 2's pair; capacity (2) and landgen (2),
the tools.

Found and fixed on the way: the husbandry move left farm.ready calling `herd_capacity` (NameError when every herd on a field
was watched today, untested); the sign move made the run record import the wild's signs when the wild is off (the unplug
test); the road move registered the herd fuse kinds only on the first night on a road (now when the day loads).

Left for item 1: typed fields (rule C, in hand: FIELDS in state.py, checked at load); the demonstration change (rule E.4);
herding's tests stay in tests/ for now (they share modules with farming and roads).

## Item 2: farming and herding uncoupled through the parcel (in hand)

The smallest form (DA-24): a physical quantity at the parcel, written by one feature through a named operation of the parcels'
owner, with a unit, read by the other without importing it.

| quantity | unit | written by | read by | was |
|---|---|---|---|---|
| dung where beasts stand (`res["dung"]`) | dung | herding's feed, `PA.dunged` | the gathering technique draws it like any stock; manuring spends the gathered dung | already a parcel stock: nothing to change |
| head that grazed it tonight (`par["grazed"] = {day, head}`) | head | herding's feed, `PA.grazed` | farming's `grazed_stubble`, after the herds feed | herding wrote farming's soil itself (`soil_now`), once per herd |
| fences (`fence_need`, `fence_word`) | parcel's fence | the parcels' owner (moved from farm.py) | both | herding imported farming for them |

Behaviour change stated first (QA-79): the stubble gain is once a night per grazed field, not once per herd. Measured: w0b and
runs differ only by the new field; in w4 each village field has two herds, so its soil after 4 days is 1.0124 and 1.0238 where it
was 1.0238 and 1.0439.

Left as imports, and why (they do not fit a quantity at the parcel):
- trampling and the stray's reach (herds.py): herding reaps a crop and marks it trampled; the crop is farming's record, and the
  amount eaten depends on what stands. A quantity would need farming to answer "what stands" before herding writes, a two-way
  exchange inside one night step.
- the trampled sign (herding/signs.py): reads farming's crop for its kind and what was trampled.
- the plough team (farm.py): farming asks which oxen it may use (`own_or_free`, `ROLE_WORD`) and reads herd records.
- the readiness dispatch: farming's `ready` hands herd acts to herding's `not_ready`.
