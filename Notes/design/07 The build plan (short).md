---
id: docs/review/37_growth/02zzzq_pipeline/design/07_build_plan.md
kind: note
updated: "2026-12-08"
---
# 07: The build plan (short)

*note · `docs/review/37_growth/02zzzq_pipeline/design/07_build_plan.md`*


8 Dec 2026, the c2viz session, for the lean generator rebuild ([[WV-8 The lean generator rebuild, built|WV-8]], under [[WV-6 The generator redesign|WV-6]]). Replaces the first plan
(`07z_build_plan_first.md`, kept), which Zach rejected as overengineered ("nowhere that long of actual building"). Decided: [[DV-5 The generator is rebuilt now, lean|DV-5]].
Rewritten 8 Dec after Zach asked why nothing had been rebuilt ("Was lean rebuild no rebuild?"): the groundwork (part B) was
built first and named the rebuild; the rebuild is the stages (part A), each judged by range reports and by looking at the
worlds, never by matching the old generator's worlds ([[DR-1 Substitute, don't layer|DR-1]]).

## A. The stages rebuilt

| # | Stage | State | What changed, and how it is judged |
|---|---|---|---|
| A1 | **A lake made with its place** (design 04 §3.2.4) | built, 7870d9cf | A lake is stated by its area (`area_km2`, `near` a place or `at_km`), cut into the drained land at most `lake_cut_max_m` (6 m, calibrate; [[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]]), with banks, checked by the land's own flood; a place `on: lake` sits on its shore. Removed: the laid bowl, the laid-lake quota exemption, settle's fall back to any lake. Lake world, 10 seeds: 0 refused, 8 pass its own check (old: 3 refused, 7 pass); the lake 2.5 km² every time (old: 6 to 94 km² for a 2 km² pin). `design/lake_old_new.png`. |
| A2 | **People made once** (the double pass killed) | built, this commit | The people are made for the households sited before any land is laid out (forward: the tree; backward: the present households), and the land is sized to them: the generator runs once, not twice. Village names read the land around the site (they are drawn before the parcels). Removed: the second pass, `_people`, `_names`, the provisional checks, the "capacity, people as generated" check (the capacity check now holds the people made). Lake world: the same people and lakes on 9 seeds, about half the time. |
| A3 | **Each household's living drawn** (design 05 §3.2 step 3; P11) | built, 657b15e4; its layering removed by A3b | `landgen/living.py`, from the prototype `proto/landfill/uses.py`: a village affords the built livings its parcels fit (and the miller where pinned `has: mill site`); its first household takes its food living, the rest are drawn to meet the most needs unmet within a day; farming second where a household holds a field; unmet needs reported with their lever; the run gate inside the stage (a living whose land or inputs are not in reach is barred and the draw made again; the round with the fewest refusals kept). 18 configurations, seed 1: 16 pass the run gate (before: none). Left: the food living is a fixed order (farmer first; 05 wants the greatest food from the ground, which needs A4); fishers are drawn only for a gear need; P5 and M1 refusals are the fill's (board, 37.2). Whether the run gate refuses at generation: [[QV-14 Whether a generated world whose households fail the run gate is…|QV-14]]. |
| A3b | **The holdings follow the living** ([[DV-6 All generator code|DV-6]]; design 05 §3.2 steps 3 to 8) | built, this commit | `landgen/society.py` replaces `make_holdings`' tables (TRADES, FARMING, one stock table and two cows for every house) and `living.py`. The living is drawn before the people are written, from the land and the rows alone (a smith only where a seam is within a day); the ground held, the capital (a forge, a mill, a salt house on the spring, a weir on the river, a smokehouse on waste ground, as many as the household will have experts), the herds (sized to the grazing held, stocked at 0.65), the byres, and each house's beds and stores (the household's mouths to its first own harvest and 4 days) follow from it, with a line of why for each in the report. The people are written with no crafts; what they know, their trade, what they attend to and a youth's aim come from the fill. The run gate's rounds write the holdings again for a barred living; the wild methods a household knows by its land (the engine's `seed_by_land`) are read from one built world, so their gear's maker is a need. 18 configurations, seed 1: 18 of 18 pass the run gate (A3: 16; the two P5 refusals are gone only because no hunter-and-farmer household is drawn there). Lake world, seeds 11 to 13: 2 of 3 pass (11: the fill's gill net needs stone); the lake village draws no fisher ([[LV-2 A lake or river village draws no fisher|LV-2]]: the food living waits on A4). Engine changes (37.4 named on the merge): `generate.spec_from_tree` reads a line's crafts as optional; the farmer row's seed and harvest specialism names `select seed`, which no row held (board); world shape version 16 (a weir's keys). Suite: 981 passed, 18 skipped; seven wild tests that leaned on the old worlds (a herd in every house, one field sown, 16 lucky nights) now set up what they test. Whether every house keeps a cow: [[QV-15 Whether every farming household keeps a cow or two on the common, or…|QV-15]]. |
| A4b | **One layer file per stage** ([[DV-7 The built world is split into one layer file per generator stage|DV-7]]; first, [[DV-10 A4b (one layer file per stage, a runner that starts from any stage)…|DV-10]]) | built, this commit | `landgen/layers.py`: each stage's output kept as data (land: every array and fact of the land; places: settlements with parcels, roads, the people planned, the land fields the stage changed; society, people, livelihoods: the world's top-level parts each set). A built world (format 2) holds them as `stages/<stage>.json` and `.npz`, hashed in the manifest. `generate(..., start=, before=)` and `python -m cybertron2.landgen --from WORLD --start STAGE [--layer STAGE=FILE]` build from a stage with the layers before it, an edited one among them; the creation record names the world built from and the layers edited. A build from each stage gives the same world, cells and report as a whole build (test, and fen with islands, twin bays). JSON ([[OV-18 Write the stage layers as JSON, as planned, not YAML|OV-18]], Zach 8 Dec): the generator writes a road's stretch numbers as text (the engine reads them as numbers), and a layer part whose keys are not text is refused by name. No caching ([[LV-1 Generator caching|LV-1]]). Starting late saves little time yet: the livelihoods stage and the finishing checks are the slow part (fen with islands 26 s whole, 17 s from livelihoods). |
| A4 | **The capacity interface** ([[DV-10 A4b (one layer file per stage, a runner that starts from any stage)…|DV-10]], [[DV-11 A4 is the capacity interface only|DV-11]]) | built, this commit | `capacity/interface.py`: everything the generator asks of capacity (the needs it reads; a bearer's need a night and over nights; a year's and a run's cold; what a unit of land and a parcel give a year; what a place keeps). `landgen` (settle's land sizing, the capacity check, the economy checks) calls it and nothing else of capacity (guard test). Behind it today's numbers, unchanged (five configurations give the same worlds and reports); settle's and economy's own heat sums removed (one heat sum, in the interface). Not in A4 ([[DV-11 A4 is the capacity interface only|DV-11]]): the engine's needs (heat one need among them), built by Zach with arch; the full model behind the interface; which level [[D2-161 Seed nodes below what they sustain|D2-161]]'s 60 to 70 % is read against (05's open question 1; on fen with islands and twin bays the villages are at 1.0 to 1.4 of what their land keeps "as it stands" and 0.15 to 0.25 "worked"); [[OV-17 Design the one capacity model to grow with the engine|OV-17]]'s guards. |
| A4c | **The society's two stages, holdings and work** ([[DV-13 The society is made in two stages|DV-13]]) | built, 8 Dec | Stages and layers renamed `holdings` (each household's living and its capital) and `work` (each person's knowledge of work, keepers and gear, solved together by `livelihoods.fill`, then the gate, whose refusal redraws the holdings); world format 3. The work stage writes into each person's `knows` what the engine's load would add (`society.known_at_load`: methods by the land, the craft known somewhere, the mason's walling): on fen with islands the file's crafts go from 223 to 334, and the state at load is identical (339 records, every level, skill and source), as on twin bays (208 to 309; 316). One change in runs: `perceive.seed` takes a person's interests from the file's crafts, so people who know a method by the land now have its tags ("hunting" for nearly everyone on both worlds), which raises the relevance of hunting signs and lets them read signs that need the hunting skill. Not built: the elder rules ([[QV-16 Whether knowledge|QV-16]]); the load's own seeding stays for hand-written worlds (37.4, A5); a person's familiarity with the wild kinds is still made at load. |
| A5 | **The engine reads the built world** | after A4 | `World` built from a built world and the run's settings; the land held read-only; the day-0 spin-up moved into the generator. Engine code: 37.4 named on the merge ([[D2-237 Code changes live under a thread|D2-237]]); the package cut ([[CR-1 Package cut and gate placement conflict between generator redesign|CR-1]]) agreed with arch first (board, a8f3888f). |

