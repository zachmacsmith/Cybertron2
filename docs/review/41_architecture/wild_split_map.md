# The wild's code, measured: where it splits (the map behind proposals/wild_split.md)

Session notes of arch (9 Dec): an agent's read-only analysis, asked for by Zach. The proposal is [wild_split.md](../../cybertron2/proposals/wild_split.md). Scripts were run from the arch session's scratch, not kept.


Read-only analysis of `cybertron2/wild/` at commit `8391d98a5` (the wild modules are unchanged in the working tree). Line numbers
for `engine/data.py` are from `HEAD`, not the edited working copy. Scripts and outputs are in
`scratchpad/wsplit/`:

- `graph.py` builds the reference graph with `ast`, and `analyse.py` adds the view, `here.wild` and row-field edges
  (`graph2.json`);
- `units.py` assigns every top-level definition to a unit, and holds the re-homings;
- `final.py` regenerates every split score in §4, and `cluster.py` the Louvain runs;
- `cochange.py` does the history;
- the module, `layer.py`, store-key and Louvain tables came from short inline runs over `graph.json` and `graph2.json`; their outputs
  are saved as `modtable.md`, `layertable.md` and `louvain.md`.

**What counts as an edge.** A reference from one top-level definition (function, class, table) to another, across all 25 modules:
direct names, `MOD.attr` through module aliases (function-local imports included), `from … import X`, `here.wild.<m>` calls into
the `View` methods, and reads of a kind row's field that a kinds table writes (`taken`, `traits`, `near_people`, `presence`, `body`
through `RESOURCES`). 571 definitions, 1,015 distinct edges, 1,636 uses (549 definitions have at least one edge; those are the clustering graph). Lines are lines inside top-level definitions: 8,036 of the
9,717 lines (the rest is imports, docstrings and comments).

## Summary

- **The wild is not one feature, but it is not cut along quarry lines either.** Fish are in the same food web as the otters and herons
  (`kinds.py:58-66`). A hunt and a placed set draw resident and running fish in one draw loop (`layer.py:2416-2611`,
  `layer.py:1008-1121`). The methods are general by decision (D2-204). So there is no "fishing wildlife" or "fishing" package without
  splitting functions down the middle.
- **Every split has a package cycle** as the code stands: A, B and the measured split are each one strongly connected component.
  The cycles are thin, though. The same re-homings were applied to every split before scoring (11 helpers moved to where their
  callers are, and the sites unit split in two; §4.1).
  - The recommended split D then has **12 back-edges**.
  - 10 of them are one relation: the take reads the river.
  - 1 is the conditions vocabulary naming `river_run`.
  - 1 is the work notices reading the plants' table.

  A has 17 back-edges and B' has 13. B has 6, the lowest, only because B puts snares in "fishing"; it also has the lowest
  modularity (0.49 / 0.55). D with the placed gear moved into the river also gets down to 5, for the same reason (§4.2).
- **The back-edges are not the whole price.** D also has 36 spine entries: calls from `night`, `seed`, the switches and the
  dispatchers, which become slot registrations. 15 of them are `near`'s, interleaved with the ecology step, so cutting `near` needs an
  ecology step protocol first.
- **Recommended: D, six packages.**
  - `ecology` (2,306 lines): the store, the food web, conditions, carrion, herd disease, sites as places.
  - `near` (1,425): groups, raids, stores and vermin, pests.
  - `plants` (367).
  - `taking` (1,617): methods, hunt, parties, placed gear, the acts at sites.
  - `river` (2,251): runs, ice, shallows, the weir and the mill, the fishers' bot; with the water pack's rows.
  - `willow` (70): out of the wild altogether.

  Cut order, least coupled first: willow, plants, river, taking, near. That order leaves 14 edges to invert, of which 12 need a hook; the other orders leave 15 to 18.
- **Not doable well yet.** `packages.py` cannot declare `requires`, a per-world switch for a package, a registration's own
  `requires`, or hook points owned by a package. Cutting before those exist puts wild concepts into the core's closed `HOOKS` table,
  which makes locality worse, not better (§6).

## 1. The modules

"Uses" counts every reference to that module's top-level names from this module's definitions. "Manifest entries" are the
`wild/package.py` references into the module (`<module>` is a whole-module registration: `builds`, `sets`, `bot_policies`).

| module | lines | wild modules it uses (uses) | engine/landgen modules it imports | manifest entries into it |
|---|---:|---|---|---|
| `layer.py` | 3484 | kinds 125, runs 24, plants 17, methods 16, ecology 8, switches 8, water 7, gear 5, river 2 | engine.acting, engine.buildings, engine.climate, engine.data, engine.environment, engine.farm, engine.gear, engine.here, engine.knowledge, engine.layout, engine.owners.buildings, engine.owners.dead, engine.owners.goods, engine.owners.herds, engine.owners.parcels, engine.owners.sets, engine.packs, engine.perceive, engine.signs, engine.stores, engine.things, engine.waters | 2: made, night_part |
| `kinds.py` | 926 | - | - | 0: - |
| `signs.py` | 637 | kinds 49, layer 41, runs 3, river 3, methods 2, view 1 | engine.data, engine.knowledge, engine.lore, engine.signs, engine.things | 19: broke, eaten, flow_is, ice, kill_reading, loads, mast, practised, presence, rare, rats, river, sick, sites, spate, thaw, traces, wary, when |
| `bot.py` | 540 | layer 14, runs 6, plants 5, kinds 1 | engine.book, engine.bots_livelihood, engine.clocks, engine.data, engine.gear, engine.life, engine.process, engine.things | 2: <module>, spare |
| `ecology.py` | 514 | kinds 45, diseases 2, loads 1 | - | 0: - |
| `river.py` | 498 | layer 18, runs 13, kinds 5, water 5 | engine.data, engine.signs, engine.things | 2: carried, dawn_events |
| `runs.py` | 428 | kinds 4 | - | 0: - |
| `methods.py` | 382 | kinds 8, layer 1 | engine.data, engine.knowledge | 1: teach_familiar |
| `placed.py` | 357 | view 5, rows 1 | engine.acting, engine.data, engine.gear, engine.here, engine.knowledge, engine.owners.sets, engine.tags | 1: tend_verb |
| `weir.py` | 265 | layer 19, gear 10, view 6 | engine.acting, engine.data, engine.here, engine.owners.buildings, engine.world | 7: <module>, building_line, mill_rate, repair, river_site, sound, upgrade |
| `water.py` | 217 | layer 15, runs 1 | engine.owners.parcels, engine.packs, engine.waters | 0: - |
| `parties.py` | 204 | layer 4, kinds 1 | engine.acting, engine.data, engine.here, engine.knowledge, engine.minds, engine.verbs | 3: cost, resolve, settle |
| `gear.py` | 201 | - | engine.data | 0: - |
| `areas.py` | 190 | - | landgen.field, landgen.vocab | 0: - |
| `rows.py` | 166 | plants 2, methods 1, kinds 1 | engine.data | 13: FITTINGS, ITEMS, TECHNIQUES, covers, fresh_food, gap_face, kinds, methods, monuments, plants, set_words, weir_args, wild_food |
| `plants.py` | 134 | - | - | 0: - |
| `acts.py` | 132 | layer 13, view 5, parties 2, placed 2, willow 1 | engine.here, engine.knowledge | 16: check, den, extra, forage, gap_here, guard, lead, meet, notices, pest, ready, shut, site, take, watch, young |
| `loads.py` | 100 | kinds 7, ecology 1 | - | 0: - |
| `switches.py` | 99 | kinds 10, plants 3 | - | 1: res_on |
| `willow.py` | 74 | - | engine.owners.parcels | 0: - |
| `view.py` | 55 | layer 10, water 3 | - | 1: View |
| `diseases.py` | 52 | kinds 2 | - | 0: - |
| `renewal.py` | 36 | willow 3, water 2 | engine.owners.parcels | 5: shallows, shallows_context, willow, willow_after, willow_context |
| `seed.py` | 18 | layer 1, water 1, willow 1 | engine.packs | 2: shallows_and_willow, wild |
| `__init__.py` | 8 | - | - | 0: - |

