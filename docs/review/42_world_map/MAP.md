# The world map

Rendered by `render.py` from the files in this folder; do not edit by hand. Design only, in discussion (`docs/cybertron2/proposals/world_skeleton.md`). Conventions: `README.md`.

Mapped against `claude/arch-overhaul` at `3cd436f2`, world schema 18.

## Size: the map against the engine

| Part | Lines | Share of the engine's lines |
|---|---|---|
| level 0, the ontology | 132 | 0.3% |
| level 1 and 2, types and kinds | 776 | 1.7% |
| level 3, features | 2855 | 6.4% |
| level 4, tables | 1396 | 3.1% |
| level 5, webs, mechanisms, the day | 477 | 1.1% |
| **the whole map** | 5636 | **12.7%** |
| the engine | 44524 |  |

19 types, 33 features, 61 row types, 437 fields (61 structure, 50 fact, 249 state, 77 bookkeeping), 328 operations, 294 queries, 13 webs, 19 mechanisms. Confidence in a field's level: 280 high, 137 medium, 20 low.

## Level 1: types

| Type | Realm | Families | What | Structure | Fact | State | Bookkeeping | Kinds | To retire |
|---|---|---|---|---|---|---|---|---|---|
| **agreement** | society | record | What two parties agreed when an offer was taken: its legs, paid at once or left owing and settled day by day. | 4 |  | 5 |  | 3 | 0 |
| **body** | world | body, holder | The physical person: where they are, what state their body is in, what they carry, and when they were born and died. | 2 | 8 | 14 | 3 | 5 | 0 |
| **book** | society | record | A household's or a person's standing rules for the routine: where goods are kept, what is eaten first, how the meal is shared, what is done with spare time. |  |  | 2 | 1 | 2 | 0 |
| **building** | world | made_thing, holder, place | A built thing on a lot: its rooms and fittings, how sound it is, the work under way on it, its door, its hearth and the words written on it. | 3 | 2 | 24 | 6 | 6 | 1 |
| **claim** | society | record | One party's claim over a parcel, building or herd, with the rights it carries and the grounds it rests on. | 3 |  | 7 | 1 | 4 | 0 |
| **container** | world | holder | Anything that holds goods: a person's hands, a building's store, or a thing lying at a spot (a heap, a cache, a lot on a rack, a body, a carcass, set gear). | 8 | 2 | 28 | 2 | 11 | 3 |
| **herd** | world | grouping, body, stock | A group of kept beasts of one kind standing together on a parcel or a stretch of road, counted by class (cows, oxen, bulls, young). | 5 |  | 12 | 11 | 4 | 0 |
| **institution** | society | record, grouping | A standing group of people with a head and rules of its own; today only the household. | 3 |  | 5 | 1 | 1 | 0 |
| **knowledge** | mind | store | The crafts one person knows: for each craft a level, a skill and the counts that move them. |  |  | 4 | 9 | 5 | 0 |
| **mind** | mind | store | What one person remembers, has noted, believes and intends: one store per person. |  |  | 25 | 4 | 2 | 1 |
| **offer** | society | record | A proposed exchange made face to face: what the offerer gives and wants, to one person or to anyone there, in lots. | 4 |  | 7 |  | 3 | 0 |
| **parcel** | world | place | A piece of ground inside a place, of one cover and a size in plots, holding stocks; the unit where work is done and things stand. | 2 | 10 | 5 | 2 | 12 | 0 |
| **person** | society | record | Who a person is among others: their kin, partner, line, livelihood and standing, and which model plays them. | 1 |  | 9 | 1 | 0 | 1 |
| **place** | world | place, grouping | A named place (a village, a camp, a wild spot) that groups parcels; people are at a place, roads join places, and weather is drawn for each place. | 2 | 1 | 1 |  | 0 | 0 |
| **road** | world | place, made_thing | A way between two places, one stretch a day of its length, each stretch with a terrain and landmarks; a place in its own right while one is on it. | 2 | 4 |  |  | 4 | 0 |
| **run** | run |  | the engine's own record of one run inside the world's state: the day counter, the id counter, today's events, the action record, the day's working record and the log of nights | 2 |  | 4 | 4 | 3 | 0 |
| **trace** | world | mark | Something a party leaves on a stretch of road (tracks, ruts, ashes, the marks of a fight) that later travellers may notice until it fades. | 3 | 3 |  | 1 | 4 | 0 |
| **water_body** | world | grouping, stock | A lake or a reach of river: the water parcels on it share one stock of resident fish. | 3 | 1 |  |  | 2 | 0 |
| **wild_area** | world | grouping, stock | one piece of the generated land as the wild sees it: a village's own land (home), the ring round it, or a block of the wild between, with the animals and wild food on it | 5 | 14 | 6 | 7 | 3 | 0 |

## Level 2: kinds of each type

