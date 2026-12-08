---
id: docs/review/37_growth/02zzzq_pipeline/research/05_other_generators_fable.md
kind: note
updated: "2026-12-08"
---
# 05: how other generators make, store and extend worlds (Fable)

*note · `docs/review/37_growth/02zzzq_pipeline/research/05_other_generators_fable.md`*


Research for [[WV-6 The generator redesign|WV-6]] (consolidating the forward generation pipeline), 8 Dec 2026. Answers Zach's question: "compare to how similar
systems work in other generators like Dwarf Fortress etc. How are things actually stored? How did they make the world extensible?
Are there things we have missed or overlooked?" Read against `../survey.md`.

**How far the sources were checked.** Direct page fetches were blocked in this session (`dwarffortresswiki.org` and
`docs.neoforged.net` did not resolve), so every source below was read through web-search result summaries, not the full page.
A claim with a URL was supported by a summary of that page. A claim marked **unverified** is from memory. Version details of
the games move; treat token and class names as indicative.

## 1. The short answer

Across a dozen systems the same handful of design moves recur:

1. **Two artefacts, not one.** A small *recipe* (seed, settings, versions of the definitions) and a large *built world* (full
   state). Nobody who needs reproducibility across versions trusts the recipe alone; everyone stores the built state.
2. **Named stages with a recorded status.** Each stage has declared inputs and outputs, and the stored world says which stage
   it has reached. A half-built world is a different type from a finished one.
3. **Definitions are data, outside the generator.** Raws, Defs, JSON, datapacks. Extension is by adding definitions, by
   inheritance, and by explicit patches, never by editing the generated world afterwards.
4. **Features own their slice.** A component carries its own generation step, its own state and its own save section.
5. **Bad worlds are rejected with a logged reason**, at the earliest stage that can know, under named parameters.
6. **Old worlds are migrated by versioned, ordered, recorded fixes**, not by tolerance scattered through the loader.
7. **Generation and simulation share definitions but not code paths**; where history is simulated, it is a cheaper, abstract
   run that hands a full state over.

Cybertron 2 today does the opposite on most of these: one file edited in place by every stage, no stage status, extension by
patch scripts, generation finished inside the loader, checks waived in seven places, renames tolerated at load.

## 2. Dwarf Fortress

