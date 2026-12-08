---
id: docs/cybertron2/proposals/generator_fill_repair.md
kind: proposal
updated: "2026-12-08"
---
# Proposal: the world states its present, and the generator fills and repairs to it

*proposal · discussion; land and siting prototyped (proto/landfill/) · `docs/cybertron2/proposals/generator_fill_repair.md`*

> the world states the present it wants (must, aim, lean; livelihoods as the place vocabulary) and the generator fills and repairs to it; the land shaped locally for stated facts, never for quantities


**Status:** discussion (the land and siting part and the use stage's first part prototyped: `proto/landfill/`). **Owner:** the c2viz session (analysis at Zach's
request, 7 Dec); it would be built by 37.2 (landgen) with 37.4 (livelihoods, the capacity package, generate.py). **Thread:** [[WV-4 The land generator redesigned, scoped|WV-4]],
under [[W-38 Generation redesign|W-38]] (the generation redesign).

**Affects:**
- `cybertron2/landgen/` (write.py, settle.py, roads.py, a new statement registry and repair loop); `cybertron2/engine/livelihoods.py`
  (read, not changed); `cybertron2/capacity/` (read); `cybertron2/landgen/gate_check.py` (called by the generator);
- spec/world/generation.md ([[D4-22 The landscape is generated physical-first|D4-22]], [[D2-173 The generator fills in around what a world file gives|D2-173]], [[D2-180 The generator's checks in two kinds|D2-180]], [[D4-118 The land generator takes a designed world|D4-118]]);
- proposals generation_redesign.md (§4.4 and §4.5 made concrete for land and use), generator.md, generator_stage1.md.

## Summary

Zach, 7 Dec: "Do a deep exploration and scoped redesign of the generator. Consider a similar idea from the redesign of the
demographics: we define what we want now, and it fills in around it to create a world that makes sense. I think it should still be a
land generator to some extent, but ones that fills and repair rather than just building and rejecting?"

**Where things stand (measured 7 Dec, §1).**
- Default worlds no longer refuse much: 2 of 54 with people (18 configurations, 3 seeds), one for a laid river off its course and
  one for food over the run by 3%. The refusals of 14 Nov (31 of 36) are gone for worlds that state nothing.
- The failure has moved to worlds that state what they want:
  - **What a run needs cannot be said.** The 18 scripts that make the worlds actually run (3,365 lines) build half by hand and
    patch the rest (crafts, buildings, stores, gear, fish and salt, holders, people). The generator never calls the engine's
    livelihoods ([[D2-268 The founders' starting knowledge|D2-268]], [[D2-270 Household skills|D2-270]]).
  - **Much of what can be said is dropped silently:** a `kind: wild` place, a resource other than copper (read as stone), a
    `short_of` other than wood or food, land the allocator wants and cannot find.
  - **A fact the land does not hold is refused.** Getting it means a seed search or a script that finds the river first.
- Four models of one quantity are still in play.
- The run gate's own check is never called by the generator. A default generated world (plain, seed 1) fails it at the run's start
  on 17 counts: P3 for each of its 8 households (no livelihood row), M6 for each (no one within a day can make the gear a core craft
  needs) and P21 (the old prompt reachable).

**The design, in one line:** a world states the present it wants, each statement as a must, an aim or a lean. A registry of words
compiles each to a test on the world and the levers that can make it true. Generation is a graph of keyed decisions, as the people
prototype built ([[W-38 Generation redesign|W-38]]). At each stage the free choices are filled. A failed test is repaired by the cheapest lever that can move it,
in a fixed order and within bounds. Refusal is by name, and only of a must.

**The one new rule (§2):** the land may be shaped to make a stated fact true, near where it is wanted. It is never shaped to meet a
quantity.

**Corrected 8 Dec ([[WV-5 An audit for over-fitting|WV-5]], docs/review/37_growth/02zzzp_overfit/ §2):** read from the parcels the generator writes, not the fill's own
masks, the fill meets every stated fact in 43 of 72 seed-1 worlds and today's pins in 11; the numbers below are on the fill's own masks,
and the gate pass is what the draw optimised.

**Prototyped (§7, §8.1):** on 216 stated worlds, today's pins met every fact in 19; fill met them in 213 (and 54 of 54 with no
statement). Local repairs changed 0.1% of cells at 6 to 12 km (median); a coast is the region's change. A lake of a stated area is met
every time, but belongs in the build's lake stage. Same statement, same sites: 6 of 6. Livelihoods drawn from the land with the run
gate in the loop: 16 of 18 default worlds pass their own gate, from none; (the fisher's refusal there came from the prototype leaving the water pack off: corrected 8 Dec).

## 1. Where things stand (7 Dec)

| What | Measured | Where |
|---|---|---|
| Default worlds with people, 18 configurations x 3 seeds | 2 refused (a laid river; food over the run at 1.03); warnings: succession 53, dependence 30, chokepoint 23, food over the run 13; about a minute a world | `docs/review/37_growth/02zzzo_landfill/` |
| Worlds that are run | 18 scripts, 3,365 lines: 9 by hand, 9 generate and patch; one calls `livelihoods.fill` | `02zzzo_landfill/patch_scripts.md` |
| Kinds of patch | crafts (12 scripts), buildings (13), stores (13), gear in hand (14), kept lines (13), herds (6), parcels (6), holders (6), fish and salt (4), people replaced (2), seed and share searches (5), checks waived (4) | the same |
| Silent drops | `kind: wild`; resources other than copper; `short_of` other than wood and food; `on` other than its four words; `has` other than its three; the allocator's shortfalls; parcel merges that change a cover | `02zzzo_landfill/spec_and_checks.md` §A |
| Models of capacity | the allocator's constants; `engine/capacity.node`; economy.py's `run_balance`; the capacity package (unused by the generator) | §C |
| The run gate | `gate_check.py` (P1 to P21, M1 to M8) never called by the generator; a default generated world fails it on 17 counts (P3 x 8, M6 x 8, P21) | §C; run 7 Dec |

## 2. The tension, and the rule that resolves it

On 14 Nov Zach said the land should not be changed to fit the carrying capacity ("it shouldn't just automatically change the
landscape to fit the carrying capacity ... like giving really big fields"). Today he asks for a world that "fills in around" what is
wanted. The two meet in one distinction:

- **A stated fact** ("Eelmouth is on a big river", "Hollins has copper within reach", "a fen south of the village") is something the
  world must hold. If no site holds it, the land may be shaped to hold it: a river given more water from beyond the window, a seam
  in the hill above the village, a fen in the low ground. The change is local, physical (water still runs downhill, the flow is
  recomputed) and named in the report.
- **A quantity** ("Hollins has 1.3 times the people its land feeds", "the region at 0.7") is never met by shaping land. It is met by how the land
  is used and by how many live there, within bounds. Where it still cannot be met, the gap is reported.

What would make this wrong: if local shaping leaked across the map, an edit to one village would move the others. The prototype
measured that (§7): it holds for every local kind; a coast does not (§7.2), so a sea is a statement about the region, not a repair.

## 3. The statement: what a world says it wants

### 3.1 Strengths

| Strength | Meaning | When it cannot be met |
|---|---|---|
| **must** | the world holds it | repaired by any lever its word allows, the land included for a fact; else refused by name, with the musts it conflicts with |
| **aim** | a quantity to land near, with a tolerance | repaired by use and people within bounds, never by land; else written with the gap and the levers that would close it |
| **lean** | a preference among candidates | a weight in the candidates' order; never refused |
| (unstated) | drawn by the default rules | |

Defaults: a place word (`on big river`, `copper`, a livelihood) is a must; a number (`food_share: 1.3`) is an aim with its word's
tolerance; an adjective (`rich soil`, `remote`, `sheltered`) is a lean. Any word can carry another strength explicitly. An unknown
word is refused at once (today several are dropped).

### 3.2 What statements are about

| Scope | Examples | Today |
|---|---|---|
| the region | a configuration, a coast, a climate, richness, how long settled | configuration and DEFAULTS only |
| a place | its facts (on a big river, copper, a fen in reach), its households, its livelihoods by household count, its aims (food share, stores to the harvest), absences (no farming) | facts partly; households; shares |
| a household | its livelihoods, holdings (the spring, the mill, the oxen), size | none (scripts) |
| a link between places | "Brookend sends grain to Hollins", "a day apart", "a ford on the road" | `days_out` (straight line) |
| things | a weir at Eelmouth, a salt house, stores for N days, a seam, a mill | `has: mill site`, brine spring |

### 3.3 Livelihoods are the core vocabulary

The engine already declares, for every livelihood (engine/livelihoods.py `ROWS`), what land it needs (`fits`: the covers or the
feature) and what goods it needs and gives (`depends`). So stating a place's livelihoods says most of what the generator must make:

- `fits` becomes a must on the place's site: a fisher needs water in reach, a salter a brine spring or saltmarsh, a smith rock, a
  miller a mill site;
- `depends.needs` becomes a must that the good is reachable: made in the place by a livelihood the land affords (the generator may
  add one), or brought along a link from a place whose livelihoods give it. This is where dependence between villages comes from:
  a smiths' village needs charcoal; with no wood of its own, a link to a woodsman's village is required, and the road gets built.
- `HOLDINGS` and `capital` say what each household holds and makes (the weir, the smokehouse, the ox pair), so the household layer
  is drawn from them, not from one template.

A world that names no livelihoods gets them drawn from what each place's land affords, weighted by the land ([[W-38 Generation redesign|W-38]] §4.4, option 4).

### 3.4 An example

```yaml
want:
  region: {configuration: estuary and fens, settled: old}
  places:
    Eelmouth:
      must: [on big river, by the sea]
      households: 4
      livelihoods: {fisher: 2, salter: 1}
      things: {weir: 1}
      not: [farming]
    Brookend:
      livelihoods: {farmer: 3, miller: 1}
      aim: {food_share: 0.6}            # feeds itself well, and has grain to spare
    Hollins:
      must: [copper]
      livelihoods: {smith: 1, farmer: 2}
      aim: {food_share: 1.3}            # cannot feed itself: buys grain
  links:
    - {from: Brookend, to: Hollins, gives: grain, days: 1}
  stores: to the harvest
```

Everything else (other places, wood, herds, roads, the people) is filled in, and the report says what was filled and how.

## 4. Compiling statements

Each word in the registry has four parts, declared together (as a livelihood row is):

1. **test:** a predicate on the world at the stage that decides it: a cell mask for a site fact, a count for a use, a measure for an
   aim;
2. **stage:** where the decision it constrains is made (region, land, site, roads, use, household, people);
3. **levers:** the ways it may be made true, in order (§6);
4. **outcome check:** what a repair must produce, checked after it (a lake of at least 1 km² and at most 6 km²; a river of the
   stated size past the site).

Livelihood rows compile to place musts (`fits`) and reach musts (`needs`); links compile to road constraints (a road of at most n days)
and to the needs they serve; absences compile to forbids on a use (no field parcels, no farm crafts, no plough).

## 5. The fill: a graph of keyed decisions

As in the people prototype (proto/peoplegen, [[W-38 Generation redesign|W-38]] §4.5): each decision has its inputs, its candidates in a keyed order, and its
constraints; the first candidate that meets them is taken; one with none backjumps to the nearest unpinned decision that set its
inputs. The stages, in order, each reading only what is above it:

| Stage | Decides | Candidates | Constraints |
|---|---|---|---|
| 1. Region | the configuration, climate, coast, richness | the stated, or those consistent with the region facts | region facts (a sea if any place must be by the sea) |
| 2. Land | the physical layers (as built), with the control points the musts require | control points from §7, each placed by the land that is there | physics ([[D2-180 The generator's checks in two kinds|D2-180]]); each control point's outcome check |
| 3. Sites | every place's site, jointly | cells meeting the place's musts, best score first, keyed, thinned to distinct sites | spacing (a lean), pair facts, links' reach |
| 4. Roads | the road graph | least-cost paths (with the grade's cost, [[QV-3 Whether the generator's roads should cost the grade along the way|QV-3]]) | links' days; every place reachable |
| 5. Use | each place's cells by use | cells ranked by each livelihood's suitability | the place's livelihoods within bounds; forbids |
| 6. Households | holdings, buildings, herds, gear, stores, crafts | `livelihoods.fill`, `HOLDINGS`, sized to the ground | the household musts; the built ground's room |
| 7. People | members, kin, the past | the backward builder ([[W-38 Generation redesign|W-38]] §4.3, [[O-4 Bridge the backward family-tree build into world generation as an…|O-4]]) | the households stated; the people stated |
| 8. Measures | capacity, economy, gates | | the aims; the design checks the world requires |

A measure that fails sends its repair to the stage of the lever it picks (§6), and the stages below it are made again. Determinism and
edits work as in the people prototype: keyed candidate orders; the previous world's choices tried first as soft pins; the report lists
what moved and why.

## 6. The repair ladder

The rule for every failed test: **the most local, most plausible lever first; no lever past its bounds; the land only for a must.**

| Failed test | Levers, in order |
|---|---|
| a place's must, at siting | another candidate; backjump to a sibling's site; relax a lean (spacing to 10 km); a land control point where the land comes nearest to holding it, among the cells meeting the place's other musts (§7); the region (if not stated); refuse by name |
| places that will not stand together (no pair fact between them) | relax the spacing (a lean) to 10 km; then, the place with fewest candidates first, its must made by a control point at least the spacing from the sites the others take without it; refuse by name |
| a link's days | another site pair; refuse by name |
| a food or heat aim, short | more of the uses the place's land affords, within each use's bound (fields to the arable share, meadow by the wet ground, water by the bank); a livelihood the land affords and the place lacks; a link to a place with surplus (if dependence is allowed); fewer households (if not stated); report the gap |
| a food or heat aim, over | less cleared land (more wood or waste); more households (if not stated); report |
| a need not reachable | a source within reach (a parcel of willow, a seam); a livelihood that makes it; a link; refuse a must, report a lean |
| a gate (P3 fit, M1 input within a day) | the same as a need |
| stores aim ("to the harvest") | stores sized by the capacity package's days to the first harvest |

Bounds are data, one row per use (calibrate): the share of a place's reach that can be field, the plots a household works, a weir's
catch by the river's size. A lever stops at its bound and the next one is tried, so no single source is stretched (Zach, 14 Nov: "like
giving really big fields").

## 7. The land part: control points (prototyped)

### 7.1 What a control point is

A primitive (macro.py's kinds), followed by a full rebuild of the physical layers, so the result is still physical (water runs
downhill, the flow and the terrains are recomputed). Three rules, each learnt in the prototype:

- **Where:** among the cells that meet the place's other musts, the one where the land comes **nearest to holding the fact** (the
  biggest stream for a river, the lowest shore for a saltmarsh, the hilliest ground for a seam), the site's score breaking ties.
  Placed at the best-scoring site instead, the repair tried to make saltmarsh on a mountain coast and failed.
- **How:** laid in the shapes' bent space at that cell (macro.compose warps the window), shaped by the land that is there.
- **Checked:** each control point has an outcome check (the fact holds after the rebuild, and nothing past its bound: a lake of at
  most 6 km²). A repair that twice does not take, or fails its check, is refused by name.

A conflict between two places (a pair fact: "a day from the river village") is repaired the same way, by a control point for one
place's must within reach of the other's best site, after the spacing between villages (a lean) has given to 10 km.

| Fact | Control point |
|---|---|
| on a (big) river, fishes, mill site | a laid river along the land's own drainage through the site (up the main stem about 12 km, down to the outlet), given the water of a river arriving from beyond the window |
| copper | an ore box on the nearest slope in reach; a knoll first where there is none |
| stone, in the hills | a massif beside or under the site |
| fen | a fen at the lowest ground in reach |
| downs | chalk geology and a low rise |
| woods | a wildwood box beside the site |
| salt marsh | a tidal creek from the nearest sea to the site (its banks are mudflat and saltmarsh); a fen does not do (the fen system wins the terrain) |
| by the sea | an inlet if the window has a sea; a coast only by the region (§7.2) |
| lake | a lake primitive, checked against its outcome (§7.2) |

### 7.2 Results

Full sweep, 7 Dec: 270 cases (the 18 configurations, seeds 1 to 3, five stated worlds). Today = today's pins (`settle.choose_sites`,
with write.py's word primitives); fill = the prototype. Details: `docs/review/37_growth/02zzzo_landfill/results.md`.

| Statement | Today: refused | Today: sited, a fact unmet (silently) | Today: all met | Fill: met (by siting alone / with land repair) | Fill: refused by name |
|---|---|---|---|---|---|
| none (control) | 1 | 0 | 53 | 54 (54 / 0) | 0 |
| river and salt (a big river; a saltmarsh by the sea, a day away) | 27 | 27 | 0 | 52 (7 / 45) | 2 |
| copper and grain (copper in the hills; a mill; woods a day away) | 8 | 27 | 19 | 54 (30 / 24) | 0 |
| fen and downs (fen and fish; open downs; a mill on a river; stone) | 3 | 51 | 0 | 54 (6 / 48) | 0 |
| lake and woods (a lake; woods; a big river; copper) | 51 | 3 | 0 | 53 (3 / 50) | 1 |

- **Fill met 267 of 270; today's pins met every fact in 72 of 270.** Today's misses are mostly silent: the place is sited and a fact (a
  saltmarsh, a fen, woods, downs) is simply not there, because the pin cannot say it and is dropped.
- **Locality:** a local repair changed a median 34% of cells within 3 km, 2.5% at 3 to 6 km, 0.1% at 6 to 12 km, nothing beyond. A
  coast where the window had no sea changed a median 6% of the window.
- **Refused by name, 3:** two sets of places that would not stand together; one saltmarsh not made after two repairs.
- **The lake** (an outcome primitive, `tarn`: a stated area, a water level, a rim): 52 of 52 at the stated area (before: the lake
  statement met in 10 of 27). But it is cut into the raw elevation, pitted before the engine breaches it, so most of its rim is banked
  (a median three-quarters, about 14 m at its highest after two corrections): a reservoir more than a lake in a hollow. It belongs in
  `physical.build`'s lake stage, on the breached land (§7.3).
- **A lever the ladder lacked:** places that will not stand together with no pair fact between them. Added (§6): one place's must made
  away from the sites the others take.
- **Determinism and edits** (`proto/landfill/edits.py`, 6 cases): the same statement gives the same sites, 6 of 6. A must added to
  one place moved no other place in 4 of 6; in 2, one unpinned place moved, pushed by the spacing. Soft pins (the previous world's
  choices tried first, as in the people prototype) are for that.

### 7.3 What the land model needs for this

- **Primitives that take their outcome:** a lake of a stated area (a water level and a rim: [[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] fault 9), a river of a stated size
  through named places (generator.md §2b), a saltmarsh of a stated extent. A shape added in hope is not enough: the lake primitive
  gave nothing below a threshold and 10 to 49 km² above it.
- **In the stage that decides the outcome:** the prototype's sized lake, cut into the elevation, meets its area every time but must
  bank most of its rim, because the raw elevation is pitted until the breach. A sized lake is a decision of the lake stage (this hollow
  is kept, at this level, on the breached land), so the primitive goes there.
- **The warp exposed:** primitives sit in the shapes' bent space, so a control point must be placed through it (as the prototype does,
  `_frac`). The scripts' `river_sites` exists for the same reason.

## 8. One model, the checks inside the loop, and the report

- **One model of capacity:** the capacity package ([[D4-102 Carrying capacity is measured, by level, from the engine's own rules|D4-102]]). The use stage ranks cells by what each source yields from them (its
  registry's functions), and the aims are measured with `analyse` (about 6 s a world for every level, measured 7 Dec; once per repair
  round). The allocator's constants and `capacity.node` leave the generator.
- **The run gate's rules become constraints** at the stage that sets them: P3 (a livelihood fits its land) at siting; M1 (an input
  within a day) at use and links; the rest run as the final measure, so a generated world passes its own run gate or says why.
- **The report is always written,** refused or not: every statement with met, aim and gap, or refused and why; every repair with its
  lever and its locality; every default drawn. Nothing is dropped silently.

### 8.1 The use stage, first part (prototyped)

`proto/landfill/uses.py`, on the 18 default worlds of seed 1 with people: livelihoods drawn for every household from the land and
from the needs within a day (the rows' `depends`, and the gate's M6 as a need); `livelihoods.fill`; the beliefs view set; the run gate
in the loop (a household refused by P3 or M1 has its living banned in its village, with the gate's reason, and the draw is made
again; the make probe, M8, only on the last round).

- **Worlds passing their own run gate: 0 of 18 before, 16 of 18 after** (in one to three rounds). Left: one need of a maker more than
  a day off (the next lever is a link, not prototyped), and one fault in `livelihoods.fill` (21 seeded lines, over the cap of 20).
- **(Withdrawn 8 Dec.)** The fisher was refused by M1 in 18 of 18, but the prototype ran without the water pack; with it the water holds
  the shallows and the runs. What generated water lacks is each body's resident fish ([[L-75 The generator's lakes and heat target|L-75]]). A living's fit is still to be tested by its
  source (what the gate reads), not by its cover.
- **Every person sets traps** at known once a world is built, so every household needs a trap maker within a day (M6): the draw put a
  basket maker in nearly every village (31 of 142 households). One default craft shapes every generated village.
- **Copper is short everywhere** (71 of the 106 village needs left unmet; no default village has rock): a designed scarcity or not is
  [[QV-8 Whether a place is stated by its livelihoods|QV-8]]'s question of dependence.
- **The gate's cost** is almost all M8 (a deep copy of the world for each village and each make): 45 s a world. In a loop it runs
  once, at the end.
- **Not prototyped:** use within bounds and the aims' ladder (the capacity package in the loop); the household layer from holdings
  (buildings, herds, gear, stores, fish and salt sized to the ground); links as road constraints; soft pins.

## 9. Scope

**In:** the statement and its registry; livelihoods as the place vocabulary; joint siting with backjumping; links as road
constraints; use by livelihood within bounds; the household layer from holdings; the repair ladder; land control points for musts,
with outcome checks; one capacity model; the gate in the loop; the report.

**Plugs in, built elsewhere:** richness as a lever ([[W-38 Generation redesign|W-38]] §4.2); the backward people ([[W-38 Generation redesign|W-38]] §4.3, [[O-4 Bridge the backward family-tree build into world generation as an…|O-4]]); clearing from history ([[W-38 Generation redesign|W-38]]
§4.3).

**Out:** the land physics faults of the November audit outside the villages ([[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] faults 3 to 8, 10), erosion, a new climate
model. The probes written by hand (fishing, goal, food, harm, plenty): tiny controlled worlds are not generation's work; they stay
hand-written.

**What it would retire:** the generate-and-patch half of the scripts. Of their patch kinds, crafts, buildings, stores, gear, herds,
holders, fish and salt, the river searches and the share searches become statements; kept lines and models per household stay
settings of the run.

## 10. Order of work, each step useful alone

1. **Nothing silent:** every word read is reported met, unmet or unknown; unknown words refused. Small.
2. **Livelihoods in the generator:** places take livelihoods; `fits` as site musts; `livelihoods.fill` called; the run gate called
   at the end. A generated world passes its own run gate.
3. **One capacity model:** the package in place of the allocator's constants and `capacity.node`.
4. **Use by livelihood, within bounds, with the aims' ladder:** ends the share searches; [[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] faults 1, 2 and 11.
5. **The household layer from holdings:** buildings, herds, gear, stores, fish and salt from the livelihoods, sized to the ground.
6. **Joint siting with links:** backjumping over the places; links as road constraints (the prototype's matcher).
7. **Land control points, with outcome primitives:** a sized lake, a river through named places.
8. **The decision graph with soft pins**, shared with the people stage ([[W-38 Generation redesign|W-38]]), so an edit moves only what it must.

## Why

- The worlds that are run are written by hand because what they need cannot be stated; each new run family adds a script.
- [[D2-173 The generator fills in around what a world file gives|D2-173]] already says the generator fills in around what a world gives, and [[D4-118 The land generator takes a designed world|D4-118]] that it takes a designed world ("It should support
  this if not then I will want to improve it"). Neither holds for livelihoods, holdings, things or links, and several pins are lost.
- The engine already declares what each livelihood needs of the land and of other places; the generator ignores it.

## Alternatives considered

- **More pin words on today's pipeline.** Each new word is a special case in write.py (as `has: mill site` and `on: big river` were),
  and pins still cannot repair: a fact the land lacks is refused or searched for.
- **Generate many, keep those that fit** (seed search, as the scripts do). Rejected by [[D2-173 The generator fills in around what a world file gives|D2-173]]; costly; and it cannot hit a stated
  combination that no seed happens to hold.
- **A general constraint solver** (answer set programming) for the whole world: good for small discrete layouts, poor with continuous
  land and with the capacity model's simulation. Worth it inside stage 5 or 6 later, not as the frame (as [[W-38 Generation redesign|W-38]] found).
- **People first, land around them** (each household's needs set its land): loses the land's say in where villages are and why
  ([[W-38 Generation redesign|W-38]] alternatives).
- **Shape the land freely to meet everything:** breaks Zach's 14 Nov rule and makes every village alike; the rule in §2 keeps it to
  facts.

## Open questions (for Zach)

1. **The rule in §2** ([[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]]): the land may be shaped, locally, to make a stated fact true, and never to meet a quantity. Accept?
2. **Region facts** ([[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]]): a fact only the region can make (a sea) picks the region when none is stated, and is refused by name against a
   stated region that cannot hold it?
3. **Livelihoods as the place vocabulary** ([[QV-8 Whether a place is stated by its livelihoods|QV-8]]), with `fits` and `depends` compiled to musts, and dependence between places drawn from
   `depends` when a world does not state it?
4. **Strengths and their defaults** ([[QV-8 Whether a place is stated by its livelihoods|QV-8]]): place words are musts, numbers are aims, adjectives are leans?
5. **The build order in §10** ([[QV-9 The build order of the fill-and-repair generator|QV-9]]), with 37.2 building steps 1 to 7 and the graph (step 8) shared with the people stage?
6. **Every person sets traps** ([[QV-10 Whether every person is meant to set wicker traps at known once a…|QV-10]]): once a world is built everyone sets wicker traps at known, so the run gate asks for a trap maker
   within a day of every household, and a generator drawing livelihoods puts one in nearly every village (§8.1). Intended?

## History

- **7 Dec 2026:** proposed by the c2viz session at Zach's request, after a review of the generator end to end (02zzzn). Measured: a
  baseline of default worlds with people; an inventory of the 18 world-making scripts and of the specification language and checks;
  a prototype of the land part (statements met by siting, then local control points) against today's pins on the same lands.
- **7 Dec 2026 (later):** prototyping continued at Zach's word ("continue prototyping"). The sweep run in full (267 of 270 met); a
  lake of a stated area (met every time, but its rim shows it belongs in the build's lake stage, §7.3); a lever for places that will
  not stand together without a pair fact (§6); the use stage's first part, livelihoods drawn and the run gate in the loop (§8.1: 16 of
  18 default worlds pass their own gate, from none).
- **8 Dec 2026:** an audit for over-fitting ([[WV-5 An audit for over-fitting|WV-5]], 02zzzp) re-measured the prototype. Its sweep graded the fill by the predicate the
  fill searched against; read from the written parcels, 43 of 72 seed-1 worlds meet every fact (today's pins 11), saltmarsh and downs
  rarely reach a village's parcels. The use stage's gate pass was its objective. What it changes in
  the design: every statement's test reads the world the engine runs (its parcels and stocks), by a check the fill did not search
  against; a fact a control point makes on the cells is met only when the allocator gives the place its ground.

## Sources

- generation_redesign.md ([[W-38 Generation redesign|W-38]]; §4.4, §4.5), proto/peoplegen/REPORT.md, generator.md, generator_stage1.md, docs/scenario_design.md.
- Decisions: [[D4-22 The landscape is generated physical-first|D4-22]], [[D2-173 The generator fills in around what a world file gives|D2-173]], [[D2-180 The generator's checks in two kinds|D2-180]], [[D2-161 Seed nodes below what they sustain|D2-161]], [[D2-182 Roads are mostly a day long|D2-182]], [[D4-118 The land generator takes a designed world|D4-118]], [[D2-268 The founders' starting knowledge|D2-268]], [[D2-270 Household skills|D2-270]].
- Notes: docs/review/37_growth/02zzzn_generator_review.md; 02zzzo_landfill/ (patch_scripts.md, spec_and_checks.md, the prototype's
  results); 02zzt_calibration_suite.md §5 ([[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]]).
- Code: cybertron2/landgen/ (write.py, settle.py, roads.py, macro.py, physical.py), cybertron2/engine/livelihoods.py,
  cybertron2/capacity/, cybertron2/landgen/gate_check.py; proto/landfill/.
