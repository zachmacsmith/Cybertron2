---
id: docs/review/37_growth/02zzzq_pipeline/survey.md
kind: note
updated: "2026-12-08"
---
# 02zzzq: the forward generation pipeline as it stands (8 Dec 2026)

*note · `docs/review/37_growth/02zzzq_pipeline/survey.md`*


For [[WV-6 The generator redesign|WV-6]] (consolidating the forward generation pipeline). A read-only survey by a subagent, then spot-checked by the c2viz session
(what was re-read is marked **checked**). Line numbers as of `7d3a3606`. This is a map of what exists, not a proposal.

## 0. The findings that matter most

1. **The pipeline does not end in a world that can run.** `landgen` writes the land, places, households and (with `--people`) the
   people; it never calls `livelihoods.fill`, and `World` does not either (**checked**: the only callers are `specs/make_eelmouth.py:86`
   and `peoplegen/calibration.py:105`). So a generated world has no livelihood rows, and the run gate refuses it (P3 on every household,
   02zzzo results §1). The step that makes a world runnable lives in one hand script.
2. **Five models of capacity**: the allocator inverts the capacity formula by hand (`settle.py:306-321`, its own `hearth_heat` at
   `:60`); the check reads `capacity.node` on a World (`write.py:630-641`); again after the people (`:570-583`, another tolerance);
   `economy.check` (`economy.py:133`); `capacity/model.analyse` ([[D4-102 Carrying capacity is measured, by level, from the engine's own rules|D4-102]]) at the run's day 0. `settle.hearth_heat` and
   `engine/capacity.hearth_heat` are the same rule twice (make_peoples:43 notes they read different years).
3. **Two checks are hard-coded to pass** (**checked**): "every pin met" (`write.py:617`, "a pin not met is refused when it is placed")
   while pins fall back silently in `settle.py` (soil `:187-190`, `on: lake` `:98-100`, big river or lake to near water `:334`, `fish`
   turning wet ground to water `:394-396`); and "access gates" (`write.py:671`), required by default (`:456`) and always true.
4. **The same thing is written in several places and overwritten**: house beds and stores (`write.py:395-398`, then `spec_from_tree`
   `generate.py:470-477`, then `write.py:475-479`, copied in `peoplegen/calibration.py:58-63`); crafts and knowledge (landgen TRADES,
   `spec_from_tree`, `livelihoods.fill`, `wild.methods.seed_by_land`); the cast (`generate.py:410-414` rest Sonnet, **checked**, against
   `livelihoods.CAST` rest Haiku `:208`, **checked**, on two keys, `cast` and `skills.cast`).
5. **Fish are never generated**: landgen stocks none; four scripts add them by hand (make_water_worlds:141-172,
   make_nutrition_runs:156-171, make_peoples:287-291, make_fishing_probe:33-36); `waters.seed` then sums per body ([[OV-6 Seed each water body's resident fish at a world's making in the wild…|OV-6]], [[L-75 The generator's lakes and heat target|L-75]]).
6. **Small helpers copied**: household to node six times, road days three times, keyed draws five schemes, forward demography twice
   (`generate.simulate`, `peoplegen/forward.py`), names in four tables.
7. **Entry points**: 18 world-making scripts; 9 build worlds by hand, 5 generate then patch, 4 load a generated world and patch. Seed
   loops in three, `food_share` searches in two, `warn_only` set in seven places (02zzzp §5).

## 1. The stages in order (the landgen CLI with `--people`)

`landgen/__main__.py:12` → `write.generate` (`write.py:244`); with people, `_generate` twice: pass 1 provisional (default household
size, refuses on physics only), pass 2 with the counts pass 1 made (`:250-259`).

0. Settings: `_conf` (`:34`) = vocab.DEFAULTS + `generate:`; `_base_settings` (`:40`) reads `base:` through `world.load_spec`. Seed:
   `gen.seed`, else `spec.seed`, else 1.
1. Grid and macro shapes: `F.grid`, `M.primitives`; shapes added from place-pin words (coast, massif, island; `:276-283`).
2. Physical land: `P.build` (`physical.py:258`): compose, elevation, sea, climate, flood and accumulate three times round the
   floodplains, soils, terrains, systems, `ecology.natural`.
3. Settlement: `ST.settle` (`settle.py:562`): `choose_sites`, clearance by settled age (`ecology.settled`), targets from pins,
   `allocate` or `allocate_vacant`, `parcels`.
4. Roads, stops, wild nodes, landmarks: `R.build` (`roads.py:244`).
5. Names (`write.py:291-298`).
6. Nodes and parcels to world form (`:306-361`): resources from `_state` (PER_UNIT, GAME_PER_UNIT, quarry, seam); `land:`; soil
   clamp; brine spring if pinned; text.
7. Households, lines, buildings, herds, holders, crops (`:363-430`): trades from fixed TRADES and FARMING; every house beds 6 and fixed
   stock; the first household two oxen and a byre; the first field in barley.
8. Wild summary `wild.areas.build` on every world whatever its packs (`:436-437`); `water_body` tagged; `bounds` and `sim` set.
9. Checks (`checks`, `:602`): a World with no agents for capacity; landscape checks; refusal set `require ∪ {capacity, access gates}
   − warn_only` (`:456`).
10. People: `engine.generate.build` (`generate.py:201`): `population.build == "backward"` → `peoplegen.world.build`, else
    `tree_forward` (rejection sampling, up to 600 tries); both end in `spec_from_tree` (`:269`).
11. After the people: `_seed_ways` (`:520`); `_capacity_as_generated` (`:570`); beds and stock overwritten (`:475-479`);
    `economy.check` refuses unless `allow:` names it.
12. Predators (`_predators`, `:501`), final pass, wild pack only, never refuses.
13. Write (`W.write`, `:718`): yaml, `.cells.npz`, `.report.json`, picture.

At run time (`run.py:887`): `load_spec` merges `base:` again; the run gate (`start_gate` `:843` → `gate_check.at_start`: P1–P21,
`gates.making_gates`, `probe_making`; waivers `gate.waive`; skipped with no paid model; `--ungated`); then `World(spec)`
(`world.py:119-300`): packs, parcels (forest seed, resources by pack, default grass), roads, buildings, herds, households and agents,
claims, positions, knowledge seeds, `waters.seed`, the wild layer (`WL.seed`: history, runs, plants, sites, `methods.seed_by_land`,
hens), shallows, ice.

Without `--people`: one pass, no economy or predator checks, `lines`/`bounds`/`sim` but no agents; such a file cannot be loaded as a
World (`world.py:221` needs `agents`; inferred).

## 2. Entry points

| Entry | Runs | Live? |
|---|---|---|
| `python -m cybertron2.landgen` | all of landgen; two passes with `--people`; no gate | `twin_bays_gen.yaml`, `ladder/*_gen.yaml`; tests call `W.generate` directly (18 calls) |
| `write.generate` called from scripts | as above | make_ladder:68, make_water_worlds:437 and :461, make_nutrition_runs:250, make_peoples:349, make_wild_region:305, calibration:306, peoplegen/calibration:42 |
| `python -m cybertron2.engine.generate` | people only on a hand-made base; no land, no checks | wide_s7, hamlet_s1, region_s1, valley_s5, combe and others; wide_s7 in 4 tests |
| `peoplegen.world.build` | through `generate.build`, opt-in | tests only; no committed spec sets `population:` |
| `gate_check`, `economy`, `gates` mains | checks on a world file | CLI |
| `run.run` | load, gate, World | every run |
| Hand-built (9): fishing_probe, wenbridge, takeover, goal_probe, food_probe, harm_probe, violent_probe, frontier, plenty | literal worlds | live for their probes |
| Generate then patch (5): ladder, water_worlds, nutrition_runs, peoples, wild_region | `generate(people=True)` then patches | their outputs in specs/ (wild_region's not found) |
| Load generated and patch (4): eelmouth (the only `LV.fill` caller), eelmouth_small, runs_models, wild_tests | patches | eelmouth in 9 tests |
| `make_calibration_worlds.py` | land, no people, spare seeds | summaries in git |
| `peoplegen/calibration.py` | land, a copy of write.py's people step, economy, `LV.fill`, gate | CLI |
| `seed_water_traps.py` | traps added to written water worlds | one-off fix |

Apparently dead: `vocab.DEFAULTS["incision_m"]` ("no longer read", `vocab.py:28`); `peoplegen/write.py`'s `names` and `spec` (only
`evaluate` and `examples` use them).

## 3. Duplication (beyond §0)

- Grass: `vocab.PER_UNIT` rough grazing as 30 × share against `World`'s default grass from `PHYSICS.cattle.grazing` (`world.py:156-162`).
- Plants and game: landgen PER_UNIT and GAME_PER_UNIT, then the wild pack replaces plants (`wild.py:117`) and switches the old game off.
- Keys with different defaults: `bounds` and `sim` (landgen `write.py:446-448` against `generate.py:93, 240, 257`; **checked**. The
  generator always sets its own before calling the people build, so the engine's defaults apply only to `engine.generate` run on a
  hand-made base); `seed` (1, 1, 0 in `livelihoods.fill`); lakes (`lake_km2` 1.0 at `settle.py:98` against `lake_min_km2` 0.3; related,
  not the same quantity).

## 4. Patches, retries and fallbacks

In the generator: the two-pass resize; `tree_forward`'s reject-and-retry; the silent pin fallbacks (§0.3); shapes from words;
`warn_only` and `allow`; the two hard-coded checks; failures swallowed into the report (capacity `:642-643`, predators `:513-514`).
At World build: `renamed` techniques, `_fit_seed_free`, default grass, hens and `seed_by_land`, "hunt" copied to "hunt the wild". At
run start: `gate.waive`, `--ungated`. In scripts: seed loops (make_water_worlds:510-522, make_wild_region:315-326,
make_nutrition_runs:261-269, calibration spare seeds), `food_share` searches (make_ladder:79-99, make_peoples:363-376), fish by hand,
every person replaced (make_peoples:185-270), `LV.fill` (make_eelmouth:86), traps afterwards (`seed_water_traps.py`), `warn_only` (seven
places), checks run before patching (make_water_worlds:461 then :470).

## 5. Seams and coupling

- Import cycles: `engine.run` → `landgen.gate_check` → `landgen.gates` → `engine.run`; `landgen.write` → `wild.areas` → `landgen.vocab`;
  `capacity.model` → `landgen.economy` → `capacity.cal`; `landgen.settle` imports `engine.capacity`, `forests`, `data` at module level.
- Private internals used across modules: `peoplegen/calibration.py` uses `W._merged_for_people`, `W._base_settings`;
  `livelihoods.fill` uses `founders._hh_node`, `founders.Ctx`; `settle` uses `P._spread`.
- Module state: `packs.CURRENT` set by every `World()` (**checked**, `packs.py:19, 35`); landgen builds about four Worlds a pass, so
  generation changes it as a side effect. `founders._NETS` cached by `id(land)`. `tree_forward` mutates the caller's
  `base["lines"][*]["place"]` (**checked**, `generate.py:217-222`).

## 6. Tests

Covered: landgen through `W.generate` (`test_cybertron2_landgen.py`, 26 tests; settle, roads, names, ecology only through it); people
forward and backward (`test_cybertron2_peoplegen.py`, `package_d`, `package_f`); `livelihoods.fill` and founders (`lines`,
`founders_places`, `stage4_people`); the gate (`start_gate`; `conftest.py` replaces it in every other test); `waters.seed`
(`water_bodies`, `water5_*`).

No test found: the landgen CLI and `write.write`; `picture.py`; `_predators`; the two-pass resize as such; `make_calibration_worlds.py`
and `peoplegen/calibration.py`; the make scripts but eelmouth; `seed_water_traps.py`; `run.day0_capacity`.

Unclear: whether `twin_bays_gen.yaml`'s output was ever committed; where make_wild_region writes its world.
