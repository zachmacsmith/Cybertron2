---
id: docs/review/37_growth/02zzzq_pipeline/design/07z_build_plan_first.md
kind: note
updated: "2026-12-08"
---
# 07: The build plan (the integration of 01 to 06)

*note · `docs/review/37_growth/02zzzq_pipeline/design/07z_build_plan_first.md`*


**Superseded (8 Dec):** Zach rejected this plan as overengineered and dropped byte-identity ([[DV-5 The generator is rebuilt now, lean|DV-5]]). The plan now is the short
`07_build_plan.md`; this first version is kept for its reconciliation of 01 to 06 (§2) and its gaps, which still hold as notes.

8 Dec 2026, the c2viz session, for the generator redesign's design package ([[WV-7 The generator redesign's design package|WV-7]], under [[WV-6 The generator redesign|WV-6]]). Written by the integrator after
reading 01 to 06 in full and checking a sample of each one's claims in the code (each document's commit message says which).

**Status:** design for review. Nothing here is decided and nothing is built. The decisions this plan waits on are in §6; the
ten of [[QV-12 The generator redesign's ten decisions|QV-12]] are `docs/cybertron2/proposals/world_as_built.md` §11.

## 1. What the package holds

| Doc | Covers | Items | S / M / L | What it delivers when built |
|---|---|---|---|---|
| 01_world_format.md | the built world on disk, ids, manifest, creation record, versions, compile to `world.yaml`, the run's link to its world | F-1 to F-16 | 6 / 8 / 2 | a world is a directory with every layer, hashed, and a run names the world it ran on |
| 02_statement.md | the statement grammar, strengths, outcome features, overrides, checks, `base:`, the settings file, four scripts rewritten | S-1 to S-16 | 9 / 6 / 1 | one validated file that says what world is wanted; nothing dropped silently; run settings apart from the world |
| 03_orchestrator.md | the stage contract, keys, cache, repair routing, versions, golden worlds, the package cut | O1 to O20 | 9 / 8 / 2 (O20 sized in the stages' items) | stages with declared reads and writes, a cache, determinism under any process, the generator and the engine as separate packages |
| 04_land_features_places.md | land, features (the stated lake, prototyped), climate, settlement | [[L-1 Signs of slow change on long journeys|L-1]] to [[L-20 The catalogue's later kinds|L-20]] | 6 / 13 / 1 | the land saved whole, water bodies as records, the lake asked as an outcome, places as cell groupings |
| 05_society.md | holdings, people, livelihoods and knowledge, the run gate as stage checks, one capacity model | P1 to P19 | 7 / 10 / 2 | the society made whole at build: livings, holdings, people, kit, knowledge; no society fact made at load |
| 06_ecology_engine.md | the ecology at day 0, the load as a read, `World.land`, bodies, primitives, migrations, the run's refusals | E-1 to E-22 | 8 / 12 / 2 | a load that reads (3.8 s to about 0.05 s), fish in one unit, clearing that reaches habitat, runs that refuse another world |

113 items as written. After the merges of §3, about 108. By the documents' own sizes (S half a day, M three days, L seven) that
is about 250 working days of a session. These sizes are guesses by the authors, not measurements; §5 groups the items so that
the first useful result comes from the first 5% of the work, not the last.

## 2. Where the documents disagree, and the call taken

The frame (00) made each document the authority on one thing: 01 on field names and ids, 02 on the statement's keys, 03 on the
stage interface and packages, 04 to 06 on their stages' algorithms. The calls below follow that rule unless the row says why
not. A row marked **Zach** is not the integrator's to take and is also in §6.

| # | Topic | The documents | The call | Why |
|---|---|---|---|---|
| R1 | **The plan order** | frame: `land, features, climate, settlement, holdings, people, livelihoods, ecology`. 04: climate after settlement. 05: `settlement, holdings, people, ecology, livelihoods`. 06: ecology before livelihoods | **`resolve, land, features, settlement, climate, ecology, holdings, people, livelihoods, finish`** | 04 and 05 each moved one stage and 06 confirmed one. This plan also moves ecology ahead of holdings, which none of them did. 06 found that ecology reads only `settled` of the society, and that is already on each area from settlement. 05's holdings rank livelihoods by `capacity.sources`, which reads the stocks ecology makes; in 05's order that is a cycle, closed only by building an engine `World` (O15's problem). With ecology first, holdings read the ecology layer. **To check before P11:** that no ecology part reads a field holdings writes (06 lists hens and stores as holdings', not inputs). 03's plan is a sort of declared reads, so this is a declaration and not a code change |
| R2 | The land's file and its fields | 01: `land/grid.json`; `h`, `level`, `acc`, `f`, `c`, `slope`, `temp`, `depth`; `lake` moves to features. 04: `land/land.json`; `h_m`, `surface_m`, `acc_km2`, `above_river_m`, `sea_km`, `slope_deg`, `temp_c`, `soil_depth`; `lake` kept in land; adds `hollow_m`, `channel_m`, `stream`, `sys_w`, `exposure`, `position`, `wild_pref` | **01's file names and field names; 04's meanings and 04's added fields, named in 01's style** (`hollow`, `channel`, `stream`, `sys_w`, `exposure`, `position`, `wild_pref`). `h` under a lake is **the bed** (04, [[L-9 Disease (mortality, the sick, immunity, nursing, a healer)|L-9]]) and `level` is the water's surface; a lake cell is `level > h` and not sea, so no `lake` bool is stored in land. Units stay declared in `grid.json`'s `fields`, as 01 has it | 01 owns names; 04 owns what the land computes, and 04 found the lake-bed fault (`physical.py:178`, checked) |
| R3 | **Ids** | 01: `<kind>:<parent>:<key>`; parcel `parcel:<place>:<lowest cell>`; reach by its most downstream cell; area `area:home:<place>`; `climate.json` keyed `nodes`. 04: `lake:c<cell>`, `reach:c<lowest cell>`, parcel `<node>/<use>-<n>`, area `home:<node>`, `climate.json` keyed `places`. 06 follows 01 and adds `site:<parcel>:<kind>`. 05 adds ids for the dead | **01's table throughout**, plus three new rows: `site:<parcel>:<kind>` (06), the dead `person:<household>:<name>` in `tree[]` and `events[].who_ids` (05), and a stated lake keyed by its stated name (01 already allows it). 04's open question 8 (parcel ids under a re-cut) goes away | 01 owns ids. 04's parcel id reads better but renumbers on any re-cut of one use. 01's id renames a parcel only when that parcel itself changes |
| R4 | Where a household's living, hands, memories, keepers, ties and events sit | 01: rows in `livelihoods.json`, `society.hands`, `people.persons.<p>.memories`, a building's `keeper`. 05: living and the present in `society.json`; `livelihoods.persons.<p>.hands`, `.memories` (rendered from `people.events`); `livelihoods.keepers`; `people.ties`, `people.events` | **05's placement**; F-12's field table and F-4's compile follow it | the rule all six share (a later stage never edits an earlier layer) forces it; 05 §3.7 lists every move |
| R5 | The one heat rule | 03, 04: `engine/capacity.py`'s `hearth_heat`, moved to `defs/rules/keep.py`. 05: `capacity/fuel.hearth_heat` (H3) | **H3**, in the capacity level (03's open question 2: capacity is its own level, taken) | H3 reads where the people are and the calendar's cold nights ([[D4-111 Every weather query names its place|D4-111]]), and gives H1's number when every winter night is cold (05 measured 24.0 on all three twin-bays villages). Proof needed on the golden worlds: `test_capacity_one_model` |
| R6 | Determinism | 03: 16 hash seeds. 04's T1: three | **16**, for every stage; 04's T1 follows 03 | the fault was found in 2 of 11 seeds; three would often miss it |
| R7 | A definitions mismatch when a run starts | 01: refuse unless a flag. 03 and 06: re-admit and warn at the start; refuse on resume | **03 and 06's**, as the working default. **Zach** (06 open question 6) | a definitions change follows nearly every engine commit; decision 2's answer is a rebuild, which a run can prompt |
| R8 | The fish unit | 01's example: `meals`, `renewal: fast`. 06: kg, the year clock's rule | **kg** (06 owns the ecology). The change in behaviour is gated by E-14 and E-15 and by **Zach** (§6, [[D2-316 A runs world means a water-only world|D2-316]] held by catch or by richness) | 06 measured one reach holding 8.8 goods for people and 23,862 kg in the food web |
| R9 | The attempts log's key | 01: `statement.yaml`'s bytes. 02: a hash of the parts without `name` and `notes` | **02's parts hash** keys the log and the cache; the byte hash is kept as a second field | renaming an arm should not start a new log |
| R10 | Pin verdicts | 01: `met, repaired, refused, waived`. 02 adds `gap` (an aim short) and `ranked` (a lean); a must cannot be waived | **02's set** | aims and leans need a verdict that is not a failure |
| R11 | Override targets | 03: an id. 02: an id or a selector, resolved to ids before the orchestrator applies it | **02**; 03's rule is unchanged | scripts never know a drawn thing's id |
| R12 | Statement paths for the society | 05 writes `society.households.<h>.living`, `.members`, `society.span_years`, `society.off`. 02: `places.<p>.households.<h>.livelihoods`, `.members`, `society.span_years`, `society.off_map` | **02's keys** in the statement; 05's names stay for the layer fields | 02 owns the statement |
| R13 | The legacy finish | the proposal §7: old worlds built once through the pipeline, never finished at load. 06: `engine/legacy_seed.py` stays in the engine, one implementation with two callers, a disk cache | **06's**, as a named exception on 03's import allow-list, removed when the last legacy file has a statement (S-14, S-15) | 130 hand-made files and 128 `World(` call sites cannot wait; the engine may not import the generator |
| R14 | Where reaches are cut ([[D2-222 The environment's places|D2-222]]) | 04: from the river (R2). 06: designs both, takes neither | **Zach** (§6). Build the grain-free parts first (06's order): E-14 sizes a body by its facts under either | it re-reads [[D2-222 The environment's places|D2-222]] and [[D2-229 One fish stock per water body|D2-229]]'s "per reach" |
| R15 | Acting on a water body | 04: a shore strip pointing at the body. 06: option A (through a parcel) now, B (from any place in reach) after the load split | **A** for now ([[L-14 Clothing|L-14]] required). B is **Zach**'s ([[QV-12 The generator redesign's ten decisions|QV-12]] decision 7), together with whether anyone can hold a body | 06 §3.11 item 5: under B an unowned mere is a commons by construction |

### 2.1 Assumed by one document, designed by none

These must be written into the named document's items before the dependent item starts.

| # | Needed by | What | Goes to |
|---|---|---|---|
| G1 | 05's P11 (`affords` by source) | a **mill site** and a **water body that carries fish** as feature records with ids; 04 makes neither (grep: no `mill site` in 04) | 04: an item after [[L-6 Overlapping fuse events in depth|L-6]] (mill sites from the fall of a reach; fish kinds by body from 06's zone) |
| G2 | 06's E-14 (`kg_ha` by zone) | a body's **zone** or ecosystem; 04 gives `width_m`, `depth_m`, `temp_c` and no zone | 04's [[L-6 Overlapping fuse events in depth|L-6]] adds `zone` from the body's kind, size and temperature; the table itself is 37.2's ([[D2-228 Calibrate across a distribution of worlds|D2-228]]) |
| G3 | 05's P6 (people) | the **climate's past** (hard years over the people's 80-year span); 04's climate stage stores no past, and 06's ecology `history` covers 10 years | a small item under 04's [[L-17 Aims (cybertron 1's goals, edited)|L-17]]: a keyed series of hard winters over `span_years`, from the same scheduler 06 makes pure (E-3) |
| G4 | 02's settings (S-9) | **seats** (`head`, `keeper`, `capable`, `rest`, `youth`), which 02 says the livelihoods stage writes; 05 does not mention seats | 05's P9: write `livelihoods.persons.<p>.seat` (today's cast rule, `livelihoods.py:453-467`) |
| G5 | 05's P11 | an **off-map place** as a node 05 can name | 04's [[L-11 Fences, hedges and walls for herds|L-11]]: an `off_map` node with no cells, stated only (02's `kind: off_map`) |

## 3. Items merged

| Kept | Merged into it | Why |
|---|---|---|
| F-1 | O1, [[L-1 Signs of slow change on long journeys|L-1]] | the same fix (`write.py:82`) and test; owner 37.2 for the fix, c2viz for the 16-seed test |
| O3 | F-9 | `engine_sha`; F-9's `WORLD_SCHEMA` comparison on resume joins O3; E-18 depends on O3 |
| F-7 | [[L-2 Scavengers, with wild animals that attack herds and hunters and are…|L-2]] | the land saved whole; [[L-3 (Closed 2 Nov|L-3]] (discharge) and [[L-4 Wind direction|L-4]] (natural cover) follow it |
| F-5 | the `report.pins` part of S-1 | S-1 keeps validation only |
| F-2 (`format/ids.py`) | the id parts of [[L-13 Economy options kept out of the first worlds|L-13]] and P4 | one id module; [[L-13 Economy options kept out of the first worlds|L-13]] and P4 keep their stages' use of it |
| O20 | P18, E-16 | key scheme 2, done per stage, each with its own release |
| O12 | P3 | the gate's two faults are fixed where admission is moved |
| O13 | P5 | the split of `engine/generate.py` is one piece of work |
| F-15 | [[L-19 Further verb modifiers (going quietly, working carefully)|L-19]] | c2viz reads the store and the layers |

## 4. The layers, in plan order

| Stage | Writes | Owner ([[D2-237 Code changes live under a thread|D2-237]]) |
|---|---|---|
| resolve | `statement.yaml`, the definitions snapshot | c2viz |
| land | `land/grid.json`, `land/cells.npz` | 37.2 |
| features | `land/features.json`, `land/features.npz` | 37.2 |
| settlement | `places.json`, `places.npz` | 37.2 |
| climate | `climate.json` | 37.2 |
| ecology | `ecology.json` | 37.4 |
| holdings | `society.json` | 37.2 |
| people | `people.json` | c2viz |
| livelihoods | `livelihoods.json` | 37.2 |
| finish | `report.json`, `world.yaml` (compiled), the admission stamp | c2viz (admission 37.4) |

Beside them: `manifest.json`, `creation.jsonl`, `attempts/<parts hash>.jsonl` (01, 03).

## 5. Milestones

Each milestone ends in a state the repository can stay in. "Identical" means 03's test: the compiled `world.yaml`, cells and
report byte-equal for the golden statements under 16 hash seeds, and for engine steps the day-0 state's hash (06 §4).

### M0. Ground (about 9 days; no decision beyond a go)

| Items | Owner | What changes |
|---|---|---|
| F-1 (with O1, [[L-1 Signs of slow change on long journeys|L-1]]) | 37.2, c2viz | the generator gives the same world in any process. Changes the worlds where a tie fell the other way (`ladder_b13_gen` among them), listed in the commit |
| O2 | c2viz | the import ratchet with today's graph as its allow-list |
| O3 (with F-9) | 37.4 | `engine_sha` beside `code_sha`; resume compares it |
| O4 | c2viz | `format/keys.py` with scheme 1 (today's bytes) and scheme 2 |
| S-1 | 37.2 | version-0 statements validated: today's silent drops refused (none of the 11 statements in use holds one, 02 §2.1) |
| E-1 | 37.4 | the road heading (an engine bug: `_heading` is always empty, checked) |
| E-2, E-3 | 37.4 | the spin-up, the draws and the climate scheduler as pure functions; state identical (T1) |

Gate: Zach's go ([[OV-10 Fix the generator's cross-process nondeterminism found 8 Dec|OV-10]] is the determinism fix's offer); E-1 to E-3 land after the stable engine's tag `engine-runs-1` ([[W-111 Priority thread a|W-111]]),
which is not yet pushed.

### M1. The world kept and recorded (about 18 days; today's generator)

F-2, F-3, F-5, F-6, F-7 (with [[L-2 Scavengers, with wild animals that attack herds and hunters and are…|L-2]]), [[L-3 (Closed 2 Nov|L-3]], [[L-4 Wind direction|L-4]], F-8, F-10, S-2. Every generated world becomes a directory: the manifest with
hashes, `statement.yaml` kept, `report.json` with every pin's verdict, `creation.jsonl`, the attempts log (the three seed loops
write `set_aside` lines, so `make_water_worlds.py`'s silent `ok()` drops are counted), the land with every field. A run
records the world it ran on and refuses a resume on another. `world.yaml` stays identical.

Gate: [[QV-12 The generator redesign's ten decisions|QV-12]] decision 8 (where built worlds live) for F-8 and F-10; the rest needs only the go.

### M2. Today's pipeline as stages (about 55 days; identical)

O5, O6, O7, O8, F-4, O9, O10, O11, F-11, F-12, S-3, P1, P2, [[L-5 Building on landmarks|L-5]], [[L-6 Overlapping fuse events in depth|L-6]], [[L-11 Fences, hedges and walls for herds|L-11]], [[L-17 Aims (cybertron 1's goals, edited)|L-17]], E-4, E-5, O16. The contract, the cache, stage
hashes and golden worlds; today's code wrapped as the ten stages with declared reads and writes; the compile to `world.yaml`
proved byte-identical; `defs` assembled outside the engine; the statement reader. The ecology stage writes `ecology.json` and
the test compares it with what the load makes (06 T2): that comparison is what unblocks M3.

Gate: [[QV-12 The generator redesign's ten decisions|QV-12]] decisions 5 (linear stages with repair) and 10 (the generator as its own package).

### M3. The engine reads a built world (about 46 days; state identical)

E-6, E-7, E-8, E-9, E-18, O12 (with P3), O13 (with P5), O14, O15, O19, F-13, S-8, E-10, E-11, E-12, P14. `open_world` and the
legacy finish; the load as a read; admission in the engine, apart from the generator; the capacity model on a `WorldView`
(O15, which needs E-5 and E-6); hand-made worlds through the format; `World.land` out of state; typed wild primitives.

Gate: [[QV-12 The generator redesign's ten decisions|QV-12]] decisions 1 (a world complete at day 0), 4 (hand probes with no land), 6 (the format may change under a version).

### M4. New behaviour, one release at a time (about 95 days; each step changes the worlds that use it)

| Group | Items | Gated by |
|---|---|---|
| The lake as an outcome, the land's repair | [[L-7 Waiting on a road for camps, tolls, patrols and ambushes|L-7]], [[L-8 Herds wandering onto edges|L-8]], [[L-9 Disease (mortality, the sick, immunity, nursing, a healer)|L-9]], [[L-10 Irrigation|L-10]], [[L-12 (Closed 2 Nov|L-12]], S-10, S-4 | [[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]] (land shaped for a stated fact); [[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]]'s audit for [[L-12 (Closed 2 Nov|L-12]] |
| Places and siting | G1, G5, [[L-13 Economy options kept out of the first worlds|L-13]] (with P4), [[L-14 Clothing|L-14]], [[L-15 Hiding in a building|L-15]], [[L-16 Reflexes, fallbacks and policies as standing orders|L-16]], [[L-18 An institution's stamp on coin|L-18]], [[L-20 The catalogue's later kinds|L-20]], S-5, S-6, S-7, S-12, S-13 | [[QV-8 Whether a place is stated by its livelihoods|QV-8]] (must, aim, lean; livelihoods as the place vocabulary); [[QV-5 Whether the generator should keep each parcel in one piece|QV-5]] for [[L-15 Hiding in a building|L-15]] |
| Holdings and livelihoods | P8, P9 (with G4), P10, P11, P12, P13, P17, S-11 | [[QV-8 Whether a place is stated by its livelihoods|QV-8]], [[QV-10 Whether every person is meant to set wicker traps at known once a…|QV-10]] (trap setting by the land), 05's open question 1 (which capacity level the bounds read) |
| People | G3, P6, P7, O17 | [[Q-45 The generation redesign|Q-45]] (span, the present as input, one history) |
| Water and wild | E-13, E-14 (with G2), E-15, E-19, E-20, E-17 if R2, E-21 if B | §6 rows 6 to 9 |
| Keys and text | O20 (with P18, E-16) per stage, O18 | each with its stage's release |

Nothing in M4 is mechanical. Each group's acceptance is a range report read against held-out statements and seeds, never a
count of passes ([[DV-4 A failed check is evidence|DV-4]]).

### M5. Format 2, the scripts retired, the spec (about 31 days)

F-14, P15, F-15 (with [[L-19 Further verb modifiers (going quietly, working carefully)|L-19]]), S-9, S-14, S-15, S-16, P16, F-16, P19, E-22. New ids through the engine's read; no society fact
made at load; c2viz reads the store; run settings apart; the 18 scripts and `seed_water_traps.py` replaced by statements, each
rebuilt world a new id with its report set beside the old.

Gate: [[QV-12 The generator redesign's ten decisions|QV-12]] decision 2 (rebuild, not patch); the spec pages need every decision they cite.

## 5a. The critical path

F-1 → O4 → F-2 → F-4 (L) → O6 → O9 (L) → E-4, E-5 → E-6 (L) → O15 (L) → P12 (L) → F-14 (L).

About 55 working days in series by the documents' sizes, before any wait for a decision. The four L items on it each carry a
byte-identity claim the authors designed but could not show (03's O9, 06's E-6, 01's F-4, 03's O15). They are where the plan
will slip. **O15 (capacity without an engine `World`) is the one every later stage waits on**, and R1's order is what lets it be
built from the ecology layer.

## 6. Decisions needed from Zach, by what they unblock

| Decision | What it unblocks | Recommended |
|---|---|---|
| Whether to start at all: the go for M0 and M1, which change no world but the determinism fix's ([[OV-10 Fix the generator's cross-process nondeterminism found 8 Dec|OV-10]]) | M0, M1 | go |
| What a world is: a statement and a world complete at day 0, the engine only reading it ([[QV-12 The generator redesign's ten decisions|QV-12]] decision 1) | M3, and through it M4 and M5 | yes |
| Rebuild, not patch, when the engine changes ([[QV-12 The generator redesign's ten decisions|QV-12]] decision 2) | M5; the scope of 06's migrations | rebuild |
| The cells as the base space, parcels and areas as groupings of cells ([[QV-12 The generator redesign's ten decisions|QV-12]] decision 3) | [[L-11 Fences, hedges and walls for herds|L-11]]'s rasters, [[L-15 Hiding in a building|L-15]], E-11, E-13 | yes |
| Hand-made probes with no land declared ([[QV-12 The generator redesign's ten decisions|QV-12]] decision 4) | F-13, S-8, E-8 | yes for small probes |
| Linear stages with repair, or one history ([[QV-12 The generator redesign's ten decisions|QV-12]] decision 5; [[Q-45 The generation redesign|Q-45]] decision 4) | M2's contract | linear; the layers serve both |
| The format may change under a version ([[QV-12 The generator redesign's ten decisions|QV-12]] decision 6, re-reading [[D2-177 The generator's first stage writes today's world format plus the…|D2-177]]) | M3, F-14 | yes |
| People acting on a water body from any place that reaches it, and whether anyone can hold a body ([[QV-12 The generator redesign's ten decisions|QV-12]] decision 7) | E-21 | through a parcel now (A); B decided with holding |
| Where built worlds live ([[QV-12 The generator redesign's ten decisions|QV-12]] decision 8, [[W-25 Keeping each world's full 150 m land with it|W-25]]) | F-8, F-10 | a local store and the run dataset's `worlds/<id>/`; each run carries a copy |
| Who builds what ([[QV-12 The generator redesign's ten decisions|QV-12]] decision 9) | owners in §4 | as §4 |
| The generator as its own package ([[QV-12 The generator redesign's ten decisions|QV-12]] decision 10) | M2, O19 | yes, cut with the feature packages ([[D2-244 The engine's reworking into feature packages|D2-244]]) |
| Land shaped for a stated fact, a lake of a stated size ([[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]]) | [[L-8 Herds wandering onto edges|L-8]], [[L-10 Irrigation|L-10]], S-10 | yes for a must; never for an aim |
| Must, aim and lean, with livelihoods as the place vocabulary ([[QV-8 Whether a place is stated by its livelihoods|QV-8]]) | [[L-16 Reflexes, fallbacks and policies as standing orders|L-16]], P11, S-11 | yes |
| Whether everyone knows trap setting by the land ([[QV-10 Whether every person is meant to set wicker traps at known once a…|QV-10]]) | P8, P11 | no: trap setting joins the crafts not given by the land |
| The present population as input, the history's span ([[Q-45 The generation redesign|Q-45]]) | P6, P7, O17 | 80 years; the present as input |
| Where reaches are cut: from the river, or a village's home and ring ([[D2-222 The environment's places|D2-222]], 04's open question 1) | E-17, [[L-6 Overlapping fuse events in depth|L-6]]'s reach records | build the grain-free parts first; from the river is the better record of a river |
| Fish in kilograms with extraction as the limit, and whether "not enough alone" ([[D2-316 A runs world means a water-only world|D2-316]]) is held by catch rates and gear or by a richness lever under 1 | E-14, E-15 | catch rates; richness 1.0 until the waters sweep says otherwise |
| Which level of the capacity model [[D2-161 Seed nodes below what they sustain|D2-161]]'s 60 to 70% and the 1.25 rule are read against (05's open question 1) | P12, and the holdings checks refusing at all | report every level, refuse on none, until decided |
| A definitions mismatch at a run's start: refuse or re-admit and warn (R7) | E-8, E-18 | re-admit and warn; refuse on resume |
| "Old worlds keep the 38" ([[D2-314 The eleven act shapes are the verb list|D2-314]]): carry old definitions for old worlds? | E-9's scope | no: an old world names its definitions and is rebuilt; old runs keep their record |

## 7. What is weakest across the package

The six notes to the integrator name eighteen weak points. These are the ones that can change the plan:

1. **Byte-identity is designed everywhere and shown nowhere.** M2 and M3 rest on "wrap today's code, prove equal bytes". No
   wrapper has been written. 03 measured the determinism fault, 06 measured the load. 04 built the lake prototype and 05
   measured twin bays. No author built a stage. If the first wrapper (O9) cannot be made byte-equal, M2's acceptance becomes
   "equal with a listed diff", and every later identity claim weakens with it.
2. **Fish in one unit (E-14, E-15) is a model change with no calibration.** Every water world's fish move. It is in M4 for that
   reason and should not be scheduled as mechanical.
3. **The living draw (P11) is designed, not shown.** The only evidence is a prototype whose headline was its own objective
   (02zzzp §2.3), run without the water pack. Whether it yields real dependence or one basket maker a village again turns on
   [[QV-10 Whether every person is meant to set wicker traps at known once a…|QV-10]] and on weights only named.
4. **The capacity bound is open** (05's open question 1): on the one twin-bays world 05 measured, the verdict changes with the
   level read (1.03 standing, 5.5 worked). Until it is decided the holdings checks report and never refuse.
5. **The statement grammar runs ahead of the stages** (02): about half the place words mean another document's algorithm. They
   are refused as "not built" until a stage claims them, so this is safe, but the four rewritten scripts have never been
   parsed.
6. **The legacy finish has no end date** (R13). While it exists, day 0 of every hand-made world is still a function of today's
   engine code.

## 8. What the integrator did not check

- Each document's claims were sampled, not audited: four to five per document, chosen where the design leans hardest. Each
  held, apart from one overstatement in 02. The water-worlds script does print each seed's measures before its filter; what it
  never prints is that a seed was set aside.
- The sizes are the authors' guesses. No item was built.
- R1's order rests on 06's reading that ecology reads only `settled` of the society, and on 05's reading of `affords`. Neither
  was re-read line by line here; the check is listed in R1.
- 02 did not read 01's field tables or 03 §3.11 to §3.15; 06 did not read 02 or 05. The disagreements found between them are in
  §2; there may be others between parts neither author read.
- The gaps of §2.1 were found by grep across the documents (`mill site`, `zone`, `off_map`, `seat`, the climate's past), not by
  a full trace of every input each stage declares.

## 9. How to start

1. Zach's go on M0, or the parts of it he wants (§6, first row).
2. F-1 first: the determinism fix and the 16-seed test, because every identity claim after it depends on it.
3. Then O2, O4 and S-1, which touch no world, in parallel with the engine's E-1 to E-3 once `engine-runs-1` is tagged.
4. M1 can begin on F-2 the day F-1 lands. Every later milestone needs the decisions in §6.

*Current as of 8 Dec 2026.*
