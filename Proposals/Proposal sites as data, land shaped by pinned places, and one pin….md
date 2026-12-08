---
id: docs/cybertron2/proposals/sites_and_pins.md
kind: proposal
updated: "2026-12-08"
---
# Proposal: sites as data, land shaped by pinned places, and one pin table

*proposal · discussion · `docs/cybertron2/proposals/sites_and_pins.md`*

> sites as data (one table of what the engine checks a living needs from the land, read by the generator, the gate and the lines), land shaped by pinned places (a seat for each pinned place, chosen with all its facts, control points inside the land stage), one pin table (every statement word with its reader, test and status); refusals naming their pins, livings and households by place, one supply graph, named wild places


**Status:** discussion (design only; nothing built). **Owner:** the c2viz session ([[WV-10 Design (no build)|WV-10]], at Zach's request, 8 Dec). Built, if
taken, by 37.2 (landgen) with 37.4 (the engine's rows and data), agreed with arch ([[W-112 Priority thread b|W-112]]) where it touches the engine's tables.
**Thread:** [[WV-10 Design (no build)|WV-10]], from [[QV-19 Which of the generator's structural limits found by the two 100-world…|QV-19]].

**Affects:**
- `cybertron2/landgen/`: statement.py, settle.py, write.py, physical.py/lakes.py, society.py, gate_check.py, gates.py;
- `cybertron2/engine/livelihoods.py` (`fits`, `CAPITAL`'s places), `engine/data.py` (read);
- spec/world/generation.md ([[D2-180 The generator's checks in two kinds|D2-180]], [[D2-182 Roads are mostly a day long|D2-182]], [[D4-118 The land generator takes a designed world|D4-118]], [[DV-5 The generator is rebuilt now, lean|DV-5]], [[DV-13 The society is made in two stages|DV-13]]).

## Summary

Zach, 8 Dec: "design livelihood sites as data and pin-shaped land alongside other general systems like the pin table. Scope out the
new design and writeup before building anything." The design answers what the two 100-world sweeps found (`sweep_gaps.md`, [[QV-19 Which of the generator's structural limits found by the two 100-world…|QV-19]]).

**What the sweeps found, in short:**
- Unpinned, every village farms first.
- No miller or salter ever appears.
- No fisher appears on coasts.
- 44 of 100 pinned statements were refused while placing a pinned village.
- Two place pins are accepted and read nowhere.
- A new living's site means about ten files of copies (`sites_and_pins/code_map.md` §2.4).

**Three general systems, and four smaller ones:**

1. **Sites as data (§1).** One table of site kinds: water, a river reach, mill water, brine, a seam, stone, saltmarsh salt, fen,
   wood, field ground, grazing. Each row is declared once:
   - what the engine checks for it;
   - where it holds on the land;
   - how a village's parcels carry it;
   - whether and how the land may be made to hold it;
   - its check on the written world.

   Livelihood rows' `fits` and the capital's places name site kinds. One function answers what a place affords, and the generator,
   the run gate and the founders' lines all read it.
2. **Land shaped by pinned places (§2).** Inside the land stage, before the flow:
   - each pinned place gets a **seat**: a cell where its facts can hold, chosen with all its facts at once;
   - the land is shaped there by a small set of control points;
   - the land is then built once.

   The places stage sites each pinned place inside its seat. Shaping is only for facts, never for quantities ([[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]]), and it is
   local, keyed, recorded and checked.
3. **One pin table (§3).** One row per statement word:
   - where it is written;
   - its argument;
   - whether it is a fact, an aim or a lean;
   - which stage reads it;
   - the site kinds it compiles to;
   - its test on the written world;
   - whether it is built.

   Validation, the report and a property sweep all read it. A word nothing reads cannot exist.
4. **Smaller general systems (§4):**
   - a refusal names the pins that emptied the mask;
   - a place's livings and households can be stated by place, not surname;
   - one supply graph serves the draw and the gate, with one meaning of "within a day";
   - a named wild place is a seat like any other.

**What this does not do (§6):**
- choose the food living by what the land feeds best, or size villages by their land (the one capacity model: [[OV-15 Build richness with A4|OV-15]], [[OV-17 Design the one capacity model to grow with the engine|OV-17]]);
- the line budget (P5);
- the elder rules ([[QV-16 Whether knowledge|QV-16]]).

The site table is what those will read, so they plug in later.

**What a new living costs after this (§5):**
- the engine content: a resource, a technique, a fitting, lines;
- one site row (if the site is new);
- the row's `fits`.

The generator needs no code change.

## The proposal

### 0. Principles

- **One copy of each fact.** What the engine checks is the ground truth. The generator and the gate read it; they do not restate it.
  A rule the generator adds beyond the engine (the mill's fall) is named as a lean, not passed off as a need.
- **Forward stages** ([[DV-5 The generator is rebuilt now, lean|DV-5]]): shaping happens inside the land stage, never as a later stage asking an earlier one to change. Where
  two choices are bound (the lake and the village beside it; a seat and the land around it), they are made in one stage.
- **Checked on the world the engine runs:** every pin's test and every site's check read the written parcels and state, never the
  mask the stage searched (the 8 Dec over-fit audit, 02zzzp).
- **Small first:** no strengths grammar beyond fact, aim and lean, and no selector language (the critic's review, 08 §3.2). Words
  come with the stage that reads them.

### 1. Sites as data

#### 1.1 A site row

A **site kind** is a physical precondition the engine checks somewhere. Each row is declared once, with these fields:

| Field | Meaning |
|---|---|
| `name` | e.g. `brine` |
| `engine` | the engine checks it backs, by reference: TECHNIQUES `at`/`draws`, FITTINGS `site`/`spring`, MONUMENTS `site`. A test checks the reference against the engine's tables, so the row cannot drift from what the engine enforces. |
| `cells(L)` | where it holds on the land, as a mask; and `near(L)`, how close each cell comes to holding it, for choosing where to shape |
| `parcel` | how a place's parcels carry it: a cover, a state resource, `spring`, `land.river`, or a neighbour relation (water beside the built ground) |
| `reach` | own ground, or within a day (one definition, §4.3) |
| `kind` | `fact`: the land may be made to hold it (§2). `use`: met by allocating ground, never by shaping (field ground, grazing: quantities, Zach 14 Nov) |
| `make` | for a fact, its control point (§2.3), or `none`: a region fact such as the sea, which only a configuration makes |
| `natural` | how it occurs on unpinned land: already in the physics (rivers, ore, fen), or a keyed sparse rule (§1.4) |
| `check(world, place)` | met or not, read from the written parcels and their state |
| `lean` | optional extra the generator prefers, beyond the engine (the mill's fall), named as such |

#### 1.2 The first rows

Taken from what exists. Each row's engine reference is the check the survey found (`code_map.md` §2.1).

| Site | Engine reference | Holds on the land | Carried by the parcels | Kind; made by | Unpinned |
|---|---|---|---|---|---|
| `water` | angle, set gear, ret (cover water or fen) | river of class 1 or more, lake, sea in reach | a water parcel | fact; a laid river through the seat | rivers, lakes |
| `river` | the weir: monument `site: river` | river cells | a water parcel with `land.river` | fact; a laid river | rivers |
| `big river` | (a statement word: class 3) | river of class 3 | the same | fact; a laid river with inflow from beyond the window | large rivers |
| `mill water` | water wheel `site: water`; a mill's gap needs a river beside it | a river beside buildable ground (lean: some fall) | the built parcel next to a river water parcel | fact; a laid river | **every village whose river water lies beside its built ground** (today: only when pinned) |
| `brine` | brine pan `spring: brine`; `near_spring` | a brine-spring point feature | a parcel with `spring: brine` and `state.brine` | fact; a spring placed (no change to height) | a keyed sparse rule (§1.4) |
| `seam` | mine draws `seam` on rock | `L.ore` | a rock parcel with `state.seam` | fact; an ore box, or a knoll and then ore | ore belts |
| `stone` | quarry on rock | rock, hills, chalk down | a rock parcel with `state.quarry` | fact; a massif | hill country |
| `salt marsh` | the salt pan draws `salt` on saltmarsh | saltmarsh terrain | a saltmarsh parcel **with `state.salt`** (never written today) | fact; a tidal creek (needs a sea) | coasts |
| `fen` | fen covers (withies, fish by hand, grazing) | fen terrain | a fen parcel | fact; a fen at the lowest ground in reach | fen country |
| `wood` | fell, charcoal (forest) | forest ecology | a forest parcel | fact; a wildwood box | most land |
| `field ground` | field crafts | FIELD_OK terrain | field parcels | use | allocated |
| `grazing` | herding (grazing covers) | pasture, meadow, fen | grazing parcels | use | allocated |
| `road` | (the trader's `track`) | a road through the place | the place's roads | use | the road graph |

#### 1.3 What reads the table

- **Livelihood rows:** `fits` becomes a list of site kinds with their reach. For example:
  - salter: `[brine]`, and `[salt marsh]` only once the salt stock is written;
  - miller: `[mill water]`;
  - smith: `[seam within a day]`;
  - fisher: `[water]`.

  The weir in `CAPITAL`, and later the `HOLDINGS`, names `river`, the mill names `mill water`, and so on. The rows are the
  engine's (37.4), so this is a change to their data shape, agreed with arch for the registries ([[W-112 Priority thread b|W-112]]; [[CR-1 Package cut and gate placement conflict between generator redesign|CR-1]]).
- **One `affords(world, place)`:** the rows whose sites hold in reach. The generator's draw, gate P3 (now per village, not world
  wide), `founders.TR4`'s chokepoints and `_seed_ways.crafts_for` all read it. `society.affords`' special cases and the
  `mills` sets go.
- **Capital placement:** `_site` takes a site kind and finds the parcel by the row's `parcel` rule, so a mill is never built where
  the engine's own fitting check would refuse it.
- **Writing:** the parcels stage writes each site's state by its `parcel` rule: the brine, the seam, and the saltmarsh salt that is
  missing today. `write._state`'s special cases follow the table.

#### 1.4 Sites on unpinned land

Rivers, ore, fen and wood already come from the physics. Two do not:
- **Mill water** needs no new land, only the reading in §1.2. Any village with river water beside its built ground can have a
  mill. Today a mill can be had only when pinned.
- **Brine springs** have no physical cause in the land model. The proposal is a keyed sparse rule: a few per window, on low
  open ground in clay or near saltmarsh, keyed by `(seed, "brine", component)`. How common they are is Zach's call (open question
  3). With none, salt stays a pinned or a coastal thing.

With these two, millers and salters can be drawn unpinned wherever the land holds their sites. Whether they are drawn is still
the draw's business: the food living comes first (§6).

### 2. Land shaped by pinned places

#### 2.1 Seats

A **seat** is a pinned place's reserved cell and radius, chosen inside the land stage, with all of its facts at once. A place
pinned with any fact gets one: `on`, `is`, `has`, `resources`, `terrain`, a stated lake, or its livelihoods' sites (§4.2).
Places with no facts are sited as today.

The land stage, in order:
1. **Compile:** each pinned place's words become site kinds (§3), split into facts and leans.
2. **Build the land once** as today (L0).
3. **Choose each seat,** in statement order, keyed by the place's name:
   - candidates are cells meeting the place's `at` (if any) and the facts the region alone makes (the sea);
   - ranked by how many of its facts already hold there, then by the summed `near` of the rest, then by the site score;
   - at least the spacing from seats already taken. Spacing is a lean that gives way to 10 km, as in the fill-and-repair
     prototype (§6).
4. **Lay control points** at each seat, one for each fact that does not already hold, by the site row's `make` (§2.3). A stated
   lake is planned here, at its place's seat, so its sill is chosen with the place's other facts in view.
5. **Build the land again,** once, with every control point.
6. **Check each seat:** every fact holds within the seat's radius, read on the rebuilt land. If one does not, one more round of
   step 4 for that fact, then refuse by name: "Saltcote: brine at its seat after two control points".

The places stage then sites each pinned place inside its seat, as an `at` with the seat's radius. Its masks are unchanged, so
siting stays a filter. What changes is that the filter is no longer empty.

Cost: one extra land build when any control point is laid (about 3 s), and none when the statement's facts already hold.

#### 2.2 Bounds ([[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]])

- **Facts only.** A control point is laid only for a site of kind `fact` asked by a pin. An aim (a food share, people to
  capacity) or a `use` (field ground) never shapes land.
- **Local.** Each control point kind has a bound on what it may change beyond 6 km and 12 km of its seat, measured after the
  rebuild, from the prototype's medians (2.5% at 3 to 6 km, 0.1% at 6 to 12 km). Past the bound, it is refused by name.
- **Region facts are not control points.** A sea, a coast or an island is the configuration's to make (a coast changed a median 6%
  of the window). A place pinned `by the sea` in a configuration with no sea is refused by name, with the configurations that
  have one.
- **Recorded.** Every seat and control point goes in the land layer and the creation record, with the pin that asked for it.
- **Lowering only for lakes** (as built in A1). Other control points are the primitives the configurations already use (laid
  river, ore box, massif, fen, wild box, tidal creek). They raise and lower as the configurations do.

#### 2.3 The control points

These are taken from the fill-and-repair prototype (`proto/landfill/fill.py:282-358`, measured 7 Dec on 270 cases):

| Fact | Control point | Placed |
|---|---|---|
| `water`, `river`, `mill water` | a laid river along the land's own drainage through the seat | up the main stem about 12 km, down to the outlet |
| `big river` | the same, with the inflow of a large river from beyond the window | |
| `seam` | an ore box on the nearest slope in reach; a knoll first where there is none | |
| `stone` | a massif beside the seat | |
| `fen` | a fen at the lowest ground in reach | |
| `wood` | a wildwood box beside the seat | |
| `salt marsh` | a tidal creek from the nearest sea | refused without a sea |
| `brine` | a spring point on the seat's lowest open ground | no height change |
| a stated lake | A1's lake, at the seat | |

All of them are placed through the shapes' warp, as the prototype does (`fill._frac`).

The three `is` words that add land today (`by the sea`, `in the hills`, `on an island`) become facts with site masks. The massif
is laid at the seat, not at the fixed point (0.72, 0.62).

#### 2.4 What this does not change

- Unpinned places are sited as today.
- Stage order is unchanged: land, places, holdings, people, work, minds.
- A seat is part of the land layer. A build from the places stage on reads it and does not choose it again ([[DV-7 The built world is split into one layer file per generator stage|DV-7]]).

### 3. One pin table

#### 3.1 A pin row

| Field | Meaning |
|---|---|
| `path` | where it is written: `generate.<key>`, `places.*.<key>`, `places.*.households.*.<key>`, `links[*]`, `generate.minds.<key>` |
| `arg` | its argument, by type, its choices drawn from other tables: a site kind, a livelihood row with `status: built`, a terrain of `TERRAIN_NAMES`, a number with a range |
| `sort` | `fact` (made true or refused; may compile to sites that shape land), `aim` (a quantity, met within bounds or reported with its gap), or `lean` (a weight among candidates; never refused) |
| `reader` | the stage that reads it |
| `sites` | the site kinds it compiles to, for a fact |
| `test(world, report)` | met, unmet or lean taken, read on the written world |
| `status` | `built` or `not built` (refused by name as "not built") |

This is the registry of design 02 §3.5 and fill-and-repair §4, cut to what a statement needs now. The critic's point holds (08
§3.2): no `must`/`aim`/`lean` keys to write in the statement, no selectors and no override operators. A word's sort is the table's.
A statement says `has: [brine]`, never `must: [...]`.

#### 3.2 What reads it

- **Validation:** `statement.check` reads the table, not the hand-kept `WORDS`, `PLACE` and `GENERATE_OWN`. An unknown word or a
  `not built` word is refused by name. Today's two silent pins (a place's `livelihoods`, `kind: wild`) are either rows with
  readers (§4.2, §4.4) or refused.
- **The report:** every pin, with its verdict from `test`.
- **A test:** every row has a reader and a test, every fact's site kinds exist, and every site row's engine reference is in the
  engine's tables.
- **The pinned sweep as the table's property test:** statements drawn from the rows (`sweep/pinned.py`, generalised to read the
  table), built, every pin tested. Run as a range report (`tools/range_report.py`), never a pass bar tuned to the sweep (the
  over-fit lesson).

#### 3.3 The rows, mapped from today

| Today | Becomes |
|---|---|
| `on: river / big river / sea / lake` | facts: `river`, `big river`, the region's sea, a stated lake |
| `is: by the sea / in the hills / on an island` | facts with masks (today none) |
| `is: wet / dry / sheltered / exposed`, `soil` | leans (a weight; under `at` with nothing else, today's clamp goes) |
| `is: remote / at a crossroads`, `days_out` | facts at siting |
| `has: ford / mill site / brine spring` | facts: `ford` (a ford on a road through the place: today's mask promises only a fordable river near it), `mill water`, `brine` |
| `resources: copper / stone` | facts: `seam`, `stone` |
| `terrain` | a fact on the place's land, not only its site (5 of 8 sweep villages were mostly another terrain) |
| `fish` | the fact `water` |
| `households`, `food_share`, `heat_share`, `land`, `short_of`, `plenty_of` | aims, as today |
| `livelihoods` (a place) | a fact: compiled to its rows' sites and to stated draws by place (§4.2) |
| `kind: wild` | a fact: a named wild place with its seat (§4.4) |
| `vacant`, `room`, `mix` | as today |
| `generate.minds.*`, `population.*`, `skills.households.*` | as today; `skills.households` by surname stays for hand-made worlds |

### 4. The smaller general systems

#### 4.1 A refusal names its pins

When a place's candidates are empty, each mask is dropped in turn to find the smallest set of pins whose masks together empty
it, and the refusal names that set. For example: "Ashford: no site holds both `on: lake` and `resources: stone` within the
spacing; each alone holds". This is cheap, because the masks are already separate arrays.

#### 4.2 Livings and households by place

A place may state its livings by count (`livelihoods: {fisher: 2, salter: 1}`) and its households by form and size
(`households: {count: 4, forms: {widow_alone: 1}}`), with no surnames:
- The livings' sites become the place's facts, so the seat is chosen where they can be worked.
- The holdings stage draws the stated livings first, at that place.
- The people stage reads the forms by place.
- Surnames are drawn afterwards, as now.

This replaces naming a household by a surname the statement cannot know (in the pinned sweep, 24 of 78 stated households never
came to exist). The surname form stays for hand-made worlds.

#### 4.3 One supply graph and one "within a day"

The draw's needs, the gaps' levers and the run gate's M checks become one graph:
- each row's `depends`;
- the gear makers (`GEAR_OF`);
- each make's `at` (so `boil salt` needs a pan and brine, not firewood alone);
- the flax seed and retting needs, as rows instead of the M2 and M5 hard-codes.

All of them use one reach function. Today `days <= 1` in the draw and `int(days) <= 1` in the gate disagree for a road of one and a
half days.

The holdings stage then closes the chain around a stated living, in its existing rounds:
1. a supplier household at the place, if the land affords it;
2. else one within a day;
3. else the stated living is refused by name with the missing link: "the Fenns' cord needs retted flax: no flax ground within a
   day".

Drawn livings keep today's bar-and-redraw.

#### 4.4 A named wild place

`kind: wild` with a terrain or a resource (a wood, a moor, the copper hill) gets a seat like a village, at least a half-day from
the villages. Its control point is the site row's (a wildwood box, an ore box, a massif). The roads stage makes it a wild node with
its pinned name. This answers the other half of [[OV-22 Refuse by name the two place pins the generator accepts and never…|OV-22]].

### 5. A new living, before and after

Take a potter digging clay, with a kiln:

| | Today (`code_map.md` §2.4) | After |
|---|---|---|
| Engine content | a `clay` resource; techniques `dig clay` (at the `clay` site) and `fire pots` (at a kiln); the kiln fitting; the row; its lines | the same: this is the content |
| Site | special cases in `affords`, `_site`, `_state`, `settle` masks, `statement.WORDS`, `vocab`, P3, `TR4`, `_seed_ways` | one site row `clay`: holds on clay texture, low and wet; carried by a parcel with `state.clay`; a fact, made by a clay geology box; natural on clay |
| Pins | `has: clay pit` hand-added in three files | nothing: the pin table's site argument takes any site row |
| Generator code | about six files | none |

### 6. Out of scope, and how it plugs in

- **The food living from the land, and villages sized by their land** (every village farming first): the one capacity model
  ([[OV-15 Build richness with A4|OV-15]], [[OV-17 Design the one capacity model to grow with the engine|OV-17]]; A4's interface). It will read the site table for what each place affords.
- **The line budget** (P5: 14 people in 12 worlds of sweep 1): the work stage giving out roles while counting lines, or protected
  lines outside the cap. A decision of its own.
- **The elder rules** ([[QV-16 Whether knowledge|QV-16]]); **lifespan tied to the run's length**.
- **Dependence and chokepoint as aims, or as statistics only:** once the site table exists, "metal somewhere" is an aim the land
  stage could seat (a seam at one place). Whether it should is a design choice for later.

### 7. Order of work

Each step is useful alone. A spike comes first, because the shaping model is the unproven part.

| # | Step | Size | Judged by |
|---|---|---|---|
| S | **Spike** (throwaway, 2 to 3 days): the site rows for `water`, `river`, `seam`, `brine`, `mill water`; seats and control points in a copy of the land stage; a stated lake planned at its seat | small | the pinned sweep's 100 statements and 50 held-out ones, read from the parcels; siting refusals and their named causes; a look at 10 shaped worlds beside their unshaped land |
| 1 | **The pin table and nothing silent:** validation, the report's verdicts, a refusal naming its pins; the two silent pins refused until §4.2 and §4.4 are built ([[OV-22 Refuse by name the two place pins the generator accepts and never…|OV-22]]) | small | the pinned sweep: every pin met, unmet or refused by name |
| 2 | **The site table and one `affords`:** the rows read it; P3 per village; capital by site; saltmarsh salt written; mill water read on unpinned land; one reach function | medium (37.4 for the rows' shape) | sweep 1's 108 worlds: millers appear where mill water lies; every capital passes the engine's own fitting check |
| 3 | **Seats and control points** in the land stage, from the spike | medium | the pinned sweep and held-out statements; locality bounds; worlds looked at |
| 4 | **Livings and households by place** | medium (people stage: c2viz) | statements with no surnames |
| 5 | **The supply graph,** and chains closed around stated livings | medium | the 13 of 22 stated-living worlds that failed the gate: each passes or is refused with its missing link |
| 6 | **Named wild places** | small | |
| 7 | **Brine springs on unpinned land** | small | after open question 3 |

## Why

- **The sweeps ([[QV-19 Which of the generator's structural limits found by the two 100-world…|QV-19]]):**
  - the society has one shape whatever the land;
  - pinned statements are refused, or silently ignored, for reasons the statement cannot see;
  - a new kind of place costs about ten files of copies.
- **The copies disagree:** a mill placed where the engine's own check would refuse it; a salter with no salt; a gate that checks
  fit anywhere in the world; two meanings of "within a day". One table ends that class of fault rather than fixing each instance.
- **Zach's rule for the generator's future** (7 Dec): fill in around what is wanted, not build and reject. Seats do that for the
  facts, inside the forward stages he chose ([[DV-5 The generator is rebuilt now, lean|DV-5]]).
- **Extensibility:** content added to the engine becomes reachable from a statement without touching the generator.

## Alternatives considered

- **Keep adding pin words to today's pipeline:**
  - each word is another copy;
  - the place is still searched, not made;
  - the pinned sweep's 44% siting refusals stay.
- **Repair across stages** (the orchestrator of design 03): not taken by Zach ([[DV-5 The generator is rebuilt now, lean|DV-5]]). Seats make the bound choices in one stage
  instead.
- **Generate many and keep those that fit** (seed search): rejected by [[D2-173 The generator fills in around what a world file gives|D2-173]]; costly; it cannot reach a combination no seed
  holds.
- **Put the site table in the generator only:** cheaper now, but it would remain a copy of the engine's checks. The test that
  ties each row to the engine's tables is what stops drift.
- **Derive the sites from the engine's technique `at` automatically:** the `at` fields name covers, fittings and resources, not
  land facts (where brine rises, where a river runs beside built ground). The mapping needs a human-written row; the test keeps
  it honest.
- **Let the land be shaped for aims too** (big fields for a food share): Zach rejected this, 14 Nov.

## Open questions (for Zach; [[QV-20 The design for sites as data, land shaped by pinned places and one…|QV-20]])

1. **The design as a whole:** sites as data, seats in the land stage, one pin table, and the four smaller systems. Take, change or
   drop each?
2. **[[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]] still governs §2:** shaping for facts only, locally, region facts by configuration. Seats need it answered.
3. **Brine springs on unpinned land:** a few per window by a keyed rule (salt becomes a local thing in some worlds), or only when
   pinned and on coasts?
4. **The mill's fall:** the engine needs only river water beside the mill. Should the generator keep its slope rule as a lean, or
   drop it to match the engine?
5. **Where the site table lives:** with the engine's rows (37.4's data; agreed with arch for [[W-112 Priority thread b|W-112]]'s registries, [[CR-1 Package cut and gate placement conflict between generator redesign|CR-1]]), with the
   generator reading it. Or in a shared definitions package (world_as_built §2.5)?
6. **The order of work (§7),** the spike first, and who builds which step (37.2: steps 1, 3, 6, 7; 37.4: step 2's rows; c2viz:
   the spike, steps 4 and 5)?

## History

- **8 Dec 2026:** proposed by the c2viz session at Zach's request ("design livelihood sites as data and pin-shaped land alongside
  other general systems like the pin table. Scope out the new design and writeup before building anything."). It follows the two
  sweeps ([[WV-9 A sweep of about 100 generated worlds, looked over for gaps|WV-9]], `sweep_gaps.md`) and a survey of the land stage and of every row's site needs against the engine
  (`sites_and_pins/code_map.md`). It builds on `generator_fill_repair.md` (control points, a registry of words; [[WV-4 The land generator redesigned, scoped|WV-4]], paused) and
  design 02 §3.5 and 04 §3.1.3 to §3.4.2, cut to what the lean plan ([[DV-5 The generator is rebuilt now, lean|DV-5]]) and the critic's review (08) allow. Nothing built.

## Sources

- Notes:
  - `docs/review/37_growth/02zzzq_pipeline/sweep_gaps.md` and `sweep/`;
  - `docs/review/37_growth/02zzzq_pipeline/sites_and_pins/code_map.md`;
  - `design/02_statement.md` §3.5;
  - `design/04_land_features_places.md` §3.1.3, §3.1.4, §3.2.2, §3.4.2;
  - `design/08_critic_review.md`;
  - `design/07_build_plan.md`;
  - `docs/review/37_growth/02zzzo_landfill/`; `02zzzp_overfit/`.
- Proposals: `generator_fill_repair.md`, `world_as_built.md`, `feature_packages.md`.
- Records:
  - decisions [[D2-173 The generator fills in around what a world file gives|D2-173]], [[D2-180 The generator's checks in two kinds|D2-180]], [[D2-182 Roads are mostly a day long|D2-182]], [[D2-188 Macro features are compositions of primitives|D2-188]], [[D4-118 The land generator takes a designed world|D4-118]], [[DV-5 The generator is rebuilt now, lean|DV-5]], [[DV-7 The built world is split into one layer file per generator stage|DV-7]], [[DV-13 The society is made in two stages|DV-13]];
  - asks [[QV-7 Whether the generator may shape the land, near where it is wanted, to…|QV-7]], [[QV-8 Whether a place is stated by its livelihoods|QV-8]], [[QV-19 Which of the generator's structural limits found by the two 100-world…|QV-19]]; offer [[OV-22 Refuse by name the two place pins the generator accepts and never…|OV-22]]; the package-cut conflict [[CR-1 Package cut and gate placement conflict between generator redesign|CR-1]].
- Code:
  - `cybertron2/landgen/` (write.py, settle.py, physical.py, lakes.py, macro.py, society.py, statement.py, gate_check.py,
    gates.py);
  - `cybertron2/engine/livelihoods.py`, `engine/data.py`;
  - `proto/landfill/fill.py`.

*Current as of 8 Dec 2026.*
