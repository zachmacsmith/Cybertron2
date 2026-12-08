---
id: docs/review/37_growth/02zzzq_pipeline/design/05_society.md
kind: note
updated: "2026-12-08"
---
# 05: The society: the stages holdings, people, and livelihoods with knowledge

*note · `docs/review/37_growth/02zzzq_pipeline/design/05_society.md`*


8 Dec 2026, for the generator redesign's design package ([[WV-7 The generator redesign's design package|WV-7]], under [[WV-6 The generator redesign|WV-6]]). Work-item prefix **P**. Elaborates
`docs/cybertron2/proposals/world_as_built.md` §1 (principles 2, 5, 6, 8), §4 (stages 5 to 7) and §9 ("old water worlds that cannot
trap"), with generation_redesign.md §4.3 to §4.5 and generator_fill_repair.md §8.

**Status:** design for review. Nothing here is decided. Working assumptions, each taken from a recorded recommendation:

| Assumption | From | If Zach decides otherwise |
|---|---|---|
| a built world complete at day 0; rebuild, not patch | world_as_built §11, decisions 1 and 2 ([[QV-12 The generator redesign's ten decisions|QV-12]]) | §3.6's rebuild rule becomes a migration per engine change; the layers still hold |
| linear stages with repair routing | world_as_built §11, decision 5 | under one history ([[Q-45 The generation redesign|Q-45]] decision 4) the three stages here become parts of 03's `history` stage; the layers, checks and levers are unchanged, and §3.1's ordering questions disappear |
| the present population is an input and the past is built backward to it | generation_redesign §5, decision 3 ([[Q-45 The generation redesign|Q-45]]; built opt-in as [[WV-2 The backward family-tree build bridged into world generation as an…|WV-2]]) | the forward variant stays the default, and holdings are sized by the resize lever of §3.2 on every build, as today's two passes do |
| a place is stated by its livelihoods; must, aim, lean | generator_fill_repair §3 ([[QV-8 Whether a place is stated by its livelihoods|QV-8]]) | the living draw of §3.2 runs unstated on every world and its dependence report is only a report |
| every person still knows trap setting by the land | [[QV-10 Whether every person is meant to set wicker traps at known once a…|QV-10]]'s recorded default ("leave it as built") | §3.4 step 4's one-line change (trap setting joins `NOT_BY_LAND`) and one maker a village is no longer forced |

## 1. Purpose and scope

This document is the authority on **how the society layers are computed**: the three stages `holdings` (`society.json`), `people`
(`people.json`) and `livelihoods` (`livelihoods.json`, with what each person knows), their variants, the checks each runs, the
repair levers each offers and the creation-record events each emits. It also fixes which of the capacity, heat and stock-per-unit
models now copied across the generator survive, and at which stage each rule of the run gate becomes a constraint.

It leaves to others:

| Left to | What |
|---|---|
| 01 | the final field names and types of the three files. This document uses 01 §3.8's names; where it needs a field 01 does not have, or would place one differently, it says "**differs from 01**" and why (collected in §3.7) |
| 02 | the statement's keys. The statement paths used here (`society.households.<h>.living` and the like) are proposals |
| 03 | the stage contract (`Stage`, `Variant`, `Lever`, `Finding`, `RepairRequest`, `Keys`), the cache, repair routing, the package cut, `engine/admission/`. This document fills 03's contract for three stages and does not restate it |
| 04 | places, parcels, roads, climate (and the climate's past years, which the people's past reads) |
| 06 | the ecology stage; the engine's load. This document lists what the load must stop making for the society (§3.8) |

## 2. What exists today

Read on `4e9dd9b4` (8 Dec). *checked* means I read the lines or ran the code; *inferred* means I did not. What I ran (scripts in
the session's scratchpad, read-only on the repository): `landgen.write.generate(spec, path, people=True)` on
`cybertron2/specs/twin_bays_gen.yaml` (seed 7; 18 s here, against 03's 64 to 71 s under load); an engine `World` on its output with
no packs and with `packs: [wild, water]`; `engine/capacity.node`, `capacity.model.analyse` and the three `hearth_heat` rules on
that world; `gate_check.at_start` without the make probe; `proto.landfill.uses.loop` on it; and a read of the three committed
water worlds' files.

### 2.1 Holdings

**In the generator** (`landgen/write.py`, *checked* by reading):

- One stream for every household's surname: `rg = keyed.rng(seed, "lines")`, a shuffle of 40 surnames, popped in village order
  (`:363-366, :394`). Adding a household to the first village renames every later household. This is 03's "stream used for more
  than one decision".
- Trades come from the land, not from a statement: smith if a seam is near, mason if rock or hills, carpenter if managed wood,
  miller if the pin says `mill site`, trapper if a forest node is a road away (`:380-390`), dealt to households round-robin
  (`:391`). `TRADES` (`:29-30`) is the generator's own table of what a trade knows, beside the engine's `livelihoods.ROWS`.
- One template a household (`:400-404`): a wattle house of size 6 with 6 beds, a hearth and bins; 30 grain, 6 beans, 8 timber,
  30 firewood; a crude tool and 2 coin. A smith also gets a forge with 4 charcoal (`:405-407`), a miller the village's mill
  (`:408-410`).
- Herds are fixed tables (`:411-420`): the first household 2 cows, 2 oxen, 1 bull, 1 young and a byre with a plough and two
  harness; every other household 2 cows and 1 young. Nothing reads the pasture's size or its grass.
- Fields and meadows are dealt to households in turn by `holder:` (`:421-422`); the first field is in barley with `48 * size`
  left, ripe on day 5, the rest fallow or legumes by parity (`:423-427`).
- `claims` is left empty (`:443`).

**Written three times** (survey §0.4, *checked*): a house's beds and stores are set at `write.py:402-404`, reset by the people
step in proportion to mouths (`engine/generate.py:470-477`, `stock_mouths` default 3), and reset again at `write.py:475-479`
(`max(4, n + 1)` beds; `8n` grain, `2n` beans, 8 timber, `6n` firewood). The last rule is copied in
`peoplegen/calibration.py:62-65` and `specs/make_peoples.py:269`.

**The land runs twice for the households' sizes** (`write.py:244-259`, *checked*): pass 1 sizes each village's land for
households of a default size, the people are made, and pass 2 remakes the land with the head counts passed back through the private
keys `_people` and `_names`.

**Finished at load** (`engine/world.py`, *checked* by reading and by running). On twin bays:

| Made by `World.__init__` | Where | Measured (twin bays, 11 households, 38 people) |
|---|---|---|
| claims: a `holder:` on a parcel or herd, each house to its household, and each field split into plot holdings by `FM.sync` | `:233-253` | 0 claims in the file, 38 in the state |
| rooms sized to fittings and contents (`BL.seed_rooms`), then the default free floor taken away "last first" where a parcel has no ground left (`_fit_seed_free`) | `:201, :329-340, :360-377` | building sizes sum to 69 in the file, 198 in the state |
| default grass on pasture and meadow with none written | `:156-160` | (the generator writes grass; hand worlds rely on this) |
| a herd with no roles: 6 cows | `:207-209` | none here |
| a household's head where none is given: the eldest adult | `:257-259` | none here (the people step names heads) |
| hens: 6 in every house with beds, only with the wild pack and farming on | `engine/wild.py:125-130` | 11 stores gain `hen` with `[wild, water]`, none without |
| wild willow on water and fen parcels | `world.py:299` (`wild/willow.py`) | 5 parcels |
| each person's frailty, attack, defence and message limit, drawn from `random.Random(f"{seed}|frailty|{name}")` | `:318-320, :389` | 4 draws a person, keyed by given name |

So the file does not say who holds what ground, how big a house is, or whether it has hens: those are functions of the engine
code and the packs on the day of the run (README §1.1).

### 2.2 People

**Forward** (`engine/generate.py`, *checked* by reading):

- `simulate` (`:93-152`): one founding couple a line, the wife from `OUTSIDE = "Ashby"` (`:34`); fixed death risks by age, three
  hard winters drawn at random (`:103`); marriage only between lines of one place or with a new wife from Ashby (`:128-141`); sons
  stay in their father's line for ever (a line is a household).
- `tree_forward` (`:212-263`): a rejection sample. Up to 600 region tries, each up to 300 tries a place, each a whole simulated
  history thrown away unless the bounds hold (`:238-262`); the reported `try` is the outer counter only. It writes `d["place"]`
  into the caller's `lines` (`:217-221`).
- **The people are still keyed by a place name** ([[W-53 Floodplains in the generator|W-53]]'s fault, *checked*): the place stream is
  `random.Random(f"{seed}|tree|{k}|{place}|{j}")` (`:246`) and `place` is the node's display name (`:221`). [[W-53 Floodplains in the generator|W-53]]'s fix kept the
  names equal between the two passes (`write.py:256-258`); it did not change the key. A place renamed by a statement, by the
  namer or by a description changes its people.
- `spec_from_tree` (`:269-478`) writes everything else in one function: heads (`:303-311`), kin terms and memories as finished
  sentences (`:312-336`), a feud that adds a second claim on a field (`:337-358`), two debts as open agreements (`:359-369`),
  friendships, an old love, crafts by the line's list with skill by age (`:387-398`), "seen at it all your life" for every other
  line's craft in the whole world (`:399-403`), the cast's models (`:410-431`), tools and coin (`:432-440`), aims (`:441-466`),
  beds and stores (`:470-477`).
- Measured on twin bays: 38 living, 60 in the tree, 39 history entries, 11 people with origin Ashby (a place not in the world),
  28 adults, 8 youths, 1 elder, 1 infant.

**Backward** (`cybertron2/peoplegen/`, *checked* by reading `world.py`, `present.py`, `keyed.py`; `genealogy.py` and `solver.py`
only skimmed; results from `proto/peoplegen/REPORT.md`, *not re-run*): opt-in by `population: {build: backward}`
(`generate.py:205-207`). The present is pinned or drawn from a mix of household forms by keyed draws (`world.py:79-108`,
`present.py`); the past is a graph of keyed decisions with backjumping (`solver.py`); villages are the houses' nodes and distances
the road days (`world.py:43-76`); an off-map place exists only if named (`population.off`). It then calls
`GEN.spec_from_tree` (`world.py:265`), so everything in the bullet above is shared. The report's results I lean on: 120 of 120
builds with no refusal on the calibration set; 39 to 50% of grown people with a sibling in another village against 0% forward;
the land is not read, so the same seed gives the same people in every world.

**The engine keeps using the generator's code and output in a run** (*checked*): `p_born` names a child from the tree's `line`
and `line_born` and from `generate.MALE` and `FEMALE` (`world.py:990-1003`); `founders.py:171, :209` read `history`.

**Research faults here:** rejection sampling at two levels, a line as a household, villages as islands, every village founded at
once, demography blind to land and weather, the land run twice (generation_redesign §3, read); hard winters dated several to a
world year, so the elders' line almost never renders ([[L-182 The elders' line|L-182]], record read); `"model"` written on each person (`:410-414`), which
makes the cast part of the world (world_as_built §2.1).

### 2.3 Livelihoods and knowledge

- **`livelihoods.fill` is not in the pipeline** (*checked*: its only callers are `specs/make_eelmouth.py:86` and
  `peoplegen/calibration.py:105`), and it skips a household it is not given: "not pinned (the generator's draw by village_mix is
  landgen's, step 3)" (`livelihoods.py:275-278`). That step 3 was never built. The rows (`ROWS`, `:17-135`) declare for each
  living its `fits`, bands of crafts, specialisms, capital and `depends: {needs, gives}`; `HOLDINGS` (`:137-161`) the capital kinds.
- `fill` then decides bands, experts and apprentices (`:279-350`), knowledge with keyed skills (`:351-402`), keepers
  (`:403-427`), gear in hand (`:428-442`: six wicker traps to each capable or known setter, a gill net to the weir's expert, a
  hand line, copper hooks), the cast again with a different rule (`:452-466`), neighbours' awareness (`:467-484`) and the founders'
  lines (`founders.seed_world`, `:485-487`; 2,104 lines of templates with a cap of 20 lines a person).
- **Knowledge is written in four places and finished at load.** The generator's `TRADES`; `spec_from_tree`; `fill` (which first
  deletes nine named fishing crafts from what a person knows, `:393-396`); and the load: `KN.seed` adds `wall` to any seeded mason
  (`knowledge.py:131-135`), `KN.seed_world` gives each `KNOWN_SOMEWHERE` craft to one keyed adult (`:138-156`), `wild.seed`
  copies `hunt` to `hunt the wild` (`engine/wild.py:120-122`) and `methods.seed_by_land` gives every member of a household every
  take method whose kinds live on its land (`wild/methods.py:321-360`, reading the ecology after its ten-year history).
  Measured on twin bays: 280 knowledge records in the file; 485 in the state with no packs; **610** with `[wild, water]`, the
  extra being `den work` 38, `stalk` 38, `trap in water` 38, `hunting drive` 11, `wall` 3, `dibble` 1. Each person's knowledge of
  kin and places is also made at load (`perceive.seed_knowledge`, `perceive.py:55-110`): 1,406 kin entries, 170 known places, and
  333 familiar-kind entries with the wild pack.
- `_seed_ways` (`write.py:520-567`, *checked*): each hidden way known to one or two grown people of the village at its end, hunters
  first; each unexplored wild node known to the households whose craft uses it (quarry, mine, hunt), else to one or two by a keyed
  draw. On twin bays: 18 place entries, no hidden ways.

**The run gate** (*checked* by reading `landgen/gate_check.py` and `gates.py`, and by running). `gate_check.people_checks`
(`:37-160`) holds P1 to P21 on the file; `gates.making_gates` (`gates.py:262-350`) M1 to M7 and `probe_making` (`:352-391`) M8 on a
built `World`. Run at a run's start (`engine/run.py:843-859`). On twin bays as generated it refuses with **P3 on all 11 households,
M6 on all 11, P2 on 2, P21**. Two faults found by reading:

- P3 tests a living's `fits` against the covers of **every parcel in the world**, not of the household's village
  (`gate_check.py:74-76`: `parcels` is built over all nodes). A fisher in a village with no water passes if any village has water.
- M6 and M3 read a table in the gate (`GEAR_OF`, `SEASON_GEAR = {"trap in water": 6}`, `gates.py:153-155`), and the number six is
  also `livelihoods.SEEDED_TRAPS` (`:206`) and `make_nutrition_runs.SEEDED_TRAPS` (`:130`): one rule in three files.

**The use-stage prototype** (`proto/landfill/uses.py`, *checked* by reading and running on twin bays with `[wild, water]`): a
draw of one living a household from what its village's land affords and what is needed within a day, `fill`, and the gate in a
loop that bans a living the gate refuses. It took the 18 default seed-1 worlds from 0 to 16 passing their own gate
(02zzzo results §3). **That figure is the objective the draw optimised, not evidence the worlds work** (the over-fitting audit,
02zzzp §2.3, read): it scored livings by the gate's needs, exempted the farmer from bans, and was run without the water pack.
My run shows the same shape on one world:

| | Twin bays, seed 7 |
|---|---|
| gate before | refuse: P3 ×11, M6 ×11, P2 ×2, P21 |
| loop | 3 rounds, 23 s, pass |
| drew | farmer 4, basket maker 2, miller 2, hunter 2, woodsman 1 |
| banned | fisher in three villages, each because "making a gill net needs stone, and none is to be had within a day": one specialism's input bans the whole living; cord and nets in two |
| after the fill | 4 people can make wicker traps; **nobody holds one**; the file has `trap in water` on nobody |
| after load | 38 of 38 people know `trap in water` at known; M3 warns on 9 households |

The last three rows are the trap case alive in a world generated today: `fill` removes trap setting and gives traps only to
those it left as setters (`livelihoods.py:393-396, :435-436`), then the load gives trap setting back to everyone
(`seed_by_land`). The gate passes because a maker is in reach, and a village of trappers starts with no traps.

### 2.4 The trap case in the old water worlds ([[Q-100 Old water worlds|Q-100]])

*Checked* in the three files: `water/river.yaml` has 26 people, of whom 5 have `trap in water` in the file; `water/lake.yaml` 14
and 3; `water/runs.yaml` 45 and 18. None has a `skills` block, a `livelihoods` field or a `lines` block (deleted at
`write.py:467`). The research's "26, 14 and 45 knew trap in water" (research 03 Fable §6.1) is the count in the built state, where
`seed_by_land` gives it to everyone; I did not rebuild those worlds to confirm it (*inferred* from the twin bays measurement).
The intent, "a fishing household knows nets and traps", lives in a script (`specs/make_water_worlds.py:231`, `FISHER`), and the
fix (`specs/seed_water_traps.py`) rewrote five files in place from the knowledge already in them, leaving one comment line.

So **world_as_built §9 says "their statements say which households fish and trap"; today nothing does.** The statement for these
worlds has to be written (02), with that line in it, before the rebuild rule can work. §3.6 works the case through.

### 2.5 Capacity, heat and stock per unit: every model the generator and people code carry

The research says five capacity models and three heat rules. Found by reading and by grep (*checked*):

| # | Quantity | Where | What it is |
|---|---|---|---|
| C1 | food and fuel capacity | `landgen/settle.py:306-321` | the allocator: `engine/capacity.node`'s formula inverted by hand to a count of plots and wood units |
| C2 | the same | `engine/capacity.py:38-50` `node` | fields × (64 − 16) grain + forest and scrub units × 8, over the year's days; wood flow × 0.5 heat over a hearth's need × 4.5 people |
| C3 | the same, two call sites with two tolerances | `write.py:620-641` (the `capacity` check, on a `World` with no people) and `:570-583` (people as generated, `+0.2`) | C2 read twice |
| C4 | food and heat over the run, the carrying burden, the runway | `landgen/economy.py:100-131` (`run_balance`), `:133-` (`check`) | a different model: stores, crops ripening, standing wild food and milk against the run's days; C2 for the yearly part |
| C5 | capacity by level and source | `cybertron2/capacity/` (`model.analyse`; [[D4-102 Carrying capacity is measured, by level, from the engine's own rules|D4-102]]) | the full model: every source in the registry, processing, spoilage, the lean season, labour, five levels; fuel at three levels |
| C6 | a village "has room" | `peoplegen/forward.py` (the prototype's reference model; *inferred* from the report, not read) | houses a village |
| H1 | a hearth's heat a year | `engine/capacity.py:18-22` | winter's nights cold, the rest normal |
| H2 | the same | `landgen/settle.py:60-64` | H1 from the base's calendar, without a `World` |
| H3 | the same | `capacity/fuel.py:21-26` | by the calendar and the share of people whose night is cold (`cal.cold_shares`, [[D4-111 Every weather query names its place|D4-111]]) |
| H4, H5 | heat over a run | `economy.py:117-120` and its `night()` (`:189-191`) | two more inline forms of the same sum |
| S1 | plants, grass, game, quarry, seam, brine a unit of size | `landgen/vocab.py:111-125`, `write.py:31` (`RES_R`), `:108-129` | the generator's stocks |
| S2 | grass a plot | `engine/world.py:156-160` (`PHYSICS.cattle.grass_per_plot`) | the engine's default, a different number for the same thing |
| S3 | a plot's grain and seed; wild food a wood unit | `engine/capacity.py:8-9` (`PLOT`, `WILD`) | constants of C2 |
| S4 | a house's stores a mouth | `write.py:404`, `:479`; `generate.py:476`; `calibration.py:65`; `make_peoples.py:269` | five copies of two rules |
| S5 | a standing crop | `write.py:426` (`48 * size`) | |
| S6 | traps a setter | `livelihoods.py:206`, `gates.py:155`, `make_nutrition_runs.py:130` | 6, three times |
| S7 | hens a house | `engine/wild.py:27` | 6 |
| S8 | fish a unit and a km² | `make_water_worlds.py:130-131`, `make_peoples.py:273` | 06's |

**Measured on twin bays** (seed 7, `[wild, water]`): H1, H2 and H3 all give 24.0 for this world's calendar, so the three heat
rules agree here; they part when the climate scheduler is on (H3 reads it) or when a world's calendar differs from its base's
(H2 reads the base; `make_peoples.py:43` notes it, *not re-read*). The capacity models do not agree:

| Village | People | C2 food keeps | C2 share | C5 standing | C5 worked | C5 labour share (worked) | C2 heat keeps | C5 fuel, gathered | C5 fuel, cut |
|---|---|---|---|---|---|---|---|---|---|
| Northby | 9 | 13.8 | 0.65 | 9.3 (1.03) | 49.7 (5.52) | 0.09 | 55.7 | 13.5 | 59.2 |
| Southby | 7 | 12.2 | 0.57 | 7.2 (1.02) | 40.9 (5.85) | 0.09 | 55.7 | 13.5 | 59.2 |
| `s3` | 12 | 19.8 | 0.61 | 12.5 (1.04) | 72.2 (6.02) | 0.10 | 55.7 | 13.5 | 59.2 |
| `s4` | 10 | 16.8 | 0.60 | 10.5 (1.05) | 58.4 (5.84) | 0.09 | 55.7 | 13.5 | 59.2 |

The world passes its capacity check at "0.57 to 0.65 of what the land keeps" (C2), while the full model says the same land feeds
exactly its people as it stands and five to six times as many once worked. The target [[D2-161 Seed nodes below what they sustain|D2-161]] names (60 to 70% of the scarcest
flow) has no single reading in C5: that is Open question 1. `analyse` took 10.6 s for this world.

## 3. The design

### 3.1 The three stages, their order, and one ordering problem

| Stage | Owns | Reads | Variants |
|---|---|---|---|
| `holdings` | `society.json` | `places`, `features`, `climate`, `statement.society`, `statement.places`, `defs` | `tables` (today's fixed tables, for byte-identity), `ground` (sized to the ground: the default once built), `by_hand` |
| `people` | `people.json` | `society.households`, `places` (road days, place ids), `climate` (past years), `statement.society`, `defs` | `backward` (default under the working assumption), `forward` (today's, kept for old statements), `by_hand` |
| `livelihoods` | `livelihoods.json` | `society`, `people`, `places`, `ecology` (see below), `defs` | `fill` (the default), `by_hand` |

**The problem.** The proposal's order is holdings, people, livelihoods, and "a stage writes its layer once; later stages read it
and never edit it" (principle 5). But today's facts depend on each other in a ring:

- a house's beds and a household's stores follow the number of people (people before holdings);
- the people's households and their places must exist first (holdings before people);
- a forge, a smokehouse, a weir, an ox team follow the household's living (livelihoods before holdings);
- experts, keepers and gear in hand follow the capital and the people (holdings and people before livelihoods);
- which wild methods a household knows follows the wild populations (ecology before livelihoods), and the ecology follows the
  settled land (holdings before ecology).

Today the ring is cut by writing the same fact several times (§2.1) and by running the land twice. The design cuts it by
**placing each fact with the earliest stage that has what it needs**, which moves three facts:

1. **The household's living is decided with its holdings.** *Proposal says* the rows are stage 7's (`livelihoods.json`: "each
   household's rows"), and 01 follows it (`livelihoods.households.<h>.rows`). *This document recommends* the household's living
   (which rows it lives by: the intent) is drawn by `holdings` and stored in `society.json`, because capital, fields, herds, stores
   and kit all follow from it and a later stage may not edit an earlier layer. `livelihoods` keeps the realisation in persons
   (bands, experts, keepers, apprentices, what each knows, what each holds, the lines). Today's generator already does this in a
   crude form (trades by land, then the forge: `write.py:380-410`), and 01's example already has `households.<h>.trades`.
   If the integrator keeps the rows in `livelihoods.json`: `holdings` then needs a lever `capital` that `livelihoods` calls for
   each household, and every default world takes one repair round; nothing else here changes.
2. **The present population is part of the holdings layer.** Under the working assumption the present (each household's member
   slots: age, sex, role) is an input, stated or drawn by keyed draws that read nothing of the past (`peoplegen/present.py`). It is
   stored once, in `society.households.<h>.present`, and the `people` stage takes it as its pinned present. Holdings are then
   sized to real mouths and hands in one pass, and the land is never run twice. With the `forward` variant, which cannot know its
   present in advance, `present` is null, holdings are sized to the statement's planned household size, and the check
   `people.sized` asks `holdings` for the lever `resize` after the people are made: today's second pass, as a declared, recorded
   repair, with the land untouched.
3. **`livelihoods` runs after `ecology`.** *The frame's plan order* lists livelihoods before ecology. *This document recommends*
   `livelihoods` declare reads of `ecology` (the kinds present by area, the sites, the first run day) and so be planned after it;
   03's plan is a topological sort of declared reads, so this is a declaration, not a change to the orchestrator. The ecology
   reads holdings and places, not livelihoods (*checked*: `engine/wild.py:86-119` reads no person). If the order is kept as
   framed, methods by land must be read off habitat (a model change to `seed_by_land`), or become a `GenPart` of the wild pack in
   the ecology stage writing into `ecology.json`.

The resulting plan: `settlement` → `holdings` → `people` → `ecology` → `livelihoods` → `finish`.

### 3.2 Stage `holdings`

**What it decides, in order.** Each step is one or more keyed decisions (`ctx.keys`, entity = the id named).

1. **Households.** For each village in `places.json` (its `households` count: stated, or drawn by settlement), household slots
   `0..n-1`. A stated household keeps its stated name as id (01 §3.2). A drawn one takes `household:<place id>:<surname slug>`,
   the surname by `keys.order(f"{place_id}#{k}", "surname", SURNAMES)`; slots are served in `(place id, k)` order and each takes
   the first surname in its own keyed order not yet used in the world. The key is the **place id** (the stated name, or
   `place:village:<cell>`), never the display name a namer or a description gives ([[W-53 Floodplains in the generator|W-53]]). A household added to one village
   changes another's surname only on a collision; the `explored` event records the rank taken.
2. **The present** (variant `ground` and `tables` with a backward people stage): for each household, its member slots from the
   statement (`society.households.<h>.members` or `.form`) or from the mix (`society.forms`, `society.size`), by
   `peoplegen.present.household` rekeyed to `keys` (entity = household id). Stored as `present: [{slot, age_years, sex, role}]`.
3. **The living** (the intent). For each household, one core row and at most one second row from `defs.livelihoods.ROWS`:
   - stated rows are taken as given (`origin: stated`); a row whose `status` is not `built` is refused at once (the gate's P15);
   - for the rest, a village **affords** a row when its `fits` holds **in that village's reach**, tested by the source the work
     draws on and not by cover alone: a field for a farmer, grazing with grass for a herder, a water body with a stock or a run
     for a fisher (06's `ecology` is later, so the test here is the body's facts in `features.json`: a body of the kinds
     `defs` says carry fish), a brine spring or saltmarsh for a salter, rock for a mason, a mill site (a feature record from 04,
     not "any parcel on a river", the prototype's reading) for a miller;
   - each village's households are served in slot order. The first takes the village's food living (the afforded row with the
     greatest food a year from this village's ground, measured by the capacity model's sources, §3.5: not a fixed list with the
     farmer first). Each later household takes, in keyed weighted order, a row the village affords, weighted by (a) the needs it
     meets within a day that nothing yet meets (`depends.needs` of the rows already drawn, and the kit needs of §3.4), (b) the
     statement's leans, (c) the land's measure for it. No row is banned because a check refused it: a refusal is a finding with a
     reason (below);
   - a household whose core row is not a food row and which holds a field keeps `farmer` second (as the prototype; `calibrate`).
   Every draw emits `explored` with the candidates, their weights and the rank taken.
4. **Dependence.** For every need of every drawn row: met in the village, met within a day by road (`places.roads[].days`), or
   unmet. An unmet need is not repaired by default. It is written to the report as a dependence gap with the nearest place that
   could meet it and its road days (the designed scarcity of scenario_design §1; copper was 71 of 106 gaps in the prototype's 18
   worlds). Where the statement makes the need a must (`links`, or a place's `must`), it becomes a `RepairRequest` to
   `settlement` for the lever 04 offers on roads (a link of at most n days).
5. **Capital.** For each row, the holdings its specialisms and `capital.likely` name (`defs.livelihoods.HOLDINGS`): a house for
   every household; byre and ox pair, forge, mill, smokehouse, salt house, weir, oven as the row says and the ground allows (a
   weir needs a reach, a mill a mill site, a salt house the spring's parcel). Each is a building with its fittings from `defs`,
   its parcel chosen by keyed order among the parcels that allow it. `rooms` are computed with the engine's own rule
   (`buildings.seed_rooms`, moved to `defs/rules/`) and written; where the built parcel's ground cannot hold them the check
   `holdings.ground` fails with a request to `settlement` (more built ground) instead of the load quietly dropping free floor.
6. **Ground held.** Fields, meadow and pasture are dealt among the households whose rows use them, within the bounds a rule in
   `defs` sets (a household's holding in plots: `calibrate`), by keyed order; written as `holders` and as explicit `claims`
   (thing, claimant, rights, grounds `seeded`, and `plots` where a field is shared: the output of today's `FM.sync`, computed
   with the same rule and stored).
7. **Herds.** For a row that keeps beasts: heads by role sized to the grazing the household holds, from the grass the parcels
   carry and `defs`' need a head (one rule, replacing S1's and S2's two numbers), within bounds; never a bare `count`.
8. **Stores and kit.** Food stores to carry the household's present mouths to the first harvest it can bring in itself plus a
   margin that is a definition (scenario_design §4; the capacity package's `first_harvest` and `buffer_days`), firewood to the
   same day by the one heat rule, seed for each sown crop (the gate's M2), the standing crop from the field rules, hens with the
   farming pack (`defs`: S7), and the household's **kit**: the gear its rows' crafts need, per working member, from one table
   (§3.4). The kit is stored in the household's store, not in hands; who carries what is `livelihoods`'.
9. **Things, by hand only:** `things` and the monuments a statement gives.

**Variant `tables`** is today's `write.py:363-427` and `:475-479` behind the contract, with key scheme 1 and today's ids as
`legacy_id`: the proof of byte-identity (§4). It writes `living` from `TRADES` only (smith, mason, carpenter, miller, trapper, and
`farmer` for all), and no present unless the people stage is backward.

**Variant `by_hand`** reads `statement.layers.society` and fills nothing. The same checks run.

**The layer** (01 §3.8's `society.json`, with this document's additions marked `+`):

```json
{
 "households": {
  "household:northby:holt": {
   "legacy_id": "Holt", "name": "the Holts", "surname": "Holt", "place": "northby", "slot": 0, "origin": "drawn",
   "+living": [{"row": "fisher", "specialisms": ["traps_and_runs"], "origin": "stated", "by": "society.households.Holt.living"},
               {"row": "farmer", "origin": "drawn"}],
   "+present": [{"slot": 0, "age_years": 42, "sex": "m", "role": "head"}, {"slot": 1, "age_years": 38, "sex": "f", "role": "spouse"},
                {"slot": 2, "age_years": 9, "sex": "f", "role": null}],
   "+sized_for": {"mouths": 3, "working": 2},
   "+needs": [{"good": "salt", "met": "within a day", "from": "household:southby:wood"}, {"good": "copper", "met": null, "nearest": null}],
   "rules": {}}},
 "buildings": {
  "building:household:northby:holt:house": {"legacy_id": "holt_house", "name": "Holt House", "parcel": "parcel:northby:74383",
   "household": "household:northby:holt", "structure": "wattle", "size": 12,
   "fittings": {"beds": 4, "hearth": 1, "bins": 1},
   "+rooms": [{"kind": "living", "floor": 8}, {"kind": "store", "floor": 4}],
   "stock": {"grain": 24, "beans": 6, "timber": 8, "firewood": 18, "hen": 6, "wicker trap": 12, "withies": 4},
   "+stock_why": {"grain": "3 mouths to the harvest on day 5 and the margin", "wicker trap": "kit: 6 a setter, 2 setters"}}},
 "herds": {"herd:household:northby:holt:cattle": {"legacy_id": "holt_cattle", "kind": "cattle", "parcel": "parcel:northby:74055",
           "cows": 2, "oxen": 0, "bulls": 0, "young": 1, "in_milk": 1, "holder": "household:northby:holt"}},
 "holders": {"parcel:northby:74049": "household:northby:holt"},
 "fields": {"parcel:northby:74049": {"crop": {"kind": "barley", "left": 192, "ripe_day": 5}}},
 "claims": [{"thing": ["parcel", "parcel:northby:74049"], "claimant": "household:northby:holt", "rights": "all", "grounds": "seeded"},
            {"thing": ["building", "building:household:northby:holt:house"], "claimant": "household:northby:holt", "rights": "all", "grounds": "seeded"}],
 "things": [], "agreements": [],
 "lines": {}
}
```

Notes: `lines` is the forward variant's input and is written only by the variant `tables` (01 keeps it for the compile). `hands`
is not here (§3.7). `stock_why` is for the report and the reader (01's `for: report`), one phrase a good, so a store's number
can be told from a table's.

**Signatures** (03's contract; `gen/stages/holdings.py`, with the work in `gen/society/`):

```python
def households(ctx) -> dict[str, dict]: ...                      # step 1
def present(ctx, hh: dict) -> list[dict] | None: ...             # step 2; None for a forward people stage
def affords(ctx, place_id: str) -> dict[str, float]: ...         # row -> the land's measure for it in this village's reach
def draw_living(ctx, hhs, affords) -> tuple[dict, list[dict]]:   # step 3: {household: [living]}, explored events
def dependence(ctx, hhs) -> list[dict]: ...                      # step 4
def capital(ctx, hh) -> dict[str, dict]: ...                     # step 5: buildings
def kit(defs, living: list, working: int) -> dict[str, float]: ...   # step 8, shared with livelihoods (§3.4)
class Ground(Variant):  name = "ground";  def make(self, ctx) -> Made; def check(self, ctx, layer) -> list[Finding]
                        def repair(self, ctx, layer, request) -> Made | Cannot
```

**Checks** (all on every variant; kind per [[D2-180 The generator's checks in two kinds|D2-180]]):

| Check | Kind | Refuses or warns | The run gate's rule it carries |
|---|---|---|---|
| `holdings.row_built` | design | refuse (a stated row not built) | P15 |
| `holdings.living_fits` | design | refuse: a household's row does not fit **its own village's** reach, by source | P3 (and its fault, §2.3); M5 (retting water) |
| `holdings.living_any` | design | refuse: a household with people and no row | P3's first half |
| `holdings.inputs_in_reach` | design | refuse for a core craft, warn for a second: an input of a row's crafts with no source within a day (held, stored, gathered from a stock there, or made from inputs that are) | M1 |
| `holdings.seed` | design | refuse: a sown craft with no seed within a day | M2 |
| `holdings.maker_in_reach` | design | refuse for a core craft: gear a row's craft sets, with no row within a day whose crafts make it | M6 (the household half; the capable hand is `livelihoods.maker_capable`) |
| `holdings.tools_remade` | design | warn: no stone within a day | M4 |
| `holdings.weir` | design | warn: a weir's yearly withies against the willow in reach; fewer than two working members | M7, P19 |
| `holdings.village_rule` | design | warn | P18 |
| `holdings.scarce` | design | warn, or refuse if stated a must | P10, P11 |
| `holdings.ground` | design | refuse: rooms need more ground than the parcel has | (today silent: `_fit_seed_free`) |
| `holdings.food`, `holdings.heat` | design | as the statement's aim says; default warn | the `capacity` check and `economy`'s, on the one model (§3.5) |
| `holdings.runway` | design | refuse: stores do not reach the household's first own harvest | `economy`'s runway; [[Q-28 The economy check counts crops that winter will clear|Q-28]]'s failure |
| `holdings.claims_whole` | design | refuse: a building, herd or field parcel of a village with no claimant, or two `all` claims not marked as a dispute | (today made at load) |

`M1` here is tested **on the layers** by a pure function (`defs/rules/reach.py: source_within(goods, stocks, techniques, nodes)`,
the logic of `gates._source_within` on plain records), so the stage needs no `World`. The engine's admission keeps its own run of
the same rule on the loaded world at `finish`; one function, two callers.

**Levers.**

| Lever | Args | Moves | Asked by | Monotone |
|---|---|---|---|---|
| `resize` | `{household, mouths, working}` | that household's `sized_for`, house `size`, `rooms`, `fittings.beds`, food and fuel `stock`, kit | `people.sized` (forward and by-hand people) | no (it follows the people) |
| `living` | `{household, drop: row, why}` | that household's drawn `living` and everything of steps 4 to 8 that followed from it | `finish` (admission's M1 or P3 on the loaded world, where the layer check passed and the engine disagrees), `livelihoods` | yes within a build: a dropped row is not redrawn for that household |
| `capital` | `{household, kind}` | adds a building | `livelihoods.holding_worked` when by-hand people cannot work what was built (drops it), or the integrator's alternative in §3.1 | yes |
| `stores` | `{household, to_day}` | food and fuel `stock` | `holdings.runway` (self-repair), `ecology` (a later first run than assumed) | yes |

`living` never touches a row whose origin is `stated`, `by_hand` or `override`: it returns `Cannot` with that pin, and the build
refuses by name ("Holt is stated a fisher, and nothing within a day gives withies").

**Creation-record events:** `origin` for each household, building, herd and claim (batched where a whole record is drawn);
`explored` for each surname, each living (candidates, weights, rank), each capital parcel; `check`; `repair` (by the orchestrator).

### 3.3 Stage `people`

**Interface.** In: the households with their place ids and, where given, their present (`society.households`); road days between
places and any named off-map place (`places.json`: 04 must mark an off-map node as such); the climate's past hard years
(`climate.json`, 04; if absent, the stage draws them by key, tags them `drawn`, and reports that the people's hard years are not
the world's); the statement's `society` part (pins: members, forms, founding years, span, off place, a feud); `defs` (life
stages, lifespan, the demographic tables). Out: `people.json`. It reads no building, no herd, no parcel and no name of a place.

**Variants.**

| Variant | Present | Past | Kin between villages | Search |
|---|---|---|---|---|
| `backward` | read from `society.households.<h>.present` | built backward as keyed decisions (`peoplegen.genealogy`, on `gen/decide.py`, 03's O17), weighted by the forward demographic tables | yes: one marriage market by road days | conflict-directed backjumping; refuses only a pin, by name |
| `forward` | made by the simulation | `simulate` forward from founding couples | none (and an unnamed "Ashby") | today's tries (`generate.py:238-262`), each logged as an `explored` candidate (03 §3.10 rule 3); the place stream keyed by place id, which is today's name while `legacy_id` holds |
| `by_hand` | `statement.layers.people` | as given; a person with no past gets none | as given | none |

The choice is `Stage.choose`: `statement.society.build` if stated, else `backward`. It leaves the engine (today
`generate.py:205-207` imports `peoplegen`).

**History span.** `statement.society.span_years`, default 80 ([[WV-2 The backward family-tree build bridged into world generation as an…|WV-2]]'s default taken; [[Q-45 The generation redesign|Q-45]] asks 80 or 200). A village's founding
year is a decision inside the span, or pinned (`society.found`). Years become days by `defs/rules/life.to_days` ([[D2-153 The lifespan is a world setting that scales every part of a life|D2-153]]), and a
hard year is one of the climate's past **world winters**, so an elder's "hard winters you remember" can render ([[L-182 The elders' line|L-182]]).

**Off-map people.** Only from a place the world names (`society.off`, a node 04 marks off-map, or a bare name with `off_days`):
generation_redesign's open question 4, taken as [[WV-2 The backward family-tree build bridged into world generation as an…|WV-2]] took it. The forward variant's "Ashby" stays only in the forward variant.

**Ids.** A living person: `person:<household id>:<given name slug>` (01). The given name is drawn by
`keys.order(f"{household id}#{slot}", "given name", pool)` taking the first not in use in the world, in a fixed order of persons
(the living by household id and slot, then the dead by birth), as `peoplegen/world.py:163-181` does today. A dead or departed
person, who has no household now, takes `person:<line id>:<given name slug>`, where the line id is the id of the household that
carries the line's surname today, or `line:<surname slug>` for a line that died out. *01 leaves the dead without ids in format 1*
(names in `tree` and `history`); this document adds `id` to each `tree` record and `who_ids` to each event beside the names, so
nothing new refers to a person by a bare name. Given names stay unique in the world while the engine keys people by name
(`World.s["people"][name]`, and `legacy_id` is that name): the rule can relax only with format 2.

**How a person's past is stored: dated events, once.** Today the past is stored as finished sentences in each person's
`memories` and as a `history` list of text. The design stores **events** and derives the sentences.

```json
{
 "made": {"variant": "backward", "seed": 7, "span_years": 80, "decisions": 412, "backjumps": 0, "off": "kingsmarket"},
 "persons": {
  "person:household:northby:holt:lucas": {"legacy_id": "Lucas", "name": "Lucas", "household": "household:northby:holt", "slot": 0,
   "born": -1512, "stage": "adult", "sex": "m", "role": "head", "parents": ["person:household:northby:holt:odo", "person:line:fenn:maud"],
   "partner": "person:household:northby:holt:thomasin", "born_line": "Holt", "origin_place": null,
   "+frailty": 0.0412, "+attack": 1.02, "+defence": 0.97, "+messages": 3,
   "relations": {"person:household:northby:holt:thomasin": "your wife"}}},
 "tree": [{"+id": "person:household:northby:holt:odo", "name": "Odo", "sex": "m", "born": -2990, "died": -410, "cause": "the hard winter",
           "parents": [], "partner": "Maud", "line": "Holt", "origin": null, "children": ["Lucas"], "left": null}],
 "+events": [
  {"id": "ev:founding:northby", "day": -2560, "kind": "founding", "place": "northby", "who_ids": ["person:household:northby:holt:odo", "person:line:fenn:maud"], "origin": "drawn"},
  {"id": "ev:marriage:person:household:northby:holt:lucas", "day": -1010, "kind": "marriage", "place": "northby", "who_ids": ["…lucas", "…thomasin"], "from_place": "southby"},
  {"id": "ev:winter:-410", "day": -410, "kind": "hard_winter", "place": null, "who_ids": [], "climate_year": -13},
  {"id": "ev:death:person:household:northby:holt:odo", "day": -410, "kind": "death", "place": "northby", "who_ids": ["…odo"], "cause": "the hard winter"},
  {"id": "ev:left:person:line:holt:wat", "day": -300, "kind": "left", "place": "northby", "who_ids": ["…wat"], "to_place": "kingsmarket"}],
 "+ties": [
  {"kind": "feud", "between": ["…lucas", "person:household:northby:reed:hamo"], "since_day": -230, "over": {"parcel": "parcel:northby:74049"}, "origin": "drawn"},
  {"kind": "debt", "from": "…hamo", "to": "…lucas", "item": "grain", "qty": 2, "since_day": -20},
  {"kind": "friend", "between": ["…", "…"]}, {"kind": "courted", "by": "…", "whom": "…"}],
 "history": [{"text": "Odo and Maud came to Northby and built its first house", "who": ["Odo", "Maud"], "day": -2560}]
}
```

- **Event kinds:** `founding`, `birth` (only for the dead and the departed: a living person's birth is `born`), `marriage`,
  `death`, `left`, `came`, `hard_winter`, `split` (a son's household founded from his father's: the backward build's `bud`).
  Each has a day, a place id and person ids; text is not stored in an event.
- `history` (01's field, today's shape) is **rendered** from `events` by one function and kept only for the compile and for
  `founders.py`'s readers until they read events.
- **`ties`** are the social facts today written as phrases appended to `relations` and as side effects: the feud's second claim on
  a field (`generate.py:349-351`) and the debts' agreements (`:365-369`). *Differs from 01*, which holds `claims` and `agreements`
  only in `society.json`: a claim or agreement that exists because of a tie between persons cannot be written by `holdings`, which
  runs before there are persons. The tie is stored here; the compile writes the claim and the agreement into `world.yaml` from it
  (a derivation), and the engine's load does the same at format 2.
- **`frailty`, `attack`, `defence`, `messages`** are drawn at load today (`world.py:318-320, :389`), keyed by name. They are
  facts of a person at day 0, so the people stage writes them, keyed by person id. Until format 2 the load keeps drawing them
  (byte-identity); the stage writes the same values so 06's new load can be checked against the old.
- **`model` is not written** by any variant but `forward` under `tables` (01's transitional field). The cast is a run setting.
- **Memories are not in `people.json`.** *Differs from 01* (`persons.<p>.memories`): what a person remembers of the events is
  what that person knows, so it is rendered by the knowledge part of `livelihoods` (§3.4 step 7). In format 1 the compile needs
  the strings; they are in `livelihoods.json` and the compile takes them from there.

**Algorithm, variant `backward`** (the prototype's order, `REPORT.md` "For the build"):

1. Read the present; give each slot its person id and name.
2. Decisions, each `gen/decide.Decision` with keyed weighted candidates: foundings (a village's year); pairings (who in a
   household is married to whom, inferred from ages and roles; a member who does not fit is read as a grandchild, a nephew taken
   in, a lodger, never rejected); parents, newest births first (an existing couple, here or in another village by road days; a new
   couple; one living parent and a dead spouse; a couple at the named off-map place; "came from outside the record" before the
   village's founding); the other spouse's age; deaths (after the last child, in a hard year where it fits); the children not
   living now and their fates.
3. `solve`; on `Unsat` the stage returns a refusal naming the pins.
4. Lines: the living belong to their household's line; everyone is born into the father's line; a line with no living household
   takes a keyed old surname (`peoplegen/world.py:117-159`).
5. Heads (a pinned head, else the eldest adult man under 60, else the eldest adult); kin terms from the tree
   (`defs/rules/life.kin`); the ties, each a keyed decision (a feud between two heads who are not kin, over a field one holds if
   any; debts; friendships; an old love), each recorded `explored`.
6. Events written from the decisions; `history` rendered.

**Checks.**

| Check | Kind | Level |
|---|---|---|
| `people.tree_sound`: a mother 15 to 47 and a father 16 to 72 at each birth, both alive at it; births a year apart; no wedding after a spouse's death; no spouses sharing a parent or grandparent; the dead absent now (`peoplegen/evaluate.check`'s list; the ages are `defs` demographic tables) | design | refuse |
| `people.present_kept`: the living equal `society.present`, slot for slot | design | refuse (a bug or a hand layer that contradicts its society) |
| `people.sized`: each household's mouths and working members equal `society.sized_for` | design | repair request to `holdings/resize`; refuse on `Cannot` |
| `people.heads`: every household with an adult has exactly one head, an adult or elder | design | refuse |
| `people.working`: each household has a member of working age (the old `min_adults`) | design | warn; refuse if the household's living is stated |
| `people.places_exist`: every place an event or an origin names is a place of the world or its declared off-map place | design | refuse (today: "Ashby") |
| `people.unlikely`: where a pin forced a past the forward model scores below a quantile of its own distribution (a mother of nine living children) | design | report, with the pin |
| `people.succession`: households with no heir of age | design | warn (`economy`'s `succession` today) |
| `people.cast`: none | | the cast's checks (P16, P17) are the run's, at admission, on the run's settings |

**Levers.** `head` (`{household}`: choose another head; asked by `livelihoods` when a stated keeper must be the head) and
nothing else. The people are not resized to fit the land: a world whose people do not fit is reported by `holdings.food`, and
the levers that close the gap are holdings' and settlement's (generation_redesign §4.4: "nothing is stretched past its bounds").

**Creation-record events:** `explored` for every decision class as a summary (candidates considered, rank taken; the backward
build makes hundreds, so per-decision lines are written only for foundings, pairings that were reinterpreted, ties, and any
decision that backjumped); `origin` for each pinned member; `check`.

### 3.4 Stage `livelihoods` (with knowledge)

**What it decides, in order.**

1. **Bands, experts, apprentices** per household from its `living`, its people and its capital: `fill`'s steps (`livelihoods.py`
   `:279-350`) unchanged in rule, on plain records, keyed by `ctx.keys` with entity = person id.
2. **What each person knows of work:** the row's broad band, the capable band, a specialism, a second living's crafts, with
   levels and keyed skills; crafts carried by marriage from the birth line (`born_line`: the gate's "carried" case, [[DV-2 A craft a person brought by marriage from their birth house|DV-2]]), written
   with `source: "carried"` so admission need not infer it.
3. **Keepers:** each holding's keeper (`buildings.<b>.keeper` today; here `livelihoods.keepers: {building or ref: person}`, since
   `livelihoods` may not write `society.json`).
4. **Methods by land** (the wild pack's part; today `methods.seed_by_land` at load): for each household, the take methods whose
   main kinds are present in its village's home area or ring (`ecology.json`) on ground of a cover it is worked on, and the
   sites' methods; each member's starting familiarity with those kinds. A method row that sets gear is known by the land only if
   `defs` says so: today `NOT_BY_LAND = ("gill net", "set line")` (`methods.py:203`); under [[QV-10 Whether every person is meant to set wicker traps at known once a…|QV-10]]'s recommendation `trap in
   water` joins that tuple and is known by living only. The working assumption keeps it known by land.
5. **Known somewhere** ([[D2-129 Dibbling at least one person in the whole world knows it by default|D2-129]]): each `KNOWN_SOMEWHERE` craft nobody knows goes to one keyed adult whose trade fits (today at
   load, `knowledge.py:138-156`).
6. **Hands: who carries which gear.** From the household's kit (in its store, §3.2 step 8) to persons, by the **kit rule**, one
   table in `defs` that the engine's verbs also read:

   ```python
   # defs/tables/kit.py  (today split between gates.GEAR_OF, gates.SEASON_GEAR, livelihoods.SEEDED_TRAPS and the verbs)
   KIT = {"trap in water": {"item": "wicker trap", "made_by": "wicker trap", "a_setter": 6, "levels": ("capable", "known"), "stages": ("adult", "elder")},
          "gill net":      {"item": "gill net",    "made_by": "gill net",    "a_setter": 1, "to": "the weir's expert"},
          "angle":         {"item": "hand line",   "made_by": "hand line",   "a_setter": 1, "rows": ("fisher",)},
          "snare":         {"item": "snare",       "made_by": "snare",       "a_setter": 0}}
   ```

   A person takes a kit item into their hands when they know the technique at one of the row's levels **and the household's
   living includes a row whose crafts name the technique**. Knowing a method by the land alone gives knowledge, not gear: so
   "every person knows trap setting" does not put six traps in every hand, and a household that lives by traps starts with them.
   Each person also takes the working tools their row's crafts use (one a worker, the head first: today `lines.tools`).
7. **What each person knows of kin, places, ways and the past**, as a generated layer (README §4: "what the agents know is itself
   a generated layer"):
   - **kin:** for each person, the people they know of and what they know: the kin term, where that person lives (place and
     house), alive or dead. Today computed at load from `relations` for the living only (`perceive.py:60-66`). Rule: all kin the
     tree gives within the degrees `kin` names, living anywhere in the world or at the off-map place; every member of one's own
     village's households ([[D2-349 Founders' seeded lines about other households follow where they live…|D2-349]]: by place and acquaintance);
   - **places:** the places one knows of at day 0: one's own; every explored place by road within the reach `defs` sets;
     any place where known kin live; an unexplored wild place only for the households whose living uses it, else one or two keyed
     adults a village (`_seed_ways`' rule, [[D2-187 What each settlement knows at the start|D2-187]]); the place one was born in;
   - **ways:** hidden road ends known to one or two grown people of the village, those whose living ranges furthest first;
   - **the past:** each person's `memories`, rendered from `people.events` and `people.ties` by that person's age at each event
     and kinship to those in it (`spec_from_tree`'s rules at `:312-336`, as a renderer over events); `aim` and `concerns`; the
     neighbours' crafts one has seen (one's own village only: `fill`'s rule, not `spec_from_tree`'s whole-world one);
   - **beasts:** the household's herds as known (`perceive.py:68-71`).
8. **The founders' lines** (`founders.py` moved to `gen/livelihoods/founders.py`, 03's table): rendered from the layers, capped,
   written as `kept`. The cap's known fault (21 lines let through: 02zzzo §3.4) is fixed here, with the check below.

**The layer** (01 §3.8's `livelihoods.json`; additions `+`):

```json
{
 "households": {"household:northby:holt": {"experts": {"traps_and_runs": "person:household:northby:holt:lucas"},
                "+bands": {"person:household:northby:holt:lucas": "expert", "person:household:northby:holt:thomasin": "capable"},
                "+apprentices": {}, "+second_hands": []}},
 "+keepers": {"building:household:northby:holt:smokehouse": "person:household:northby:holt:thomasin", "field:parcel:northby:74049": "person:household:northby:holt:lucas"},
 "methods": {"household:northby:holt": ["stalk", "den work", "trap in water"]},
 "persons": {"person:household:northby:holt:lucas": {
   "knows": {"trap in water": {"level": "known", "skill": 1.31, "source": "living"}, "wicker trap": {"level": "known", "skill": 1.2, "source": "living"},
             "stalk": {"level": "known", "skill": 0.6, "source": "land"}},
   "aware_of": {"mill": "you have seen the Woods at it all your life"},
   "+hands": {"wicker trap": 6, "crude tool": 1, "coin": 2},
   "+kin": {"person:household:southby:wood:avice": {"rel": "your sister", "place": "southby", "house": "building:household:southby:wood:house", "alive": true}},
   "places": ["northby", "southby", "place:wild:60518"], "ways": [],
   "+familiar": {"eel": 0.6}, "+memories": ["Your father Odo died 13 winters ago (the hard winter)."],
   "concerns": ["water"], "trade": "fishing", "aim": "See the Holt household through the winter, fed and warm.",
   "livelihood": "You live by fishing, and you are best at the traps and the runs.", "livelihoods": ["fisher", "farmer"],
   "crafts_first": ["fish by hand", "angle"], "specialism": "traps_and_runs", "apprentice": null, "band": "expert",
   "kept": [{"text": "…", "source": "family lore", "id": "FI6"}]}}
}
```

01's `households.<h>.rows` is not written (it is `society.households.<h>.living`: §3.1). `livelihoods` on a person stays as a
derived copy for the engine's reader in format 1.

**Signatures** (`gen/stages/livelihoods.py`; the work in `gen/livelihoods/`):

```python
def bands(defs, living, members, holds, keys) -> dict: ...                 # step 1: {bands, experts, apprentices, second_hands}
def knows(defs, living, bands, person, keys) -> dict[str, dict]: ...       # step 2
def methods_by_land(defs, ecology_view, places_view, household) -> list[str]: ...   # step 4 (the wild pack's GenPart)
def hands(defs, kit_in_store, living, knows_by_person) -> dict[str, dict]: # step 6: the kit rule
def knowledge(ctx, person_id) -> dict: ...                                  # step 7: kin, places, ways, memories
def render_memories(defs, events, ties, tree, person) -> list[str]: ...
class Fill(Variant): name = "fill"; make / check / repair as 03
```

`methods_by_land` is declared as a `GenPart` (`wild.methods_known`, `requires=("wild",)`, section `livelihoods.methods` and the
`source: "land"` entries of `knows`), so a world without the wild pack differs only by that section (03 §3.5).

**Checks.**

| Check | Kind | Level | The run gate's rule |
|---|---|---|---|
| `livelihoods.holding_worked`: each holding's working craft known at capable or above in its household | design | self-repair (`band_up`), else refuse | P1 |
| `livelihoods.keeper`: each holding has a keeper with a holding line | design | refuse | P2 |
| `livelihoods.apprentice`: an apprentice's specialism is held by an expert of the household | design | refuse | P8 |
| `livelihoods.experts`: no two experts in one specialism; the number the size rule gives | design | warn | P12, P13 |
| `livelihoods.maker_capable`: for gear a household's core craft sets, someone within a day is capable of making it | design | request to `holdings/living` only if no drawn row in reach makes it; else self-repair (`band_up` of a member of the making household); else refuse | M6 |
| `livelihoods.kit_in_hand`: every person the kit rule entitles holds the kit, and the household's store held enough for them | design | refuse (a bug, or a hand layer) | M3's cause: a setter without traps at the first run |
| `livelihoods.lines`: at most 20 lines and 40 words a line; a head has the three management lines; no line names a price, a score or a grade unless pinned and tagged | design | refuse | P5, P6, P14, P20 |
| `livelihoods.lessons` | design | warn | P7 |
| `livelihoods.known_somewhere` | design | refuse if a `KNOWN_SOMEWHERE` craft is known to nobody after step 5 | (today at load) |
| `livelihoods.knows_real`: every technique, place, person and building named in a person's knowledge exists in `defs` or the layers | design | refuse | (the load drops unknown crafts silently: `knowledge.py:123`) |

**Levers.** `band_up` (`{person, row}`: raise one member to capable; moves that person's band and knows; today `fill` does it
silently, `:333-336`); `keeper` (`{holding, person}`); `lines_cap` (drop by the declared order). All monotone.

**Creation-record events:** `explored` for experts and keepers where more than one member could be chosen, for each
`known somewhere` recipient and each way's knowers; `origin` for stated pins (`society.persons.<p>.band`); `repair` for each
`band_up`, with the holding that needed it.

### 3.5 One capacity model, one heat rule, one stock per unit

**What survives** ([[D4-102 Carrying capacity is measured, by level, from the engine's own rules|D4-102]]; world_as_built principle 8):

| Quantity | Survives | Goes | Note |
|---|---|---|---|
| food capacity | C5, `capacity.analyse` and its source registry, on `defs.rules` and a `WorldView` (03's O15) | C1 (the allocator's inverse), C2 (`engine/capacity.node`), C3 (its two call sites), and the yearly half of C4 | C2's `wood_flow` is a rule C5 already calls and moves to `defs/rules/` with it |
| food and heat over a run | C5's `run_horizon`, `first_harvest`, `buffer_days` | C4's `run_balance` | C4's burden and runway checks are kept as checks, re-based on C5's numbers |
| village "room" | the present is an input; no model | C6 stays inside the prototype's reference model only | |
| a hearth's heat a year | **H3**, `capacity/fuel.hearth_heat` | H1, H2, H4, H5 | *03 says* `engine/capacity.py`'s `hearth_heat` becomes "the one heat rule" in `defs/rules/keep.py`. *This document recommends* H3, because it reads where the people are and the calendar's cold nights ([[D4-111 Every weather query names its place|D4-111]]) and gives H1's number when every winter night is cold (24.0 for all three on twin bays). The engine's run-time heat need is its own process and is not one of these |
| stock a unit of size | one table in `defs` per stock, with the unit conversion from SI declared ([[W-96 Space unified everywhere|W-96]]) | S1's and S2's separate grass numbers; S3 | plants, game and fish are 06's (the ecology stage); grass, quarry, seam and brine are read by holdings |
| stores a mouth, a standing crop | computed in `holdings` step 8 from `first_harvest` and the field rules | S4's five copies, S5 | |
| kit a setter | `defs/tables/kit.py` (§3.4) | S6's three copies | |
| hens a house | `defs` (farming's table) | S7 at load | |

**How the three stages use it.**

- `holdings`: `affords` ranks a village's rows by `capacity.sources` on that village's parcels (what each source yields from this
  ground); `holdings.food` and `holdings.heat` report, for each village and the region, people supported at each level and the
  labour share, against the present mouths; `holdings.runway` uses `first_harvest`.
- `people` (`backward`): nothing yet. The demography reading food a head (generation_redesign §4.3) is not designed here (Open
  question 6).
- `livelihoods`: nothing of capacity; the kit rule only.
- `finish`: `capacity.analyse` once on the whole world for the report's measures (10.6 s on twin bays: once a build, not once a
  repair round; inside rounds `holdings` calls it per village on the villages a repair touched).

**The transition** follows 03 (O15): until 06 makes the day-0 stocks in stages, `capacity` needs an engine `World`, so the
variant `tables` keeps today's three `World` builds on the import allow-list, and the variant `ground` is not switched on by
default before `BuiltWorldView` exists.

**What the aims are held against.** No bound here is a constant chosen for a world. `holdings.food` and `holdings.heat` compare
with (a) the statement's aim where one is stated, with its word's tolerance ([[QV-8 Whether a place is stated by its livelihoods|QV-8]]), or (b) the definitions `defs` carries from
decisions: [[D2-161 Seed nodes below what they sustain|D2-161]] (seeded at 60 to 70% of the scarcest flow) and scenario_design §4 (capacity at least 1.25 times demand;
subsistence at most 30% of actions). Which level of C5 those are read at is not decided (Open question 1): the measurement in
§2.5 shows the answer changes the verdict (1.03 standing, 5.5 worked, labour 0.09). Until it is, both checks **report and never
refuse**, and say so.

### 3.6 Intent, consequence and the rebuild rule, worked through for traps

**The rule** (world_as_built principle 6, made mechanical):

1. **Intent** is a fact whose origin is `stated`, `by_hand` or `override`, or a `drawn` choice among alternatives that an author
   could have stated: a household's `living`, its `present`, a pinned founding. It is stored where it is decided (`society.json`,
   and verbatim in `statement.yaml`).
2. **Consequence** is a fact a rule in `defs` or in a stage computes from intent and upstream layers: who is the expert, what
   each knows, the kit in the store, the traps in a hand, a keeper, a line of lore. Every consequence is recomputed on every
   build. A consequence is never read back as intent: no stage and no migration may infer a household's living from the crafts
   or gear its people hold.
3. A consequence edited by hand is an override on its field (02), so it carries origin `override`, is applied after `make` and
   before `check`, and is checked like any other fact; if the rules make it impossible, the build refuses by name.
4. **When the engine's rules change, the definitions hash changes** (the kit table, a row's crafts, a technique's inputs are
   all in `defs`). A built world's admission stamp is then stale; the engine re-admits at a run's start (03 §3.16) and refuses if
   the world no longer works; the durable answer is `gen build` on the kept statement, which gives a new world with a new id. Old
   runs keep the old world by hash.

**The case.** [[W-98 Build stage 2, taking and making|W-98]] (23 Nov) made setting a trap lay wicker traps from the hands and made the traps a craft.

| | As it happened | Under this design |
|---|---|---|
| where the intent was | in `make_water_worlds.py:231` (`FISHER`), not in any world | `society.households.<h>.living: [{row: fisher}]` in the statement and in `society.json` |
| what the engine change was | a verb's requirement and a new technique, in code | a row added to `defs/tables/kit.py` (`trap in water` → `wicker trap`, 6 a setter) and `wicker trap` in the fisher's capable band: a definitions change, so a new definitions hash |
| what an old world did | loaded silently; trapping refused all run; the gate's refusal was not a run's refusal until e69a8979 | its manifest names the old definitions hash; at a run's start `stamp_ok` fails, `admit` runs under the new rules and refuses on `M6` and `kit` (no maker, no traps) |
| the fix | `seed_water_traps.py` rewrote five files from the knowledge already in them (inferring intent from consequence) | `gen build water/river` from the statement: `holdings` step 8 puts 6 traps a setter and withies in each fishing household's store; `livelihoods` step 2 gives the capable band `wicker trap`, step 6 puts the traps in the setters' hands; `holdings.maker_in_reach` holds by construction, since a fisher's own capable band makes traps |
| the record | one comment line in each file | a new world id; the attempts log; `creation.jsonl` with `origin: stated` on the living and no `repair` |
| old runs | replay against a file that has since been rewritten in place | keep their world by hash |

**What the case needs that does not exist:** a statement for each of the five water worlds saying which households fish (02's
conversion of `make_water_worlds.py`; P16 below). Their built worlds will differ from the committed files in more than traps
(the people are redrawn under the same keys only while the `forward` variant and key scheme 1 are kept): the rebuild is a new
world, and tests pinned to the old layout are re-pinned once, as on 17 Nov (README §2, "identity is positional").

**The same rule covers the live fault of §2.3** (nobody holds a trap in a freshly generated world): the kit follows the living,
knowledge by the land gives no kit, and `livelihoods.kit_in_hand` refuses a world where a trapping household starts without
traps, whatever the load would add.

### 3.7 Where this document differs from 01 and 03 (collected)

| # | 01 or 03 says | This document | Why |
|---|---|---|---|
| 1 | `livelihoods.households.<h>.rows` (01 §3.8) | `society.households.<h>.living` (with specialisms and origin), replacing `trades` | capital, ground, herds, stores and kit follow from it (§3.1) |
| 2 | `society.hands` keyed by person (01) | `livelihoods.persons.<p>.hands`; the household's kit in its store in `society.json` | `holdings` runs before persons exist; who carries a trap follows the band |
| 3 | `people.persons.<p>.memories` (01) | `livelihoods.persons.<p>.memories`, rendered from `people.events` | a memory is knowledge; the event is the fact |
| 4 | `claims`, `agreements` only in `society.json` (01) | a feud's second claim and a debt's agreement are `people.ties`; the compile and the load derive the claim and agreement | they depend on persons |
| 5 | the dead have no id in format 1 (01) | `tree[].id`, `events[].who_ids` added beside the names | nothing new should refer by bare name |
| 6 | a building's `keeper` is a building field (01) | `livelihoods.keepers` | `livelihoods` may not write `society.json` |
| 7 | new fields | `society.households.<h>.present`, `.sized_for`, `.needs`, `.slot`, `.surname`; `buildings.<b>.rooms` always written, `.stock_why`; `people.events`, `.ties`, `persons.<p>.frailty/attack/defence/messages/slot/origin_place`; `livelihoods.households.<h>.bands/apprentices/second_hands`, `persons.<p>.kin/familiar`, `knows.<t>.source` | §3.2 to §3.4 |
| 8 | building and herd ids `building:<household or place>:<what>` (01) | unchanged; with a drawn household the parent is the whole household id (`building:household:northby:holt:house`) | 01's rule applied; noted because it is long |
| 9 | the one heat rule is `engine/capacity.hearth_heat` (03 §3.12) | `capacity/fuel.hearth_heat` | §3.5 |
| 10 | plan order livelihoods before ecology (the frame) | ecology before livelihoods | methods by land, the lines and the first run read the ecology (§3.1) |
| 11 | `finish` attaches a request to `livelihoods` for P3 (03 §3.16) | to `holdings/living`; and most gate rules are checked at their own stage first (§3.2, §3.4), so `finish` is a second reading, not the first | the living is holdings' |

### 3.8 What leaves the engine, and what it keeps

| Today in the engine | Goes to | The engine keeps |
|---|---|---|
| `generate.py`: `Tree`, `simulate`, `tree_forward`, `build`, `spec_from_tree` | `gen/people/forward.py` and `gen/people/write.py` (03's table); `spec_from_tree` is split along §3.3 and §3.4: heads, kin, ties, events to `people`; crafts, tools, aims, memories to `livelihoods`; beds and stores to `holdings`; the cast to the run | `to_days`, `born_day`, `stage`, `winters`, `kin`, and the name pools `MALE`, `FEMALE` in `defs/rules/life.py` and `defs/tables/names.py`: `p_born` names a child in a run and tells its kin |
| `livelihoods.py`: `fill`, `livelihood_line`, `keyed` | `gen/livelihoods/fill.py` | `ROWS`, `HOLDINGS`, the size rule in `defs/livelihoods.py`; nothing at run time reads `fill` |
| `founders.py` | `gen/livelihoods/founders.py` | nothing |
| `knowledge.seed_world`; the mason's `wall` shim | `livelihoods` step 5; the shim becomes a recorded migration for worlds still in use (world_as_built §7) | `knowledge.seed` as a read of `knows` (it must refuse an unknown technique instead of dropping it) |
| `perceive.seed_knowledge`'s computing of kin, known places, ways, beasts | `livelihoods` step 7 | `perceive.seed` as a read; the same functions at run time when a person learns of a place or a birth |
| `wild.methods.seed_by_land`, the `hunt` copy | `livelihoods` step 4 | the methods' run-time code |
| `World.__init__`: claims from `holder:`, `FM.sync`, house claims, the default head, `_fit_seed_free`, default herd roles, hens, frailty and the other person draws | `holdings` steps 5 to 8; `people` | format conversion only: `seed_rooms` when a hand layer gives fittings and no rooms (through `holdings.by_hand`, at build, not at load) |
| `landgen/gate_check.py`, `gates.py` | `engine/admission/` (03) | all of it; plus the pure rules it shares with the stages in `defs/rules/` (`reach.source_within`, the kit rule) |

Each move keeps to [[D2-244 The engine's reworking into feature packages|D2-244]]'s seams: livelihoods, holdings and the founders' knowledge are already written as feature units with
their data listed together; the generation half of each goes to `gen/` whole and the data to `defs/`.

## 4. From today to the design

"Identical" as in 03 §4: the compiled `world.yaml`, cells and report byte-equal for the golden statements under 16 hash seeds.

| # | Step | Identical? | If not, what changes and how it is shown |
|---|---|---|---|
| 1 | The three stages as wrappers (03's step 5): `holdings` = variant `tables` cut from `write.py:363-427, :475-479`; `people` = `forward` or `backward` by `Stage.choose`; `livelihoods` = an empty `fill` (no rows) plus `_seed_ways`. The two passes stay inside the wrapper, sharing the land by cache | Yes | |
| 2 | The pure rules lifted to `defs/rules/`: `reach.source_within`, `kit`, `life.kin` and dates, `seed_rooms`, the claim split of `FM.sync`; the engine and the gate call them | Yes | the gate's findings on every golden and hand-made world equal before and after |
| 3 | The gate's faults fixed in `engine/admission`: P3 by village; `GEAR_OF` and `SEASON_GEAR` read from `defs/tables/kit.py` | World files: yes. Gate verdicts: **no** for a world whose living fits only another village's land | each newly refused world is listed as a finding ([[DV-4 A failed check is evidence|DV-4]]), not waived |
| 4 | `spec_from_tree` split three ways behind one function that still returns today's dict; `people.events` and `ties` written beside `history` | Yes (new fields are not compiled) | |
| 5 | `livelihoods` stage runs `fill` for every world whose statement gives livings (03's step 7); the kit rule replaces `fill`'s gear block; the knowledge of §3.4 step 7 written beside what the load computes, and compared with it | Yes for statements with no livings; **no** for Eelmouth and any statement with `skills` only where the kit rule differs from `fill`'s (a trapper by the land no longer gets traps unless the living says so) | per person, hands before and after; one release line |
| 6 | The living draw (`holdings` step 3 and 4) on by default for a statement with no livings | **No**: every generated world gains livings, capital and kit, and passes or is refused at admission by name | a range report (03 §3.10) over the 18 configurations × 3 seeds **with the water pack on**: livings drawn, needs unmet, admission verdicts, before and after; read against the held-out statements of §5, not against the count of passes |
| 7 | The present in `society.json`; the backward variant the default; the second pass removed | **No**: different people in every generated world (kin between villages, no Ashby), one land build | release bump; the population statistics of `peoplegen/calibration.py` before and after; old statements may pin `society.build: forward` to keep their people |
| 8 | Variant `ground`: capital, ground, herds, stores from the living and the one capacity model (needs 03's O15 and 06's stocks) | **No** | per world, C2's numbers beside C5's as in §2.5; the checks report only until Open question 1 is answered |
| 9 | Key scheme 2 for the three stages, each with its own step above (surnames with step 6, people with step 7) | No, by design | with those releases; never as a change of its own |
| 10 | The load stops making society facts (06's load; format 2): claims, rooms, hens, heads, person draws, knowledge of kin and places, methods by land | State: equal to the old state with ids mapped, by 01's F-14 test, **except** hens and methods where a pack changed between build and run: then the world is stale by its definitions and is rebuilt | 01's map `legacy_id -> id` |
| 11 | The water worlds rebuilt from statements; `seed_water_traps.py` and the trap half of `make_nutrition_runs.py` retired | No: new worlds, new ids | §3.6; tests on the old layouts re-pinned once and listed |

Steps 1 to 4 need no decision. Steps 5 and 6 need [[QV-8 Whether a place is stated by its livelihoods|QV-8]] and [[QV-10 Whether every person is meant to set wicker traps at known once a…|QV-10]]; 7 needs [[Q-45 The generation redesign|Q-45]]; 8 needs Open question 1 and O15; 10 and 11 need
[[QV-12 The generator redesign's ten decisions|QV-12]]'s decisions 1 and 2.

## 5. Tests and acceptance

Written before the build (failures_as_evidence.md). No number below is chosen so that a world passes; where a bound appears it is
a definition with its decision, or a count of cases.

**Worlds and seeds.** Golden: the four generated statements, Eelmouth's statement, one water world's statement, one hand-made
world (Wenbridge). **Held out:** the five statements under `tests/statements/heldout/` (03 §5), written by someone other than the
stage's author and not run while a stage is developed; and, for the living draw, the 18 configurations on seeds 4 and 5 (the
prototype saw seeds 1 to 3). A held-out refusal is a finding sent to the stage's owner with its attempts line.

| Test | Passes when |
|---|---|
| `test_society_identity` | steps 1, 2 and 4: compiled worlds byte-identical to `write.generate`'s on the golden statements under 16 hash seeds, forward and backward |
| `test_holdings_ids` | adding a household to one village changes no other village's household ids, buildings, herds or draws, except a surname collision, which the test reports by name; renaming a place's **display name** changes nothing but that name ([[W-53 Floodplains in the generator|W-53]]) |
| `test_holdings_one_pass` | with the backward variant the land layer is built once (one cache entry) and `people.sized` holds without a repair; with the forward variant exactly the households whose size differs are resized, each by one `repair` event, and the land's hash does not move |
| `test_living_fits_by_source` | a village with water but no fish-carrying body is not afforded `fisher`; one with a mill-site feature is afforded `miller` and one merely on a river is not; `living_fits` reads only the village's own reach (the P3 fault as a regression test) |
| `test_living_no_ban` | the draw has no code path that removes a row because a later check refused it: a stub check refusing a drawn row yields a `living` repair with the check's reason in the record, and a stated row yields `Cannot` naming the pin |
| `test_dependence_reported` | every need of every drawn row appears in `needs` as met in place, met within a day (naming who), or unmet (naming the nearest); none is dropped; a `links` must becomes a request to `settlement` |
| `test_people_backward` | `people.tree_sound` on every golden and held-out statement; every pinned member, form count and founding year exact; an impossible pin (a child older than its village's pinned founding; a "child" ten years younger than the head) refused naming the pins; refusals equal brute force on small cases (REPORT "For the build") |
| `test_people_places` | no event, origin or memory names a place that is not in `places.json` or the declared off-map place |
| `test_people_stable_edit` | with `like=` (soft pins): making one household a family of seven keeps every person outside the kin who must change; the test reports the share kept and lists who moved and why. It asserts that every moved person is in a changed decision's dependants, not a percentage |
| `test_events_render` | `history` and every person's `memories` are a function of `events`, `ties` and `tree` (delete them, re-render, equal); a hard winter in a memory is one of the climate's past years |
| `test_kit_rule` | for every row in `KIT` and every golden and held-out world: each person the rule entitles holds the kit at day 0; no one else does; the store held it; and the **loaded** engine state agrees (hands in `World.s` equal `hands`). Run with and without the wild pack: the hands do not change |
| `test_trap_case` | a statement with a fishing household, built under a `defs` in which `KIT` lacks `trap in water`, then admitted under the current `defs`: `stamp_ok` is false and `admit` refuses on the maker and kit rules; rebuilt under the current `defs` it is admitted with no repair; the two worlds have different ids and the first is unchanged on disk |
| `test_consequence_not_intent` | a lint and a test: no function in `gen/` or a migration reads `knows`, `hands` or `kept` to decide a `living`; removing every consequence layer and rebuilding gives the same world |
| `test_knowledge_layer` | (step 5) for the golden worlds, the stage's `kin`, `places`, `ways`, `methods` and `known somewhere` equal what today's load computes on the compiled world, person by person; differences are listed, and each is either a declared rule change (kin in other villages now known; neighbours' crafts by village) or a bug |
| `test_gate_at_stage` | for each of P1 to P21 and M1 to M7 mapped in §3.2 and §3.4: a world broken in exactly that way is caught by the stage check **and** by admission, with the same subject; a world the stage passes and admission refuses is a finding naming both |
| `test_capacity_one_model` | the import closure of `gen/` holds no `engine.capacity.node`, no `settle.hearth_heat`, no `economy.run_balance`; H3 equals H1 on every golden world with no climate scheduler, and the difference is reported where there is one |
| `test_society_reads` | 03's declared-reads test for the three stages; `people` reads no building, herd, parcel or display name |
| `test_load_reads_society` | (step 10) the day-0 state under the new load equals the old with ids mapped; `World.__init__` makes no claim, room, hen, head, person draw or knowledge record that is not in the layers |

**Acceptance for the society stages as a whole:** every generated golden and held-out statement builds to a world that is
admitted with no waiver, or is refused by name with the pins in conflict; no world passes because a living was banned or a check
loosened (the creation record of each shows its `explored` and `repair` events, and the range report gives the distribution of
livings drawn, needs unmet and refusals across the 18 configurations and seeds 1 to 5). A qualitative reading goes with the
numbers (scenario_design §6): for three worlds chosen by keyed draw, a person reads who depends on whom for what and whether a
society with those dependences is worth running (scenario_design §1's five points), and writes it beside the report.

## 6. Open questions

| # | Question | Recommended default | Waits on |
|---|---|---|---|
| 1 | Against which level of the capacity model are [[D2-161 Seed nodes below what they sustain|D2-161]]'s 60 to 70% and scenario_design's 1.25 read? (§2.5: 1.03 standing, 5.5 worked on the same world) | report every level and labour share; refuse on none; propose to Zach: people at most 0.8 of `worked` **and** stores reaching the first own harvest, since `standing` assumes unweeded single cropping no village would keep to | Zach; 37.4 ([[D4-102 Carrying capacity is measured, by level, from the engine's own rules|D4-102]]'s owner) |
| 2 | Does the household's living sit in `society.json` (this document) or `livelihoods.json` (the proposal, 01)? | `society.json` | the integrator; 01 |
| 3 | Is every person meant to know trap setting by the land ([[QV-10 Whether every person is meant to set wicker traps at known once a…|QV-10]])? | [[QV-10 Whether every person is meant to set wicker traps at known once a…|QV-10]]'s own recommendation: trap setting joins `NOT_BY_LAND`; then `maker_in_reach` binds only fishing and trapping households | Zach ([[QV-10 Whether every person is meant to set wicker traps at known once a…|QV-10]]) |
| 4 | May the default draw leave a need unmet (copper nowhere in 18 default worlds), or must every need have a source in reach? | leave it unmet and report it as dependence; a must only when stated ([[QV-8 Whether a place is stated by its livelihoods|QV-8]]) | Zach ([[QV-8 Whether a place is stated by its livelihoods|QV-8]]; generation_redesign open question 5) |
| 5 | History span: 80 or 200 years | 80 ([[WV-2 The backward family-tree build bridged into world generation as an…|WV-2]]'s default taken) | Zach ([[Q-45 The generation redesign|Q-45]]) |
| 6 | Should births and deaths in the past read each village's food (generation_redesign §4.3), and clearing be part of the history? | not in this design: it needs the capacity model per past year and couples people to holdings in a loop; it belongs to the one-history plan | [[Q-45 The generation redesign|Q-45]] decision 4 |
| 7 | Which identities survive a rebuild (world_as_built open question 2)? | stated households and persons by their stated names; drawn ones only while their place id, slot and the key scheme are unchanged | Zach; 01 |
| 8 | The default mix of household forms and the share of elders | the mix [[WV-2 The backward family-tree build bridged into world generation as an…|WV-2]] took, moved toward fewer elders as Zach answered [[QV-2 What share of a backward-built population should be elders|QV-2]] ("young worlds: less elders in seeding"); the numbers are `calibrate` in `defs` | [[L-108 Calibrating the backward people build|L-108]] |
| 9 | Are the founders' lines (LLM-free templates, 2,104 lines) part of the built world or rendered at load? | built and stored (`kept`): they are day-0 knowledge and the gate checks them | 06 |
| 10 | The bounds of a household's holding (plots, heads, a weir a reach) | `calibrate` rows in `defs`, each with its source; none set from a world | 37.2; the capacity package's sources |
| 11 | Do hand-made worlds get the living draw when they state no livings? | yes: the stages a hand layer does not give still run (world_as_built §8); a probe that wants none states `living: []` with a waiver | 02 |
| 12 | Does the forward variant survive after the old statements are converted? | kept one release as `society.build: forward` for comparison arms, then removed with its tries | [[Q-45 The generation redesign|Q-45]] |

## 7. Work items

Owners per the frame ([[D2-237 Code changes live under a thread|D2-237]]): **37.2** the holdings and livelihoods stages; **c2viz** the people seam; **37.4** the engine and
admission. Sizes: S under a day, M a few days, L a week or more.

| # | Goal | Files | Size | Owner | Depends on | Acceptance |
|---|---|---|---|---|---|---|
| P1 | The three stages as wrappers around today's code (variants `tables`, `forward`, `backward`, an empty `fill`), with declared reads and writes | `gen/stages/{holdings,people,livelihoods}.py`; `landgen/write.py:363-427, :462-479, :520-567` | M | 37.2 with c2viz | O6, O9; F-4 | `test_society_identity`; `test_society_reads` |
| P2 | The pure rules shared by stages and engine: `reach.source_within`, `kit`, `seed_rooms`, the claim split, `life.kin` and dates, the name pools | `defs/rules/{reach,kit,rooms,claims,life}.py`, `defs/tables/{kit,names}.py`; `landgen/gates.py`, `engine/livelihoods.py`, `engine/buildings.py`, `engine/farm.py`, `engine/generate.py` | M | 37.4 with 37.2 | O5 | the gate's findings equal before and after on every golden and hand-made world; `engine.X is defs.X` |
| P3 | The gate's two faults: P3 by village; one kit table | `engine/admission/people.py`, `making.py` (today `gate_check.py:74-83`, `gates.py:153-155`) | S | 37.4 | O12, P2 | `test_living_fits_by_source` (the P3 part); each newly refused world listed as a finding |
| P4 | Household ids and surnames keyed by place id and slot; buildings, herds and claims keyed from them | `gen/society/households.py` | S | 37.2 | O4, F-2; P1 | `test_holdings_ids` |
| P5 | `spec_from_tree` split: people facts, livelihood facts, holdings facts, the cast; `events` and `ties` written; `history` and `memories` rendered from them | `gen/people/{write,events,ties}.py`, `gen/livelihoods/memories.py`; `engine/generate.py:269-478` | M | c2viz | O13, P1 | `test_events_render`; `test_society_identity` |
| P6 | The people stage on `gen/decide.py`: backward as the default variant, keyed by person and household ids, hard years from the climate layer, off-map only by a named place | `gen/people/backward.py`; `peoplegen/{world,genealogy,solver,present}.py` | M | c2viz | O17, P4, P5; [[Q-45 The generation redesign|Q-45]]; 04's climate past | `test_people_backward`, `test_people_places`, `test_people_stable_edit` |
| P7 | The present in `society.json`; `people.sized` and the `resize` lever; the second land pass removed | `gen/society/present.py`, `gen/stages/holdings.py`; `landgen/write.py:244-259` | M | 37.2 with c2viz | P4, P6 | `test_holdings_one_pass` |
| P8 | The kit rule in `livelihoods` and `holdings` (store and hands), replacing `fill`'s gear block and the scripts' trap seeding | `gen/livelihoods/hands.py`, `gen/society/stores.py`; `engine/livelihoods.py:428-442`; `specs/make_nutrition_runs.py:134-147` | S | 37.2 | P2 | `test_kit_rule` |
| P9 | `livelihoods` variant `fill` on plain records: bands, knows, keepers, the cap fixed, the checks of §3.4 | `gen/livelihoods/{fill,founders}.py`; `engine/livelihoods.py:259-488`, `engine/founders.py` | M | 37.2 | O13, P5, P8 | Eelmouth's statement builds to today's fill (differences listed: kit rule only); `test_gate_at_stage` for P1, P2, P5, P6, P8, P12 to P14, P20 |
| P10 | Knowledge as a layer: kin, places, ways, beasts, known somewhere; methods by land as the wild pack's `GenPart`, after `ecology` | `gen/livelihoods/knowledge.py`, `cybertron2/wild/gen.py`; `engine/perceive.py:55-110`, `engine/knowledge.py:138-156`, `wild/methods.py:321-360`, `write.py:520-567` | M | 37.2 with 37.4 | P9, O16; 06's `ecology.json` | `test_knowledge_layer` |
| P11 | The living draw: `affords` by source, the keyed weighted draw, dependence with nothing dropped, no bans; the checks of §3.2 on the layers | `gen/society/{affords,living,dependence}.py`; `proto/landfill/uses.py` as reference | L | 37.2 | P2, P4; [[QV-8 Whether a place is stated by its livelihoods|QV-8]], [[QV-10 Whether every person is meant to set wicker traps at known once a…|QV-10]]; 04's mill-site and water-body records | `test_living_fits_by_source`, `test_living_no_ban`, `test_dependence_reported`; the range report on seeds 1 to 5 with the water pack, and the held-out seeds 4 and 5 read last |
| P12 | Capital, ground held, herds, stores to the first harvest, rooms and claims written (variant `ground`) | `gen/society/{capital,ground,herds,stores}.py` | L | 37.2 | P11, O15; Open questions 1 and 10 | `holdings.ground`, `.runway`, `.claims_whole` on golden and held-out worlds; C2 beside C5 for each, as §2.5 |
| P13 | One capacity model and one heat rule in the generator: `affords`, `holdings.food/heat/runway` on `capacity`; `settle.hearth_heat`, the inverse allocator's use for people, `write.py`'s two capacity checks and `economy.run_balance` retired | `landgen/settle.py:60-64, :306-321`, `landgen/write.py:570-583, :620-641`, `landgen/economy.py`, `capacity/fuel.py` | M | 37.2 with 37.4 | O15; 04 (settlement no longer sizes fields to people) | `test_capacity_one_model`; a table of every check's value before and after on the golden worlds |
| P14 | Person facts out of the load: frailty, attack, defence, messages written by `people` and read by the load | `gen/people/write.py`; `engine/world.py:318-320, :389` | S | c2viz with 37.4 | F-14 | values equal today's on the golden worlds while keyed by `legacy_id` |
| P15 | Society facts out of `World.__init__`: claims, rooms, heads, hens, default herd roles, knowledge of kin and places, methods by land, the mason shim as a migration | `engine/world.py:201-259, :280-284`, `engine/wild.py:120-130`, `engine/perceive.py`, `engine/knowledge.py` | M | 37.4 | P10, P12; 06's load; F-14 | `test_load_reads_society` |
| P16 | The water worlds and Eelmouth as statements with livings; rebuilt; `seed_water_traps.py` retired | `statements/water/*.yaml` (02), `specs/make_water_worlds.py:231-260`, `specs/seed_water_traps.py` | M | 37.2 | 02; P8, P9; [[QV-12 The generator redesign's ten decisions|QV-12]] decision 2 | `test_trap_case`; the tests re-pinned listed in the commit |
| P17 | The lint and test that no consequence is read as intent | `tests/test_gen_society.py` | S | c2viz | P9 | `test_consequence_not_intent` |
| P18 | Key scheme 2 for the three stages, each with the step that already changes its worlds (surnames with P11, people with P7) | the three stages | S each | stage owners | O4, O10 | a release line and a range report each (03's O20) |
| P19 | The spec pages once decided: the society stages in `spec/world/generation.md`, the people stage in `spec/seeding/populations.md` | `docs/cybertron2/spec/` | S | c2viz, 37.2 | Zach's decisions ([[Q-45 The generation redesign|Q-45]], [[QV-8 Whether a place is stated by its livelihoods|QV-8]], [[QV-10 Whether every person is meant to set wicker traps at known once a…|QV-10]], [[QV-12 The generator redesign's ten decisions|QV-12]]) | every rule cites its decision |

## Note to the integrator

**The three weakest points.**

1. **The cut of the ring (§3.1) moves three things the frame and 01 place elsewhere:** the household's living into
   `society.json`, the present into `society.json`, and `livelihoods` after `ecology`. Each is argued from "a later stage may not
   edit an earlier layer", but together they make `holdings` the heaviest stage in the package (households, present, living,
   dependence, capital, ground, herds, stores, kit) and leave `livelihoods` as the realisation in persons. If that is too much
   for one stage, the natural split is `households` (steps 1 to 4: who lives where, by what) and `holdings` (steps 5 to 9), with
   `people` between them; that needs an eleventh stage name from 03. Under one history ([[Q-45 The generation redesign|Q-45]] decision 4) none of this ordering
   matters.
2. **The living draw is designed, not shown.** The only evidence is a prototype whose headline was its own objective (02zzzp
   §2.3) and which ran without the water pack. I removed the two mechanisms the audit named (bans; the gate as the score) and
   replaced them with a fit tested by source and a weighted draw, but I have not run that draw. Whether it yields societies with
   real dependence, or one basket maker a village again, turns on [[QV-10 Whether every person is meant to set wicker traps at known once a…|QV-10]] and on weights I have only named. P11 is sized L and its
   acceptance is a range report read against held-out seeds, not a pass count.
3. **The capacity bound is open (Open question 1) and the one model is not yet usable without an engine `World`** (03's O15).
   Until both are settled, `holdings.food` and `holdings.heat` only report, the variant `ground` cannot be the default, and the
   generator keeps C2 through the variant `tables`. The measurement in §2.5 is one world on one seed.

**Every place I guessed or did not check.**

- `peoplegen/genealogy.py` and `solver.py` were skimmed, not read; the backward algorithm in §3.3 is from `world.py`,
  `present.py` and `proto/peoplegen/REPORT.md`. The report's results (120 of 120; 39 to 50% kin across villages) were not re-run.
- C6 (`peoplegen/forward.py`'s "room") is from the report's description; the file was not read.
- That the old water worlds' built state has everyone knowing `trap in water` is inferred from twin bays and from
  `seed_by_land`'s code; I read the three files but did not build them.
- `make_peoples.py:43`'s note that the generator's heat reads a shorter year: cited from research 03, not read.
- That the ecology's spin-up reads nothing of persons or livelihoods (so it can run before `livelihoods`): read in
  `engine/wild.py:86-119` only; `wild/ecology.py` not read. If the wild model reads the households' take from people, §3.1's
  third move needs 06's word.
- That 04 will give a mill site and a fish-carrying water body as feature records, mark an off-map node, and store the climate's
  past hard years: assumed; none is in a document I could read (04 and 06 were not written when this was).
- The engine's verbs read the kit requirement from code I did not open (`engine/gear.py`, the trap verb); that one table in
  `defs` can serve both the verb and the stages is a design claim, not a reading.
- `FM.sync`'s claim split and `buildings.seed_rooms` being pure enough to lift into `defs/rules/` (P2): judged from their call
  sites in `world.py`, not from their bodies.
- The statement paths (`society.households.<h>.living`, `.members`, `.form`, `society.forms`, `society.span_years`,
  `society.off`, `society.build`, `links`) are proposals for 02.
- The JSON examples are illustrative: ids, numbers and the room kinds are not taken from a built world.
- Timing: 18 s for twin bays with people here against 03's 64 to 71 s; I did not find out why (machine load is my guess).
- Research 04 (Opus) was read at §1.6 to §1.8 and §2.12 only; I lean on it for nothing that is not also in the decisions it cites.
- The brief's "0 of 18 to 16 of 18" is reported as the audit corrected it; I did not re-run the 18 worlds, only twin bays.

*Current as of 8 Dec 2026.*