Notes:

- **Adapters versus features.** `acts.py`, `signs.py`, `view.py`, `seed.py` and `renewal.py` are grouped by slot, not by feature:
  - `acts.py` holds 16 work entries across 9 units;
  - `signs.py` holds 19 sign entries across 9 units;
  - `view.py` holds the reads of the river and the weir.

  They split along with what they point at. Three of `acts.py`'s handlers are dispatchers serving several features through one hook
  point, and are split per package:
  - `ready`, `acts.py:122-132`: ice, a run, plants in season;
  - `extra`, `acts.py:75-85`: the run take and the willow harm;
  - `take`, `acts.py:9-24`: set gear, a party, a hunt.
- **`kinds.py` (926 lines) is 70 tables, not one module.** Each table has one consuming unit (assignment in `units.py`). It stays
  whole only for `KINDS`, `FOOD`, `MAST`, `HUNTED`, `WARY`, `LOADS` and `DISEASES`, which the food web reads
  (`ecology.step`, `ecology.py:224-511`).
- **The core already imports the wild, against P1: 21 names, 29 uses.**
  - `engine/founders.py` (founders' seeded lines) imports `kinds.RUNS`, `KINDS`, `DISEASES`, `TAKEN`, `NEAR_PEOPLE`, `WHEN`,
    `STORE_STOPS`, `layer.SNARE_NIGHT`, `willow.WILLOW`, `ecology.features`, `runs.Net` and `switches`, at `founders.py:273-1453`.
  - `landgen/gates.py:252-261` and `landgen/write.py:439-512` (`areas.build`, `layer.model`, `on`, `eco_day`, `within_range`,
    `runs`) import it.
  - Fields and state are read by `engine/things.py:361` (`taken.family`), `engine/signs.py:1188` (`s["wild"]["river"]`),
    `engine/world.py:521` (`set_wild`), `engine/verbs.py:877`, `engine/buildings.py:306` and `engine/world.py:853`.

  By unit these land in ecology (10), river (5), groups (2), set gear, conditions, stores and willow (1 each). Each split multiplies
  these by the packages they land in.
- **Some of the package runs in every world.**
  - Willow is seeded and renewed in every world (`seed.py:15-18`, `renewal.py`); it has no gate.
  - Shallows are seeded wherever the `water` pack is on, whether or not `wild` is (`water.py:88-103`). The core's `shallows`
    resource row (`data.py:278`) names a renewal rule that lives in `wild/renewal.py`.
  - Everything else gates itself: 15 explicit pack gates (for example `layer.py:186`, `449`, `1879`, `2398`, `3028`, `3398-3448`;
    `bot.py:94`; `water.py:51`, `91`, `122`; `view.py:31`; `seed.py:11`) and 9 state-presence gates in `signs.py`.

## 2. `layer.py` by group

15 groups, read function by function (`units.py`). They cover 3,080 of `layer.py`'s 3,484 lines; the other ~400 are imports and
module text (`layer.py:1-76`). "Calls out" counts distinct edges to other groups (module in brackets when not `layer.py`).
"Called by" counts edges from other modules, or from other `layer.py` groups.

| group | what | lines | layer.py lines | calls out (distinct edges: unit(module)) | called by (module or layer:unit) |
|---|---|---:|---|---|---|
| ECO | population store and food web: the model, the ecology step, loads and diseases as processes, areas, switches, the night and seed spine | 193 | 77-77, 82-265, 1309-1309, 1317-1318, 1689-1691, 2285-2296, 2347-2350, 2772-2773 | STORES 10, ECO(ecology) 4, RIVER(runs) 4, PLANTS 4, ECO(kinds) 3, ECO(switches) 2, SITES 2, COND 2, RIVER 2, CARRION 2, GROUPS 2, HUNT(methods) 1, PEST 1, HERDSICK 1, SET 1 | layer:RIVER 16, signs 10, bot 8, river 8, layer:COND 6, layer:HUNT 6, layer:GROUPS 4, layer:PEST 3, layer:NOTICE 3, layer:WEIR 3, water 3, layer:SET 2, view 2, layer:PLANTS 1, layer:CARRION 1, methods 1, seed 1 |
| COND | conditions vocabulary (kinds.WHEN), regimes, legends, the cold's push to open water | 198 | 1203-1246, 1268-1272, 1312-1314, 1321-1488 | COND(kinds) 7, ECO 6, ECO(kinds) 1, ECO(ecology) 1, RIVER(runs) 1 | signs 6, layer:SITES 5, layer:HUNT 3, water 3, layer:ECO 2, layer:GROUPS 2, layer:NOTICE 1, layer:SET 1, layer:STORES 1 |
| PEST | crop loads as harm on fields: pest work, guard against a load, load signs | 131 | 268-336, 407-435, 1166-1200 | ECO 3, ECO(kinds) 2, SITES(kinds) 1, PEST(kinds) 1, PEST(methods) 1, HUNT(kinds) 1, GROUPS(kinds) 1 | acts 2, layer:ECO 1 |
| HERDSICK | disease in kept herds and its signs | 66 | 339-404 | ECO(kinds) 1 | layer:ECO 1 |
| PLANTS | wild plants: placing, their year, shared foods with the wild kinds, foraging | 176 | 518-711 | PLANTS(plants) 10, ECO(switches) 1, ECO 1 | layer:ECO 4, acts 2, bot 1 |
| SITES | sites: heronry, rookery, beaver lodge and dam; den work, gathering young | 211 | 731-938, 1147-1163 | SITES(kinds) 5, COND 5, ECO(switches) 1, COND(kinds) 1, HUNT 1 | acts 3, layer:ECO 2 |
| GROUPS | whole-counted kinds near villages: groups, ranges, raids, fences, gaps, traces, scares, watch, shut | 666 | 1263-1265, 1275-1305, 1491-1686, 1694-1695, 1763-1765, 1802-2230, 2246-2255, 2776-2812 | GROUPS(kinds) 5, ECO 4, CARRION 2, STORES 2, HUNT 2, COND 2, STORES(kinds) 1, CARRION(kinds) 1, ECO(kinds) 1 | signs 3, acts 2, layer:ECO 2, layer:HUNT 2 |
| CARRION | the dead lent to carrion eaters, cached carcasses | 87 | 1698-1760, 1768-1799 | ECO 1, ECO(ecology) 1, CARRION(kinds) 1, HUNT(kinds) 1 | layer:ECO 2, layer:GROUPS 2, acts 1 |
| STORES | wild kinds at crops and stores: vermin, cats, barn owls, food left out, hens | 193 | 79-81, 714-727, 1249-1259, 2233-2243, 2815-2985 | STORES(kinds) 12, COND 1 | layer:ECO 10, layer:GROUPS 2, signs 1 |
| HUNT | the take engine: methods, familiarity, the hunt as a search, parties | 452 | 2258-2282, 2299-2344, 2353-2769 | HUNT(kinds) 12, ECO 6, HUNT(methods) 5, ECO(kinds) 3, COND 3, GROUPS 2, COND(kinds) 2, RIVER 1, RIVER(runs) 1, ECO(switches) 1, GROUPS(kinds) 1 | parties 4, layer:GROUPS 2, signs 2, acts 1, layer:SITES 1 |
| SET | placed gear: snares, wicker traps, gill nets, set lines; their nights; tending | 196 | 941-1144 | HUNT(kinds) 4, RIVER 3, RIVER(water) 2, ECO 2, COND 1, HUNT(methods) 1, ECO(switches) 1 | layer:ECO 1 |
| NOTICE | what one notices while working a parcel | 75 | 438-514 | ECO 3, NOTICE(kinds) 1, COND 1, PLANTS(plants) 1, ECO(kinds) 1 | acts 1 |
| RIVER | runs, river record and signs, flow, ice, shallows, run take, otter robbers, the river bot | 324 | 2989-3002, 3075-3083, 3095-3107, 3177-3484 | ECO 16, RIVER(runs) 14, WEIR 9, HUNT(kinds) 5, RIVER(water) 4, RIVER(kinds) 3, HUNT(methods) 3, RIVER(river) 2, WEIR(gear) 1 | signs 5, view 4, layer:SET 3, river 3, layer:ECO 2, water 2, acts 1, bot 1, layer:HUNT 1, layer:WEIR 1 |
| WEIR | weir and water mill: sections, gap, wear, cost, build, the weir keeper bot | 112 | 3005-3072, 3086-3092, 3110-3174 | WEIR(gear) 4, ECO 3, RIVER(runs) 2, RIVER 1 | weir 16, layer:RIVER 9, signs 6, river 5, bot 4, water 4, view 4 |

**The spine.** `night` (`layer.py:184-265`) calls 22 functions in 10 groups, and `seed` (`layer.py:136-176`) calls into 6 groups.
They are what keeps the layer one piece. They pass data between groups as locals and as attributes on the world, which a split
must turn into a protocol:

| flow | from | to | carried by |
|---|---|---|---|
| the real crop and store standing | stores (`_crop_food`, `_store_food`) | the ecology step's pulses | local `real` (`layer.py:191-198`) |
| vermin following the harvest | stores (`_follow_harvest`) | the step's `scale["stores"]` | local (`layer.py:199-201`) |
| the plants' shared foods | plants (`_shared_pre`) | the step; plants (`_shared_post`) | locals `scale`, `pools` (`layer.py:200`, `211`) |
| the dead lent to carrion | carrion (`_dead_to_pool`) | carrion (`_dead_from_pool`) | local `lent` (`layer.py:202`, `205`) |
| a water body's fish | core `waters.to_wild` | the step | the store (`layer.py:203`) |
| what was eaten, and by whom | the ecology step | carrion, plants, the crops and stores bridge | local `eff` (`layer.py:204-243`) |
| a flock's share kept for its raid | the night's bridge | groups (`_raid`) | `w._flock_budget` (`layer.py:247`, `1593`) |
| set things' draws on a run | set gear (`_set_night`) | river (`_runs_night`) | `w._set_run_wants` (`layer.py:1010`, `3205-3206`) |
| the night's record | every group | the journal | `rec["wild"]`, one record with 12 keys (`layer.py:265`) |
| the runs' history | river (`runs.seed`, `advance`) | interleaved day by day with the ecology's history | `layer.py:149-161` |

**Functions that straddle quarries** (the lines a split by quarry would have to cut inside a function):

- `hunt`, `layer.py:2385-2633`. The run density is read at 2416 and mixed with resident heads at 2437-2438. One draw then decides
  "one of the run's or a resident" (2526-2551), and the run's pulses are written back (2610-2611).
- `_set_night`, `layer.py:991-1138`. Snares and water gear share one loop:
  - ice idles the water gear (1030);
  - a run is read by the parcel's reach (1050, 1064, 1102-1103);
  - the trap hold is in kg (1083-1086);
  - gill nets and set lines draw the parcel's resident `fish` stock (1112-1121).
- `cond`, `layer.py:1399-1468`, carries the river's condition key `river_run` (1458-1462).

## 3. Clusters

**Louvain on the definition graph** (undirected, weighted by distinct edges), 10 seeds at each of three resolutions:

| graph | communities (res 1.0) | modularity | pair stability across seeds | share of lines in a community's majority unit |
|---|---|---|---|---|
| all 549 definitions | 18-21 | 0.68-0.69 | 0.86 | 0.68 |
| hubs and spine removed* | 24-26 | 0.77-0.78 | 0.90 | 0.70 (0.80 at res 1.5) |

\* Hubs: `model`, `eco_day`, `on`, `weather`, `_poisson`, `chance`, `cond`, `effects`, `_river_parcel`, `_near`, `_a`, `layout_steps`,
`signs._emit`, `kinds.R`. Spine: `night`, `seed`, `switches`, `kinds.rows`, the three dispatchers.

The 15 hand units score 0.58 (all) and 0.69 (no hubs), about 0.1 below Louvain's best: a fair, not optimal, reading of the structure.
The communities of one run (seed 0, no hubs), with edge counts between them:

| community | lines | units (lines) | modules (lines) |
|---|---:|---|---|
| L1 | 1115 | RIVER 927, WEIR 108, ECO 80 | runs 347, layer 313, river 155 |
| L2 | 884 | GROUPS 658, STORES 185, CARRION 29, HUNT 12 | layer 760, signs 75, kinds 49 |
| L3 | 792 | ECO 597, NOTICE 100, HERDSICK 66, CARRION 13 | ecology 456, layer 172, kinds 77 |
| L4 | 772 | HUNT 556, GROUPS 163, COND 50, RIVER 2 | layer 475, kinds 129, signs 89 |
| L5 | 658 | HUNT 350, SET 196, RIVER 62, CARRION 30 | layer 283, methods 177, parties 118 |
| L6 | 499 | RIVER 414, COND 83, ECO 2 | river 271, water 137, layer 49 |
| L7 | 423 | PEST 219, ECO 139, GROUPS 65 | kinds 146, layer 131, loads 79 |
| L8 | 398 | RIVER 198, SET 117, WEIR 74, WILLOW 9 | bot 377, layer 18, runs 3 |
| L9 | 322 | SET 312, RIVER 10 | placed 301, rows 11, view 6 |
| L10 | 286 | SITES 237, COND 43, GROUPS 4, ECO 2 | layer 246, kinds 27, acts 11 |
| L11 | 283 | PLANTS 281, ECO 2 | layer 118, plants 86, bot 66 |
| L12 | 262 | WEIR 262 | weir 154, gear 56, layer 46 |
| L13 | 162 | ECO 162 | areas 162 |
| L14 | 158 | COND 158 | kinds 106, signs 44, layer 8 |
| L15 | 80 | WEIR 80 | gear 80 |
| L16 | 64 | HERDSICK 51, GROUPS 13 | signs 37, kinds 27 |
| L17 | 61 | WILLOW 57, RIVER 4 | willow 48, renewal 9, seed 4 |
| L18 | 60 | PLANTS 60 | layer 58, plants 2 |
| L19 | 58 | SITES 58 | signs 39, kinds 19 |

| | L1 | L2 | L3 | L4 | L5 | L6 | L7 | L8 | L9 | L10 | L11 | L12 | L13 | L14 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| L1 (inside 141) | · |  | 1 | 6 | 9 | 19 |  | 10 | 2 |  |  | 14 |  |  |
| L2 (inside 64) |  | · |  | 4 |  |  |  |  |  | 3 |  |  |  | 1 |
| L3 (inside 48) | 1 |  | · | 2 |  |  | 2 |  |  |  |  |  |  |  |
| L4 (inside 65) | 6 | 4 | 2 | · | 9 | 1 |  |  |  | 2 |  |  |  |  |
| L5 (inside 48) | 9 |  |  | 9 | · | 2 | 1 | 2 |  |  |  |  |  |  |
| L6 (inside 68) | 19 |  |  | 1 | 2 | · |  | 1 | 1 | 1 |  |  |  | 1 |
| L7 (inside 20) |  |  | 2 |  | 1 |  | · |  |  | 1 |  |  |  |  |
| L8 (inside 43) | 10 |  |  |  | 2 | 1 |  | · |  |  |  | 1 |  |  |
| L9 (inside 41) | 2 |  |  |  |  | 1 |  |  | · |  |  | 1 |  |  |
| L10 (inside 28) |  | 3 |  | 2 |  | 1 | 1 |  |  | · |  |  |  |  |
| L11 (inside 26) |  |  |  |  |  |  |  |  |  |  | · |  |  |  |
| L12 (inside 51) | 14 |  |  |  |  |  |  | 1 | 1 |  |  | · |  |  |
| L13 (inside 5) |  |  |  |  |  |  |  |  |  |  |  |  | · |  |
| L14 (inside 5) |  | 1 |  |  |  | 1 |  |  |  |  |  |  |  | · |

What the clusters say:

- **No fishing cluster.**
  - The fish kinds sit in the ecology community, L3.
  - Snares and water gear are one community (L9, `placed.py`).
  - The take engine is two communities that share 9 edges: L4, the hunt with group leaders and wariness; L5, the hunt, set nights,
    methods and parties.
- **The river is four tightly tied sub-clusters**, about 2,350 lines together:
  - L1, the runs and the river's night;
  - L6, river signs, ice and shallows;
  - L8, the fishers' bot;
  - L12 and L15, the weir and its gear.

  L1 has 19 edges to L6, 14 to L12 and 10 to L8. **The weir is borderline**: in some runs it merges with the river (with hubs kept,
  it did in the run inspected); here it is separate, with 14 edges to the river against 51 inside.
- **The village side clusters apart from the population model.** L2 holds groups, raids and stores. L7 holds the pests with
  `loads.py`. L3 is the food web.
- **Plants (L11) and willow (L17) are clean leaves.** Plants has 26 edges inside and none to another large community.

**15-unit edge matrix** (distinct definition edges; the row calls the column; helpers as they sit):

```
from\to      ECO   COND   PEST HERDSI PLANTS  SITES GROUPS CARRIO STORES   HUNT    SET NOTICE  RIVER WILLOW   WEIR   out  internal
ECO            ·      2      1      1      7      4      5      2     10      3      1             7                  43   105
COND          16      ·                                  1                    1                    1                  19    35
PEST          11             ·                    1      1                    1                                       14     8
HERDSICK       4                    ·                                                                                  4     1
PLANTS         2                           ·                                                       3                   5    32
SITES          3      7                           ·                           1                                       11    18
GROUPS        12      2             1                    ·      3      3      3                                       24    56
CARRION        2                                                ·             1                                        3     4
STORES         3      1                                  1             ·                                               5    20
HUNT          12      5                                  3                    ·      2             3                  25    82
SET            3      1                                                       5      ·            12      1           22    49
NOTICE         5      1                    1                                                ·                          7     3
RIVER         40      3                                                       9      5             ·      2     30    89   216
WILLOW                                                                                                    ·            0     9
WEIR           5                                                                                   5             ·    10    96
```

ECO's row is almost all `night` and `seed` (the spine). The other rows' edges into ECO are mostly the four hubs (`model`,
`eco_day`, `weather`, `on`): downward, stable reads.

**History does not discriminate.** 109 commits changed wild definitions (including those to the pre-move `engine/wild.py`). For each
split, the share that touched one package only was compared with random splits of the same package sizes. Sizes are counted in
units, not lines. 2% of the touched definitions no longer exist and were mapped by their module.

| split | one package | random same size | lift |
|---|---:|---:|---:|
| A | 61% | 60% | +1% |
| B | 60% | 57% | +3% |
| D-like (measured C) | 50% | 49% | +1% |
| 15 units | 46% | 46% | 0% |

The pairs that change together most are ECO+HUNT (16), ECO+GROUPS (8), HUNT+SET (6), GROUPS+HUNT (6) and ECO+SET (5);
RIVER+WEIR is not in the top 14. Past changes do not favour any split over chance; most were cross-cutting builds.

## 4. The splits scored

### 4.1 Method

Each split maps the 15 units to packages. Before scoring, the same 11 re-homings were applied to every split (`MOVES2` in
`units.py`), because no split argues about where these belong:

- `_reach` is the areas a node covers;
- `learned` and `group_at` are reads of the store;
- `_near` is a read of a row field;
- `TAKEN` and `TRAITS` are the kind as quarry, read by 9 consumers and by the core;
- `held_kg` and `_kg_of` are catch-weight helpers, moved to set gear;
- the fishers' trap and net policies (`bot._set_traps`, `_set_net`, `_trap_gear`) move to the river.

D also splits the sites unit: the sites as places (`_seed_sites`, `_sites_night`, `_dam`, the `SITES` tables) go with ecology, and
the acts at them (`site_work`, `den_work`, `young`) with taking.

Edges are of three kinds:

- **code:** a call or table read; it counts toward cycles.
- **row-field:** a read of a field another package adds to the kind rows. This is data, carried by the `rows` slot's `fields`.
- **spine:** from `night`, `seed`, `switches`, `kinds.rows` or a dispatcher. These become slot registrations
  (`night`, `seed`, `work.*`) and are not calls.

"Least back-edges" tries every layer order of the packages and counts the code edges that point up. Those are the ones that need a
hook or a move.

| split | packages | code edges across | least back-edges | spine entries | modularity (all / no hubs) | largest package |
|---|---:|---:|---:|---:|---|---|
| one package | 1 | 0 | 0 | 0 | 0 / 0 | 8,036 |
| A (by layer) | 4 | 133 | 17 | 12 | 0.523 / 0.605 | ecology 4,167 (52%) |
| B (quarry; set gear with fishing) | 4 | 87 | 6 | 21 | 0.488 / 0.546 | wildlife 3,800 (47%) |
| B' (quarry; set gear with hunting) | 4 | 101 | 13 | 19 | 0.514 / 0.581 | wildlife 3,800 (47%) |
| **D (recommended)** | 6 | 145 | **12** | 36 | 0.529 / 0.612 | ecology 2,306 (29%) |
| D, set gear in river | 6 | 131 | 5 | 38 | 0.506 / 0.580 | river 2,829 (35%) |
| D, weir apart | 7 | 180 | 17 | 36 | 0.557 / 0.657 | ecology 2,306 (29%) |

**Every split has a cycle as the code stands.** Before the re-homings: A 20, B 10, B' 16 and measured C 16 back-edges, each split
one strongly connected component. A cycle is disqualifying unless a hook cuts it, so the back-edge lists below are the price of each
split.

#### A (by layer)

Code edges across packages: **133**; row-field edges 16; spine edges 12. Cycle: ecology / river / taking / weir. Least back-edges over all layer orders: **17**, bottom to top: ecology < taking < weir < river.

| package | lines | code edges out (to: count) | code edges in | row-field out | spine entries in |
|---|---:|---|---:|---|---:|
| ecology | 4167 | taking 1, river 1 | 73 | - | 0 |
| river | 1754 | ecology 43, weir 30, taking 13 | 16 | ecology 4 | 10 |
| taking | 1548 | ecology 25, river 10 | 14 | ecology 12 | 2 |
| weir | 567 | river 5, ecology 5 | 30 | - | 0 |

Back-edges in that order (each must be cut by a hook or a move):

- ecology → river (1): `layer.cond`→`runs.on_river`
- ecology → taking (1): `layer.den_work`→`layer.take`
- taking → river (10): `layer._set_night`→`layer.run_density`; `layer._set_night`→`water.run_reach`; `layer._set_night`→`water.iced`; `layer.hunt`→`layer.run_density`; `layer.hunt`→`runs.take_one`; `signs.practised`→`river.WATER_CRAFTS`; `placed.lay`→`view.ice`; `placed.water_tonight`→`view.flow_tonight`; `placed.water_tonight`→`view.run_kinds`; `placed.water_tonight`→`view.river_parcel`
- weir → river (5): `bot._gap`→`bot.high_water`; `layer.mill_water`→`layer._river_parcel`; `layer.has_gap`→`runs.on_river`; `layer.water_kind`→`runs.net`; `weir.river_site`→`view.river_parcel`

#### B (by quarry; set gear with fishing)

Code edges across packages: **87**; row-field edges 16; spine edges 21. Cycle: fishing / hunting / plants / wildlife. Least back-edges over all layer orders: **6**, bottom to top: wildlife < hunting < fishing < plants.

| package | lines | code edges out (to: count) | code edges in | row-field out | spine entries in |
|---|---:|---|---:|---|---:|
| wildlife | 3800 | plants 1, hunting 1, fishing 1 | 75 | - | 0 |
| fishing | 2899 | wildlife 52, hunting 6 | 4 | wildlife 8 | 13 |
| hunting | 970 | wildlife 21, fishing 3 | 7 | wildlife 8 | 1 |
| plants | 367 | wildlife 2 | 1 | - | 7 |

Back-edges in that order (each must be cut by a hook or a move):

- hunting → fishing (3): `layer.hunt`→`layer.run_density`; `layer.hunt`→`runs.take_one`; `signs.practised`→`river.WATER_CRAFTS`
- wildlife → fishing (1): `layer.cond`→`runs.on_river`
- wildlife → hunting (1): `layer.den_work`→`layer.take`
- wildlife → plants (1): `layer.work_notices`→`plants.EXPERT`

#### B' (by quarry; set gear with hunting)

Code edges across packages: **101**; row-field edges 16; spine edges 19. Cycle: fishing / hunting / plants / wildlife. Least back-edges over all layer orders: **13**, bottom to top: wildlife < hunting < fishing < plants.

| package | lines | code edges out (to: count) | code edges in | row-field out | spine entries in |
|---|---:|---|---:|---|---:|
| wildlife | 3800 | plants 1, hunting 1, fishing 1 | 75 | - | 0 |
| fishing | 2321 | wildlife 48, hunting 13 | 11 | wildlife 4 | 10 |
| hunting | 1548 | wildlife 25, fishing 10 | 14 | wildlife 12 | 2 |
| plants | 367 | wildlife 2 | 1 | - | 7 |

Back-edges in that order (each must be cut by a hook or a move):

- hunting → fishing (10): `layer._set_night`→`layer.run_density`; `layer._set_night`→`water.run_reach`; `layer._set_night`→`water.iced`; `layer.hunt`→`layer.run_density`; `layer.hunt`→`runs.take_one`; `signs.practised`→`river.WATER_CRAFTS`; `placed.lay`→`view.ice`; `placed.water_tonight`→`view.flow_tonight`; `placed.water_tonight`→`view.run_kinds`; `placed.water_tonight`→`view.river_parcel`
- wildlife → fishing (1): `layer.cond`→`runs.on_river`
- wildlife → hunting (1): `layer.den_work`→`layer.take`
- wildlife → plants (1): `layer.work_notices`→`plants.EXPERT`

#### D (recommended; sites split: places with ecology, acts with taking)

Code edges across packages: **145**; row-field edges 18; spine edges 36. Least back-edges over all layer orders: **12**, bottom to top: ecology < near < plants < taking < willow < river.

| package | lines | code edges out (to: count) | code edges in | row-field out | spine entries in |
|---|---:|---|---:|---|---:|
| ecology | 2306 | plants 1, river 1 | 118 | near 1 | 0 |
| river | 2251 | ecology 48, taking 13, willow 1 | 11 | ecology 4 | 10 |
| taking | 1617 | ecology 28, river 10, near 1 | 13 | ecology 12 | 2 |
| near | 1425 | ecology 40 | 1 | ecology 1 | 15 |
| plants | 367 | ecology 2 | 1 | - | 7 |
| willow | 70 | - | 1 | - | 2 |

Back-edges in that order:

- ecology → plants (1): `layer.work_notices`→`plants.EXPERT`
- ecology → river (1): `layer.cond`→`runs.on_river`
- taking → river (10): `layer._set_night`→`layer.run_density`; `layer._set_night`→`water.run_reach`; `layer._set_night`→`water.iced`; `layer.hunt`→`layer.run_density`; `layer.hunt`→`runs.take_one`; `signs.practised`→`river.WATER_CRAFTS`; `placed.lay`→`view.ice`; `placed.water_tonight`→`view.flow_tonight`; `placed.water_tonight`→`view.run_kinds`; `placed.water_tonight`→`view.river_parcel`

Spine entries by package (become `night`/`seed`/hook registrations): {('river', 'willow'): 2, ('ecology', 'near'): 15, ('ecology', 'river'): 7, ('ecology', 'plants'): 7, ('ecology', 'taking'): 2, ('plants', 'river'): 3}

#### D, set gear in river

Code edges across packages: **131**; row-field edges 18; spine edges 38. Least back-edges: **5**, bottom to top: ecology < near < plants < taking < willow < river. Modularity 0.506 / 0.58.

| package | lines | code edges out (to: count) | code edges in | row-field out | spine entries in |
|---|---:|---|---:|---|---:|
| river | 2829 | ecology 52, taking 6, willow 1 | 4 | ecology 8 | 13 |
| ecology | 2306 | plants 1, river 1 | 118 | near 1 | 0 |
| near | 1425 | ecology 40 | 1 | ecology 1 | 15 |
| taking | 1039 | ecology 24, river 3, near 1 | 6 | ecology 8 | 1 |
| plants | 367 | ecology 2 | 1 | - | 7 |
| willow | 70 | - | 1 | - | 2 |

Back-edges:

- ecology → plants (1): `layer.work_notices`→`plants.EXPERT`
- ecology → river (1): `layer.cond`→`runs.on_river`
- taking → river (3): `layer.hunt`→`layer.run_density`; `layer.hunt`→`runs.take_one`; `signs.practised`→`river.WATER_CRAFTS`

#### D, weir apart

Code edges across packages: **180**; row-field edges 18; spine edges 36. Least back-edges: **17**, bottom to top: ecology < near < plants < taking < weir < willow < river. Modularity 0.557 / 0.657.

| package | lines | code edges out (to: count) | code edges in | row-field out | spine entries in |
|---|---:|---|---:|---|---:|
| ecology | 2306 | plants 1, river 1 | 118 | near 1 | 0 |
| river | 1684 | ecology 43, weir 30, taking 13, willow 1 | 16 | ecology 4 | 10 |
| taking | 1617 | ecology 28, river 10, near 1 | 13 | ecology 12 | 2 |
| near | 1425 | ecology 40 | 1 | ecology 1 | 15 |
| weir | 567 | river 5, ecology 5 | 30 | - | 0 |
| plants | 367 | ecology 2 | 1 | - | 7 |
| willow | 70 | - | 1 | - | 2 |

Back-edges:

- ecology → plants (1): `layer.work_notices`→`plants.EXPERT`
- ecology → river (1): `layer.cond`→`runs.on_river`
- taking → river (10): `layer._set_night`→`layer.run_density`; `layer._set_night`→`water.run_reach`; `layer._set_night`→`water.iced`; `layer.hunt`→`layer.run_density`; `layer.hunt`→`runs.take_one`; `signs.practised`→`river.WATER_CRAFTS`; `placed.lay`→`view.ice`; `placed.water_tonight`→`view.flow_tonight`; `placed.water_tonight`→`view.run_kinds`; `placed.water_tonight`→`view.river_parcel`
- weir → river (5): `bot._gap`→`bot.high_water`; `layer.mill_water`→`layer._river_parcel`; `layer.has_gap`→`runs.on_river`; `layer.water_kind`→`runs.net`; `weir.river_site`→`view.river_parcel`

### 4.2 Reading A and B against the numbers

**A (by layer)** puts 52% of the wild in its `ecology`: groups, raids, stores, pests, plants, sites, carrion and the food web.
A change to raids or plants still lands in a 4,167-line package, so A barely moves locality for the village side. Its weir is
the wrong way up:

- the river's night, record, signs and `pinch` call the weir 30 times (`_runs_night` at `layer.py:3188-3339` shares each run among
  the weirs and mills; `river.record`; `signs.river`; `water.pinch`);
