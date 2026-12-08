---
id: docs/review/37_growth/02zzzq_pipeline/design/04_land_features_places.md
kind: note
updated: "2026-12-08"
---
# 04: Land, features, climate and settlement (the land and place layers)

*note · `docs/review/37_growth/02zzzq_pipeline/design/04_land_features_places.md`*


8 Dec 2026. Design package for the generator redesign ([[WV-7 The generator redesign's design package|WV-7]], under [[WV-6 The generator redesign|WV-6]]); conventions in `00_frame.md`. Work-item prefix **L**.

**Status:** design for review; nothing decided. Working assumptions, each one line where it is used: world_as_built.md §11 decisions
1, 3 and 6 as recommended (a built world complete at day 0; cells as the base space; [[D2-177 The generator's first stage writes today's world format plus the…|D2-177]] read as stage 1's scope), [[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]] as
recommended (land shaped locally for a stated fact, never for a quantity), [[QV-5 Whether the generator should keep each parcel in one piece|QV-5]] as recommended (each parcel in one piece), [[QV-8 Whether a place is stated by its livelihoods|QV-8]] as
recommended (must, aim, lean).

**Three places where this document departs from the proposal, each argued below:**
1. *Proposal:* stage 2 (features) makes a stated lake on the breached land. *This document:* the lake is **planned** by the features
   library and **cut by the land stage's last step**, and the features stage records and checks it (§3.2.4). The cut changes height,
   flow and cover, which the land owns; with the proposal's wording a later stage would edit an earlier layer (its own principle 5).
2. *Proposal:* woods are features of stage 2. *This document:* potential woodland is a land field; the woods that stand at day 0 are
   written by settlement, because clearing decides them (§3.2.3).
3. *Proposal:* climate (stage 3) runs before settlement (stage 4). *This document:* climate runs **after** settlement in the plan,
   because a place's profile is an aggregate over the place's cells; settlement reads the land's climate normals directly (§3.3).

## 1. Purpose and scope

Covers four stages and their layers:

| Stage | Layer | This document gives |
|---|---|---|
| `land` | `land/cells.npz` (and its scalars) | what `landgen/macro.py` and `physical.py` compute, every field to store and who reads it, the control points as its repair lever, the limits on reshaping |
| `features` | `land/features.json` | water bodies as records (lake, reach, river, fen, sea, coast), springs, seams, fords; the lake of a stated outcome, with a measured prototype |
| `settlement` | `places.json` | nodes, parcels, areas, roads as stored groupings of cells with stable ids; siting with must, aim and lean; water by body; one piece a parcel; both covers kept |
| `climate` | `climate.json` | the region's climate and each place's profile from the land ([[D2-220 The weather takes each place's climate from the generated land|D2-220]]), and the declared rule for a world with no land |

Left to others: final field names, types and the id rule (01); the statement's keys for features and places (02; the keys used here
are proposals); the stage interface, keys, cache and repair routing (03); holdings and people (05); each body's stock, the wild
populations and the engine's load of all four layers (06). Field names below follow 00_frame and are **proposals to 01**.

## 2. What exists today

Line numbers as of the working tree on 8 Dec. *checked* = read or run by this author; *inferred* = reasoned, not run.

### 2.1 The land: `macro.py`, `physical.py`, `field.py`

**The grid** (`field.py:20-54`, checked): a square grid of spacing `km` (0.15), each cell's point jittered by a keyed draw; arrays
`[row, col]`, row 0 south; 334 x 334 for 50 km. Eight neighbours everywhere.

**The shapes** (`macro.py:81-241`, checked): `compose(g, prims)` applies primitives in order, in a space bent by noise
(`:85-89`), and returns 14 fields: `px`, `py`, `land`, `add`, `tex`, `wild`, `wet`, `moist`, `flat`, `ore`, `systems` (seven
weights), `lake_ok`, `laid_lake`, `rivers` (polylines, meandered `:62-78`), `anchors`. Kinds: sea, coast, inlet, landmass, ridge, ring,
massif, plateau, scarp, basin, lake, fen, geology, ore, wild, system, river. A `lake` primitive digs a 25 m bump and marks two
masks (`:186-195`): it states an input shape, not an outcome.

**The physical layers** (`physical.py:258-369`, checked), in the order they run:

| Step | Lines | Makes | Kept on `Land` |
|---|---|---|---|
| elevation | `:55-94` | noise + shapes + tilt; fen floor; laid rivers carved as channels that only fall | `h` (later overwritten) |
| sea | `:105-114`, `:261-262` | ground below sea level joined to the ocean; closed hollows below sea level raised to +0.5 m | `sea` |
| climate fields | `:117-139` | temperature by height and latitude; one wind sweep for rain; `rain_mm` put into `mf` | `temp`, `moist`; `rain_mm` attached later (`:359`) |
| flow, twice | `:270-282` | Priority-Flood (`:142-171`) to a filled surface `Z`, receivers and order; accumulation (`:187-194`); channels cut `channel_m` below `Z` | nothing yet |
| lakes | `:286-298` | hollows deeper than `lake_m`; candidates at least `lake_min_km2` and mostly inside `lake_ok`; the `cap` largest by volume, a laid lake kept outside the cap | `lake` |
| fill and breach | `:302-303`, `:174-184` | hollows deeper than `breach_max_m` filled to that depth below their spill; every rim cut along the drainage; a lake set flat at its spill height | `h` |
| floodplains | `:307-308`, `:218-256` | valley floors along rivers; land only lowered | `h` |
| final flow | `:309-314` | `Z`, `recv`, `acc` again; river class 0 to 3; streams | `recv`, `acc`, `river` |
| springs, wetness | `:315-332`, `:349-350` | stream heads; wetness from the topographic index, climate, shapes, texture | `spring`, `wet` |
| distances | `:333-338` | height above the nearest river, largest river near, distance to the sea | `f`, `near_river`, `c` |
| soil | `:340-354` | texture, depth, fertility | `tex`, `depth`, `fert` |
| terrain, system | `:379-413` | scored terrain; landscape system | `terrain`, `system` |
| natural cover | `ecology.py:72-114` | ecosystem and cover before people | `eco`, `cover`, `band` (all overwritten at settlement) |
| ore | `:366-368` | hill country and a ridged belt, or a laid ore box | `ore` |

One build takes 2.8 s (run: twin bays, seed 7, this machine).

**What is computed and not kept** (checked against `write.py:490-494`, the 23 arrays saved): the final filled surface `Z`
(`physical.py:309`, a local); `recv`, `depth`, `near_river`, `ore`, `wild`, `rain_mm`, `lake_ok`, `laid`, `_sys` (on the `Land`, not
saved); channel depth, floodplain half-width and gradient (`:279-282`, `:227-236`, locals); a hollow's depth and volume (`:291`); the
natural `eco` and `cover` (overwritten in place, `ecology.py:157-168`); exposure and position (computed at write time,
`write.py:57-63`). Research 01 §2.2 lists the same fourteen; confirmed.

**Faults found here:**

- **A lake's bed is gone.** `_breach` starts from `np.where(lake, Z, h)` (`physical.py:178`): in a lake, `h` becomes the water
  surface. The stored height under a lake is its level, not its floor; depth and volume cannot be recovered (checked; measured: on
  the final land a flood finds no standing water on any of today's lake cells, on the 9 lands that have lakes).
- **The lake mask is taken before the land is finished.** `lake` is chosen at `:286-298`; floodplains then lower land with no
  `~lake` in their mask (`:251`), and the flow is recomputed; the mask is never re-read against the final surface (checked in code;
  effect not measured).
- **`acc` is not an area.** It accumulates `moist / 0.6 x cell area` (`:265`), with a laid river's inflow added at its head
  (`:266-269`): rain-weighted "km²", not discharge. Every river threshold is in this unit (`vocab.py:24-27`).
- **`checks` reads `L.h` where it means the filled surface** and allows 25 m of climb to cover the difference (`write.py:607-609`,
  checked).
- **`max(set(...))` tie at `write.py:82`** makes a parcel's `position` depend on the process's hash seed (the proposal's §12
  measurement; the line is as described, checked).

### 2.2 Lakes: why a stated lake fails

- **A stated lake is an input shape** (`macro.py:191-195`): a bowl; the flood finds the spill. The audit measured one primitive at
  0, 0.9, 1.2, 1.4, 1.5, 31.5 and 37.2 km² across seeds and placements, and never holding on a fell's flank (02zzt §5 fault 9; cited,
  not re-run).
- **Which hollows hold water is a quota** (`physical.py:293-298`, checked): inside `lake_ok` (fen or upland systems, or a laid
  lake), at least 0.3 km², the `lakes_per_1000km2` largest by volume; all others breached. The "laid lake kept outside the cap" is
  one line (`:295-297`), added after ten upland tarns crowded a stated mere out ([[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]]'s notes).
- **Measured on 144 lands** (18 configurations, seeds 1 to 8, no statement): 9 lands have any lake, and 8 of those 9 are at the cap with ten or more; the 82 lakes are 1.8 to 8.6 km² (10th to 90th percentile), the largest 17.6 km². The other 135 lands have none. A lake today is either absent or a quota of large ones.
- **The raw land is pitted, and the breach erases the hollows.** Before the breach, 10 to 22% of land cells (10th to 90th percentile over the 144 lands, median 15%) lie in a hollow more
  than 0.5 m deep (measured: the flood's second call, `physical.py:271`). Hollows deeper than 6 m become flat floors 6 m below their
  spill (`:302`). So after the land stage a hollow is a flat with a cut rim, and its bed is lost.
- **The fill-and-repair `tarn`** (`proto/landfill/fill.py:107-139`, checked) cuts a bowl into the raw elevation and raises a rim; it
  met its area and banked a median three-quarters of its rim (02zzzo results §2.1). Its authors' conclusion, which this document
  takes as its brief: the lake belongs on the breached land.
- **Downstream of the land a lake is never one thing:** `settle.lakes` re-labels components and falls back to any lake silently
  (`settle.py:92-100`); `wild/areas.py:139-147` labels them again as `lake:L{k}` in component order; a village takes two of its cells
  (`settle.py:335-336`); the body's stock is its parcels' sum (`engine/waters.py:24-49`, checked; research 03 Opus B5: 9,627 against
  about 285,000 by area, cited).

### 2.3 Climate: `engine/climate.py`

- Reads the land only as two numbers a node from the **spec**, not the state: `elevation` (`climate.py:55-57`) and `xy`
  (`:70-72`, `:113-115`) (checked). `rain_mm` is written on every node (`write.py:360`) and read nowhere in `climate.py` (checked by
  grep: the only `rain_mm` there is the scheduler's own parameter, `:251`).
- A node's temperature is the season's constant less `lapse x height` (`:242-243`); rain chance rises with height (`:245`); wind
  with height (`:253`). Nothing else of the land enters. [[D2-220 The weather takes each place's climate from the generated land|D2-220]] (16 Nov) decided otherwise; its engine half is unbuilt.
- **With no `xy` on every node**, distances are road days x `km_a_day` (`:74-84`), and positions are invented by classical
  multidimensional scaling of those distances (`:87-104`), flipped to a fixed orientation. Storms then cross those invented positions
  (`:222-231`). 130 of 173 world files have no land (README §2; not recounted).
- `climate_from_land.md` (accepted in principle, design open as [[Q-56 How the weather should follow each place's climate from the generated…|Q-56]]) asks the generator to write per node `temp_c`, `sea_km`,
  `exposure` beside `rain_mm` and `elevation`, and the engine to derive a profile. Not built (checked: `write.py:353-360` writes
  `xy`, `elevation`, `rain_mm` only).

### 2.4 Settlement: `settle.py`, `roads.py`, `names.py`, `wild/areas.py`

- **Sites** (`settle.py:162-230`, checked): pinned places first, each at the best-scoring cell its pin mask allows; then the rest
  by score at `spacing_km`. A pin no cell meets is refused. Keys of unpinned villages are ordinals in siting order (`s1`, `s2`:
  `:208`); wild nodes `w{n}` (`roads.py:177`); stops `t{n}` (`roads.py:335`).
- **Clearing overwrites the natural cover** (`settle.py:565` calls `ecology.settled`, which rewrites `L.eco`, `L.cover`, `L.band`:
  `ecology.py:157-183`). Research 01 measured 102 of 131 parcel cells whose cell cover is not their parcel's (cited); three covers
  exist (natural, cleared, cleared with parcels painted in: `roads.py:20-26`) and the second is saved.
- **Allocation** (`settle.py:260-337`, checked): cells nearest first by travel cost within `field_km`; uses in a fixed order
  (built, mine, field, meadow, pasture, wood, waste); **water is the first two cells of `near_water`** (`:335-336`; vacant places
  `:397-398`), and a lake or big river pinned by `on:` is found by straight distance and cut to two (`:329-334`). Settlements claim
  in siting order (`:566-597`), so a later village gets what is left.
- **Parcels** (`settle.py:420-559`, checked): 8-connected pieces by use; then pieces are joined "even if apart" (`:461-469`), merged
  by force across uses (`:470-471`), and split by sorting cells along an axis and halving (`:472-491`), none of which keeps a parcel
  in one piece. **Ids are group indices** (`:495`: `f"{s.key}_{k}"`). Adjacency is 8-neighbour contact, then the nearest pair of
  unconnected parcels is joined (`:544-556`) with nothing marking the added link. [[QV-5 Whether the generator should keep each parcel in one piece|QV-5]] measured a sixth of generated parcels in
  separate pieces and a third joined only at a corner (cited, not re-measured).
- **Roads** (`roads.py:244-355`, checked): least-cost paths over a cover map with parcels painted in; fords chosen by a keyed
  shuffle over large-river cells (`:29-40`); the world file keeps `[a, b, days, {terrain, way, ends, stretches}]`; **paths, hours
  and fords are returned only for the picture** (`:355`) and stripped.
- **Names** (`names.py`, checked in part): keyed by `(seed, "name", key)`; a river's name is drawn per node (`write.py:305`), so one
  river carries several (research 01 §0.3, cited).
- **Areas** (`wild/areas.py:27-132`, checked): home (a node's parcels), ring (unheld land within 2.5 km, to the nearest site by
  straight distance), wild blocks of 8 km; ids `a{i}` in creation order (`:74`); the label grid is not kept. **Water bodies**
  (`:135-181`): one per lake component; one "reach" per river-bearing area, a village's home and ring together; a parcel goes to the
  body its cells are most in.
- **c2viz** (`c2viz/ground.py`, checked): `fit` re-fits every parcel to cells because edited worlds no longer match
  (`:60-143`); rivers are re-derived as lines from `acc` (`:154-187`); roads are re-routed with the generator's rule
  (`:189-264`). [[OV-5 c2viz a generated world's river claims its own ground close up|OV-5]] (built) gives a river's pixels to the river and reassigns cut-off pieces; [[OV-8 c2viz draw a generated world's river on its own cells and drop…|OV-8]] (open) asks to draw the river on
  its own cells and drop that.

## 3. The design

### 3.0 Shared shapes

**Cells are addressed by flat index** `i = row x nx + col` (`int32`), the form `recv` already uses.

**A grouping of cells is stored one of two ways** (proposal to 01):
- a **partition** (each cell in at most one group of a kind: water bodies, parcels, areas, settled cover) as a label raster in the
  owning layer's companion file (`land/features.cells.npz`, `places.cells.npz`), `int32`, -1 for none, with the id table in the JSON
  (`"index": 7` on each record). A 38 km² lake is 1,700 cells and the wild blocks are 2,800 cells each; rasters keep the JSON small;
- a **line or an overlapping set** (a road's path, a reach's channel, a ford) as an ordered list of flat indices in the JSON.

Every record also carries `n_cells`, so a reader can check the raster against the record.

**Ids** (proposal to 01): a stated thing keeps its stated name, slugged. A made thing is `<kind>:<key>` where the key is taken from
geometry or from its parent, never from the order of making:

| Thing | Id | Today |
|---|---|---|
| lake | `lake:<slug>` if stated; else `lake:c<outlet cell>` | `lake:L{k}`, component order |
| reach | `reach:c<its lowest cell>` | `reach:<node>` or `reach:a{i}` |
| river | `river:<slug>` if stated or laid; else `river:c<mouth cell>` | none |
| sea, coast, fen, spring, seam, ford | `<kind>:c<anchor cell>` (the lowest flat index of its cells, or the cell itself) | none |
| node | stated name; else `v:c<site cell>`, `wild:c<site cell>`, `stop:<road id>` | `s{n}`, `w{n}`, `t{n}` in order |
| parcel | `<node>/<use>-<n>`, n ordering the node's parcels of that use by (travel hours of the nearest cell, lowest cell) | `<node>_<group index>` |
| area | `home:<node>`, `ring:<node>`, `block:<bx>-<by>` (block grid coordinates) | `a{i}` |
| road | `road:<a>~<b>` with the two node ids sorted; `:hidden` for a hidden way | position in a list |

A cell-keyed id changes only when the land under it changes; a parcel's id changes only when the same use at the same node is
re-cut. Every record made from today's code also carries `legacy_id` (`s1`, `Northby_3`, `a12`, `lake:L1`) so the compile to
`world.yaml` is byte-identical until the engine reads the new ids (§4).

**Origin tags** on every record: `stated | drawn | repaired | by_hand | override`.

### 3.1 The land stage

#### 3.1.1 Steps

One stage, six named steps; each is a function of the arrays before it, so a later repair can re-enter at the right step.

| Step | Does | Today's code |
|---|---|---|
| L.a relief | grid, shapes (with control points), elevation, laid channels | `field.grid`, `macro.compose`, `physical.elevation` |
| L.b sea and normals | sea; temperature; rain sweep | `_sea`, `climate` |
| L.c drainage | flow, channel cut, natural lakes kept by rule, fill, breach, floodplains | `physical.py:264-308` |
| L.d basins | each planned basin (a stated lake) cut on the drained land (§3.2.4) | new |
| L.e final flow | filled surface, receivers, accumulation, discharge, river class, streams, springs | `:309-325` |
| L.f ground | wetness, distances, soil, terrain, system, natural ecosystem and cover, ore, exposure, position | `:326-368`, `ecology.natural`, `write._land_fields` |

```python
# cybertron2/gen/stages/land.py
def make(setting: dict, features_stated: list, control_points: list, basins: list, defs, keys) -> tuple[LandLayer, list[Finding]]: ...
def check(land: LandLayer) -> list[Finding]: ...
def repair(request: RepairRequest, land: LandLayer) -> tuple[list, list]:   # returns (control_points, basins) to add; the orchestrator re-runs make
```

`LandLayer` is a frozen mapping of the arrays below plus the scalars; no attribute is added after it is built (today seven are,
research 01 §4), and no stage after `land` writes to it.

#### 3.1.2 The fields the land stores

Every field a later stage, the engine or c2viz reads. `float32` unless marked; categorical fields are `int8` codes with their table
in `land/land.json`. "New" = not saved today.

| Field (proposed) | Unit | Today | Read by |
|---|---|---|---|
| `x_km`, `y_km` | km | `x`, `y` | all; c2viz |
| `h_m` | m | `h` | all. **Under a lake: the bed** (today the surface) |
| `surface_m` | m | new (`Z`, local) | the filled water surface: equals `h_m` on drained ground, the level on a lake, sea level at sea. Features, checks, c2viz, floods later |
| `hollow_m` | m | new | depth below its hollow's spill before the breach, 0 elsewhere. The basin planner (a kept hollow takes its own bed); c2viz |
| `sea`, `lake` | bool | same | all |
| `recv` | int32 | on `Land`, unsaved | features (reaches, outlets), areas (`down`), `_down`, routes later |
| `acc_km2` | rain-weighted km² | `acc` | river classes, siting, c2viz |
| `discharge_m3s` | m³/s | new | features (a body's inflow, a reach's discharge), waters_general item 0, boats later ([[L-38 Travel by water|L-38]]) |
| `river` | code 0-3 | same | settlement, roads, features, c2viz |
| `stream`, `spring` | bool | `spring`; `stream` new | features, siting, landmarks |
| `channel_m` | m | new (local `chan`) | features (a reach's depth) |
| `slope_deg` | degrees | `slope` | settlement, roads, areas |
| `temp_c`, `rain_mm` | °C, mm a year | `temp`; `rain_mm` unsaved | climate, parcels' land, ecology |
| `moist`, `wet` | 0 to 1 | same | terrain, ecology, settlement |
| `above_river_m`, `near_river`, `sea_km` | m, code, km | `f`; `near_river` unsaved; `c` | terrain, siting, parcels' land |
| `tex` | code | same | soil, areas |
| `soil_depth`, `fert` | 0 to 1, multiplier | `depth` unsaved; `fert` | parcels' land |
| `ore`, `wild_pref` | bool, 0 to 1 | unsaved | allocation (`settle.py:305`), features (seams), wild nodes |
| `terrain`, `system` | codes | `terrain`; `system` as strings | settlement, ecology |
| `sys_w` | 7 x float16 | `_sys`, unsaved | clearing (`ecology.py:134`), natural ecosystem |
| `eco_natural`, `cover_natural` | codes | overwritten | settlement (clearing starts from it), ecology (regrowth), c2viz |
| `exposure`, `position` | 0 to 1, code | made at write | parcels' land, climate |
| `lake_ok`, `laid` | bool | unsaved | the natural-lake rule; the laid-river check |

Scalars in `land/land.json`: the grid (`km`, `size_km`, `ny`, `nx`, seed), every setting read (`conf`), the code tables, the
anchors, the laid rivers as polylines, the control points and basins applied (each with its origin and the request that asked for
it), and the unit note for `acc_km2`.

Not stored in the land: the settled cover, a wood's band, `km_in`, parcel and area membership (settlement's, §3.4); body
membership (features', §3.2).

**`discharge_m3s`** is new arithmetic, not a new model: the same `accumulate` over `max(rain_mm - et_mm, 0) x cell area`, with
`et_mm` as `physical.py:328` already computes it, converted to m³/s; a laid river's inflow from beyond the window enters at its head
in the same unit, from its stated size. River classes stay on `acc_km2` thresholds at first (byte-identity); moving them to discharge
is open question 3.

#### 3.1.3 Control points: the land's repair lever

From `generator_fill_repair.md` §7.1 and `proto/landfill/fill.py:282-358` (checked). A control point is a `macro.py` primitive
appended to the list, followed by a full re-run of the land (2.8 s), so the result is still physical.

| Request (`RepairRequest.kind`) | Control point | Outcome check (read from the rebuilt land, and at settlement from the parcels) |
|---|---|---|
| `river_through(cell, size)` | a laid river along the land's own drainage through the cell, with inflow from beyond the window | a river of the class within 4 cells of the cell |
| `ore_near(cell)` | an ore box on the nearest slope in reach; a knoll first where there is none | ore within `0.9 x field_km` |
| `hills_near(cell)`, `stone_near(cell)` | a massif beside or under the cell | the terrain within reach |
| `fen_near(cell)` | a fen at the lowest ground in reach | fen terrain within reach |
| `chalk_near(cell)` | chalk geology and a low rise | chalk down within reach |
| `wildwood_near(cell)` | a wild box beside the cell | wildwood system within reach |
| `tidal_creek(cell)` | a tidal inlet from the nearest sea | saltmarsh within reach |
| `basin(plan)` | not a primitive: step L.d (§3.2.4) | the lake's checks |

Rules, from the prototype's lessons and the 8 Dec audit:
1. **Where:** among cells meeting the place's other musts, the one where the land comes nearest to holding the fact.
2. **Through the warp:** primitives sit in the shapes' bent space (`macro.py:85-89`); a control point is placed through it
   (`fill._frac`). `basin` works in real cells and needs no warp.
3. **Checked twice:** on the cells after the rebuild, and again on the written parcels (the audit found 43 of 72 worlds met every
   fact when read from parcels against 213 of 216 on the fill's own masks; a fact is met only when the place holds its ground).
4. **Twice not taken, or outside its bound: refused by name.**
5. **A sea is not a control point.** It is a statement about the region (a coast changed a median 6% of the window): chosen at
   `resolve`, or refused against a stated region.

#### 3.1.4 Limits on reshaping ([[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]]: facts, never quantities)

Working assumption: [[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]] as recommended. If Zach decides the land may never be shaped, `repair` offers no levers, a must the land
does not hold is refused by name, and §3.2.4's planner may only keep hollows (its "relief removed" bound set to 0).

1. A control point or basin is made **only for a must that is a fact** (a river here, copper in reach, a lake of about this size
   by this place). The land stage refuses any request whose cause is an aim (a food share, a capacity, a stock): the request
   carries the failed statement and its strength, and `repair` checks it.
2. **A size stated as part of a fact is allowed; a size derived from a quantity is not.** "A lake of about 3 km²" is a fact. "A
   lake big enough to feed forty" is a quantity and is not compiled to a basin; it is an aim on the ecology's stock (06), met or
   reported there.
3. **Local:** each kind has a bound on what it may change, checked after the rebuild: the share of cells whose terrain or river
   class changed beyond 6 km and beyond 12 km of the control point (the prototype measured medians of 2.5% at 3 to 6 km, 0.1% at 6
   to 12 km, nothing beyond; the bounds are those measures' 90th percentiles until calibrated, never a number set so one world
   passes). A basin's bound is stricter and exact: only its own cells and its notch change height (§3.2.4).
4. **Named:** every control point and basin is in `land.json` and the creation record, with the statement that asked for it.
5. **Never raised.** A basin only lowers ground; a rim is never banked (the tarn's fault).

#### 3.1.5 Checks, levers, events

| Check | Kind ([[D2-180 The generator's checks in two kinds|D2-180]]) | Rule |
|---|---|---|
| water runs downhill | physics | every cell's receiver is no higher on `surface_m` (no 25 m allowance) |
| standing water is water | physics | `surface_m - h_m > 0.05` exactly on `lake` and `sea` cells: no unrecorded pond, no dry lake |
| laid rivers run where laid | physics | today's rule (`write.py:612-616`) |
| fields complete | physics | every array present, finite, of the declared type; codes within their tables |
| a control point took | physics | its outcome check (§3.1.3) |
| locality | design | §3.1.4 rule 3 |
| the land's range | design, reported | lake share, river length by class, wet share, terrain shares against the calibration suite's expectations ([[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]]); never refused |

Levers: the control points above; `basin`. Events to the creation record: `land.built` (variant, input hash, seconds, cache hit);
`land.control_point` (kind, cell, request, statement, outcome measured, cells changed by distance band); `land.basin` (§3.2.4);
`land.natural_lakes` (candidates, kept, breached, the rule); `land.check` per check.

### 3.2 The features stage

Reads the land; writes `land/features.json` and `land/features.cells.npz` (`body`: the water body of each cell). It edits no
cell. It runs in milliseconds, so it re-runs after every land repair.

```python
# cybertron2/gen/stages/features.py
def make(land: LandLayer, features_stated: list, defs, keys) -> tuple[FeaturesLayer, list[Finding]]: ...
def check(features: FeaturesLayer, land: LandLayer, features_stated: list) -> list[Finding]: ...
def plan_basin(land: LandLayer, want: LakeWant, keys) -> BasinPlan | Refusal:    # the library call the land's repair uses (§3.2.4)
```

#### 3.2.1 Water bodies

Every water cell (sea, lake, river class 1 and up, and fen water) is in exactly one body. Kinds:

| Kind | Cells | Cut how |
|---|---|---|
| `sea` | each ocean component | components of `sea` |
| `coast` | the land cells within one cell of a sea, as stretches | along the shore, cut where the shore's kind changes (saltmarsh, strand, cliff by slope and ecosystem) and at `coast_max_km` |
| `lake` | each lake component | components of `lake` |
| `river` | a whole course: the main stem from a mouth (sea, lake, window edge) up the larger tributary at each confluence | by `recv` and `acc_km2`; not a body, an index over its reaches, so one river has one name |
| `reach` | a run of river cells with no confluence of a class 1 river, no class change, no lake or sea inside it | cut at those points and at `reach_max_km` |
| `fen` | each component of fen ground that lies wet (`terrain` fen and `wet` at least the reedbed's 0.95, `ecology.py:89`) | components |

`reach_max_km` and `coast_max_km` are `calibrate`; the default is the wild block's 8 km, so a reach's stock has about today's grain.

**A departure to decide (open question 1):** [[D2-222 The environment's places|D2-222]] and `areas.py:148-158` make a reach "a river-bearing area, a village's home and
ring together". Here a reach is cut from the river alone, before any village exists, and areas and parcels point at it. A village's
water is then the reaches it fronts, not one body named after it. The engine's rule "one stock per reach" ([[D2-229 One fish stock per water body|D2-229]]) is unchanged; what
a reach is changes.

A lake record (every field derived from cells unless marked):

```json
{
  "id": "lake:meresby-mere", "kind": "lake", "index": 3, "origin": "stated",
  "legacy_id": "lake:L1",
  "n_cells": 133, "area_km2": 2.99, "shore_km": 9.6,
  "level_m": 47.0, "depth_mean_m": 1.9, "depth_max_m": 4.0, "volume_m3": 5.7e6,
  "sill": {"cell": 61234, "height_m": 47.0, "notch_m": 0.3},
  "outlet": "reach:c61233",
  "inflow": [{"from": "reach:c62901", "discharge_m3s": 0.84}],
  "catchment_km2": 96.0, "discharge_m3s": 0.91, "residence_days": 72,
  "temp_c": 8.6, "elevation_m": 47.0,
  "stated": {"statement": "features[0]", "area_km2": 3.0, "band": [2.25, 4.0], "near": "Meresby", "within_km": 2.0},
  "making": {"how": "kept_and_cut", "hollow_share": 0.86, "relief_removed_m": {"mean": 0.6, "max": 1.8},
             "cut_m3": 4.5e6, "bank_low_share": 0.03, "candidates": 24, "rank": 1},
  "links": {"river": "river:c20011", "areas": {}, "parcels": []}
}
```

`links.areas` and `links.parcels` are **not** written here (those stages come later and point at the body; an index of the reverse
direction is derived at compile). A reach: `id`, `river`, `class`, `cells` (ordered, head to foot), `length_km`, `discharge_m3s`
(at its foot), `width_m` and `depth_m` (hydraulic geometry from discharge, the rule in `defs/`; waters_general item 0), `gradient`,
`floodplain_km`, `down` (the next reach, a lake, a sea, or `out`), `up` (list), `fords`. A sea: cells, `area_km2`, its coasts. A
coast: cells, `length_km`, `kind`, `shelter` (0 to 1: the share of directions within 3 km that are land), `sea`. A fen: cells,
`area_km2`, `level_m`, the reach through it.

**Depth of a natural lake** (one kept by the rule in L.c): its bed is the land before the breach, which the land stage now keeps as
`h_m` under it (§3.1.2). Until that change (§4 step 9), a natural lake's `depth_*` and `volume_m3` are `null` with
`"depth": "not kept"`, never invented.

**One stock per body** ([[D2-229 One fish stock per water body|D2-229]]): the body's fish are the ecology stage's (06), stored in `ecology.json` keyed by the body's id.
This layer gives the physical facts a stock is sized from: area, depth, volume, discharge, temperature, kind, length and width.

#### 3.2.2 Springs, seams, fords

| Kind | From | Record |
|---|---|---|
| `spring` | `land.spring` cells (a stream's head on a slope) | cell, `elevation_m`, the reach it feeds, `discharge_m3s` |
| `seam` | components of `land.ore` | cells (raster not needed: list), `area_km2`, `ore: copper`, origin `stated` when a laid ore box or control point made it |
| `ford` | on class 3 rivers, today's rule moved from `roads.py:29-40`: broad flat cells at least 6 km apart, drawn with `key(seed, "features", reach_id, "ford")` in place of one shuffle over all cells | cell, reach, `slope_deg` |

A brine spring stays a stated thing on a place ([[D2-56 Recipe changes from the chain analysis|D2-56]]; `write.py:333-342`), written by settlement as a spring record with
`kind: brine`.

#### 3.2.3 Woods

The land keeps where wood would grow (`eco_natural`); almost all lowland is wood before clearing, so a "wood" as a bounded thing
exists only after settlement clears around it. So: the **stated wildwood** (a `wild` system box) is a feature record here (`wood`,
`kind: wildwood`, its cells from `sys_w`), and every wood standing at day 0 is written by settlement (§3.4.5) as components of the
settled cover. If Zach prefers all woods in one layer, they move to `places.json` whole; nothing else changes.

#### 3.2.4 A lake of a stated outcome

**The statement** (keys are 02's; this is the content the stage needs):

```yaml
features:
  - lake: {name: Meresby Mere, area_km2: 3, near: Meresby, within_km: 2}      # a must; "about 3" is the band below
```

`LakeWant`: `area_km2`; `band` (default 0.75 to 1.33 of the area: "about"); `near` (a place with a stated position or anchor, a
point, or nothing: anywhere); `within_km` (shore to the place's site, default 2); `depth` (a word: mere 3 m, lake 8 m at most;
`calibrate`); strength (must by default).

A place with no stated position does not anchor the lake: the lake is planned anywhere (or within the place's stated region),
and settlement then sites the place on it (`on lake:<id>`, §3.4.2). Only a place the author fixed (an `at:`) anchors the search.
The prototype below shows why.

**Why it is done on the drained land.** After L.c every cell drains to the sea or the edge, so a lake can be made by *lowering*
ground only: choose a sill cell on a stream; the lake is the ground just upstream of it that no lower ground touches; cut that
ground below the sill's height. The rim is the land as it stands. Nothing is banked. Where a hollow lay before the breach (now a
flat floor), the cut is almost nothing: that is "keeping a hollow". Where the valley floor rises gently, the cut is "deepening
locally". Where the ground rises steeply, the cut is large and the candidate is dropped.

**The algorithm** (`plan_basin`), as prototyped:

1. `n = round(area / cell area)` cells. Forbidden cells: sea, existing lakes and their neighbours, a 1 km margin at the window's
   edge, and the place's own ground (0.3 km round its site or anchor).
2. **Candidate sills:** cells with `acc_km2 >= catch_ratio x area` (a lake has a catchment to fill it; `catch_ratio` 3,
   `calibrate`), above the sea by 1 m, not forbidden; with `near`, within `within_km + 2.5 x the lake's radius` of the place. Taken
   nearest the place first, thinned evenly to at most 60 (with no `near`: ordered by a keyed field).
3. **Grow each candidate's lake:** from the sill `s` at height `W0 = h[s]`, a lowest-first growth (a priority queue on `h`) over
   cells that are in `s`'s catchment (they drain through `s`), not forbidden, within `4 x radius + 1 km`, at or above `W0`, and
   **have no neighbour lower than `W0` other than `s`** (so no water can leave except over the sill). Stop at `n` cells; a candidate
   that cannot reach `n` is dropped.
4. **Measure each:** relief removed (`h - W0` over its cells: mean and max); the **open-shore share** (the share of the cells
   round it, the sill aside, less than 0.5 m above `W0`); with `near`, the shore's distance to the place, and the place's height
   above the water (at least 1 m).
5. **Keep candidates with banks:** open-shore share at most `bank_low_max` (0.25, `calibrate`). Without this the planner prefers
   the dead-flat floors of breached hollows, where a pond of any area "holds" with no shore at all (found in the prototype's first
   version: 90% of the shore at water level).
6. **Choose** the candidate with the least mean relief removed (the most kept, the least cut); ties by sill cell. Record how many
   were considered and the rank of each measure.
7. **Bound** ([[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]]): refuse a plan whose max relief removed exceeds `relief_max_m`. The recommended default is the land stage's own
   `breach_max_m` (6 m): the lake stage may cut ground no deeper than the breach may cut a rim. This is a decision (open question 2);
   the prototype reports results at 1, 3, 6 and 12 m so it can be read either way.
8. **The plan:** sill, level `W = W0 - notch` (0.3 m: the sill is cut a notch below the rest of the rim, and the notch is carried
   down the stream until the ground falls below it, so the lake has one outlet), cells, and the bed: `W - depth`, depth 0.5 m at
   the shore, 1 m more each cell in, to the stated depth; where `hollow_m` shows a hollow, its own bed if deeper.

**The cut** (land step L.d): `h_m = min(h_m, bed)` on the plan's cells; the notch; `lake` set on the cells. L.e then recomputes the
flow, and L.f the ground, for the whole land (no partial update: 2.8 s).

**The check** (features `check`, on the rebuilt land, by the same flood the land uses, not by the planner's own masks):
- the body exists and its area is in the band;
- its level is the planned level (within the flood's tolerance) and it has one outlet, at the sill;
- no cell outside the plan stands under water with it;
- its shore is within `within_km` of the place; the place is dry;
- discharge at the sill is within 10% of what it was (no stream captured);
- open-shore share and relief removed are within their bounds.

A failure is a repair request `land.basin` with the next candidate, at most twice; then the levers in order: a wider `within_km`
if it is a lean; the place moved (a settlement lever, when the place has no stated position); a `basin` primitive at the place as a
control point (a hollow laid in the relief, then re-planned), only under [[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]]; then refusal by name: "Meresby Mere: no hollow of
2.25 to 4 km² with banks can be held within 2 km of Meresby without cutting more than 6 m (best: 9.4 m at 1.1 km)".

**The prototype, and what it measured.** It covers steps 1 to 6 and 8 and the check; it does not apply step 7's bound (it reports
the cut so any bound can be read), the stated depth, or a hollow's own bed, and it tries only the first-ranked candidate. Script and results:
`proto/lake/lake.py`, `proto/lake/results/` (copied from the author's scratchpad by the integrator, 8 Dec). Lands: the 18
configurations with default settings and no statement, built by `physical.build`; the cut applied to the final land; checked by
`physical.flood`. Places: each land's four default village sites (`settle.choose_sites`), which the planner did not choose. Seeds 1
and 2 were used while writing the algorithm (three changes: the banks rule, the notch, the catchment rule); **seeds 3 to 8 were run
once, after the last change**, and are reported apart.

**Anchored: a lake within 2 km of a given village site** (the first-ranked candidate only; "check passes" = area in the band, one
outlet at the sill, level as planned, no cell outside the plan under water; "no capture" = discharge at the sill within 10% of
before).

| Seeds | Area | Cases | Planned | Check passes | and no capture | ... and cut at most 1 m | 3 m | 6 m | 12 m | Named refusals |
|---|---|---|---|---|---|---|---|---|---|---|
| 1-2 (used in writing) | 1 km² | 143 | 139 | 139 | 116 | 60 | 88 | 102 | 114 | 4 no banks |
| | 3 km² | 143 | 134 | 134 | 113 | 40 | 78 | 89 | 103 | 9 no banks |
| | 10 km² | 143 | 139 | 138 | 128 | 41 | 64 | 78 | 107 | 2 no banks, 1 no stream, 1 no room |
| **3-8 (held out)** | 1 km² | 431 | 410 | 410 | 332 | 146 | 239 | **278 (65%)** | 321 | 20 no banks, 1 no room |
| | 3 km² | 431 | 415 | 415 | 381 | 121 | 259 | **303 (70%)** | 353 | 13 no banks, 2 no room, 1 no stream |
| | 10 km² | 431 | 415 | 412 | 387 | 136 | 220 | **253 (59%)** | 324 | 7 no banks, 7 no stream, 2 no room |

**Free: a lake anywhere on the land.**

| Seeds | Area | Lands | Planned | Check passes | and no capture | cut at most 1 m | 3 m | 6 m |
|---|---|---|---|---|---|---|---|---|
| 1-2 | 1, 3, 10 km² | 36 each | 36, 36, 36 | 36, 36, 36 | 34, 35, 31 | 31, 29, 24 | 34, 35, 30 | 34, 35, 30 |
| **3-8 (held out)** | 1, 3, 10 km² | 108 each | 108, 108, 108 | 108, 108, 107 | 97, 98, 102 | 86, 80, 76 | 97, 98, 101 | **97, 98, 102** |

**By land, held out:** at a 6 m bound, at least one of a land's four village sites can have the lake on 106, 107 and 105 of 108
lands (1, 3, 10 km²); all four sites can on 19, 22 and 10 of 108. By configuration (all three areas, 6 m, held out) the anchored
share runs from 36 of 69 (isthmus) and 38 of 72 (confluence plain) to 54 of 72 (settled lowland and frontier): no configuration is
near all or none.

**Other measures (held out, planned cases):** area realised 0.99 to 1.00 of the stated (the count of cells is exact); about half
of the anchored lakes (199, 225, 194 of about 412) lie at least nine-tenths in a hollow the breach had flattened (kept, not cut);
relief removed, median 1.5, 1.8 and 2.3 m, 90th percentile 10 to 15 m; open shore, median 10%, 2% and 1%; mean depth 0.7, 1.0 and
1.7 m; the notch runs a median 12 to 19 cells downstream, at most 204 (30 km); river cells that become lake, median 9, 21 and 46;
shore to the site, median 0.7, 0.45 and 0.33 km. Planning takes 0.35 to 0.6 s; the land rebuild 2.8 s.

What this shows, honestly:

- **Area is solved.** Every planned lake comes out at its stated area on the land's own flood, on every seed: the quantity that
  ranged from 0 to 37 km² is now set by construction and verified independently. The verified check failed 3 times in 1,240
  held-out anchored plans and once in 324 free ones (large lakes whose level drifted past the notch on the flood's flat-step tolerance).
- **Somewhere on the land, a lake can nearly always be made cheaply** (free mode: 90 to 94% of held-out lands with at most 3 m cut
  and every check passing; the rest fail only the capture check on the first candidate).
- **At a given village site it works about two times in three within 6 m** (59 to 70% held out), and about three in four within
  12 m. It does **not** work everywhere, and no bound I can defend makes it so. Where it fails the cause is one of four, each
  named: the ground in reach is a flat with no banks (the commonest refusal); it rises too fast (the cut exceeds the bound); no
  stream in reach has the catchment; or the cut re-routes a neighbouring stream (8 to 19% of plans).
- **So the place should follow the lake more often than the lake the place.** On nearly every land (105 to 107 of 108) at least
  one of four candidate sites takes the lake within 6 m. The design therefore plans the lake **before** siting when the place has
  no stated position (free or within a stated region), and sites the place on it; the anchored case is for a place the author
  fixed, and may be refused by name.
- **The development and held-out seeds agree** (6 m: 71%, 62%, 55% on seeds 1-2; 65%, 70%, 59% on seeds 3-8), so the three changes
  made on seeds 1-2 were not fitted to them.
- **Not shown:** that the lakes look like lakes. The growth takes the lowest cells first, so shapes follow the valley floor and
  are probably stringy (mean depth under 2 m with a bed that deepens a metre a cell says the lakes are mostly within two cells of a
  shore). I drew no picture. Nor did I try the second and third candidates after a failed check, the stated-depth words, a lake
  with stated places on the same land, or the effect on villages sited afterwards.
- **A cost found:** the notch. Cutting the sill 0.3 m and carrying the cut downstream until the ground falls away runs a median
  2 to 3 km on these lands and up to 30 km on flat ones, because the drained land is nearly level along its rivers. A long notch
  is a 0.3 m deepening of a channel, small, but it is a change outside the lake's cells and must be bounded and recorded (T10).

#### 3.2.5 Natural lakes (unstated)

Kept as today at first (the quota, `physical.py:286-298`), for byte-identity; each becomes a record with origin `drawn`. The
audit's fault 10 (every upland world at the cap, ten lakes of 1.3 to 17 km²) is a model fault this design does not fix by a new
constant. The replacement ([[L-12 (Closed 2 Nov|L-12]], not byte-identical, after the stated lake is built): draw unstated lakes through the same planner,
with the count and sizes drawn from a table by landscape system in `defs/` (sourced, `calibrate`), so a natural lake is also a
hollow with banks and a known bed, and the quota and the two thresholds (1.0 km² in `settle.lakes`, 0.3 in `lake_min_km2`) go.

#### 3.2.6 Checks, levers, events

| Check | Kind | Rule |
|---|---|---|
| every water cell in one body | physics | the `body` raster covers `sea`, `lake`, `river >= 1` and fen water, once |
| a body's facts agree with its cells | physics | area, level, volume recomputed; `outlet` is downstream by `recv`; a reach's `down` chain ends at a sea, a lake or `out` |
| discharge is continuous | physics | a body's outflow is at least the sum of its inflows less 5% |
| a stated feature is met | physics (a must) or design (an aim) | §3.2.4's check for a lake; the control point's outcome for a river, a seam, a fen |
| a river has one name | design | one `river` record per course |

Levers offered: none of its own (it writes nothing the land does not hold); it issues `land.basin` and `land.<control point>`
requests. Events: `features.made` (counts by kind); `features.lake_planned` (candidates considered, each one's measures, the rank
chosen, the bound used); `features.lake_checked` (each check's value and bound); `features.refused` (the statement, the best
candidate and its measures).

### 3.3 The climate stage

Runs after settlement in the plan (departure 3). Reads the land and `places.json`; writes `climate.json`. Working assumption:
climate_from_land.md's "build now" list, with [[Q-56 How the weather should follow each place's climate from the generated…|Q-56]] open; the stage writes **physical facts only** and the engine derives the
scheduler's parameters (06), so a hand-made world can give the same fields.

```json
{
  "region": {"temperature_c": 9.0, "rain_mm": 900.0, "wind": "west", "sea": true, "lapse_c_km": 6.5,
             "land_temp_c": 8.4, "land_rain_mm": 1120.0, "origin": "stated"},
  "places": {
    "Northby": {"xy_km": [11.2, 38.6], "elevation_m": 14.2, "temp_c": 8.9, "rain_mm": 1040.0, "sea_km": 0.4,
                "exposure": 0.31, "position": "hollow", "from": "home:Northby", "n_cells": 131, "origin": "drawn"}
  },
  "areas": {"block:3-2": {"temp_c": 6.1, "rain_mm": 1890.0, "elevation_m": 412.0, "sea_km": 99.0, "exposure": 0.72}},
  "positions": "land"
}
```

1. **Region:** the stated setting (`temperature_c`, `rain_mm`, `wind`) and the land's means over land cells.
2. **Each node:** means over its home area's cells of `temp_c`, `rain_mm`, `sea_km`, `exposure`, `h_m`; `xy_km` its site. (Today
   `rain_mm` and `elevation` are these means and `xy` the site: `write.py:357-360`. `temp_c`, `sea_km`, `exposure` are new.)
3. **Each area:** the same means, so weather by area ([[Q-50 One grid or several|Q-50]]) needs no new stage.
4. Bodies carry their own `temp_c` (§3.2.1) for ice and fish; the climate stage does not repeat them.

**With no land** (a hand-made world, the "by hand" variant; working assumption decision 4: explicit "no land"): the statement gives
each node `elevation` (or parcel height ranks, as `climate.py:58-64` reads them) and optionally `xy`. Where `xy` is missing the stage
computes positions **once**, by today's rule (`climate.py:67-104`: road days x `km_a_day`, then multidimensional scaling), stores
them with `"positions": "invented: mds of road days"` and origin `drawn`, and the engine reads the stored values. Same numbers as
today, so the weather is byte-identical; the difference is that the invention is made once, stored, named, and in the creation
record, in place of being recomputed and unmarked at every load. `temp_c`, `rain_mm`, `sea_km`, `exposure` are `null` and the
engine falls back to its height rules (climate_from_land.md's fallback).

Checks: every node has a profile (physics); a node's `rain_mm` and `temp_c` equal its cells' means (physics); the land's own
climate against the stated one (design, reported: the audit's "43 of 48 in range"). [[D2-220 The weather takes each place's climate from the generated land|D2-220]]'s three tests (each node's simulated rain
within 15% of `rain_mm` and temperature within 0.5 °C; fewer frosts on the coast; fewer wet days in the dry world) need the
scheduler, so they are the engine's tests (06), read against this file. Levers: none. Events: `climate.made`,
`climate.positions_invented` (the nodes, the method).

### 3.4 The settlement stage

Reads land, features and the statement's places; writes `places.json` and `places.cells.npz` (`parcel`, `area`, `eco_settled`,
`cover_settled`, `band`). Variants: `sited` (today's `settle`, wrapped), `joint` (the fill, [[WV-4 The land generator redesigned, scoped|WV-4]]), `by_hand`.

```python
# cybertron2/gen/stages/settlement.py
def make(land, features, places_stated: dict, links_stated: list, setting, defs, keys) -> tuple[PlacesLayer, list[Finding]]: ...
def check(places, land, features, places_stated) -> list[Finding]: ...
def repair(request, places, land, features) -> tuple[PlacesLayer, list[Finding]]:   # levers: another site, a use re-cut, a road
```

#### 3.4.1 The layer

```json
{
  "nodes": {
    "Meresby": {"id": "Meresby", "legacy_id": "Meresby", "kind": "village", "origin": "stated", "site": 61012,
                "xy_km": [22.4, 27.3], "households": 3, "people_planned": 15,
                "home": "home:Meresby", "ring": "ring:Meresby",
                "siting": {"candidates": 40, "rank": 2, "score": 7.1,
                           "musts": {"on lake:meresby-mere": "met"}, "leans": {"rich soil": "rank 5 of 40"}}}
  },
  "parcels": {
    "Meresby/water-1": {"id": "Meresby/water-1", "legacy_id": "Meresby_10", "index": 41, "node": "Meresby", "use": "water",
                        "cover": "water", "n_cells": 9, "size": 9, "body": "lake:meresby-mere", "shore_km": 1.2,
                        "pieces": 1, "natural": {"water": 9}, "origin": "drawn"},
    "Meresby/field-1":  {"id": "Meresby/field-1", "legacy_id": "Meresby_1", "index": 33, "node": "Meresby", "use": "field",
                         "cover": "field", "n_cells": 7, "size": 7, "pieces": 1,
                         "natural": {"oak-ash wood": 6, "alder carr": 1},
                         "derived": {"side": "east", "height": 1, "terrain": "river floodplain", "soil": "clay", "fertility": 1.24},
                         "origin": "drawn"}
  },
  "adjacency": [["Meresby/field-1", "Meresby/water-1", "edge"], ["Meresby/field-1", "Meresby/wood-1", "corner"],
                ["Meresby/pasture-2", "Meresby/waste-1", "none: nearest, 0.45 km"]],
  "areas": {"home:Meresby": {"index": 0, "kind": "home", "node": "Meresby", "n_cells": 131},
            "ring:Meresby": {"index": 1, "kind": "ring", "node": "Meresby", "n_cells": 742},
            "block:3-2": {"index": 14, "kind": "block", "node": "Meresby", "n_cells": 2844}},
  "woods": {"wood:c40112": {"n_cells": 5120, "area_km2": 115.2, "core_km2": 31.0, "interior_km2": 52.2, "edge_km2": 32.0, "kind": "oak-ash wood"}},
  "roads": {"road:Meresby~Northby": {"a": "Meresby", "b": "Northby", "kind": "road", "path": [61012, 61346, "..."],
            "km": 21.4, "hours": 8.3, "days": 1, "terrain": "river valley", "fords": ["ford:c70211"],
            "ends": {"Meresby": {"parcel": "Meresby/pasture-1", "side": "north"}, "Northby": {"parcel": "Northby/built-1", "side": "south"}},
            "stretches": [{"day": 1, "from": 0, "to": 143, "landmarks": ["ford"]}], "origin": "drawn"}}
}
```

A parcel's `cells` are the cells with its `index` in the `parcel` raster; `size` stays the engine's number and equals `n_cells`
(checked). `derived` holds what today's world file carries (side, height, terrain, soil, fertility, ecosystem, band, the `land:`
block), recomputed from cells by one function in `format/`, so no reader keeps its own copy. `natural` is what stood on the
parcel's cells before anyone cleared them.

#### 3.4.2 Siting with must, aim and lean

Working assumption: [[QV-8 Whether a place is stated by its livelihoods|QV-8]] as recommended. A place's statement compiles (02) to: **musts** as cell masks read from land and features
(`on lake:<id>`: within 4 cells of the body; `on big river`: within 4 cells of a class 3 reach; `copper`: a seam within `0.9 x
field_km`; today's `_pin_mask` words, `settle.py:102-159`), **leans** as weights in the candidates' order, and **aims** (a food
share, households) passed on to allocation and holdings, never to the land.

1. Candidates for each place: cells meeting its musts, best score first, keyed, thinned to distinct sites
   (`proto/landfill/fill.py:152-175`).
2. Joint choice with backjumping over places, spacing as a lean that gives to 10 km (`fill.match`, `:177-223`).
3. A place with no candidate: a repair request to the owner of the missing fact (`land.<control point>`, or `land.basin` through
   features), under §3.1.4; else refused by name with the musts in conflict.
4. **A silent fallback is removed:** `settle.lakes` returning any lake when none is large enough (`settle.py:100`) and the soil pin
   dropped at `:187-190` become findings (a lean relaxed, recorded) or refusals (a must).
5. Unstated villages: today's score and spacing, ids from their site cell.

The `sited` variant keeps today's `choose_sites` exactly (byte-identity); `joint` is the fill. Both write the same layer and the
same `siting` record (candidates considered, rank chosen, each must's verdict).

#### 3.4.3 Use of the land, water by body

Allocation stays a nearest-first claim by travel cost (`settle.py:260-337`); what changes:

- **Water is taken by body, not as two cells.** For each water body with cells within `field_km` of the site by the bank (a
  reach, a lake, a sea's coast): the village's water parcel on it is the body's cells that front land the village holds or can
  reach, up to a bank length (`water_bank_km` a parcel, `calibrate`; the audit proposed about a km of bank a parcel), one parcel a
  body, more on a long reach up to the parcel bound. Brooks (class 1) count. Each water parcel carries `body`. This is the audit's
  fault 1 fix and waters_general item 7; it replaces `near_water[:2]` (`settle.py:335-336`, `:397-398`) and the straight-distance
  special case (`:329-334`).
- A lake's parcel is a strip of its shore cells, so a village on a 38 km² lake holds a few hectares of it and points at the whole
  body; the body's stock (06) is sized by the body.
- The order villages claim in stays siting order for `sited`; `joint` claims in rounds (each place its next-nearest cell) so a
  later village is not left the remainder. Not byte-identical; a variant.

#### 3.4.4 Parcels in one piece ([[QV-5 Whether the generator should keep each parcel in one piece|QV-5]])

Working assumption: [[QV-5 Whether the generator should keep each parcel in one piece|QV-5]] as recommended. A parcel is **4-connected** (cells sharing an edge) by construction:

1. Pieces are the 4-connected components of each use.
2. A piece below `parcel_min_cells` is **traded**, never joined across a gap: it takes the use of the neighbouring parcel that
   touches it by an edge, if its ground allows that use; else it is released (unclaimed, and so the ring's).
3. Too many parcels: the smallest piece is merged into an edge-neighbour of the same use; if none, traded as in 2.
4. Too few, or a great field to split: a parcel is split by growing one half breadth-first from its extreme cell to half its size
   and checking the rest is still 4-connected; else the other axis; else it is not split.
5. The check `pieces == 1` on every parcel is a physics check once the variant is on.

Adjacency is derived from cells and typed: `edge`, `corner`, or `none: nearest, <km>` for the link today's code adds so a node's
parcel graph is connected (`settle.py:544-556`). The engine keeps getting a connected graph; a reader can now tell a boundary from
an added link, and c2viz can draw a path where there is no boundary.

Today's behaviour stays as variant `parcels: legacy` for byte-identity, writing honest `pieces` counts.

#### 3.4.5 Both covers kept

- The land keeps `eco_natural` and `cover_natural` (never overwritten).
- Clearing (`ecology.settled`, called at `settle.py:565`) becomes a function `clear(land, sites, setting) -> eco_settled,
  cover_settled, band, km_in`, writing to `places.cells.npz`. Same arithmetic.
- A parcel's cover is its record's `cover`; the cover a road was routed over (parcels painted on the settled cover,
  `roads.cover_map`) is derived by `format.cover_at(places, cells)`, not stored a third time.
- `cleared = eco_natural != eco_settled` is derivable, per cell; a later reader (regrowth, the ecology, c2viz) can tell what was
  cleared.
- **Woods** at day 0: components of `cover_settled == forest`, each a record under `woods` with its band areas (edge, interior,
  core) and commonest kind; wild nodes (`roads.py:150-181`) and areas point at them.

#### 3.4.6 Areas

`wild/areas.py`'s cut, unchanged in rule (home, ring to the nearest site, 8 km blocks), stored: the `area` raster and the records
above, ids by node and block coordinate. The summary each area holds today (cover and ecosystem by km², wetness, texture, river
km, lake km²: `areas.py:77-93`) is derived from the raster and the land by one function and compiled into `wild.land` for today's
engine. Each area lists the bodies it overlaps with the area or length inside it (derived). Contiguity of rings is reported, not
required (a ring split by a lake is two pieces).

#### 3.4.7 Roads

Routing as today (`roads.py:244-355`). Stored: the path as ordered cells, km, hours, days, the fords it uses (feature ids), each
day's stretch as a slice of the path with its landmarks, the end parcels. Stops and wild nodes are nodes with ids from the road or
the site cell. A stated link (`{from, to, days}`) is a constraint checked on the stored hours (a must refuses, an aim reports).

#### 3.4.8 What c2viz needs, and drops

| c2viz today | With these layers |
|---|---|
| `ground.fit` re-fits parcels to cells (`ground.py:60-143`) | reads the `parcel` raster; a mismatch is impossible by construction and checked at build |
| `_rivers` rebuilds river lines from `acc` (`:154-187`) | reads each reach's ordered cells, class, width |
| `_roads` re-runs the road rule (`:189-264`) | reads each road's path |
| [[OV-5 c2viz a generated world's river claims its own ground close up|OV-5]]'s pixel reassignment (river claims its ground; cut-off pieces to the wild) | not needed: a river's cells are the reach's, a parcel is one piece on its own cells ([[OV-8 c2viz draw a generated world's river on its own cells and drop…|OV-8]]'s first half) |
| invented plans for hand-made worlds | unchanged: no land is "no land", said in the manifest |

Per CLAUDE.md ("visuals are drawn from the engine"): c2viz shows these layers at the grain they hold; a lake's shore is its cells'
edge, and anything finer stays a named presentation choice.

#### 3.4.9 Checks, levers, events

| Check | Kind | Rule |
|---|---|---|
| each cell in at most one parcel and one area; areas cover all land | physics | on the rasters |
| a parcel is one piece | physics (variant on) / reported (legacy) | §3.4.4 |
| `size == n_cells`; `derived` recomputes | physics | |
| a parcel's use fits its ground | physics | the allocator's own tests (`V.FIELD_OK`, `BUILT_OK`), re-read from cells |
| every water parcel points at a body its cells are in | physics | |
| every must of a place is met, **read from its parcels and bodies** | physics | never from the siting mask (the 8 Dec audit) |
| a village with water in reach holds some | design | counts the audit's 19 of 72 villages with none |
| every node reachable; a stated link's days | physics; must or aim | |
| settlements placed, parcels a node, wood share against target | design | today's |

Levers: `another_site(place)`, `recut(place, use, bound)`, `water_parcel(place, body)`, `road(a, b)`, `relax(lean)`. Events:
`settlement.sited` (per place: candidates, rank, musts, leans relaxed); `settlement.fallback` (every lean that gave, by how much);
`settlement.allocated` (per place and use: wanted, got, the bound that stopped it); `settlement.traded` (pieces traded or
released); `settlement.link_added` (the non-touching adjacency links); `settlement.roads` (per road: hours, days, fords);
`settlement.check`.

## 4. From today to the design

Each step is one or two work items. "Identical" = every compiled `world.yaml` of the golden statements is byte-identical to today's,
after the determinism fix ([[L-1 Signs of slow change on long journeys|L-1]]), which is the precondition for the word to mean anything.

| # | Step | Compiled worlds | If not identical, how shown |
|---|---|---|---|
| 1 | `write.py:82` tie fixed (sorted before `max`) | **changes** where a tie fell the other way | the determinism test's before and after list; one parcel in `ladder_b13` (proposal §12) |
| 2 | The land saves every field of §3.1.2 that exists today (`recv`, `depth`, `near_river`, `ore`, `wild`, `rain_mm`, `lake_ok`, `laid`, `_sys`), `float32` and codes, plus `surface_m`, `hollow_m`, `channel_m`, `discharge_m3s`, `stream` | identical (the cells file grows; nothing reads the new fields yet) | |
| 3 | `eco_natural`, `cover_natural` copied before clearing; clearing writes to its own arrays | identical | |
| 4 | Features derived read-only from today's land: seas, lakes, rivers, reaches, fens, coasts, springs, seams, fords, with `legacy_id` | identical (`wild.land.waters` still compiled by today's rule from the legacy ids) | |
| 5 | `places.json` and rasters written from today's `settle`, `roads`, `areas` output; honest `pieces` and adjacency types; paths and fords kept | identical | |
| 6 | New ids everywhere inside the layers; the compile maps to `legacy_id` | identical | |
| 7 | `climate.json`; no-land positions computed once and stored | identical (the engine does not read it yet) | |
| 8 | Land stage wrapped as steps L.a to L.f; `checks` read `surface_m`; "standing water is water" check | identical; **new findings** where today's lake mask and final surface disagree | each as a finding in the report ([[DV-4 A failed check is evidence|DV-4]]), not a refusal at first |
| 9 | `h_m` under a natural lake becomes its bed (the pre-breach ground), `surface_m` its level | identical if the compile reads `surface_m` where it read `h` for water (to verify: `_land`'s `elevation` on water parcels, `write.py:79`) | a diff of the compiled worlds; if any parcel's elevation moves, listed |
| 10 | The stated lake: `plan_basin`, step L.d, the features check | **changes only worlds that state a lake** | the lake's record and the creation record |
| 11 | Water by body (§3.4.3) | **changes** every generated world with water in reach | a report per golden world: water parcels before and after, by body; the audit's fault 1 measure |
| 12 | Parcels in one piece (§3.4.4) | **changes** most generated worlds | pieces per parcel before and after; golden hashes bumped with the reason |
| 13 | Joint siting with must, aim, lean | **changes** worlds that state places | the siting record |
| 14 | Natural lakes through the planner (§3.2.5) | **changes** worlds with lakes | lake counts and sizes by system against sourced expectations |
| 15 | c2viz reads the layers; `fit`, `_rivers`, `_roads` and the pixel reassignment removed | n/a | picture diffs on golden worlds |

Steps 2 to 8 are safe to build at once. Steps 11 to 14 each remake worlds and should each be one release of the generator
(world_as_built.md §2.4).

## 5. Tests and acceptance

Written before the build. No threshold below was chosen to pass a world; where a number is a bound it is a measured percentile or
a stated physical rule, and held-out seeds are named.

**Worlds:** the 18 configurations x seeds 1 to 3 as the working set; seeds 9 to 12 **held out** (not used by this document's
prototype or by any builder until the acceptance run); the twelve calibration worlds; `twin_bays_gen`, `ladder_b13_gen` as golden
statements.

| Test | Passes when |
|---|---|
| T1 determinism | each golden statement built twice in fresh processes under three `PYTHONHASHSEED`s gives identical bytes in every layer |
| T2 the land round-trips | a `LandLayer` read from disk feeds `settle`, `roads`, `areas`, `_land` and gives the same compiled world as the in-memory one |
| T3 declared reads | every field of §3.1.2 has a reader named in a stage's declared inputs; no stage reads a field outside its declaration (03's test) |
| T4 identity (steps 2 to 9) | compiled worlds byte-identical on the working set |
| T5 standing water | "standing water is water" holds on the working set, or each failure is a recorded finding with its cells |
| T6 bodies | every water cell in one body; facts recompute; `down` chains end; discharge continuous: on the working set and the held-out seeds |
| T7 one river, one name | `water/runs`'s river is one `river` record through its three villages |
| T8 the lake, anchored | on seeds 9 to 12 (held out from the prototype too), for areas 1, 3 and 10 km² at each default village site: every plan that the planner returns passes the features check (area in band, one outlet at the sill, no capture, banks); and the **share of cases planned within the relief bound is reported, with every refusal named**. Passing means the check and the planner agree and nothing is silent; the share itself is a finding about the land model, not a threshold |
| T9 the lake, free | the same with no `near`: a plan within the bound on every held-out land that has a stream of the catchment, or a named refusal |
| T10 the lake's locality | height changes only on the plan's cells and its notch; river classes outside the lake and its outlet stream unchanged in at least the share measured by the prototype's 10th percentile |
| T11 the calibration mere | the lake-country calibration world states its mere as an outcome and gets it on both of its seeds with no seed replaced (today the maker refuses seeds whose mere fails: [[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]]'s notes) |
| T12 parcels | with the variant on, `pieces == 1` for every parcel on working and held-out seeds; parcel counts within `parcels` bounds or a finding |
| T13 musts from parcels | for the five stated worlds of the fill's battery, every must is read from parcels and bodies; the count met is reported beside the audit's 43 of 72 |
| T14 water by body | on the calibration suite's 72 villages, the number with water in reach and no water parcel is reported (19 today) and each remaining case named |
| T15 climate | a node's `rain_mm`, `temp_c` equal its cells' means; a hand-made world's stored positions equal `climate._positions` on the same roads, and the engine's weather for it is byte-identical over 40 days |
| T16 c2viz | on golden worlds, c2viz draws from the layers with `fit` reporting nothing to fit (then `fit` is deleted) |

## 6. Open questions

| # | Question | Recommended default | Waits on |
|---|---|---|---|
| 1 | A reach cut from the river (here) or from the village's home and ring ([[D2-222 The environment's places|D2-222]] as built)? | from the river, at confluences and 8 km; areas and parcels point at it | Zach (it re-reads [[D2-222 The environment's places|D2-222]] and [[D2-229 One fish stock per water body|D2-229]]'s "per reach"); 37.4 for the stock's grain (06) |
| 2 | How much ground a stated lake may cut (`relief_max_m`) | the breach's own bound, 6 m; 0 if [[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]] is refused (kept hollows only) | [[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]]; the prototype's table shows what each bound costs |
| 3 | River classes on discharge (m³/s) in place of rain-weighted area | keep `acc_km2` thresholds until a calibration pass; store both | [[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]]'s rerun |
| 4 | Stated lake before or after floodplains | after (as prototyped): the floor is the land people see; a lake then sits in the valley floor | none; revisit if T10 fails |
| 5 | A lake that needs no outlet stream (a tarn with a small catchment) | not offered: `catch_ratio` 3 keeps an inflow; a smaller tarn is a later word | calibration against real tarns |
| 6 | Woods in features or in places | potential in land, standing woods in places (§3.2.3) | Zach, with decision 3 |
| 7 | Whether the climate stage should exist apart from settlement (it only aggregates) | keep it: it is where a hand world's climate is given, and where [[Q-56 How the weather should follow each place's climate from the generated…|Q-56]]'s region parameters will be derived | [[Q-56 How the weather should follow each place's climate from the generated…|Q-56]] |
| 8 | Parcel ids under a re-cut (`<node>/<use>-<n>` renumbers within one use) | accept; runs name parcels of a built world, which never changes | 01's id rule; world_as_built open question 2 |
| 9 | Where rasters live and their form (label arrays against cell lists) | rasters for partitions, lists for lines (§3.0) | 01 |
| 10 | Does a village on a lake hold a strip of shore (here) or may it act on the whole body from the shore (decision 7)? | a strip that points at the body; acting on the body from any place that reaches it is 06's | decision 7 |
| 11 | The banks rule's bound (`bank_low_max` 0.25) and the notch (0.3 m) | as prototyped, marked `calibrate`; report the open-shore share on every lake | a look at the pictures by Zach (c2viz) |

## 7. Work items

Owner sessions per 00_frame (37.2 land and generator stages; 37.4 engine and ecology; c2viz orchestrator and people seam). F, S, O,
E = items of documents 01, 02, 03, 06 (numbers theirs; named here by content).

| # | Goal | Files | Size | Owner | Depends on | Acceptance |
|---|---|---|---|---|---|---|
| [[L-1 Signs of slow change on long journeys|L-1]] | Fix the hash-order tie; determinism test over all generated statements | `landgen/write.py:82`; `tests/` | S | 37.2 | none | T1 |
| [[L-2 Scavengers, with wild animals that attack herds and hunters and are…|L-2]] | The land saves every field of §3.1.2 (existing ones and `surface_m`, `hollow_m`, `channel_m`, `stream`), `float32` and codes, with `land.json` | `landgen/physical.py`, `write.py`; `format/` | M | 37.2 | F (the land layer's fields) | T2, T4 |
| [[L-3 (Closed 2 Nov|L-3]] | `discharge_m3s` | `landgen/physical.py` | S | 37.2 | [[L-2 Scavengers, with wild animals that attack herds and hunters and are…|L-2]] | sums to rain less evaporation over each catchment within 1% |
| [[L-4 Wind direction|L-4]] | Natural cover kept; clearing as a function writing its own arrays | `landgen/ecology.py`, `settle.py:565` | S | 37.2 | [[L-2 Scavengers, with wild animals that attack herds and hunters and are…|L-2]] | T4; `eco_natural` differs from `eco_settled` exactly on cleared cells |
| [[L-5 Building on landmarks|L-5]] | The land as steps L.a to L.f with one frozen layer; checks read `surface_m`; "standing water is water" | `gen/stages/land.py`, `landgen/physical.py`, `write.py:602-617` | M | 37.2 | [[L-2 Scavengers, with wild animals that attack herds and hunters and are…|L-2]], O (stage contract) | T4, T5 |
| [[L-6 Overlapping fuse events in depth|L-6]] | Features, derived: seas, coasts, lakes, rivers, reaches, fens, springs, seams, fords, with ids, `legacy_id`, the `body` raster | `gen/stages/features.py`; `wild/areas.py:135-181` (reads the layer) | M | 37.2 | [[L-2 Scavengers, with wild animals that attack herds and hunters and are…|L-2]], [[L-3 (Closed 2 Nov|L-3]], F (features fields) | T6, T7, T4 |
| [[L-7 Waiting on a road for camps, tolls, patrols and ambushes|L-7]] | `plan_basin` and its check, from the prototype, with its measures in the creation record | `gen/stages/features.py`; `proto/lake/` | M | 37.2 | [[L-6 Overlapping fuse events in depth|L-6]], S (the lake statement) | T8, T9 on held-out seeds |
| [[L-8 Herds wandering onto edges|L-8]] | Step L.d (the cut, the notch, the bed) and the `land.basin` repair | `gen/stages/land.py` | M | 37.2 | [[L-5 Building on landmarks|L-5]], [[L-7 Waiting on a road for camps, tolls, patrols and ambushes|L-7]], O (repair routing) | T8, T10, T11 |
| [[L-9 Disease (mortality, the sick, immunity, nursing, a healer)|L-9]] | A lake's bed under a natural lake (`h_m` the bed, `surface_m` the level) | `landgen/physical.py:174-184`, `:302-303`; `write.py:66-87` | S | 37.2 | [[L-5 Building on landmarks|L-5]] | T4 or a listed diff; depth and volume non-null on every lake |
| [[L-10 Irrigation|L-10]] | Control points as the land's `repair`, with outcome checks and the [[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]] gate | `gen/stages/land.py`; from `proto/landfill/fill.py:282-358` | M | 37.2 | [[L-5 Building on landmarks|L-5]], O, [[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]] | the fill's battery re-run through the stage; each refusal named |
| [[L-11 Fences, hedges and walls for herds|L-11]] | `places.json` and rasters from today's output: nodes, parcels with cells, areas, roads with paths, typed adjacency, honest `pieces` | `gen/stages/settlement.py`; `landgen/settle.py`, `roads.py`, `wild/areas.py` | M | 37.2 | [[L-4 Wind direction|L-4]], [[L-6 Overlapping fuse events in depth|L-6]], F (places fields) | T4; rasters agree with `n_cells` |
| [[L-12 (Closed 2 Nov|L-12]] | Natural lakes through the planner, sized by system from a sourced table | `gen/stages/land.py`, `defs/` | M | 37.2 | [[L-8 Herds wandering onto edges|L-8]], [[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]]'s audit decision | counts and sizes by system against sourced ranges, both calibration seeds |
| [[L-13 Economy options kept out of the first worlds|L-13]] | Stable ids in all three layers; compile maps to legacy ids | `format/ids.py`, the three stages | M | 37.2 with c2viz | [[L-6 Overlapping fuse events in depth|L-6]], [[L-11 Fences, hedges and walls for herds|L-11]], F (id rule) | T4; a land-preserving edit to one place renames no other place's parcels |
| [[L-14 Clothing|L-14]] | Water by body (replaces `near_water[:2]`) | `landgen/settle.py:328-336`, `:394-398` | M | 37.2 | [[L-6 Overlapping fuse events in depth|L-6]], [[L-11 Fences, hedges and walls for herds|L-11]] | T14; every water parcel has `body` |
| [[L-15 Hiding in a building|L-15]] | Parcels in one piece: trade, split and merge rules; the check | `landgen/settle.py:420-559` | M | 37.2 | [[L-11 Fences, hedges and walls for herds|L-11]], [[QV-5 Whether the generator should keep each parcel in one piece|QV-5]] | T12 |
| [[L-16 Reflexes, fallbacks and policies as standing orders|L-16]] | Siting with must, aim, lean (joint, backjumping); no silent fallback | `gen/stages/settlement.py`; from `proto/landfill/fill.py:152-223`; `settle.py:92-100`, `:187-190` | L | 37.2 | [[L-10 Irrigation|L-10]], [[L-11 Fences, hedges and walls for herds|L-11]], S (places), [[QV-8 Whether a place is stated by its livelihoods|QV-8]] | T13 |
| [[L-17 Aims (cybertron 1's goals, edited)|L-17]] | `climate.json`: region, node and area profiles; no-land positions stored | `gen/stages/climate.py`; `landgen/write.py:353-360` | S | 37.2 | [[L-11 Fences, hedges and walls for herds|L-11]] | T15 (generator half) |
| [[L-18 An institution's stamp on coin|L-18]] | The engine reads `climate.json` (positions, heights; then [[D2-220 The weather takes each place's climate from the generated land|D2-220]]'s profile) | `engine/climate.py:50-115` | M | 37.4 | [[L-17 Aims (cybertron 1's goals, edited)|L-17]], E (the load) | T15; [[D2-220 The weather takes each place's climate from the generated land|D2-220]]'s three tests |
| [[L-19 Further verb modifiers (going quietly, working carefully)|L-19]] | c2viz reads features and places; `fit`, `_rivers`, `_roads` and the pixel reassignment removed | `c2viz/ground.py`, `c2viz/geom.js`, `c2viz/ENGINE.md` | M | c2viz | [[L-6 Overlapping fuse events in depth|L-6]], [[L-11 Fences, hedges and walls for herds|L-11]], [[L-15 Hiding in a building|L-15]] | T16; [[OV-8 c2viz draw a generated world's river on its own cells and drop…|OV-8]] closed |
| [[L-20 The catalogue's later kinds|L-20]] | The generator's range report for these layers (lake share, river km by class, water parcels, pieces, musts met) over working seeds | `tools/` or `gen/report.py` | S | 37.2 | [[L-6 Overlapping fuse events in depth|L-6]], [[L-11 Fences, hedges and walls for herds|L-11]] | the report is written by one command and committed with each generator release |

## Note to the integrator

**The three weakest points.**

1. **The stated lake is not solved for every place.** The prototype (1,293 anchored and 324 free cases on seeds never used
   in writing it) sets the area every time and verifies it by the land's own flood, but a lake within 2 km of a *given* site passes
   every check within a 6 m cut only 59 to 70% of the time; the rest are named refusals. The design leans on planning the lake
   first and siting the place on it (works on 105 to 107 of 108 lands), which is untested end to end: I never sited a village after
   cutting a lake, never tried a second candidate, and never looked at a picture of one. The banks rule (0.25) and the catchment
   ratio (3) are unsourced first values that filter candidates. The shapes are likely stringy and shallow.
2. **Reaches cut from the river change what [[D2-222 The environment's places|D2-222]] built** (a reach per village's home and ring). I think the hydrological cut is
   right (the features stage runs before any village exists, and one river then has one name), but it moves the grain of the fish
   stock, which is 06's and 37.4's, and it re-reads a decision. Open question 1 must go to Zach, not be taken by default.
3. **Byte-identity through steps 5, 6 and 9 is asserted, not shown.** The compile from `places.json` back to today's `world.yaml`
   (legacy ids, parcel order, `adj` lists, `wild.land`'s `a{i}` order and its float rounding) is where it will break. I did not
   build any of it. Step 9 (a lake's bed) touches `_land`'s `elevation` for water parcels and may move numbers.

**Every place I had to guess.**

- **Field names** in §3.1.2 and the JSON shapes: proposals to 01, not checked against it (it did not exist when this was written).
- **Rasters against lists** for cell groupings (§3.0): my choice for size; 01 may decide otherwise.
- **The id forms** (`lake:c<cell>`, `<node>/<use>-<n>`, `block:<bx>-<by>`): guesses at "stable under unrelated changes".
- **The statement's keys** for a lake (`area_km2`, `near`, `within_km`, `depth`) and "about" = 0.75 to 1.33: guesses for 02.
- **Climate after settlement:** I assumed the orchestrator's plan order is free (the proposal says it "does not assume" it).
- **The no-land rule** stores today's invented positions; I assumed decision 4's recommended branch.
- **`catch_ratio` 3, `bank_low_max` 0.25, notch 0.3 m, the bed profile (0.5 m, then 1 m a cell), the mere and lake depths:**
  first values, none sourced; the first two filter candidates and so move the prototype's numbers.
- **`reach_max_km` and `coast_max_km` at 8 km**, `water_bank_km`, `parcel_min_cells`: placeholders.
- **The fen as a water body** is defined by a wetness cut I took from `ecology.py:89`; waters_general asks for fens as bodies and
  does not say how they are bounded.
- **`discharge_m3s`** from `rain_mm - et_mm`: the evaporation rule is `physical.py:328`'s, used there only for wetness; whether it
  is good enough for discharge is unchecked.
- **Not read in full:** `names.py` past line 40, `landgen/economy.py`, `gates.py`, `vocab.py`'s configurations, `c2viz/geom.js`
  ([[OV-5 c2viz a generated world's river claims its own ground close up|OV-5]]'s code; I rely on the item's own description), `engine/waters.py` beyond `seed` and `link`.
- **Cited, not re-measured:** [[QV-5 Whether the generator should keep each parcel in one piece|QV-5]]'s sixth and third; research 01's 102 of 131 cells; the audit's lake sizes and 19 of 72 villages;
  the fill's locality medians; 130 of 173 worlds without land.
- **Not measured:** whether today's floodplain step lowers lake cells (§2.1); the lake planner on a land with stated places (all
  my lands had no statement); the planner's effect on downstream river classes beyond the discharge ratio at the sill; anything
  about steps 11 to 14's effect on capacity.