| Type | Kind | What | Registered by |
|---|---|---|---|
| agreement | done_at_once | every leg paid when struck; kept as a record | agreements |
| agreement | standing | has a promise, instalments or work still owing | agreements |
| agreement | seeded_debt | a debt in arrears the world begins with | agreements |
| body | infant | eats half, must be cared for and carried, has its own risks of dying | life |
| body | child | eats by the world's dial, is minded, does the head's standing order, is not played by a model | life |
| body | youth | a played person with fewer units and a smaller ration | life |
| body | adult | full units; may partner, try for a child, head a household | life |
| body | elder | fewer units; a risk of dying that doubles with age | life |
| book | household | the household's book; only its head writes, members propose | book |
| book | person | one's own book; its rules come before the household's | book |
| building | house | rooms in wattle, timber or stone, with a store; where people sleep if it has beds | building |
| building | camp | a shelter put up in a day that falls in after its nights; a small store, a fire ring | building |
| building | monument | a carved post, standing stone or cairn: no rooms or store to speak of, three places for lines | building |
| building | weir | a monument across a river with sections, a gap and a crew, and traps of its own | wild |
| building | smokehouse | a building whose racks run a smoking process; keeps a work floor free and can catch fire | processing |
| building | workplace | a building named for the fitting worked in it (mill, oven, forge, salt house); a kind only in livelihoods' words | livelihoods |
| claim | held | a holding claim with all rights | claims |
| claim | granted | leave given by a holder: access, or access and withdrawal, for a night, some days or until revoked | claims |
| claim | disputed | a claim on another's building or herd; carries no rights while the holder stands | claims |
| claim | plots | a claim of some plots of a field, pasture or meadow | claims |
| container | hands | what one person carries; made with the person, never unmade | goods |
| container | stock | a building's store; where its goods lie inside (bins, sacks, floor) is worked out, not stored | goods |
| container | heap | goods left in the open at a spot: nobody's; a pack if small | goods |
| container | cache | goods hidden under brush or buried; adds hidden and untaught | goods |
| container | door_pile | what would not fit in a store, or a household's woodpile, lying at the door | building |
| container | lot | one loading waiting on a rack, in a tub or on the ground to become another good; adds the lot record | processing |
| container | remains | a dead person's body and what they carried; adds the burial fields | life |
| container | grave | remains once buried, in a grave or under a cairn | life |
| container | carcass | a dead beast: its meat, offal and hide as goods that rot; can be burned, cached by a bear, picked by birds | life |
| container | set_gear | snares, traps, a net or a line set at a spot: laid gear apart from the catch; adds set, catch and who it is of | wild |
| container | weir_traps | a weir's own traps: set gear worked by the weir's crew | wild |
| herd | cattle | the one kind of kept beast: four classes, milk, calves, dung, meat, hide and tallow | herding |
| herd | pack_ox | one ox split off and led on the road by a person with a harness; carries a load, eats hay from it | herding |
| herd | strays | a group that broke off a herd; rejoins it when they stand on the same parcel held the same way | herding |
| herd | lost_herd | a herd loose on a stretch of road: drifts, loses head, may come home, stray to the far end or be gone | herding |
| institution | household | people who share stores, homes and a head; the unit rights and meals are read through | households |
| knowledge | basic | known to everyone without a record; skill within a narrow range | knowledge |
| knowledge | simple | a learning class: quick to learn, likely to succeed untaught | knowledge |
| knowledge | practised | a learning class: the default for a trade | knowledge |
| knowledge | skilled | a learning class: slow past half its range without a teacher | knowledge |
| knowledge | hard | the hunt's own curve and counters (the older record) | wild |
| mind | rewriting | one memory rewritten each stretch within a budget that grows with age | memory |
| mind | appending | a short new memory each stretch, the last six shown, plus the engine's list of marked events | memory |
| offer | to_one | to a named person; open for the day | exchange |
| offer | to_anyone | to anyone at the place; open while the offerer stays, or until its day | exchange |
| offer | on_road | made in a meeting on the road; open while the meeting lasts | exchange |
| parcel | forest | trees, young growth and dead wood as three stocks; hides what is in it | woods |
| parcel | scrub | young growth and dead wood; a thinned forest, or rough ground | woods |
| parcel | field | ground that is sown; farming keeps a crop and soil record for it | farming |
| parcel | pasture | grass stock for grazing | herding |
| parcel | meadow | grass stock, cut for hay or grazed | herding |
| parcel | water | fish, shallows; may be on a water body | waters |
| parcel | built | ground that buildings stand on; no grass | building |
| parcel | rock | seam and quarry stocks | land |
| parcel | heath | rough grazing | land |
| parcel | moor | rough grazing | land |
| parcel | fen | wet ground, wild plants and fowl | land |
| parcel | saltmarsh | salt and coastal plants | land |
| road | track | a road a cart can pass | roads |
| road | path | a road on foot only | roads |
| road | bare | a road made to hold nothing (no stretches' life, no meetings): a switch for a comparison arm | roads |
| road | hidden_way | an end that only those who found it know, until use wears it to a path | roads |
| run | event | one thing that happened at a place: id, day, place, kind, actor, target, about, text, salience, tags, sense, concerns, plus free extras | kernel |
| run | act_record | one act done: day, actor, verb, tech, for, node, plus free extras (site, to, item, qty, theft, hidden) | kernel |
| run | night_record | one night: day, cold, weather, ate, short, missed, deaths, slept, hearth, spoiled, fights, departed, care, life, farm, road, fuse, book and what the day's end adds (cost, offers, teaching, thefts) | day |
| trace | tracks | footprints; three days; plainer in lying snow | roads |
| trace | ruts | a cart's ruts; sixty days | roads |
| trace | ashes | a fire's ashes; ten days | roads |
| trace | fight | the marks of a fight; that day and the next | roads |
| water_body | lake | one stock for the whole lake | waters |
| water_body | river | one stock a reach | waters |
| wild_area | home | a place's own parcels; the only areas whose crops, stores, herds and parcels' stocks the wild touches | world_build |
| wild_area | ring | unheld land within 2.5 km of a place, given to the nearest place; where groups gather before they come in | world_build |
| wild_area | wild | a block of about 8 km of the rest of the land; reached only by a far hunt, by ranging packs and by the runs | world_build |

## Facts: shared physical quantities and who may change them

| Fact | Type | Unit | Changed by | Read by | Sure? |
|---|---|---|---|---|---|
| body.alive | bool |  | body.kill | agreements, book, conflict, day, exchange, households, kernel, life, play, record, roads, talk, wild | high |
| body.attack | float | strength | body.make | conflict | med |
| body.born | int | day (negative before the run; none in an undated world) | body.make | households, life, livelihoods, memory | high |
| body.defence | float | strength | body.make | conflict | med |
| body.frailty | float | chance of dying a night once starving | body.make | day | med |
| body.hunger | 0 / -1 / -2 | fed, hungry, starving | body.feed, body.starve, body.chill, body.hurt, body.poison | acts, book, day, kernel, life, perception, prompt, wild | high |
| body.sex | m / f / empty |  | body.make | life | high |
| body.wounded | bool |  | body.hurt | kernel, prompt | high |
| building.fire | bool |  | building.hearth_fire | body, book, day, life, processing, prompt | high |
| building.warm | 0 to 1 | share of its floor kept warm | building.hearth_fire | day | med |
| container.eaten | 0 to 1 | share of a body's flesh | life.eat_flesh |  | med |
| container.goods | {item: amount} | the item's own unit (kg for most) | goods.move, goods.make, goods.use_up | acts, agreements, body, book, building, conflict, day, exchange, gear, kernel, knowledge, life, livelihoods, processing, roads, wild, woods | high |
| crop_plot.broken | float | plots | farming.seed, farming.break_ground, farming.turn_under, farming.sow, farming.become_field, farming.follow_claims |  | med |
| crop_plot.fertility | float | multiplier on yield (1.0 the land's base) | farming.seed, farming.grow, farming.rest, farming.graze_stubble, farming.manure, farming.turn_under, farming.pull_flax, farming.become_field, farming.follow_claims |  | high |
| fish_run.pulses | list of shoals: kind, head, stretch, bound for, direction, held | head | wild.run_night, wild.fish_a_run, wild.hunt |  | med |
| parcel.cover | one of COVERS |  | land.clear_to_field, land.clear_for_building, woods.thin_or_recover | acts, building, claims, exchange, farming, herding, knowledge, land, livelihoods, perception, prompt, roads, weather, wild, woods | high |
| parcel.ecosystem | name of a plant community |  | world_build | wild | med |
| parcel.grazed | {day, head} | head | herding.graze | farming | high |
| parcel.ground | wet, hill or none |  | world_build | farming, wild | high |
| parcel.height | rank 0 to 3 |  | world_build | land, weather | high |
| parcel.land | block of fixed properties | elevation m, exposure, texture, held_mm, drain_rate, depth m, base_fertility, river, ford, water_body | world_build | farming, waters, weather, wild | high |
| parcel.res | stocks by key, each {S, K, r, and its rule's own keys} | per stock (timber, firewood, kg, head) | world_build, land.draw_stock, land.add_to_stock, land.regrow, land.cap_stock, land.clear_for_building, woods.grow, woods.leave_brash, waters.share_stock, herding.graze, herding.dung, wild.forage, wild.swing_year | acts, day, herding, land, perception, roads, waters, weather, wild, woods | high |
| parcel.side | one of centre, north, east, south, west |  | world_build | land, roads | med |
| parcel.size | int | plots | world_build | acts, building, claims, exchange, farming, herding, land, wild, woods | high |
| parcel.was | a cover or none |  | land.clear_to_field, land.clear_for_building, woods.thin_or_recover | woods | low |
| place.xy | [x, y] | km, y north | world_build | weather | high |
| river_night.flow | one of low, normal, high, spate, flood |  | wild.record_river_night |  | med |
| river_night.ice | one of open, edges, over |  | wild.record_river_night |  | med |
| road.ends | {place: {side, parcels, hidden, worn, used}} |  | world_build, roads.wear_way, roads.grow_back | herding, land, roads | low |
| road.stretches | [{terrain, landmarks: [{kind, state?}]}] |  | world_build | roads | med |
| road.terrain | one of TERRAIN, or none on a bare road |  | world_build |  | high |
| road.track | bool |  | world_build | roads | high |
| trace.day | int | day | roads.leave_traces, roads.settle_meeting |  | high |
| trace.n | int | people | roads.leave_traces, roads.settle_meeting |  | high |
| trace.toward | text |  | roads.leave_traces, roads.settle_meeting |  | med |
| water_body.fish | a stock {S, K, r, renewal, ...} | fish | world_build, land.draw_stock, land.regrow, land.add_to_stock | wild | high |
| wild_area.carrion | number | kg | wild.ecology_day, wild.hunt, wild.feed_on_the_dead |  | med |
| wild_area.cover | km2 by cover | km2 | world_build |  | med |
| wild_area.eco | km2 by ecosystem | km2 | world_build |  | med |
| wild_area.elevation | number | m | world_build |  | high |
| wild_area.game | head per km2 by kind of animal | head/km2 | wild.seed_wild, wild.ecology_day, wild.hunt, wild.set_gear_night, wild.run_night, wild.fish_a_run, wild.rare_regime, waters.fill_wild | waters | high |
| wild_area.km2 | number | km2 | world_build |  | high |
| wild_area.lake_km2 | number | km2 | world_build |  | high |
| wild_area.old_wood_km2 | number | km2 | world_build |  | med |
| wild_area.river_km | number | km | world_build |  | high |
| wild_area.rock | number | share | world_build |  | high |
| wild_area.temp | number | deg C | world_build |  | high |
| wild_area.texture | share by soil texture | share | world_build |  | high |
| wild_area.wet | number | 0 to 1 | world_build |  | high |
| wild_area.wild_food | amount by food (grass, browse, heather, mast, nuts, fruit, seeds, roots, fish, ...) | kg/km2 | wild.seed_wild, wild.ecology_day, wild.wild_eats_parcel_food |  | med |

## Fields that sit on one type's record but belong to another feature

State and bookkeeping declared on a kernel type, by the feature that authors it. Under the design each moves to that feature's own record on the thing.

| Author | Fields |
|---|---|
| building | 25 |
| wild | 24 |
| herding | 24 |
| life | 19 |
| perception | 15 |
| knowledge | 13 |
| households | 9 |
| roads | 8 |
| claims | 8 |
| body | 7 |
| memory | 7 |
| exchange | 7 |
| conflict | 6 |
| agreements | 5 |
| goods | 5 |
| book | 4 |
| land | 4 |
| play | 3 |
| world_build | 3 |
| kernel | 3 |
| day | 3 |
| processing | 2 |
| gear | 2 |
| prompt | 2 |
| livelihoods | 2 |
| talk | 1 |

## Level 3: features

Roles: the kernel knows no feature; a mechanism is floor every feature stands on or registers into; the harness runs a world from outside it; a feature has content of its own.

| Feature | Role | Realm | Status | Modules | Lines today | Records | Operations | Queries | Reads | Requires | Verbs | Open |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **kernel** | kernel | run | core | 13 | 2443 | 0 | 7 | 16 | 35 | 5 |  | 7 |
| **acts** | mechanism | run | core | 6 | 3120 | 0 | 7 | 10 | 37 | 6 | gather, work, make, set, tend, rest | 8 |
| **day** | mechanism | run | core | 3 | 2069 | 0 | 15 | 6 | 40 | 8 |  | 6 |
| **perception** | mechanism | run | core | 7 | 3557 | 0 | 11 | 16 | 25 | 8 | watch, name | 11 |
| **prompt** | mechanism | run | core | 5 | 3473 | 0 | 2 | 11 | 26 | 6 |  | 7 |
| **webs** | mechanism | run | proposed | 0 | 0 | 0 | 3 | 2 | 0 | 3 |  | 2 |
| **goods** | mechanism | world | core | 1 | 207 | 0 | 9 | 5 | 2 | 3 | move, take | 5 |
| **land** | mechanism | world | core | 6 | 726 | 0 | 12 | 9 | 13 | 3 |  | 7 |
| **play** | harness | run | core | 8 | 1058 | 0 | 8 | 4 | 2 | 5 |  | 4 |
| **record** | harness | run | core | 4 | 859 | 0 | 6 | 7 | 4 | 2 |  | 3 |
| **world_build** | harness | run | core | 1 | 639 | 0 | 8 | 2 | 0 | 3 |  | 5 |
| **knowledge** | feature | mind | core | 4 | 920 | 0 | 9 | 10 | 7 | 5 | teach, learn | 4 |
| **livelihoods** | feature | mind | core | 1 | 521 | 0 | 1 | 4 | 12 | 5 |  | 3 |
| **memory** | feature | mind | core | 2 | 315 | 0 | 10 | 8 | 5 | 2 |  | 3 |
| **agreements** | feature | society | core | 1 | 466 | 1 | 5 | 4 | 12 | 3 | release | 5 |
| **book** | feature | society | core | 1 | 1418 | 1 | 7 | 10 | 16 | 6 | rule | 7 |
| **claims** | feature | society | core | 0 | 0 | 0 | 9 | 9 | 10 | 3 | claim, host, grant, revoke | 13 |
| **conflict** | feature | society | core | 3 | 541 | 0 | 11 | 4 | 17 | 7 | attack, guard | 8 |
| **exchange** | feature | society | core | 0 | 0 | 0 | 6 | 3 | 12 | 4 | give, accept, withdraw | 4 |
| **households** | feature | society | core | 0 | 0 | 0 | 11 | 7 | 11 | 4 | join, admit, leave_household, found, partner, part, order | 10 |
| **talk** | feature | society | proposed | 1 | 227 | 0 | 5 | 2 | 4 | 4 | meet, come | 3 |
| **body** | feature | world | core | 5 | 392 | 0 | 10 | 4 | 7 | 5 | sleep | 4 |
| **building** | feature | world | carved | 16 | 2531 | 2 | 22 | 19 | 8 | 9 | build, write, erase, fire | 7 |
| **farming** | feature | world | carved | 8 | 2091 | 2 | 17 | 10 | 14 | 10 |  | 11 |
| **gear** | feature | world | carved | 9 | 913 | 1 | 8 | 7 | 4 | 4 |  | 3 |
| **herding** | feature | world | carved | 10 | 1938 | 0 | 20 | 14 | 16 | 11 | drive | 9 |
| **life** | feature | world | carved | 8 | 802 | 1 | 15 | 14 | 21 | 10 | try | 6 |
| **processing** | feature | world | carved | 5 | 896 | 1 | 8 | 11 | 14 | 5 |  | 3 |
| **roads** | feature | world | carved | 7 | 1139 | 0 | 12 | 9 | 21 | 5 | travel | 6 |
| **waters** | feature | world | carved | 3 | 142 | 0 | 3 | 2 | 3 | 2 |  | 2 |
| **weather** | feature | world | carved | 6 | 782 | 0 | 0 | 17 | 8 | 3 |  | 7 |
| **wild** | feature | world | carved | 42 | 10104 | 16 | 47 | 36 | 39 | 13 |  | 14 |
| **woods** | feature | world | carved | 6 | 235 | 0 | 4 | 2 | 8 | 4 |  | 5 |

### What each feature reads of others

| Feature | Reads |
|---|---|
| acts | body: hands, at, stage, hunger; building: fittings, stock, parcel, name, door; claim: claimant, rights, grounds; container: goods, kind, parcel, by, door, in, hidden, grave, buried, cairn, beast, of, cached, crew, set, tag; institution: members, rules, name; knowledge: level; mind: kin; parcel: res, cover, size, name |
| agreements | body: alive; claims: claims_on, party_store, takeable; container: goods, kind, of; farming: holdings; households: household_of, members, head; run: acts |
| body | body: stage, pregnant; building: structure, condition, fire; container: goods; weather: cold |
| book | body: alive, stage, hunger; building: fittings, fire, room_for; claims: claims_on, takeable; container: goods, kind, of; households: household_of, head, members; mind: today; processing: state_of |
| building | claim: rights; container: goods, kind, door, day, hidden; parcel: cover, size |
| claims | building: unfinished, fittings; container: kind, of; households: household_of, head, members; institution: rules; parcel: size, cover |
| conflict | body: alive, stage, attack, defence; building: structure, door, fittings, name; claims: homes, may_take; container: goods, by, crew, household; parcel: name; perception: chance_of, bundle_roll |
| day | body: alive, at, transit, stage, hunger, missed, frailty, hands, arrived, arrived_by, came_from; building: node, fittings, structure, condition, fire, fire_out, warm, stock, works, unfinished; container: kind, goods, of, door, hidden, beast, died, set, buried, burnt; mind: plan_next; offer: open, by, node, until; parcel: res; person: parents, model; run: events |
| exchange | body: alive; claims: rights, party_store, takeable, may_take; container: goods; farming: holdings; households: acting_for, household_of; parcel: cover, size, name |
| farming | herding: herds_at, working_beasts, not_ready, where; institution: name; land: fence_need; parcel: cover, size, ground, land, name, fence, grazed; weather: cold |
| gear | body: hands; container: goods, kind, set |
| goods | body: hands; building: stock |
| herding | body: transit; building: fittings; farming: standing, main_crop; land: steps_between, fence_need; parcel: cover, name, res, fence, size; road: days, ends; weather: cold, visibility, values |
| households | body: alive, stage, born; book: rules_shown; building: fittings, unfinished; claims: homes; exchange: offers_here; parcel: meeting; person: role, relations |
| kernel | body: alive, at, transit, hands, stage, hunger, wounded, arrived, arrived_by, tired; building: node, stock, door, fittings, unfinished; claim: thing, claimant, rights, grounds, until, joint; container: kind, of, node, goods, door, in, hidden; institution: kind, members, offices, rules; mind: places; offer: node; place: unexplored |
| knowledge | body: stage; claim: claimant; container: goods; households: members; life: lifespan; parcel: cover; person: trade |
| land | body: transit; building: tier, fittings; farming: main_crop; herding: grazing_at; parcel: cover, size, side, height, res; road: ends; weather: stock_context, felled |
| life | body: alive, sex, born, hunger; building: structure, condition, fire, fire_out, exposure; claim: claimant; container: goods; households: members, head; institution: heir, order, succession, rules; person: parents, partner, model; weather: cold |
| livelihoods | body: born, stage; building: monument, fittings; claim: claimant; claims: holders; container: goods; herd: kind; households: members; life: lifespan; parcel: cover; person: role |
| memory | body: stage, born, days_old; life: lifespan; person: model |
| perception | body: hunger, stage, guarded, slept_out, arrived, ate_raw; building: fire_hit, raided, theft, broke, fittings; container: tag, hidden, body; knowledge: practised; parcel: cover, res, fence, fight, hunted, slaughter; run: events, today; weather: visibility, weather |
| play | body: alive; person: model |
| processing | building: fittings, fire, structure, unfinished, stock, parcel, node, monument; container: goods, kind, in, door, parcel, hidden |
| prompt | body: stage, hunger, tired, wounded; building: fittings, condition, fire; herd: count; knowledge: level; mind: days, memory, kept, beliefs, places, kin, notes, pinned; offer: give, get; parcel: cover, fence; perception: reached_today, place_view, beliefs_lines; person: livelihood, crafts_first |
| record | body: at, transit, alive; run: log |
| roads | body: transit, alive; building: tier, condition; container: goods, kind; land: shows_a_way, parcels_of; parcel: cover, side, res; place: name; road: days, track, stretches, ends; weather: weather, since_heavy_rain, snow_lying, spell, visibility |
| talk | body: at, alive; building: fittings; parcel: meeting |
| waters | parcel: land, res; wild_area: game |
| weather | farming: main_crop; parcel: height, cover, res, land; place: xy; road: days; run: events |
| wild | body: hands, hunger, alive, stage; building: fittings, structure, condition, unfinished, monument, mending, broke; container: goods, kind, set, catch, by, household, crew, depth, dug, cached, body; crop_plot: crop; herd: kind, count, young, cows, oxen, bulls, watched, name; parcel: cover, res, size, ecosystem, fence, land, ground; water_body: fish |
| woods | container: goods; herding: grazing_at; parcel: cover, size, res, was; weather: weather, stock_context |

### What each feature requires of others

| Feature | Of | Needs | Why |
|---|---|---|---|
| acts | every feature with a verb | a handler taking (here, mind, act, party) and returning a line or refusing | dispatch is one table of 40 |
| acts | every feature with crafts | craft rows with a verb, units, a yield of a registered kind, a site rule, inputs, tools, tags | one handler works every craft from its row |
| acts | knowledge | resolve a craft from words; where it can be done here; what is short; whether it is ready; skill; practise | the craft handler asks knowledge at seven points |
| acts | goods | transfer, create, destroy, wear; fetch and use up across containers in order | every act's goods move through them |
| acts | packages | yield kinds; the work hooks lead, check, meet, extra, notices, ready, tend; faces; sets | wild and woods join the craft handler without being named |
| acts | claims | rights of a person on a thing; claims on a thing | using what others hold is allowed, seen and worded |
| agreements | goods | a hook after every move of goods, with who caused it and by which verb | paying a debt is a give; the credit is taken from the move itself |
| agreements | acts | the record of each act and whom it was done for | work legs are met by days worked for the payee |
| agreements | kernel | the calendar | 'by autumn day 8' is read as a run day |
| body | building | the sleeping place's structure, warmth, hearth and whether its fire is lit | the night's food need depends on shelter |
| body | weather | whether the night is cold at a place | cold raises the need and can fell an unsheltered person |
| body | goods | what a person may eat from tonight, in order | the meal draws on hands and the house's store |
| body | life | ration_factor (an infant's, a child's, a pregnancy's food) | the need is scaled by age and pregnancy |
| body | goods | a container of kind remains, made at a death, holding what the dead carried | kill leaves a body |
| book | goods | a hook after goods are created in a container, and moving goods | sorting arrivals by keep rules |
| book | acts | to run an ordinary act for a person and know its units | do rules |
| book | processing | the state of a vessel or rack (done, in process, fire out) | conditions on a process |
| book | building | room left in a store for an item | keep rules move only what fits |
| book | perception | what each person noticed today, as text | the 'seen' conditions match words in what was noticed |
| book | claims | which buildings a household holds | a rule may only name the household's own places |
| building | goods | goods.move, goods.make, goods.use_up | materials are used up from stores; overflow is moved |
| building | weather | whether a place is cold or wet tonight | breaks, wear in levels, paint fading, a camp's fire |
| building | knowledge | a person's level in a craft and their trade | who may build what, and a mason's work in stone |
| building | claims | who has rights over a building | overflow looks for the same household's next store: physics asking whose (see open) |
| building | the fittings table | materials, units, spaces, wear and what each does | fit, wear_fitting, floor |
| building | wild | a monument's own repair and upgrade (a weir's sections) | repair and rebuild hand a weir to the wild's rule |
| building | processing | the lots hung inside a building | where goods lie: vermin reach hung lots at a lower rate (from stores) |
| building | book | the household's keep rules | the sort honours what the household says goes where (a society input to a physical sort; from stores) |
| building | claims | which household holds a building | to find that book (from stores) |
| claims | farming | to be told when the claims on a parcel change | a field's holdings, soil and standing crop follow the plots (the parcel.claims hook) |
| claims | households | who belongs to and heads a household | a member's rights are read through the household's claim |
| claims | life | to be told of a death | inheritance |
| conflict | body | harm (a wound, hunger) and death with a cause and a killer | a fight's outcome |
| conflict | goods | moving goods between containers | food taken in a raid or from the wounded, or handed over |
| conflict | gear | wear on a carried weapon | every fight wears the weapons used |
| conflict | perception | the chance one person notices something at a spot, by sense, time and attention; and night signs | who sees a theft; who detects a raid and what they sense |
| conflict | body | where each person sleeps tonight | who is inside a raided building and who is called with whom |
| conflict | claims | whose home a building is, and who may take from a store | defenders, and what counts as theft |
| conflict | items | weapon strength and food value per item | strength in a fight; what a raid takes |
| day | weather | whether a night is cold at a place; the day's weather there; snow lying | meals, fires, rot and the record's weather |
| day | building | its shelter level, floor, whether a fire is lit and how warm; its own night (camps fall, breaks) | the night asks each in a fixed order |
| day | life | the day's units of a person, the ration factor, who feeds a minor, care gifts, its dawn and its night | the day and night call life at five points |
| day | book | the order of the meal, what is eaten first and held back, chores for spare units, rules in a reply | the household's book steers meals and spare work |
| day | roads | between two places, days of a road, a traveller's position, the roads' night, arrivals' notices | departures and arrivals are run from day.py and night.py |
| day | conflict | the night's urgent events and their answers; fights settled; thefts seen | nightfall and the night's first parts |
| day | perception, prompt, memory | the turn message, the system prompt, the evening's noticing, memory kept | every ask is built from them |
| day | packages | night parts naming the core part they follow; the day hooks dawn, plans, act_cost, after_acts | wild and woods join the day without being named |
| exchange | goods | moving goods between containers, and what a person has to hand | every give and every leg paid now |
| exchange | agreements | to strike an agreement from an accepted offer and read legs from words | taking up an offer |
| exchange | claims | moving plots, and the right to sell | land legs |
| exchange | roads | meetings on the road | offers made and taken in a meeting |
| farming | herding | the question 'are there living beasts on this parcel now' | a bare field with beasts on it does not rest as fallow; its gain comes from grazing instead |
| farming | land | the head that grazed a parcel tonight, as a fact of the parcel | grazed stubble restores the soil; this replaced farming calling herding |
| farming | herding | herds here with enough oxen to work, and whether they are one's own or free to use | the plough needs a yoked pair; working another's oxen is allowed and seen |
| farming | herding | why herding, milking or slaughter cannot be done here now | farming still answers 'can this craft be done' for the cattle crafts and passes the question on |
| farming | herding | a herd's home pasture | the sign of a trampled crop says where the beasts came from |
| farming | land | a parcel's cover, size, ground (wet, hill), the land's base fertility, its fence record and an operation to set a fence | yield, works and fencing are worked out from them |
| farming | claims | the claims on a parcel, with plots | a field's holdings follow its claims; farming is told when they change |
| farming | weather | the season and whether a night is cold at a place, now and projected | growth by season, frost, the projected ripe day |
| farming | knowledge | a person's level and skill in a craft, and what materials are at hand | seed selection, leading field works, yields by skill, seed and timber to hand |
| farming | goods | making and using up goods (seed, grain, straw, flax, timber, stone, dung) | sowing uses seed; reaping gives grain; fencing uses timber or stone |
| gear | goods | to be called whenever goods are made, moved, used up or worn | pieces must follow the amounts they belong to |
| gear | wild | a set thing's record to hold what is laid in it | lay, take_up, wear_laid and tear write gear and pieces inside it |
| gear | weather | whether a place is wet | rot is faster in the wet |
| gear | kernel | the calendar's nights in a year and the world's capital factor | lives are converted from real uses |
| goods | gear | what to do with a pieced good's pieces when goods are made, moved, used up or worn, and a tool's life | the owner calls gear through hooks so that it names no feature |
| goods | the items table | weight, food, spoil, decay class, life | spoil_rate and the worn-out rule |
| goods | kernel | tags for new things; the journal's apply | every change is a named primitive |
| herding | farming | the question 'what crops stand on this parcel' (each with what is left, its area and its ripe day) | a crop draws a herd and is what it eats and tramples |
| herding | farming | an operation 'a herd ate and trampled this much of this holding's crop', and the crop-reaping primitive for the dawn incident | herding does not write a crop; it still calls farming twice to take from one |
| herding | land | grass and dung as stocks of a parcel; operations to draw grass, add dung, mark the head that grazed, mark a slaughter, and set a fence | feeding, dung and the grazed mark are written on the parcel, not on the herd |
| herding | land | the fence record of a parcel (kind, level, gate, mending) and the table of fence kinds with their odds | a fence holds a herd at its odds; herding runs the fences' night |
| herding | building | the share of a herd that the holders' stalls house in winter | stalled beasts need less fodder, keep more dung and do not graze |
| herding | goods | using up fodder items from stores, most perishable first; making meat, hide and tallow | fodder when grass runs short; the yield of a slaughter |
| herding | claims | who has a claim on a herd and on a building | fodder comes from the holders' stores; trampling is marked with the herd's holders; herds 'held the same way' join |
| herding | life | leaving a carcass at a parcel or by a road | a beast that starves or dies on the road lies where it fell |
| herding | roads | a road's stretches, their cover, and its ends at each place | herds drift, are found and driven along stretches |
| herding | weather | cold, temperature, wind and rain at a place, and how far one can see | gadding on hot still days, calving in the cold, noticing a herd on the road |
| herding | memory | a slot in a person's mind for the beasts they know of | what one knows of one's household's beasts is remembered, not read from the state |
| households | claims | which buildings a person may call home | the hearth and the default house for hosting |
| households | life | to be told of a death, and of coming of age | succession and the eldest-adult rule |
| households | acts | the free verbs and their dispatch | the evening runs night acts through them |
| households | perception | delivery of what is said to those who hear it | speech at the hearth and at a meeting |
| kernel | every feature that changes state | a primitive registered with the things it touches | apply looks the primitive up and checks their place |
| kernel | world_build | the primitives table set on the state's class | state.py holds apply but world.py holds the table it reads |
| kernel | life | the lifespan in days | the life clock converts rates by it (clocks.py imports rows/life.py) |
| kernel | body | yesterday's tiredness in units | the day's work units subtract it (state.py imports labour.py) |
| kernel | mind | the places a person knows | knows_place reads the mind store (state.py imports minds.py) |
| knowledge | the crafts table | per craft: verb, label, requires, hint, basic, curve, trade, class, at, inputs, gives, tags, pack | levels, cards and classes are read off each craft's row |
| knowledge | farming | sowing_times (best and good halves of seasons per crop) | the sowing lore is computed, not written |
| knowledge | memory | seed_line | lore is a kept line |
| knowledge | claims | who holds a field | lore goes to farmers |
| knowledge | life | lifespan | learning speeds and fading scale with it |
| land | the resources table | a renewal rule and a response for each stock key | a stock with no rule cannot be regrown |
| land | weather | the night's context where a parcel is (frost, snow, wet, the year's anomaly) | renewal rules are given it, though none reads it yet |
| land | farming | to drop its crop and holdings when ground is built over, and to make a soil record when ground becomes a field | clearing changes the cover only |
| life | body | kill, make | life decides who dies and who is born; the body feature does it |
| life | goods | a container of kind remains with: of (whose), body, died, cause, node, parcel, in (the house), on_road, stretch, goods | the dead are a container; life needs it to hold the dead's goods and to carry the fields of burial (buried, grave, depth, cairn, cairn_day, cairn_by, burnt, eaten, dug, cached, birds) |
| life | households | set a household's head and its succession; add a newborn as a member; make and end a partnership | succession and birth change institutions |
| life | claims | pass a dead person's claims to heirs by the household's inheritance rule, plots whole | inheritance |
| life | memory | seed a kept line, inherit the mother's goal, open places at coming of age | a child's memories |
| life | knowledge | seed crafts at birth and at coming of age | children's work and the household's crafts |
| life | play | seat a model for a person | a youth becomes played; a headship passing may reseat |
| life | building | exposure of a house's stored food to vermin, for illness (a multiplier from a house's stored food) | an adult's nightly risk |
| life | acts | run an act for an unplayed person | children's standing work |
| life | wild | rats a square km at a place | vermin's factor on illness (from stores) |
| livelihoods | the crafts table | every craft a row names, and each craft's learning class | bands are lists of crafts; skill is placed in the class's range |
| livelihoods | prompt | the founders' lines by id (FI1, FA7, ...) | rows name lines, founders.py holds their words |
| livelihoods | building | what makes a building a weir, smokehouse, salt house, mill, oven or forge | holdings are found by a building's monument or fittings |
| livelihoods | herding | which herds make a plough team; a household's herds | the ox pair and herd holdings |
| livelihoods | claims | the parcels of a cover a household holds | the fields holding |
| memory | perception | the day's digest (what one did, said, heard, saw) | the rewrite is asked with the stretch's days in front of the person |
| memory | life | lifespan and the minor stages | the budget and the places follow age |
| perception | every feature with signs | its rows (when, sense, text, own, reach, scope) and a context builder for the thing the rows read | signs.py today imports farming, herding, building, roads, life, processing and weather by name and calls each in a fixed order |
| perception | weather | how much a place lets a sense through today (cover, weather, night, masking, smoke, a high crop) | the visibility factor of the noticing rule |
| perception | land | the parcel graph (adj) and where each person was today (worked, crossed, next door) | presence, and how far sound and smell carry in steps |
| perception | kinds of cover | ambient lines (sense, words, salience, a condition) and base sight and sound | read only when attending to the place |
| perception | knowledge | which crafts a person practises; counting a sighting of a craft | knack and expert-only rows; learning by watching |
| perception | mind | a store per person for today's lines, beliefs by subject, kin, places, the log | everything perception writes goes here |
| perception | land | steps between parcels of a place | nearness in the noticing rule (from things) |
| perception | processing | a lot in words | describing a heap that is a lot (from things) |
| play | day | the day's events with their journal steps; the stop signals a step may raise | the loop knows nothing of what a day is |
| play | kernel | the journal (start, open a step, commit, resume, pause), the scheduler's borders, the state built from a spec | the run is the only user of the scheduler and the journal's writer |
| play | livelihoods (bots) | a livelihood's policy checked by name | a run can be played by bots of a livelihood |
| play | waters, gear | re-link a water body's shared stock and check gear's records after a state is restored | a restored state loses shared references |
| play | the program's entry | the start checks (the gate, the capacity baseline) passed in | the engine imports no tool |
| processing | building | building.burn, the vault's share, free floor | a fire in the smokehouse; racks take floor |
| processing | goods | goods.move, goods.make, goods.use_up, a new thing at a spot | a lot is a pile filled by a move; finishing swaps goods |
| processing | weather | whether the night is wet; a spate or flood at a river parcel | a rack outside, retting in water |
| processing | the fittings table | process and holds_kg on racks | which fittings are containers |
| processing | households | a person's household | whose lot it is (see open) |
| prompt | acts | each verb's faces: shape, word, arguments, what it does, what it needs, cost, who is shown it | the interface is rendered from the registry alone |
| prompt | every craft | verb, label, does, args, recipe fields by level, tools, ways | a craft line by the person's familiarity |
| prompt | every feature with founders' lines | its templates (id, condition, words filled from the world) and which livelihood and band is given them | founders.py today holds every feature's lore and imports ten data tables to fill it |
| prompt | book | the rules grammar and the household's rules block | shown in the system prompt |
| prompt | memory | the memory sections and kept lines | opening of a stretch |
| prompt | livelihoods | which line ids a livelihood gives by band, specialism and age; the holdings and their keepers | choosing a founder's set |
| record | kernel | the journal's tables, checkpoints and blobs; apply for interventions | every view is rebuilt from the record |
| record | day | the day's steps and their times | ordering step keys when cutting a record |
| roads | body | a journey record on a traveller (road, from, to, left, arrive, choices, last position, notices) | the road holds no list of who is on it; position is worked out from the day of arrival |
| roads | herding | herds going with their party, pack oxen fed, herds found loose and groups breaking off | the roads' night calls herding at three points |
| roads | conflict | a fight between two people at a place, and the urgent-call machinery (sources, detectors, choices) | meetings, finds and crossings are urgent calls |
| roads | perception | the eye of a person, how plain a thing is, and its sign bundle | finds and notices use the noticing rule |
| roads | memory | per-person slots for landmarks known and ways found | experience and hidden ways are what a person knows |
| talk | webs | the sound web: who is within hearing of a speaker | what is said reaches those who can hear it; today delivery is by place only |
| talk | memory | writing what was heard and witnessed into a mind | talk changes no world state except a meeting called; everything else lands in minds |
| talk | households | who shares a hearth | the evening's talk is by house |
| talk | acts | the free verbs and their dispatch | the evening runs night acts through them |
| waters | world_build | the land summary's list of waters (kind, parcels, areas) | bodies are made only from it |
| waters | land | a stock is regrown once a night even when several parcels hold it | a shared stock would otherwise grow once per parcel |
| weather | place | a position (km) and a height (m), or roads to work distances out from | weather is alike between near places and colder and wetter higher up |
| weather | covers and road terrains | a sight and a sound share for each | visibility starts from the cover's or terrain's base |
| weather | kernel | the seed and the calendar (season, year) | everything is drawn from them |
| webs | kernel | the links next_to, leads_to and part_of, and the computed link senses | a web runs along one link type |
| webs | weather | visibility, wind and wet at a place | step rules weaken by the day's weather |
| webs | land | cover and height of a parcel | step rules weaken by what stands between |
| wild | weather | each place's temperature, night low, rain and snow for any day, including days two hundred years ahead (for the history before the run) | the food web, the runs' cues, ice and the pests are driven by it; without the climate the wild falls back on its own seasonal means |
| wild | world_build | the land summary: areas with cover, wetness, soils, rivers; links; where water flows; water bodies | the wild has no land of its own; a hand-made world without it has no animals |
| wild | farming | a standing crop is a stock that can be reduced by a share (per holding), and can be asked what stands | grazing, raids, pests and sites all eat crops |
| wild | herding | a herd answers body.kill (one beast of a role) and body.sicken, and says whether it is watched tonight | predators and diseases |
| wild | building | where each good lies in a store (floor, upper floor, sack, chest, hung) and how exposed it is | vermin take by exposure; today the wild reads the store's layout itself |
| wild | building | a structure's gaps, whether it is damaged, its fittings (dog, owl hole, water wheel, beds); a monument kind that keeps its own sections and soundness | what gets into a house; the weir |
| wild | life | things left at a spot of kind set and carcass: making them, laying gear in them, eating a carcass's flesh, digging open a shallow grave | set gear and what raiders and scavengers do |
| wild | gear | which goods are gear that can be laid, how many at once, and that laid gear can break | set gear |
| wild | waters | a water body's resident fish as one stock that parcels draw | the wild's fish numbers in its areas are refilled from that stock each night |
| wild | land | parcel stocks that can be drawn, added to, capped and renewed nightly by a rule the wild supplies | wild plants, shallows, willow, the beaver's flood |
| wild | knowledge | a person's skill at a craft, and crafts known by household | the hunt's skill; methods known by the land |
| wild | kinds of animal | every kind hunted has traits (size, runs, social, home, water) and what it gives when taken | a method's take table is generated from the kinds' traits, never written per kind |
| wild | gear | what is laid in set gear and how many pieces still fish | set_state (from things) |
| woods | herding | which parcels have beasts on them tonight | young growth does not regrow under grazing |
| woods | weather | whether there is a gale at a place tonight | a gale throws trees |
| woods | land | stocks on a parcel with draw and add, and the cover | the woods keep their trees there |
| woods | items | a heat for timber, firewood and charcoal | fuel is counted in heat |
| world_build | every feature with a record of its own | a seed step taking (world, spec), and the step it follows | a world is its spec made state, one named step a feature |
| world_build | every feature that changes state | its primitives, each with the things it touches | the table is assembled here by hand today |
| world_build | woods, wild (packages) | the stocks seeded on a parcel from its cover, size and state; whether a stock is stocked | seed_places asks through the place.stocks and place.stocked hooks |

## Level 4: tables

| Table | What | Rows today | Columns | Contributors | Used by |
|---|---|---|---|---|---|
| **_internal_D_made** | Tables in the made-things share that are not content. |  | 0 |  |  |
| **act_shapes** | the eleven shapes a person's acts are listed under in the prompt (go, gather, set, tend, make, work, build, move, change, agree, force): each with its grammar line and the verbs or crafts under it | 11 | 7 | acts 11 | prompt, perception, acts |
| **blueprints** | What can be raised as a new building: a kind of room in a structure, or a camp, with its materials, work, trade and what it comes fitted with. | 4 | 13 | building 4 | building, acts, knowledge, prompt |
| **clearing** | By cover: the work a unit of size takes to clear to a field, the fertility the new field starts at, and the work to clear to built ground. | 5 | 4 | land 4 | acts, farming, land |
| **craft_classes** | The learning class of a craft (simple, practised or skilled), which sets its odds untaught, its extra materials, the score a level takes and its range of skill. | 31 | 2 | wild 14, processing 8, gear 6, waters 3 | knowledge, livelihoods |
| **crafts** | One way of doing something with a verb (a craft, a recipe, a way of building or a modifier of an act): where it is done, what it takes, what it gives, and how it is learned. | 98 | 43 | farming 15, gear 26, building 8, goods 11, processing 12, land 8, life 5, wild 4, herding 4, woods 2, perception 2, waters 1, acts 1 | acts, knowledge, prompt, livelihoods, perception |
| **crops** | A crop family that can be sown: its seed and yield, how it grows by season, what it takes from and gives back to the soil. | 4 | 16 | farming 4 | farming, herding, wild, knowledge, world_build, perception |
| **day_steps** | the day as scheduled events: each with the minute it stands at, the journal step it runs in and its function | 13 | 4 | day 13 | play, record, kernel |
| **decay** | A class of goods by how they keep: the factor on spoiling in the open dry, in the open wet, buried, in the warm season and frozen, and what it turns into. | 10 | 8 | goods 10 | goods, day |
| **fences** | A kind of fence round a parcel: what a whole one takes, the chance a herd gets through it by its condition, whether it decays and what mending keeps it. | 2 | 9 | land 2 | land, farming, herding, wild, world_build |
| **fittings** | One kind of fitting put into a building: what it costs to make, the floor it takes, what it holds or lets be done, and how it wears. | 16 | 30 | building 9, goods 6, processing 1, herding 1, wild 1 | building, goods, processing, acts, herding, livelihoods, prompt |
| **forest_kinds** | A kind of woodland: how much standing timber, young growth and dead wood a unit of size bears, and how fast trees and young growth come back. | 4 | 6 | woods 4 | woods, world_build, prompt |
| **founder_lines** | A line of lore a founder starts with: a template in the person's voice, filled from the world as built, dropped where it would be false, at most 40 words. | 185 | 8 | wild 45, farming 11, herding 8, processing 14, building 8, gear 14, woods 6, goods 5, households 6, livelihoods 22, knowledge 3, weather 3, roads 2, book 2, body 1, land 2 | prompt, livelihoods, memory, world_build |
| **gear_lives** | How a made thing wears out: what its use is counted in, how many uses it has, how fast it rots wet and dry, whether and with what it is mended. | 22 | 7 | gear 22 | gear, goods, wild |
| **given_names** | A given name a child or a generated person may be given, by sex. | 120 | 2 | life 120 | life, world_build |
| **goods_kinds** | Named kinds of goods a rule may speak of (fish, fuel, keeping food), each a list of items, and the other words people use for goods. | 22 | 3 | book 7, goods 16, wild 2 | book, prompt |
| **holdings** | A piece of working capital a household can hold and keep: which crafts work it, which specialism goes with it, how it is mended, and how to find it in a world. | 9 | 7 | building 6, farming 2, herding 1 | livelihoods, prompt |
| **hook_points** | the points at which the core calls every installed package: each named, with the arguments it is called with, checked at load against the package's function | 8 | 4 | acts 7, day 6, perception 6, building 3, goods 5, life 1, claims 1, land 4, kernel 0 | kernel, acts, day, perception, building, goods, world_build |
| **items** | One kind of good: its weight, how much it feeds, how it keeps, and what it can be used as (fuel, fodder, a tool, a weapon, a way to carry, a shelter). | 75 | 24 | gear 22, processing 16, goods 18, farming 11, woods 4, land 2, herding 2, wild 2 | goods, body, acts, exchange, perception, prompt, herding, wild |
| **keeping_classes** | Goods grouped by what they meet where they lie: cured goods, goods flies come to, goods the warm season spoils, nuts. | 4 | 2 | goods 4 | goods, wild |
| **landmarks** | A kind of landmark on a road's stretch: what it is called, the trouble it can give and what crossing anyway costs, how likely parties meet there, and whether it is a good place to stop. | 8 | 10 | roads 8 | roads, herding, perception, memory |
| **livelihoods** | A way a household lives: the crafts its members know by band, its specialisms, the capital it is likely to hold, what it needs and gives, and the ids of the lines its founders are told. | 15 | 12 | livelihoods 15, waters 2, wild 3, farming 2, herding 1, processing 2, building 2, woods 2, gear 2, exchange 1, prompt 15 | livelihoods, prompt, world_build, play |
| **night_parts** | the parts of the night in order, each a function handed one night's context | 22 | 3 | weather 1, conflict 1, roads 1, body 3, building 4, processing 2, life 2, goods 2, land 1, knowledge 1, farming 1, gear 1, exchange 1, day 1, woods 1, wild 1 | day |
| **noticing** | The factors of the one noticing rule: for each factor (presence, attention, carry by sense, reach, the eye), its named cases and their multipliers. | 18 | 4 | perception 18 | perception, conflict, roads, wild, herding |
| **physics** | the engine's parameter block: 40 named groups of numbers a world file may override; not content rows but calibration, listed here by the feature that would own each group | 40 | 4 | body 12, building 7, farming 4, perception 5, knowledge 2, land 2, day 2, herding 1, wild 1, conflict 1, memory 1, goods 1, processing 1 | every feature, world specs (overrides) |
| **primitives** | the named changes of state that apply can make: each with its function and which of its arguments are things whose place is checked | 44 | 3 | goods 5, land 3, farming 3, herding 2, households 4, claims 3, body 1, life 2, roads 4, knowledge 1, perception 1, building 1, exchange 2, agreements 3, wild 1, book 1, gear 5, kernel 2 | kernel |
| **processes** | One way goods wait and become other goods: what goes in and comes out, how many nights, what must hold each night, the vessel and the fuel. | 6 | 16 | processing 6 | processing, goods, perception, book |
| **prompt_core** | A line of the frame told to everyone: one plain statement of how life goes, with the condition under which a world drops or changes it. | 12 | 4 | day 2, body 2, building 1, life 1, claims 1, households 1, knowledge 1, perception 1, memory 1, roads 1, acts 1 | prompt |
| **rate_clocks** | every rate in the data with the clock it is on (day, year, life, use, event, capital), matched by a path pattern | 47 | 2 | goods 6, building 8, farming 4, herding 7, woods 5, land 2, body 4, knowledge 4, processing 3, wild 1, gear 3 | kernel, tests |
| **registries** | the slots a package's manifest may fill with entries the core joins or orders: each slot with whether its key is unique and what an entry must be | 12 | 4 | kernel 12 | kernel, acts, day, world_build, perception, building, book, livelihoods |
| **resources** | A stock that a parcel can hold and a craft can draw down: how it renews, its low and high amounts at seeding, and whether people remember where it was. | 11 | 7 | woods 4, wild 4, land 2, waters 2, herding 2 | land, acts, world_build, wild, woods, herding |
| **rule_kinds** | The kinds of standing rule a book may hold, and the fields each must carry. | 6 | 2 | book 6 | book, prompt |
| **seed_steps** | the steps by which a spec becomes a world's state, in order | 17 | 3 | land 1, roads 1, building 2, herding 1, households 3, body 2, claims 1, farming 1, perception 1, agreements 1, knowledge 1, goods 1, book 1, waters 1, wild 2 | world_build |
| **set_gear** | For each way of setting gear at a spot: the item laid, how many one setting lays at most, and its words. | 4 | 5 | wild 4 | wild, gear, perception |
| **shown_to** | A named condition on a person that an act's face cites to say who is shown it (grown, a head, one with set gear standing). | 9 | 2 | life 3, households 3, perception 1, wild 1, prompt 1 | prompt, acts |
| **sightings** | Things a household may have noticed that a rule's condition can name (the run, frost, the river rising, rats), with the words that count as having noticed each. | 4 | 3 | wild 2, weather 1, waters 1 | book |
| **signs** | A thing that can be noticed about a field, a crop, a herd, a fence, a slaughter or a drive: when it holds, by which sense, how plain it is, and the words. | 109 | 11 | farming 57, herding 59 | perception |
| **signs_made** | Building's rows of the shared signs table (tables/signs.yaml): what a building shows, each row a condition, a sense, a chance or plainness, tags and words. | 62 | 1 | building 62 | perception |
| **signs_roads** | The roads' rows of the shared signs table: what a traveller may notice on a stretch each night, each row a condition, a sense, a chance or plainness, tags and words. | 88 | 8 | roads 88 | perception, roads |
| **spells** | A spell of weather over the region: the chance of each kind of day within it, and which of the scheduler's day types counts as which spell. | 5 | 3 | weather 5 | weather, roads, farming, wild |
| **store_containers** | A counted container kept in a store (sack, basket, chest, salting tub, barrel): what it holds, the floor it takes, the risks it removes, its exposure to vermin, its words. | 5 | 8 | building 5 | building, gear |
| **store_spaces** | A place goods lie inside a building (a fitting or a floor): how much it holds, what goods it takes, which risks it removes or adds, and how open it is to vermin. | 8 | 8 | building 8 | building, wild |
| **terrains** | The terrain of a road's stretch: how much it lets sight and sound through and how likely two parties on it are to meet. | 7 | 4 | roads 7 | roads, weather, perception |
| **tiers** | How finely a building is finished (plain, fine, rich, grand): the factor on materials and work, and its words. | 4 | 4 | building 4 | building, perception |
| **verbs** | the acts a person can name in a reply: one row a verb, with its arguments, cost, manual line, the world condition it needs, its interface faces and its handler | 40 | 8 | acts 6, goods 2, exchange 3, agreements 1, claims 4, households 10, herding 1, body 1, roads 1, perception 1, knowledge 2, conflict 2, building 4, book 1, life 1 | acts, prompt, perception, play, book, day |
| **weather_kinds** | A kind of day's weather as the rest of the engine knows it: what it lets sight and sound through, whether it wets what lies out, whether it is loud, and its words. | 6 | 6 | weather 6 | weather, roads, perception, goods, processing, building, farming, wild |
| **wild_crafts** | the wild's plain rows for the shared crafts table: gathering wild food, making clappers and a horn, leaching acorns, burning the stubble, and eight modifier rows that shape a hunt (range, with whom, looking for, leading a beast) | 13 | 1 | wild 13 | acts, knowledge, prompt |
| **wild_diseases** | one row per disease: its wild hosts and how it rises and wanes among them, the kept herds it crosses to, its course, deaths and effect on milk | 4 | 5 | wild 4 | wild, herding, perception, prompt |
| **wild_foods** | the foods of the food web: each a stock or a seasonal pulse with a capacity, growth by season and quality; and which parcel stocks stand for it on a village's own land | 20 | 9 | wild 20 | wild |
| **wild_gear_words** | the words for set gear and for a beast's condition: each set method's singular, plural and loose names, every phrase a person may use for it, and the words for how fat an animal is | 4 | 3 | wild 4 | acts, perception, prompt |
| **wild_items** | the wild's rows for the shared items table: hen, cat, egg, the wild plant foods, acorn meal, antler, beaver pelt, castoreum, clappers, horn | 19 | 1 | wild 19 | goods, prompt |
| **wild_kinds** | one row per kind of wild animal: its biology for the food web, what it is like to hunt, what it gives when taken, how it gets into buildings, and its legend if it has one | 18 | 13 | wild 18 | wild, world_build, perception, prompt |
| **wild_loads** | one row per pest or other fast kind kept as a level, not a count (slugs, aphids, ladybirds, moles, leatherjackets, fungi): its ground, weather drivers, what it harms or feeds, and the words for it | 6 | 10 | wild 6 | wild, farming, perception |
| **wild_markers** | the calendar markers the year's warmth brings (blackthorn, swallows, cuckoo, frogspawn, oak and ash, may, first frost): when each comes, what an ordinary year is, the lore, and its sign rows | 7 | 6 | wild 7 | wild, perception, prompt |
| **wild_methods** | the general ways people take or answer wild things (hunt, stalk, drive, net, snare, trap, den work, pest work, guard, shut): craft rows with a method's needs and favours over the kinds' traits, plus each set method's gear numbers | 14 | 9 | wild 14 | acts, knowledge, wild, prompt |
| **wild_near_people** | how a kind behaves near people: what it comes for and when (crops, herds, stores, hens, the dead, food at a door), how bold it is, what answers it, and the conditions that change this (frost, rut, hunger, a wounded beast) | 16 | 6 | wild 16 | wild, perception, prompt |
| **wild_plants** | one row per wild food plant: its layer, the good it gives, its seasons, how it grows and rots, where it grows, how its years swing, how easy it is to gather, whether it poisons, and an expert's words for a heavy or light year | 10 | 13 | wild 10 | wild, land, world_build, perception |
| **wild_scares** | what a watcher scares with (fire, clappers, horn; and the dog, herders, a bare watch): what it uses and burns, and the words for it | 6 | 6 | wild 6 | wild, perception |
| **wild_signs** | what the wild shows people: sign rows (who can read it, sense, strength, how long it lasts, text, condition) grouped by what they are about: a kind's traces and raids, presence, what was eaten, pests, sickness, the runs and the river, what a hunter or worker notices, how a kill is read | 117 | 7 | wild 117 | perception |
| **wild_weir_parts** | the parts of a weir a builder may name (a section, a timber section, a stone footing, an upgrade) and the words for them and for its gap | 4 | 3 | wild 4 | wild, building, acts |
| **yield_kinds** | the kinds of yield a craft's row may name, each with the handler that turns one act of work into what came of it | 25 | 3 | land 5, wild 10, farming 11, herding 3, perception 2, building 2, processing 1 | acts, capacity tools |

## Level 5: webs

| Web | Status | Carries | Along | Step | Emitters |
|---|---|---|---|---|---|
| **sight** | partial | copy | within a place only: from a sign's parcel to where the observer was that day (the parcel itself, one crossed, next door, elsewhere at the place). Not by steps: sight has four presence cases, not a distance. Between places: no. | the cover's base sight (a wood hides, a field shows); felled ground; a crop grown high; smoke on the parcel; the day's weather (rain, falling snow, fog); night (moon or dark); lying snow hiding things on the ground; hiding of a thing; the observer's eye for the land | weather, land, farming, herding, building, roads, wild, goods, body, life, conflict |
| **sound** | exists | copy | the parcel graph inside a place (next_to), by steps from where the hearer was today, or from where they sleep at night. Not between places. | falls by steps: 0.5, 0.45, 0.2, 0.1, 0.05 from the fifth step on; times the cover's base sound, the weather (rain and wind when the climate runs), night, and masking by something loud at the hearer's place (very loud 0.3, loud 0.6); a plain loud sound (own at least 1) is not masked | conflict, herding, building, farming, wild, roads, life |
| **smell** | partial | copy | the parcel graph inside a place, by steps (0.5, 0.3, 0.12, 0.05, then nothing) | distance in steps only. Weather, night, cover and wind do not change it (visibility returns 1 for smell). | herding, building, goods, wild, farming, land |
| **touch_and_traces_at_a_spot** | exists | copy | none: read only on the spot (touch reaches 0 steps) or by coming to where the thing lies | time: a record on the parcel or building is read for a set number of days (a fight 1, a hunting kill 1, a fire 3, a break 2, a raid or theft 1); a thing left lying stays until it rots, is taken or is buried | conflict, wild, herding, building, life, goods, processing |
| **signs_along_a_road** | exists | copy | a road's stretches (leads_to): tracks, ruts, ashes and the marks of a fight are left at a stretch and read by later parties on that same stretch; a party is seen from the same stretch coming the other way; a party on the last stretch in is seen from the village | fades by days to nothing over the kind's life; tracks three times plainer in lying snow; the stretch's terrain and weather for sight; no reading from one stretch to the next | roads, herding, conflict |
| **night_calls** | exists | copy | within a place: from the building where it happens to sleepers inside, a watcher, a dog, and neighbours by sound over the parcel graph. A shout of alarm wakes the house. Not between places. | the night's sound and sight; distance in steps from where each person sleeps; the event's fuse (how long before it is over) sets how many acts a woken person gets | conflict, roads |
| **weather** | exists | none: not a web. A fact of the place, read down by everything at it. | none. Each place has its day's values (temperature, the night's low, rain, wind strength, fog, storm) and a label; a parcel reads its place's; a road reads a place's. | none | weather |
| **water_downstream** | partial | move | two downhill links exist: each river parcel's 'down' (parcels.land.down) inside a village, and each wild area's 'down' to the next area (wild.land.down) | none for water itself: no volume is passed from link to link | weather, wild |
| **wild_dispersal** | exists | move | the wild's own graph of areas (wild.land.links, each with a weight), across the whole land; not the parcel graph | a share a day moves toward better land (less crowded, more suitable); the season's young disperse to the emptier land first; migrants arrive and leave with their seasons; a thin immigration from beyond the map | wild |
| **herds_wandering** | exists | move | the parcel graph inside a place (next_to); between places only when driven along a road by a person | a fence on the parcel line holds them by its level and gate (gadding cattle in summer heat break through more); grass draws them; at dusk they walk home; a herd on the road can lose beasts | herding |
| **sickness** | partial | spread | among wild hosts: the wild's area links. Among kept herds: herds on the same parcel, the parcel next door, the same village, and the wild hosts on the village's land; between villages only inside a driven herd. | crowding among those not immune; a rate for each nearness (same parcel, near, village, wild); recovery with immunity that wanes; season of seeding | wild, herding |
| **speech_and_news** | exists | copy | not a physical web: society's. Words go from a speaker to one person, to those in a building, or to everyone at the place; news leaves a place only in a person's memory when they travel. | being there; a unit of the day for speaking aloud; what the hearer keeps when they rewrite their memory | households, exchange, knowledge, memory |
| **fire** | proposed | spread | proposed: next_to between parcels and buildings, by what will burn and the wind. Today: only from a smokehouse to the other buildings on its own parcel. | today: a chance by the catching building's structure (wattle 0.5, timber 0.35, stone 0.03, a camp 0.6). Proposed: fuel on the ground, dryness, wind strength and direction. | processing, building |

