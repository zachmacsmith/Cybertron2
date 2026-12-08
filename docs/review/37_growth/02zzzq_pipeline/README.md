# 02zzzq: how a world is stored, made and used: the research for the generator redesign (8 Dec 2026)

For WV-6 (the generator redesign). The design that follows from it: `docs/cybertron2/proposals/world_as_built.md`.

Zach (8 Dec): "Is there anything about how a world is currently stored that we would want to redesign at this point? ... a deep dive
both into the different steps of the current world generator, and then also how the world is used in the engine, and the various
different failings that seem to potentially have arisen from things about how the world itself is stored (e.g. I know in the past
the land wasn't being used for some runs) ... the intent behind the past things I designed/specced and also the current proposed
future threads ... it needs to support ecologies in some manner, what about the lake failures? ... compare to how similar systems
work in other generators like Dwarf Fortress ... Are there things we have missed or overlooked?"

## Method, and how far to trust it

- `survey.md`: a factual map of today's pipeline (one Opus subagent, spot-checked).
- `research/`: seven notes, read-only, at Zach's ask "alongside fable". The two topics that rest on judgement were each read
  independently by Fable 5.2 and Opus 5.5; the three that rest on reading code or sources were read by Fable alone (the Opus
  readers of those were stopped at Zach's word, to cut cost):

| Topic | Fable | Opus |
|---|---|---|
| 01 the generator's stages as data | `01_generator_stages_fable.md` | stopped |
| 02 how the engine reads, holds and saves a world | `02_engine_use_fable.md` | stopped |
| 03 failures traced to how a world is stored | `03_failures_fable.md` | `03_failures_opus.md` |
| 04 Zach's intent, past and future | `04_intent_and_futures_fable.md` | `04_intent_and_futures_opus.md` |
| 05 other generators | `05_other_generators_fable.md` | none |

- **Checked by the c2viz session** (re-read in code or records, 8 Dec): the cells copied into a run and never read
  (`engine/run.py:863-883`); a settlement's water capped at two cells (`landgen/settle.py:335-336`); `generate:` dropped from the
  output (`landgen/write.py:430`); the two checks hard-coded to pass (`write.py:617`, `:671`); `WORLD_SCHEMA` written and never
  read (`schema.version` has no caller); node rain written and the climate reading the world-wide setting instead; a hand-made
  world's wild layer empty (`engine/wild.py:90`); node `xy` in the file and absent from the state, so road headings are always
  empty (loaded `water/runs.yaml`; a bug, put to Zach as a separate task); Q-50's closure (02zzr §1 A: "One grid. In effect answered
  by D2-222", closed in triage, so "how cells map to parcels" was not decided); the wording of D2-173, D2-174, D2-177, D2-208, D2-229.
- **Not checked:** most per-world counts (the 0.15% of land in parcels; 14 of 173 worlds with land; 13 of 18 stock kinds made at
  load); the other generators' facts beyond search summaries (direct fetches were blocked; the note marks memory "unverified").

## The answer

**Yes. The way a world is stored is now the main thing holding the generator and the engine back, and most of the redesign it
needs is already decided and was never built.** Four decided rules describe a world that does not exist yet:

- D2-173 (3 Nov): "the output is a complete world file, frozen with the run"; pins met by filling, not seed searches.
- D2-174 (3 Nov): the mesh of cells "is kept as the ground truth, and nodes, parcels and roads are derived from it".
- D2-208 (10 Nov): the land "is loaded by the engine at build, and the run's changes to the land are kept on top of it".
- D2-229 (17 Nov): the water body holds its fish stock.

What was built instead follows from D2-177 (3 Nov), which let the generator's first stage "write today's world format plus the
mesh, with no engine change". Both intent readers take that as a staging rule for stage 1, not a standing principle (its own
wording says "first stage"); it became the contract by default. So the hand-written world format became what every world is, the
land became an optional side file, and everything the format could not hold was added later by scripts or by the engine at load.

## 1. What a world is today

Five findings, each from at least one note and checked where marked.

1. **A recipe, not the world at day 0.** `World.__init__` finishes the world: woods, grass, plant kinds, the fish of each water
   body, shallows, willow, hens, wildlife sites, every household's methods, and with the wild pack ten years of ecological history
   (02 §1.4). The same file starts a different world under different engine code. Replay works only because the run's
   checkpoints are compared within one code version.
2. **Stored three times at three grains, none the source of the others.** Cells (`.cells.npz`), parcels (`nodes:`) and the wild
   layer's areas (`wild.land`) are each cut from one in-memory land in one call and then live apart (01 §0.1). The engine never
   reads the cells (checked). Scripts edit the parcels only: Eelmouth's file no longer matches its own cells (01, 03 Opus: one
   parcel has no cells, two have the wrong sizes).