## B. The groundwork (built first)

| # | Step | State | Where |
|---|---|---|---|
| B1 | The same statement gives the same world in any process (the one set-order tie broken by sorted value; tested under two hash seeds). | built, 1baf57d2 | `landgen/write.py`, `tests/test_cybertron2_landgen.py` |
| B2 | The built world as a content-addressed directory in a store outside git, with a creation record; seed loops write an attempts log; a layer a script changes after the generator is named in the manifest. | built, f870e249; fixes c6738314 | `cybertron2/world_format/`, the seed-loop scripts, `engine/run.py:keep_land` |
| B3 | The statement checked: a key, pin or word the generator does not read is refused by name; run settings kept out of a world's id. | built, f870e249 | `landgen/statement.py`, `world_format.RUN_SETTINGS` |
| B4 | `write._generate` cut into named stages; `tools/range_report.py` (one statement over N seeds, its checks and measures). | built | `landgen/write.py`, `tools/range_report.py` |

## Deliberately not built

These are c2viz's choices for the lean plan, drawn partly from a review Zach pasted from another model (8 Dec); none is a decision of Zach's. The layer files, which this list once deferred to A5, are now [[DV-7 The built world is split into one layer file per generator stage|DV-7]] (after A4).

- **Cross-stage repair** (a later stage asking an earlier one to change): where two choices are bound (a lake and the place
  beside it, the people and the land sized to them) they are made in one stage, in order. One exception, built in A3b: the run gate cannot run before the people are made, so a
  living it refuses is barred and the holdings are written again (at most four rounds).
