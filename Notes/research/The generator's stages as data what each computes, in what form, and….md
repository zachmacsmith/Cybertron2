---
id: docs/review/37_growth/02zzzq_pipeline/research/01_generator_stages_fable.md
kind: note
updated: "2026-12-08"
---
# The generator's stages as data: what each computes, in what form, and what survives (8 Dec 2026)

*note · `docs/review/37_growth/02zzzq_pipeline/research/01_generator_stages_fable.md`*


Research for [[WV-6 The generator redesign|WV-6]] (the generator redesign), topic 1 of 5, read by Fable. Read-only. Line numbers as of `d53c8a72`. One generation
was run to measure (twin_bays_gen, seed 7, no people; script and output under
`/tmp/claude-0/s/621884077516/scratchpad/research/`: `gen1.py`, `tb.yaml`, `tb.cells.npz`, `tb.report.json`). Claims marked
**inferred** were reasoned from the code, not run.

## 0. The findings that matter most

1. **The world is stored three times at three grains, and no copy is the source of the others once written.** The cells
   (`.cells.npz`, 150 m), the parcels (`nodes:` in the YAML) and the wild areas (`wild.land` in the YAML) are each cut from the
   in-memory `Land` during one call and then live apart. The engine reads the second and third and never the first
   (`engine/run.py:863-866`: "The engine itself does not read it yet"). Nothing ties them afterwards: in the committed
   `nutrition/eelmouth.yaml` parcel `Eelmouth_10` is in no cell of the cells file beside it, and `Eelmouth_5` and `Eelmouth_7` have
   sizes 2 and 3 against one cell each (measured). Patching scripts edit the YAML only.
2. **Parcels hold 0.15% of the land.** In the measured world 131 of 87,080 land cells are in any parcel (2.9 km² of 1,959 km²).
   A village is 24 to 32 cells; a wild node is 4 to 8 cells standing for a wild area of tens of km² (`roads.py:168`). Everything
   else reaches the engine only as `wild.land`'s 63 areas (7 home, 7 ring, 49 blocks of 8 km), and only when the wild pack is on.
   A world without that pack runs on the 0.15%.
3. **Water is the clearest loss.** A settlement gets at most two water cells (`settle.py:335-336`, `:397-398`), each its own
   one-cell parcel. In `water/lake.yaml` a lake of 37.96 km² (`wild.land.waters["lake:L1"].km2`) is two parcels of size 1; its fish
   are a number a script computed from the lake's area in the home and ring (7,500 × 1.2825 km² = 9,619) and wrote onto one parcel,
   which `waters.seed` then sums back into a body (`engine/waters.py:37-45`). A river is not an entity at all: in `water/runs.yaml`
   one large river is "the Brook" at Highpool, "the Wen" at Middleham and "the Dove" at Lowstrand, because river names are drawn per
   node (`write.py:305`), and every village's last water parcel says `down: out`, because `_down` only knows the node's own water
   cells (`write.py:309`, `:90-105`).
4. **The generated world does not carry its own statement.** `generate:` is dropped from the output (`write.py:430`); what remains
   is `generated: {by, seed, configuration}` (`:431`). Features, places, pins, requires and overridden defaults live only in a
   `_gen.yaml` beside it (ladder) or in a Python script (the water, peoples, nutrition worlds). The report's `pins` and `generated`
   fields, meant to say which values were pinned and which made, are created empty and never filled (`write.py:269`; `pins: {}`,
   `generated: []` in every committed report).
5. **A world file mixes author intent, generated state and run settings in one flat table with no marking**, and has no schema or
   version, while the engine's state has both (`engine/schema.py:17`, `WORLD_SCHEMA = 15`). Model names are written into each
   generated person (`generate.py:410-414`).
6. **Stage boundaries are implicit.** One `Land` object is mutated by three modules; seven of its fields are attached after
   construction and guarded with `getattr`; one `world` dict is written, overwritten and popped across four stages; pass 2 of the
   people build takes its inputs out of pass 1's check report (`write.py:251-257`). Fourteen `Land` fields that later stages or
   re-entry would need are not saved (§2.2).