- the weir calls the river 5 times (`_river_parcel`, `runs.on_river`, `runs.net`, `view.river_parcel`);
- the river even reads its flow classes from the weir's table (`WATER_WORKS["weir"]["wear"]["flow_at"]`, `layer.py:3271`, `3437`).

A weir on top of the river would need a "gear on a run" hook for share, hold, dam stops, wear and trap-making, plus the gap's sign
rows. A's merge of river with the `water` pack is right, apart from salt (§4.3).

**B (by quarry)** fails on its own terms:

- **No fish population to split off.** Fish kinds are in the food web with their predators: eel, salmon and lamprey at
  `kinds.py:58-64`; the otter eats eel and fish at `kinds.py:66`.
- **The take engine is shared by decision.** D2-204 decided general methods. Of the 9 take methods (`methods.py:47-99`):
  - 4 are land-only: `hunt the wild`, `stalk`, `hunting drive`, `snare`;
  - 3 are water-only: `trap in water`, `gill net`, `set line`;
  - 2 serve both: `net` takes fowl over water; `den work` covers the fox earth, the otter's holt and the beaver's lodge.

  `hunt` and `_set_night` each serve both quarries in one draw (§2). A quarry split either cuts those functions or makes "hunting"
  the general take engine that "fishing" requires. The numbers show the second: fishing → hunting has 6 to 13 edges.
