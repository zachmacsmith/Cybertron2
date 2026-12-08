---
id: docs/review/37_growth/02zzzq_pipeline/research/03_failures_opus.md
kind: note
updated: "2026-12-08"
---
# 03 (Opus): failures that trace, or may trace, to how a world is represented, stored, handed on or loaded

*note · `docs/review/37_growth/02zzzq_pipeline/research/03_failures_opus.md`*


For [[WV-6 The generator redesign|WV-6]] (the generator redesign). Research note, read-only, 8 Dec 2026, at `7d3a3606`-era main. Zach (8 Dec): "the various
different failings that seem to potentially have arisen from things about how the world itself is stored (e.g. I know in the past
the land wasn't being used for some runs) ... what about the lake failures? ... Are there things we have missed or overlooked?"

Sources: the records (`tools/records.py show/find`, read only), the survey (`../survey.md`) and the over-fitting audit
(`../../02zzzp_overfit/README.md`), session notes in `docs/review/37_growth/` and `docs/review/38_space_engine/`, proposals, and
`git log`. Claims re-checked for this note are marked **(checked)**; inferences are marked **(inferred)**. "Storage" below means
any of: what a world file holds, what goes with it (cells, report), how stages hand it on, and what the engine derives at load.

## 0. The answer in brief

1. **"The land wasn't used" is true in four distinct senses, all of one root.** The generator was built ([[D2-177 The generator's first stage writes today's world format plus the…|D2-177]], 1 Nov) to write
   *the engine's existing hand-written world format* plus a side file of cells. So the land reaches the engine only through
   summaries (nodes, parcels, areas); the 150 m cells were never loaded by the engine, were not kept by any run before 6 Dec, were
   taken out of git on 20 Nov, and c2viz drew invented plans over them until 6 Dec. Of the fields the summaries do carry, many are
   written and never read (rain, wetness, slope, exposure), and some keys the engine reads are never written (farming's `ground`,
   the lore's `river_class`, `lampreys`). [[D2-208 The world keeps the land it runs on|D2-208]] (10 Nov, "the world keeps the land it runs on") is still half built.
2. **The lake failures are mostly model faults, made worse by representation.** The lake's *size* (0 to 37 km² from one
   primitive, [[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] fault 9) is hydrology and a lake quota, not storage. But the lake world's mere could not be fished (38.74)
   because water in a ring is an *area* and fishing works only at a *parcel*; the lake's fish were stored per parcel by a script
   ([[D4-120 A lake's fish by its size|D4-120]]) and, after [[D2-229 One fish stock per water body|D2-229]], are still summed from parcels at load, so the body's stock never sees the lake's area; and the
   generator writes no fish at all ([[OV-6 Seed each water body's resident fish at a world's making in the wild…|OV-6]]). Those are representation faults: two spatial systems (parcels and areas), and a water
   body that is an index over parcels, not the owner of its stock.
3. **The world that runs is not the world that was generated or checked.** Generated output is patched by 9 scripts after its
   checks ran (S1); provenance is a YAML comment or a git log; a remake changes parcel ids and lake sizes, and tests pinned to
   them broke (15 at once on 17 Nov); old worlds silently change meaning when the engine changes ([[Q-100 Old water worlds|Q-100]]: no one can set traps),
   because the world *file* has no version and compatibility is a set of shims keyed on absent fields.
4. **Much of a world is derived at load by whatever code is current**: the wild layer's ten years of history, the shallows (by
   pack), methods known by land (`seed_by_land`, which undoes `livelihoods.fill`), and water bodies. The file is a recipe; the
   start of a run is decided by the code version that loads it.
5. **Several of the most-cited failures are not storage at all:** the capacity checks drift because one model is copied in code
   (five copies; three `hearth_heat` rules **(checked)**); the climate ignores the land because [[D2-220 The weather takes each place's climate from the generated land|D2-220]]'s engine half is unbuilt;
   the villagers did not fish because of the prompt (02zzy); the rain sweep, chalk, tree line and floodplain clay are generator
   physics ([[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] faults 2 to 8, 11).

## 1. The catalogue

"Storage?" says whether the cause lies in the representation, storage, hand-off or load (**yes**), partly (**part**), or
elsewhere (**no**). "Prevented?" says whether a different representation would have prevented it, not merely shown it.

| # | Case | When, ids | Cause (shown / suspected) | Storage? | Answered by | Prevented? |
|---|---|---|---|---|---|---|
| A1 | Cells never loaded by the engine, never kept by a run | 1 Nov ([[D2-177 The generator's first stage writes today's world format plus the…|D2-177]]) to now; [[D2-208 The world keeps the land it runs on|D2-208]], [[W-25 Keeping each world's full 150 m land with it|W-25]] | shown: the land was a side file to the old format | yes | 6 Dec: runs copy cells if found beside the world (`keep_land`) | yes |
| A2 | Committed worlds have no land | 20 Nov, 250481e1 | shown: cells (7 MB each) taken out of git | yes | none; remade on demand (`c2viz.land remake`) | yes |
| A3 | c2viz drew invented land | to 6 Dec; [[WV-3 The c2viz map caught up to the engine|WV-3]] | shown: no cells in runs | yes | cells drawn, parcels "fitted" | yes |
| A4 | Land fields written, never read; keys read, never written | 16 Nov (02zzl), 24 Nov ([[W-108 The waters calibrated across many generated environments|W-108]]) | shown: no declared schema of the world file | yes | listed; mostly open ([[Q-56 How the weather should follow each place's climate from the generated…|Q-56]]) | part (shown, not fixed) |
| A5 | Weather ignores the land | [[D2-220 The weather takes each place's climate from the generated land|D2-220]] (16 Nov), [[Q-56 How the weather should follow each place's climate from the generated…|Q-56]] | shown: engine reads one global rain | no (engine work) | decided, not built | no |
| A6 | Most worlds have no land at all | 161 of 178 world files | design choice (hand probes) | part | none | n/a |
| B1 | The mere could not be fished | 16 Nov, 38.74, [[W-50 The lake world's live run|W-50]] | shown: lake water in the ring is an area, fishing needs a parcel | yes | `on: lake` cuts a parcel from the mere (cf3e2fe2) | yes |
| B2 | A village gets at most 2 water cells | [[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] fault 1 | shown: allocator quota | no (model) | open | no |
| B3 | A laid lake comes out 0 to 37 km² | [[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] faults 9, 10; [[L-75 The generator's lakes and heat target|L-75]]; tarn §2.1 | shown: lakes a count-capped output of the flood | part (input language) | laid lake exempt from the cap (3a2c15b2); lakes as river meres | part |
| B4 | `on: lake` falls back to any pond | `settle.py:94-100` | shown: silent pin fallback | no (check) | none | no |
| B5 | Lake fish per parcel, then summed | [[D4-120 A lake's fish by its size|D4-120]] → [[D2-229 One fish stock per water body|D2-229]] (17 Nov) | shown: stock owned by parcels, body derived | yes | one record per body; K still parcels' sum | yes |
| B6 | Generated water holds no resident fish | [[OV-6 Seed each water body's resident fish at a world's making in the wild…|OV-6]], [[L-75 The generator's lakes and heat target|L-75]], [[W-108 The waters calibrated across many generated environments|W-108]] | shown: generator writes no `fish` | part | 4 scripts stock by hand | part |
| B7 | Fisher "refused in 18 of 18 worlds" | [[WV-4 The land generator redesigned, scoped|WV-4]], withdrawn 8 Dec | shown: packs left off | yes | withdrawn | yes |
| C1 | Parcels in pieces; forced adjacency | [[QV-5 Whether the generator should keep each parcel in one piece|QV-5]], [[OV-5 c2viz a generated world's river claims its own ground close up|OV-5]], 02zzzn §2.4 | shown: parcel stored as size + neighbours | part | c2viz hides pieces ([[OV-5 c2viz a generated world's river claims its own ground close up|OV-5]]) | part (shown) |
| C2 | Eelmouth's file and cells disagree | 6 Dec, [[WV-3 The c2viz map caught up to the engine|WV-3]] | shown: hand edits after generation | yes | parcels "fitted" when drawn | yes |
| D1 | Capacity: allocator and check disagree | 14 Nov; [[D4-103 The engine overhaul goes ahead, in phases|D4-103]], [[D4-112 The land's base fertility, multiplicative|D4-112]] | shown: model copied in code | no (code) | `warn_only` in 31 files | no |
| E1 | Old water worlds cannot set traps | 24 Nov, [[Q-100 Old water worlds|Q-100]] | shown: engine change, world unversioned | part | world files patched (07a58063); gate at run start | part |
| E2 | Renames and meaning changes absorbed by shims | `renamed`, `systems`, spec_unit, weir lists | shown: no input version | yes | shims | yes |
| E3 | Remakes broke tests pinned to ids and layouts | 16 to 20 Nov | shown: ids and sizes not stable over a remake | yes | tests find places by role | part |
| E4 | Same seed, different world | 16 Nov, 80e66b6b | shown: set order under PYTHONHASHSEED | part | ties broken by first occurrence | part |
| F1 | Checks run before the patches | S1, S7; nutrition worlds | shown: script order | yes (hand-off) | none | yes |
| F2 | A generated world cannot run | survey §0.1; 02zzzo §1 | shown: `livelihoods.fill` not in the pipeline | yes (hand-off) | one script calls it | yes |
| F3 | Provenance lost | `generated:` block; comments | shown | yes | git log; `remake` at a commit | yes |
| G1 | Start state computed at load by current code | `World.__init__`, `WL.seed` | shown: wild history, shallows, `seed_by_land` at build | yes | journal keeps the run's own start | part |
| H1 | People apart from the land | 14 Nov, generation_redesign §0 | shown: people step ignores the land | part (hand-off) | backward build merged (opt-in) | part |

## 2. The cases

### A. The land kept apart from the world

**A1. The cells were never part of the world the engine runs (the root of "the land wasn't used").**
- *What happened.* [[D2-177 The generator's first stage writes today's world format plus the…|D2-177]] (1 Nov): "The generator's first stage writes today's world format plus the mesh, with no engine
  change". So `landgen/write.py` summarises the land into nodes, parcels and a wild summary, and saves the cells beside the file as
  `<name>.cells.npz` (`write.py:718-731` **(checked)**). The engine never loads them (02zzl §1 table, last row). [[D2-208 The world keeps the land it runs on|D2-208]] (10 Nov,
  Zach: "WTF would we throw it away?") decided the land is part of the world, kept in every run and published. By 19 Nov nothing
  was built (`02zzp_audit/period_b.md:58`; `replies_2_audit.md:36`: 37.2's "should I write my generator part now" not done; [[W-25 Keeping each world's full 150 m land with it|W-25]]
  "waiting" on the how). The first step came on 6 Dec from c2viz (dc431f01): `run.keep_land` (`engine/run.py:862-884`
  **(checked)**) copies the cells into the run if a file of the right name sits beside the world file; otherwise it prints "land:
  not kept" and runs on. The engine still does not read them ("The engine itself does not read it yet", its docstring).
- *Consequences.* No run on the HF dataset before 6 Dec carries its land (c2viz_land_and_water.md, Open questions; 105 runs by
  16 Nov per [[W-46 Do agents in the runs form new partnerships, pair up when grown, or…|W-46]]). A run is reproducible only through its journal, never from its land; regenerating fails because the generator
  moves (land_kept.md, Alternatives; c2viz found Eelmouth regenerated at its own commit differs, case C2).
- *Gaps that remain in what is kept* **(checked)**: the cells file omits `recv` (drainage direction), `depth`, `near_river`, `ore`,
  `lake_ok` and the road cells (`write.py:490-494`; road cells go only to the in-memory picture); the `generated:` block records
  `by`, `seed`, `configuration` (null in every water world) and no generator commit, settings hash or cells hash (`write.py:431`),
  though land_kept.md §1 proposed both. `keep_land` looks for `<stem>.cells.npz` or `generated.cells`, which nothing writes; so a
  comparison arm written as its own file (`eelmouth_old.yaml`, `lake_goal.yaml`) would not keep land even with Eelmouth's cells
  present **(inferred from the code)**.
- *Storage?* Yes, entirely: a choice of format, made to avoid an engine change. *Prevented?* Yes, by a world that is one artefact
  (land and summaries together, hashed), not a file found by name.

**A2. Committed worlds lost their land.** b0780ba9 (20 Nov) committed three 7 MB cells files "by mistake"; 250481e1 removed them
and added `*.cells.npz` to `.gitignore` **(checked)**. Today `git ls-files '*.cells.npz'` lists none; one exists locally
(`specs/nutrition/eelmouth.cells.npz`, remade 6 Dec) **(checked)**. So [[D2-208 The world keeps the land it runs on|D2-208]]'s "the world keeps its land" and the repository's
storage policy point opposite ways; [[W-25 Keeping each world's full 150 m land with it|W-25]]'s open question is exactly where 7 MB a world should live. *Storage?* Yes. *Prevented?*
Yes: land stored compactly, content-addressed outside git, or reproducible from a pinned generator version.

**A3. c2viz drew land the state did not hold.** Until 6 Dec "the places drawn ... were invented shapes laid over the true site at
half scale" (c2viz_land_and_water.md, Why); Zach: "it seems like this isn't utilising the actual underlying land data?" This is
most likely the memory behind "the land wasn't being used for some runs" **(inferred)**. Cause: A1 and A2 (no cells in runs).
Answered by drawing a generated world's places on their cells, and fitting each parcel to the file's size where they differ.

**A4. What the file carries and what the engine reads do not match, in both directions.**
- Written, not read (02zzl §1, spot-checked by 37.2): node `rain_mm` and parcel `rain_factor` (the climate rains from one global
  parameter, `engine/climate.py:251` **(checked)**); `wet`, `slope`, `exposure`, `drain_rate`, `depth`, soil `texture` on parcels;
  `terrain` ("data for stage 2").
- Read, never written: farming's `ground` ([[D2-66 Field works in the first worlds, before weather exists|D2-66]]; `farm.ground_mult`, `farm.py:843-848` **(checked)**), while the generator writes
  a `ground` key only into the words a model describes from (`write.py:139-143` **(checked)**), so no generated field is ever
  wet ground; the fisher's lore reads `river_class` and `world["lampreys"]`, "which nothing writes"; the ford's pinch "reads a
  field the generator never writes" ([[W-108 The waters calibrated across many generated environments|W-108]] generality.md, Summary).
- *Cause.* The world file has no declared schema: the state has one (`engine/schema.py`, [[D4-100 The world record's shape is declared and versioned|D4-100]], `WORLD_SCHEMA` 15), the input
  has none, and nothing lists each key's writer and reader. *Storage?* Yes for the mismatch; the missing models are engine work.
  *Prevented?* Partly: a typed world schema with declared producers and consumers would have flagged every case at build; it would
  not write the engine's missing rules.

**A5. The weather does not follow the land.** [[D2-220 The weather takes each place's climate from the generated land|D2-220]] (16 Nov): "weather should DEFINITELY NOT be independent from the generator";
[[Q-56 How the weather should follow each place's climate from the generated…|Q-56]] asks the design and order. Not built: rain is global **(checked)**. The data is in the file. *Storage?* No; it is unbuilt
engine work, listed here because it is often described as "the land not used".

**A6. Most worlds have no land.** 17 of 178 committed world files are generated by landgen (and 9 more by `engine.generate`
people on a hand base, provenance only in a comment) **(checked)**. A hand world with the wild pack seeds "nothing lives yet"
(`engine/wild.py:90-92`) or areas from parcels. Hand probes are on purpose (02zzzp §5, "legitimate"); land_kept.md open question 3
(land drawn for hand worlds) is still open.

### B. Water and lakes

**B1. The lake world's mere could not be fished (38.74, 16 Nov).** Meresby had "about 12.9 km² of lake in its ring" and "no
parcel on it, and fishing works only at a parcel"; its only fish water was a two-cell pond named the Brook, fished out in ten
days. *Cause, shown:* two spatial systems. Worked land is parcels (engine); the ring and wild land are areas (wild layer), linked by
a bridge; a lake that is not cut into a village's parcels exists for the fowl and the food web but not for people's acts. The
allocator's quota (B2) then gave the village two cells of water. *Answered:* `on: lake` now cuts a parcel from a lake of at least
`lake_km2` (cf3e2fe2) and the lake world was remade (seed 9, a 3.2 km² mere); then remade again (seed 3) on floodplains with water
bodies (d69b5252), where the body is 38 km² (38.76). *Storage?* Yes: where water lives and which layer may act on it. [[Q-50 One grid or several|Q-50]] ("one
grid or several") was closed in triage as "in effect answered by [[D2-222 The environment's places|D2-222]]" (02zzr §1), but the act surface is still parcels only.
*Prevented?* Yes, if parcels and areas are groupings of one set of cells and water bodies are first-class objects people can act on
from any shore cell they reach.

**B2. A village's water is at most two cells** whatever the river ([[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] fault 1: 50 of 72 villages have 2, 19 none despite 0.6
to 10.8 km of stream in reach; `settle.py:328-336, 394-398` **(checked)**). Model (a quota in the allocator), not storage. It
feeds B5: a reach's stock is the sum of its parcels' K, so two cells on a 5 km river hold what two cells on a brook hold
(generality.md §1).

**B3. A laid lake comes out any size.** One primitive held 0, 0.9, 1.2, 1.4, 1.5, 31.5 and 37.2 km² by seed and placement; on a
fell's flank never ([[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] fault 9); upland worlds all reach the lake cap with 10 lakes of 1.3 to 17 km² (fault 10). [[L-75 The generator's lakes and heat target|L-75]] (13 Nov):
"a hollow pinned for a lake is rarely filled, so lake places are meres on a river for now" (`make_peoples.py:143-144`).
*Cause, shown:* the primitive digs a bowl and the flood finds its spill; lakes are chosen by count under a cap and the rest
breached. *Answered:* 3a2c15b2 keeps a laid lake outside the cap (G1 in the audit: "over-fit, high"); the calibration maker moves
the mere and replaces seeds. The prototype's tarn (02zzzo results §2.1) hit area 52 of 52 but raised 96% of its rim (a reservoir
on a bank), because it is cut into raw, pitted elevation before the breach; its tuning was done on its own 17 cases (audit §2.4).
*Storage?* Partly: the world file can state only an *input shape* (a bowl), not an *outcome* (a lake of this area at this level),
and nothing stores "this hollow is a lake" as a fact the later stages must keep. The size itself is hydrology. *Prevented?*
Partly: an outcome language would make the miss a named refusal; the hydrology still has to make it.

**B4. Pins fall back silently**: `on: lake` with no lake over `lake_km2` takes any lake cells (`settle.py:94-100` **(checked)**);
`fish: true` takes wet ground as water (`:394-396`); the "every pin met" check is hard-coded true (`write.py:617` **(checked)**),
against [[D2-180 The generator's checks in two kinds|D2-180]]. A check and model fault, not storage, except that the report does not record which pins fell back.

**B5. Fish stored on parcels, then summed.** [[D4-120 A lake's fish by its size|D4-120]] (17 Nov) put a lake's stock on "a village's largest water parcel on a lake",
sized by the lake within the village's land, in `make_water_worlds.water_stocks`. Two water parcels on one lake split the fish;
13faf6fe tried "one parcel of two cells" to hide it, reverted the same day (e70dcd0c, Zach) in favour of [[D2-229 One fish stock per water body|D2-229]]: one stock per
water body. As built (38.76) the body's K and S are its parcels' sums (`engine/waters.py:24-49` **(checked)**), so a 38 km² lake
held K 9,627 where [[D2-229 One fish stock per water body|D2-229]]'s rule gives about 285,000; the area is in the summary but unused. *Storage?* Yes: the body is an index
over parcels, and the stock's owner is whatever script wrote parcel state. *Prevented?* Yes, with water bodies as stored objects
that own their stocks, sized from their own geometry.

**B6. Generated water holds no resident fish ([[OV-6 Seed each water body's resident fish at a world's making in the wild…|OV-6]], [[L-75 The generator's lakes and heat target|L-75]]).** `landgen/write.py` writes no `fish`; four scripts stock by hand with
three different rules (generality.md §2; survey §0.5). The wild layer's fish in the same water are about 48,500 kg a km², the
body's about 780 units a km²: "about 60 times apart, linked one way" ([[L-116 The wild layer's fish and a water body, two ways|L-116]]). *Cause:* a stage boundary (land writes water; fish
are nobody's) and two stores of one population in two units. *Storage?* Partly: the missing stock is a missing generator step;
the two stores and units are representation. [[OV-6 Seed each water body's resident fish at a world's making in the wild…|OV-6]] proposes seeding at World build from the ecology; note that this moves the
fact further into load-time derivation (case G1).

**B7. A misdiagnosis from a world whose contents depend on a switch.** The [[WV-4 The land generator redesigned, scoped|WV-4]] prototype reported the fisher refused by M1 in 18
of 18 generated worlds; it was the calibration suite's packs (`wild` only): with `water` on, the same land holds shallows and runs
(audit §2.2, withdrawn 8 Dec). *Storage?* Yes: what water holds is decided at load by the pack list, which is not part of the
land. *Prevented?* Yes, if a world states what lives in it rather than which code switches derive it.

### C. Parcels

**C1. Parcels in pieces and adjacencies the ground lacks ([[QV-5 Whether the generator should keep each parcel in one piece|QV-5]]).** "A sixth of generated parcels are in separate pieces even
counting corners and a third joined only at a corner"; on the moor 12 of 30 by sides. `settle.parcels` joins a single cell to the
nearest piece "even if apart", a forced merge silently changes a piece's use and cover, and the graph is forced connected
(02zzzn §2.4). *Storage?* Partly: the engine stores a parcel as a size, a cover and a neighbour list, the geometry only in the
cells, which it does not load, so nothing in the run can notice. It surfaced only when c2viz drew cells, and [[OV-5 c2viz a generated world's river claims its own ground close up|OV-5]] then hid the
pieces (the audit §2.6 calls this a patch on a patch; [[OV-8 c2viz draw a generated world's river on its own cells and drop…|OV-8]] proposes undoing it). *Prevented?* No by representation alone; a
contiguity invariant checked at write would.

**C2. Eelmouth's file and its cells disagree** **(checked)**: `python -m c2viz.land check specs/nutrition/eelmouth.yaml` gives 14
of 15 parcels in the cells; the Scar (the rock parcel added by hand after M4, `make_eelmouth.py`) has no cells; the Spinney and
Eelmouth Fen have 1 cell each against sizes 2 and 3. c2viz also notes the alder carr, fen in the file, is forest in the
regenerated cells. *Cause:* hand edits after generation, not reflected in the land. *Storage?* Yes. *Prevented?* Yes, if edits are
operations applied to the land and recorded, not edits of a summary.

### D. Capacity computed by models that drift ([[D4-103 The engine overhaul goes ahead, in phases|D4-103]], [[D4-112 The land's base fertility, multiplicative|D4-112]], generation_redesign.md)

On 14 Nov 31 of 36 generated worlds were refused by capacity; in one, every village got exactly the plots and wood the allocator
wanted and the engine's capacity still read 0.75 against 0.69 (generation_redesign §0). The allocator inverts its own copy of the
formula (`settle.py:306-321` **(checked)**); the check reads `engine/capacity.node`; after the people another check; `economy.check`;
`capacity/model.analyse` at day 0 (survey §0.2). Heat alone has three rules **(checked)**: `settle.hearth_heat` (winter nights all
cold, from the base's calendar, `settle.py:60-64`), `engine/capacity.hearth_heat` (`:18-22`), and `capacity/fuel.hearth_heat`
(cold nights by the climate's cold shares, `capacity/fuel.py:21-26`). make_peoples (`:43-44`) attributes its heat miss to "a
shorter year than 64 days"; on 13 Nov (2f63bdb6) the peoples' years went back to 32 days with only the lifespan 64, so the stated
cause may be stale and the third rule (cold shares by weather) a likelier source **(inferred, not measured)**. *Answered:*
`warn_only: [capacity]` in 31 spec files **(checked)**, a widened tolerance, seed and `food_share` searches. *Storage?* No: this
is one model copied in code. The hand-off contributes only in that the allocator reads `base` settings while the check reads the
built World. *Prevented?* Not by representation; by one model called in the loop.

### E. Old worlds and a moving engine

**E1. Old water worlds cannot set traps ([[Q-100 Old water worlds|Q-100]], 24 Nov).** After [[W-98 Build stage 2, taking and making|W-98]] (653737c4, on 8ad7c50f) setting gear takes wicker traps from
the hands, a made good; `water/river`, `lake`, `runs` held none and nobody knew the craft, so "no one in those worlds can ever
trap, for the whole run"; the 20-day bot run of `runs` ended 8 alive against 12 (wave_regressions.md §1). The gate refused the
worlds but `World()` ran them. *Answered:* the worlds patched (07a58063, "seeded with wicker traps and their making";
`seed_water_traps.py`), and the gate made to refuse at a run's start ([[Q-100 Old water worlds|Q-100]]'s default). *Storage?* Partly: the cause is an engine
change; what made it silent is that a world file has no version, so the engine cannot tell an old world from a new one or migrate
it. [[D2-314 The eleven act shapes are the verb list|D2-314]] ("old worlds keep the 38") was a promise with no mechanism to keep it.

**E2. Meaning changes absorbed by shims keyed on absence.** `RENAMED_TECHNIQUES` (`world.py:89-102` **(checked)**: "drive" became
"hunting drive"); `systems:` read as `packs:`; the old game ×2.5 into the meat unit (`world.py:84-86`, [[D2-261 The older generic game stocks are counted in the new meat unit|D2-261]]); "hunt" copied to
"hunt the wild" (`wild.py:120-122`); a weir's material list read as sections (`wild/gear.py:14-16, 40`); "a world without a waters
list (every world before [[D2-229 One fish stock per water body|D2-229]]) ... is unchanged" (`waters.py:18`); farming on unless `packs_off` ([[W-69 Nutrition worlds|W-69]]). The state is versioned
(`WORLD_SCHEMA` 15, fingerprints); the input is not **(checked: no version key is read from a world file)**. Each shim is
reasonable; together they mean an old world's meaning is whatever the current shims infer. *Prevented?* Yes: a versioned input
with explicit migrations.

**E3. Remakes broke what was pinned to a world's layout.** On 16 to 17 Nov the water worlds were remade at least five times
(eb48f0fd, f6fbb830, eda31a59, cf3e2fe2, 13faf6fe, d69b5252); the lake world went seed 3 → 9 → 3, its lake from 12.9 km² in the ring
to a 3.2 km² mere to a 38 km² body. 15 tests failed "on the old layouts" (38.76, 38.77): a lodge set by parcel id beside a mere
that now had only fen beside it, a frost order assuming a big river, a range test on a seed where a pack reaches two villages
(04ea7728); bounds were widened citing [[D2-228 Calibrate across a distribution of worlds|D2-228]]; a fingerprint was re-pinned (5520c624). Tests moved to "places found from the world
... not by parcel id" (48e418ee, d05d276b). The older lake world survives as `water/lake_goal.yaml` (seed 9) beside `water/lake.yaml`
(seed 3) **(checked)**. *Storage?* Yes: ids are positional products of a generation run, not names of stated things, so any upstream
change renumbers them. *Prevented?* Partly: stable ids for stated things (the village, its mere) and a remake that keeps what did
not change ([[D2-173 The generator fills in around what a world file gives|D2-173]]'s "a change touches only what depends on it", never built).

**E4. The same seed made a different world.** 80e66b6b (16 Nov): ties in a parcel's commonest terrain, soil or ecosystem broke by
a set's order, so worlds differed by `PYTHONHASHSEED`; "found remaking brief 5's lake world". A code fault, fixed at the cause. It
matters to storage because the project's fallback for a lost land is regeneration from the seed (A1, c2viz `remake`), which this
fault and every generator change break.

### F. The world that runs is not the world generated or checked

**F1. Checks before patches.** Every generate-then-patch maker checks first and patches after (`make_water_worlds.py:461` then
`:470` **(checked)**; nutrition `:250` then `:254`); the food check refuses `nutrition/eelmouth.yaml` and `runs_low.yaml` as
written, while their reports say `refused: []` (audit S1). The report is written by the generator and is not recomputed for the
final file. *Prevented?* Yes: a world whose patches are inputs to generation, or a check pass that always runs on the final
artefact and writes the report.

**F2. A generated world cannot run.** The pipeline never calls `livelihoods.fill` (only `make_eelmouth.py:86` does **(checked in
the survey)**), so the run gate refuses all 18 seed-1 default worlds: P3 on every household, M6, P21 (02zzzo results §1). The
generator's "done" and the engine's "runnable" are different contracts with no shared definition. A hand-off fault.

**F3. Provenance is lost.** The `generated:` block has no commit or hash (A1); `engine.generate` worlds record their origin and
hand edits only in YAML comments ("Hand-edited ... adults ... made younger", `wide_s7.yaml:2`), which any load-and-dump drops;
`c2viz.land remake` must guess the generator by the commit that *last wrote* the file, which a later patch (07a58063 on the water
worlds) moves to a different commit **(inferred risk)**. `base:` variants are merged at load (`load_spec`, lists replace, tables
merge), so a variant changes whenever its base is remade (15 files use `base:`; no failure found from it).

### G. Derived at load by the current code

`World.__init__` (`world.py:276-300` **(checked)**) and `WL.seed` (`engine/wild.py:86-124` **(checked)**) compute at every build:
ten years of wild history (`HISTORY_YEARS = 10`), the runs in flight, wild plants, sites and legends, the methods each household
knows by its land (`seed_by_land`), the shallows by water type (only if the pack is on), hens, and the water bodies' records. So the
world file is a recipe and the run's start is fixed by the code that loads it. Effects found: `livelihoods.fill` removes "trap in
water" and `seed_by_land` puts it back (audit §4, [[QV-10 Whether every person is meant to set wicker traps at known once a…|QV-10]]), so the file says one thing and the run another; a test's sow and boar
moved after a change to the night (38.76); generation builds about four Worlds a pass and each runs the history (survey §5; 02zzf
for the cost). The run itself is safe: its journal checkpoints the built state. `packs.CURRENT` is a module global set by every
`World()` (survey §5); I found no recorded failure from it, only the risk. *Storage?* Yes. *Prevented?* Partly: storing the start
state (or pinning code) fixes reproducibility; it does not decide which stage owns a fact.

### H. The people built apart from the land

A passing generated world on 14 Nov: 0 of 148 kin ties cross villages, 13 spouses from "Ashby", not in the world, every line
founded within a lifetime (generation_redesign §0). `tree_forward` falls back to the place "Millbrook" when a line's house is not
found, and mutates the caller's `base` (`generate.py:217-222` **(checked)**); `make_peoples.py:185-270` replaces every generated
person. Cause: the people stage reads a base, not the generated world, and knows nothing of its places. Mostly model and pipeline;
the hand-off (what the people stage is given) is the storage part.

## 3. Patterns across the cases

1. **The land is a by-product, not the world.** [[D2-177 The generator's first stage writes today's world format plus the…|D2-177]]'s "today's world format plus the mesh, with no engine change" made the hand
   format the contract and the land an optional side file. Everything in A, and B1, C1, C2, follows: the engine sees summaries,
   the summaries lose geometry, and edits apply to summaries.
2. **Two spatial systems and indexes that do not own their facts.** Parcels (acts, stocks, holders) and areas (wild layer) meet
   through a bridge; water bodies are lists over parcels; a fish population exists twice in two units. Failures appear where one
   layer has a fact the other cannot act on (B1, B5, B6).
3. **No contract for the input.** The state is versioned and fingerprinted; the world file is not. Keys drift unread or unwritten
   (A4); old worlds change meaning silently (E1, E2); what counts as runnable is not defined (F2).
4. **The artefact that runs is assembled after the artefact that was checked.** Patches, fills and edits happen after checks and
   after the land, by scripts with their own rules (F1, C2, B6); reports describe a world that no longer exists.
5. **Identity is positional.** Parcel ids, lake sizes and site coordinates are outputs of a run of the generator, so a remake
   renumbers and resizes them (E3), and file coordinates of a laid river do not mean where it is (`make_water_worlds.river_sites`,
   "the laid river meanders").
6. **Load-time derivation by the current code** (G, B7): the same file starts differently under different code or packs.
7. **Regeneration is the fallback, and it is unreliable** (A1, C2, E4): the generator changes often and was not deterministic
   until 16 Nov.
8. **Answers at the symptom** (the audit's pattern, [[DV-4 A failed check is evidence|DV-4]]): `warn_only`, exemptions, fallbacks, hand stocking, tests rewritten to
   the new layout. Storage made several of these cheap: there was no place where a fact had to be true.

## What a redesign must prevent

- **A world without its land.** The land (every field any stage reads, including drainage, roads and water bodies) is part of
  the world artefact, hashed, kept with every run and published; a missing land is an error, not a printed line.
- **One fact, many owners.** Each fact (a lake, its fish, a parcel's ground, a person's crafts) has one owning stage and one
  stored place; indexes (bodies, areas) reference it and never re-sum it.
- **Acts blind to real water.** Whatever people can reach on the land (a mere in the ring, a reach of river, a shore) is
  addressable by acts, not only by the wild layer.
- **Keys nobody reads, or reads but nobody writes.** A declared, versioned schema for the world file with each key's producer and
  consumer, tested both ways.
- **Unversioned meaning.** A world-file version with explicit migrations, replacing shims keyed on absent fields; an old world
  either migrates or is refused.
- **Checks on a world that is not the one run.** Patches become inputs (statements) or recorded operations; checks and the report
  always run on the final artefact; "runnable" (livelihoods filled, gate passed) is part of the pipeline's end.
- **Unstable identity.** Stated things (a village, its mere, a spring household) keep their ids across remakes; generated ids are
  never used by tests or scripts.
- **A start decided by load-time code.** The initial state, or the code version and pack list it depends on, is stored with the
  world; derivations at load are named and reproducible.
- **Silent fallbacks.** A pin not met is refused or repaired by name and reported ([[D2-180 The generator's checks in two kinds|D2-180]]), never replaced.
- **Geometry lost in summary.** Parcels and areas are groupings of cells, with contiguity and adjacency derived from them and
  checked.

## What is not a storage problem

- **Capacity drift** (D): one model copied five times in code; fix by one model in the loop.
- **The lake's size and rim** (B3), the two-cell water quota (B2), the floodplain-clay fields, rain sweep, chalk everywhere, tree
  line, upland heights, uniform wood share and scarce wetness ([[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] faults 1 to 8, 11), the breach cap (G3): generator models.
- **The weather ignoring the land** (A5): unbuilt engine work; the data is there.
- **The villagers who did not fish** (02zzy): the prompt showed no year of runs and no acts at water; eels stored as meat (38.74,
  fixed by [[D2-216 Eels and salmon are fish|D2-216]]) is goods typing in the engine.
- **The firewood fallback** (steering.md §1.1), weir wear, rat illness, P17 and P20 exemptions (audit §4): engine calibration and
  gate policy.
- **[[Q-100 Old water worlds|Q-100]]'s root** (E1) is an engine change; only its silence is storage.
- **People apart from the land** (H) is mainly a model and ordering choice.

## Open questions

1. Which "land not used" Zach remembers: c2viz's invented plans (A3, 6 Dec), runs not keeping cells (A1), or the engine ignoring
   the land's fields (A4, A5). The evidence fits A3 best **(inferred)**.
2. Where 7 MB a world of cells should live ([[W-25 Keeping each world's full 150 m land with it|W-25]]), and whether the engine should read cells at all or only stored derived fields
   ([[D2-222 The environment's places|D2-222]] says cells are source only).
3. Whether a world file is a recipe (code decides the start) or a state (the start stored); [[OV-6 Seed each water body's resident fish at a world's making in the wild…|OV-6]] as proposed moves fish further
   towards the recipe.
4. Whether parcels and areas become groupings of one cell set ([[Q-50 One grid or several|Q-50]], closed in triage but not built), and whether acts can address
   areas and water bodies directly.
5. Whether fen, sea and estuary become water bodies (generality.md §1: missing), and one unit for fish across the food web and the
   body ([[L-116 The wild layer's fish and a water body, two ways|L-116]]).
6. What to do with the published runs that carry no land, and with old worlds: migrate, regenerate and check (land_kept.md §5), or
   mark "land not kept".
7. Whether the heat miss in the peoples worlds comes from the calendar (as `make_peoples.py:43` says) or from `capacity/fuel`'s
   weather-based cold shares (D, inferred): unmeasured.
8. Whether hand-built probe worlds should get land drawn from their layout (land_kept.md open question 3), or stay landless by
   declaration.