**Stages.** World generation starts from seeded fields for elevation, rainfall, temperature, drainage and volcanism, filled in
fractally from a coarse grid; biomes are then classified from combinations of the fields (the wiki's example: rainfall at least
66 of 100 with drainage under 50 is a swamp). Rivers are found by letting many trial rivers flow down from mountain sources,
carving the elevation field where they cannot reach the sea (this is the erosion pass); lakes are then grown at points along
the rivers, river loops are fixed, and flow amounts decide which river is the tributary of which; names follow. Vegetation and
a terrain verification come after, then civilisations are placed and history is run. The wiki itself says its stage order is
"not completely correct".
Sources: https://dwarffortresswiki.org/index.php/DF2014:World_gen , https://dwarffortresswiki.org/index.php/DF2014:Advanced_world_generation ,
https://dwarffortresswiki.org/index.php/40d:World , Tarn Adams, "Simulation Principles from Dwarf Fortress", Game AI Pro 2 ch. 41
(https://www.oreilly.com/library/view/game-ai-pro/9781482254792/K23980_C041.xhtml ; after the raw fields "the next step classifies
each tract of land").

**Scales and lazy detail.** Three scales: the world map of region tiles; each region tile is 16 × 16 local blocks; each block is
48 × 48 tiles in play. The world stores only the coarse fields and features; the local map is generated when the player embarks.
Detail appears only at the scale that needs it: brooks exist on the local map and are not drawn on the region or world map.
Some underground features are stored per 16 × 16 group of world tiles ("feature shells"), an intermediate index between scales.
Sources: https://dwarffortresswiki.org/index.php/DF2014:Embark , https://dwarffortresswiki.org/index.php/River ,
https://dfhack.readthedocs.io/en/latest/docs/api/Maps.html

**History.** History is made by simulation: the generator "plays a strategy game with itself", civilisations founding sites,
fighting wars and producing named historical figures, up to a maximum year (generation can stop early, for example when enough
megabeasts are dead). History then continues during play, much more slowly. Named people are *historical figures* kept
individually; everyone else is an abstract population count (**unverified** detail, from memory of Adams's talks).
Sources: https://dwarffortresswiki.org/index.php/DF2014:World_gen , https://dwarffortresswiki.org/index.php/Historical_figure

**Storage.** One folder per world under `data/save/`. A large binary `world.dat` (or `world.sav` when a fortress is active,
which then also holds the fortress) stores the whole world: fields, features, sites, figures, events. The file is an array of
compressed blocks behind a header with a `save_version`. Full state is stored; the seed and parameters can be exported
separately, and old seeds do not regenerate the same world across versions. Raws generated for this world (forgotten beasts,
titans, night creatures, evil weather) are stored inside the world file, because they exist nowhere else.
Sources: https://dwarffortresswiki.org/index.php/Save , https://dwarffortresswiki.org/index.php/User:Andux/Format_research ,
https://dwarffortresswiki.org/index.php/Importing_and_exporting_worlds

**Legends.** The history is a database of figures, sites, entities, events and event collections, browsable in Legends mode and
exportable as XML; the export "can be quite large, even a gigabyte or more". DFHack adds `legends_plus.xml` for fields the game
omits, and third-party viewers are built on the pair. The published record of a world is therefore a second, read-only
representation, with stable ids, separate from the save.
Sources: https://dwarffortresswiki.org/index.php/XML_dump , https://dfhack.readthedocs.io/en/latest/docs/tools/exportlegends.html

**Extensibility: raws.** Creatures, plants, materials, items, reactions, entities (civilisations) and languages are plain-text
token files: `[OBJECT:CREATURE]`, then `[CREATURE:ID]` and property tokens. The generator and the simulation both read them; a
new creature or a new civilisation needs no code. Since v50, mods are folders with an `info.txt` carrying `NUMERIC_VERSION` and
`EARLIEST_COMPATIBLE_NUMERIC_VERSION`; they patch vanilla objects with `SELECT` and `CUT` rather than editing files; and when a
world is created the mods it uses are copied to `installed_mods`, the copy the world then runs on (before v50 the raws were
copied into the save folder itself). So a world is bound to the definitions it was generated with.
Sources: https://dwarffortresswiki.org/Modding , https://dwarffortresswiki.org/index.php/Raw ,
https://dwarffortresswiki.org/index.php/Info.txt_file , https://dwarffortresswiki.org/index.php/Mod

**Failure.** "Belt and braces": the shaping parameters steer the fields, then rejection parameters throw the world out if it
fails (minimum counts of each biome through `REGION_COUNTS`, minimum high-elevation squares, river counts and so on), at
whichever phase finds the fault, and generation restarts. With `[LOG_MAP_REJECTS:YES]` each reason is written to
`map_rejection_log.txt`. The known problem is endless rejection under tight parameters; the wiki's standing advice is to set
every "minimum number of" parameter to zero, that is, to switch the checks off.
Sources: https://dwarffortresswiki.org/index.php/World_rejection , https://dwarffortresswiki.org/index.php/v0.34:Advanced_world_generation

**Known problems.** Generation, saving and loading slow down sharply with history length, number of civilisations and sites;
figures accumulate without bound (every fortress citizen and every child of a figure becomes one); a culling option for
"unimportant" figures leaves "Unknown Creature" holes in other records; exports of 25,000 figures are slow; saves run from
20 MB to several hundred.
Sources: https://dwarffortresswiki.org/index.php/Historical_figure , https://dwarffortresswiki.org/index.php/Save ,
https://dwarffortressbugtracker.com/view.php?id=3818

**Adams's principles** (Game AI Pro 2; wording **unverified**): do not overplan the model, break the system down and understand
it, do not overcomplicate, base the model on real-world analogues.

## 3. RimWorld

**World and maps.** A planet of tiles made from a seed (the same seed gives the same land, rivers and mountains). A playable
map is generated only when a tile is entered. Recent versions express tile-level features (rivers, caves, mountains, coasts) as
"tile mutators" that can act at several points of map generation rather than as one step. Map generation is an ordered list of
`GenStep`s named in a `MapGeneratorDef`, world generation an ordered list of `WorldGenStep`s (class names **unverified**).
Sources: https://rimworldwiki.com/wiki/World_generation ; a modding document found by search (Google Docs, undated).

**Defs and patches.** All content is XML Defs, with abstract parents and inheritance (**unverified** detail). Mods add Defs and
change other people's with `PatchOperation`s (XPath selections with add, replace, remove; `PatchOperationSequence` with a test
so a patch is skipped when its target is absent). The wiki states that RimWorld "does not have a formal modding API": the
contract is the Def schema plus the class hierarchy.
Sources: https://rimworldwiki.com/wiki/Modding_Tutorials/PatchOperations , https://rimworldwiki.com/wiki/Modding_Tutorials

**Components.** `GameComponent`, `WorldComponent`, `MapComponent` and `ThingComp` let a feature attach its own state and tick
to the game, the world, one map or one thing. Each saves itself.
Sources: https://rimworldwiki.com/wiki/Modding_Tutorials/GameComponent , https://rimworldwiki.com/wiki/Modding_Tutorials/Custom_Comp_Classes

**Saving.** One XML file with `meta` (game version, mod list), `game`, `world` and `maps`; full state. Every saveable class
implements `ExposeData`, one function used for both writing and reading, built from `Scribe_Values`, `Scribe_Deep`,
`Scribe_References` and `Scribe_Collections`; each takes a default, so a field absent from an old save loads as the default.
Loading runs in passes (load values, resolve cross-references, post-load initialisation; pass names **unverified**).
Sources: https://rimworldwiki.com/wiki/Save_file , https://spdskatr.github.io/RWModdingResources/saving-guide

**Problems.** Removing a mod from a running save breaks references; patches conflict by load order; a community save migrator
advises re-saving without mods first. Source: https://github.com/afit/rimworld-save-migrator

## 4. Minecraft

**Stages.** A chunk passes through 12 statuses; each stage after the first requires the chunk to have reached the one before,
and the stored chunk records its status; any chunk short of `full` is a "proto-chunk". In order (names **unverified**, count
verified): empty, structure starts, structure references, biomes, noise, surface, carvers, features, light (two stages),
spawn, full. Later stages need neighbouring chunks to have reached earlier stages, which is how a tree may cross a chunk edge.
Sources: https://docs.neoforged.net/docs/worldgen/chunkgeneration , https://team-lodestone.github.io/Documentation/Java/Anvil_Docs/1.18+/Chunk_Format.html

**Data-driven worldgen.** In recent versions the vanilla generator is itself JSON under `data/minecraft/worldgen/`: noise
settings with density functions, surface rules, biomes, carvers, features and their placement, structures. A datapack overrides
or adds files by namespace and path. The schema is not stable: the wiki warns that new versions break worldgen datapacks
without warning, and the Java 26.3 notes rename registries and fields again.
Sources: https://minecraft.wiki/w/Tutorial:Custom_world_generation , https://www.minecraft.net/en-us/article/minecraft-java-edition-26-3

**Storage.** Seed and settings in `level.dat` (gzipped NBT); generated chunks as NBT in region files of 32 × 32 chunks
(`r.x.z.mca`). Seed plus full state of everything generated; ungenerated chunks are made on demand by the *current* generator.
Source: https://minecraft.fandom.com/wiki/Region_file_format

**Migration.** Every chunk carries a `DataVersion`. On load of an older chunk the game runs the chain of DataFixerUpper fixes
between that version and the current one, lazily, chunk by chunk; `--forceUpgrade` does all at once. It is powerful and risky:
one fix in 1.20.5 corrupted llama data, repaired in 1.20.6, and worlds force-upgraded in between lost it. When the terrain
algorithm changed in 1.18, old chunks were kept and *new* chunks next to them were blended towards them; old chunks are never
regenerated.
Sources: https://madelinemiller.dev/blog/minecraft-server-forceupgrade/ , https://www.minecraft.net/en-us/article/minecraft-1-18-pre-release-1

**Water.** Since 1.18 "aquifers" give each underground region its own water level, so lakes can sit above or below sea level;
this is a field of the noise settings (**unverified** beyond the setting's existence in the 26.3 notes).

## 5. The others, briefly

**Cataclysm: DDA.** Two scales: the overmap (one tile per building-sized area) and the local map in submaps; an overmap is
saved as one file (`o.x.y`), local maps in a `maps` folder, each file holding the four submaps of one overmap tile, written
only once generated. Content is JSON: overmap terrains, specials, region settings (the per-region mix of terrain, plants and
weather), and `mapgen` templates in JSON. Objects inherit with `copy-from`. A mod is a folder with `modinfo.json`; each world
lists its mods in its own `mods.json`. The saved form of a tile and its generating form are "completely different".
Sources: https://docs.cataclysmdda.org/JSON/MAPGEN.html , https://docs.cataclysmdda.org/JSON/OVERMAP.html ,
https://docs.cataclysmdda.org/JSON/REGION_SETTINGS.html , https://docs.cataclysmdda.org/MODDING.html ,
https://discourse.cataclysmdda.org/t/how-do-coordinates-in-a-save-relate-to-om-coordinates/24594

**Caves of Qud.** A fixed world map of parasangs (3 × 3 zones each); `Worlds.xml` says, per world and cell, which static map or
which chain of *zone builders* builds a zone; zones are built when needed. History is generated differently from Dwarf
Fortress: for each sultan a sequence of events is drawn first and the causes are rationalised afterwards with replacement
grammars ("subverting historical cause and effect"); the history then decides which regions and historic sites exist.
Sources: https://wiki.cavesofqud.com/wiki/Modding:Intro_-_Zones_and_Worlds , https://wiki.cavesofqud.com/wiki/World_generation ,
https://pcgworkshop.com/archive/grinblat2017subverting.pdf , https://gdcvault.com/play/1025379/Procedurally-Generating-History-in-Caves

**Ultima Ratio Regum.** Generates civilisations, religions and cultures, and then derives the visible world from them (clothing
by culture and religion, heraldry, architecture): culture is the upstream layer and artefacts the downstream ones.
Sources: https://en.wikipedia.org/wiki/Ultima_Ratio_Regum_(video_game) ,
https://gamedeveloper.com/design/the-10-year-journey-of-ultima-ratio-regum-the-culture-generating-roguelike

**Azgaar's Fantasy Map Generator.** The closest data model to ours. Two objects: `grid` (the first, regular set of Voronoi
cells: heights, temperature, precipitation) and `pack` (cells re-packed after the coastline is known: rivers, biomes, cultures,
states, burgs, routes). Everything is columnar: one typed array per attribute over the cells (`cells.h`, `cells.biome`, ...).
`pack.cells.g` holds each packed cell's parent in `grid`, the one reliable link between the layers. Features (lakes, islands,
rivers, burgs, states) are arrays of records with ids that the cell arrays point to. The `.map` file stores settings, seed and
the arrays; some Voronoi geometry is left out and recomputed on load. The wiki admits the model is "poorly defined,
inconsistent and not documented in the codebase". Rivers are by flow accumulation over a depression-filled height field, lakes
are features with their own records (**unverified**).
Sources: https://github.com/Azgaar/Fantasy-Map-Generator/wiki/Data-model , https://deepwiki.com/Azgaar/Fantasy-Map-Generator/5.1-save-and-load-system

