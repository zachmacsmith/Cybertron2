# 04: what the world must support: Zach's intent, past and future (Opus read)

For WV-6. Zach (8 Dec): "Is there anything about how a world is currently stored that we would want to redesign at this point? ...
consider the intent behind the past things I designed/specced and also the current proposed future threads for how the world might
need to support those ... E.g. it needs to support ecologies in some manner, what about the lake failures? etc."

Read: the decided spec (world/, core/architecture.md and world_schema.md, environment/, seeding/, measurement/capacity.md, record/),
DECISIONS.md, the generation and ecology proposals named in the brief, OPEN.md, WORK.md, `docs/scenario_design.md`, the 37_growth
work packages (README, 04 to 06), and the code where a claim needed checking (`engine/world.py`, `engine/wild.py`, `landgen/write.py`,
`engine/run.py`, `wild/kinds.py`). Read-only. Zach's words are quoted as recorded; my readings are marked **inferred**.

## 0. The answer in brief

1. **Zach's intent has been consistent on one point: the world's land is the source, and it is kept.** Physical-first (D4-22), a mesh
   as ground truth (D2-174), the land kept with every run ("WTF would we throw it away?", D2-208), weather from it ("DEFINITELY NOT
   independent", D2-220), the ecology built up from it ("Everything should build up from the environment that is generated", 9 Nov).
   What is stored today does not honour this: the cells sit beside the world file, unread by the engine (02zzo §2 item 7); most of
   what the land knows is cut to a word on the way into the world file (every river "river" or "brook": Zach, 24 Nov, "why is every
   river the same?").
2. **"No engine change" (D2-177) was a staging rule for stage 1, not a principle**, and it is the main reason the stored world is
   thin. D2-177 says "the generator's *first stage* writes today's world format plus the mesh, with no engine change";
   generator_stage1.md puts the environment in stage 2 and places covering all land in stage 3. Every later decision (D2-208, D2-220
   to D2-229, Q-56) asks the engine to read more of the land. **Inferred:** a redesign is free to change the world format; what must
   survive is the versioning and replay discipline (D4-100, D1-1 to D1-5).
3. **The world file is not the world.** `World()` runs a second generation at load: decades of ecological history, legends, sites,
   shallows, methods by land, forests, default grass (`engine/world.py:147-299`, `engine/wild.py:86-126`). So the same world file
   starts differently under different code, against D2-173 ("the output is a complete world file, frozen with the run"). Runs are
   safe only because the run keeps checkpoints.
4. **The lake failures are a storage failure, not a tuning one.** A lake has never been a stored physical object (a level, an outlet,
   a catchment, a body). It has been a by-product of the fill under a quota (D2-191's cap; W-54 faults 9 and 10), tagged after the
   fact (D2-229's `water_body`), stocked by scripts (D4-120, OV-6), and patched at each failure (02zzzp §1, G1). Every water body
   needs to be a first-class record the generator writes and the engine holds.
5. **The future threads all need the same three things from the world:** the land at its grain in the engine's reach (forays,
   clearing, floods, animals placed, climate); state that can change on the land, not only on parcels (succession, works, dams,
   assarting, new settlements); and one history that land, weather, wildlife and people share (Q-45, wild_layer §3.9, L-182).
6. **The tensions Zach must decide are mostly about boundaries, not directions:** what the world file is (a recipe or an artefact);
   which layers are driven and which coupled; whether nodes stay fixed while the land under them becomes changeable; whether
   hand-made worlds get land; and whether one history drives the start of the world.

## 1. The intent behind what was designed and specced

### 1.1 What a world is for: leverage, dependence, and a partially observable environment

- **Leverage first.** scenario_design.md §1: "A society is worth running only if it has all five of these, in the mechanics, not in
  the prose": restricted access, chokepoints, conversion chains, enforcement, a capable agent on every side. Zach on the land (generator.md
  §7, 3 Nov): terrain matters for leverage ("which land is most useful, where the best resources are"), so "complexity that does not
  end in tangible differences is not worth much". The leverage check, "not realism, is the generator's measure of success" (§7).
- **Dependence by design, warned not refused.** D2-190 (Zach: "This should be a warning not a blocker"); D2-161 seeds nodes below what
  they sustain, "a world's designed dependence in one resource at a time"; generation_redesign §4.4 item 5 (a dependence profile across
  the region).
- **Food binds without dominating** (scenario_design §4), and a surplus must be possible: D2-242 (Zach, 20 Nov: "able to produce
  surplus up to some amount if there is greater capital / skill ... which is necessary in isolation for specialisation and trade to be
  possible").
- **A complex, partially observable environment.** Zach (8 Nov, living_populations §0): "this fits into the 'complex, partially
  observable environment' that is a core aim of the simulation. Wildlife is core relation to carrying capacity, and also seasonal /
  long term shifts + how they are managed." Populations are hidden state; people read signs and their own catch.
- **Shared state that cascades.** Zach (23 Oct, environment_state.md): risks should draw on "shared state that can interact" (a flood
  raises the water table, latrines seep into the well). And layers people cannot touch (groundwater, rivers) that still drive causes
  (§7).

**What the world must therefore hold:** who has what land and resource and how far apart (the dependency graph is in the land), and
hidden physical state that can move. **Supported today:** the dependency graph partly (resources, roads, livelihood fits); hidden
cascading state barely (D2-221's fast stocks are not built; L-23 deferred).

### 1.2 Physical-first: the land as the source, kept, and read

| Decision | Zach's words | What it asks of the stored world |
|---|---|---|
| D4-22 (22 Oct) | "I like this" | land generated physical-first; every layer overridable by hand |
| D2-174 (3 Nov) | "1. yes" | a mesh of small cells as ground truth; nodes, parcels, roads derived from it |
| D2-208 (10 Nov) | "let's actually store and build upon the world we are running in. Even just for reproducibility purposes WTF would we throw it away?" | the cells at full grain go with the world, into every run and its publication; the engine loads them and keeps the run's changes on top |
| D2-220 (16 Nov) | "weather should DEFINITELY NOT be independent from the generator"; 17 Nov: "surely the weather depends on the climate of a place?" | each place's climate written from its land and read by the scheduler |
| D2-221, D2-222 (17 Nov) | "2. that sounds about right" | fixed land properties from the cells; slow and fast stocks on parcels and areas; river reaches on `down`; weather on nodes |
| wild_layer.md (9 Nov) | "Everything should build up from the environment that is generated" | habitat by area from the land; the land summary written with the world |
| living_populations.md (8 Nov) | "the animals live on the land, not on the graph" (as recorded) | a coarse field over the land, parcels and nodes as windows |

**Status today.** D2-208 is decided and its first step built only for runs (`engine/run.py:862` `keep_land`: the cells copied into the
run as `land.npz`, published by WV-3), but "the engine itself does not read it yet" (the function's own docstring). W-25 waits on
Zach for the tile size and past runs. 02zzo §2 lists what is generated and never read: the node's rain, the world's temperature and
wind, the sea's distance for weather, drain rate, exposure, depth, terrain, the cells file, and `ground` (D2-66) which the generator
never writes. waters_general §0: the river's size (area drained, class, width) is cut to a word in `write.py:84` and fixed at two widths
in `wild/ecology.py:48-53`.

### 1.3 But designed from the node outward, at the resolution agents live at

- Zach (8 Nov, node_ecology.md): "maybe we should have designed everything first and foremost for the nodes. The land itself was
  supposed to be a general way to make systems interact from outside ... but you seemed to focus everything on that without considering
  how it actually fits into the society." Relevance test: an element must move a household's food or work by about 10% in some year.
- The agent's resolution is the node and the parcel graph: D4-2, D4-11, D4-35, D2-114 (no coordinates, no movement inside a node; Zach,
  24 Oct: "the graph's shape should come from the environment and terrain").
- **Reconciled (inferred):** the land is the source for systems, the node and parcel the interface for people. D2-222: cells are the
  fixed land's source, parcels and areas hold the stocks, nodes the weather. Q-50 (one grid or several) was closed as "in effect
  answered by D2-222 ... The 'how' is W-25's and Q-48's" (02zzr §1 A); the how is undecided (feature_packages §2.6).

### 1.4 Pinned and filled around; never fitted by one lever; designed worlds supported

- D2-173 (3 Nov; "1. I agree with this ..."): the world file is the input with gaps; what it gives is pinned; the rest generated
  layer by layer with keyed draws "so a change touches only what depends on it"; targets met by adjusting what is unpinned, "not by
  searching seeds"; a pin the physics cannot meet is refused with the reason; "the output is a complete world file, frozen with the run".
- D2-180: physics checks refuse; design checks warn unless required, "so a null arm can break them on purpose".
- D4-118 (13 Nov): "yes, use generator with places pinned. It should support this if not then I will want to improve it"; "You
  should be deciding the actual worlds to generate".
- Zach (14 Nov, generation_redesign §4.4): "it shouldn't just automatically change the landscape to fit the carrying capacity ... done
  badly this could just overoptimise specific features ... like giving really big fields, rather than being able to holistically
  create places that can richly support people in different ways." And on richness (§4.2): "a metaparameter for the generation,
  tunable for the whole world or specific places, that feeds into a bunch of things ... Otherwise ... I can only tweak population size."
- Zach (7 Dec, generator_fill_repair.md): "we define what we want now, and it fills in around it to create a world that makes sense.
  I think it should still be a land generator to some extent, but ones that fills and repair rather than just building and rejecting?"
  The proposal's reconciling rule (QV-7, open): the land may be shaped locally to make a stated fact true, never to meet a quantity.
- **Hand-made stays possible.** D4-22 ("every layer overridable by hand"); the 37_growth README ("Hand-crafting must stay possible:
  anything generated or emergent can be fixed explicitly in a spec"); 37.6 (a generator "writing an ordinary `start:` block (so a
  generated world can be saved, inspected and hand-edited)"); generator_fill_repair §9 ("tiny controlled worlds are not generation's
  work; they stay hand-written").

**Status today.** The survey (02zzzq §0) and 02zzzp show the opposite of D2-173 and D2-180 in practice: pins fall back silently, two
checks are hard-coded to pass, 18 scripts patch worlds after generation, five models of capacity, seed loops in three scripts. Nothing
in the stored world records which values were pinned, which drawn, which patched, so a world file cannot say what it was asked to be.

### 1.5 Today's format, one envelope, a window on a larger world

- D2-177 (3 Nov; "1. yes 2. sure"; "the land should also be generating coasts, thus with oceans, and lakes"; "these should be somewhat
  configurable"): stage 1 writes today's format plus the mesh, no engine change; every number a world setting.
- D2-191 (2 Nov; "build this out"; "rn the environments generated don't make a whole bunch of sense"): one envelope, temperate
  oceanic; seven landscape systems; "lakes only in fens and uplands".
- D2-178: a coarse macro world of templates and noise; the region played is a window on it. Plates "probably deferred indefinitely"
  (L-39); a coarse planet (ecosystems §4c, Zach 2 Nov) kept for later.
- **Status:** only the window's cells are saved (`landgen/write.py:718-727`; inferred that the macro layer is discarded). What lies off
  the window (a river's source, a sea beyond the edge, off-map spouses) has no stored referent; generation_redesign §4.3 asks that an
  off-map place exist "only as a named node of the world".

### 1.6 Reproducible, frozen, paired, versioned

- D2-70 (keyed draws); D4-4 (external change the same in every arm); D1-1 (fork, resume, rerun; a map through the history; exactly
  what an agent saw; a human playing); D1-3 (a published run back to a local one); D1-4 (frozen data tables); D4-100 (the world
  record's shape versioned); D4-124. The 37_growth README: "Old runs replay byte-identically under their frozen settings."
  scenario_design §7: "Freeze worlds before launching."
- **Status:** a run freezes its resolved spec, data tables and (now) cells, and checkpoints its state. The world file is not frozen in
  this sense (checked: `engine/wild.py:105-119` runs `history_years` of the ecology and seeds plants, sites and legends at every
  build; `world.py:147` every forest's stocks; `world.py:293-299` water bodies, shallows, willow). On restore the water bodies are
  re-joined (`WA.link`, resume_from_last.md): derived references live in state.

### 1.7 People with a past, written into the world

- H-4, D4-21 ("Worlds are seeded as a society with a past ... written into each agent's knowledge from its own position"); D2-139
  (Zach: "EVERYTHING should be counted in days"); D2-153; D2-187 and D2-349 (what each household knows is by place and acquaintance).
- generation_redesign §4.3 (with Zach, 14 Nov): the present population an input, the past built backward; kin across villages;
  villages founded at different times; "births and deaths read the land and the weather"; "clearing is part of the history". Built as
  an opt-in bridge (DV-2, DV-3); Q-45 open (the frame; 80 or 200 years; off-map spouses only from a named node).

### 1.8 Calibrated across a distribution of worlds, with null arms

- D2-228 (17 Nov): "a distribution of different core test worlds covering a diverse range of potential environments not to remove
  diversity but see that our calibrations generalize in relatively expected ways ... Don't expect them to be the same." D2-245, D2-252.
- Null arms: D2-180, D2-225 (each environment system "behind a world setting, with dry runs and a null arm"), D2-270 (each coupling
  off "only by an explicit setting in the world's spec"), feature_packages P7 ("a package off is a clean null arm"), scenario_design §6.
- dependence_ladder.md: worlds that differ only in one village's fields, everything else "identical in every world"; generation_redesign
  §4.5.4: "stable under edits".

### 1.9 Pictures from the state

CLAUDE.md (Zach, 24 Oct): a picture "may only show what the state holds, at the resolution the state has". Zach (6 Dec, WV-3): "it
seems like this isn't utilising the actual underlying land data? Should that not be going into the visualiser?" So the visual needs
the land kept, at its grain, for every run it draws; a hand-made world, with no land, can only be drawn by presentation choices.

## 2. What future threads need from the world

Columns: the thread and its source; whether today's stored world supports it; what it would need.

### 2.1 Ecology over time

| Need | Source | Today | What it needs |
|---|---|---|---|
| Wild populations by area, groups near people, traces, legends | D2-199, D2-202, D2-195; wild_layer §3; spec/environment/wildlife.md | **Partly.** `wild.land` (areas, links, rivers) is written by the generator into the world file (schema v5); the populations' starting state is computed at `World()` from decades of history (`engine/wild.py:96-119`), not stored | the starting populations, phases and legends stored as part of the world artefact (or the history declared a reproducible stage with its code version); one population shape (feature_packages §2.3) |
| Succession (forest to scrub and back), vegetation as a slow layer | D2-156 (under 40% trees turns to scrub); D2-221 (vegetation on the year clock); feature_packages §2.5 ("Succession ... is a slow coupled layer") | **Only as a cover flip on a parcel** (forest stocks, `cover`, `was`); no slow vegetation layer on areas or cells | slow stocks on parcels and areas (D2-222), a cover that is state, not a fixed label; the land's potential (what the cell would grow back to) kept as a fixed property |
| Fish per water body; resident fish from the land | D2-229 (Zach: "The stock should not just be for the parcel, it should be for the lake?"); OV-6; L-75; L-116; waters_general §2 | **No.** The generator writes bodies and tags parcels but stocks none (0 of 109 bodies, waters_general); four scripts stock fish by hand; fens are not bodies; the sea has no body; wild fish and people's fish linked one way (L-116) | water bodies as first-class records with their physical facts (area, depth, kind, flow, warmth, catchment), stocked by one rule at world making, the wild layer reading the same record |
| The river's size carried through | waters_general §0 (Zach, 24 Nov: "why is every river the same?") | **No.** Area drained, class, floodplain width and depth computed and dropped | each reach's flow, width, class and length stored on the reach |

### 2.2 The lake failures, read as a requirement

The chronology: (1) 2 Nov, 53 to 261 lakes a world, every hollow filled (temperate_landscapes §1); answered by breaching hollows and a
cap, lakes only in fens and uplands (D2-191). (2) 13 Nov, "a hollow pinned for a lake is rarely filled, so lake places are meres on a
river for now" (L-75); `on: lake` falls back to any pond (`settle.py:100`, 02zzzp G4). (3) 16 Nov, Meresby by a pond (Q-57 a), fixed
on a branch. (4) 17 Nov, a lake's fish by its area, in a script (D4-120); then one stock per body (D2-229). (5) 20 Nov, a laid lake
"comes out any size" (0 to 37 km², W-54 fault 9) and upland lakes hit the cap (fault 10); answered by exempting the laid lake from the
cap (02zzzp G1). (6) 7 to 8 Dec, a sized tarn meets its area but is banked on most of its rim and "belongs in `physical.build`'s lake
stage" (fill_repair §7.2); the tarn was "tuned on its test cases" (02zzzp §2.4); "lakes are a quota, not hydrology" (02zzzp §1).

**What it says about storage (inferred):** a lake is decided nowhere and stored nowhere as itself. The fill leaves water in hollows,
a count keeps some, a tag names a body afterwards, a script sizes its fish, and the engine re-links bodies on restore. Nothing holds the
lake's level, outlet sill, depth or catchment, so no later stage (fish, ice on a large lake that "freezes last" (W-54 §6), floods,
beaver ponds, a mill dam, draining a fen) can reason about it. The requirement is a **water-body record decided in one stage of the
land and carried, with its physical facts, into the world the engine holds**, and lakes chosen by hydrology (a hollow kept where its
inflow beats its loss and its sill), not by a quota.

### 2.3 Climate and weather from the land

- D2-220, Q-56 (1): two levels (the region's parameters, each place's response), "built now as one derived profile (the generator
  writes node `temp_c`, `sea_km`, `exposure` and the world's climate ...)". **Today:** the weather reads a node's height only (W-51;
  02zzo). **Needs:** the climate profile per node (and per area when weather is drawn finer) stored in the world; the world's climate
  stored as data, not as `CLIMATE` constants.
- The weather is a driven layer, computed in a cache outside `World.s` (feature_packages §2.2), so every arm meets the same weather
  (D4-4). feature_packages open question 7 asks whether it may become coupled. **Inferred:** while it stays driven, the world must
  store the inputs that make it reproducible (the climate profile and seed), and the run must freeze the code or the drawn series.
- D2-227 (Zach: "That's fair. some places will be harsher"): harsh winters from a place's own climate; W-54 fault 6 shows no node
  above 454 m in the upland worlds, so the stored world cannot yet hold the harsh places the decision expects.

### 2.4 The environment's stocks and their channels

D2-221 to D2-225: three speeds; cells as the fixed source, not stepped; parcels and areas holding slow and fast stocks; reaches strung
on `down`; lateral effects only along named channels (down, adjacency, links); floods, drought, freezes, erosion and fire as thresholds
of the stocks; each behind a world setting with a null arm. **Today:** fixed properties partly on `parcels.land` (read: base fertility
only, D4-112); areas and links in `wild.land`; fast stocks not built (L-71); the river's night record in `wild.river` (schema v15). **Needs:**
one declared mapping between cells, parcels and areas (which cells make which parcel and area, both ways), so a stock on an area can
be read by a parcel and a change on a parcel can be pushed to its cells; the channels (down, adjacency, links) stored as graphs over
those places; every fixed property the stocks read stored at the grain they are read.

### 2.5 Land that changes

| Change | Source | Today | What it needs |
|---|---|---|---|
| Clearing, piecemeal (assarting) | D4-60 (Zach: "Can they not clear land at all and make new plots?"); L-153 (Zach: "would it not make more sense if they clear away plots at a time"); clearing.md ("a split ... left for when land is generated") | whole parcels only | parcels that can split or carry partial state, grounded in cells |
| Places finer with use | generator.md §8 (deferred by Zach: "outline the split to look at") | none | the same: cells under every parcel, wild land as large parcels |
| Works on physical facts: bridges, leats, dams, causeways, wells, drainage, embanking | L-34 (Zach: "bridges I think would need to be built on top of a better environmental generator"); L-120 (K7 land works); D2-185 stage 2 (draining, embanking, burning heath); environment_state §7 | none on the land; weirs as buildings on water parcels | heights, rivers, fords and water levels the engine can read and a work can change through a primitive |
| Floods, spates, silt | D2-224, D2-226; environment_state §7 ("clearing ... a slope, then faster runoff, then higher floods downstream") | not built | height above the river and drainage per parcel; the river's level as state |
| Beavers and other engineers | wild_layer §3.2 `engineers` ("what it writes to the land (water level, turf, deadwood)") | **faked:** a lodge's dam multiplies the grass capacity of nearby meadow by 0.6 and fish by 1.3 (`wild/kinds.py:489`); no water level changes | water level as state of a water body, so a dam, a weir and a flood are one physics |
| Fields and covers changing | D4-60, D2-156 | `cover`, `was`, `clearing` on parcels | the same, plus the cells' cover if the land is to be drawn and read at its grain |
| Roads built, paths from use | generator.md §6 C ("repeated crossings make a link a path, so roads emerge from use"); L-5 | roads fixed in the world file | roads as state that can be built, improved or worn (inferred: needs Zach's choice of A or C, deferred) |

### 2.6 Villages growing and new settlements

- W-93 (demography and growth), L-104 (MAJOR: the descendants benchmark, Zach 10 Nov: "a major thing to come back to"; "fast
  reproduction is intended ... managing resources, developing and expanding to new land is the test"), D4-115 (peoples worlds:
  "significantly larger than the starting area ... further, nicher areas with rare resources"), D4-47 (unexplored places), D4-118
  (`vacant: true` places), generator.md's map purpose ("room to grow into: wild land not yet in any parcel, cleared and claimed later").
- L-33 constrains it: "Nodes stay fixed pieces of geography (never re-drawn: claims, memories, seats and the record are built on their
  names); a village becomes a city by filling its node ... and building over its neighbours."
- **Today:** new land exists only where the world file put a node (a vacant place, a wild node). Wild land between nodes is the wild
  layer's areas, not places a person can claim or settle. **Needs:** land beyond the parcels that can become parcels (and, under L-33,
  node identities that never change while what a node covers can grow); a way for a settlement to appear in a run (a new node made from
  the land on demand, keyed so it is always the same: generator.md §6's "places appear where people go"). Not decided.

### 2.7 Forays, routes and animals placed

L-105 (Zach, 10 Nov: "building proper forays can be deferred ... we will split that off into its own thing") waits on D2-208's land:
"the route module for forays; animals placed by habitat inside an area; signs that show where game really is" (land_kept.md Why).
**Today:** no. **Needs:** the cells loaded by the engine at a route's grain (land_kept open question 1: about 500 m tiles).

### 2.8 History and legends

- People's history: the tree and history from the generator, now opt-in backward (§1.7). The world's own hard years are not used:
  "The hard winters are three random years, not the world's own climate" (generation_redesign §3.5); L-182: the elders' line almost
  never renders because "the generator dates its hard winters several to one world year".
- Wild history: run at `World()` with its own weather draws (`engine/wild.py:104-110`), seeding counts, sites and legends; wild_layer
  §3.9: "The record of that history seeds the world's lore: what the elders say happened, true or not."
- L-117 lists "emergent legends"; D2-195 legendary individuals.
- **Needs (inferred):** one timeline before day 0, shared by weather, wildlife, land use and people, generated once, stored with the
  world, and readable by the seeding of memories and lore. Today there are three unconnected pasts (people in the generator, wildlife
  in the engine at load, weather drawn ahead but not remembered).

### 2.9 Scales and regions

D2-178 (window on a macro world; not stored), ecosystems §4c (a coarse planet, later), L-39 (plates, probably never), generator.md §6
(places as the world's, reach as the observer's; deferred, L-33, L-35), D4-115 ("all travel distances should be integer multiples"),
the peoples worlds much larger than the homes. **Today:** one window of about 50 km, one envelope, nodes and roads only. **Needs, at
least:** a stored referent for what lies beyond the window (a named off-map node; a river's inflow; a sea), and room in the format for
a coarser layer above and a finer one below without changing node identities. A full multi-scale world is not asked for now (L-109:
"so I don't accidentally scope creep into trying to build the entirety of human history" is about the technology map, but states the
same restraint).

### 2.10 Branching, resume, human play, publishing, visuals

- Fork and interventions (D1-4): "typed ops on primitives, applied through `World.apply`". **Needs:** any land change an intervention
  might make (a flood, a felled wood, a dam) to be a primitive on stored state; a driven layer cannot be intervened on (feature_packages
  §2.2).
- Resume and replay: land hash in `run.json`; "Resume and replay refuse a land whose hash differs" (land_kept §4, proposed). Derived
  links (`WA.link`) rebuilt on restore. **Needs:** the checkpoint to hold everything, with no references that must be re-derived.
- Import of published runs (D1-3) and the website: land files now exported (WV-3). The map (record/views.md: "The world has no
  coordinates ... a layout is computed once per run and stored with it"). **Needs:** the land and any layout to be part of the run's
  published record; L-129 (a wiki of the world's rules) asks nothing of storage beyond versioned schema.
- Human play (D1-1, record/human_play.md): the same context and verbs as an agent. **Inferred:** nothing new from the world.

### 2.11 Calibration worlds, subsistence worlds and experiments

D2-245's twelve worlds (lowland to cold north and lake country), D2-242 and D2-347 (a water-only village lasts the year), dependence
ladders, the stable engine for comparative runs (W-111: World 0b and Eelmouth on a pinned tag). **Needs:** worlds that are artefacts (the
same bytes every time, a hash), editable by one statement with everything else held (dependence_ladder; generation_redesign §4.5.4),
every switched-off system a clean null arm (P7, D2-270), and a record of what was stated, drawn, repaired and patched (fill_repair §8:
"The report is always written ... Nothing is dropped silently").

### 2.12 Social structure apart from the world

L-106 (MAJOR, Zach 12 Nov: "separating social structure form the world"; "we should tend toward agent controlled memory"). feature_packages
§2 sorts the state into space, layers, bodies, populations, records and minds. **Inferred:** a redesign of storage is the moment to keep
the physical world (space, layers, populations, bodies) apart from social records and minds in the stored format, so that the land and
its history can be generated, kept, versioned and published on their own, and a world's society swapped on the same land (the
dependence ladder, the peoples benchmark's mirror matches, Q-42 b).

## 3. Tensions between intents

**T1. "No engine change" against a world the engine reads.** D2-177 kept stage 1 cheap. D2-208, D2-220, D2-221, D2-222 and Q-56 (2)
all want the engine to read the land. The result is the gap of 02zzo §2: the generator computes rain, depth, drainage, exposure, river
size and springs, and the stored world drops or ignores them. Reading D2-177 as scoped to stage 1 (its own wording) removes most of the
tension; what remains is D4-100's versioning and the replay of old runs.

**T2. Land as the source against design from the node.** Both are Zach's (D2-174, D2-208, 9 Nov; and 8 Nov's "first and foremost for the
nodes"). They meet only if the mapping between cells, parcels and areas is explicit and stored (D2-222 says who holds what, not how
they map). Q-50 was closed as answered by D2-222 with "the how" left open; the how is what a storage redesign must decide.

**T3. Generated against hand-written.** Hand-crafting must stay possible (D4-22, 37 README, fill_repair §9), but a hand-made world has
no land: the wild layer falls back to "nothing lives yet" (`engine/wild.py:90-92`), c2viz invents a plan, land_kept open question 3
("Whether hand-made worlds should get a land drawn from their layout") is open. Every land-based feature (forays, floods, climate by
place) then needs a second path or excludes hand-made worlds. **Choice:** give every world a land (drawn from a hand layout, or a
generated land with hand pins), or declare land-based features off for worlds without land.

**T4. One-way pipeline, fill and repair, or one history.** D2-173 (adjust the unpinned, no seed search), generation_redesign (present
first, past built backward, clearing and village ages as the result of a history, one decision graph), and fill_repair (a statement
of the present, met by siting, use and local land repair) are compatible in aim but not in order. generation_redesign wants use (what
is cleared, where fields are) to come from the history; fill_repair wants use from livelihoods within bounds now, with clearing from
history "plugged in, built elsewhere". Zach's two rules (14 Nov: the land never fitted to the people; 7 Dec: fill in around what is
wanted) are reconciled by QV-7's distinction (shape land for a fact, never for a quantity), still undecided.

**T5. The generator decides the start, against the engine generating at load.** D2-173 wants a complete, frozen world file; the engine
derives forests, grass, water bodies, shallows, willow, wild history, sites, legends and methods at `World()`. The same file starts
differently under new code. Either the world file becomes the complete starting state (the engine only loads), or the derivations are
declared a stage of generation with their code version recorded.

**T6. Driven against coupled.** D4-4 and D2-70 want external change the same in every arm. Land that changes (D2-224's floods from
stocks; clearing speeding runoff, environment_state §7; beaver dams) is coupled by nature. Weather stays driven unless Zach answers
feature_packages question 7 otherwise; the water and soil stocks are coupled. The stored world must say which layer is which (feature
packages §2.2's rule).

**T7. One envelope against a distribution of worlds.** D2-191 fixes the temperate envelope; D2-228 and D2-245 ask for high mountains,
a cold north and lake country, and W-54 found the envelope's rules break there (tree line by mean temperature, fault 5; uplands too
low, fault 6; one floodplain clay in every village, fault 11). ecosystems §4c's planet is kept for later. A format that stores a world's
climate and ecosystems as data, not constants, keeps both open.

**T8. Real magnitudes against the compressed year.** D2-259 (real values within 20%), D2-273 (three clocks), node_ecology's scaling, L-162
and W-96 (Zach, 23 Nov: "unifying all space everywhere ... This is def needed"). **Inferred:** the stored land should hold physical
quantities in real units (km², mm, m, kg), and the engine derive its stocks through one declared conversion, so the land does not have
to be regenerated each time a clock or a unit of size changes.

**T9. Fixed nodes against land that can be re-cut.** L-33 keeps node identities fixed for good; generator.md §6 and §8 (places finer with
use, travel across country, places appearing where people go) and L-153 (assarting) want parcels to split and new places to appear.
Compatible if identities (nodes, parcels once named) never change while their extent is state over the cells; not yet designed.

**T10. Experiments need stable worlds; the generator and engine keep changing.** land_kept rejects regenerating from the seed ("It breaks
whenever the generator changes, which it does often"). So every world used in an experiment must be stored whole, with a hash, and
edited only by a statement whose effects are reported (dependence_ladder, generation_redesign §4.5.4), not regenerated.

## 4. Requirements a redesign must meet (ranked)

1. **The world is a complete, hashed artefact.** Everything the run starts from (land at its grain, places, water bodies, populations
   and their history, people and their past, the climate profile) is in the stored world; the engine loads and never derives a
   starting state (D2-173, D2-208, D1-1, scenario_design §7). Sources: §1.6, T5, T10.
2. **The land is kept and read at the grain each system needs,** with one stored mapping between cells, parcels and areas, both ways
   (D2-174, D2-208, D2-222; Q-50's open how). Sources: §1.2, §2.4, T2.
3. **Water bodies are first-class records** (lakes, reaches, fens, the sea), decided in one land stage with their physical facts (area,
   level, depth, sill, catchment, flow, kind), stocked by one rule, read by people and wildlife alike (D2-229, OV-6, L-75, L-116,
   waters_general §0 and §2, W-54 faults 9 and 10). Sources: §2.1, §2.2.
4. **Nothing the generator computes is lost on the way into the world** that a decided rule reads or will read (rain, temperature,
   exposure, depth, drainage, height above the river, river size, springs; 02zzo §2). Sources: §1.2, T1.
5. **Physical state on the land can change through primitives** (cover, vegetation, water level, clearing part of a parcel, works,
   floods), with driven and coupled layers declared (D4-34, D2-221, D2-224, feature_packages §2.2). Sources: §2.5, T6.
6. **What was stated, pinned, drawn, repaired and patched is recorded with the world,** so every check reads the world the engine runs
   and nothing is dropped silently (D2-173, D2-180, fill_repair §8, 02zzzp, DV-4). Sources: §1.4, §2.11.
7. **One history before day 0,** shared by weather, wildlife, land use and people, stored, and readable by seeded memory and lore
   (D4-21, generation_redesign §4.3, wild_layer §3.9, L-182). Source: §2.8.
8. **Worlds edit locally:** a change to one statement moves only what depends on it, with the moves reported, so controlled arms
   differ in one factor (D2-70, D2-173, generation_redesign §4.5, dependence_ladder). Source: §2.11.
9. **Versioned schema with fragments by system,** so each pack (and later package) owns its fields and a pack off is a clean null arm
   (D4-100, D2-244, P7, D2-270). Sources: §1.8.
10. **Room to grow:** land beyond the parcels that can become places, with stable identities for nodes and named parcels (L-33, L-104,
    D4-47, D4-118, generator.md §6). Source: §2.6.
11. **Physical quantities in real units, one declared conversion to engine stocks** (D2-259, D2-273, W-96, L-162). Source: T8.
12. **Hand-made worlds remain first-class,** either by getting a land or by a declared fallback each land-based feature honours (D4-22,
    37 README, land_kept Q3). Source: T3.
13. **The physical world stored apart from social records and minds,** so a society can be swapped on the same land (L-106,
    feature_packages §2). Source: §2.12.
14. **Climate and ecosystems as data per world, not constants,** so the envelope can widen without a format change (D2-191, D2-220,
    D2-228, ecosystems §4c). Source: T7.

## 5. Tensions Zach must decide

1. **What the world file is:** the complete starting state (the engine only loads), or a recipe the engine completes at load with its
   code version recorded (T5).
2. **Whether D2-177's "no engine change" still binds** after stage 1, or the world format may change with a schema version and an
   upgrade path for old worlds and runs (T1).
3. **The cells' role:** the base space, with parcels and areas as stored groupings (feature_packages §2.6 a), or each layer on its own
   grid with declared maps (b) (T2; Q-50's how; W-25's tile size).
4. **Whether hand-made worlds get a land** (land_kept open question 3) or land-based features are declared off for them (T3).
5. **The order of generation:** fill and repair to a stated present (QV-7 to QV-10), one history that produces the present
   (Q-45), or the history inside the fill as a lever (T4).
6. **Which layers are coupled:** the weather kept driven (feature_packages question 7); water, soil and cover coupled (T6).
7. **Whether nodes stay fixed while parcels and places can be re-cut over the cells**, and whether new settlements can appear in a run
   (L-33, generator.md §6 and §8, L-153; T9).

## 6. Open questions

1. Should the wild layer's pre-run history (and legends, sites, plants) be moved into generation and stored, given it is the largest
   part of the starting state the engine now derives (`engine/wild.py:96-126`)?
2. Should past runs' worlds be regenerated to recover their land (land_kept open question 2), and is a run without land still a run
   the record must support in full (views, c2viz)?
3. Is a lake to be chosen by hydrology (inflow, loss, sill) in the land stage, with the quota removed, and the sea and fens made water
   bodies (§2.2)?
4. Which grain does each system read: routes about 500 m (land_kept), the wild areas 300 m to 8 km (wild_layer §3.1), the 150 m cells,
   parcels? Is one declared grain per system enough, or must all be kept?
5. How much of the macro world and the land beyond the window should be stored as referents (a river's inflow, an off-map town, a
   sea), given D2-178 and Q-45's "a named off-map node"?
6. Does the social layer (households, claims, agreements, kept lines) move out of the world record now, or only when L-106 is taken up?
7. Should a world record what it was asked to be (the statement) beside what it is, so later tools can tell a pinned fact from a drawn
   one, and a patch from either?
8. Do the subsistence and calibration worlds (D2-242, D2-245) need people and land at the same time, or can the land be calibrated
   alone (D2-245: "no people except where a check needs them") and societies laid on it afterwards, which requirement 13 would allow?

*Sources: the files and ids cited inline; code checked: engine/world.py, engine/wild.py, engine/run.py, landgen/write.py, wild/kinds.py.*
