---
id: docs/review/37_growth/02zzzq_pipeline/research/04_intent_and_futures_fable.md
kind: note
updated: "2026-12-08"
---
# 04: what the world must support: Zach's intent, past and future (Fable)

*note · `docs/review/37_growth/02zzzq_pipeline/research/04_intent_and_futures_fable.md`*


For [[WV-6 The generator redesign|WV-6]] (the generator redesign: what a world is and how it is stored). Research note 4 of 5, read-only. 8 Dec 2026.
Sources are the decided spec, DECISIONS.md, the proposals named in the brief, OPEN.md, WORK.md (through `docs/cybertron2/items/`),
`docs/scenario_design.md` and `docs/review/37_growth/`. Zach's words are quoted exactly as the records hold them. What I conclude
and no record states is marked **inferred**. Not read in full: the long bodies of wild_layer.md, wild_systems.md,
river_and_water.md and generator_stage1.md (their status, summaries and Zach's quoted lines were read).

## 0. The short answer

1. **The stored world is a sketch, and Zach has already ruled that it should not be.** [[D2-208 The world keeps the land it runs on|D2-208]] (10 Nov): "The world file from the
   engine just definitely had to actually keep the world it is running on ... let's actually store and build upon the world we are
   running in. Even just for reproducibility purposes WTF would we throw it away?" As built, a run copies the cells beside it
   (`engine/run.py:863-883`, "first step") and the engine never loads them. Everything that needs land at its grain waits on this
   (forays [[L-105 Forays as their own track|L-105]], climate from land [[Q-56 How the weather should follow each place's climate from the generated…|Q-56]], the environment's phase 0 [[D2-225 The environment's order|D2-225]], works on the land [[L-34 Works on the land's physical facts wait for the landscape generator|L-34]], settling new land [[L-104 MAJOR the descendants benchmark|L-104]]).
2. **Most of what a run needs is not in the generated world at all.** Fish, livelihoods, crafts, gear, stores, the wild layer's
   populations and history are added by 18 scripts or at `World()` build (survey §0, §4). The world Zach designs, the world the
   generator writes and the world the engine runs are three different things. His original rule was one: "the output is a complete
   world file, frozen with the run" ([[D2-173 The generator fills in around what a world file gives|D2-173]]).
3. **Two decided rules pull in different directions on where change lives.** [[D2-208 The world keeps the land it runs on|D2-208]] says "the run's changes to the land are kept
   on top" of the cells. [[D2-222 The environment's places|D2-222]] (17 Nov) says "the 150 m cells are the fixed land's source only and are not stepped", with parcels
   and areas holding the stocks. Zach answered the grid question ([[Q-50 One grid or several|Q-50]], closed 20 Nov: "1, 2, 3yes") but the record does not say
   which of its two options he chose. A storage redesign has to settle this first.
4. **The future threads all ask for the same four things** the stored world lacks: (a) one spatial ground truth every layer maps
   to; (b) first-class natural objects (a water body, a reach, a wood, an area) that carry state over time, not tags on parcels;
   (c) land beyond what is settled, addressable, so people can go there and found places; (d) the world's own past (climate
   years, ecology, people) drawn from the same keys as its future.
5. **The lake failures are a storage failure as much as a generation one** (inferred; §4). A lake is not an object at any stage
   until a tag is written at the end; it is a by-product of hollows, sized "by luck" (02zzt fault 9), and its fish are added by
   hand.

## 1. Intent behind what was designed and specced

### 1.1 What a world is for

| Intent | Source | Zach's words |
|---|---|---|
| A world exists to produce leverage and dependence between capable agents; physics matters only where it ends in leverage | `docs/scenario_design.md` §1, §4; generator.md §7 ("only what bottoms out in leverage") | scenario_design: "Design from a dependency graph"; "Food binds without dominating"; "Verify every access gate in a dry run, per action" |
| The land is the general medium through which systems interact, in service of the society at the node | node_ecology.md Summary (8 Nov) | "maybe we should have designed everything first and foremost for the nodes. The land itself was supposed to be a general way to make systems interact from outside ... but you seemed to focus everything on that without considering how it actually fits into the society." |
| A complex, partially observable environment that people learn to read | living_populations.md History (8 Nov); [[H-7 Perception matters most|H-7]]; wild_systems.md | "a complex, partially observable environment"; "These mechanics etc. are more important than realistic population dynamics." |
| General systems, not per-world fixes | wild_layer.md (9 Nov); [[WV-5 An audit for over-fitting|WV-5]] (8 Dec); [[DV-4 A failed check is evidence|DV-4]] | "You were supposed to design general systems."; "a holistic dig into the new worlds generated and mechanisms fixed to find over optimisation to fix specific things rather than broadly improved design"; "if a check fails don't immediately patch, but take it as evidence to explore why." |
| Worlds are places for growth: surplus, people, room to expand | `docs/review/37_growth/README.md`; [[D2-161 Seed nodes below what they sustain|D2-161]]; clearing.md | "Can they not clear land at all and make new plots? Why does it matter if there is rich land if not plots?" (24 Oct) |
| A society with a past | [[H-4 Worlds are almost always seeded with an existing society|H-4]], [[D4-21 Worlds are seeded as a society with a past|D4-21]]; spec/seeding/populations.md | [[D4-21 Worlds are seeded as a society with a past|D4-21]]: "a full family tree of the whole population (living and dead, back to the founders ...), relationships, debts, holdings, standing, institutions and a short history" |

### 1.2 What a world must hold, and at what resolution

- **Place is the foundation.** [[D4-35 Everything happens in a place|D4-35]]: "Things happening in other nodes shouldn't even be able to accidentally see them. Every
  single event should occur in a place." Every entity has a place; agent-facing code sees only `Here` and `Mind`
  (spec/core/architecture.md; place.md).
- **The node is a day's reach.** [[D4-2 A node is a village, a valley or a camp|D4-2]], [[D4-11 Node scale if you could go there and be back before nightfall, it is…|D4-11]]: "if you could go there and be back before nightfall, it is the same node"; a larger
  settlement is a cluster of nodes. Nodes are "fixed pieces of geography (never re-drawn: claims, memories, seats and the record
  are built on their names)" ([[L-33 Growth to towns fixed nodes, faster edges, reach by place|L-33]]). Zach raised the alternative ("the node being a property of the observer, not the world?",
  generator.md §6) and deferred it: "keep this in mind and have it flagged without building this part yet" ([[L-33 Growth to towns fixed nodes, faster edges, reach by place|L-33]]); distance inside
  a node "Not for now" ([[L-35 Distance inside a node|L-35]]). generator.md §6 answers that the generator should "output the general form now" (places covering
  all the land, links with travel times everywhere) with today's nodes derived. **Not built**: the world file holds only the
  derived nodes, parcels and roads.