## Level 5: mechanisms

| Mechanism | Status | What | Used by |
|---|---|---|---|
| **apply** | exists | every change to the state is meant to go through it: it looks up the primitive, checks that every thing the primitive touches is at the place given, runs before-hooks (which may refuse), runs the change, runs after-hooks, and writes the change with its cause to the journal | every feature's operations; verbs reach it through the place view (here.apply) |
| **primitives_table** | exists | the table apply reads: 44 named changes, each with its function and which arguments are things whose place is checked; built by hand in world.py from 15 features' functions and set on the state's class | apply; interventions on a branch name a primitive |
| **place_checking** | exists | every thing has one place (a node, or a road for a traveller and what they carry); a primitive whose things are not all at the place it acts in raises an engine fault, never an agent's refusal; an event without a place is refused | apply and emit_event; the place view (here.py) is built on it so a verb reads only its own place |
| **keyed_draws** | exists | determinism: every random draw comes from a stream made from the world's seed, a replicate's salt, and the words of the draw (what, the day, who), so a draw does not depend on the order of calls and a replay repeats it | every feature with chance; the day's order of actors; a person's frailty and strength at seeding |
| **calendar_and_clocks** | exists | the calendar: seasons of a fixed number of days from a starting season and day, the day of the year; and the clocks: every rate in the data names its clock (day, year, life, use, event, capital) and is converted to a rate a night or to work units by the world's year length, lifespan and capital factor | farming, herding, woods, life, building wear, gear life, the cost of making |
| **scheduler** | exists | the day as events on a queue ordered by day, minute and order of entry; a recurring event is put back for the next day when taken; an event names the journal step it runs in | the run loop only; nothing else reads its queue, and the queue is not part of the state |
| **journal_and_checkpoints** | exists | one SQLite file a run: the inputs (code provenance, the data tables frozen at the start, the spec and seed), every request and answer by key, every event and change with its cause, and at each committed step a checkpoint of the whole state and the runner's own; resume reuses answers, replay checks each step's state against its checkpoint | play (start, resume, replay), record (views, branching), a person playing |
| **schema_and_version** | exists | the declared shape of the state: its top-level keys, the fields of each record, the keys of the day record and one nested table, with a version number stored in every world and a fingerprint of each version; a test fails if a world holds an undeclared field or the lists change without the version moving | tests, the journal's meta, this map's inventory |
| **registries_and_slots** | exists | a feature that is a package declares in one manifest what it adds; the kernel reads it by slot and names no package: 12 registries (rows joined to shared tables, night parts, seed steps, yield kinds, faces, place views and others), 33 hook points in 8 groups, and 2 keyed records (renewal rules, monument kinds) | five installed packages (life, gear, farming, woods, wild); read by acts, day, world_build, perception, building, book, the data tables |
| **packs** | exists | switchable bundles of data: a row may name a pack; a world turns packs on in its file (farming is on unless switched off); a row of a pack that is off does not exist for that world; a row may also be switched off by a newer pack that replaces it | every reader of a content table; a world's null arm is the same world with a pack off |
| **registry_check_at_load** | exists | when the manifests are first read, with no import of package code: names are unique, unique slots have no key twice, every hook point is declared, and every function a manifest names is read from its source and checked to take the arguments the core passes; elsewhere at load, every verb must carry its interface faces, and no verb and craft may share a name | every import of the engine |
| **events** | exists | something that happened at a place, with who did it, to whom, about what, its text, how salient, its tags and its sense; kept for the day in the state and written to the journal; perception reads the day's events at a person's place | every verb and most night rules emit; perception, signs and the chronicle read |
| **action_record** | exists | one line an act done: day, actor, verb, craft, for whom, where, with free extras; kept for the whole run in the state | agreements (duties checked against it), the book, bots, views |
| **outcomes_as_distributions** | exists | what an act can give is one object that the act samples with a keyed draw and an analysis averages, so the model of an act cannot drift from the act; draws are made in a fixed order | the four plain yield kinds; the capacity model |
| **tags** | exists | short tags (H4 for a herd, T7 for a thing lying at a spot) given from a counter in the state when the thing comes to be, shown wherever it is named and accepted by verbs; a name given to a tag is knowledge of those who heard it | herding, things, goods (take), the prompt's rendering |
| **day_record** | exists | one working dict for the day, made blank at dawn, into which verbs write what was declared (who travels, teaches, attacks, sleeps where) for the settle step and the night to read; 43 declared keys owned by 14 features | verbs write; settle, the night, perception and labour read |
| **requirements_check_at_load** | proposed | each feature declares what it requires of others (a kind of stock must give a dry mass; a building must answer whether a fire is lit) and the load fails with the missing requirement named, before any world is built | every feature's requires list in this map |
| **content_tables_from_features** | proposed | a shared content table (items, crafts, fittings, signs, verbs) is the sum of the rows each feature contributes, assembled at load, checked for clashes and for references that do not resolve, then frozen into the journal | every table file in this map with contributors |
| **may_use** | proposed | the one question the floor may ask about ownership: may this person use, enter or take from this thing. Society answers it when loaded (claims, households); with no society loaded the answer is yes. Physics asks nothing else of society (DA-5). | acts (take, move, work on a thing), building (overflow, the sort), herding, wild (set gear), processing |