**Crusader Kings.** No generation: the world's starting state is *authored history*. Static structure (`landed_titles`) carries
no dates; title, province and character history files carry dated blocks, and the game builds its state at start by applying
every block up to the chosen start date. One body of data therefore yields many start states. Mods replace or add files;
changes apply only to a newly started game.
Sources: Paradox forum modding threads (https://forum.paradoxplaza.com/forum/threads/ck3-dev-diary-37-making-mods.1410656/ and
the "quick questions" thread found by search); the wiki's History Modding page was not reached.

**Factorio.** The map is generated in chunks on demand from a seed and map-gen settings by named noise functions; the save
stores full state of every generated chunk (**unverified**), the mod list with versions, and the list of migrations already
applied. A map exchange string holds the settings and seed; the developers say it is "not forward compatible", and the same
string can give a different map after an update. Definitions (prototypes) are built in a fixed data lifecycle at start-up and
are immutable in play. Each mod ships a `migrations` folder: JSON migrations rename prototypes, Lua migrations then repair
state; each runs once per save. `on_configuration_changed` tells a mod that versions or prototypes changed. Strict determinism
is a requirement because multiplayer and replays re-run the simulation (**unverified**).
Sources: https://wiki.factorio.com/Map_exchange_string_format , https://lua-api.factorio.com/latest/auxiliary/migrations.html ,
https://lua-api.factorio.com/latest/auxiliary/data-lifecycle.html , https://forums.factorio.com/viewtopic.php?p=581180