- **A world under the graph** ([[D2-174 A world under the graph|D2-174]]): a mesh of cells "kept as the ground truth, and nodes, parcels and roads are derived from
  it". generator.md lists what the map is for: rivers that run somewhere, fords, passes, soil where silt settles, floods by
  height, groundwater and wells, line of sight, "room to grow into: wild land not yet in any parcel, cleared and claimed later",
  and the map the visualiser draws.
- **Inside a node: a graph, no coordinates.** [[D2-114 A node's parcels form a graph of neighbours, shaped by the…|D2-114]]: parcels are "a graph of neighbours shaped by the land", each with a side and
  a height, "no coordinates and no movement decisions inside a node" (parcel_graph.md). A position inside a parcel is a
  presentation choice (CLAUDE.md, Zach 24 Oct, on visuals).
- **The land in three speeds, on the places that hold them** ([[D2-221 The land in three speeds|D2-221]] to [[D2-224 Events emerge from the stocks|D2-224]]; spec/environment/land.md): fixed (elevation,
  texture, flow direction, river class ...), slow (fertility, wetness offset, vegetation, silt; the year clock), fast (soil water,
  snow, river level, ice; the day clock). "Spread only through defined spread functions" (Zach: "3. yes. They should spread
  through defined spread functions"). Events "emerge from the stocks".
- **Two clocks** ([[D2-214 Two clocks|D2-214]]): "one working on day schedules and one on seasonal / yearly scales by how many days are in a year".
  Every rate names its clock ([[D4-103 The engine overhaul goes ahead, in phases|D4-103]]).
- **Natural stocks belong to the natural object, not the parcel.** [[D2-229 One fish stock per water body|D2-229]]: "The stock should not just be for the parcel, it
  should be for the lake?" [[D4-104 Renewal and packs; each stock its own rule|D4-104]]: "each environment / ecosystem should be able to decide its own regeneration / growth /
  population mechanisms and how this relates to being fished".
- **Populations live on the land** (living_populations.md, 8 Nov): they "live on the land, their populations evolve and interact,
  maybe they sometimes move, eg if a tree is felled then the wolves might attack villages, ... fish populations killed in one
  place could impact elsewhere". wild_layer.md: "Everything builds from the generated land and climate".
- **The weather comes from the land** ([[D2-220 The weather takes each place's climate from the generated land|D2-220]]): "weather should DEFINITELY NOT be independent from the generator".
- **The river's size is a property the world carries** (waters_general.md, 24 Nov): "why is every river the same?" The generator
  computes drained area and three river classes; the writer keeps one word, "river" or "brook".
- **One unit of space everywhere** ([[W-96 Space unified everywhere|W-96]], 23 Nov): "another follow up thread is unifying all space everywhere which we considered
  in the past but I think didn't fully implement. This is def needed."
- **The record's shape is declared and versioned** ([[D4-100 The world record's shape is declared and versioned|D4-100]]; spec/core/world_schema.md), and the journal holds "the resolved spec
  (after `base:` merges and generation) and the seed", frozen data tables and a checkpoint of all of `World.s` at every step
  ([[D1-4 proposalsrun_record.md is adopted as the spec area record|D1-4]]; spec/record/journal.md).

### 1.3 What may be generated, and what hand-written

- **Physical-first, every layer overridable by hand** ([[D4-22 The landscape is generated physical-first|D4-22]], "I like this").
- **The world file is the input with gaps** ([[D2-173 The generator fills in around what a world file gives|D2-173]]): "whatever it gives is pinned ... the rest is generated layer by layer
  around the pins, with draws keyed per element so a change touches only what depends on it, and targets ... are met by adjusting
  what is unpinned, not by searching seeds; a pin wins where the physics allows, and a pin the physics cannot meet is refused
  with the reason". Descriptions "written by model and frozen".
- **Designed worlds are pinned and filled around** ([[D4-118 The land generator takes a designed world|D4-118]], 13 Nov): "yes, use generator with places pinned. It should support
  this if not then I will want to improve it"; "You should be deciding the actual worlds to generate".
- **Hand-crafting must stay possible** (37_growth README): "anything generated or emergent can be fixed explicitly in a spec".
- **Fill and repair, not build and reject** ([[WV-4 The land generator redesigned, scoped|WV-4]], 7 Dec): "we define what we want now, and it fills in around it to create a
  world that makes sense. I think it should still be a land generator to some extent, but ones that fills and repair rather than
  just building and rejecting?"
- **The land is not fitted to a number** (generation_redesign.md §4.4, 14 Nov): "it shouldn't just automatically change the
  landscape to fit the carrying capacity ... done badly this could just overoptimise specific features ... like giving really big
  fields, rather than being able to holistically create places that can richly support people in different ways."
- **Richness is one upstream measure** (14 Nov): "a metaparameter for the generation, tunable for the whole world or specific
  places, that feeds into a bunch of things ... Otherwise ... I can only tweak population size."
- **The present population is an input; the past is built backward** (generation_redesign.md §4.3; merged opt-in 8 Dec, "You can
  merge"); "Young worlds: less elders in seeding, should be possible" ([[DV-3 A seeded population may be young, with few or no elders|DV-3]]).
- **One envelope for now** ([[D2-191 The generator designs within one envelope|D2-191]]; ecosystems.md): "design within certain environmental types"; "build this out". The wide
  design (climate zones, a planet) is kept for later; plates "probably deferred indefinitely" ([[L-39 Plate tectonics for the macro layer|L-39]]).
- **Generator settings are world settings** ([[D2-177 The generator's first stage writes today's world format plus the…|D2-177]]): "these should be somewhat configurable"; seas, coasts and lakes generated.
- **No engine change in stage 1** ([[D2-177 The generator's first stage writes today's world format plus the…|D2-177]]): "The generator's first stage writes today's world format plus the mesh, with no
  engine change". This was a stage-1 scope rule (3 Nov), not a standing principle; [[D2-208 The world keeps the land it runs on|D2-208]] a week later already asks the engine
  to load the land (inferred from the dates and wording).
- **Checks in two kinds** ([[D2-180 The generator's checks in two kinds|D2-180]]): physics refuses; design checks warn "unless the world file requires them ... so a null arm
  can break them on purpose". Dependence "should be a warning not a blocker" ([[D2-190 Dependence is warned of, never refused|D2-190]]).
- **Calibrate across a distribution of worlds** ([[D2-228 Calibrate across a distribution of worlds|D2-228]]): "not to remove diversity but see that our calibrations generalize in
  relatively expected ways ... Don't expect them to be the same".
- **Paired draws** ([[D2-70 Paired draws|D2-70]], [[D4-4 External change is separate from internal consequences|D4-4]]): every draw keyed by kind, place and day, "independent of what agents do", so arms with one seed
  differ only where their states differ. A driven layer "cannot be changed by any act or by a fork's intervention"
  (feature_packages.md §2.2).
- **Feature units** ([[D2-244 The engine's reworking into feature packages|D2-244]]): "This is still postponed but I think we should flag it so other developments until then keep it in
  mind". feature_packages.md §9 puts "the grid choice (§2.6)", "populations in one form" and "layers first-class" in phase 5, as
  separate decisions; §2.6 says the kind registry's `place` field carries either grid choice.

### 1.4 What today's stored world actually is (for comparison)

Checked on `cybertron2/specs/water/runs.yaml`: a YAML of run settings, `generated` (by, seed, configuration), `nodes` (name, text,
parcels, xy, elevation, rain_mm), parcels (cover, size, side, height, adj, terrain, soil, ecosystem, and a `land:` block of fixed
fields), `roads`, `buildings`, `herds`, `wild: {land}` (the areas summary), `agents`, `tree`, `history`. Beside it, uncommitted:
`.cells.npz` and `.report.json`. Not in it: water bodies' stocks (scripts), livelihood rows (`livelihoods.fill`, one caller),
the wild populations and their history (`WL.seed` at `World()` build), shallows and ice (World build), the weather's past. A
hand-built world has no cells and no `wild.land`.

## 2. What future threads need from the world

"Supported today" is read from the survey, the schema spec and the checks in §1.4.

### 2.1 Ecology over time

| Need | Source | Today | It would need |
|---|---|---|---|
| Fish per water body, renewed, counted once, the same stock the food web sees | [[D2-229 One fish stock per water body|D2-229]]; [[L-116 The wild layer's fish and a water body, two ways|L-116]] (two-way link, deferred); [[OV-6 Seed each water body's resident fish at a world's making in the wild…|OV-6]]; [[W-108 The waters calibrated across many generated environments|W-108]]; waters_general.md | Bodies tagged by the generator; stock added by four scripts on three clocks; "0 of 109 water bodies" stocked as generated; the wild layer's fish in the same water "200 to 500 times the people's stock, linked one way" | A water body as a stored object (id, kind, area, depth or class, reach order, cells, parcels, areas) with its stock seeded at the world's making from the same ecology |
| River size, flow and reaches carried into the world | waters_general.md item 0 ("why is every river the same?"); [[D2-215 The weir's runs the river's level, then re-measure|D2-215]], [[D2-218 Set traps in high water|D2-218]] (flow level); [[L-114 The river high or in spate as a sign|L-114]] | Class kept as a word; the night's flow "not kept in state" ([[L-114 The river high or in spate as a sign|L-114]]) | Reaches with drained area, class, gradient, downstream link; a level stock on the fast clock |
| Runs on conditions, not set nights; windows in the world's own year | [[D2-231 The runs world's runs on set nights|D2-231]] to be retired; waters_general.md | "Windows are absolute days of an 8-day season, wrong for worlds of 6 or 10"; the generator's rain "never read" | The calendar and climate as stored world facts that every rule reads; nothing keyed to one world's year length |
| Populations by area with movement, a food web, groups near people, sites (heronries, lodges) | wild_layer.md ([[D2-199 The wild layer is built on 37.2's own ecology branch|D2-199]], merged 16 Nov); living_populations.md | `wild.land` written by the generator; populations and history made at World build, kept in `World.s["wild"]` (schema 5) | The seeded populations and their history as part of the made world (inspectable, pinnable, checked), not a side effect of loading (inferred) |
| Succession: wood to scrub and back, cover as a slow layer | feature_packages.md §2.5 ("Succession ... is a slow coupled layer"); [[D2-221 The land in three speeds|D2-221]] (vegetation slow); forests.md ([[D2-156 A forest is three stocks|D2-156]]: three stocks per forest parcel); [[D2-191 The generator designs within one envelope|D2-191]] (cleared by how long settled) | Forest stocks on parcels; `parcels.was`, `clearing`; no succession; wild cover outside parcels is fixed in `wild.land` | Cover and vegetation as slow state on every piece of land, parcel or area, with one mapping to cells |
| Ecology's past: "woods cleared by settlement", "wolves gone a generation ago", "the beaver trapped out" | wild_layer.md M17 | The wild layer draws a history at build; the people's history is separate; hard winters are "three random years" in the forward tree (generation_redesign §3.5) and dated in the wrong year unit ([[L-182 The elders' line|L-182]]) | One past: the climate's years, the ecology's and the people's drawn from the same keyed scheduler ([[D4-109 The weather scheduler|D4-109]] "can draw the past from the same seed") |
| Legendary individuals, rare and named | [[D2-195 Legendary individuals|D2-195]] | Drawn on demand in the wild layer | Nothing from storage beyond populations that individuals are drawn from and returned to (feature_packages §2.3) |

### 2.2 Climate and weather from the land

Source: [[D2-220 The weather takes each place's climate from the generated land|D2-220]], climate_from_land.md, [[Q-56 How the weather should follow each place's climate from the generated…|Q-56]] (open), [[W-51 Testing the weather across dry, cold, coastal and mountain worlds…|W-51]], [[D2-227 Some places are harsher|D2-227]]. Today the weather "reads only a node's height"; the calibration
suite got the engine's weather in range 142 of 216 and orderings 3 of 13 against the generator's 15 of 16 ([[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] notes). [[Q-56 How the weather should follow each place's climate from the generated…|Q-56]]
proposes the generator write node `temp_c`, `sea_km`, `exposure` and "the world's climate". It needs: a region climate record
(type mix, seasons, rain, wind) and each place's response, both stored with the world and derived from cells; the order in which
the engine starts reading the other unread land fields (`held_mm`, `drain_rate`, `depth`, texture, `ground`) is the same question.
The stored parcel `land:` block already carries most fixed fields; nodes carry only elevation and `rain_mm`.

### 2.3 Land that changes

| Need | Source | Today | It would need |
|---|---|---|---|
| Clearing, a plot at a time | [[D4-60 New ground can be cleared for fields|D4-60]]; [[L-153 Clearing a plot at a time|L-153]]; clearing.md alternative "a split: parcels are whole in the graph; left for when land is generated" | Whole parcel or nothing | Parcels that can split, or sub-parcel shares tied to cells |
| Works on physical facts: bridge, leat, dam, causeway, well | [[L-34 Works on the land's physical facts wait for the landscape generator|L-34]]: "bridges I think would need to be built on top of a better environmental generator"; [[L-5 Building on landmarks|L-5]] | The generator records rivers, heights, fords in cells; the engine cannot read them | The engine reading height, flow and banks at a site; the work stored as a change to that site |
| Floods, drought, ice, fire, silt from the land's stocks | [[W-49 Environment systems|W-49]]; [[D2-221 The land in three speeds|D2-221]] to [[D2-226 Floodplains in the generator, now|D2-226]]; [[L-150 Environmental effects on fishing refined after the rest works|L-150]], [[L-161 Ice and the freeze|L-161]] | Floodplains generated ([[D2-226 Floodplains in the generator, now|D2-226]]); no stocks stepped | Fast and slow stocks on parcels and areas; "height above the river" per place; reaches strung on `down` |
| Beavers, dams, drains raising or lowering wetness | environment_systems.md §2 ("dams, weirs, beavers and silted channels raise it"); wild_layer M12 | A beaver dam floods the meadow in the wild layer (wave 5) | The wetness offset as slow state on the place, written by people and kinds alike |
| Roads made by use; tracks, carts | generator.md §6 option C ("roads emerge from use"); [[L-53 Transport and traders, built out|L-53]]; [[L-120 Wildlife pack K7 land works and infrastructure|L-120]] | Roads fixed at generation, `track` field exists | Links between all neighbouring places with a wear state (only if option C is taken; deferred) |
| Hedges, fences and walls on borders | [[L-24 Fences on the borders between parcels|L-24]], [[L-120 Wildlife pack K7 land works and infrastructure|L-120]] | Fences round a parcel | Edges between parcels as stored things with properties |
| Changes journaled on top of the land | [[D2-208 The world keeps the land it runs on|D2-208]] item 3 (land_kept.md) | Changes are in parcel records only | See tension T2 |

### 2.4 Villages growing and new settlements

- **Growth to towns** ([[L-33 Growth to towns fixed nodes, faster edges, reach by place|L-33]]): nodes stay fixed; "a village becomes a city by filling its node ... and building over its
  neighbours, while roads and transport shorten edges below a day". Needs co-presence "by place and graph steps rather than the
  node". Today's world stores presence by node. A redesign should not make the node boundary harder to move later (inferred).
- **Expanding to new land** is the test in the descendants benchmark ([[L-104 MAJOR the descendants benchmark|L-104]], "a major thing to come back to"; Zach: managing
  resources, "developing and expanding to new land is the test") and the peoples worlds ([[D4-115 The peoples benchmark's worlds|D4-115]]: "significantly larger than the
  starting area ... further, nicher areas with rare resources"). Today: `vacant: true` places pre-laid by the designer ([[D4-118 The land generator takes a designed world|D4-118]])
  and unexplored nodes ([[D4-47 Some places start unexplored|D4-47]]). No place can come into being in a run. generator.md §6: "when someone sets off across country in
  a new direction, the place they reach is derived from the mesh on demand, keyed so it is always the same place ... Nothing is
  invented and nothing re-drawn". That needs the cells loaded and a deterministic cells-to-place function in the engine, or all
  land pre-cut into places at generation.
- **Demography and growth** ([[W-93 Demography and growth|W-93]], benched): household formation, where population levels off; [[D2-161 Seed nodes below what they sustain|D2-161]] seeds nodes at 60 to 70% of
  the scarcest flow "so growth (children) presses later". Needs capacity measured by one model ([[D4-102 Carrying capacity is measured, by level, from the engine's own rules|D4-102]]) on the stored world,
  including wild food and water, and room recorded as such.
- **Forays** ([[L-105 Forays as their own track|L-105]], [[W-12 Forays trips out into the land and back, with what is found and told|W-12]]): a route over the land, animals placed by habitat, "caching a kill at a place in the far land and
  fetching it later". Waits on [[D2-208 The world keeps the land it runs on|D2-208]]. Needs the land at about 500 m tiles and addressable spots in wild land.

### 2.5 History, legends, people with a past

[[D4-21 Worlds are seeded as a society with a past|D4-21]] and 37.6 ask for offices with history and "a short chronicle". generation_redesign.md asks (open, [[Q-45 The generation redesign|Q-45]]): history span "about
80 years ... or about 200 (old villages, extinct lines, daughter villages)"; kin between villages; off-map spouses "only from a
named off-map node". The backward build is merged opt-in. From storage it needs: the world holding its past as data (the `tree`
and `history` keys exist), the past's hard years being the climate's own, and places that existed and no longer do (an abandoned
village, an off-map node) being representable. Zach's guard: "so I don't accidentally scope creep into trying to build the
entirety of human history" ([[L-109 The full-history map is not a backlog|L-109]]).

### 2.6 Scales and regions

[[D2-178 The macro layer is templates and noise|D2-178]]: the region "is a window" on a coarse macro world; [[D2-181 (Roads and region amended by D2-182.)|D2-181]]/182: about 50 km, 4 settlements, cells 150 m, "worlds can be much
larger". fill-and-repair found a coast "is the region's change", not a local repair (§7.2), and feeds a river "more water from
beyond the window". Trade ([[W-89 Trade between villages markets, carriage, what flows where|W-89]]), water travel ([[L-38 Travel by water|L-38]]: "later water travel could be a thing"; the generator "records navigability
... from stage 1") and the coast ([[W-88 The coast and the sea|W-88]]) are benched. Needs: the window's boundary conditions stored (what flows in, what lies
off-map, named), and resolution as a setting, so a larger world or a second region is the same format (inferred). No record asks
for several regions in one run.

### 2.7 Runs: branching, resume, human play, publishing, visuals

| Need | Source | Today | It would need |
|---|---|---|---|
| A run rebuilt from what it kept, never by regenerating | [[D2-208 The world keeps the land it runs on|D2-208]]; [[D1-1 The run record supports everything cybertron 1's instrument did|D1-1]], [[D1-3 The inverse of publishing|D1-3]] | Resolved spec in the journal; `land.npz` copied to the run and exported (`exchange.py:103` LAND_FILES); the engine does not load or hash-check it | The land's hash in the world file and run.json; resume and replay refusing a different land (land_kept item 4) |
| Fork, replicates, interventions; arms differing only where states differ | spec/record/branching.md; [[D2-70 Paired draws|D2-70]] | Works on `World.s` | Any new world state inside `World.s` and the declared schema, changed only by primitives; driven layers a pure function of seed, spec and day |
| Resume from the last day | [[D4-124 Resume from the last finished day|D4-124]]: "You should be able to replay so that it only replay a from where we are up to." | Built; "`WA.link` re-joins the water bodies" on restore | Derived links rebuilt from stored ids; large fixed arrays kept out of the daily checkpoint (land_kept item 2) |
| Human play with the same context | spec/record/human_play.md | Built on views | Nothing from storage; the player sees "no map" |
| Publishing and the site | spec/record/exchange.md; CLAUDE.md (HF dataset) | Journal tables; cells "about 7 MB a world", uncommitted | The land published once per world, by hash |
| Visuals drawn from state | CLAUDE.md (Zach, 24 Oct): "a picture may only show what the state holds, at the resolution the state has"; [[WV-3 The c2viz map caught up to the engine|WV-3]] | c2viz reads `.cells.npz` beside the world, re-derives parcel-to-cell | Parcels and areas "tied to their cells" in the stored world (land_kept item 2), so the map is not a second derivation |
| Readers knowing the shape | [[D4-100 The world record's shape is declared and versioned|D4-100]]; run_data_interface.md (upgrade chain proposed) | `world_schema` covers `World.s`, not the world file, the cells or `wild.land`'s inner shape | A version and declared shape for the made world and the land file too (inferred) |

### 2.8 Calibration worlds and experiments

- **The calibration suite** ([[D2-228 Calibrate across a distribution of worlds|D2-228]], [[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]]): twelve worlds at two seeds, "no people unless a check needs them". Today a file made
  without `--people` "cannot be loaded as a World" (survey §1, inferred there). Needs: a world valid at each stage (land only; land
  and ecology; with people), each loadable for the checks that stage supports.
- **Subsistence worlds** ([[D2-242 Subsistence test worlds|D2-242]], [[W-69 Nutrition worlds|W-69]]): "can a village survive off just runs (should be possible?) ... off just hunting". Needs
  livelihoods switched on and off exactly ([[L-112 A farming pack|L-112]]: farming has no pack), so packs and what the world holds must agree.
- **Null arms** ([[D2-180 The generator's checks in two kinds|D2-180]]; [[D2-225 The environment's order|D2-225]] "each behind a world setting, with dry runs and a null arm"; scenario_design §6): a world must be
  able to break a design check on purpose, by an explicit, recorded setting ([[D2-270 Household skills|D2-270]]: "only by an explicit setting in the world's
  spec"), and two arms must share everything else. Today `warn_only` is set in seven places and two checks are hard-coded true
  (survey §0.3). Needs: what was stated, what was drawn, what was repaired and what was waived, stored with the world.
- **Dependence ladder** ([[L-50 Calibrate the carrying burden|L-50]]): worlds that "differ only in Minehead's fields". Needs edits that stay local (generation_redesign
  §4.5: "keeps 98% of a world under an edit").
- **Stable engine for comparative runs** ([[W-111 Priority thread a|W-111]]): pinned worlds. A world file frozen and complete is what pins it; a world that
  depends on scripts and on `World()` build code is not pinned (inferred).

## 3. Does today's stored world support it? A summary

| Requirement | Supported |
|---|---|
| Place for everything; node presence; parcel graph | Yes |
| Fixed land fields per parcel | Yes for generated worlds (`land:` block); mostly unread |
| Cells kept with the world and run | Half: written and copied; not loaded, not hashed in the world, not tied to parcels in the file |
| Water bodies | Tagged; no stock, no size beyond area, no reach hydrology |
| Ecology state | Created at load, not at making |
| Livelihoods, crafts, gear, stores | Scripts |
| Climate per place | Elevation and rain only |
| Land outside parcels | Only as `wild.land` areas; not addressable as places |
| The past | People's tree and a history; not tied to climate or ecology |
| What was pinned, drawn, repaired, waived | `generated` holds seed and configuration only; the report is a side file |
| Hand-built worlds | Run, with none of the above |

## 4. The lake failures, read as intent against storage

The record:

- **[[L-75 The generator's lakes and heat target|L-75]]** (13 Nov): "a hollow pinned for a lake is rarely filled, so lake places are meres on a river for now".
- **[[Q-57 Fishing, from the lake run|Q-57]] (a)** (16 Nov): "the mere was out of reach because the lake world put Meresby by a pond"; fixed for that world on a
  branch.
- **[[W-60 Fixing the ecology's water counted twice, then rechecking the…|W-60]]**: "The ecology's water measure counted each lake and the large river twice".
- **02zzt fault 9** ([[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]]): "A laid lake comes out any size": the same primitive at the same place held 0, 0.9, 1.2, 1.4, 1.5,
  31.5 and 37.2 km² on different seeds; fault 10: "upland lakes too many"; and one fix was "a laid lake is kept outside the lake
  cap".
- **Survey §0.3**: `on: lake` falls back silently (`settle.py:98-100`); two lake thresholds, 1.0 and 0.3 km².
- **[[WV-4 The land generator redesigned, scoped|WV-4]]**: a sized lake "met 52 of 52 but banks most of its rim (belongs in the build's lake stage)".
- **[[D2-191 The generator designs within one envelope|D2-191]]**: "hollows breached so land drains, lakes only in fens and uplands".
- **Fish**: none generated ([[OV-6 Seed each water body's resident fish at a world's making in the wild…|OV-6]]).

Zach's intent is plain from [[D2-177 The generator's first stage writes today's world format plus the…|D2-177]] ("the land should also be generating coasts, thus with oceans, and lakes"), [[D2-229 One fish stock per water body|D2-229]] (the lake is
the unit of stock) and [[D2-347 A water-only village should be able to last the year|D2-347]] ("It should be possible for a water only village to last the year"). **Inferred:** the failures share
one cause. A lake is a designed object in the statement (a place "on a lake") and a designed object in the engine (a body with a
stock), but in between it is only whatever water remains in a hollow after breaching, found afterwards by thresholds. Nothing
carries its identity, intended size or level through the stages, so the pin cannot be checked against an outcome, the allocator
and the ecology each measure it their own way, and the stock is added later by whoever notices. The same holds for a river
reach ("every river the same"), a fen and a brine spring. A redesign should make natural features objects with an outcome from
the stage that decides them (generator_fill_repair §7.3: "Primitives that take their outcome"), stored with id, extent in cells,
size, level and stock, and read by every later stage and by the engine.

## 5. Tensions between intents

**T1. "No engine change" against a richer world.** [[D2-177 The generator's first stage writes today's world format plus the…|D2-177]] let stage 1 ship by writing today's format. Since then Zach has asked
for the engine to load the land ([[D2-208 The world keeps the land it runs on|D2-208]]), read its climate ([[D2-220 The weather takes each place's climate from the generated land|D2-220]]), hold stocks on bodies ([[D2-229 One fish stock per water body|D2-229]]) and read the fixed land
([[D2-225 The environment's order|D2-225]]). The engine's rework is postponed ([[D2-244 The engine's reworking into feature packages|D2-244]]) and a stable engine is priority thread a ([[W-111 Priority thread a|W-111]]). So: how much may the world's
stored form change while the engine is being pinned for comparative runs? The seam rule suggests a way through (inferred): the
world's richer form is a new unit the engine reads through one loader, with today's `World.s` tables derived from it unchanged.

**T2. Where land change lives: cells or places.** [[D2-208 The world keeps the land it runs on|D2-208]]: changes "kept on top" of the cells, "journaled like any other state
change". [[D2-222 The environment's places|D2-222]]: cells "are not stepped"; parcels and areas hold the stocks. feature_packages §2.6 offers (a) cells as the base
space with parcels and areas as groupings, or (b) each layer its own grid with declared mappings. These reconcile only if parcels
and areas are stored as sets of cells, so a change to a place is also a change to known cells, and a clearing or split is a
re-grouping. The record does not show which Zach chose.

**T3. Hand-written worlds against generated ones.** [[D4-22 The landscape is generated physical-first|D4-22]] and the 37_growth rule keep every layer hand-settable; nine of 18 live
worlds are hand-built with no land beneath them. Everything in §2 that needs the land cannot run on them. land_kept open question
3 asks "whether hand-made worlds should get a land drawn from their layout". Either hand-built worlds become statements the
generator fills beneath ([[D4-118 The land generator takes a designed world|D4-118]]'s direction), or the engine keeps two world forms for good.

**T4. One-way pipeline, fill-and-repair, or one history.** Three designs are on the table: stage 1 as built (compute, check,
refuse); generation_redesign's graph of keyed decisions with the past built backward ([[Q-45 The generation redesign|Q-45]], undecided); fill-and-repair with
must, aim and lean ([[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]] to [[QV-9 The build order of the fill-and-repair generator|QV-9]], undecided). "The order of generation is not the order of time" (generation_redesign §4.3) sits
against the land's own history (clearance by settled age, the wild layer's history, hard winters) which is forward. What must be
simulated forward (ecology spin-up, climate years) and what is filled backward (people, use) has to be said per layer.

**T5. Fill around what is wanted against never fitting the land.** Resolved in principle by generator_fill_repair §2 (facts may
shape land locally, quantities never), but undecided ([[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]]), and a coast or a sea breaks locality.

**T6. Driven against coupled layers.** Paired arms need the weather driven ([[D4-4 External change is separate from internal consequences|D4-4]], [[D2-70 Paired draws|D2-70]]). "Land that changes" and climate from
land push toward coupling (feature_packages open question 7: "making the weather answer to the world (fires, cleared forest) ...
means making it coupled"). Climate read from the *fixed* land keeps it driven; climate read from cover would not.

**T7. Complete, frozen world file against state made at load.** [[D2-173 The generator fills in around what a world file gives|D2-173]] says the output is complete and frozen. The wild
populations, water stocks, shallows, ice, knowledge seeds and default grass are made by `World()` code, so the same file gives a
different world under different code. Reproducibility then leans on the checkpoint at day 0, not the world. Either the made world
includes that state, or "the world" is officially file plus engine version.

**T8. Node-first relevance against land-first generality.** Zach's 8 Nov correction (design "first and foremost for the nodes")
and node_ecology's relevance test (an element "moves a household's food or work by about 10%") limit how much land state is worth
storing and stepping. [[D2-208 The world keeps the land it runs on|D2-208]]'s "store and build upon the world we are running in" pushes the other way. Keeping fixed land at
full grain (cheap, a few MB) while stepping state only on places people or kinds touch satisfies both (this is [[D2-222 The environment's places|D2-222]]'s shape).

**T9. Fixed nodes against observer's reach and growth.** Nodes are never re-drawn ([[L-33 Growth to towns fixed nodes, faster edges, reach by place|L-33]]), yet towns, sub-day travel, across-country
travel and new settlements all strain the node. Deferred by Zach; the stored form should not foreclose it.

**T10. Calibration generality against worlds that pass.** [[D2-228 Calibrate across a distribution of worlds|D2-228]] and [[DV-4 A failed check is evidence|DV-4]] against seed loops, `warn_only`, per-world fixes ("a
laid lake is kept outside the lake cap"). A stored world that records its waivers and repairs makes this visible; one that does
not hides it.

## Requirements a redesign must meet (ranked)

1. **One made world, complete and frozen, that the engine runs as given** ([[D2-173 The generator fills in around what a world file gives|D2-173]], [[D2-208 The world keeps the land it runs on|D2-208]]). Land, natural features, ecology
   state, settlement, households, livelihoods and people in one versioned artefact, with its hash in the run. No script and no
   load-time code adds what a run needs.
2. **The full-grain land is part of it and the engine can read it**, read-only, outside the daily checkpoint; parcels, areas,
   water bodies and roads each tied to their cells ([[D2-174 A world under the graph|D2-174]], [[D2-208 The world keeps the land it runs on|D2-208]], land_kept items 1 to 4).
3. **Natural features are first-class objects with identity, extent, size and state**: water bodies and reaches first ([[D2-229 One fish stock per water body|D2-229]],
   waters_general, the lake failures), then woods, fens, springs, seams. A pin names one; a stage decides one; the engine holds its
   stock.
4. **State on places, in three speeds and two clocks, changed only by primitives, inside the declared schema** ([[D2-221 The land in three speeds|D2-221]] to [[D2-224 Events emerge from the stocks|D2-224]],
   [[D2-214 Two clocks|D2-214]], [[D4-34 Rebuild the M1 engine on the designed general core|D4-34]], [[D4-100 The world record's shape is declared and versioned|D4-100]]), so journal, fork, resume and paired arms keep working unchanged.
5. **What was stated, drawn, repaired, refused and waived is stored with the world** ([[D2-180 The generator's checks in two kinds|D2-180]], [[D2-270 Household skills|D2-270]], [[DV-4 A failed check is evidence|DV-4]], [[QV-11 After the over-fitting audit|QV-11]]), and nothing
   stated is dropped silently.
6. **Hand-set anything; generate the rest** ([[D4-22 The landscape is generated physical-first|D4-22]], [[D2-173 The generator fills in around what a world file gives|D2-173]], [[D4-118 The land generator takes a designed world|D4-118]]). A hand-built world and a generated one are the same form.
7. **Valid at every stage**: land only, land with ecology, with people; each loadable for its checks ([[D2-228 Calibrate across a distribution of worlds|D2-228]]'s suite, [[D2-242 Subsistence test worlds|D2-242]]'s
   worlds), each stage re-runnable alone with keyed draws so an edit stays local ([[D2-70 Paired draws|D2-70]]).
8. **Climate and the calendar as stored facts of the world and of each place**, derived from the land, read by every seasonal
   rule ([[D2-220 The weather takes each place's climate from the generated land|D2-220]], [[D2-227 Some places are harsher|D2-227]], waters_general).
9. **The past shares the world's keys**: the climate's past years, the ecology's history and the people's genealogy agree
   ([[D4-21 Worlds are seeded as a society with a past|D4-21]], [[D4-109 The weather scheduler|D4-109]], wild_layer M17, [[L-182 The elders' line|L-182]]).
10. **Room to grow is addressable**: land outside the settled parcels can become a place deterministically, and a parcel can be
    split or re-covered, without redrawing existing nodes (generator.md §2 and §6, [[L-33 Growth to towns fixed nodes, faster edges, reach by place|L-33]], [[L-104 MAJOR the descendants benchmark|L-104]], [[L-153 Clearing a plot at a time|L-153]], [[D4-60 New ground can be cleared for fields|D4-60]]).
11. **One capacity model reads the stored world** ([[D4-102 Carrying capacity is measured, by level, from the engine's own rules|D4-102]]), wild food and water included, at any stage.
12. **Feature units**: the world's sections map to the engine's seams (land, water, wild, farming, people), each with its data
    listed together, so packs and what a world holds agree and the later cut can move each whole ([[D2-244 The engine's reworking into feature packages|D2-244]], [[L-112 A farming pack|L-112]]).
13. **Resolution and extent are settings**, with the window's boundary stated ([[D2-177 The generator's first stage writes today's world format plus the…|D2-177]], [[D2-178 The macro layer is templates and noise|D2-178]]).
14. **Visuals and readers take the land and its tables from the stored world**, not from a second derivation (CLAUDE.md, [[WV-3 The c2viz map caught up to the engine|WV-3]]).

## Tensions Zach must decide

1. **Cells or places as the base of change (T2; [[Q-50 One grid or several|Q-50]]'s recorded answer does not say).** Are parcels and areas stored as groupings
   of cells, with changes to land journaled against places and resolvable to cells?
2. **How far the engine may change now (T1)**, with the stable engine ([[W-111 Priority thread a|W-111]]) and the postponed rework ([[D2-244 The engine's reworking into feature packages|D2-244]]): a new loader and
   new stored objects only, or also new state (water levels, climate per place)?
3. **Hand-built worlds (T3):** kept as a second form, given a land drawn beneath them, or rewritten as statements the generator
   fills?
4. **What "the world" is (T7):** file alone, or file plus the state `World()` makes; and so whether ecology, fish and knowledge
   seeding move into generation.
5. **The frame for generation (T4, T5; [[Q-45 The generation redesign|Q-45]], [[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]] to [[QV-9 The build order of the fill-and-repair generator|QV-9]]):** the four decisions of the generation redesign and fill-and-repair's
   fact-against-quantity rule, since the stored form should carry statements, strengths and repairs if they are accepted.
6. **Driven or coupled climate (T6):** fixed-land climate only, for now?
7. **How much of generator.md §6's "general form" to store now (T9):** all land cut into places with links everywhere, or cells
   plus a rule that derives a place on demand, or neither until towns and forays.
8. **History span and off-map places ([[Q-45 The generation redesign|Q-45]] items 2 and 4):** whether the world stores places that are gone or beyond the window.

## Open questions

1. What did "1, 2, 3yes" ([[Q-50 One grid or several|Q-50]], 20 Nov, to the triage digest 02zzr) decide about one grid or several? The digest should be read.
2. Is [[D2-177 The generator's first stage writes today's world format plus the…|D2-177]]'s "no engine change" still a constraint in Zach's mind, or only stage 1's scope? (I read it as scope; inferred.)
3. Should the made world include the ecology's spun-up state and history, so a calibration world without people is a full
   ecological world on its own?
4. At what grain do routes and forays read the land (land_kept open question 1: "about 500 m"), and are coarser tiles stored or
   derived at load?
5. Do past runs get their land regenerated and checked (land_kept item 5), and which?
6. Is a lake's level a fixed fact or a fast stock (floods, drought, ice on it)? [[D2-221 The land in three speeds|D2-221]] lists "river level" and "standing water"
   as fast; a lake's level is not named.
7. Should richness (14 Nov) be a stored field of the land, so capacity can be traced to it, if decision 2 of [[Q-45 The generation redesign|Q-45]] is accepted?
8. Does one unit of space ([[W-96 Space unified everywhere|W-96]]) need settling before the stored form fixes cell, unit of size and plot? ("a cell about 2 ha, a
   field plot yielding like about 0.1 ha".)
9. Is the report (`.report.json`) part of the world (requirement 5) and so of every run and publication?
10. Do any planned experiments need two regions or scales in one run? No record found asks for it.