- **A cache keyed on stage inputs,** golden-world release numbers, per-stage generator hashes.
- **The statement grammar of 02:** new words come with the stages that read them (A1 brought `area_km2`, `near`, `at_km`).

## Still to cut ([[OV-11 Add a cut step to the lean rebuild's plan|OV-11]])

Cut 8 Dec (Zach: "Removing the legacy routes from generator yes"): checks that swallowed a crash (the predators' check passed as
"not checked"; the capacity check refused with the error) now raise; dead code (`gates.making_report`, `ecology.BAND_NAMES`); the
scripts nothing reads (`make_wild_region`, its run published; `make_wild_tests`, never committed; `make_eelmouth_small`,
`make_runs_models`, their files kept; `seed_water_traps`, a one-off fix; `peoplegen/calibration`, [[WV-2 The backward family-tree build bridged into world generation as an…|WV-2]]'s measurement, its results
kept); the generator keeps rain in a world's cells, so the calibration worlds' copy of the climate step (which crashed on w12) and
their copies of the soil tables are gone.

Left, each until what it waits on:
- **The people's two builds** (forward simulated, backward built): [[OV-16 Cut the people stage to one build|OV-16]], [[Q-45 The generation redesign|Q-45]]; compared side by side ([[OV-20 Evaluate the two people builds|OV-20]]).
- **The scripts still used** (their frozen files are read by tests and CI; each patch becomes a statement word or a stage, as
  02_statement.md §4.2 to §4.4 lays out): `make_ladder` (a `burden` aim, `holds` and herd words), `make_water_worlds` and
  `make_nutrition_runs` (fish stocked by a stage, not `water_stocks`; `crafts`, `things`, `stores`, `not: [farming]`), `make_peoples`
  (backward `members` stated; it replaces every person after the land is sized to others), `make_eelmouth` (tests call `remake`),
  `make_calibration_worlds` (its table as twelve statements and a range file).
- **The files beside each world and `keep_land`'s fall back:** after A5.

## Open, for Zach

- [[Q-45 The generation redesign|Q-45]]: whether the backward people build becomes the default (A3 is built for both). The default is forward; backward is the statement's `population: {build: backward}`. With A3b, the 18 configurations at seed 1 pass the run gate 18 of 18 either way (backward: 28 people in 17 of them). Backward people at one seed are the same households in every configuration (Bell 6, Cole 4, Holt 5, ...): the households are drawn from the seed and the surnames, which do not read the land; forward varies (25 to 39) through its simulated history.
- [[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]]: the lake stage shapes the land for one stated fact (a lake), within 6 m; the rest of the question stays open.
- [[QV-12 The generator redesign's ten decisions|QV-12]] and [[QV-13 The design package's five decisions beyond QV-12|QV-13]] (world_as_built.md §11).
