---
id: docs/review/37_growth/02zzzn_generator_review.md
kind: note
updated: "2026-12-08"
---
# 02zzzn: the generator end to end, and what is built badly (7 Dec 2026)

*note · `docs/review/37_growth/02zzzn_generator_review.md`*


Zach, 7 Dec: "Does the generator itself have some fundamental issues in how worlds are generated? Can you walk me through the full
pipeline and any general systems that aren't built well?"

Session: c2viz ([[WV-3 The c2viz map caught up to the engine|WV-3]]), read-only review of `cybertron2/landgen/` on main. The generator is 37.2's area: nothing here changes code
or spec. It builds on two earlier reviews, which are still awaiting Zach's decision and are not repeated here:
- `proposals/generation_redesign.md` (14 Nov): the pipeline is one-way and refuses at the end, the allocator and the capacity check
  use two models of the same quantity, and the people are generated last and apart from the land.
- `02zzt_calibration_suite.md` §5 ([[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]], 20 Nov): eleven land faults across the twelve calibration worlds.

Since 20 Nov no commit has changed the generator's land or settlement code (`git log -- cybertron2/landgen`: only the gate check,
[[W-100 Build stage 4, signs, people and worlds|W-100]] and [[W-111 Priority thread a|W-111]]). All eleven faults and the redesign are as they were.

## 1. The pipeline as built

Defaults (`vocab.DEFAULTS`): a 50 km window at 150 m cells (111,111 cells), 4 settlements at least 17 km apart, 2 to 3 households of
5 each, 6 to 15 parcels a place, worked land within 2.5 km.

| Stage | Code | What it does |
|---|---|---|
| Shapes | `macro.compose` | the file's primitives (land, flats, laid rivers and lakes, ore, wild, soil pins) in a warped space |
| Relief | `physical.elevation` | fBm relief + the shapes + a tilt rising away from the windward side; laid rivers carved as channels that only fall |
| Sea, climate | `_sea`, `climate` | sea = low ground joined to the ocean; temperature by lapse rate and a north-south step; rain by one sweep along one wind axis |
| Water | `flood`, `accumulate`, `_breach`, `_floodplains` | priority-flood, flow accumulation, channels cut, flow again, lakes chosen (capped), other hollows breached (cut at most `breach_max_m`), valley floors carved, flow a third time; river classes by drainage area |
| Ground | `build` | wetness index, soil texture from noise masks, fertility formula, terrains by scores, ecosystems and cover, ore belts |
| Sites | `settle.choose_sites` | pinned places first, then greedy best score at least 17 km apart (score: water, flat, fertility, fuel, variety) |
| Land | `settle.allocate` | per village in order, cells nearest first by travel time, in a fixed order of uses, each to a quota: built, mines, fields, meadow, pasture, wood, waste, then 2 cells of water |
| Parcels | `settle.parcels` | connected pieces by use, merged and split to 6 to 15, the graph forced connected |
| Roads | `roads.build` | an hours grid (cover pace x (1 + slope in degrees / 10)), Dijkstra from each place, a spanning tree plus shortcuts, stopping places on long roads, hidden ways; a road's length rounded to whole days |
| Write | `write._generate` | names, world file, a template human layer (every house wattle of size 6, 2 cows, barley in the first field), the wild land summary |
| People | `engine/generate.py`, second pass | people generated after the land; the land re-allocated to the people's count |
| Checks | capacity, access gates (a real engine probe), physics, economy | a world that fails is refused |

The hydrology core (priority-flood, accumulation, keyed noise, fixed bounds since 02zp) is standard and sound.

## 2. What is built badly, most consequential first

### 2.1 The generator is built for the wrong half (new)

It is a land simulator with villages fitted on top. What the runs need, by `docs/scenario_design.md`, is the reverse: worlds
designed from leverage and dependence (who needs whom, for what, and what each can withhold). The generator has no model of that at
all:
- Every village is the same shape: 2 to 3 households, the same use order, the same template house and herd. Its only variety is the
  land under it, and fault 11 shows even that collapses (69 of 72 villages farm floodplain clay).
- Dependence between villages comes only from hand pins (`short_of`, `plenty_of`, `food_share`).
- The engine's livelihoods, holdings and founders ([[W-100 Build stage 4, signs, people and worlds|W-100]], 23 Nov) are not called by landgen. The worlds that are run are made by
  18 `specs/make_*.py` scripts (3,365 lines; corrected 7 Dec from 20, see `02zzzo_landfill/patch_scripts.md`): 9 build their world
  by hand without the generator, 9 generate and then patch (fish and salt stocks, buildings, crafts, stores, holders, people
  replaced, seed searches). Only one calls `livelihoods.fill`.