**Entity-component systems** (**unverified**, general knowledge). State is tables of components keyed by entity id; systems are
functions over the entities that have certain components. Adding a feature is adding a component table and a system; saving is
dumping tables; nothing else needs to know. Azgaar's typed arrays and our `.cells.npz` are the same columnar idea.

**Node graphs.** Unreal's PCG framework is a graph of nodes passing point sets with attributes; changing a node regenerates
downstream; generation can be partitioned and hierarchical. Houdini's PDG makes the dependency graph explicit: work items with
attributes, cooked only when dirty, results cached and reused, checkpoints written to disk. The lesson is not the editor but
the contract: a stage is a pure function of named inputs, so its output can be cached, inspected and replaced.
Sources: https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview ,
https://www.sidefx.com/docs/houdini/tops/intro.html , https://www.sidefx.com/docs/houdini/tops/cooking.html

## 6. The research literature

- **Taxonomy** (Togelius, Yannakakis, Stanley, Browne 2011). *Constructive* generators build once and must be correct by
  construction; *generate-and-test* generators make candidates and discard failures (the paper names Dwarf Fortress's world
  generation as one); *search-based* generation is generate-and-test with a graded fitness and a search that improves
  candidates. Also online against offline, necessary against optional content, random seeds against parameter vectors.
  https://course.khoury.northeastern.edu/cs5150f13/readings/togelius_sbpcg.pdf
