# 07: The build plan (short)

8 Dec 2026, the c2viz session, for the lean generator rebuild (WV-8, under WV-6). Replaces the first plan
(`07z_build_plan_first.md`, kept), which Zach rejected as overengineered ("nowhere that long of actual building"). Decided: DV-5.

**The rule this plan follows:** a world is judged by its checks, by range reports across seeds and by reading it, never by
byte-identity with the old generator's worlds. Old runs keep the worlds they ran on. Five steps, each a few days at most, each
shipped and tested on its own. No orchestrator, no cache, no cross-stage repair router, no definitions-hash machinery.

## The steps

| # | Step | State | Where |
|---|---|---|---|
| 1 | **The same statement gives the same world in any process.** The one order-dependent tie (`write._land`'s commonest position, by set order) breaks by sorted value; a test builds a stored statement under two hash seeds that split before. | built, 1baf57d2 | `landgen/write.py`, `tests/test_cybertron2_landgen.py` |
| 2 | **The built world as a directory**, content-addressed, in a store outside git: manifest (format, id, hashes of statement, land fields and layers, definitions, code), the statement as given, the land whole, the report, a creation record, `world.yaml` for today's engine. Seed loops write an **attempts log** (every seed tried: kept, refused by a check, set aside by the script's own wish, error). A layer a script changes after the generator is named in the manifest. A run copies the manifest and names its world. | built, f870e249 | `cybertron2/world_format/`, `landgen/write.py`, the three seed-loop scripts, `engine/run.py:keep_land` |
| 3 | **The statement checked:** a `generate:` key, a pin or a pin's word the generator does not read is refused by name. Run settings (days, cast, view, memory, prompts, bot policies, script) are kept apart: not in a world's id, not in its stored `world.yaml`. | built, f870e249 | `landgen/statement.py`, `world_format.RUN_SETTINGS` |
| 4 | **Forward stages.** `write._generate` (about 250 lines) cut into named functions, each with a typed input and its own layer out: resolve, land, places (sites, roads, names), parcels, holdings, checks, people, economy, finish. A stage may repair inside itself and otherwise refuses by name. The cut is checked by the world ids of the stored statements staying the same (a refactor's check, not a pin on the old code). Then a **range report**: one statement over N seeds, its checks and measures as a table, from the attempts log. | built: the cut (the same worlds, cells and reports on four statements, three with people) and `tools/range_report.py`; a stage's own repair and the spikes not yet | `landgen/write.py`, `tools/range_report.py` |
| 5 | **The engine reads the built world:** `World` built from a built world and the run's settings; the land held read-only outside `w.s` (`World.land`), not in every checkpoint; the day-0 spin-up (stocks, fish) moved out of the load into the generator, so the engine only reads; a different land on resume refused. Engine code: 37.4 named on the merge (D2-237). | after 4 | `engine/world.py`, `engine/run.py` |

## Deliberately not built

- **Cross-stage repair** (a later stage asking an earlier one to change): each of the eight backward requests has a forward form
  (09 §5); where two choices are tightly bound (a lake and the site beside it) they are made together inside one stage.
- **A cache keyed on stage inputs,** golden-world release numbers, per-stage generator hashes: the manifest records the code;
  nothing yet needs more.
- **Splitting `world.yaml` into layer files:** the manifest hashes each layer; the files split when the engine reads layers (5).
- **The statement grammar of 02** (musts, aims and leans, outcome features, overrides): the check in step 3 covers today's
  grammar; the new words come with the stages that read them.

## Open, for Zach

- Whether the three spikes (a lake made with its site, the living draw of households, capacity per village) go ahead (09 §5).
- QV-12 and QV-13 (world_as_built.md §11): the decisions beyond DV-5, still open.
- CR-1, with the arch session: where the gate and capacity analyses live (W-112's layout).
