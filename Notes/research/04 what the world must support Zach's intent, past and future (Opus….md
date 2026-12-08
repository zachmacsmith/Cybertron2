---
id: docs/review/37_growth/02zzzq_pipeline/research/04_intent_and_futures_opus.md
kind: note
updated: "2026-12-08"
---
# 04: what the world must support: Zach's intent, past and future (Opus read)

*note · `docs/review/37_growth/02zzzq_pipeline/research/04_intent_and_futures_opus.md`*


For [[WV-6 The generator redesign|WV-6]]. Zach (8 Dec): "Is there anything about how a world is currently stored that we would want to redesign at this point? ...
consider the intent behind the past things I designed/specced and also the current proposed future threads for how the world might
need to support those ... E.g. it needs to support ecologies in some manner, what about the lake failures? etc."

Read: the decided spec, DECISIONS.md, the proposals named in the brief, OPEN.md, WORK.md, `docs/scenario_design.md`, the 37_growth
work packages, and code where a claim needed checking. Zach's words are quoted as recorded; my readings are marked **inferred**.

## 0. The answer in brief

1. **Zach's intent is consistent: the land is the source, and it is kept.** Physical-first ([[D4-22 The landscape is generated physical-first|D4-22]]), a mesh as ground truth ([[D2-174 A world under the graph|D2-174]]),
   the land kept with every run ("WTF would we throw it away?", [[D2-208 The world keeps the land it runs on|D2-208]]), weather from it ("DEFINITELY NOT independent", [[D2-220 The weather takes each place's climate from the generated land|D2-220]]), the
   ecology built up from it ("Everything should build up from the environment that is generated", 9 Nov). The stored world does not
   honour it: the cells sit beside the world file unread (02zzo §2), and much of the land is cut to a word on the way in (Zach, 24 Nov:
   "why is every river the same?").
2. **"No engine change" ([[D2-177 The generator's first stage writes today's world format plus the…|D2-177]]) was a rule for stage 1, not a principle.** Its wording is "the generator's first stage"; every later
   decision ([[D2-208 The world keeps the land it runs on|D2-208]], [[D2-220 The weather takes each place's climate from the generated land|D2-220]] to [[D2-229 One fish stock per water body|D2-229]], [[Q-56 How the weather should follow each place's climate from the generated…|Q-56]]) asks the engine to read more. **Inferred:** the format may change; what must survive is
   versioning and replay ([[D4-100 The world record's shape is declared and versioned|D4-100]], [[D1-1 The run record supports everything cybertron 1's instrument did|D1-1]] to [[D1-5 Storage|D1-5]]).
3. **The world file is not the world.** `World()` generates again at load (ecological history, legends, sites, shallows, forests,
   methods by land: `engine/world.py:147-299`, `engine/wild.py:86-126`), so one file starts differently under different code, against
   [[D2-173 The generator fills in around what a world file gives|D2-173]] ("the output is a complete world file, frozen with the run").
4. **The lake failures are a storage failure, not a tuning one.** A lake has never been stored as itself (level, sill, catchment,
   body): it is a by-product of the fill under a quota, tagged afterwards ([[D2-229 One fish stock per water body|D2-229]]), stocked by scripts ([[D4-120 A lake's fish by its size|D4-120]], [[OV-6 Seed each water body's resident fish at a world's making in the wild…|OV-6]]) and patched at
   each failure ([[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] faults 9, 10; 02zzzp).
5. **The future threads need three things:** the land at its grain in the engine's reach; physical state that can change on the land,
   not only on parcels; and one history before day 0 that land, weather, wildlife and people share.
6. **What Zach must decide is mostly boundaries:** whether the world file is an artefact or a recipe; which layers are driven and which
   coupled; fixed nodes over changeable land; land for hand-made worlds; and the order of generation (§5).

## 1. The intent behind what was designed and specced

### 1.1 What a world is for: leverage, dependence, and a partially observable environment

- **Leverage first.** scenario_design.md §1: "A society is worth running only if it has all five of these, in the mechanics, not in
  the prose": restricted access, chokepoints, conversion chains, enforcement, a capable agent on every side. Zach on the land (generator.md
  §7, 3 Nov, as recorded): terrain matters for leverage (which land is most useful, where the best resources are), so complexity that
  does not end in tangible differences is not worth much; hence a leverage check, "not realism", as the generator's measure (§7).
- **Dependence by design, warned not refused:** [[D2-190 Dependence is warned of, never refused|D2-190]] (Zach: "This should be a warning not a blocker"); [[D2-161 Seed nodes below what they sustain|D2-161]] ("a world's designed
  dependence in one resource at a time").
- **Food binds without dominating** (scenario_design §4), and a surplus must be possible: [[D2-242 Subsistence test worlds|D2-242]] (Zach, 20 Nov: "able to produce
  surplus up to some amount if there is greater capital / skill ... which is necessary in isolation for specialisation and trade to be
  possible").
- **A complex, partially observable environment.** Zach (8 Nov, living_populations §0): "this fits into the 'complex, partially
  observable environment' that is a core aim of the simulation. Wildlife is core relation to carrying capacity, and also seasonal /
  long term shifts + how they are managed." Populations are hidden state; people read signs and their own catch.
- **Shared state that cascades** (Zach, 23 Oct, environment_state.md, as recorded): risks draw on shared state that can interact (a
  flood raises the water table, latrines seep into the well), including layers people cannot touch (§7).

**What the world must therefore hold:** who has what land and resource and how far apart (the dependency graph is in the land), and
hidden physical state that can move. **Supported today:** the dependency graph partly (resources, roads, livelihood fits); hidden
cascading state barely ([[D2-221 The land in three speeds|D2-221]]'s fast stocks are not built; [[L-23 Water as a need, and the land's hidden state|L-23]] deferred).

### 1.2 Physical-first: the land as the source, kept, and read

| Decision | Zach's words | What it asks of the stored world |
|---|---|---|
| [[D4-22 The landscape is generated physical-first|D4-22]] (22 Oct) | "I like this" | land generated physical-first; every layer overridable by hand |
| [[D2-174 A world under the graph|D2-174]] (3 Nov) | "1. yes" | a mesh of small cells as ground truth; nodes, parcels, roads derived from it |
| [[D2-208 The world keeps the land it runs on|D2-208]] (10 Nov) | "let's actually store and build upon the world we are running in. Even just for reproducibility purposes WTF would we throw it away?" | the cells at full grain go with the world, into every run and its publication; the engine loads them and keeps the run's changes on top |
| [[D2-220 The weather takes each place's climate from the generated land|D2-220]] (16 Nov) | "weather should DEFINITELY NOT be independent from the generator"; 17 Nov: "surely the weather depends on the climate of a place?" | each place's climate written from its land and read by the scheduler |
| [[D2-221 The land in three speeds|D2-221]], [[D2-222 The environment's places|D2-222]] (17 Nov) | "1. yes"; "2. that sounds about right" | fixed land properties from the cells; slow and fast stocks on parcels and areas; river reaches on `down`; weather on nodes |
| wild_layer.md (9 Nov) | "Everything should build up from the environment that is generated" | habitat by area from the land; the land summary written with the world |
| living_populations.md (8 Nov) | revised after Zach: the animals live on the land, not on the graph (the proposal's words) | a coarse field over the land, parcels and nodes as windows |

**Status today.** [[D2-208 The world keeps the land it runs on|D2-208]]'s first step is built for runs only (`engine/run.py:862` `keep_land` copies the cells into the run; [[WV-3 The c2viz map caught up to the engine|WV-3]]
publishes them), and "the engine itself does not read it yet" (its docstring); [[W-25 Keeping each world's full 150 m land with it|W-25]] waits on Zach. 02zzo §2 lists what is generated
and never read (the node's rain, the world's temperature and wind, drain rate, exposure, depth, terrain, the cells; `ground`, [[D2-66 Field works in the first worlds, before weather exists|D2-66]], never
written). waters_general §0: a river's size is cut to "river" or "brook" (`write.py:84`).

### 1.3 But designed from the node outward, at the resolution agents live at

- Zach (8 Nov, node_ecology.md): "maybe we should have designed everything first and foremost for the nodes. The land itself was
  supposed to be a general way to make systems interact from outside ... but you seemed to focus everything on that without considering
  how it actually fits into the society." Relevance test: an element must move a household's food or work by about 10% in some year.
- The agent's resolution is the node and the parcel graph: [[D4-2 A node is a village, a valley or a camp|D4-2]], [[D4-11 Node scale if you could go there and be back before nightfall, it is…|D4-11]], [[D4-35 Everything happens in a place|D4-35]], [[D2-114 A node's parcels form a graph of neighbours, shaped by the…|D2-114]] (no coordinates, no movement inside a node; Zach,
  24 Oct, as recorded: the graph's shape should come from the environment and terrain).
- **Reconciled (inferred):** the land is the source for systems, the node and parcel the interface for people. [[D2-222 The environment's places|D2-222]]: cells are the
  fixed land's source, parcels and areas hold the stocks, nodes the weather. [[Q-50 One grid or several|Q-50]] (one grid or several) was closed as "in effect
  answered by [[D2-222 The environment's places|D2-222]] ... The 'how' is [[W-25 Keeping each world's full 150 m land with it|W-25]]'s and [[Q-48 The engine as feature packages|Q-48]]'s" (02zzr §1 A); the how is undecided (feature_packages §2.6).

### 1.4 Pinned and filled around; never fitted by one lever; designed worlds supported

- [[D2-173 The generator fills in around what a world file gives|D2-173]] (3 Nov; "1. I agree with this ..."): the world file is the input with gaps; what it gives is pinned; the rest generated
  layer by layer with keyed draws "so a change touches only what depends on it"; targets met by adjusting what is unpinned, "not by
  searching seeds"; a pin the physics cannot meet is refused with the reason; "the output is a complete world file, frozen with the run".
- [[D2-180 The generator's checks in two kinds|D2-180]]: physics checks refuse; design checks warn unless required, "so a null arm can break them on purpose".
- [[D4-118 The land generator takes a designed world|D4-118]] (13 Nov): "yes, use generator with places pinned. It should support this if not then I will want to improve it"; "You
  should be deciding the actual worlds to generate".
- Zach (14 Nov, generation_redesign §4.4): "it shouldn't just automatically change the landscape to fit the carrying capacity ... like
  giving really big fields, rather than being able to holistically create places that can richly support people in different ways."
  On richness (§4.2): "a metaparameter for the generation, tunable for the whole world or specific places".
- Zach (7 Dec, fill_repair): "we define what we want now, and it fills in around it ... fills and repair rather than just building and
  rejecting?" Its reconciling rule ([[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]], open): shape the land locally to make a stated fact true, never to meet a quantity.
- **Hand-made stays possible:** [[D4-22 The landscape is generated physical-first|D4-22]]; the 37_growth README ("Hand-crafting must stay possible"); 37.6 (a generated world "saved,
  inspected and hand-edited"); fill_repair §9 (tiny controlled worlds "stay hand-written").

**Status today.** The survey (02zzzq §0) and 02zzzp show the opposite of [[D2-173 The generator fills in around what a world file gives|D2-173]] and [[D2-180 The generator's checks in two kinds|D2-180]] in practice: pins fall back silently, two
checks are hard-coded to pass, 18 scripts patch worlds after generation, five models of capacity, seed loops in three scripts. Nothing
in the stored world records which values were pinned, which drawn, which patched, so a world file cannot say what it was asked to be.

### 1.5 Today's format, one envelope, a window on a larger world

- [[D2-177 The generator's first stage writes today's world format plus the…|D2-177]] (3 Nov; "1. yes 2. sure"; "the land should also be generating coasts, thus with oceans, and lakes"; "these should be somewhat
  configurable"): stage 1 writes today's format plus the mesh, no engine change; every number a world setting.
- [[D2-191 The generator designs within one envelope|D2-191]] (2 Nov; "build this out"; "rn the environments generated don't make a whole bunch of sense"): one envelope, temperate
  oceanic; seven landscape systems; "lakes only in fens and uplands".
- [[D2-178 The macro layer is templates and noise|D2-178]]: a coarse macro world of templates and noise; the region played is a window on it. Plates "probably deferred indefinitely"
  ([[L-39 Plate tectonics for the macro layer|L-39]]); a coarse planet (ecosystems §4c, Zach 2 Nov) kept for later.
- **Status:** only the window's cells are saved (`landgen/write.py:718-727`; inferred that the macro layer is discarded). What lies off
  the window (a river's source, a sea beyond the edge, off-map spouses) has no stored referent; generation_redesign §4.3 asks that an
  off-map place exist "only as a named node of the world".

### 1.6 Reproducible, frozen, paired, versioned

- [[D2-70 Paired draws|D2-70]] (keyed draws); [[D4-4 External change is separate from internal consequences|D4-4]] (external change the same in every arm); [[D1-1 The run record supports everything cybertron 1's instrument did|D1-1]] (fork, resume, rerun; a map through the history; exactly
  what an agent saw; a human playing); [[D1-3 The inverse of publishing|D1-3]] (a published run back to a local one); [[D1-4 proposalsrun_record.md is adopted as the spec area record|D1-4]] (frozen data tables); [[D4-100 The world record's shape is declared and versioned|D4-100]] (the world
  record's shape versioned); [[D4-124 Resume from the last finished day|D4-124]]. The 37_growth README: "Old runs replay byte-identically under their frozen settings."
  scenario_design §7: "Freeze worlds before launching."
- **Status:** a run freezes its resolved spec, data tables and (now) cells, and checkpoints its state. The world file is not frozen in
  this sense (checked: `engine/wild.py:105-119` runs `history_years` of the ecology and seeds plants, sites and legends at every
  build; `world.py:147` every forest's stocks; `world.py:293-299` water bodies, shallows, willow). On restore the water bodies are
  re-joined (`WA.link`, resume_from_last.md): derived references live in state.

### 1.7 People with a past, written into the world

- [[H-4 Worlds are almost always seeded with an existing society|H-4]], [[D4-21 Worlds are seeded as a society with a past|D4-21]] ("Worlds are seeded as a society with a past ... written into each agent's knowledge from its own position"); [[D2-139 All time is counted in days|D2-139]]
  (Zach: "EVERYTHING should be counted in days"); [[D2-153 The lifespan is a world setting that scales every part of a life|D2-153]]; [[D2-187 What each settlement knows at the start|D2-187]] and [[D2-349 Founders' seeded lines about other households follow where they live…|D2-349]] (what each household knows is by place and acquaintance).
- generation_redesign §4.3 (with Zach, 14 Nov): the present population an input, the past built backward; kin across villages;
  villages founded at different times; "births and deaths read the land and the weather"; "clearing is part of the history". Built as
  an opt-in bridge ([[DV-2 A craft a person brought by marriage from their birth house|DV-2]], [[DV-3 A seeded population may be young, with few or no elders|DV-3]]); [[Q-45 The generation redesign|Q-45]] open (the frame; 80 or 200 years; off-map spouses only from a named node).

### 1.8 Calibrated across a distribution of worlds, with null arms

- [[D2-228 Calibrate across a distribution of worlds|D2-228]] (17 Nov): "a distribution of different core test worlds covering a diverse range of potential environments not to remove
  diversity but see that our calibrations generalize in relatively expected ways ... Don't expect them to be the same." [[D2-245 The calibration suite is all twelve worlds of…|D2-245]], [[D2-252 The calibration suite measures how the worlds differ, world by world…|D2-252]].
- Null arms: [[D2-180 The generator's checks in two kinds|D2-180]], [[D2-225 The environment's order|D2-225]] (each environment system "behind a world setting, with dry runs and a null arm"), [[D2-270 Household skills|D2-270]] (each coupling
  off "only by an explicit setting in the world's spec"), feature_packages P7 ("a package off is a clean null arm"), scenario_design §6.
- dependence_ladder.md: worlds that differ only in one village's fields, everything else "identical in every world"; generation_redesign
  §4.5.4: "stable under edits".

### 1.9 Pictures from the state

CLAUDE.md (Zach, 24 Oct): a picture "may only show what the state holds, at the resolution the state has". Zach (6 Dec, [[WV-3 The c2viz map caught up to the engine|WV-3]]): "it
seems like this isn't utilising the actual underlying land data? Should that not be going into the visualiser?" So the visual needs
the land kept, at its grain, for every run it draws; a hand-made world, with no land, can only be drawn by presentation choices.

## 2. What future threads need from the world

Columns: the thread and its source; whether today's stored world supports it; what it would need.

### 2.1 Ecology over time

| Need | Source | Today | What it needs |
|---|---|---|---|
| Wild populations by area, groups, legends | [[D2-199 The wild layer is built on 37.2's own ecology branch|D2-199]], [[D2-202 The wild kinds and the people draw the same stocks on a village's land|D2-202]], [[D2-195 Legendary individuals|D2-195]]; wild_layer §3 | **Partly:** `wild.land` (areas, links, rivers) is in the world file; the starting populations are computed at `World()` from decades of history (`engine/wild.py:96-119`) | the starting state stored with the world, or the history a declared, versioned stage; one population shape (feature_packages §2.3) |
| Succession, vegetation as a slow layer | [[D2-156 A forest is three stocks|D2-156]]; [[D2-221 The land in three speeds|D2-221]]; feature_packages §2.5 ("a slow coupled layer") | a cover flip on a parcel only | slow stocks on parcels and areas; cover as state; the land's potential kept as a fixed property |
| Fish per water body, from the land | [[D2-229 One fish stock per water body|D2-229]] (Zach: "The stock should not just be for the parcel, it should be for the lake?"); [[OV-6 Seed each water body's resident fish at a world's making in the wild…|OV-6]]; [[L-116 The wild layer's fish and a water body, two ways|L-116]] | **No:** bodies written and tagged, none stocked (0 of 109, waters_general); scripts stock by hand; fens and sea not bodies | water bodies as records with physical facts, stocked by one rule, read by people and wildlife alike |
| The river's size | waters_general §0 | **No:** area drained, class, widths dropped | flow, width, class and length on each reach |

### 2.2 The lake failures, read as a requirement

The chronology: (1) 2 Nov, 53 to 261 lakes a world, every hollow filled (temperate_landscapes §1); answered by breaching hollows and a
cap, lakes only in fens and uplands ([[D2-191 The generator designs within one envelope|D2-191]]). (2) 13 Nov, "a hollow pinned for a lake is rarely filled, so lake places are meres on a
river for now" ([[L-75 The generator's lakes and heat target|L-75]]); `on: lake` falls back to any pond (`settle.py:100`, 02zzzp G4). (3) 16 Nov, Meresby by a pond ([[Q-57 Fishing, from the lake run|Q-57]] a), fixed
on a branch. (4) 17 Nov, a lake's fish by its area, in a script ([[D4-120 A lake's fish by its size|D4-120]]); then one stock per body ([[D2-229 One fish stock per water body|D2-229]]). (5) 20 Nov, a laid lake
"comes out any size" (0 to 37 km², [[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] fault 9) and upland lakes hit the cap (fault 10); answered by exempting the laid lake from the
cap (02zzzp G1). (6) 7 to 8 Dec, a sized tarn meets its area but is banked on most of its rim and "belongs in `physical.build`'s lake
stage" (fill_repair §7.2); the tarn was "tuned on its test cases" (02zzzp §2.4); "lakes are a quota, not hydrology" (02zzzp §1).

**What it says about storage (inferred):** a lake is decided nowhere and stored nowhere as itself. The fill leaves water in hollows,
a count keeps some, a tag names a body afterwards, a script sizes its fish, and the engine re-links bodies on restore. Nothing holds the
lake's level, outlet sill, depth or catchment, so no later stage (fish, ice on a large lake that "freezes last" ([[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] §6), floods,
beaver ponds, a mill dam, draining a fen) can reason about it. The requirement is a **water-body record decided in one stage of the
land and carried, with its physical facts, into the world the engine holds**, and lakes chosen by hydrology (a hollow kept where its
inflow beats its loss and its sill), not by a quota.

### 2.3 Climate and weather from the land

[[D2-220 The weather takes each place's climate from the generated land|D2-220]] and [[Q-56 How the weather should follow each place's climate from the generated…|Q-56]] (1): two levels, built first as "one derived profile (the generator writes node `temp_c`, `sea_km`, `exposure` and the
world's climate ...)". **Today:** the weather reads a node's height only ([[W-51 Testing the weather across dry, cold, coastal and mountain worlds…|W-51]]). **Needs:** each place's climate profile and the world's
climate stored as data, not as `CLIMATE` constants. The weather is a driven layer cached outside `World.s` (feature_packages §2.2), so
the world must store what makes it reproducible. [[D2-227 Some places are harsher|D2-227]]'s harsher places need high nodes the generator does not yet make ([[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] fault 6:
none above 454 m in the upland worlds).

### 2.4 The environment's stocks and their channels

[[D2-221 The land in three speeds|D2-221]] to [[D2-225 The environment's order|D2-225]]: three speeds; cells as fixed source; slow and fast stocks on parcels and areas; reaches on `down`; lateral effects
only along named channels; floods, drought, freezes, erosion and fire as thresholds; each with a null arm. **Today:** fixed properties
partly on `parcels.land` (read: base fertility only); areas and links in `wild.land`; fast stocks not built ([[L-71 The land's fast stocks|L-71]]). **Needs:** one stored
mapping between cells, parcels and areas, both ways; the channels stored as graphs over them; each fixed property at the grain it is read.

### 2.5 Land that changes

| Change | Source | Today | What it needs |
|---|---|---|---|
| Clearing piecemeal (assarting) | [[D4-60 New ground can be cleared for fields|D4-60]] (Zach: "Can they not clear land at all and make new plots?"); [[L-153 Clearing a plot at a time|L-153]]; clearing.md (a split "left for when land is generated") | whole parcels only | parcels that split or carry partial state, over cells |
| Places finer with use | generator.md §8 (deferred: "outline the split to look at") | none | cells under every parcel; wild land as large parcels |
| Works: bridges, leats, dams, wells, drainage | [[L-34 Works on the land's physical facts wait for the landscape generator|L-34]] (Zach: "bridges I think would need to be built on top of a better environmental generator"); [[L-120 Wildlife pack K7 land works and infrastructure|L-120]]; [[D2-185 Heath, moor, fen and saltmarsh are covers|D2-185]] | weirs as buildings only | heights, fords and water levels the engine reads and a work changes by primitive |
| Floods, spates, silt | [[D2-224 Events emerge from the stocks|D2-224]], [[D2-226 Floodplains in the generator, now|D2-226]]; environment_state §7 | not built | height above the river and drainage per parcel; river level as state |
| Beavers and other engineers | wild_layer §3.2 `engineers` ("what it writes to the land (water level, turf, deadwood)") | **faked:** a dam multiplies nearby grass capacity by 0.6 and fish by 1.3 (`wild/kinds.py:489`) | water level on the body, so dam, weir and flood are one physics |
| Roads built, paths from use | generator.md §6 C; [[L-5 Building on landmarks|L-5]] | roads fixed | roads as state (needs Zach's A or C, deferred) |

### 2.6 Villages growing and new settlements

- [[W-93 Demography and growth|W-93]]; [[L-104 MAJOR the descendants benchmark|L-104]] (Zach, 10 Nov: "a major thing to come back to"; his answers, as OPEN records them: fast reproduction is intended,
  and managing resources, developing and expanding to new land is the test); [[D4-115 The peoples benchmark's worlds|D4-115]] ("significantly larger than the starting area ... further, nicher areas with rare resources"); [[D4-47 Some places start unexplored|D4-47]];
  [[D4-118 The land generator takes a designed world|D4-118]] (`vacant: true`); generator.md ("room to grow into: wild land not yet in any parcel, cleared and claimed later").
- [[L-33 Growth to towns fixed nodes, faster edges, reach by place|L-33]] constrains it: "Nodes stay fixed pieces of geography (never re-drawn: claims, memories, seats and the record are built on their
  names)".
- **Today:** new land exists only where the world file put a node; the wild between is the wild layer's areas, not places one can
  claim. **Needs:** land beyond the parcels that can become parcels, fixed identities, and (if wanted) a new node made from the land
  on demand, keyed so it is always the same (generator.md §6). Not decided.

### 2.7 Forays, routes and animals placed

[[L-105 Forays as their own track|L-105]] (Zach, 10 Nov: "building proper forays can be deferred ... we will split that off into its own thing") waits on [[D2-208 The world keeps the land it runs on|D2-208]]'s land:
"the route module for forays; animals placed by habitat inside an area; signs that show where game really is" (land_kept.md Why).
**Today:** no. **Needs:** the cells loaded by the engine at a route's grain (land_kept open question 1: about 500 m tiles).

### 2.8 History and legends

- People: the tree and history from the generator (§1.7). Their hard winters "are three random years, not the world's own climate"
  (generation_redesign §3.5); [[L-182 The elders' line|L-182]]: the elders' line rarely renders because the generator dates hard winters badly.
- Wildlife: history run at `World()` on its own weather draws (`engine/wild.py:104-110`), seeding counts, sites and legends ([[D2-195 Legendary individuals|D2-195]]);
  wild_layer §3.9: "The record of that history seeds the world's lore: what the elders say happened, true or not."
- **Needs (inferred):** one timeline before day 0, shared by weather, wildlife, land use and people, made once, stored, and read by the
  seeding of memories and lore. Today there are three unconnected pasts.

### 2.9 Scales and regions

[[D2-178 The macro layer is templates and noise|D2-178]] (a window on a macro world, not stored), ecosystems §4c, [[L-39 Plate tectonics for the macro layer|L-39]], generator.md §6 (reach as the observer's; deferred), [[D4-115 The peoples benchmark's worlds|D4-115]] ("all
travel distances should be integer multiples"; worlds much larger than the homes). **Today:** one window, one envelope, nodes and
roads. **Needs, at least:** stored referents for what lies beyond the window, and room for a coarser layer above and a finer one below
without changing node identities. A full multi-scale world is not asked for (cf. [[L-109 The full-history map is not a backlog|L-109]]'s restraint: "so I don't accidentally scope
creep into trying to build the entirety of human history").

### 2.10 Branching, resume, publishing, visuals, human play

- Interventions are "typed ops on primitives" ([[D1-4 proposalsrun_record.md is adopted as the spec area record|D1-4]]): a land change an intervention might make must be a primitive on stored state; a
  driven layer cannot be intervened on (feature_packages §2.2).
- Resume: land hash in `run.json`, a differing land refused (land_kept §4, proposed); derived links rebuilt on restore. **Needs:** a
  checkpoint holding everything, with nothing to re-derive.
- Publishing and the map: land files now exported ([[WV-3 The c2viz map caught up to the engine|WV-3]]); "a layout is computed once per run and stored with it" (record/views.md).
- Human play: the same context and verbs ([[D1-1 The run record supports everything cybertron 1's instrument did|D1-1]]). **Inferred:** nothing new from the world.

### 2.11 Calibration worlds and experiments

[[D2-245 The calibration suite is all twelve worlds of…|D2-245]]'s twelve worlds, [[D2-242 Subsistence test worlds|D2-242]] and [[D2-347 A water-only village should be able to last the year|D2-347]], dependence ladders, [[W-111 Priority thread a|W-111]]'s pinned engine. **Needs:** worlds as artefacts (same bytes, a
hash), editable by one statement with everything else held, every switched-off system a clean null arm (P7, [[D2-270 Household skills|D2-270]]), and a record of
what was stated, drawn, repaired and patched (fill_repair §8: "Nothing is dropped silently").

### 2.12 Social structure apart from the world

[[L-106 MAJOR what the engine remembers and settles for agents, and…|L-106]] (MAJOR; Zach 12 Nov: "separating social structure form the world"). feature_packages §2 sorts state into space, layers, bodies,
populations, records and minds. **Inferred:** storage could keep the physical world apart from social records and minds, so the land and
its history are generated, kept and published on their own, and societies swapped on the same land (dependence ladder; [[Q-42 The peoples benchmark's design before any run|Q-42]] b).

## 3. Tensions between intents

**T1. "No engine change" against a world the engine reads.** [[D2-177 The generator's first stage writes today's world format plus the…|D2-177]] kept stage 1 cheap; [[D2-208 The world keeps the land it runs on|D2-208]], [[D2-220 The weather takes each place's climate from the generated land|D2-220]] to [[D2-222 The environment's places|D2-222]] and [[Q-56 How the weather should follow each place's climate from the generated…|Q-56]] (2) all want
the engine to read the land. Hence 02zzo §2's gap: rain, depth, drainage, exposure, river size and springs computed and dropped.
Reading [[D2-177 The generator's first stage writes today's world format plus the…|D2-177]] as scoped to stage 1 (its own wording) leaves only [[D4-100 The world record's shape is declared and versioned|D4-100]]'s versioning and old runs' replay to protect.

**T2. Land as the source against design from the node.** Both are Zach's ([[D2-174 A world under the graph|D2-174]], [[D2-208 The world keeps the land it runs on|D2-208]], 9 Nov; 8 Nov's "first and foremost for the
nodes"). They meet only through a stored mapping between cells, parcels and areas; [[D2-222 The environment's places|D2-222]] says who holds what, not how they map, and
[[Q-50 One grid or several|Q-50]] left "the how" open.

**T3. Generated against hand-written.** Hand-crafting must stay possible ([[D4-22 The landscape is generated physical-first|D4-22]], 37 README, fill_repair §9), but a hand-made world has
no land: the wild layer holds nothing (`engine/wild.py:90-92`: "nothing lives yet"), c2viz invents a plan, and land_kept's open
question 3 is open. Every land-based feature then needs a second path or excludes such worlds.

**T4. One-way pipeline, fill and repair, or one history.** [[D2-173 The generator fills in around what a world file gives|D2-173]], generation_redesign (the past built backward; clearing and village
ages as history's result) and fill_repair (a stated present met by siting, use within bounds and local land repair, with clearing from
history "plugged in, built elsewhere") agree in aim, not in order. Zach's 14 Nov rule (the land never fitted to the people) and 7 Dec
ask (fill in around what is wanted) meet in [[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]]'s distinction, undecided.

**T5. The generator decides the start, against the engine generating at load.** [[D2-173 The generator fills in around what a world file gives|D2-173]] wants a complete, frozen world file; `World()`
derives forests, grass, water bodies, shallows, willow, wild history, sites, legends and methods, so the same file starts differently
under new code.

**T6. Driven against coupled.** [[D4-4 External change is separate from internal consequences|D4-4]] and [[D2-70 Paired draws|D2-70]] want external change the same in every arm; land that changes (floods from stocks,
runoff after clearing, dams) is coupled by nature. The weather stays driven unless Zach answers feature_packages question 7 otherwise;
the stored world must say which layer is which (§2.2's rule there).

**T7. One envelope against a distribution of worlds.** [[D2-191 The generator designs within one envelope|D2-191]]'s temperate envelope against [[D2-228 Calibrate across a distribution of worlds|D2-228]] and [[D2-245 The calibration suite is all twelve worlds of…|D2-245]]'s high mountains, cold
north and lake country, where [[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] found the envelope's rules break (faults 5, 6, 11). Climate and ecosystems stored as data keep both
open.

**T8. Real magnitudes against the compressed year.** [[D2-259 The food values are anchored on real values|D2-259]], [[D2-273 Three clocks, each system on one|D2-273]], [[L-162 Scale mismatches to check together|L-162]], [[W-96 Space unified everywhere|W-96]] (Zach, 23 Nov: "unifying all space everywhere ... This
is def needed"). **Inferred:** store the land in real units and derive engine stocks through one declared conversion, so a change of
clock or unit of size does not mean regenerating land.

**T9. Fixed nodes against land that can be re-cut.** [[L-33 Growth to towns fixed nodes, faster edges, reach by place|L-33]] fixes node identities; generator.md §6 and §8 and [[L-153 Clearing a plot at a time|L-153]] want parcels to split
and places to appear. Compatible if identities never change while extents are state over the cells; not designed.

**T10. Experiments need stable worlds; the generator and engine keep changing.** land_kept rejects regenerating from the seed ("It breaks
whenever the generator changes, which it does often"). A world used in an experiment must be stored whole, hashed, and edited only by a
statement whose effects are reported.

## 4. Requirements a redesign must meet (ranked)

1. **The world is a complete, hashed artefact.** Everything the run starts from (land at its grain, places, water bodies, populations
   and their history, people and their past, the climate profile) is in the stored world; the engine loads and never derives a
   starting state ([[D2-173 The generator fills in around what a world file gives|D2-173]], [[D2-208 The world keeps the land it runs on|D2-208]], [[D1-1 The run record supports everything cybertron 1's instrument did|D1-1]], scenario_design §7).
2. **The land is kept and read at the grain each system needs,** with one stored mapping between cells, parcels and areas, both ways
   ([[D2-174 A world under the graph|D2-174]], [[D2-208 The world keeps the land it runs on|D2-208]], [[D2-222 The environment's places|D2-222]]; [[Q-50 One grid or several|Q-50]]'s open how).
3. **Water bodies are first-class records** (lakes, reaches, fens, the sea), decided in one land stage with their physical facts (area,
   level, depth, sill, catchment, flow, kind), stocked by one rule, read by people and wildlife alike ([[D2-229 One fish stock per water body|D2-229]], [[OV-6 Seed each water body's resident fish at a world's making in the wild…|OV-6]], [[L-75 The generator's lakes and heat target|L-75]], [[L-116 The wild layer's fish and a water body, two ways|L-116]],
   waters_general §0 and §2, [[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] faults 9 and 10).
4. **Nothing the generator computes is lost on the way into the world** that a decided rule reads or will read (rain, temperature,
   exposure, depth, drainage, height above the river, river size, springs; 02zzo §2).
5. **Physical state on the land can change through primitives** (cover, vegetation, water level, clearing part of a parcel, works,
   floods), with driven and coupled layers declared ([[D4-34 Rebuild the M1 engine on the designed general core|D4-34]], [[D2-221 The land in three speeds|D2-221]], [[D2-224 Events emerge from the stocks|D2-224]], feature_packages §2.2).
6. **What was stated, pinned, drawn, repaired and patched is recorded with the world,** so every check reads the world the engine runs
   and nothing is dropped silently ([[D2-173 The generator fills in around what a world file gives|D2-173]], [[D2-180 The generator's checks in two kinds|D2-180]], fill_repair §8, 02zzzp, [[DV-4 A failed check is evidence|DV-4]]).
7. **One history before day 0,** shared by weather, wildlife, land use and people, stored, and readable by seeded memory and lore
   ([[D4-21 Worlds are seeded as a society with a past|D4-21]], generation_redesign §4.3, wild_layer §3.9, [[L-182 The elders' line|L-182]]).
8. **Worlds edit locally:** a change to one statement moves only what depends on it, with the moves reported, so controlled arms
   differ in one factor ([[D2-70 Paired draws|D2-70]], [[D2-173 The generator fills in around what a world file gives|D2-173]], generation_redesign §4.5, dependence_ladder).
9. **Versioned schema with fragments by system,** so each pack (and later package) owns its fields and a pack off is a clean null arm
   ([[D4-100 The world record's shape is declared and versioned|D4-100]], [[D2-244 The engine's reworking into feature packages|D2-244]], P7, [[D2-270 Household skills|D2-270]]).
10. **Room to grow:** land beyond the parcels that can become places, with stable identities for nodes and named parcels ([[L-33 Growth to towns fixed nodes, faster edges, reach by place|L-33]], [[L-104 MAJOR the descendants benchmark|L-104]],
    [[D4-47 Some places start unexplored|D4-47]], [[D4-118 The land generator takes a designed world|D4-118]], generator.md §6).
11. **Physical quantities in real units, one declared conversion to engine stocks** ([[D2-259 The food values are anchored on real values|D2-259]], [[D2-273 Three clocks, each system on one|D2-273]], [[W-96 Space unified everywhere|W-96]], [[L-162 Scale mismatches to check together|L-162]]).
12. **Hand-made worlds remain first-class,** either by getting a land or by a declared fallback each land-based feature honours ([[D4-22 The landscape is generated physical-first|D4-22]],
    37 README, land_kept Q3).
13. **The physical world stored apart from social records and minds,** so a society can be swapped on the same land ([[L-106 MAJOR what the engine remembers and settles for agents, and…|L-106]],
    feature_packages §2).
14. **Climate and ecosystems as data per world, not constants,** so the envelope can widen without a format change ([[D2-191 The generator designs within one envelope|D2-191]], [[D2-220 The weather takes each place's climate from the generated land|D2-220]],
    [[D2-228 Calibrate across a distribution of worlds|D2-228]], ecosystems §4c).

## 5. Tensions Zach must decide

1. **What the world file is:** the complete starting state the engine only loads, or a recipe the engine completes at load with its
   code version recorded (T5, T10).
2. **Whether [[D2-177 The generator's first stage writes today's world format plus the…|D2-177]]'s "no engine change" still binds** after stage 1, or the format may change under a schema version with an
   upgrade path (T1).
3. **The cells' role:** the base space with parcels and areas as stored groupings (feature_packages §2.6 a), or a grid per layer with
   declared maps (b) (T2; [[W-25 Keeping each world's full 150 m land with it|W-25]]'s tile size).
4. **Whether hand-made worlds get a land** (land_kept open question 3) or land-based features are off for them (T3).
5. **The order of generation:** fill and repair to a stated present ([[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]] to [[QV-10 Whether every person is meant to set wicker traps at known once a…|QV-10]]), one history that produces the present ([[Q-45 The generation redesign|Q-45]]), or
   the history as a lever inside the fill (T4).
6. **Which layers are coupled:** the weather driven (feature_packages question 7); water, soil and cover coupled (T6).
7. **Fixed nodes with re-cuttable parcels over the cells, and new settlements in a run** ([[L-33 Growth to towns fixed nodes, faster edges, reach by place|L-33]], generator.md §6 and §8, [[L-153 Clearing a plot at a time|L-153]]; T9).

## 6. Open questions

1. Should the wild layer's pre-run history (with legends, sites, plants) move into generation and be stored, as the largest part of
   the starting state the engine now derives (`engine/wild.py:96-126`)?
2. Is a lake to be chosen by hydrology (inflow, loss, sill) in the land stage with the quota removed, and are the sea and fens to be
   water bodies (§2.2)?
3. Which grain does each system read (routes about 500 m, land_kept; wild areas 300 m to 8 km, wild_layer §3.1; cells; parcels), and
   is one declared grain per system enough?
4. Should a world store what it was asked to be (the statement) beside what it is, so a pinned fact, a drawn one and a patch can be
   told apart?
5. Should past runs' land be regenerated (land_kept open question 2), and can calibration land be made without people and societies
   laid on it afterwards ([[D2-245 The calibration suite is all twelve worlds of…|D2-245]]: "no people except where a check needs them"), which requirement 13 would allow?

*Sources: the files and ids cited inline; code checked: engine/world.py, engine/wild.py, engine/run.py, landgen/write.py, wild/kinds.py.*