## Level 5: the order of the day

| Step | Minute | Runs, in order |
|---|---|---|
| week's stop | 0 | play: stop the run before dawn if the week's model use is spent (not on a replay) |
| dawn | 360 | day: set the day, empty the events, make the day record blank; herding: a scripted incident: a herd strays into a crop; life: a scripted death in the night; processing: a scripted fire in a building; goods: goods left at a house yesterday are found by its household; life: growing up, coming of age, succession; roads: travellers due come in (with herding: their beasts; land: the way learnt and worn); wild: the packages' dawn hook; weather: the spec's scripted signs for the day; perception: each person's dawn |
| decide | 370 | prompt: each acting person's system prompt and turn message; talk: a meeting called for this morning is added to the message; prompt: those who planned at the hearth are not asked unless something new has come; play: everyone asked at once (model, bot, record or person); acts: a reply field put among the acts is moved back; memory: notes, pins and forgets in the reply; book: rules in the reply |
| talk.0 | 380 | talk: speech, messages and explanations delivered; exchange: offers made; knowledge: a craft explained; a place or craft first heard of; play: one wave of answers from those woken; memory: notes in the answers; book: rules in the answers; talk: the morning meeting: up to three rounds, offers witnessed, plans given again |
| work | 420 | day: scripted acts first; a shuffled order drawn for the day; wild: the plans read for hunting parties (day.plans hook); life: each one's units for the day; acts: each act's cost, then the act, one each in turn; wild: a package's own cost of an act (day.act_cost hook); book: spare units: own rules, the fallback, the household's chores; prompt: those too heavy to set off are asked what to leave; wild: the parties' hunts settled (day.after_acts hook); knowledge: lessons matched and given; roads: those who set off this morning walk; a one-day road brings them in; land: each one's day as a chain of parcels |
| evening | 1140 | perception: the day's noticing, shown at the hearth; roads: those due by nightfall come in; prompt: the evening's message for those called to a hearth; play: one call each, then one more for those asked something; exchange: the evening's acts and answers applied; memory: memory folded into the evening where the world asks for it |
| work closed | 1170 | body: the day's work counted: its food, tiredness, the walk |
| settle | 1200 | life: partnerships both chose; the children's work; agreements: agreements settled; households: joins matched with admits; conflict: thefts seen or not; goods: today's gifts kept to be found at dawn |
| nightfall | 1260 | roads: those leaving set off on their first stretch (herding: a pack ox; life: infants carried); roads: the roads' night; conflict: the urgent events planned and their calls made; day: the night's record opened |
| night: <part> | 1261 to 1284 | day: the 24 night parts below, one event each, in order |
| night's record | 1300 | conflict: the urgent events kept on the record; roads: the roads' night kept on the record; perception: what was noticed since the evening; prompt: each person's night lines; record: the day's turns written to the run's files; perception: each person's day closed in their store |
| memory | 1380 | memory: those whose stretch ends write their memory; record: perception and memory logs, the night's record with the day's totals |
| day's end | 1439 | play: the day's line printed; the run ends when no one is left alive |

| Part of the night | Runs, in order |
|---|---|
| weather | weather: the day's weather at each place written on the record |
| fights | conflict: the day's fights settled, and who they killed |
| departed | roads: who left at nightfall, on the record |
| sleep | body: where each sleeps, bed or floor or out; building: those inside read what is written there; body: who slept in the open, in the cold or not |
| house fires | building: fires in buildings with sleepers: fuel from the store then the woodpile, warmth, a camp's fire going out |
| containers | processing: containers' conditions: fires tended, fuelled, caught; hearths lit |
| outdoor fires | building: fires in the open, shared by four, in the weather |
| care | life: food given to children in care, and what is passed on |
| meals | book: the order of the meal, what first, what held back; body: each eats by need from hands, stores, carers; fed, short or missed; the cold's fall; life: a child's or a pregnancy's ration |
| starvation | body: a chance of death after three nights missed; life: the death and who is told |
| life | life: conception, births, the young, old age |
| spoilage | goods: each store's keeping rates; life: a dead beast's flesh by its size; goods: goods lost by condition in every container, and what they become |
| lots | processing: lots done after their nights |
| going off | goods: what went off in a store, kept for its smell in the morning |
| camps fall | building: a camp falls in after its nights |
| breaks | building: breaks by structure; wear and damage by the weather |
| growth | land: stocks come back by their renewal rules, with the place's weather |
| woods | woods: trees, young growth and dead wood (a package part, after growth) |
| fading | knowledge: skill unpractised fades |
| fields | farming: crops, soil, works and strips; herding: fences, splitting, wandering, herds on the roads; land: hidden ways grow back unused; herding: herds feed, calve and drop dung; farming: grazed stubble and fallow |
| wild | wild: the wild's night (a package part, after fields) |
| gear rot | gear: gear rots by time and condition |
| offers lapse | exchange: offers lapse when the offerer has gone or their day has passed |
| logged | day: the night's record appended to the log |
- Dawn resets the day record before anything else writes to it, and arrivals come before the packages' dawn hook and the scripted signs.
- Decide, then talk, then work: a message to a person can change their plan only before the day's acts.
- In the work step, acts are done one each in turn in an order shuffled by a draw keyed on the day; a morning departure must be a person's first act.
- Lessons are matched after the day's acts and before the evening, so they can be talked over at the hearth; joins and partnerships are matched after the evening.
- Work is closed (food owed, tiredness) after the evening and before the night's meal, which reads it.
- Departures at nightfall come before the roads' night and before the urgent calls, so those leaving are on their first stretch.
- Night: weather, then fights, then sleep, then fires, then care, then meals, then starvation, then life: the meal reads where each sleeps, whether the fire is lit and how warm, and the care given; deaths by hunger come before births and old age.
- Containers' fires (smokehouses) are tended and fuelled after house fires and before fires in the open.
- Spoilage comes after the meal (what was eaten does not spoil) and before lots finish; going off needs spoilage.
- Growth of stocks, then the woods, then the fields and herds (herds feed on grass after it has grown; grazed stubble after herds feed), then the wild.
- The night's record is appended to the log last; perception's night pass and the memory step read the finished record.
- A journal step is committed (a checkpoint of the whole state) when the next step's first event comes; all night parts share one checkpoint.

## Fields whose level is uncertain