3. **Lossy where it matters most.** Discharge, depth, a lake's level and volume, the water table, the natural cover under cleared
   land, ore, rain per cell: computed, then dropped (01 §3). A river is not an entity: one river carries three names in
   `water/runs.yaml` because names are drawn per node (01 §0.3). A village gets at most two water cells (checked), so a 38 km² lake
   is two one-cell parcels. Some fields are written that nothing reads, and some keys are read that nothing writes (03 both).
4. **Not self-describing.** No format version, no generator or engine commit, no hash of its cells, no record of the patches made
   after generation; `generate:` is dropped from the output, and the report's `pins` and `generated` fields are never filled (01
   §0.4, checked). The engine's state has a schema version; the world file has none, and the state's version is never read (02
   §0.7, checked).
5. **Not finished by its own pipeline.** Livelihoods are filled only by one script; fish only by four; 9 of the 18 world-making
   scripts patch a generated world, several after its checks ran (survey §0, §4).

## 2. The failures, sorted strictly

Both failure readers sorted about twenty cases into "storage caused it" and "storage did not". They agree on the sort.

**Caused or made worse by how the world is stored, handed on or loaded:**
- **"The land wasn't used."** Five different things, one root (D2-177): runs kept no cells before 6 Dec, and the engine still loads
  none; cells files are git-ignored, so a run on another checkout carries none; c2viz drew invented plans over real sites until 6
  Dec; the weather ignores the climate already in the file (node rain); hand-made worlds, 130 of 173 files, have no land at all,
  so no climate from land and an empty wild layer (02 §0.4; 03 both). Which of these Zach remembers is not in the record; both
  failure readers think the invented c2viz plans fit best (inferred).
- **The lake that could not be fished** (38.74, the lake world's first run): the mere was a wild-layer area in the ring, and
  people act only on parcels.
- **Fish:** the generator writes none; four scripts add them per parcel; `waters.seed` sums parcels back into the body, so a body's
  stock never sees its own size (a 38 km² lake held 9,627 against about 285,000 by its area: 03 Opus B).
- **Water counted twice** by the ecology until 16 Nov (W-60); **parcels in pieces** with adjacency forced (QV-5).
- **Old worlds broken by engine changes** (Q-100: old water worlds can no longer set traps): the file stores consequences (who holds
  traps) with no version, and the loader accepts it silently.
- **Identity is positional:** a remake renumbered parcels and resized lakes, and 15 tests broke at once (17 Nov; 03 Opus E3).
- **The world that runs is not the world that was checked:** patches after checks; checks hard-coded true.

**Not storage, though storage made them harder to see:**
- the lake's size (one primitive gave 0 to 37 km² across seeds: W-54 fault 9), floodplain clay everywhere, rain sweep, tree line:
  generator physics;
- capacity drifting: one model copied five times in code (three `hearth_heat` rules);
- the weather ignoring the land: D2-220's engine half is unbuilt;
- villagers not fishing (a prompt), the prototype's refused fisher (a pack left off), `warn_only` and the exemptions (checks
  changed: the over-fitting audit, 02zzzp).