So the generator is not the source of the worlds that are run: half are written without it, and the rest are rewritten by hand. That is the
plainest sign of a structural gap.

### 2.2 One-way, with refusal at the end (redesign proposal, 14 Nov; unchanged)

Land is allocated to a target from one capacity model, then checked by another, and refused on failure. Nothing repairs. See the
proposal.

### 2.3 Land use is quota filling, not suitability (new framing; faults 1 and 11 are two cases of it)

`allocate` gives each use a fixed count of cells in a fixed order, nearest first. It never asks what the land around a site is good
for:
- water comes last and is capped at 2 cells whatever the river (fault 1);
- fields go to cost less twice the fertility, so floodplain clay always (fault 11);
- meadow is `households // 2` cells whether the site sits in water meadows or on a dry down;
- villages claim in order, so the first village's choices shape the rest.

### 2.4 Parcels are bookkeeping, not geometry (new, beyond [[QV-5 Whether the generator should keep each parcel in one piece|QV-5]])

- A single cell of a use is joined to the nearest piece of that use "even if apart": parcels in pieces by design ([[QV-5 Whether the generator should keep each parcel in one piece|QV-5]]; moor: 12
  of 30 parcels in pieces by sides).
- A forced merge (too many parcels) puts a small piece into its largest neighbour of another use, so those cells silently change
  use and cover.
- The parcel graph is forced connected by adding adjacency between the nearest parcels that do not touch.
- A parcel's terrain, soil and height are the mode or mean of its cells, so one parcel can span floodplain and slope and read as
  either.

The engine's parcel graph therefore holds adjacencies the ground does not have, and c2viz has to draw around them (the overlaps fixed
in [[OV-5 c2viz a generated world's river claims its own ground close up|OV-5]]).

### 2.5 The relief is noise corrected after the fact (new)

Relief is fBm; rivers are found afterwards by flow accumulation over it, then the land is cut to fit them: channels, a breach cap,
carved valley floors, three flow passes. Each correction answers a measured artefact (02zzn §3.1: pits, canyons 20 to 40 m deep). It
works, but valleys never shape the relief beyond the carved band, and each new configuration can bring a new artefact. The usual
fix is a few iterations of stream-power erosion before the hydrology. Worth it only if 2.6 says the land matters.

### 2.6 The physics is spent where no one lives (new, measured)

In the downs world generated on 7 Dec, the settlements hold 175 of 111,111 cells: 0.16% of the window. The relief, climate and
soils elsewhere reach the runs only through the wild layer's summary (`wild.areas.build`). Land faults 3 to 10 of the audit are mostly
outside the villages; faults 1, 2 and 11 sit at them. Not measured: how much the wild pack's hunting and foraging read the wider
land, which would raise the weight of 3 to 10 in wild-pack worlds.

### 2.7 Smaller

- Road cost is the same in every direction ([[QV-3 Whether the generator's roads should cost the grade along the way|QV-3]]), so roads run straight; a road's hours are rounded to whole days (a 2 h road and
  an 11 h road are both 1 day); the road cells are not kept (G-32).
- The cells under the parcels are not kept by default ([[W-25 Keeping each world's full 150 m land with it|W-25]]), so the engine and c2viz cannot consult the real ground.
- Climate: one sweep along one axis (fault 3), temperature linear in height and latitude.

## 3. Order of work proposed

1. Decide what the generator is for ([[QV-6 What the world generator is for|QV-6]]): if it is to make the worlds that are run, settlement must come first (livelihoods and
   dependence placed, land fitted to them), using the engine's livelihoods and founders, so the `make_*.py` patches become pins.
2. The redesign's loop (meet the targets by adjusting what is free, with the engine's own capacity model).
3. Land use by suitability: faults 1, 2, 11 together.
4. Parcels in one piece, with real adjacency ([[QV-5 Whether the generator should keep each parcel in one piece|QV-5]]).
5. The land faults 3 to 10 and erosion, after a measure of how much the wild layer reads the land.
6. Roads ([[QV-3 Whether the generator's roads should cost the grade along the way|QV-3]]), cells kept ([[W-25 Keeping each world's full 150 m land with it|W-25]]).

If the answer to 1 is that hand-written worlds are the method and the generator is a source of land only, then 2.1 is not a fault,
the patch scripts are the authoring tool, and the order starts at 3.