| Field | Level given | Sure? | Why not |
|---|---|---|---|
| agreement.day | state | med | orders the crediting of gifts (oldest first); the day's log also reads it, so state not bookkeeping |
| agreement.made_by | structure | med | differs from parties when one acted for a household; written, not read by a rule |
| agreement.seeded | state | med | marks a debt the world began with, kept out of the day's log (the day reads it) |
| agreement.witnesses | state | low | written when struck; no rule reads it |
| body.ate_raw | state | med | a per-day flag, but perception shows it on the person next day, so state |
| body.attack | fact | med | fixed at making; read only by the fight rule (conflict) |
| body.cared | state | med | tonight's care of an infant or child; the prompt reads it |
| body.defence | fact | med | as attack |
| body.father | bookkeeping | med | the father of the child carried, kept only until the birth; arguably kin (society) |
| body.frailty | fact | med | drawn once per person at making; only the starvation rule reads it, so it could be body's state |
| body.guarded | state | med | sat up on guard that night, over which building; a per-night flag read by perception |
| body.missed | state | med | counts toward death by starvation; by nature the body's bookkeeping, but the starvation rule that reads it is in the night's file (night.py), so state until that rule is the body's |
| book.proposals | state | med | books[key].proposals: a member's rule for the household waits here for the head; nothing takes one up or clears it |
| building.boiled | bookkeeping | med | the last day a brine pan boiled here, for one sign (the pan's rim); written from the make verb |
| building.broke | state | med | a stamp of the last break for the morning's signs; the wild's weir sign reads it |
| building.changes | bookkeeping | med | the last twenty changes, kept so its people are told the next time they see it; really a queue for perception |
| building.door | state | med | set by the set verb for those who manage it; conflict reads it for a break-in. Could be a fact, but only one rule changes it |
| building.fire_hit | state | med | a stamp of the last house fire for its signs; written today from processing's file |
| building.fire_out | state | med | a camp's fire lit but dead by morning; life reads it for the cold, so not bookkeeping |
| building.mending | state | med | a repair under way; the wild's weir mending uses the same field through building's operation |
| building.monument | state | med | its kind when it is a monument (carved post, standing stone, cairn, weir); really the kind, so arguably structure |
| building.name | state | med | given at the build or in the world file; nothing renames it, so it could be structure |
| building.size | bookkeeping | med | a cache: the sum of its rooms' floor, rewritten with rooms; only building's night wear reads it |
| building.smoke | bookkeeping | med | a smokehouse's fire record: tended today, lit last night, the fuel it wanted. Not smoke in the air: nothing outside processing reads it |
| building.spoilt | state | med | what went off in its store last night, for the morning's sign; written by the core night |
| building.warm | fact | med | how warm the fire kept it; today only building's own sign reads it (the night passes warmth to bodies through the night's record), so it is a fact in waiting |
| building.worn | bookkeeping | med | the count toward a fitting being worn; others ask whether it is worn (a query), not the count |
| claim.by | state | med | meaning depends on grounds |
| claim.joint | structure | med | co-heirs of a last plot; each reads the claim's rights as their own |
| claim.since | bookkeeping | med | -1 for seeded; written, not read by any rule found (order of claims is by id) |
| container.beast | state | med | a carcass's kind; made by herding and the wild through things' leave-a-carcass |
| container.by | state | low | overloaded: pile and set: who put it there (ownership: society); carcass: the kind of beast that killed it (the wild's). Should be two fields |
| container.cairn_by | state | med | who raised it, for its sign |
| container.cairn_day | state | med |  |
| container.caught | bookkeeping | med | how many are in it; a count beside catch |
| container.crew | state | low | a weir's traps: the weir's crew (realm: society), copied from the building |
| container.day | state | med | the day it was put there; building's overflow reads it to reuse today's door pile |
| container.door | structure | med | a heap at a building's door: what would not fit in its store, its woodpile, a fire ring's rack |
| container.dug | state | med | a shallow grave dug open by beasts; written at the wild's call |
| container.eaten | fact | med | a body has no meat as goods, so what scavengers ate is kept as a share |
| container.holders | state | low | who held the herd the dead beast was of (society); written when the carcass is left, and nothing reads it |
| container.household | state | low | whose set it is, fixed at the setting (realm: society): ownership kept on the thing, outside claims |
| container.in | structure | med | a thing inside a building: a lot hung on racks indoors; for remains, the house one died in |
| container.mass0 | state | med | a carcass's first flesh, to tell when only bones are left; things' rule reads it today |
| container.of | structure | med | overloaded: hands: the person; stock: the building; remains: the dead person's name; carcass: words for the beast ('a cow of the Reeves' herd'). The first two are links, the last is text |
| container.robbed | state | med | a person not of it emptied it: shows to those who know the line |
| container.stretch | structure | med | where on a road it lies; with node holding the road, a link to a stretch |
| container.wear | state | med | the older tools' wear: one running count per kind of tool held, the tool gone at its life. Pieced gear uses pieces instead. Written inside the goods owner |
| crop_plot.broken | fact | med | ground broken and ready for seed: a visible fact of the ground, though only sowing uses it |
| crop_plot.fallow_since | bookkeeping | med | day marker; written when a crop's slot ends, read by nothing found |
| crop_plot.held_whole | bookkeeping | med | a copy of the claims that cover the whole field, kept in step with them; realm society |
| crop_plot.last_crop | state | med | what the ground last bore; drives the chance of failure and two signs; could be bookkeeping |
| crop_plot.last_kind | bookkeeping | med | only read to name the next sowing of the same family |
| crop_plot.shares | state | low | each part holding's own crop and soil, keyed by who holds it: a record per holding hidden in a list, and society's fact inside physics |
| crop_plot.strip_dug | state | med | turf dug for a strip on meadow or pasture: the same kind of thing as broken, kept apart |
| crop_plot.works | state | med | ditches or terraces on wet or hill ground; done is a lasting fact of the land, kept and pending are bookkeeping, all in one value |
| familiarity.familiar | state | med | the person's mind store, key familiar: knowledge, not physics; lives in the mind and is written by the wild |
| fish_run.pulses | fact | med | wild.state.runs.pulses: fish in the water tonight; conserved, taken by gear and hands |
| herd.base_name | structure | med | the name without the tag; kept so a split group can be named after its parent |
| herd.bulls | state | med | as cows |
| herd.count | state | med | a stored sum of the four classes, counted again after each change and at night; the wild, the woods and the layout read it; could be the query head instead |
| herd.cows | state | med | the wild (predators, sickness) reduces head, but only by calling herding's lose; could be a fact with two writers |
| herd.driven | bookkeeping | med | the last drive, for herding's sign of beasts being driven; names a person |
| herd.gone | bookkeeping | med | the day it wandered beyond finding; its record stays with no head |
| herd.home | state | med | the pasture it goes back to at dusk and off a road; arguably a link (belongs_on) rather than a field |
| herd.hungry | state | med | nights in a row without enough; a counter, but it is what shows (ribs) and what makes it wander |
| herd.ill | state | med | in the code (the wild writes it through herding's sicken, and reads it) but missing from the schema's list of herd fields |
| herd.lost | bookkeeping | med | when and where it broke away onto a road; nothing outside herding reads it |
| herd.name | structure | med | its words with its tag; herding rewrites it when a group splits off or an ox is led as a pack ox |
| herd.oxen | state | med | as cows |
| herd.pack | state | med | true for an ox led as a pack beast; really a kind of herd, not a flag |
| herd.pos | structure | med | part of where it is; none off the road; written by herding's road rules |
| herd.split_of | bookkeeping | med | the herd a group broke off, so it can rejoin; arguably a link (part_of) |
| herd.watched | state | med | the day it was last watched; a day marker, but the wild reads it (a watched herd scares a raid off) |
| herd.with | state | med | the person leading it (a party's herd, a pack ox); the wild reads it to skip led beasts; arguably a link |
| herd.young | state | med | as cows; calves counted with the herd |
| herd_sickness.ill | state | med | herds[h].ill: written only by the wild, through herding's own write; read by herding (milk) and signs; absent from the schema's list of herd fields |
| institution.model | bookkeeping | low | casting, not society: which model a household's grown members get; read by life.py's casting. Belongs with the run's cast |
| institution.name | structure | med | 'the Smiths'; set at founding or seeding, never changed; the id is a separate bare name |
| institution.order | state | med | the head's standing work for the household's children; read by life (children's work) and the bots |
| institution.succession | state | med | opened by life.py on a head's death, votes by verb name, closed by life.py at dawn; shown to members, so state not bookkeeping |
| knowledge.fails | bookkeeping | low | know.<name>.<craft>.fails: as wins |
| knowledge.peak | bookkeeping | med | know.<name>.<craft>.peak: best skill held; teaching reads the teacher's, so arguably state |
| knowledge.wins | bookkeeping | low | know.<name>.<craft>.wins: the older counter, still written for a hard (hunting) craft |
| leg.by | state | med | stored and shown; nothing happens when it passes |
| leg.paid | state | med | also raised when an instalment falls due unpaid; the shortfall is in arrears |
| leg.released_by | bookkeeping | med | who counted the debt paid |
| mind.beasts | state | med | mind.<name>.beasts: beasts known by sight (minds.KEYS says perceive; herding fills it at the start) |
| mind.concerns | state | med | seeded from the world file; tags that make an event matter to this person |
| mind.days | state | med | written in perceive.py today, though remembering is memory by the ontology; mind.<name>.days: the days of the current stretch |
| mind.home_seen | state | med | one's house as last seen on leaving; written by the night's departures (night.py) |
| mind.interests | state | med | seeded from the world file plus the tags of the crafts one knows; never updated as crafts are learnt |
| mind.kin | state | med | mind.<name>.kin: kin as this mind knows them; also written directly by the birth primitive in world.py |
| mind.land | state | med | mind.<name>.land: how bare a place is, as seen or found by working it |
| mind.lasting | state | med | written in perceive.py today, though remembering is memory by the ontology; mind.<name>.lasting: the engine's own list of marked events, append mode only |
| mind.messages | state | med | a per-person allowance drawn at making; a limit of the interface more than of the mind |
| mind.names | state | med | mind.<name>.names: names one has given to things |
| mind.on_the_way | bookkeeping | med | mind.<name>.on_the_way: what one saw on the way today |
| mind.own | state | med | written in perceive.py today, though remembering is memory by the ontology; mind.<name>.own: memories in append mode (weak models) |
| mind.places | state | med | mind.<name>.places: places known; a newborn is given a copy of its mother's |
| mind.plan_next | state | med | tomorrow's acts as planned at the hearth; written and read by the day's order (day.py) |
| mind.seeded | state | med | written in perceive.py today, though remembering is memory by the ontology; mind.<name>.seeded: memories given by the world file |
| mind.today | state | med | mind.<name>.today: what reached one so far today; the prompt shows it, so state |
| mind.view | bookkeeping | med | mind.<name>.view: the snapshot of what the morning message last showed, so only changes are told (view.py) |
| mind.view_next | bookkeeping | med | mind.<name>.view_next: the snapshot while rendering; made current at the day's close (in perceive.py) |
| mind.ways | state | med | mind.<name>.ways: hidden ways out of a place one knows (layout.py) |
| night_watch_post.watch | state | med | wild.watch[parcel]: written by the wild's watch and guard work and by the core's watch verb; names a person |
| parcel.clearing | bookkeeping | med | work done toward a field; read only by the clearing act; no sign shows half-cleared ground |
| parcel.clearing_built | bookkeeping | med | work done toward built ground |
| parcel.ecosystem | fact | med | fixed; stored only when the wild pack is on; read by the wild's plants only, so it may be the wild's state |
| parcel.fence | state | low | a made thing kept as one field; kind, level and gate are observable, units, mend, pending and since are bookkeeping; today built by farming's code, worn by herding's night, gate shut by perception |
| parcel.fight | state | med | a day's mark for signs; belongs as a trace |
| parcel.hunted | state | med | a day's mark for signs; names who killed; belongs as a trace, not a parcel field |
| parcel.side | fact | med | the only position a parcel has inside its place; could be structure |
| parcel.slaughter | state | med | a day's mark for signs; belongs as a trace |
| parcel.text | structure | low | the world file's words for it; written at seeding, no reader found in the engine |
| parcel.was | fact | low | the cover before the last change; read by woods (scrub that was forest grows back) and one sign; could be derived from the trees' stock and retired |
| person.born_line | state | med | the household one was born into; names a newborn, picks who gets a custom; never changes |
| person.crafts_first | state | med | the order one's crafts are listed in the interface; presentation, not society |
| person.model | state | med | who plays this person; realm run, kept here for want of a better home; set at coming of age and when a headship passes (life), and when a run is branched |
| person.relations | state | med | kin and other ties as words ('your mother'); seeded, added to at a birth; a copy also goes into each mind's kin |
| person.role | state | low | read only while a world is made (who heads a household, who gets which founder's lines); the live head is institutions.head |
| person.trade | state | low | a word from the world file; read once, to pick who is seeded a rare craft |
| person.widowed_of | state | med | the late partner, kept until one partners again; set from life's answer to a death |
| place.text | structure | low | the world file's words for the place; written at seeding, no reader found in the engine |
| place.unexplored | state | low | not physical: marks a place nobody knows until they go or are told; a starting condition of knowledge kept on the place |
| raid_trace.marks | state | med | wild.traces[parcel]: a mark left at a place, the same idea as the trace type but kept apart; `by` names the watcher |
| river_night.flow | fact | med | wild.river[node].flow, flow_was, rain: the river's height; a fact of the water computed from the catchment's rain, kept only here |
| river_night.ice | fact | med | wild.river[node].ice, held: a copy for the senses; the rule is the query ice |
| road.days | structure | med | its length, the cost of the link; one stretch a day |
| road.ends | fact | low | mixed: side, parcels and hidden are structure; worn is a fact (a hidden way worn toward a path); used is the day it was last walked, bookkeeping |
| road.stretches | fact | med | parts of the road, really things of their own; a landmark's state (a bridge down) can be given by the world file, nothing in the engine changes it |
| road.way | structure | med | how the road is named from its known end while the far place is unknown |
| run.fuse_calls | bookkeeping | low | top-level key fuse_calls; how often each was woken by an urgent call; written in fuse.py only; not read in my modules |
| run.left | bookkeeping | med | top-level key left; day is the author only because day.py's settle step is its one writer; goods put into another household's store yesterday, told to that household at dawn; written by the settle step in day.py from the day record's key left; really the giving feature's or the stores' |
| run.seq | bookkeeping | med | top-level key seq; one counter for the ids of events, claims, offers, agreements, buildings and remains; bumped in state.py, world.py and by features' own makers, so it has several writers today |
| run.tag_seq | bookkeeping | med | top-level key tag_seq; the next short tag (H4, T7) for a herd or a thing; written in tags.py; could be the kernel's id service |
| standing_crop.selected_by | state | med | key selected_by: the best ears marked for seed |
| standing_crop.sower | bookkeeping | low | key sower: who sowed it; a fact about a person kept on the crop |
| standing_crop.trampled | state | med | key trampled: which herd ate it and how much so far; carries the herd's holders, which is society's |
| store_visitors.owl_nest | state | med | wild.nests[building]: a barn owl settled at the owl hole |
| trace.by | bookkeeping | med | entry key by: who left it, kept only so they do not notice their own; names people on a physical mark |
| trace.toward | fact | med | entry key toward: the name of the place they were bound for; a direction kept as words |
| water_body.areas | structure | med | in the code as waters[id].areas; read by the wild's night |
| weir.crew | state | low | buildings[b].crew: who built it and may work its traps; a social fact kept on the building; absent from the schema's list |
| wild_area.carrion | fact | med | wild.state.carrion[area]: flesh lying dead; the village's open dead are lent to it for the night |
| wild_area.cover | fact | med | wild.land.areas[a].cover; a copy of the land at world build: clearing a wood later does not change it |
| wild_area.eco | fact | med | wild.land.areas[a].eco; same staleness as cover |
| wild_area.mast_year | state | med | wild.state.mast_now: this year's mast, one value for the world; the trees' fact, kept by the wild (woods does not read it) |
| wild_area.old_wood_km2 | fact | med | wild.land.areas[a].old_wood_km2 and wood_edge_km2 (a wood's core and its edge) |
| wild_area.settled | structure | med | wild.land.areas[a].settled: false for a vacant place's home area; a social fact (whether anyone lives there) frozen at world build |
| wild_area.water_bodies | structure | med | wild.land.waters: the generator's lakes and reaches by area; the engine's waters record is seeded from it, so this copy is a source, not a second truth |
| wild_area.weather_memory | bookkeeping | med | wild.state.soil (wet-soil bucket), winter_frozen (frozen nights this winter), flower_frost, loads.gdd (degree days) and loads.marks: weather history the wild keeps for itself because weather keeps none |
| wild_area.wild_food | fact | med | wild.state.stock and wild.state.pulse. On a village's own land the parcels' stocks are the truth and these are scaled to them each night; elsewhere they are the only record |
| wild_area.wounded | state | med | wild.state.wounded['kind@area']: a beast wounded and not taken |
| wild_group.leader | state | med | wild.groups[gid].leader: a named beast (the old sow), alive or dead |
| wild_site.undammed | bookkeeping | med | wild.sites[sid].k0: the grass and fish capacities of nearby parcels before the dam, to put back |

## Fields to retire

| In | Field today | Why |
|---|---|---|
| building | buildings.keeper | who keeps a workplace: a social fact written into the world file by livelihoods for a report; the engine never reads it. It belongs with claims or livelihoods, not on the building |
| container | containers.on_road | true when a body fell on a road: the same as its node being a road; written once and never read |
| container | containers.rot | listed in the schema but no code writes or reads it on a container (rot lives on each piece of gear); low confidence |
| container | containers.thing | listed in the schema but no code writes or reads it on a container; low confidence |
| mind | people.aim | copied from the world file at making and never read again; goals are kept lines tagged goal in the mind's store |
| person | people.order | made empty with every person and never written or read; the children's standing order lives on the household (institutions.order) |

## Open questions, by where they arise


**type agreement**

- Witnesses are recorded on every agreement but nothing reads them (a meeting's witnessing goes to memory instead). Keep, or drop?
- An agreement has no way to fail: a leg never paid stays in arrears for ever and the agreement stays open.

**type body**

- A wound never heals: three things set it (a fight, a hunt gone wrong, a beast at its kill) and nothing clears it, so a wounded person loses two work units for the rest of their life. Is that meant?
- Cold and illness are not fields of the body: a cold night is expressed as a fall straight to starving, and illness is a multiplier on an adult's nightly risk of death asked of the stores. Should the body carry them as facts (cold, sick) that weather and stores write?
- The journey record (transit) holds the road and the arrival day (roads' state) together with the lines a traveller noticed on the way (a mind's store). Split it?
- Strength in a fight (attack, defence) and frailty are fixed numbers drawn at making; are they the body's facts, or private numbers of the fight rule and the starvation rule?

**type book**

- A member's proposed rule is stored for the head, but there is no act by which the head takes it up or turns it down; proposals only pile up.
- The book's inner shape is not in the world schema's field lists, so nothing checks it when a world loads.

**type building**

- A building carries both a coarse condition (0 to 2) and a level (0 to 5) for the same thing; with levels on, condition only follows. Should one go?
- The stamps of what last happened to a building (broke, burned, raided, robbed, vermin, went off) are six fields kept only so the morning's signs can show them. Should they be one list of recent happenings on the building, or events that signs read?
- Smoke and warmth are not facts anyone else can read today: the field called smoke is the smokehouse's private fire record, and warmth reaches sleepers through the night's working record. Should a lit fire give the place real smoke and warmth that weather, perception and bodies read?
- A house fire is decided and applied in processing's file (it began as the smokehouse's fire). It damages the building and burns its store, so it reads as building's rule.
- A weir keeps its own fields on the building (crew, gap, sections); they are not in the schema's list for buildings, so they are not placed here. The wild's mapper should say where they live.

**type claim**

- Other features make claims with their own grounds (building: built; land: cleared; herding: found) by calling the claim primitive directly. Should each ask claims for a named operation instead?
- A claim's claimant can be the word 'anyone' (an open grant); it is a third sort of party beside a person and a household.
- The day a claim was made is stored but no rule reads it.

**type container**

- One record serves nine kinds of thing, told apart by which optional fields happen to be set (a pile with a lot, a pile with hidden, remains with buried). Should hands, a store, a thing at a spot, the dead and set gear be separate types that share only 'holds goods'?
- A cairn over a body is two booleans on the remains; a cairn can also be built as a monument (a building). Are these one thing?
- Who a set or a heap is of is kept on the thing itself (by, household, crew, holders) and read by the take verb to decide what is robbery. That is ownership outside claims; should set gear and caches be claimed like anything else?
- The field `by` means the person who put a heap down, but on a carcass it means the kind of animal that killed it.
- A body's flesh is a share eaten while a beast's is goods (meat, offal). The two are read by the same scavenging rule through one query.
- Tools made before pieces existed wear through one count per kind in a holder (wear); newer gear has a life per piece (pieces). Both paths are live. Design work on goods with identity is paused, so this is only noted.

**type herd**

- Head by class is kept as herding's state because every change goes through herding's own operation (the wild calls it to kill a beast); say if it should instead be a fact that herding and the wild both write.
- The stored head count duplicates the four class counts and can lag until it is counted again; it could go, replaced by the question 'how many head'.
- A herd's sickness record is written and read by the wild but is not in the schema's list of a herd's fields; it needs adding there.
- Where a herd is (place, parcel, stretch of road) is changed directly by herding's rules today; under the design moving a thing would be the kernel's, asked for by herding.
- Home pasture, the person leading it, and the herd a group split from are relations to other things; they could be links rather than fields.
- There is no table of kinds of beast: cattle and its four classes are written into the code and one parameter block, so a second kind (sheep, pigs) has nowhere to be declared.
- A herd has no owner field, rightly (claims hold that), but several of herding's rules ask the claims who holds it (fodder from the holders' stores, stalls, trampling blamed on holders, joining herds 'held the same way').

**type institution**

- The household's model (which LLM plays its members) is stored on the society record; it is a fact about the run's cast and should move there.
- A household's three standing rules (who admits, who may let others in, how the dead's claims pass) can only be set when the world is made; no act changes them. Is that intended?
- Members are a list on the household, and a person's household is found by searching every household; the dead are never removed from the list.

**type knowledge**

- Two learning rules live side by side: the newer one (score, practice, classes) and the older one (wins, fails) kept for hunting crafts only. Is hunting to move to the newer rule?
- A craft's learning class is a separate list of 31 crafts beside the crafts table, with a default for the rest; it should be a column of each craft's row.

**type mind**

- The mind is in two places: eight fields on the person's record (notes, the pinned note, tomorrow's plan, the house as last seen, concerns, interests) and a separate store per person. Should all of it be the one store?
- A registry already says which feature keeps which key of a mind (eight keys), but the older keys (days, memory, kept lines, beliefs, kin, places, land) are outside it and are written directly by several files, including the birth primitive.
- Interests are fixed when a person is made from the crafts they know then; learning a craft later does not add its tags. Meant?

**type offer**

- The evening's list of things waiting on one's answer looks for the day an offer was made, but an offer does not record its day, so on the second evening wave no offer is ever listed.
- Closed offers are kept for ever in the state; nothing prunes them.

**type parcel**

- The stocks dict (res) is one field that every feature writes into under its own keys. Should each stock be a thing of its own (family stock) attached to the parcel by its feature, so that trees are the woods', grass is herding's or the land's, fish the waters'? I classed the whole dict as a fact with many writers, which is honest but hides ten owners.
- A stock's record mixes levels: S is a fact, K and r are the land's fixed capacity and rate, f (a wild plant's year), run_K and the like are the rule's own bookkeeping. They are not split today.
- Farming's record of a parcel (farming.crops) holds things I think are facts of the ground and belong back on the parcel: fertility (the soil's; dung, crops and fallow all change it) and broken (plots of ground broken, which anyone can see). The field works (drains, terraces; works) are a made thing on the ground like a fence, so they should sit wherever the fence sits. crop, dead, last_crop, last_kind, fallow_since, strips and strip_dug read as farming's own state or bookkeeping. shares and held_whole are who holds which plots: society, not land.
- Fertility and broken are kept per holding (a part of a field has its own), so the true unit of soil is the plot or the holding, not the parcel. If soil is a fact of the land, the land needs a finer unit than the parcel, or the fact must be allowed to vary within one.
- The fence is a built thing with a kind, a condition, wear and mending, kept as one field of the parcel and written from three places (farming builds and mends it, herding's night finishes and wears it, perception shuts its gate). Should it be a made thing of its own at the parcel?
- Four fields are marks a day leaves for the signs (hunted, slaughter, fight, and the head grazed). Three name people. Should they become traces at the parcel, which fade, as the road's traces and the wild's traces already are?
- A meeting called at a parcel is stored on the parcel. It is a social arrangement and should live with households.
- The fixed land block exists only on generated worlds; hand-written worlds have none and farming falls back to a fertility of 1. Should every parcel carry the block?
- The previous cover (was) is kept so a thinned forest can grow back. It could be read from the trees' stock instead.

**type person**

- Relations are kept twice: as words on the person (society) and as each mind's own list of kin with where they live and whether they are alive as far as that mind knows. Should the society copy be only the family tree (parents, partner), with the words derived?
- Which model plays a person is not a social fact. Should it move to the run's own record of players?
- A person's role and trade are words from the world file that nothing reads after the world is made. Keep them as seed data only?

**type place**

- A place's height in metres (elevation) is in the world file and the weather reads it from there; it is not in the state. The state holds only each parcel's height rank. Should elevation be a fact of the place?
- The engine holds very little geometry: a place may have a point in km; a parcel has neighbours, one of five sides and one of four height ranks, and no position; a road has a length in days. Anything finer is a presentation choice.
- The flag for an unexplored place is about what people know, kept on the place. Should it move to knowledge (nobody starts knowing it) so the place holds only physical facts?
- There are no kinds of place today; a road is also treated as a place (people and things are at it, weather is read at it).

**type road**

- A road is not a made thing in the code today: it does not wear, nobody builds or mends one, and its only changing fact is how worn a hidden end is. The ontology lists it under made things; is that intended for later?
- A stretch is a place in practice (parties, things, traces and herds are at a road and a stretch number). Should the stretch be the type and the road its grouping?
- The optional switch for a bare road (bare) is in the record but not in the schema's list of fields; it exists only to keep a comparison arm, which the substitute-don't-layer rule (DR-1) says should be named or deleted.
- Where a road meets a place (its ends) is built and read by the layout code, not the roads folder.

**type run**

- The id counter (seq) is bumped directly by several features when they make a thing; should making an id be one kernel call?
- The replicate's salt (a branch's extra seed) is read from the state by the draw function but is not a declared top-level key of the schema; should it be a field of run?
- An event's extra keys (tech, holding, dawn, told) and an act record's extras are free-form; should each feature declare the extras it adds?
- The night record has about 30 keys written by a dozen features into one dict; it is not in the schema at all. Should each feature declare its part of the night record as it does the day record?
- The key left (gifts found in the morning) is a top-level key only because the day record is wiped at dawn; it could be a one-day mark on the building, owned by stores or exchange.

**type trace**

- There are two separate stores of traces: this list, for roads only, and the wild's own (wild animals' traces by parcel, kept in the wild's state for three days). The parcel's day marks (a hunt, a slaughter, a fight) are a third. One type, at a road stretch or a parcel, would cover all.
- Fading is done inside the one primitive that adds traces, so old traces only go when a new one is added.

**type water_body**

- The shared fish stock is one object held in two places (the body and every parcel on it), and a saved world writes it out in each; it is joined again on loading. Under the design the body would hold it once and the parcels read up.
- Only fish is shared today. Water itself (level, flow, flood) is not a stock anywhere: a ford being high is worked out from recent rain, not from a river.
- Worlds without a list of waters have no bodies at all and each water parcel keeps its own fish.
- The wild layer's fish in the body's areas are set each night from the body's fullness, one way; what the wild's own fish-eaters take in the layer is not written back.

**type wild_area**

- The whole wild is one untyped blob in the state: the schema lists no fields for it, and a single write primitive can replace any part. Should it become typed records (areas, groups, sites, the river's night) like the rest of the world?
- The land summary is a copy of the land taken when the world was made. When people clear a wood or drain a fen, the animals' habitat does not change. Should an area's cover be computed from its parcels, at least for home areas?
- Game on a village's own land is counted twice by design: the area's numbers here, and the old per-parcel game and fish stocks on parcels. Which is the fact people and other features should read?
- The wild keeps its own weather history (soil wetness, frozen nights, degree days) and its own seasonal mean temperatures. Should these be weather's facts that the wild reads?
- The year's mast is the oaks' and beeches' doing but lives in the wild's state; woods neither writes nor reads it. Whose is it?
- Areas hold one number per kind per area as parallel lists indexed by the area's position, so an area is not a record with fields today; this file describes it as if it were.

**feature acts**

- Six verbs stay here because no one feature owns them: gather, work and make are the generic craft handlers; set and tend are dispatchers with faces from three features (gear laid: wild; a door: building; a weir's gap: wild; a smoke fire: processing); rest does nothing. Should a verb be allowed several features' faces, each registered by its feature?
- The verb 'try' (for a child) defaults to acts in the ontology but is wholly life's; I have not listed it here.
- About 1,650 of verbs.py's 2,253 lines belong to 20 other features. The largest lumps to move first: goods (move and take), processing (lots), things (the dead), households and claims.
- The verb table's rows (arguments, cost, manual line, faces) for all 40 verbs are written in verbs.py; in the design each feature contributes its verbs' rows.
- The craft handler reaches a feature three ways today: a core yield kind imported by name (farming, herding, building, processing), a package's yield kind (wild), and hooks. Should all three become one (a registered yield kind)?
- Shapes are a second naming of the same 40 verbs for the prompt; 36 old verb words are still read so old replies replay. By the no-legacy rule (DR-1), can the kept words go?
- An act's cost is computed before the act by a second pass over the same arguments (75 lines in cost that mirror the handlers), so cost and act can disagree; should a handler report its own cost?
- The day record key 'worked' is appended to by the craft handler, by refusals at a site, by guarding and by building work; it is the nearest thing to a person's position inside a place.

**feature agreements**

- A leg's shape is not in the world schema, though it is the most structured record society has (five sorts of leg: goods now, a promise by a day, instalments, days of work, plots of land).
- A work leg's last day and what the work was 'for' are stored and shown but never enforced; an unpaid promise only grows arrears. There is no breach.
- Physics asks society, in reverse: every move of goods in the world is hooked to see whether it pays a debt. The hook reads who caused the move and which verb, which the kernel must keep providing.
- Paying a household means reaching a building it holds at the place; the test scans every building's claims each time.
- The verb for counting a debt paid (release) writes only agreements; it is listed under exchange by default and is moved here.

**feature body**

- The body's rules are in five places: its record writes (owners/body.py), the pure night's-need function (needs.py), the meal and starvation (night.py), the day's work units (state.py) and death (world.py). Which of these move into one body feature, and is the meal the body's or the stores'?
- The file that costs labour (labour.py) also fades unpractised skills each night, which is knowledge's rule.
- The sleep verb only records where one means to sleep; who gets a bed is the building's rule at night. Is sleep the body's verb or the building's?
- The people record's owner file (owners/people.py) also holds the road journey's writes, the partner primitive, the house-as-last-seen and the model seat. It is listed here because it makes the person; its parts belong to roads, households, memory and play.

**feature book**

- Physics asks society: the night's meal asks the book what is eaten first, how big each person's share is, in what order people are fed, and what may not be eaten (the body's eating rule calls the book).
- Physics asks society: drawing or using goods from a store is limited by the floor a keep rule sets (the goods rule asks the book what is free).
- Physics asks society: goods arriving in a store are moved on to another store by a keep rule, inside the goods' own create step.
- A rule's 'seen' condition (the run, frost, the river rising, rats) is decided by searching the text of what the household noticed today for trigger words, not by reading the state; the trigger words are kept in the book's file though they are the wild's, the weather's and the waters' signs.
- The list of acts a rule may not do repeats the verb table's free verbs by hand.
- The book needs a small count on the person (a fraction of a unit of chores carried to the next day), kept in the people record.
- The rule verb is still read, but rules now come in the reply's own 'rules' field; the verb is a second way in.

**feature building**

- The fire verb lights a fire in the open for one who sleeps out; it touches no building. Its home is nearer the body's night (with sleep) than building. It is left with building only because fire in a hearth is building's.
- The hearth's fire each night is worked out in the core night file, and a house fire in processing's file; both write building's fields. They should move into building.
- Overflow asks claims which other store is the same household's. That is physics asking whose something is; the caller (society) could say where the rest goes.
- The stalls fitting carries herding's numbers (fodder, dung, ground) and the owl hole is the wild's; a fitting's row can be owned by another feature while building owns putting it in.
- Lines and descriptions are marks left for others to read; the map has a mark family (traces). Should writing be its own small feature rather than building's?
- From stores (dissolved): the sort reads the household's book and its claims to decide where goods lie. Could society hand the keep rules in, so the physical sort never asks whose the building is?
- From stores (dissolved): two generations of store rules are in the tables (the older weights and stacking in data.py, the newer spaces and containers); room_for still uses the older for some goods.

**feature claims**

- Physics asks society: the night's meal eats from every store the person may take from (the body's eating rule asks for withdrawal rights).
- Physics asks society: where a person sleeps is their household's house with beds, else any building they have access to (the night's shelter rule asks for homes and access).
- Physics asks society: any craft's materials and tools are drawn from the stores the worker may take from, and building work draws on a building's store only if the worker may take from it.
- Physics asks society: a field's holdings (which strips are whose, whose crop is reaped, who gets the soil) are computed from the claims on the parcel; farming keeps a copy and is told on every change.
- Physics asks society: in winter a herd is housed in the stalls of buildings held by the same claimant as the herd; which beasts one milks, leads or drives first is one's own or unclaimed ones; a dead beast's carcass carries the herd's holders.
- Physics asks society: goods that overflow a store go to the same household's next store at the place before they lie at the door.
- Physics asks society: a weir may be altered only by one with the management right over it, or its crew.
- Physics asks society: saying something into a building needs access to it, and only those with access hear it.
- Physics asks society: whether taking from set snares is robbery depends on the household fixed on the gear when it was set (containers' household field), not on a claim; a third way of owning beside claims and hands.
- Physics asks society: what a person knows without looking (things in or at their own house, their own racks) is decided by their homes.
- Rights are computed on every ask by scanning all claims; 'home', 'may take' and 'the party's store' are rules over claims, not fields, and are the main things the physical rules call.
- Host, grant and revoke only make or end a claim on grounds 'granted'; they are listed under households by default and are moved here.
- Inheritance of claims is written by life's code straight into the claims, and building, land and herding each make claims with their own grounds (built, cleared, found).

**feature conflict**

- The fuse (an event at night that those who detect it may answer before it finishes) is mostly not conflict's. General, and belonging with perception and the order of the night: the registry of kinds (where tonight's events come from, who detects each, what each choice does), their ordering, one call a person a night, the number of acts by the fuse's length, and the call itself into a person's conversation. Conflict's own: the raid kind, its row of detection chances, its detector and its five choices. Roads already add meetings, finds and crossings to the same registry.
- The one fuse row (the raid) sits in a rows file named conflict and is imported from the central data file; other fuse kinds keep their rows with their own code.
- The settling file mixes three features: the night's fights and thefts (conflict), the day's teaching (knowledge) and joining a household (households).
- Guard is two things under one verb: standing guard over a building against people (conflict) and watching over a field or herd against beasts by night or day (the wild's and herding's). The day's working record keeps three separate keys for it.
- Physics asks society: in a break-in, those who defend asleep are those present whose home the building is (the fight rule asks claims for homes), and a person cannot raid their own house.
- Physics asks society: taking from a store is a theft or not by the taker's right to withdraw; from set snares, by the household marked on the gear.
- Combat strength (a person's attack and defence) is a pair of numbers on the body used only here; the harm done is the body's. There is no feature that owns 'a wound' between them.
- A fight on the road uses this feature's duel from the roads code; it is the same rule in two callers.

**feature day**

- The night's order is one hand-written tuple of 22 parts naming 15 features; packages add a part by naming the core part it follows. Should every feature's night part declare what it must follow, and the order be derived?
- Talk (saying, telling, explaining, being woken by a message) is about 125 lines in day.py and has no feature in the ontology; it is neither perception nor exchange. Does it want a feature of its own?
- The meal is the largest single rule of the night (about 95 lines) and reads shelter, cold, fire, work, stage, care, the book and stores. It is body's rule, but it lives in the day's file; which feature should hold it?
- The day record's 43 keys are written by 14 features, mostly from verbs.py; one key (heard) is declared but never written. Should the blank record be assembled from features' declarations instead of a literal in day.py?
- The times of the day's events are ordering keys only (dawn 360, work 420, night parts 1261 on); nothing reads them as times. Is that the intent for now?
- Model calls, bots and usage stops live in day.py beside the order of the day; they are the runner's business (play). Should day.py keep only the order?

**feature exchange**

- The file named exchange is the run's export and publishing code, nothing to do with giving or offers; the feature's real code is inside the agreements file and the verbs file. Either the file or the feature should be renamed.
- Offers and agreements are one file today and share the leg's shape; the line between this feature and agreements is drawn at the moment an offer is taken.
- Giving is a physical move of goods with a social reading (to whom, for whom, into whose store). Is the verb exchange's, or goods' with exchange only naming the recipient?
- Physics asks society: when goods are given to a household, they go into the store of a building it holds here if the giver can enter, else to its door (the put-down rule asks for the household's house).

**feature farming**

- Soil fertility is a fact of the ground that the wild, exchange and clearing already read on every parcel, field or not; I would move it to the parcel type. Today only farming writes it: grazing changes it through farming's own rule reading the parcel's grazed mark, and weather does not change it at all.
- Broken ground and turf dug for a strip are two fields for one thing (ground opened for seed); I would move them to the parcel as one soil fact, with farming's operations as writers.
- Field works (ditches, terraces) are a lasting change to the land that only farming reads; the amount done could be a fact of the parcel, with the upkeep counters left in farming.
- The standing crop is one untyped value with about thirty inner keys, mixing what anyone can see (kind, stage, area, what is left) with farming's counters; the schema lists none of them. It is mapped here as a second record with no schema fields; it should become a typed record of its own.
- A field held in parts keeps a full copy of the crop and soil fields for each holder, keyed by who holds them, inside one list. So physics is keyed by a social fact, and soil splits and merges when a claim changes. The design would want plots (or holdings) as things with their own soil and crop, and claims pointing at them.
- The list of who holds a field whole is a copy of the claims kept inside farming's record; it could be asked of the claims each time.
- A trampled crop records the holders of the herd that did it, and a crop records who sowed it and who marked it for seed; those are facts about people stored in the physical world.
- Building and mending a fence and opening a gate are run by farming, the fence's night by herding, the fence record by the parcel: see herding's note. Neither is the natural owner.
- Farming answers 'can this craft be done now' for herding, milking and slaughter by passing the question to herding; the caller should ask the feature that owns the craft.
- Farming's own record of the day's work on a parcel is kept inside the works value until the night decides whether it holds; the same pattern is in the fence record. Both are per-day bookkeeping stored inside state.
- The last crop a plot bore is used both as a rule's memory (failure is likelier after the same crop) and as something seen (stubble); the day it went fallow is written and never read.

**feature gear**

- Two ways of wearing out are live: older tools (crude tool, plough, tent) share one count per kind in a holder and vanish at their life; newer gear has a life per piece and breaks to be mended. A table converts the old lives. Should all tools become pieces?
- What is laid in a set (gear and its pieces) is kept inside the wild's set record, and gear writes there. Should set gear carry a gear record of its own beside the wild's?
- Sacks, baskets, tubs and barrels are gear by their making and rot, and stores' by what they do. They are counted to stores as items and to gear as recipes.

**feature goods**

- Goods are amounts in a holder; only gear has pieces with a life of their own. Design work on goods with identity is paused, so nothing is proposed here.
- The take verb does four things by what it is pointed at: takes from a store, takes from a heap or a body (looking for it first), lifts set gear, and decides whether that was robbery. The last three belong to things, the wild and conflict.
- Food crafts made at a fitting (grinding, milling, baking, cheese, smelting, coin, boiling salt) have no feature of their own; they are counted to goods for want of a home. Should there be a feature for cooking and smithing, or do they go with the fitting's owner?
- Raw materials each feature yields (timber, stone, grain, milk) are rows of the one items table in the core; each should be contributed by the feature that produces it.
- From stores (dissolved): the night loop that spoils goods is in the core and treats stores, lots, carcasses and set traps case by case. Spoiling should be goods' one operation that the others give rates to.

**feature herding**

- The brief said herd, milk and slaughter are still dispatched inside farming's main file; at this checkout they are not: herding's own file runs them. What remains in farming is the readiness check, which farming answers for cattle work by asking herding.
- The milking craft is a row of the central crafts table marked as belonging to the farming pack, so a world with farming switched off has herds that cannot be milked; herd and slaughter carry no pack. All three should be herding's rows.
- Fences are split three ways: the fence record is the parcel's, building and mending one and opening the gate are farming's acts, and the fences' night (finishing, mending, yearly decay) is run by herding. One feature should own a fence; land or building looks nearer than either.
- Herding asks the claims who holds a herd in five rules (fodder stores, winter stalls, who is blamed for trampling, joining herds held the same way, whose beasts one may work with unasked). Physics asking whose something is breaks the design's rule; say whether fodder and stalls should instead be given to a herd by a standing arrangement.
- A herd found on the road gives the finder's household a claim on it; that is society's act living in herding's road file.
- What a person carries (pack, cart, pack ox) is answered by herding because of the pack ox; the question belongs to the body or to roads, with herding adding the ox.
- Grass eaten, dung dropped and the head that grazed are three things herding writes on a parcel each night; the first two go into the parcel's one resources field, so the map cannot name them separately until the land mapper splits it.
- The wild reads herd records directly in several places (where herds stand, whether watched, whether led) and writes sickness through herding; herding's interface says nothing outside reads a herd record.
- Cattle is the only kind and its classes, yields and rates are spread over the code, one parameter block, the slaughter craft row and the world's parameters; a kinds-of-beast table would hold them.

**feature households**

- Physics asks society: the night's meal gives each household an even share of its stores when food is short (the body's eating rule asks which household a person is in).
- Physics asks society: a person's chance of sudden illness rises with the vermin in their household's stores (the body's illness rule asks for the household and its buildings).
- Physics asks society: children's daily work is whatever their household's head ordered (life's rule for children reads the household record).
- Physics asks society: conception and widowhood read a person's partner (life's rules read a society field kept on the person).
- Physics asks society: in a break-in, the defenders counted are those whose home the building is; and a river spate asks which of a person's household are inside.
- Physics asks society: a minor is fed from the hands of its carers, found through kin and household (life's feeders).
- Succession (who heads a household after a death) is written by life's code straight into the household record, not through the household's own operations.
- The evening at the hearth is mostly not about households: it is a step of the day that carries speech, private words and the free acts. Speech (say, tell, who hears, the daily limit of private messages) has no feature of its own; it is split between the day's talk step, the evening and perception.
- Meetings (meet, come) are a village matter, not a household one; they sit here only for want of a speech or assembly feature. Their record is a field on the parcel or building where they are held.
- The verb for naming a thing (name) also names a household's heir and votes for its head; that half belongs here.

**feature kernel**

- The state class is said to name no feature, yet it holds the reading of rights from claims, households, goods in hand and the day's work units. Should rights and households move to society and be reached by a query, so physics never sees them?
- A generic 'set any field' primitive lets any feature write any field of five record types. It defeats the rule that a field has named writers; which uses should become named operations first?
- apply checks place and journals, but two dozen places write the state directly (the day record, the id counter, seeding, owners' helpers reached through here.do). Is the day record exempt from apply by design?
- The parameter block PHYSICS has 40 groups; about 34 belong to a feature. Should each feature carry its own parameters, with the world file's overrides checked against them?
- data.py is in the kernel's share only as a module; its content tables are other features'. Where does the joined table live once features contribute rows: a kernel registry, or each table's owning feature?
- The clocks table lists every rate in the data with its clock by a path pattern, so it names farming, cattle, forests and fittings; should each feature declare the clock of its own rates?
- Five packages are installed (life, gear, farming, woods, wild); the other carved features (building, herding, roads, weather, waters, stores, processing) are imported directly. Is the aim that every feature is a package?

**feature knowledge**

- Half of the knowledge file is not about knowing: it decides whether a craft can be done at this place now (the site, its state, the inputs to hand). That belongs with acts and with each craft's own feature.
- The written craft lines (a description of each craft at four levels) are one central data file; in the new design each feature would give the lines for its own crafts.
- Lore is one row (sowing times) whose words come from farming's growth rule; is lore knowledge's mechanism with rows contributed by features?
- Watching (the watch verb, perception's) is what feeds seeing a craft done; the default home of watch may be knowledge.

**feature land**

- The parcels' owner module is a set of writers that other features call: it holds herding's grazed and dung marks, the wild's hunt mark and capacity changes, conflict's fight mark. Under the design each of those would be an operation of its own feature on a fact, or a trace; I listed only the land's own here.
- The fence has no home of its own: its numbers are a table here (enclosure), its record a field of the parcel, its building and gate in farming, its nightly finishing and wear in herding, its effect on wild animals in the wild, a gate shut on sight in perception. I gave all of it to the land as the ontology says; it could as well be a made thing under building or herding.
- layout.py holds four things: the parcel graph (land), a person's route through the day (perception or the day), a road's ends and hidden ways with their wear and regrowth (roads), and words for a place (perception). It also reads buildings, crops, herds and minds. It is placed here whole because a module goes in one feature.
- The nightly regrowth loop is in night.py (another area) and the rules are here; woods run their own night; the wild adds rules through a package slot. One rule (how stocks come back) is in four places.
- land_grid.py is the land generator's grid helper and the soil texture codes, kept in the engine only so the generator and the wild's land summary do not import each other; it is not engine behaviour.
- Clearing costs are keyed by cover and should be columns of the covers table.
- There is no feature for bare ground kinds (rock, heath, moor, fen, saltmarsh); I registered them to the land.

**feature life**

- The try verb (trying for a child) is listed under acts, and partner under households, but both are settled by life: should try be life's verb?
- Life decides the household's next head and who inherits claims on a death. Those are society's rules (households, claims) living in a world feature; physics here asks whose something is.
- Life also chooses which model plays a youth and reseats models when a headship passes; that is the run's concern, not the world's.
- The dead's own writes (burial, cairn, burning, being eaten) are a small owner file that life never calls; graves are named under 'things'. Should the dead be life's, things', or a kind registered by life on the container type?
- The birth of a person (name, household, kin words, first crafts, a copy of the mother's known places) is one long primitive in world.py that writes the person, the household, two minds and knowledge at once.
- The top-level log 'life' is appended at dawn and read by nothing; keep it, or let the journal carry it?

**feature livelihoods**

- Livelihoods are placed in the mind realm, but the fill writes society (who keeps what), the world (seeded gear) and the run (which model plays whom) as well as what people know. It is a world-making step; is it its own feature or part of world_build?
- Each livelihood row is mostly other features' content: lists of crafts, kinds of building and gear, ids of written lines. In the new design, would the fisher row be assembled from what waters, wild and processing contribute?
- How a holding is recognised (a building with a mill's fittings, a herd that makes a plough team) is written here as small functions inside the table; those are queries of building, herding and farming.

**feature memory**

- Remembering is split between two files: the rewritten memory and kept lines here, and the day's digest, the append-mode memories and the notes in the perception file. One feature, or is the digest perception's?
- A newborn's mind is written directly by the birth primitive (kin, a copy of the mother's places), bypassing the minds' one owner.
- The goal is found by a tag on a kept line, or for older worlds by the line starting with the words YOUR GOAL: a legacy path to drop.

**feature perception**

- All 18 sign bundles left in the central signs file read another feature's state (the sky is weather's, a person's look is body's and life's, things and carcasses are things' and the wild's, the night's and a fight's are conflict's). If they move to their features, perception keeps only the gatherer and the roll. Is that the intended end?
- The noticing rule (own x visibility x presence x attention x the eye) lives in the things module, and visibility in weather. Should the rule be perception's, with things and weather only answering their own factor?
- Signs are gathered three different ways today: direct calls to five features in a fixed order, named hooks used only by the wild, and rows read from data. One way (every feature registers bundles with a context builder) would remove perception's imports of other features.
- Noticing shuts an open gate for a member of the holding household. That is a physical act chosen by the engine, not the person; the senses guide forbids writing acts a person did not choose. Keep, or make it a standing rule of the household?
- A person's given names (names.py) are placed here only because the file was in this share; they belong with life (births) and the people generator.
- The watch verb sets the day's attention, doubles what one learns from seeing a craft done, and is filed in the code under 'learning from others'. Its better home may be knowledge.
- The name verb has two faces: naming an heir or head (households) and naming a tagged herd or thing (tags, here). One verb, two features.
- Touch is a fourth sense in the rows (over 40 rows: cold, wet, a blow, the spade's work) but only sight, sound and smell are named in the design; touch never carries beyond the spot.
- The day's working record lists a key 'heard' that no code writes; what a person heard is kept in their mind's today instead. The key can be retired.
- The place view (Here) has about 150 methods, most of them one-line passes to things, the book, claims and the wild; it is the engine's permission wall rather than perception. Should it be the kernel's?
- From things (dissolved): things.py still holds four matters in one file (noticing, descriptions, the dead, set gear in words); the map places the file here and the dead's and set gear's operations and queries with life and the wild.

**feature play**

- After a state is restored from a checkpoint, run.py must call two features to repair it (shared fish stocks, gear's records). Should a feature declare a 'restored' hook, so the runner names none?
- variants.py cuts a spec down by knowing its sections (nodes, buildings, herds, households, claims, debts); it will break as features add sections. Should a feature say how its part of a spec is cut?
- The runner writes four jsonl files and state.json beside the journal; are they still inputs to anything but the chronicle?
- One model call, bots, the failure tally and the usage stop are in day.py (listed under the day feature's held_for); they are play's.

**feature processing**

- Each stage of a cure is its own item (fish, smoking fish, smoked fish): 14 of the 55 core items are stages of fish and meat. With goods as amounts this is the only way to say 'half done'; noted, not proposed.
- A lot records who hung it and their household, and taking down another's is refused here. That is ownership kept on the thing, outside claims.
- The smokehouse's fire (tended, lit, fuel) is a second fire record beside the hearth's on the same building, with its own fuel rule. Should a building have one fire?

**feature prompt**

- The founders' file holds lore for every feature: about 1,575 of its 2,029 lines are another feature's content, filled from that feature's own tables. A feature added today must edit this file to be known to anyone. Should each feature give its own line templates, with the prompt keeping only the context, the cap and the drop order?
- Founders' lines are knowledge seeded into minds at world build, not something told each morning. Is their machinery the prompt's, or knowledge's (lore) and world building's?
- Salt making, milling, baking and cord making have founders' lines and crafts but no feature of their own in the list; their lines are counted under processing, the wild (where the mill's code sits) and gear. Say if any should be a feature.
- Some founders' lines wait on mechanics that are not built (retting fouling water, timber seasoning, bone hooks); each checks the code for the mechanic and stays silent. These are a list of promised mechanics kept in the prompt.
- The morning message has no registry: its sections for the house, the beasts, the family and things are written in the prompt's own files and reach into herding, stores, processing, gear, farming and building directly. The same seam as signs: should each feature give its 'here, as you see it' lines?
- The frame's 12 lines state facts of the body, the hearth, claims, households and knowledge; a world with a pack switched off has only two hand-written variants (no children, no households). Should a frame line belong to the feature it describes, so a world without that feature drops it?
- Two reply formats exist: the reply lines in the frame (core.py) and an older block (REPLY_LINES in prompt.py). The older one looks unused and could be deleted.

**feature record**

- views.py draws a layout of places from a seeded spring model and one frame a day; the visuals rule says pictures come from c2viz and the engine's state. Should layout and frames leave the engine?
- The chronicle reads the run's jsonl files, not the journal; are those files still wanted beside the journal?
- branch.py reaches into the people owner to change who answers for a person; that is a society or play field written from the record's code.

**feature roads**

- The verb travel is the roads' by meaning, but none of its code is in the roads folder: the act is in verbs.py, setting off is in night.py, arriving and the morning departure in day.py, a road's ends in layout.py. The roads folder holds only the night on the road.
- Four keys of the day's record belong to travelling (who sets off tonight, who set off this morning, the choices for the road, who departed) and are written by the verb and the night outside this folder; I claimed only the two this folder writes.
- What a person knows of the road (landmarks crossed, hidden ways found, the lines noticed on the way) is written straight into that person's mind and journey record from here.
- The roads' urgent-call rows (meeting, find, crossing) are added into conflict's table from the roads' rows file, and that file also carries herding's two (a herd loose, beasts breaking away).
- A landmark's standing trouble (a bridge down) is a field nothing in the engine sets; all live trouble comes from the weather. Is a bridge meant to be a made thing that can fall and be mended?
- Wild food gathered at a stop on the road is created from nothing (no stock is drawn), unlike gathering at a parcel.

**feature talk**

- Say and tell are not verbs in the table: speech is a field of a person's reply, handled in day.py. Should talk own a verb, or stay a part of every reply?
- A meeting is stored as a field on the parcel or building where it is held. It is talk's state and should be its own record.
- Is talk society's or the mind's? It changes almost nothing in the world; it moves words between minds.

**feature waters**

- The feature is 128 lines and holds only fish. Fishing crafts, fish runs, the shallows, weirs, mills and the river's spate are all in the wild; a ford being high is in roads, from rain. Is waters meant to grow to hold water itself (level, flow, flood, what lies downstream), or stay a shared-stock helper?
- Sharing is done by making the body's record and each parcel's fish the same object in memory. The design's reading is that the stock is the body's and a water parcel reads up to it.

**feature weather**

- Weather has no record in the state. With a climate, each day is drawn in order from day 0 from the seed and the world file, and kept in a cache on the running world object (so it is recomputed after a restore); without a climate, one keyed draw a day for the whole region inside a hand-written spell. The world file can also fix a day's weather or name cold days. A second small cache holds the night's context per place.
- Because nothing is stored, wetness, snow lying and days since heavy rain are recomputed by walking back over past days each time they are asked. Under the design these are facts of a place (the ground is wet, snow lies) that the weather would write once a night.
- Should a climate cell be a grouping type? Today the place is already the cell: values are drawn per place, correlated by distance, and a road reads the mean of its two ends. Above it there is exactly one region (the whole world) holding the day's type, the era, the year's anomaly and the storms. I would not add a cell type; I would make the place carry the day's conditions as facts and, if worlds grow to several regions, add a region as a grouping of places.
- The scheduler reads each place's position and elevation from the world file, not from the state, so a place's elevation is not in the world's record at all.
- Two ways of making weather live side by side (the scheduler, and the older spells with one draw for the region) with a switch per world; the substitute-don't-layer rule (DR-1) says one should go.
- Visibility is answered here but is a rule of perception built from land, woods, farming and events: environment.py reads the standing crop, the day's events (smoke, fights, mills) and the trees' stock.
- Storms have a position, a track and a radius and move across the map: the only moving thing in the weather, and a candidate web (spread) if weather ever damages things directly.

**feature webs**

- Which of the 13 are true webs? By the agreed design only four things propagate (water, the senses, adjacency spread, contact); weather is a fact at a place, not a web, and herds wandering is movement of a thing.
- Within the day or once a night: the senses must be answered inside the day's steps, which makes the web a query as much as a step.

**feature wild**

- The wild's night is one fixed sequence of about fifteen steps in one function, and several steps depend on the one before (the flock's share of the crop is kept back for its raid, then grazed if no raid came). Should each be a declared step with its order stated?
- Crops, stores, herds and parcel stocks are changed by the wild calling other features' write functions directly. The design's forms (reduce a stock, kill a body, damage a made thing) would cover every case found; none exists yet as a shared contract.
- A weir's wear is the wild's own (sections with levels), separate from a building's condition and mending. Should a weir be an ordinary building whose kind answers damage and mend in its own way?
- The weir, the water mill's gap, set gear and its nights sit in the wild because they share the runs of fish. They are made things, and would read more naturally under building, gear and things, with the wild supplying only what is in the water.
- A weir's crew, a set thing's household, and the claimants of a killed beast's carcass are read or written inside physical rules. The design says physics never asks whose something is.
- Fields the wild sets on buildings (sections, gap, gap set, crew, part under way) and on herds (ill) are not in the schema's field lists at all, so nothing checks them.
- The river's flow, the ice, the water type and the shallows are facts of water and weather that the wild computes and keeps. Should they move to waters and weather, with the wild reading them?
- Familiarity with kinds of animal is knowledge kept in a person's mind store and written by the wild. Is it the knowledge feature's, with the wild contributing the rule?
- Kept hens, the store cat and eggs are in the wild (hens are seeded and lay here) though hens are stock a household keeps. Farming or herding seems their home.
- The watch over a field is recorded by the core's watch verb straight into the wild's state, and the day record's night watch is written from both sides.
- The founders' lore imports nine of the wild's tables. If lore were rows the wild contributes, the prompt would not need to know the wild's tables.
- The bot for river households knows the household book, salt pans, smokehouses and firewood: it is a livelihood (society and several features), not part of the wild.
- Traces left by raiding animals are kept in the wild's own record, not as traces; whether something lay at a door, or a field was hit, is kept only so a sign can show it. A general mark type would hold all of them.
- From things (dissolved): whether taking from set gear is robbery is answered from who set it and which household they were of then. That is a claim in all but name.

**feature woods**

- Which kind of forest a parcel is (old forest, managed wood, copse, scrub) is kept only as a key inside the trees' stock record. It is a kind of the parcel, or of the wood, and nothing reads it after seeding except one check.
- fuel.py (heat of fuels, burning from stores) is in my share and placed here because it was split out of the woods' file, but it is the hearth's: it belongs with building (fire) or goods.
- The items timber, firewood and charcoal are rows of the core items table and the crafts' tool and yield numbers are in the woods' rows; the forest kinds' numbers are in a core rows file read by the package. The woods' content is in three places.
- The woods' stocks use the shared stocks dict and the land's writers, but skip the land's nightly regrowth and run their own night. That is the right shape for a feature owning its stock; the other stocks do not have it.
- Wind throw is the only place weather changes the land directly, and it is written inside the woods' night.

**feature world_build**

- The primitives table is built by hand in world.py and names 15 features; in the design each feature registers its own. Until then, should the table at least be split by owner in the file?
- Death and birth are written in world.py as primitives, about 75 lines that are life's; they also write kin into two people's minds. Is writing another person's mind from a physical primitive acceptable, or should society and minds answer a birth through a hook as they do a death?
- The order of the 17 seed steps is fixed by hand and has real dependences (claims before fields before houses before starting places before heads). Should each step declare what it follows, as packages' steps do?
- Seeding writes the state directly, not through apply, so a world's making is not in the journal's changes; is that intended?
- The 'set_wild' primitive lets the wild feature write any path of its state with no place check; it is the wild's equivalent of the generic set.

**table _internal_D_made**

- The things parameter block holds three small row types inside it (a carcass's stages by size, the ways of hiding with their taught and untaught factors, and which beast is which size) that would be rows contributed by life, things and herding.

**table act_shapes**

- The faces of a shape repeat each verb's own faces in the verb table; if verbs come from features, a shape's faces are the sum of what features put under it, and only the eleven names and lines are the acts feature's.

**table blueprints**

- Blueprints, rooms and monuments are three tables for 'a thing one can build'; each becomes a build craft at load. One row type would do.

**table clearing**

- These are three columns of the covers table kept as a table of their own, laid out by purpose rather than by cover.

**table craft_classes**

- This is a column of the crafts table kept as a separate list of one wave's crafts; fold it into each craft's row as 'class' and drop the list. Contributor counts are approximate.

**table crafts**

- The pack tag on a row says which pack must be on, and is wrong as a guide to ownership: milking and dung are tagged farming, fishing and salt are tagged water (a pack with no feature), snares are tagged wild though gear makes them.
- About 40 columns, most used by a handful of rows. The row is really four row types sharing a name: a gathering or working craft with a yield rule, a recipe with inputs and outputs, a modifier of an act, and a wild taking method. Should they be separate tables?
- The yield column names one of about 25 rule kinds; each kind is a function in the verbs file or a feature. The rule kind is the real link from a craft to its feature.
- Food and metal crafts done at a fitting (grind, mill, bread, cheese, smelt, coin, boil salt) have no owning feature and are counted to goods.

**table crops**

- Two lookups beside the table (crop by any of its names, crop by its seed) are derived from it and fall under the four-row threshold, as does the one-row sowing lore table; none is in the inventory.
- The sowing craft's list of seeds and each standing crop's copy of 'hardy' repeat columns of this table.

**table day_steps**

- 12 fixed events and one event a night part (36 at run time). Every step is the day's today; in the design a feature would contribute a step with what it follows (see day.yaml).

**table decay**

- This is the rule for goods lying outside a store; inside one, stores' penalties apply instead. Two tables for one question (how fast does this good go, here).

**table fittings**

- A fitting is where another feature's rule happens (milling at millstones, curing on racks, storing in bins). The row mixes building's columns (cost, floor, wear) with the other feature's (holds, process, fodder). Should each feature attach its own columns, as stores and processing already do at load?
- The work fittings (oven, anvil, mills, brine pan) have no owning feature for what is made at them; they are counted to building.

**table forest_kinds**

- The same table also holds six numbers that are the woods' parameters, not rows (what trees shed, rot, brash left by felling, the share under which a forest is scrub, a gale's throw, firewood to a timber). The inventory counts them as rows.

**table founder_lines**

- The templates are functions found by their names (two letters and a number), not rows; which feature a line is about is nowhere recorded, and the counts here are estimates by group.
- Which person gets which line is split: the livelihood rows list line ids by band and specialism (livelihoods), the base, people and head's sets are written in the founders' file, and the drop order names single lines by id.

**table gear_lives**

- These are columns of an item (gear's record on it) kept as two lists: one for pieced gear, one converting the older tools' lives.

**table given_names**

- Placed with perception only because the file was in this share; it is life's (naming a child at birth) and the people generator's. A world's culture might give its own list.

**table goods_kinds**

- Packages already add to these kinds through a slot (the wild adds 'wild food' and its fresh goods); grain comes from the stores' list. The kinds are properties of items and could be a column on the items table.
- The loose words for goods are a second synonym list beside the verbs' own item lookup.

**table holdings**

- Two columns are code (how to recognise the holding). They should be queries of the contributing feature (building: is this a mill; herding: is this a plough team), with the row naming the query.

**table hook_points**

- The contributor counts are who DECLARES each point (the feature whose code calls it); who answers is wild (25 points), woods (3), gear (5), life (1), farming (1).
- Most points were cut to fit one answerer (wild); they are closer to that feature's private seams than to shared events.

**table items**

- Three generations of keeping sit on a row: spoil (a rate), decay (a class of places) and keep_days (real days). Which is the rule?
- What a good can do (fuel, fodder, tool, weapon, carrying, shelter) is a column each; a feature that adds a new use adds a column to every reader. Should uses be records a feature attaches to an item, as stores already does with vermin and container?
- TOOLS and WEAPONS in data.py are lists worked out from these columns, not tables.
- Meat, hide, offal and tallow come from both herding and the wild; they are counted to goods as shared.

**table keeping_classes**

- Each list is a column of an item (what risks it meets). The book has its own lists of kinds of goods; should there be one?

**table landmarks**

- A landmark is a thing at a stretch with a state (a ford high, a bridge down); today it is an entry in the road's list with its kind looked up here. A new kind of trouble needs code as well as a row.

**table livelihoods**

- A row belongs to no one feature: the fisher's crafts are wild's and processing's, its capital is building's and gear's, its lines are the prompt's. Either the row stays here and names others' rows (checked when features load), or each feature contributes its part of each livelihood (its crafts by band, its holdings, its lines).
- Contributor counts are a rough reading of which feature owns most of each row's crafts (fisher and salter: waters, wild, processing; farmer and miller: farming, processing; herder: herding; hunter and fowler: wild; smith, cord and basket makers, tanner: gear and processing; builder and woodsman: building, woods; trader: exchange; cottager: none).

**table night_parts**

- 24 at run time (woods after growth, wild after fields). The features each part runs are in day.yaml.

**table noticing**

- This is a parameter block, not rows contributed by features: only presence's cases are open-ended (a craft's 'draws' picks the case), so a feature adding a kind of work may need to add a presence case. Is presence a column of the craft instead?
- The rule's inputs are spread over four places (this block, the weather's block, the covers, the things table). A sense as a web would gather them: what weakens sight, sound and smell per step and per condition.
- Smell has no visibility at all (weather, night and cover do not change it; no wind direction). Sound is masked by loudness at the hearer's place, not along the way.

**table physics**

- No group is the kernel's own; the kernel only merges a world's overrides. Should a feature declare its parameters with their units and clock, and a world's override of an unknown one fail at load?
- The group 'fuel' looks superseded by 'heat'; I did not find which readers remain.
- Two groups (messages, say_units) are for talk, which has no feature.
- The group 'labour' mixes body (food, tiredness), knowledge (fading) and building (wear switch); it wants splitting.

**table primitives**

- 44 at run time (35 in the literal, plus farming's 3, herding's 2, the book's, and gear's 5 added below it). Eleven have no place check (their refs are empty).
- The two kernel rows are the generic ones (set, set_thing): write any field of a record. They are the opposite of a named operation.
- depart, arrive, transit and partner are in the people owner; I counted the first three with roads and partner with households.

**table prompt_core**

- Each frame line states one feature's fact (eating each night is the body's, the fire at the hearth is building's, claims are claims'). They are numbered and fixed in one list; a world without a feature keeps its line unless a variant was written by hand.
- The reply format (what each key of a reply means) is a second fixed list beside this one, with one line per channel (acts, tell and say, offers, attend, rules, notes, memory); it is the same kind of table and is not in a registry either.

**table rate_clocks**

- In the design the clock is a column of the row that holds the rate, declared by the feature; this central list then goes. Counts by feature are approximate.

**table registries**

- Two more slot kinds are declared beside these: hook points (tables/hook_points.yaml) and keyed records (renewal, monuments: RECORDS, too small for the inventory).
- The 'rows' slot is the one that matters for the design: it is how a package's rows join a shared content table (add, over, fields; late; after a row).

**table resources**

- This table is in the made-things share only because it sits in data.py; every row is a stock on a parcel owned by the land, the woods, the waters or the wild. It should be read with types/parcel.yaml's res field.

**table rule_kinds**

- Each kind's meaning is code in the book (how it is read, when it fires); a row is only its name and required fields, so a new kind cannot be added as data.

**table seed_steps**

- 19 at run time: wild adds two through the packages' seed slot. 'houses' (a house claimed by its household) is counted with building but is a claims step.

**table set_gear**

- Four small lists in two files for four rows; they are columns of the wild's method rows (which already carry gear, set_noun and set_words).

**table shown_to**

- The conditions test life stage, headship and holdings; each is a query on another feature. The table is the right shape (features register a named condition) and only its nine central rows are in the wrong place.

**table sightings**

- These rows match the wording of other features' signs by substring; if a sign's text changes, the rule silently stops firing. Each should be declared by the feature whose sign it is, against the sign's id, not its words.

**table signs**

- This is this area's share of the one signs row type; it should be merged into the perception area's signs table file, which I could not edit.
- Three more of herding's sign tables (a trampled crop, an empty pasture, dogs at a slaughter: 7 rows) are under the inventory's four-row threshold and are counted in the 59.
- A row's condition is code reading a herd's or a crop's fields directly, including herding's bookkeeping (the calving accrual, the day last watched); as data it would name the fields it reads.
- The fence rows are in herding's file and the trampled-crop rows too, though a fence and a crop are not herding's things.

**table signs_made**

- Not a row type of its own: listed so that building's sign rows are placed once.

**table signs_roads**

- This is the same row type as every other feature's signs; it is a file of its own here only so each mapper places its own tables. It should fold into the one signs table as the roads' contribution.
- A fifth bundle of one row (a grand building seen ahead from the last stretch) is below the inventory's threshold; it is about a building, shown on the road.

**table spells**

- The chances are the older way of making weather, kept beside the scheduler for worlds without a climate. If the scheduler replaces it, this table shrinks to a name for a run of days.

**table store_containers**

- These are items with a use (holding goods); the row is stores' record on an item. Their making and rot are gear's.

**table terrains**

- A road terrain and a parcel cover answer the same questions (sight, sound) from two tables; visibility looks a name up in covers, then here. Should a stretch simply have a cover?

**table verbs**

- The contributor counts follow my corrected verb list (try to life; host, grant, revoke to claims; release to agreements; name to households), not the ontology's defaults.
- A verb's row is in three places today (VERB, _IFACE, HANDLERS) and the shapes table names it a fourth time; one row type with all of them is assumed here.
- Cost is a number for 30 verbs and a rule for the rest; the rule lives in a separate 75-line function, not on the row.

**table weather_kinds**

- With the weather scheduler the six names are labels cut from physical values (temperature, rain, wind, fog); most readers still ask for the name. Should readers move to the values and the names stay for words only?

**table wild_crafts**

- This is not a row type of its own: it is the wild's contribution to the crafts table, listed here so it is placed once. The crafts table's file should count these 13 rows (and the 14 methods) as the wild's.
- Eight rows use a pseudo-verb, modifier, to carry a hunt's options (range, companions, quarry). They are arguments of an act written as crafts.

**table wild_diseases**

- A disease of cattle is a row of the wild's. Herding reads its milk effect. Should herd diseases be herding's rows, with the wild contributing the wild hosts?

**table wild_foods**

- Crops, stores and livestock are foods here, modelled at a nominal yield and tied back to the real crop and store by shares each night. A food that is another feature's stock could be read from it directly.

**table wild_gear_words**

- These are aliases and say-back words for rows that exist elsewhere (the set methods); they would be columns of those rows.

**table wild_items**

- Not a row type of its own: the wild's contribution to the items table, listed here so it is placed once. Meat, hide, fish and offal, which a hunt gives, are the core's items, not the wild's.
- Hen and egg belong to both the wild and farming packs today.

**table wild_kinds**

- A kind's data is spread over five tables keyed by its name (and more for its signs and behaviour near people). One row per kind would be the design's shape.
- The same 18 kinds are also joined into the shared resources table as rows with population fields; kept herd animals are not kinds here at all, though wild boar and pigs, or wolves and dogs, meet in the rules.

**table wild_loads**

- Pests are defined by the crops they harm; farming's crop rows do not mention them. Which side should hold the pairing?

**table wild_markers**

- Markers are phenology: the weather's year made visible through plants and birds. They are driven only by degree days the wild keeps. Weather's or the wild's?

**table wild_methods**

- These 14 rows are craft rows and are joined into the shared crafts table; they are listed apart here only because their take tables are generated from the kinds' traits. They belong in the crafts table as the wild's contribution.

**table wild_near_people**

- The conditional layers carry both rule changes and the sign rows that show them; the conditions are a vocabulary (frozen run, rain after dry, mast, pressure) evaluated only by the wild. Should conditions be a kernel mechanism any feature's rows can use?

**table wild_plants**

- Wild plants are stocks on parcels, renewed by the kernel's seasonal rule; acorns and beech mast are trees' fruit. Should the tree-borne ones be woods' rows?

**table wild_signs**

- rows_today counts keys, not sign rows; there are several hundred rows. These are the wild's contribution to the shared signs table.
- Sign rows live in fifteen tables with slightly different shapes (the river's rows carry a function as their condition; presence rows carry lay, knows and expert texts in one row). One row shape would let perception read them without the wild's eleven emitters.
- The rows for a watch kept or failed, for mast, for sites, for leaders, for rare regimes and for weather leads are in tables too small to be in the inventory; they are the same row type.

**table wild_weir_parts**

- The parts' costs, materials and wear are in a separate small table (the water works, in the wild's gear.py) not in the inventory. Words and data for one part are in two files.

**table yield_kinds**

- Of the 25 core kinds (34 at run time with wild's 9), 11 are farming's and 3 herding's, imported by name into verbs.py; wild's 9 come through the packages' yields slot. One route for all is the obvious end.
- The counts by feature are approximate: herding's kinds come from its own table at load.

**web sight**

- A sign plain enough (own at least 0.8) is seen from anywhere at the place, however many parcels away; below that, only from next door. Should sight count steps and what stands between, as sound does?
- The proposed computed link 'one place can sense another' (ontology: senses) has no code. A fire's glow or smoke seen from the next village would need it.

**web sound**

- Steps are counted over every neighbour link alike: a wood between does not muffle more than open pasture; only the covers at the two ends matter.
- Loudness masks at the listener's parcel for the whole day, not at the time of the sound.

**web smell**

- No wind direction exists, so a smell reaches all sides alike. Weather holds wind strength per place; a direction would be a new fact.
- Rain, cold and frost are written into single rows' conditions (dung does not smell in the cold) instead of into the web.

**web touch_and_traces_at_a_spot**

- Marks at a place are kept three ways: dated records on the parcel or building (one per kind, overwritten), things lying at a spot, and the wild's own trace store. The mark family in the ontology would be one home for them; only road traces are a record of their own today.

**web signs_along_a_road**

- The road runs its own copy of the noticing roll (0.3 x fade x snow x sight x eye) instead of the one rule. Same web as sight at a place, with stretches as the steps?

**web night_calls**

- Only a raid on a house is a source at a place today. A house fire is named as waiting; a beast at the fold, a flood and a birth are not sources.
- Detection uses the one noticing rule for neighbours but fixed chances from the fuse table for the watcher, the dog and those inside.

**web weather**

- A storm does travel, but only inside the weather generator's own map coordinates, not along any link the kernel knows. If fire or smoke are to follow the wind, wind needs a direction and the storm's path a home.
- Weather is per place; the wild keeps its own weather memory per area. Two readings of one sky.

**web water_downstream**

- Water as a quantity is not carried: flow is worked out at each village from rain remembered over its catchment, not passed down the links. Nothing made upstream (fouling from retting, a dam's holding back, a mill's hatches other than for fish) reaches downstream; a founders' line about retting fouling the water waits on this.
- What does move along the downhill links is fish (conserved: what a weir takes does not arrive below). That is the one true 'move' web in the engine; should water, silt and fouling use the same links?

**web wild_dispersal**

- This web is private to the wild: its areas are not places in the kernel's sense and its links are not next_to. A fire or a blight spreading over the land would need the same graph.

**web herds_wandering**

- A herd's walk is its own stepping code over the same neighbour links the senses use; a shared 'move along next_to, checked by what stands on the line' would serve herds, wild groups on parcels and people.

**web sickness**

- People do not sicken: there is no illness of the body, from another person, bad water or spoiled food beyond hunger and wounds. The ontology's 'sicken' form for a body has no user.
- Crop blight and pests are levels per area or parcel, not a spread along links.

**web speech_and_news**

- Speech aloud reaches everyone at the place or in the building with certainty, while a shout in the night goes by the sound web. Should plain speech be a sound too (overheard next door, lost in a gale)?
- Names given to things travel the same way (the namer, those present, the household) and are kept in each mind.

**web fire**

- Fire does not cross a parcel line, burn a standing crop, a wood or a heath, start from a hearth or lightning, or follow the wind. Each is new: this is the web the 'spread' kind and the forms (damage, destroy, set back) were proposed for.
- Smoke as its own copy web (seen from far, smelt downwind) does not exist; it is a flag on the parcel and two rows of the fire's bundle.

**mechanism apply**

- Not every write goes through it: the day record, the id counter, seeding, and owners' helpers reached through here.do write the state directly.
- A change made inside another primitive is journalled with a mark (within) so a replay does not apply it twice.

**mechanism primitives_table**

- Two rows (set, set_thing) write any field of a record, and set_wild any path of the wild's state: generic writers beside the named ones.
- A feature cannot add a primitive without editing world.py (farming and herding hand over a dict; gear and the book are added below the literal).

**mechanism place_checking**

- Eleven primitives declare no things (agree, leg, arrive, traces, set_wild, book, end_claim and others), so their place is not checked.
- place_of knows six kinds of thing by name (person, container, parcel, building, herd, offer); a new type must be added to it by hand.

**mechanism keyed_draws**

- A few draws are made with the random module and a hand-built key instead of the draw call (frailty, attack, defence, the message limit).
- The replicate's salt is read from the state but is not a declared key of the schema.

**mechanism calendar_and_clocks**

- The clock of a rate is found by a central list of path patterns that names features' tables; in the design it is a column the feature declares.
- clocks.py imports life's rows for the lifespan: the kernel depends on a feature.

**mechanism scheduler**

- Only the fixed daily events use it; no feature schedules an event of its own, and a one-off event would not survive a resume.
- The minutes are ordering keys, not times anything reads.

**mechanism journal_and_checkpoints**

- The journal imports the data and sign tables by name to freeze them; with tables assembled from features it should freeze the assembled tables.
- After a state is restored, two features must repair it (shared fish stocks, gear's records): the state is not quite plain data.

**mechanism schema_and_version**

- It lists names only: no types, units, levels or owners. The type files of this map are the same list with those added and could replace it.
- mind and know, the events, the action record and the night record are outside it.
- One declared day-record key (heard) is never written.

**mechanism registries_and_slots**

- Seven carved features are not packages and are imported by name from the core (building, herding, roads, weather, waters, stores, processing).
- Most hook points have one answerer, wild.

**mechanism packs**

- A pack is a mark on rows, a package is code; they are separate ideas with near names, and wild is both. Does a feature switched off mean its pack off, its package uninstalled, or both?
- The older-world guarantee (a new pack leaves old worlds exactly as they were) is the kind of legacy pin the no-legacy rule (DR-1) questions.

**mechanism registry_check_at_load**

- It checks shapes of functions, not meaning: nothing checks that a row's references (an item a craft gives, a fitting it needs) exist.

**mechanism events**

- An event carries its finished text in English, written by the emitter; kinds and extra keys are free.
- The list is emptied at dawn by day.py directly.

**mechanism action_record**

- It grows without bound in the state and so in every checkpoint.
- Not every verb records (the declaring verbs such as join, teach, attack write the day record instead).

**mechanism outcomes_as_distributions**

- Only gathering's four kinds use it; farming, herding, the wild's hunts and making draw by hand.

**mechanism tags**

- Ids and tags are two counters with two styles (seq makes E12, C13, b14, O15; tag_seq makes H4, T7). Should the kernel own one id service?

**mechanism day_record**

- It is written directly, never through apply, so its changes are not in the journal's changes (they are in the checkpoints).

**mechanism requirements_check_at_load**

- Today a missing requirement shows as an import error or a KeyError in a night part. The nearest thing is the arity check of package functions.

**mechanism content_tables_from_features**

- Today the core tables are literals in data.py and only two packages (woods, wild) contribute rows; the verb table has a faces slot only.
- Order matters today (a row added after a named row, late layers) because prompts list rows in table order; the assembled table needs a declared order.

**mechanism may_use**

- Ownership is also kept on things outside claims (a heap's by, a set's household and crew, a carcass's holders, a lot's by and household); each would become a claim for the one question to be enough.
- (the day) The order rules above are read off the code and its comments; none is declared, so nothing fails if a part is moved. Which should be declared as 'after' constraints on the parts?
- (the day) The 'fields' night part runs farming, herding and land's ways in a fixed interleaving inside one function; should it be four parts?
- (the day) Talk and the morning meeting run inside the talk.0 step but had no feature in code; they are the proposed talk feature here.
- (the day) Fires in the open and house fires are computed in night.py; listed under building, though a fire in the open is for someone with no building.