### Where the two readings differ: the lakes

The failure readers call the lake failures mostly a model fault (hydrology under a quota); the intent readers call them a storage
failure. Read together: **the lake's size is a model fault; that the fault was invisible, unfixable at its stage and patched
everywhere else is a storage fault.** Between the statement ("a village on a lake") and the engine's water body (D2-229) a lake
is never an object: it is whatever water stands in a hollow after breaching, found afterwards by thresholds (two of them, 1.0 and
0.3 km²), tagged at the end, stocked by whoever notices. Nothing carries its identity, intended size or level, so no stage can
check the outcome against the ask, and the tarn prototype could only cut a lake into the raw elevation, where its rim was raised
(02zzzo results §2.1). The same holds for a reach, a fen, a spring and a seam. The fix is in both: water bodies (then other natural
features) made by the land stage as records with an id, cells, area, level, depth, sill, inflow and outlet, and everything else
(fish, runs, shallows, ice, a parcel's water) derived from or pointing at them.

### Smaller differences

- Fable (03) catalogued more cases and named "things between cells and parcels have no home" as the core pattern; Opus (03) named
  D2-177 as the single root and added positional identity and unreliable regeneration. Complementary, not in conflict.
- Fable (04) read D2-208 ("changes kept on top" of the cells) against D2-222 ("the cells are not stepped") as a conflict. They
  are consistent: the cells are the fixed source, a run's changes live on the places built from them. What is undecided is how
  those places map to the cells (Q-50's "how", left to W-25).
- Opus (04) ranked "the physical world stored apart from the society" (a society swapped on the same land: L-106) and "real units
  with one conversion" (W-96) higher than Fable did.

## 3. What the world must support (intent and future threads)

Both intent readers converge on four needs that every future thread shares, and that today's stored world lacks:

1. **One spatial ground truth every layer maps to** (D2-174, D2-208, D2-222): forays and routes (L-105), clearing at grain, floods,
   animals placed by habitat, climate per place (D2-220, Q-56).
2. **First-class natural objects with state over time:** water bodies and reaches first (D2-229, waters_general), then woods,
   fens, springs, seams; an ecology needs exactly these.
3. **Land beyond the settled parcels that can be addressed and become places** (L-33 keeps nodes fixed; L-104, L-153, D4-60 want
   settling and splitting).
4. **One past shared by climate, ecology and people** (D4-21, Q-45's past built backward, wild_layer's history, L-182's hard
   winters dated in world winters).

The tensions only Zach can settle (merged from both readers): what the world file is (a recipe completed at load, or the complete
day 0); whether D2-177's "no engine change" still binds; whether parcels and areas are stored as groupings of cells; whether
hand-made worlds get a land; the order of generation (fill and repair, one history, or history inside the fill: Q-45, QV-7 to
QV-9); which layers are driven and which coupled; fixed nodes with re-cuttable parcels.

## 4. Other generators (Fable, from search summaries)

Every system that changes its generator and needs reproducibility stores **two artefacts**: a small recipe (seed, settings,
definition versions) and the full built world. None reproduces from the seed (Factorio says its map strings are not forward
compatible). The rest recurs across Dwarf Fortress, RimWorld, Minecraft, Cataclysm: DDA, Azgaar's map generator and Factorio:
named stages with a recorded status (Minecraft keeps which of 12 stages each chunk has reached); definitions as data read by both
generator and simulation, bound to the world (raws, Defs, datapacks); features that own their generation step, state and save
section (RimWorld components); rejection logged by reason; versioned, ordered migrations run once and recorded. Water bodies are
records in Azgaar and Dwarf Fortress, with fish and other attributes derived from them.

What not to copy: lazy chunked generation (our regions are small), seed-only storage, Minecraft-scale migration machinery, open
patching by load order, Dwarf Fortress-scale history, an opaque binary file.

What we had missed: **seed loops and rejection are a selection effect on experiments** (a world kept after forty refusals is from a
conditioned distribution); **no picture of the generator's range** across seeds; **no seed-stability policy or golden worlds**;
**an ecological spin-up stage** so day 0 is not a transient; **what the agents know is itself a generated layer** and deserves a
stage of its own.

## 5. What the redesign has to do (the design's brief)

From all seven notes, in order of weight:

1. Make a **built world**: complete at day 0, versioned, hashed, kept with every run; the engine loads it and derives no starting
   state. Keep the recipe (the statement) beside it, verbatim.
2. Keep **one land** at full grain, with places, areas, water bodies and routes stored as groupings of its cells with stable ids,
   read-only and outside the run's checkpoints.
3. Make **natural features records**, water bodies first, decided by the land stage with an outcome, and derive stocks from them.
4. Build the world in **stages that own their layers**, each with variants (generated, by hand, loaded) behind one interface, run
   by a thin orchestrator that keys draws, caches by input, records status, routes repairs and refuses by name.
5. Turn every **patch script into a statement or an override** applied at the owning stage before its checks; record seed tries.
6. Give the world file a **format version and ordered migrations**, and one set of **definitions** read by generator and engine.

## 5a. Details in the notes that a summary drops

After reading all seven notes in full (not their summaries), these carry weight in the design and are easy to lose:

- **Rebuilding is already not reproduction.** Regenerating Eelmouth at its own commit gives different land (research 02 §3.3), while
  `.gitignore` says "the fine land is remade exactly from the seed". The seed is not a record of the world today.
- **The trap case cuts both ways** (research 03 Fable §6.1). The water worlds froze who held which traps and broke silently when
  trapping came to need wicker traps; Eelmouth, built from livelihood rows (intent), carried the change. So the design keeps both
  intent and its frozen consequences, with a rule for which wins: rebuild from intent (proposal P6).
- **Static land rides in every checkpoint.** The land summary sits in `World.s` and is checkpointed 8 times a day; `set_wild`
  journals whole-state blobs (101 KB of 131 KB of changes in a two-day run: research 02 §2.3).
- **Bases and variants drift.** Nine base spec files cannot be built (no agents), and a variant's world changes when its base is
  remade, with nothing recording which base it was built from (research 01).
- **Three covers exist, one is saved.** The natural cover, the cover cleared by settled age, and the parcel cover; 102 of 131 parcel
  cells differ between them (research 01 §3). A later reader cannot tell what was cleared.
- **Hand worlds get invented geometry.** With no land, the climate places nodes by multidimensional scaling of road days
  (`climate.py:67-104`): positions no one stated, used as if they were facts.
- **`warn_only: [capacity]` in 31 spec files.** The capacity check is waived by default in most worlds; the report then says
  "required" for checks that were never run as required (`write.py:456`).
- **The ecology cannot see a clearing** (inferred, not run). Its model is cached from the static `wild.land` at load, so a wood
  cleared in a run never reaches habitat.
- **Ids from later stages.** The people were once keyed by a place name chosen by a later stage (W-53); parcel ids are group indices.
- **Promises without a mechanism.** D2-314 said old worlds keep the 38 techniques; nothing in the file or the loader records which
  set a world was made under.
- **Other generators' two ways of history:** Crusader Kings applies dated history to a static base; Caves of Qud draws events first
  and builds the world to fit. This is Q-45's decision 4 in another form.
- **generator.md §6 already asks** for places that cover all the land, derived on demand; it was not built.

## 6. Open questions the research could not answer

1. Which runs Zach meant by "the land wasn't being used".
2. How many published runs carry no land, and which publish path carried land after 6 Dec (`publish_hf.py` has no land files;
   `exchange.py` has).
3. Why 31 of 36 worlds were refused for capacity on 14 Nov and 2 of 54 on 7 Dec: not reconciled.
4. Whether any hand-made world ran with the wild pack on and an empty wild layer.

*Current as of 8 Dec 2026.*