7. **"Every layer can be set by hand" ([[D4-22 The landscape is generated physical-first|D4-22]]) is not true of the code.** `spec/world/generation.md` says "Any layer given in the
   world file is kept and the rest filled in". `write.py:432-435` overwrites `nodes`, `roads`, `buildings`, `herds` whatever the file
   gave; there is no loader for a `Land`. A layer can be steered only through pins.

## 1. The stages as data

`write._generate` (`write.py:262-498`) runs all of them in one function. "Kept" means written to one of the three files.

| Stage | Internal form | Reads | Makes | Kept | Dropped | Recomputed later by |
|---|---|---|---|---|---|---|
| Settings | `conf`: `vocab.DEFAULTS` + `generate:` keys (`write.py:34-37`), plus `_people`, `_names` (`:265-266`); `settings`: file over `base:` (`:40-47`) | the spec | two dicts | none of `conf`; `settings` keys stay in the YAML | every default and override | `load_spec` merges `base:` again at run (`world.py:110-114`) |
| Grid | `Grid` dataclass: jittered square grid, `x`, `y` in km, `[row, col]`, row 0 south (`field.py:20-55`) | seed, size, spacing | 334 × 334 for 50 km | `x`, `y` | `km`, `size_km`, seed (in no file but the report's seed) | |
| Macro shapes | list of primitive dicts in window fractions (`macro.py:244-257`), with three added from place-pin words (`write.py:276-283`); `compose` returns `mf`, a dict of 14 fields (`macro.py:239-241`) | `conf`, `places` | bent coordinates, land mask, height to add, texture belts, wild preference, wet and moist boosts, systems, `lake_ok`, `laid_lake`, rivers as polylines, anchors | anchors (report) | all the fields; the primitives themselves; the three added shapes | |
| Physical land | numpy arrays; `mf` mutated in passing (`physical.py:66`, `:137`); returns `Land` (`:20-52`, `:355-369`) | `conf`, grid, `mf` | height (carved, breached, floored), sea, lake, slope, temp, moist, `acc`, `recv`, river class, spring, wet, texture, depth, fertility, `f`, `near_river`, `c`, ore, terrain, system | 17 of them (§2.2) | the filled surface `Z` and the flood order (locals); `recv`, depth, `near_river`, ore, wild, `rain_mm`, `lake_ok`, `laid`, `_sys` | rivers as lines by c2viz from `acc` (`c2viz/ground.py:9-10`) |
| Ecology, natural | `L.eco`, `L.cover`, `L.band` strings per cell (`ecology.py:72-114`) | `L` | potential ecosystem | no | overwritten in place by the next stage | |
| Siting | score array; list of `(key, (row, col))` (`settle.py:72-88`, `:162-230`) | `L`, `conf`, pins | sites | site as `xy` on the node and `site_km` in the report | the score, the pin masks, why a site won, which pins fell back | |
| Ecology, settled | `L.eco`, `L.cover`, `L.band`, `L.km_in`, `L.wood_target`, `L.wood_share` set in place (`ecology.py:128-196`), called from inside `settle` (`settle.py:565`) | `L`, sites | clearing by settled age; wood depth | `eco`, `cover`, `band` | which cells were cleared; `km_in` | |
| Allocation | `{cell: use}` per settlement; shared `claimed` mask (`settle.py:260-337`, `:566-597`) | `L`, `conf`, `base` (calendar only), pin | built, mine, field, meadow, pasture, wood, waste, water cells | no (only through parcels) | the travel cost to each cell; `plots_wanted`, `wood_wanted` go to the report's targets | capacity, four more times (survey §0.2) |
| Parcels | `Parcel` dataclass with `cells` list (`settle.py:27-43`, `:420-559`) | `{cell: use}`, `L` | connected groups merged and split to 6-15 a node; cover, side, height, terrain, soil, fertility, eco, band, facts, adjacency | YAML parcel entry; `place` array | `facts` (slope, wet, height, lake, spring: only via the description text), `use`, shape | default grass, trees by kind (`world.py:147`, `:156-160`) |
| Roads, stops, wild nodes | hours grid; Dijkstra per node; paths as cell lists (`roads.py:244-355`) | `L`, parcels, `conf` | cover with parcels painted in (`:20-26`), fords, edges, stops, wild nodes, landmarks, hidden ways | `[a, b, days, {terrain, way, ends, stretches}]` | the paths, hours, lengths, fords (`:355` returns them; `write.py:495-496` keeps only road cells, in `_picture`, which `write` strips, `:726`) | c2viz re-runs the road rule to draw them (`c2viz/ground.py:7-8`); `peoplegen/world.py:52-60` re-derives road days |
| Names | `Namer` keyed by seed (`names.py`); `_place_facts` (`write.py:227-241`) | `L`, roads, parcels | node, parcel and river names | names | the facts a name was chosen from | |
| World form | `nodes` dict (`write.py:304-361`) | parcels, `L` | resources by `PER_UNIT` × size (`:108-129`), `land:` (`:66-87`), text | YAML | | |
| Households, holdings | `lines`, `buildings`, `herds`; `holder`, `crop` set on parcels (`:363-429`) | settlements, roads | fixed trades, houses, cattle, first field in barley | YAML (`lines` only until the people exist: popped `:467`) | | beds and stores, twice more (`generate.py:470-477`, `write.py:475-479`) |
| Wild summary | `wild.areas.build(L, nodes, km)` (`write.py:436-437`; `wild/areas.py:27-132`) | `L` incl. `recv`, parcels | areas (home, ring, block), links, `down`, `home`, `waters` | YAML `wild.land` (51% of the measured file) | the label grid (which cell is in which area) | |
| Checks | `checks()` builds a `World` with no agents (`write.py:602-673`) | `L`, world, settings | report rows | report | | the run gate; `capacity/model` at day 0 |
| People | `GEN.build(merged dict, seed)` (`write.py:463`): forward `tree_forward` or backward `peoplegen.world.build`, both through `spec_from_tree` (`generate.py:201-209`, `:269`) | `lines`, `buildings`, `nodes`, `roads`, `bounds`, `sim`, `lifespan`, `calendar`, `cast`; no land | `agents`, `tree`, `history` | YAML | `lines`, `bounds`, `sim` (`:467-469`) | |
| After people | `_seed_ways`, capacity again, beds and stock, `economy.check` (`:473-487`) | world dict | `ways`, `places` on agents | YAML, report | | |
| Predators | a full `World` with history (`:501-517`) | world, settings | a report row | report | | |
| Write | `yaml.safe_dump`, `np.savez_compressed`, `json.dump` (`:718-731`) | | three files and a picture | | every report key starting `_` (`:726`) | |

With `--people` the whole table runs twice (`write.py:250-259`); the land of pass 1 is identical to pass 2's (nothing before
siting depends on the people) and is discarded.