- **B's low counts come from where the snares go.** B puts all placed gear, the snares (land gear) included, in "fishing"; that is
  what brings it down to 87 edges and 6 back-edges. Put set gear with hunting (B') and B has the same 10 take-to-river back-edges as D, plus a 3,800-line
  "wildlife".
- **B has the lowest modularity of all splits** (0.488 / 0.546).

Plants is the one part of B that survives, and D keeps it.

**D with the placed gear in the river** (5 back-edges against D's 12) is the serious alternative. Its 7 fewer back-edges are the
reads that `_set_night` and `placed.py` make of the river. The price:

- the snares, a land method, live in a water package, or `_set_night` is cut at its snare branch (`layer.py:1037-1038`, `1127`);
- the river grows to 2,829 lines (35%);
- modularity falls from 0.612 to 0.580, because placed gear calls the take engine (methods, familiarity, `kinds.HUNT`, `TAKEN`:
  5 code edges and 5 row-field edges);
- history pairs set gear with the hunt (6 commits) more than with the river (4).

**Pick D**, with placed gear in taking and the 7 water reads behind one hook family (`set.water`). Revisit if the water gear keeps
growing faster than the snares.

### 4.3 Core rows each package would bring

From `engine/data.py` at `HEAD`. First D:

| package | rows from data.py | why |
|---|---|---|
| ecology | `game` resource (263, `off_with: wild`); the `fish` item (121) through the kinds' `taken.goods` | the kinds replace `game`; eel, salmon and lamprey give `fish` (`kinds.py:657-659`), so a wild world without `water` (`specs/wild_probe6.json`) names a good that is off: unverified, flag it |
| near | none of these; farming's (the `hen` item is `pack: [wild, farming]`, `rows.py:10`; gate at `layer.py:173`; `engine.farm` used by `_loads`, `_herds_sick`, `_crops`) | optionally requires farming |
| plants | `forage` technique (476, `off_with: wild`) | replaced by `gather wild food` (`rows.py:105`, yield `wild_forage`) |
| taking | `hunt` technique (479, `off_with: wild`); the `fish` resource (275) and item (121); `WATER_WORKS["trap"]["hold"]` (431) | `hunt` becomes `hunt the wild` (`layer.py:168-170`); set nets draw the parcel's `fish` (`layer.py:1112-1121`); trap hold (`layer.py:1084`) |
| river | `fish by hand` (647-651: `run`, `ice`, `run_gear`, draws `shallows`), `angle` (653, `ice`), `fishing rod` (657 and item 123), `fish` (275) and `shallows` (278) resources, the fish items (121-130, 167-168: the keeper bot smokes, dries, salts), `WATER_WORKS` (431-445) | its hooks read these rows' fields (`acts.ready`, `acts.extra`); the shallows rule is the wild's (`renewal.py:9-12`) |
| (salt) | `salt` (281), `brine` (282), `salt pan` (659), `boil salt` (664), `mend the brine pan` (669), `salt fish` (674) | no river link; only the keeper bot's brine pan touches them (`bot.py:223-225`). Leave them in core under `water`, or make a small `salt` package |
| willow | `cut withies` (502) draws willow | the withies chain (`willow.py:1-12`, D2-244), not the wild |

For A and B:

| split | package | rows from data.py |
|---|---|---|
| A | ecology | `game` (263), `forage` (476); the `fish` item (121) through `taken.goods`; farming's rows, optionally (hens, crops, herds) |
| A | taking | `hunt` (479); the `fish` resource (275) and item (121); `WATER_WORKS["trap"]["hold"]` (431) |
| A | river (with `water` and willow) | every `pack: water` row: the fish items (121-130, 167-168), `fishing rod` (123, 657), `fish` and `shallows` (275, 278), `salt` and `brine` (281-282), `fish by hand` (647), `angle` (653), `salt pan` (659), `boil salt` (664), `mend the brine pan` (669), `salt fish` (674); `WATER_WORKS` (the flow classes and the trap's wreck); `cut withies` (502) |
| A | weir and mill | `WATER_WORKS["weir"]`, `["mill"]` (431-445); the `water wheel` fitting (321) and its techniques `clear the leat` (612) and `water mill` (630). These are core rows the mill's gap acts on (`weir.mill_rate`, `layer.has_gap`), and they are used in worlds with no river too |
| B | wildlife | `game` (263); the `fish` item through `taken.goods`; farming's rows, optionally |
| B | hunting | `hunt` (479); the `fish` item, because a hunt takes running fish (`layer.py:2594`) |
| B | fishing | all of A's river and weir rows, the water wheel included |
| B | plants | `forage` (476) |

**A water-only world exists:** `specs/fishing/water.yaml` (water on, wild off). There, shallows and `fish by hand` must work without
the populations, and ice reads the ecology's weather (`water.py:117-136` returns `open` when the wild is off). So "river" needs
either a registration-level `requires` (runs need ecology; shallows only need `water`) or a small `water` package beneath it holding
the rows and the shallows. Of the spec worlds, 14 have wild and water, 1 water only, 1 wild only, and 75 neither.

## 5. What resists any split

| shared thing | where | who uses it | what a split needs |
|---|---|---|---|
| **the populations store** `s["wild"]["state"]` (24 keys) | made by `ecology.Model.initial`; written whole each night (`layer.py:208`) | writers: ecology (all, `layer.py:208`), taking (`pop`, `pressure`, `wary`, `wounded`, `carrion`, `runs.pulses`; `layer.py:2610-2611`, `2763-2769`), set gear (`pop`), river (`pop`, `runs`), pests (`loads`). Readers: every unit | ecology owns it; the others write through `set_wild` paths (`world.py:521`), so the paths each package may write must be declared |
| the other `s["wild"]` keys | `groups`, `traces`, `shut`, `watch` (groups); `guard`, `hits` (pests); `sites`; `legends`, `wary_seen` (taking); `river`; `eaten`; `land` | `land` read by 13 units; `watch` by river and sites; `sites` by taking, pests, river; `groups` by taking | a namespace per package under the store, or one `s[pkg]` each |
| **`kinds.py`** | 70 tables | 12 units; `KINDS` (`kinds.py:34-93`) holds land and water species in one food web; `TAKEN` (639-665) is read by 9 consumers and the core (`things.py:361`) | split by table; `KINDS`, `TAKEN`, `TRAITS` stay in ecology; the rest join the kind rows by the `rows` slot's `fields` (`kinds.rows`, `kinds.py:921-926`, is the place they meet today) |
| **the methods table** | `METHODS`, `SETS`, `FAMILIAR`, `factor`, `raise_familiar` (`methods.py:47-273`) | hunt, set nights, the river's run take (`layer.py:3442-3484`), signs; set words in `rows.py:52-64` | belongs to taking; the river requires taking |
| **the signs** | `signs.py`: 19 manifest entries; `_emit` and `kinds.R` shared by all | 9 units | each package registers its own sign functions (the `signs` hook already takes tuples per package); `_emit` and `R` go to the core or ecology |
| **the conditions vocabulary** | `cond`, `effects` (`layer.py:1399-1488`), `kinds.WHEN` | hunt, set nights, sites, groups, regimes, work notices, signs | ecology owns it; `river_run` (`1458-1462`) must be a key the river registers |
| **the night and seed spine** | `layer.py:136-265` | 10 groups | night parts and seed steps per package, plus an ecology step protocol (inputs before the step, `eff` after, a history-day hook for the runs) |
| **the switches** | `switches.py` names classes from every unit (game, fowl, fish, predators, vermin, plants, sites, runs) | the model, plants, sites, runs, the core's founders | each package registers its switchable names; ecology checks them |
| **the bot** | `bot.py`: forage, river fishing, the weir keeper in one module | plants, river, weir, set gear | split per policy (`bot_policies` already takes modules) |

## 6. Recommendation

### 6.1 Which split

**D, the measured split** (12 back-edges, modularity 0.53 / 0.61, largest package 29%):

| package | lines | holds | requires |
|---|---:|---|---|
| `ecology` | 2,306 | the store, `ecology.py`, `loads.py`, `diseases.py`, `areas.py`, `switches.py`, the core of `kinds.py`; conditions, regimes, legends, the cold's push; carrion; herd disease; work notices; sites as places (heronry, rookery, lodge, dam: `_seed_sites`, `_sites_night`, `_dam`) | core (climate, waters) |
| `near` | 1,425 | groups near villages, ranges, raids, fences and gaps, traces, scares, watch, shut; vermin at stores, cats and owls, food left out, hens; crop loads and pest work | ecology; optionally farming |
| `plants` | 367 | `plants.py`, placing, the plants' year, shared foods, foraging, the forage bot | ecology |
| `taking` | 1,617 | `methods.py`, `parties.py`, `placed.py`, hunt, set nights, the acts at sites (`site_work`, `den_work`, `young`) | ecology; optionally `near`: a hunt reads groups from the store (`group_at`, empty without `near`) and `kinds.LEADERS` (move it to ecology, or make it an optional `requires`) |
| `river` | 2,251 | `runs.py`, `river.py`, `water.py`, `gear.py`, `weir.py`, the river's night, run take, otter robbers, river signs, the fishers' and keeper's bot; the water pack's fishing rows | ecology, taking; `water` for the water-only parts |
| willow | 70 | out of the wild: into `woods` or a withies package | none (it runs in every world today) |

D's back-edges and what cuts each:

- **taking → river, 10 edges, in 4 functions.** Cut by hooks that taking owns and river fills:
  - `take.density`: the run's heads by kind and area, and its spend (`take_one`), for `hunt` and `_set_night`;
  - `set.water`: ice, reach, flow and the run's kinds at a parcel, for `_set_night` and `placed.lay` / `water_tonight`;
  - the `signs.practised` hook already takes one function per package, so the river registers its own water crafts.
- **ecology → river, 1 edge** (`cond` naming `runs.on_river`): a condition-key registry that ecology owns.
- **ecology → plants, 1 edge** (`work_notices` reading `plants.EXPERT`): plants registers its own `work.notices`, a hook that
  already exists.

Keep the weir inside the river for now. Apart, it costs 35 more cross edges and 5 more back-edges. If it is cut later, it goes
*below* the river (the river calls it 30 times), and the 5 geometry reads it makes (`_river_parcel`, `runs.net`, `on_river`) move
to a river-geometry part of ecology.

**Should the wild stay one package?** It would have zero cross edges, and history shows no split beating chance. But the units are
real (modularity 0.69 against Louvain's best of 0.78), and the river side alone is 2,251 lines with only 11 edges coming into it.
The case for cutting is strongest for willow, plants and the river, and weakest for `near`. `near` has 15 spine entries: the crops
and stores bridge is interleaved with the ecology step (`layer.py:190-254`, `w._flock_budget`). If the step protocol turns out
awkward, stopping after the river, with ecology + near + taking left as `wild` (5,348 lines), is a sound place to stop.

### 6.2 Order of cutting

Cut least coupled first, then from the top down: each package is cut while what it depends on is still in the remainder. Inversions
are edges from the remainder into the package being cut:

| step | cut | lines | edges to the rest | edges from the rest | spine entries | what it needs |
|---|---|---:|---:|---:|---:|---|
| 1 | willow | 70 | 0 | 1: the fishers' bot finds willow to cut (`bot._trap_gear`). Not an inversion: the river optionally requires willow | 2 (seed, renewal) | a home in `woods` or a withies package |
| 2 | plants | 367 | 5 | 1: `work_notices` → `plants.EXPERT`. Plants registers its own `work.notices` | 7 (placing, shared foods before and after the step, the plants' year) | the ecology step protocol (shared foods); its switch names |
| 3 | river (+ weir, + water rows) | 2,251 | 65 | 11: the 10 take reads, and `cond`'s `river_run` | 7 (the runs' history and night) | `take.density`, `set.water`, the condition-key registry, the history-day hook; `requires` |
| 4 | taking | 1,617 | 41 | 0 | 2 | `requires`; the `hunt` → `hunt the wild` rename of what people know (`layer.py:168-170`) moves to its seed step |
| 5 | near | 1,425 | 41 | 1: `_near` reads `near_people`, a row field near adds (data, not code) | 15 | the step protocol's crops and stores inputs and its `eff` output; the flock budget as data |

That is 14 edges from the remainder, and 12 of them need a hook. Other orders cost more:

- `near` before taking and the river: 18;
- taking before the river: 17 (13 of them because the river still uses taking's helpers);
- the river, then `near`, then taking: 15.

### 6.3 What packages must be able to declare first

1. **`requires` between packages**, with load order computed from it rather than from `INSTALLED`'s tuple order
   (`packages.py:41`). Today a night part or seed step can name another package's part only if that package happens to load
   earlier. Two parts with the same anchor end up in reverse load order, because each is inserted at `at + 1` (`night.py:409-413`,
   `world.py:1057-1061`).
2. **A per-world switch for a package** (its pack). Packages are installed in every world, and the slots run regardless; the
   wild gates itself in 15 places plus 9 state checks (§1). Splitting multiplies those gates by the package count unless the loader
   filters a package's slots by the world's packs.
3. **A registration's own `requires` and `unless` (P5).** The river's shallows and edge-fishing work with `water` alone, while its
   runs and ice need ecology. A hunt reads group leaders only when `near` is on.
4. **Hook points and registries that a package owns.** `HOOKS`, `RECORDS` and `REGISTRIES` are closed tables in `packages.py`
   ("each point declared once here"). D needs:
   - ecology's step protocol (inputs, `eff`, a history day);
   - its condition keys and its switch classes;
   - taking's `take.density` and `set.water`;
   - later, the river's gear-on-a-run, if the weir is cut.

   Put into the core's table, these would make the core name wild concepts. That is locality made worse.
5. **Store ownership.** Which `set_wild` paths and `s["wild"]` keys each package may write (§5), and the night record's keys. Keep
   `rec["wild"]`'s 12 keys as they are, so the journals stay byte-identical through what is a structural refactor (DR-1).
6. **Slots for the core's reads of the wild:**
   - the founders' seeded lines (`founders.py`, 13 imports);
   - the generator's land summary and gates (`landgen/write.py`, `gates.py`);
   - the core's field reads (`things.py:361`, `signs.py:1188`).

   Without these, each new package adds to the P1 breaches already counted.
