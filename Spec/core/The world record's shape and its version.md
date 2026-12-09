---
id: docs/cybertron2/spec/core/world_schema.md
kind: spec
updated: "2026-12-09"
---
# The world record's shape and its version

*spec · `docs/cybertron2/spec/core/world_schema.md` · area [[core - world_schema|core/world_schema]]*

> The world record (`World.s`) has a version, `world_schema`. - It is stored in every world, and so in every checkpoint of the journal. - It is stored in the journal's meta. - `cybertron2/engine/schema.py` declares the shape that version means: the top-level keys, the keys of the day's record, and the


## Summary

The world record (`World.s`) has a version, `world_schema`.
- It is stored in every world, and so in every checkpoint of the journal.
- It is stored in the journal's meta.
- `cybertron2/engine/schema.py` declares the shape that version means: the top-level keys, the keys of the day's record, and the
  fields each record in each table may hold.
- Any change to that shape bumps the version and adds a line below.

Readers (views, c2viz, analyses) can then tell which shape a checkpoint has without reading the engine's code at that commit.

## Decided

- [[D4-100 The world record's shape is declared and versioned|D4-100]]: the world record's shape is declared and versioned:
  - the number is in every world and in the journal's meta;
  - every change to the shape bumps it and is written here;
  - a test fails on a field the declared shape does not list, or on the declared shape changing without the version.

## Mechanics

- **The number.** `schema.WORLD_SCHEMA` is set in `World.__init__` as `s["world_schema"]`, and by `journal.start` as meta
  `world_schema`. Runs from before 4 Nov 2026 have none; they are version 0, read by their code version (the journal's
  `provenance`).
- **What counts as a change:** a field added, renamed or removed, or a field's meaning or units changed, in:
  - any table's records (nodes, roads, parcels, buildings, herds, containers, people, institutions, claims, offers, agreements);
  - the top-level keys;
  - the day's record (`today`).
- **The rule.** One commit does all of these:
  - edits `schema.py` (`TOP`, `TODAY`, `FIELDS`);
  - bumps `WORLD_SCHEMA`;
  - adds the new version's fingerprint to `FINGERPRINTS`;
  - writes a line under "Versions".
- **The checks** (`tests/test_cybertron2_schema.py`):
  - the declared shape's fingerprint must match the current version;
  - a bot run of five worlds (valley, Combe, Wenbridge, the harm and food probes) must hold only declared fields at every
    checkpoint, and carry the version.
- **Not covered here.** Each person's `mind` and `know` stores are versioned with the memory and knowledge code, not here.

## Data: version 6 (10 Nov 2026, on the ecology branch; [[D2-21 The watch|D2-21]], [[D2-199 The wild layer is built on 37.2's own ecology branch|D2-199]])

As version 5, and `today.night_watch` ({person: parcel}): who keeps a night's watch over a field tonight (the wild layer's field
watches, [[D2-21 The watch|D2-21]]: the night's sleep given up, `guard_food` eaten, `watch_tired` units off tomorrow).

## Data: version 5 (9 Nov 2026, on the ecology branch; [[D2-199 The wild layer is built on 37.2's own ecology branch|D2-199]])

As version 4, and:
- top level `wild`: the wild layer's state (proposals/wild_layer.md), held only by a world with the `wild` pack: `land` (the land
  summary the generator writes: areas, links, rivers' flow, each node's home area) and the populations and groups the ecology step
  keeps; changed only by the `set_wild` primitive;
- `parcels` gain `ecosystem` (what grows there, from the generator), kept only with the `wild` pack.

## Data: version 4 (8 Nov 2026)

Top level: `acts`, `agreements`, `buildings`, `claims`, `containers`, `day`, `events`, `fuse_calls`, `herds`, `institutions`, `know`, `left`, `life`, `log`, `mind`, `nodes`, `offers`, `parcels`, `people`, `roads`, `seq`, `tag_seq`, `today`, `traces`, `world_schema`.

The day's record (`today`): `_departed`, `_floor`, `admits`, `awake`, `care`, `care_by`, `care_gift`, `children_work`, `day_seen`, `drawn`, `fights`, `fire`, `fled`, `fuse`, `green_cut`, `guards`, `heard`, `joins`, `learn`, `left`, `memory_done`, `partner`, `partners`, `road`, `route`, `skipped_morning`, `sleep`, `soaked`, `teach`, `thefts`, `travel`, `travel_choices`, `travel_morning`, `try`, `turned`, `units`, `watch`, `worked`.

| Table | Fields a record may hold |
|---|---|
| `nodes` | `name`, `text`, `unexplored` |
| `roads` | `a`, `b`, `days`, `ends`, `stretches`, `terrain`, `track`, `way` |
| `parcels` | `adj`, `broken`, `clearing`, `clearing_built`, `cover`, `crop`, `dead`, `fallow_since`, `fence`, `fertility`, `fight`, `ground`, `height`, `held_whole`, `hunted`, `land`, `last_crop`, `last_kind`, `meeting`, `name`, `node`, `res`, `shares`, `side`, `size`, `slaughter`, `text`, `was`, `works` |
| `buildings` | `broke`, `built_day`, `changes`, `condition`, `description`, `door`, `fire`, `fire_hit`, `fire_out`, `fitting_work`, `fittings`, `lasts_until`, `lines`, `mending`, `monument`, `name`, `node`, `parcel`, `raided`, `rooms`, `size`, `stock`, `structure`, `theft`, `tier`, `unfinished`, `warm`, `works`, `worn` |
| `herds` | `ate`, `base_name`, `births`, `bulls`, `count`, `cows`, `driven`, `gone`, `herders`, `home`, `hungry`, `in_milk`, `kind`, `last_calf`, `lost`, `milked`, `name`, `node`, `oxen`, `pack`, `parcel`, `pos`, `split_day`, `split_of`, `strayed_in`, `tag`, `watched`, `with`, `young` |
| `containers` | `beast`, `body`, `buried`, `by`, `cairn`, `cairn_by`, `cairn_day`, `cause`, `day`, `died`, `door`, `goods`, `grave`, `hidden`, `holders`, `in`, `kind`, `node`, `of`, `on_road`, `parcel`, `rot`, `stretch`, `tag`, `thing`, `untaught`, `wear` |
| `people` | `aim`, `alive`, `arrived`, `arrived_by`, `at`, `ate_raw`, `attack`, `born`, `born_line`, `came_from`, `cared`, `cause`, `concerns`, `defence`, `died`, `father`, `frailty`, `gap_until`, `guarded`, `hands`, `home_seen`, `hunger`, `interests`, `messages`, `missed`, `model`, `notes`, `order`, `parents`, `partner`, `pinned`, `plan_next`, `pregnant`, `relations`, `role`, `sex`, `slept_out`, `stage`, `tired`, `trade`, `transit`, `walked`, `widowed_of`, `wounded` |
| `institutions` | `heir`, `kind`, `members`, `name`, `offices`, `order`, `rules`, `succession` |
| `claims` | `by`, `claimant`, `grounds`, `joint`, `of`, `over`, `plots`, `rights`, `since`, `thing`, `until` |
| `offers` | `by`, `closed`, `for`, `get`, `give`, `lots`, `node`, `open`, `taken`, `to`, `until` |
| `agreements` | `day`, `legs`, `made_by`, `node`, `offer`, `parties`, `seeded`, `status`, `witnesses` |

## Versions

| Version | Date | What changed | Decision |
|---|---|---|---|
| 1 | 4 Nov 2026 | First declared shape (above): the fields of every record as the engine stood after [[D4-99 Graves dug by many, over days|D4-99]] | [[D4-100 The world record's shape is declared and versioned|D4-100]] |
| 1 (added within) | 7 Nov 2026 | A resource record (`parcels.res.<key>`) may carry `run_K`, `run_r`, `run_seasons` (the periodic renewal rule); new resource keys `fish` and `salt` (the water pack). Optional: absent means none; no older world holds them. Resource records' own fields are not yet in the declared shape: phase 2's version 2 declares them | [[D4-103 The engine overhaul goes ahead, in phases|D4-103]] |
| 1 (added within) | 7 Nov 2026 | A resource record may also carry `renewal` (a renewal rule's name, overriding its resource's) and `response` (a number or a name: the take's answer to density); a world may name `packs: [...]` (`systems: [...]` read the same way). Optional; absent means the resource's defaults | [[D4-104 Renewal and packs; each stock its own rule|D4-104]] |
| 2 | 8 Nov 2026 | Phase 2 of the engine overhaul (labour): `today.units` (each one's units worked and pushed on, for the night's food); `people.tired` ({day, units}: units off that day, from pushing on and the walk) and `people.walked` (the walk carried, under a unit); `buildings.worn` ({fitting: {used, since}}: wear). A `know` record may carry `practised` (the day a craft was last done, for its fading) and `peak` (its best skill, [[D4-105 Sowing windows are lore, not rules|D4-105]]); a crop record `cause` ("season": sown out of its window, [[D4-105 Sowing windows are lore, not rules|D4-105]]). All absent where PHYSICS labour is at zero | [[D4-103 The engine overhaul goes ahead, in phases|D4-103]] |
| 3 | 8 Nov 2026 | Crops grow by the season ([[D4-106 Can apart from works|D4-106]]): `today.green_cut` and `today.turned` (a crop reaped green, turned under: for their signs); `parcels.dead` (a crop the cold killed, standing until the ground is worked). A crop record (`parcels.crop`, a holding's `crop`) may carry `g`, `progress`, `q`, `n`, `lying`, `stand`, `wintered`, `winter_n`, `stalled`, `no_winter`, `quality`, `never`, `up_day`, `frost_day`; a crop record without `progress` is read as growing at the full rate toward its `ripe_day` | [[D4-106 Can apart from works|D4-106]] |
| 4 | 8 Nov 2026 | `parcels.land`: the land's fixed properties, from the spec's `land:` block ([[D4-112 The land's base fertility, multiplicative|D4-112]]). As built it is read for `base_fertility` (default 1.0) only; absent in every older world | [[D4-112 The land's base fertility, multiplicative|D4-112]] |
| 5 | 9 Nov 2026 (ecology branch) | top level `wild`; `parcels.ecosystem` (with the `wild` pack) | [[D2-199 The wild layer is built on 37.2's own ecology branch|D2-199]] |
| 6 | 10 Nov 2026 (ecology branch) | `today.night_watch` (a night on watch over a field) | [[D2-21 The watch|D2-21]], [[D2-199 The wild layer is built on 37.2's own ecology branch|D2-199]] |
| 7 | 10 Nov 2026 (ecology branch) | containers gain the set things' fields (snares and traps set and left, brief 2) | [[D2-199 The wild layer is built on 37.2's own ecology branch|D2-199]] |
| 8 | 10 Nov 2026 (ecology branch) | buildings `level`, `level_since` (shelter in five levels); containers' carcass and rack fields (`birds`, `burnt`, `cached`, `caught`, `depth`, `dug`, `eaten`, ...; briefs 3 and 4) | [[D2-199 The wild layer is built on 37.2's own ecology branch|D2-199]] |
| 9 | 10 Nov 2026 (ecology branch) | `today` gains the declared hunting parties' fields (brief 4b) | [[D2-199 The wild layer is built on 37.2's own ecology branch|D2-199]] |
| 10 | 13 Nov 2026 | `institutions.model`: a household's model, set when a household is founded in a world that gives its households models (`household_models`); its youths take it at coming of age ([[D4-117 A youth's model is its household's|D4-117]]). Built on branch `peoples-worlds` (from `ecology-hunt2`, whose versions 5 to 9 are on that branch) | [[D4-117 A youth's model is its household's|D4-117]] |
| 11 | 17 Nov 2026 (branch `lake-fixes`) | `buildings.spoilt`: what of a store's fish went off in the night (`{day, items}`), for its smell the morning after; and, outside the declared shape, the wild layer's `wary_seen` (by parcel) and a road trace of kind `fight` ([[W-57 The lake runs' seven engine faults|W-57]], the signs pass of 17 Nov) | [[D4-122 Fish on the hearth rack|D4-122]] (built with it); signs_pass_17nov.md |
| 16 | 8 Dec 2026 | nodes `xy`: where the place lies ([x, y] km, y north), copied from the world file's node where it has one (generated worlds); absent in hand-made worlds. A road's heading in what people see ('to the north') reads it | [[D4-100 The world record's shape is declared and versioned|D4-100]] ([[W4-1 Node positions|W4-1]]) |

**Before version 1 (version 0).** Runs from 24 Oct to 4 Nov have a journal but no number. These are the known changes to the
shape in that time, reconstructed from the decisions. The list is incomplete; the git history of `cybertron2/engine/` is the
authority.

| Change | Decision |
|---|---|
| `today.route`, the day's chain of parcels. Runs before it have none; c2viz derives `routes_derived` | [[D4-62 A day is one chain of parcels in the order of one's acts|D4-62]] |
| buildings in spaces: `rooms [{kind, floor, storey}]`, `size`, fittings by floor | [[D2-154 One unit of space at every level|D2-154]], [[D2-155 Storage takes space|D2-155]] |
| clearing land: parcels `clearing`, `was`; clearing for building: `clearing_built` | [[D4-60 New ground can be cleared for fields|D4-60]], 02zh §8 |
| tags: herds and containers `tag`, top-level `tag_seq` | [[D4-68 Short tags, and names given|D4-68]] |
| events at their spot, for their signs: parcels `fight`, `hunted`, `slaughter`, `meeting`; buildings `fire_hit`, `raided`, `theft`, `broke`; herds `driven` | [[D4-71 A slaughter shows itself|D4-71]], [[D4-74 Events and their aftermath show themselves as bundles|D4-74]] |
| herds wandering, splitting and on roads: `with`, `pack`, `pos`, `strayed_in`, `split_of`, `split_day`, `lost`, `gone` | [[D2-117 Herds can wander far|D2-117]] to [[D2-132 Gates open and close by themselves|D2-132]] |
| plot shares: parcels `shares`; claims `plots` | [[D2-163 Land is held in plot shares within a parcel|D2-163]], [[D2-172 A field carries one crop for each holding on it|D2-172]] |
| a death the survivor has not learned of: people `widowed_of` | [[D4-88 A partner's death is not shown by the partner line till it is known|D4-88]] |
| goods at a door stay the house's: containers `door` | [[D4-89 Goods left at a door stay the house's|D4-89]] |
| a begun fitting shown on its building: buildings `fitting_work` | [[D4-91 A fitting begun shows on its building|D4-91]] |
| what an act drew from the stores: `today.drawn` | [[D4-96 Using the store at home|D4-96]] |
| graves dug over days and cairns after burial: containers `grave`, `cairn_day`, `cairn_by` | [[D4-99 Graves dug by many, over days|D4-99]] |
| one fish stock a water body: top-level `waters` {body: {kind, parcels, fish}}; each parcel on it holds the same record (version 11) | [[D2-229 One fish stock per water body|D2-229]] |
| gear as goods with two lives and placed gear (version 13): containers `pieces` {item: [{life, rot, of, barked, torn}]} and a set thing's `household` (with the set fields `catch`, `caught`, `crew`, `robbed`, `robbed_by` listed); a set's `set` holds `gear`, `pieces`, `state`, `tended`, `lost`, `night`, `full`; parcels (and field holdings) `strips` and `strip_dug` for the flax strip | [[D2-305 Acts on held things take the thing as their target, by tag or a known…|D2-305]], [[D2-310 Lives counted in nights|D2-310]] |
| keeping, stores and the book (version 14): containers `lot` (a loading in a processing container: process, item, wait, into, ratio, by, household, day, kg, nights, had, out, done, got) in place of `rack`; buildings `smoke` (the smokehouse's fire: tended, by, night, lit, had, fuel), `boiled` (a brine pan's last boiling), `vermin` (where last night's vermin took most); top-level `books` ({"household:<id>" or "person:<name>": {rules, n, proposals}}); people `chore_carry` (a chore's fraction carried until whole); `today.book` (what the book did) | [[D2-282 Standing rules support conditional actions conditioned on state…|D2-282]], [[D2-284 A smokehouse's capacity comes from the racks fitted, about 250 kg of…|D2-284]], [[D2-295 Each depth of cure is its own good|D2-295]], [[D2-296 Fallbacks are assignable by the household's standing rules|D2-296]], [[D2-301 A person's own rules and standing fallback come before every…|D2-301]], [[D2-279 Stores, as answered|D2-279]] |
| signs, people and worlds (version 15): `today.day_watch` (a day's watch over a place, a herd or a building: [[D2-320 Crop protection stays as it is for now|D2-320]]); people `livelihood` (the livelihood line, written by the world's fill: u9 §2.2, u11 §1) and `crafts_first` (the household's livelihood crafts, shown first: u9 §2.3); buildings `keeper` (a holding's keeper: u11 §2.3); `wild.river` ({node: the river's night record}: u8 §1) | [[D2-314 The eleven act shapes are the verb list|D2-314]], [[D2-320 Crop protection stays as it is for now|D2-320]], [[D2-325 Some river signs are for anyone|D2-325]], [[D2-330 The worlds' defaults as proposed|D2-330]] |
| a weir seeded built (version 17): buildings `crew`, `gap` and `sections`, which the engine already read from a world file (a weir's crew and sections, a weir's or a mill's gap) but the shape did not list; a generated world now holds a weir (the society rebuild, [[DV-6 All generator code|DV-6]]) | [[D2-209 Brief 5 (river and water) is built|D2-209]], [[D2-210 The weir in sections, capped, with upkeep by the river|D2-210]] |
| beasts that grazed a parcel tonight (version 18; 17 on claude/arch-overhaul until [[WV-8 The lean generator rebuild, built|WV-8]]'s version 17 reaches main): parcels `grazed` {day, head}, written by herding's feed through the parcels' owner, read by farming's grazed stubble | [[QA-79 Grazed stubble once a night per field, not once per herd|QA-79]] (default taken), [[DA-24 The restructure's goal is locality|DA-24]] |
| farming's record of each parcel off the parcel (version 19; 18 on claude/arch-overhaul): top-level `farming` {crops: {parcel: record}}; each parcel's `crop`, `fertility`, `broken`, `last_crop`, `last_kind`, `fallow_since`, `shares`, `held_whole`, `works`, `strips`, `strip_dug` and `dead` move from the parcel to its record there, which every parcel has from the world's seeding (its soil, works and crop); the parcel holds none of them. Tables inside a top-level record are declared in `NESTED`; the record's types in farming's state (FIELDS, LATER) | [[DA-24 The restructure's goal is locality|DA-24]] (item 3), [[QA-86 Every parcel has a farming record, whatever its cover and whether…|QA-86]], [[QA-87 A feature's own records declared in the world's shape|QA-87]] (defaults taken) |

## What readers should do

- Read `world_schema` from the checkpoint, or 0 if absent.
- A reader that needs a field added after the run's version must treat it as absent.
- An upgrade chain, so that readers always see the current shape, is proposed in proposals/run_data_interface.md.

## Sources

proposals/run_data_interface.md; cybertron2/engine/schema.py; spec/record/journal.md (the journal's own `schema`, which versions
its tables, not the world inside them).

*Current as of 8 Dec 2026: [[D4-100 The world record's shape is declared and versioned|D4-100]], [[D4-103 The engine overhaul goes ahead, in phases|D4-103]] (version 2), [[D4-104 Renewal and packs; each stock its own rule|D4-104]], [[D4-106 Can apart from works|D4-106]] (version 3), [[D4-112 The land's base fertility, multiplicative|D4-112]] (version 4), [[D4-117 A youth's model is its household's|D4-117]] (version 10), [[D2-229 One fish stock per water body|D2-229]] (version 11, 17 Nov), [[D2-305 Acts on held things take the thing as their target, by tag or a known…|D2-305]] and [[D2-310 Lives counted in nights|D2-310]] (version 13, 23 Nov), u4 to u6 (version 14, 23 Nov, [[W-99 Build stage 3, keeping, stores and the household book|W-99]]), u8, u9 and u11 (version 15, 23 Nov, [[W-100 Build stage 4, signs, people and worlds|W-100]]); version 16 (nodes `xy`, 8 Dec, [[W4-1 Node positions|W4-1]]); [[D2-209 Brief 5 (river and water) is built|D2-209]] and [[D2-210 The weir in sections, capped, with upkeep by the river|D2-210]] (version 17, 8 Dec, [[WV-8 The lean generator rebuild, built|WV-8]]); parcels `grazed` (version 18, 9 Dec, [[WA-21 The locality queue|WA-21]], [[QA-79 Grazed stubble once a night per field, not once per herd|QA-79]]); farming's record of each parcel (version 19, 9 Dec, [[WA-21 The locality queue|WA-21]], [[QA-86 Every parcel has a farming record, whatever its cover and whether…|QA-86]], [[QA-87 A feature's own records declared in the world's shape|QA-87]]); versions 5 to 9 from the wild layer's branches, merged to main 16 Nov.*