## 2. What is written

### 2.1 The world YAML

Top-level keys of real worlds (`ladder/ladder_b13.yaml`, `water/lake.yaml`, `water/runs.yaml`, `nutrition/eelmouth.yaml`,
`peoples/w4.yaml`, `wide_s7.yaml`, `wenbridge.yaml`), classed by who writes them. The file itself gives no sign of the class.

| Class | Keys | Notes |
|---|---|---|
| Statement (author's) | `name`, `calendar`, `lifespan`, `children`, `climate`, `packs`, `peoples`, `customs`, `incidents`, `cold_days` | kept as written (`write.py:430`) |
| Statement, dropped on generation | `generate:` (seed, configuration, features, places, require, allow, warn_only, defaults) | only in `_gen.yaml` or a script |
| Generated land | `nodes` (with `parcels`), `roads`, `wild.land` | |
| Generated society | `buildings`, `herds`, `claims`, `agents`, `tree`, `history`; `lines`, `bounds`, `sim` when no people were built | `lines`/`bounds`/`sim` are generator inputs left in the file (`:444-448`) |
| Provenance | `generated` | two shapes: landgen `{by, seed, configuration, people}` (`:431`, `:466`); `engine.generate` on a hand base `{seed, try}` (`wide_s7.yaml`). `run.keep_land` and c2viz read `generated.cells` (`run.py:873`, `c2viz/ground.py:40`), which nothing writes |
| Run settings | `days`, `seed`, `cast`, `household_models`, `llm`, `view`, `evening`, `tags`, `ages`, `bot_travel`, `bot_reap`, `prompt`, `learning`, `memory`, `skills`, `runs_set_nights` | and `model` on every agent |

`seed` is three things: the run's seed, the generator's default seed (`write.py:267`) and, unless `generate.seed` differs, the
people's seed (`:463`).

A node keeps `name`, `text`, `parcels`, `unexplored`, `xy`, `elevation`, `rain_mm` (`write.py:353-360`). A parcel keeps `name`,
`cover`, `size`, `side`, `height`, `text`, `adj`, `fertility` (fields), `state` (resources `{K, S, r}`, `wood.kind`, `crop`,
`last_crop`, `seam`, `quarry`, `brine`), `terrain`, `soil`, `ecosystem`, `depth` (a wood's band), `holder`, `spring`, and `land`
(`elevation`, `exposure`, `texture`, `held_mm`, `drain_rate`, `depth`, `base_fertility`, `position`, `rain_factor`, `sea_km`,
`river`, `down`, `water_body`) (`:316-343`, `:66-87`, `:438-442`).

Of these the engine takes `xy`, `elevation` and `rain_mm` straight from the spec at run time, not from state (`climate.py:55-57`,
`:70-72`, `:113-115`); it drops `terrain`, `soil`, `depth` and `spring` ("data for stage 2; the engine ignores them now",
`write.py:324`); and keeps `ecosystem` only with the wild pack (`world.py:168-169`).

### 2.2 `.cells.npz`

23 arrays (`write.py:490-494`): `x`, `y`, `h`, `sea`, `lake`, `slope`, `temp`, `moist`, `acc`, `river`, `spring`, `wet`, `tex`,
`fert`, `f`, `c`, `terrain`, `terrain_names`, `cover`, `eco`, `band`, `system`, `place`. Measured: 6.8 MB for 334 × 334, floats as
float64 and five fields as fixed-width strings.

Not saved though on the `Land` (measured by comparing `vars(L)` with the file): `recv`, `depth`, `near_river`, `wild`, `ore`,
`anchors`, `rivers`, `lake_ok`, `rain_mm`, `laid`, `_sys`, `km_in`, `wood_target`, `wood_share`; nor the grid's `km`, the seed or
`conf`. So a `Land` cannot be rebuilt from its file: `_land` needs `depth`, `near_river`, `rain_mm`, `recv`
(`write.py:73-78`, `:95`); `wild.areas.build` needs `recv` (`areas.py:113`); allocation needs `ore` (`settle.py:305`); clearing
needs `_sys` (`ecology.py:134`); `on: lake` pins need the anchors. The file holds the downhill result (`acc`) but not the graph
(`recv`) that made it.

`cover` in the file is the land after clearing and before parcels: 102 of the 131 parcel cells measured have a cell cover that
is not their parcel's (every built, field, managed-wood, water and rock cell). `place` is the only link from a cell to a parcel.
The cover the roads were routed over (`roads.cover_map`) is in no file.

The files are git-ignored for the water, nutrition and calibration worlds (`.gitignore`: "the fine land is remade exactly from
the seed") and absent for the ladder worlds; `c2viz/land.py` has a `remake` command that checks out the commit that wrote a world
and re-runs its maker to get the cells back. [[D2-208 The world keeps the land it runs on|D2-208]] (10 Nov) decided the opposite: "a run is reproduced from what it kept, never
by regenerating" (`spec/world/generation.md`).

### 2.3 `.report.json`

`seed`, `pins` (empty), `targets`, `checks`, `generated` (empty), `deviations`, `descriptions`, `nodes` (name, kind, `site_km`,
parcel count), `anchors`, `refused` (`write.py:269`, `:450-460`), plus whatever a script adds (`water_stocks`, `fuel`, `fishers`,
`design`, `craft_gates` in `water/lake.report.json`). The name is not reserved: `nutrition/eelmouth.report.json` holds only
`{fill, gate}`, written by `make_eelmouth.py:121`, and `run.keep_land` tells a generator's report from a script's by testing for
a `nodes` key (`run.py:879-880`).

## 3. What is lost at each boundary

**Shapes → cells.** The primitives are gone after `compose`; the anchors keep the points the file drew, not where the river was
carved (it meanders, `macro.py:230`). `make_water_worlds.river_sites` therefore runs a whole land generation first, reads the
class-3 river cells out of the cells, and pins the villages to them for the real run (`make_water_worlds.py:431-459`). That is a
stage needing what an earlier one computed and did not keep in a form a pin can name.

**Physics → covers and terrains.**
- Flow: `acc` and `recv` become a river class 0-3 per cell (`physical.py:311`), then `river: river | brook | none` per parcel
  (`write.py:84`). Discharge, gradient, channel depth and floodplain width, all computed (`physical.py:279-282`, `:308`), are not
  kept anywhere. OPEN [[L-38 Travel by water|L-38]] says "the generator records navigability (a river's flow and depth, a coast's shelter) from stage 1";
  it does not.
- Flood: the filled surface `Z` is a local (`physical.py:271`, `:304`, `:309`). A lake is a boolean; its water level, depth and
  volume (`:291`) are dropped. `checks` then uses `L.h` where it means the filled surface (`write.py:607`, named `Zf`), with a
  25 m allowance to make up for it (`:609`).
- Lakes: a hollow is a lake only inside `lake_ok` (fen or upland systems, or a laid lake) and under a cap
  (`physical.py:286-298`); all others are breached. OPEN [[L-75 The generator's lakes and heat target|L-75]] records "a hollow pinned for a lake is rarely filled". The lake
  world's first version sited the village by a pond (OPEN [[Q-57 Fishing, from the lake run|Q-57]]); the fix was a size floor on the lakes a pin may use
  (`settle.py:92-100`), which itself falls back to any lake silently (`:100`).
- Soil: texture, depth, wetness and fertility per cell become a parcel's commonest texture (`settle.py:505-506`), a mean
  fertility (`:507`), and `land:` values from a second set of constants. A field carries two fertilities from two formulas:
  `fertility` from `L.fert` (`physical.py:352-354`: silt 1.25, height cut to 0.5) and `land.base_fertility` from `NUTRIENT`
  (`write.py:54`, `:74-76`: silt 1.15, height cut to 0.4). `Meresby_1` in `lake.yaml` has 1.24 and 1.15. The engine takes the
  first where present (`world.py:163`).
- Wild-node parcels are written with `soil="loam"` whatever the cells say (`roads.py:90-103`), while `land.texture` is read from
  the cells: `w1_1` in `lake.yaml` is `soil: loam`, `land.texture: chalk`.
- Water parcels get soil properties (`held_mm: 345`, `texture: peat`, `base_fertility: 1.265` on the mere's parcels), because
  `_land` treats every parcel alike.

**Cells → parcels.** Kept: count (`size`), a compass `side`, a four-step `height`, commonest terrain, soil and ecosystem, a
wood's band. Lost: which cells (except through `place`, when the cells file exists and still matches), shape, the spread inside
the parcel, slope and wetness as numbers (`p.facts`, `settle.py:530-532`, feed only the description text, `write.py:132-157`).
A parcel's cover is its allocated use, not its land: a "wood" is `forest` and "managed wood" whether or not its cells were
wooded (`settle.py:326`, `:514`, `:523`); a village's wood is never core (`:527`).

**Continuous quantities → per-unit numbers.** Resources are `vocab.PER_UNIT[cover] × size` with a fixed `r` (`write.py:108-116`;
`vocab.py:111-121`), copied from hand-made worlds. Ecosystem and band scale forest plants and game by small tables
(`ecology.py:56-58`); nothing else of the land enters. Then the engine replaces `plants` under the wild pack (`wild.py:117`),
rebuilds trees from `wood.kind` and size (`world.py:147`), and fills grass where none was written (`:156-160`). The numbers that
cross the file are provisional in three places.

**Geometry → adjacency.** Parcel adjacency is 8-neighbour contact within one node, plus an edge to the nearest parcel wherever
the node's parcels are not connected (`settle.py:534-558`): the file cannot tell a real boundary from the added one. Roads keep
whole days (`roads.py:320`), one terrain word, at most two landmarks a day (`:193-209`) and the parcel each end leaves by. The
path, its length and hours, and the ford cell are dropped. Nothing joins parcels of different nodes.

**Geometry → the engine's state.** `xy` never reaches state: `World` stores a node's `name`, `text`, `unexplored`
(`world.py:143`; `schema.py:24`), but `here._heading` reads `w.s["nodes"][n]["xy"]` (`here.py:103`), so it returns "" for every
road. Checked by loading `water/lake.yaml`: the node records hold three keys. I think the cause is that `xy` was added to the
file for the climate, which reads the spec, and the heading was written against state; fairly sure, not traced in git.

**History → state.** Clearing overwrites `L.eco` (`ecology.py:157-168`); the natural ecosystem and the set of cleared cells are
not kept, only the share (`wood_share`, in a check's text, `write.py:711-714`). `settled` is one word for the region. A parcel has
no age, a village no founding date from the land stage (the backward people build makes its own, `peoplegen/world.py:245`). In a
run, clearing turns a whole parcel into a field (`proposals/clearing.md`), while the ecology's model is built once from the static
`wild.land` and cached (`wild.py:36-44`): the land the animals live on does not learn of it (**inferred**).

## 4. Where the boundaries are implicit

- **`Land` is one mutable bag.** `physical.build` constructs it with placeholders for ore, terrain and cover (`physical.py:355-357`),
  then `terrains`, `systems` and `ecology.natural` fill it (`:362-368`); `settle` calls `ecology.settled` on it (`settle.py:565`);
  `rain_mm`, `laid`, `_sys`, `km_in`, `wood_target`, `wood_share` are not dataclass fields. Readers guard with `getattr`
  (`write.py:77`, `:312`, `:612`, `:711`; `roads.py:141`; `areas.py:67`), which shows no stage can rely on what the one before
  left.
- **Settings travel two ways**: as `conf` passed down and as `L.conf` (`physical.py:22`; read at `ecology.py:93`, `:131`).
  `_people` and `_names`, which are one pass's results, ride inside `conf` (`write.py:265-266`; read at `settle.py:593`,
  `write.py:295`).
- **Pass 2 reads pass 1's report**: people counts from the detail of a check, node names from `report["nodes"]`
  (`write.py:251-257`). If that check is absent the first pass's (provisional) world is returned as the result (`:251-252`).
- **The `world` dict is the pipeline's bus.** `nodes` gets `holder` and `crop` from the household stage (`:421-427`) and
  `water_body` from the wild summary (`:438-442`); `lines`, `bounds`, `sim` are set and popped (`:444-448`, `:467-469`);
  buildings are overwritten after the people (`:475-479`); agents gain `ways` and `places` (`:538`, `:565`).
- **Order matters and is not stated**: settlements claim cells in the order sited, pinned first (`settle.py:566-597`), so a
  later village gets what is left; parcel ids are the index of the group (`:495`), so a resize renumbers them.
- **Module state**: `packs.CURRENT` is set by every `World()` the checks build (`packs.py:19`, `:35`); `founders._NETS` caches by
  `id(land)` (`founders.py:389-398`). The 40 surnames are popped one a household (`write.py:25-27`, `:394`), so a world of more
  than 40 households would fail there (**inferred**, not run).
- **Three covers exist and one is saved**: natural (overwritten), cleared (saved), cleared with parcels (used for roads and the
  picture, dropped).

## 5. Variants, and whether they share an interface

| Stage | Variants today | Shared interface? |
|---|---|---|
| Land | generated; none loaded; none by hand at cell grain | no: `Land` has no reader |
| Places and parcels | generated; written by hand as YAML (wenbridge and eight hand scripts); generated then patched (five scripts) | only the YAML's shape. A hand world has no cells, no `land:`, no `wild.land`; under the wild pack "nothing lives yet" (`wild.py:90-92`) |
| Roads | generated; pinned pairs (`roads.py:263-271`); by hand | the list form `[a, b, days, {...}]` |
| Names and text | pinned, drawn, carried from pass 1; template or model-written and cached by hash (`write.py:186-224`) | yes for text: one callable |
| Households | fixed rule in `write.py:363-429`; `livelihoods.fill` in one script (survey §0.1) | no |
| People | forward, backward (`population.build`), by hand, replaced wholesale (make_peoples) | yes: `build(base, seed) -> spec`, both through `spec_from_tree`. The cleanest seam in the pipeline, and it reads no land |
| Wild summary | generated only | needs a live `Land` |
| Fish, traps, fuel, larders | by script after generation | no |

The only stage with a real choice of implementation behind one call is the people. It works because its input is a small,
named set of keys of the world dict. The land stages have no such set.

## 6. Failures and oddities, as evidence

| What | Evidence | Likely cause | How sure |
|---|---|---|---|
| World and cells disagree | `eelmouth.yaml` against `eelmouth.cells.npz`: one parcel with no cells, two with wrong sizes | scripts patch the YAML; nothing regenerates or checks the cells | sure of the mismatch; the cause **inferred** |
| A lake is two cells | `lake.yaml`: 37.96 km² body, parcels `Meresby_10`, `Meresby_11` of size 1 | `near_water[:2]` and water never merged (`settle.py:335`, `:442`) | sure |
| One river, three names; `down: out` at each village | `runs.yaml` water parcels | names by node; `_down` sees one node | sure |
| Fish stock sized outside the generator | 9,619 on one parcel = 7,500 × lake km² in home and ring | body-level quantities have nowhere to live but a parcel's `state` | sure |
| Road headings never said | `here.py:103` against `world.py:143` | `xy` in the spec, not in state | fairly sure |
| Two fertilities, two soils on one parcel | `Meresby_1`; `w1_1` | parallel formulas; hard-coded wild-node parcels | sure |
| `generated.cells` read, never written | `run.py:873`, `ground.py:40`; `write.py:431` | half of land_kept.md built | sure |
| `report.json` means two things | `eelmouth.report.json` | scripts reuse the name | sure |
| `pins` and `generated` in the report always empty | `write.py:269`; `lake.report.json` | never built | sure |
| Ladder worlds have no `wild` key and no cells | `ladder_b13.yaml` keys | made before the wild summary, never remade (**inferred**) | unsure |

"The land wasn't being used for some runs" has at least four forms here: the cells are never read by any run; `wild.land` is
read by the ecology only under the wild pack; a hand-made or pre-summary world has no `wild.land` at all; and
`keep_land` reports "land: not kept" whenever the cells file is not beside the world under the world's own file name
(`run.py:873-877`), which is the case for every renamed or patched copy (`lake_goal.yaml`, `runs_models.yaml`,
`eelmouth_small.yaml`) and for every world whose cells are git-ignored on a fresh clone.

## What a redesign should keep

- **Keyed draws** (`landgen/keyed.py`): each element's randomness named by (seed, layer, element). It is what makes a staged,
  re-enterable pipeline possible at all.
- **The physical-first order and the cell fields themselves** ([[D4-22 The landscape is generated physical-first|D4-22]]): flow, flood, soils, terrains and ecosystems are computed
  and mostly sound; the fault is in what is kept, not what is made.
- **The people seam**: `build(base, seed)` with two implementations and one writer. It is the model for the other stages.
- **`wild.land`'s idea**: areas fine near people and coarse away, with links, `down` and water bodies as entities
  (`wild/areas.py`). It is the only place a lake or a reach exists as a thing; [[D2-229 One fish stock per water body|D2-229]] put it there on purpose.
- **`land:` on a parcel** ([[D4-112 The land's base fertility, multiplicative|D4-112]], [[D4-113 Renewal rules are handed the weather where the stock is|D4-113]]): fixed properties apart from changing `state`.
- **The report's checks split into physics and design** ([[D2-180 The generator's checks in two kinds|D2-180]]), and the report as a separate file.
- **The state schema's discipline** (`engine/schema.py`): a version, a field list, a test that fails on drift.

## What it should change

- **One stored land, the others derived and checkable from it.** Save every field a later stage reads (`recv`, depth, ore,
  rain, systems, anchors, the grid and `conf`), so parcels, areas and roads can be re-cut from the file and compared with the
  world. [[D2-208 The world keeps the land it runs on|D2-208]] already decides this.
- **Parcels, areas and water bodies as views of cells with ids that survive**, so a patch (a parcel resized, a field cleared)
  changes cells and the views follow, or is refused.
- **Rivers, lakes, woods and roads as entities with their own records** (a river's course and discharge, a lake's area, level
  and volume, a road's path and fords), which parcels and areas point to. Body-level numbers (a lake's fish) then have a home.
- **A world file in named parts**: statement (kept verbatim, including `generate:`), generated land, generated society, run
  settings; with a schema and a version, and provenance filled in (what was pinned, what was drawn, which pin fell back).
- **Stages with declared inputs and outputs** in place of one mutated `Land` and one mutated dict; pass 2 given pass 1's
  results as data, and the land not rebuilt for it.
- **One formula a quantity**: fertility, soil, cover, capacity each computed once and read everywhere.
- **Run settings out of generated records**: the cast applied at run start, not written on each person.
- **Hand-made and patched worlds through the same door**: either a land (even a coarse one) or an explicit "no land" that the
  engine and the ecology handle by rule.

## Open questions

1. Is the cell grid the source of truth during a run (land_kept.md step 3: clearing and draining as changes to cells), or only
   at generation? The answer decides whether parcels can stay as free-standing records.
2. Should the engine's parcels cover more of the land, or stay small windows with the areas carrying the rest? At 0.15% the
   parcel layer cannot hold a lake, a river or a wood; the areas can, but only the wild pack reads them.
3. What is a hand-made world to be: a statement the generator fills ([[D4-22 The landscape is generated physical-first|D4-22]]'s "any layer given is kept"), or a separate kind
   with no land? Nine scripts depend on the answer.
4. Where do run settings live if not in the world file, and does `seed` split into a land seed, a people seed and a run seed?
5. Does `wild.land` belong in the YAML (half the file, static, copied into state at `wild.py:88-89`) or beside the cells as a
   derived file?
6. Which of the dropped physical quantities do the planned threads need first: discharge and depth (boats, [[L-38 Travel by water|L-38]]), lake level
   and volume (fish, ice, [[L-163 Fishing through ice|L-163]]), water table (environment_state.md §10), the natural ecosystem under cleared land (regrowth)?
7. Should parcel and node ids be stable under regeneration (they are positional today), given that runs, tests and patches
   name them?