- **Constraint and answer-set generation** (Smith and Mateas 2011). Describe the *design space* declaratively (what a valid
  artefact is, as facts, choices and integrity constraints) and let a solver produce members of it. Hard requirements hold by
  construction; adding a requirement is adding a rule; "no solution" is a definite answer rather than an endless retry.
  https://course.khoury.northeastern.edu/cs5150f14/readings/smith_asp4pcg.pdf
- **Mixed initiative** (Tanagra; Sentient Sketchbook; Liapis, Smith and Shaker's chapter). The designer fixes some parts, the
  generator fills the rest and keeps the constraints satisfied; the tool reports metrics as the designer edits and offers
  alternatives. Pillars from later work: respect the designer's control and existing workflow.
  https://www.pcgbook.com/chapter11.pdf , https://um.edu.mt/library/oar/bitstream/123456789/29607/1/Sentient_sketchbook_computer-assisted_game_level_authoring_2013.pdf ,
  https://ar5iv.labs.arxiv.org/html/2005.09324
- **Expressive range** (G. Smith and Whitehead 2010; **unverified**, from memory). Characterise a generator by the distribution
  of measured properties over many outputs, drawn as histograms, to see what it can and cannot make and how a parameter shifts it.
- **History generation.** Forward simulation (Dwarf Fortress) gives causally sound but often dull histories and is costly;
  event-first generation with rationalisation (Qud) gives controlled shape at the cost of real causes. A survey of the design
  choices: https://mkremins.github.io/blog/history-generation-epitaph

## 7. Comparison

| System | Stored | Scales | Stages | Extended by | Bad worlds | Old worlds |
|---|---|---|---|---|---|---|
| Dwarf Fortress | full state (binary), seed exportable | world, region, local (lazy) | fields, rivers, lakes, biomes, civs, history | raws; mods with SELECT/CUT; definitions bound to the world | rejection by parameters, logged | `save_version`; limited |
| RimWorld | full state (XML) + mod list | planet tiles, maps (lazy) | ordered world and map steps | Defs, XPath patches, components | few checks | defaults on missing fields |
| Minecraft | seed + every generated chunk | chunks (lazy) | 12 recorded statuses | datapack JSON; mods | constructive; none | `DataVersion` + fix chain; blending |
| Cataclysm | overmaps + generated submaps | overmap, submap (lazy) | overmap, then mapgen per tile | JSON, `copy-from`, per-world mod list | constructive | per-id migration (**unverified**) |
| Qud | visited zones (**unverified**) | world, parasang, zone (lazy) | history first, then zones by builders | XML, C# builders | constructive | none known |
| Azgaar | settings + columnar arrays | grid cells, packed cells | heights, climate, rivers, biomes, cultures, states | none formal (hand editing) | user regenerates | version-specific load fixes (**unverified**) |
| Crusader Kings | authored dated history; saves are full state | provinces, titles | apply history up to a date | file overrides | n/a | n/a |
| Factorio | full state + mods + applied migrations | chunks (lazy) | noise programs per chunk | prototypes in a fixed lifecycle | none; preview | per-mod migrations, run once |

## 8. Lessons for Cybertron 2

References in brackets are to `../survey.md`.

### Adopt

**A1. Recipe and built world as two artefacts; publish the built one** (Factorio, Minecraft, Dwarf Fortress). Factorio's
exchange strings and Minecraft's seeds stop reproducing a world as soon as the generator changes; all three therefore store
full state. For us: a *recipe* (seed, pins, settings, pack and generator versions) and a *built world* that is complete,
immutable and content-hashed. A run on the Hugging Face dataset should carry the built world and its hash, the recipe as
provenance, and never depend on regenerating. Arms of an experiment then share one built world by hash, or differ by a named
delta (A5), which makes "the arms saw the same world" checkable rather than assumed.

**A2. Stage statuses stored in the world** (Minecraft's chunk status and proto-chunks). The world file records the last stage
completed; the loader accepts only `full`. This answers the survey's first finding directly: today a generated world can lack
livelihood rows (§0.1) or people (§1, end) and is still a "world" by file type. With statuses, "land only", "settled",
"peopled", "livelihoods filled", "ecology seeded" are distinct, checkable states, and each make-script's contribution becomes a
named stage or disappears.

**A3. Layers kept apart with parent links, not one file edited in place** (Azgaar's `grid` and `pack` with `pack.cells.g`;
Dwarf Fortress's three scales). Each stage writes its own layer (cells; water bodies and other features; places and parcels;
households and buildings; people and family tree; livelihoods; ecology), each read-only once written, each pointing to its
parents by id (cell → parcel → node; water body → cells; household → node). The survey counts "household to node" six times
(§0.6); a stored link removes the need. Columnar storage for anything per-cell (we already have the `.npz`) and record lists
for features is exactly Azgaar's split. Azgaar's own warning applies: write the data model down, since theirs grew undocumented.

**A4. Finish the world in the generator; make loading a pure read** (RimWorld separates GenSteps from `ExposeData`; Cataclysm's
generating form and saved form differ by design). Games generate at load because their worlds are too big to build ahead. Ours
are a few villages. Everything `World()` does that draws or decides (forest seed, default grass, resources by pack,
`waters.seed`, the wild layer, `seed_by_land`, hens; survey §1) is a hidden last stage of generation. Move it into a final
generator stage whose output is stored, so that the published world is what the run started from, c2viz can draw day 0 without
the engine, and two arms cannot diverge through load-time code. Cached derived data may still be recomputed at load, as Azgaar
does for Voronoi geometry, provided it is pure.

**A5. Hand authoring and experiment arms as declared overrides, applied at a named stage and then re-checked** (Crusader Kings
dated history over a static base; RimWorld PatchOperations; Dwarf Fortress SELECT/CUT; Tanagra's "designer fixes, generator
fills"). Nine of our eighteen entry points patch a generated world in script (§2), some after the checks have run (§4). Other
systems make the patch a data object with a target and an order, applied *before* validation. For us: an overrides file (add
fish to this water body, replace this household, set `food_share`) named in the recipe, applied by the pipeline at the stage
that owns the data, with the stage's checks run afterwards. Pins are the same thing at the front of the pipeline. Take
RimWorld's small rule too: a patch whose target is absent fails loudly unless it says it is optional.

**A6. Rejection with a recorded reason, counted, at the earliest stage; hard requirements by construction** (Dwarf Fortress's
rejection log; Togelius's taxonomy; Smith and Mateas). Our pipeline already mixes all three kinds: constructive (land),
generate-and-test (`tree_forward`'s 600 tries, seed loops in three scripts) and search (`food_share` searches). Name them as
such. Per stage: a small set of hard constraints that either hold by construction or cause a refusal with a reason; the count
and reasons of rejected candidates written into the world's report. Dwarf Fortress's failure mode is ours already: when
rejection bites, users zero the minima; we have `warn_only` in seven places and two checks hard-coded to pass (§0.3). A pin
that silently falls back (§0.3) is the worst of both. The answer-set view fits the allocation step well: households to parcels
under soil, water and capacity pins is a small constraint problem at our scale, where "unsatisfiable, because of pin X" is a
better result than a fallback.

**A7. Definitions as data shared by generator and engine, snapshotted with the world** (raws; Defs; Factorio's prototype stage;
`copy-from` inheritance). Dwarf Fortress's generator contains no creature and no civilisation; it reads the same raws the
simulation reads. Our generator holds its own tables (TRADES, FARMING, PER_UNIT, GAME_PER_UNIT, a second `hearth_heat`, five
capacity models; §0.2, §0.4, §3) beside the engine's packs. One set of definitions, read by both, ends the duplication at its
root. And bind the world to them, as Dwarf Fortress binds a world to `installed_mods` and Factorio stores mod versions: the
built world records the hash (or a copy) of the packs it was generated with, and stores anything generated per world (names,
place text, anything an LLM wrote) as Dwarf Fortress stores its generated creature raws.

**A8. Features own their generation stage, data, checks and save section** (RimWorld's World and Map components; ECS). This is
the generation half of the postponed feature packages ([[D2-244 The engine's reworking into feature packages|D2-244]], [[L-133 The engine as feature packages postponed, kept in mind|L-133]]): fish, herds, the wild layer, livelihoods each contribute
one stage function with declared inputs and outputs, one layer, and their checks. "Fish are never generated" (§0.5) is what a
feature without a stage looks like.

**A9. One seeding scheme, keyed by stage and entity** (Factorio and Minecraft determinism; node graphs). Derive each stage's
generator from (world seed, stage name, entity id), never from draw order. Then adding or reordering a stage does not shift the
others, and controlled comparisons fall out: same land with different people, same people with a different ecology draw.
Today there are five keyed-draw schemes and three seed defaults (§0.6, §3).

**A10. Versioned, recorded migrations instead of tolerance in the loader** (Minecraft `DataVersion`; Factorio migrations run
once and listed in the save). `renamed` techniques, "hunt" copied to "hunt the wild", `_fit_seed_free` (§4) are migrations
living in the loader for ever. Give the world a schema version; write each rename as a small migration; record in the file
which have run. Keep it to this: see N3.

**A11. A published, read-only "legends" form with stable ids** (Dwarf Fortress legends XML and its viewers). The family tree,
founding of households, clearance history and ecological history are our world's pre-history. Export them as events in the
same shape as run events, so c2viz and analysis read generation and run on one timeline. Dwarf Fortress's bloat warns what to
keep: individuals who matter to the run, counts for the rest.

**A12. Water bodies as first-class features made at the land stage** (Dwarf Fortress grows lakes along rivers and ranks
tributaries by flow; Azgaar stores lakes as feature records; Minecraft's aquifers give each basin its own level; Dwarf Fortress
keeps brooks only at the local scale). Each lake, river reach and stretch of coast gets an id, area, depth class, inflow and
outlet at the land stage; fish stocks, runs, shallows and ice are then *derived* from those attributes by the ecology stage,
and parcels refer to the body by id. Today four scripts add fish by hand and the loader sums per body (§0.5), and two
different lake thresholds exist (§3). The scale rule also transfers: decide which water exists at cell scale and which only as
an attribute of a parcel (a brook), and say so.

### Do not adopt

**N1. Lazy, chunked generation and multi-scale deferral** (Minecraft, Cataclysm, Dwarf Fortress embark). It exists for worlds
too large to build; it costs seams, neighbour-status rules and blending. Our regions are small; build everything up front.

**N2. Seed-only storage or regeneration as the record.** No surveyed system that changes its generator relies on it.

**N3. DataFixerUpper-scale machinery.** It lost data in a shipped release. For a research engine the cheaper policy is: a
published run is pinned to the engine commit that made it; migrations cover only worlds we keep using.

**N4. Open XPath-style patching by load order** (RimWorld). It gives conflicts nobody owns. Our overrides should be few,
typed and tied to the stage that owns the data.

**N5. Full forward history simulation at Dwarf Fortress scale.** Costly, and its histories need culling. Our backward family
trees are closer to Qud's event-first method and suit small populations. Keep forward demography as one implementation (there
are two today, §0.6), not as a world-history engine.

**N6. A node-graph editor, or an ECS rewrite of the engine.** Take the contract (pure stages, named inputs, cached outputs;
components owning state), not the tooling.

**N7. A single opaque binary world file** (Dwarf Fortress), which needed a community reverse-engineering effort to be read at
all. Keep text for records and arrays for fields.

### Missed or overlooked

**M1. Rejection and seed loops are a selection effect on experiments.** No game cares; we must. A world kept after 40 rejected
seeds or a `food_share` search is drawn from a conditioned distribution. Record tries and reasons (A6), and prefer a fixed list
of seeds chosen before the arms are compared.

**M2. Expressive range of the generator.** We check single worlds; we have no picture of the distribution: over 200 seeds of one
recipe, the spread of capacity, food share, lake area, households per node, kin density. Without it we cannot say whether an
arm's world is typical, nor see what a generator change did. `make_calibration_worlds.py` is the seed of this; make it a
standing report.

**M3. A stated seed-stability policy and golden worlds.** Factorio and Minecraft both tell players that a seed is not stable
across versions. We have no statement and, per the survey, no test of the CLI, the writer or the two-pass resize (§6). Decide:
generator version in every recipe and world; a few golden recipes whose built-world hashes are tested, changed deliberately.

**M4. Ecological spin-up as a generation stage.** Dwarf Fortress runs its history before play so the world starts mid-story.
Our wild layer is seeded at load to assumed levels. A short deterministic run of the ecology alone (no agents, no LLM) to
steady stocks would give a day 0 that is not a transient, and would show at generation time whether a water body can carry its
fish. Standard practice in ecosystem modelling (**unverified**).

**M5. Abstract and individual populations.** Dwarf Fortress keeps named figures and counts for everyone else. If regions grow
(37 growth packages), people beyond the simulated villages (neighbouring settlements, traders, kin elsewhere in the tree) need
a counted form in the world, so they exist without being agents.

**M6. Previews per stage.** Factorio's map preview, Dwarf Fortress's visible generation and Houdini's per-node inspection all
let the author see a stage's output before paying for the next. With layers (A3) c2viz can draw land, settlement and people
separately, grounded in stored state as the visuals rule requires, and a bad world is caught before any model is paid.

**M7. Caching of stages by input hash** (Houdini PDG). Land for a recipe need be built once; twenty people-seeds or arms reuse
it. Today each script regenerates, and the two-pass resize builds about four Worlds a pass (§5).

**M8. Linting definitions on their own** (RimWorld reports broken cross-references at start; Cataclysm checks its JSON). Packs,
techniques and livelihood tables should be validated as data before any world is built, so that a missing reference fails
there and not at the run gate.

**M9. What the agents know is part of the generated world.** Ultima Ratio Regum derives artefacts from culture; Dwarf Fortress
derives rumours and legends from history. For LLM agents the generated world includes each person's knowledge of kin, places
and ways. `_seed_ways` and the knowledge seeds at load (§1) are this layer; it deserves to be a stage with its own stored
output and checks, since it is what the agents actually read.

**M10. The generator is the experiment's instrument, so its own null arm matters.** Mixed-initiative research measures the
generator as the designer edits. For us: any world metric should be read against the same recipe with the pin or override
removed, which A1, A5 and A9 make a one-line change.

## 9. Sources not reached

The Game AI Pro chapter text, the CK3 wiki's History Modding page, the Minecraft Wiki's chunk format page and SideFX's SOP
caching pages were not read; Ultima Ratio Regum is covered only by secondary articles. To read the two blocked hosts directly,
`dwarffortresswiki.org` and `docs.neoforged.net` must be allowed in the session's network settings.
