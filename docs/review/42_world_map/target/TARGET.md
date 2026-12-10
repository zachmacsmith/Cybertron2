# The target organisation

Rendered by `render_target.py`; do not edit by hand. Design only, in discussion. Read `DESIGN.md` for the principles and rulings; this is the detail, generated from the checked files.

25 types, 40 features, 68 row types. Fields: structure 49, fact 96, state 256, bookkeeping 68. The design is 8056 lines against the engine's 44524.

Every item of today's engine has a move: 240 fields, 43 day-record keys, 29 top-level keys, 192 modules, 258 tables, 40 verbs. Of the map's 433 open issues: 397 resolved, 23 gap, 7 for_zach, 6 left_open.


## Features by layer

Lines arriving is the sum of the parts of today's modules that the moves send to the feature; it leaves out content rows that move as data.

| Feature | Role | Realm | Lines arriving | From modules | Records | Operations | Queries | Requires | Verbs |
|---|---|---|---|---|---|---|---|---|---|
| **kernel** | kernel |  | 1739 | 27 | 0 | 18 | 16 |  |  |
| **access** | floor |  | 125 | 5 | 0 | 1 | 4 | kernel |  |
| **goods** | floor |  | 1338 | 17 | 2 | 11 | 7 | kernel, marks | move |
| **land** | floor |  | 748 | 22 | 4 | 9 | 11 | kernel, marks |  |
| **marks** | floor |  | 68 | 5 | 0 | 3 | 3 | kernel |  |
| **webs** | floor |  | 153 | 4 | 2 | 1 | 7 | kernel, land |  |
| **body** | feature | world | 724 | 16 | 4 | 11 | 8 | access, fire, goods, land, pests, structures | sleep |
| **farming** | feature | world | 1507 | 14 | 3 | 14 | 8 | goods, kernel, land, marks, structures, weather |  |
| **fire** | feature | world | 366 | 11 | 4 | 8 | 3 | body, goods, kernel, marks, structures | fire |
| **fishing** | feature | world | 2180 | 26 | 8 | 14 | 9 | access, game, gear, goods, hunting, kernel, marks, structures, waters |  |
| **foraging** | feature | world | 369 | 7 | 1 | 5 | 3 | body, goods, land, pests, weather, woods |  |
| **game** | feature | world | 2834 | 22 | 8 | 18 | 15 | body, farming, goods, herding, kernel, land, life, marks, structures, weather, woods |  |
| **gear** | feature | world | 1454 | 19 | 4 | 8 | 8 | goods, kernel |  |
| **herding** | feature | world | 1783 | 26 | 3 | 19 | 12 | access, farming, game, goods, kernel, land, life, marks, roads, structures | drive |
| **hunting** | feature | world | 1289 | 13 | 1 | 7 | 4 | access, body, game, gear, goods, life, marks |  |
| **life** | feature | world | 1350 | 22 | 2 | 16 | 9 | body, fire, goods, kernel, structures | try |
| **pests** | feature | world | 857 | 13 | 5 | 12 | 5 | body, farming, game, goods, herding, marks, structures, weather |  |
| **processing** | feature | world | 1161 | 12 | 3 | 7 | 7 | fire, goods, structures |  |
| **roads** | feature | world | 1327 | 21 | 5 | 12 | 8 | access, body, herding, kernel, life, marks, structures, waters | travel |
| **structures** | feature | world | 3317 | 44 | 4 | 16 | 15 | goods, kernel, land, marks | build, write, erase |
| **waters** | feature | world | 563 | 12 | 1 | 2 | 8 | kernel, land |  |
| **weather** | feature | world | 788 | 12 | 2 | 3 | 6 | kernel |  |
| **woods** | feature | world | 546 | 13 | 3 | 6 | 4 | herding, kernel, land |  |
| **agreements** | feature | society | 269 | 5 | 2 | 6 | 5 | claims, goods, households, kernel | release |
| **book** | feature | society | 1493 | 9 | 3 | 10 | 10 | access, claims, goods, kernel, processing, structures |  |
| **claims** | feature | society | 643 | 15 | 3 | 14 | 10 | access, kernel, land | claim, host, grant, revoke |
| **conflict** | feature | society | 560 | 11 | 0 | 13 | 5 | body, claims, gear, goods, households, life, marks | attack |
| **exchange** | feature | society | 442 | 10 | 1 | 6 | 3 | agreements, claims, goods, households, kernel | accept, withdraw |
| **households** | feature | society | 713 | 16 | 2 | 19 | 15 | access, body, book, claims, herding, kernel, life, structures | join, admit, leave_household, found, partner, part, order |
| **talk** | feature | society | 404 | 7 | 1 | 6 | 4 | body, claims, households, kernel, webs | meet, come |
| **knowledge** | feature | mind | 1249 | 20 | 3 | 12 | 9 | households, life, memory, talk | teach, learn |
| **memory** | feature | mind | 1180 | 17 | 6 | 14 | 14 | body, claims, goods, herding, households, land, life, roads, structures, talk |  |
| **acts** | caller |  | 1819 | 20 | 0 | 7 | 6 | access, body, gear, goods, kernel, knowledge | gather, work, make, set, tend, take, give, guard, name, rest |
| **day** | caller |  | 85 | 3 | 0 | 3 | 3 | kernel |  |
| **prompt** | caller |  | 825 | 7 | 1 | 1 | 7 | acts, kernel, world_build |  |
| **reactions** | caller |  | 239 | 5 | 0 | 3 | 2 | acts, play, prompt, senses |  |
| **senses** | caller |  | 1093 | 10 | 2 | 10 | 6 | acts, body, kernel, webs |  |
| **play** | harness |  | 2054 | 13 | 1 | 10 | 4 | day, kernel, prompt, reactions |  |
| **record** | harness |  | 805 | 6 | 0 | 6 | 8 | day, kernel, play |  |
| **world_build** | harness |  | 1093 | 10 | 0 | 5 | 2 | kernel, knowledge |  |


### kernel

the state and the one way to change it; one id and tag service; the life of a thing (make, end, move, change kind, split, join) and its links; the scope check; keyed draws; the calendar and clocks; typed events and forms; the journal; the registry of what features declare, and the checks at load. It names no feature

Comes from: `journal.py` (350); `packages.py` (250); `state.py` (150); `here.py` (130); `outcomes.py` (119); `features/herding/state.py` (110) and others.

Gaps:
- A one-off happening set for a later day (a thing due in three days) has no kernel service: features keep a due day in their own state and look at it in their night step, as now.

Open:
- Number words and the two faults (a scope fault, which is the engine's; a refusal, which is the actor's) are kept here as plain helpers though R23's list does not name them: every feature that writes a line or refuses an act needs them and none may import a caller.


### access

the one way the world learns an allocation: three questions (may, means, shelter), each answered by a default when no society is loaded and by registered answerers when one is

Comes from: `night.py` (40); `here.py` (25); `acting.py` (25); `state.py` (22); `features/wild/weir.py` (13).

Open:
- The four uses of `may` are the world's words, not the five rights of a claim. claims maps them (enter and use to access, take to withdrawal, manage to management); exclusion and alienation are never asked by the world. If Zach would sooner the world spoke the five rights, the vocabulary changes and nothing else.
- Taking is not gated by `may` in the world: goods.move moves the goods and announces it; whether it was theft is conflict asking claims (R12). `may ... take` is asked only where the world refuses outright today (drawing on a store for an act's materials or a fire's fuel, which goes through `means` in any case).


### goods

Holders and the amounts of goods in them: the items there are, making, moving and using up goods, weight, and the one keeping rule (how fast a good goes, by what it is and where it lies). Requires no feature.

Comes from: `verbs.py` (305); `data.py` (215); `owners/goods.py` (170); `things.py` (115); `signs.py` (92); `night.py` (90) and others.

Gaps:
- Goods are amounts in a holder; only gear has pieces with a life of their own (paused, DA-21).


### land

The ground everything stands on: places and their parcels and how they lie together, covers, soil as stored facts, stocks as things with one way to draw them and one rule for coming back, and clearing ground from one cover to another.

Comes from: `layout.py` (85); `owners/parcels.py` (85); `verbs.py` (85); `renewal.py` (75); `data.py` (60); `world.py` (50) and others.

Gaps:
- Ground changing cover by itself (see types/parcel.yaml).
- A stock that is truly without end (stone in a quarry, brine) is a stock whose amount is not drawn down; whether a quarry can be worked out is not a mechanic.

Open:
- Grass is land's here, as R2 says, and herding only grazes it through the form reduce. Hay and grazing are then both faces on a land stock; if grass should answer to grazing in its own way (trampling, sward), it would be herding's kind grown by herding.


### marks

the one home for what happened at a spot and can still be read there: leaving a mark of a registered kind, fading every mark once a night, removing one, and the question 'what marks are here'

Comes from: `features/wild/groups.py` (25); `features/building/state.py` (15); `owners/parcels.py` (10); `features/wild/hunting.py` (10); `world.py` (8).

Gaps:
- weather wearing marks (see types/mark.yaml)


### webs

how something gets from one spot to another along the kernel's links: the three senses (sight, sound, smell) as copy webs with one step rule each, fed only by facts of the ground and the day; and the shared walk along links that a feature's own move or spread rule uses. It changes nothing in the world and knows no feature

Comes from: `features/weather/environment.py` (110); `features/weather/climate.py` (22); `rows/weather.py` (14); `rows/senses.py` (7).

Gaps:
- What stands between: a step counts the same through a wood as over open pasture; only the covers at the source (sight, sound) matter. The step rule would read lets.sight and lets.sound of every parcel on land.way_between.
- Between places: nothing is seen, heard or smelt from one place to the next (a glow or smoke over the next village; a party seen two stretches off). The sight web would step along place.next_to and stretch.next_to beyond the one step roads uses today for the last stretch in.
- Wind has no direction: smell and smoke reach all sides alike. A direction would be a fact of the place (weather's) and an input of the smell rule.
- Smell is not weakened by rain, cold or frost in the web; single rows say so in their own conditions (dung does not smell in the cold). The inputs would be place.rain and place.temperature.
- Loudness masks for the whole day at the listener's parcel, not at the time of the sound: events carry no time within the day (day's gap).
- Water carried downstream (volume, silt, fouling from retting), fire beyond its own parcel, crop blight and sickness between people: each is a row of tables/webs marked gap, with the walk it would use.

Open:
- R17 calls water downstream the one move web. Under R7 the wild's dispersal is the same shape (a conserved amount of a stock passed along place.next_to by a share a night), so it is registered as a second move web, game's. If Zach or the lead would rather it stay game's private step, only the row goes.


### body

The state a living body is in and what it needs: hunger, cold, sickness, wounds, tiredness, the day's work units, the night's need for food and shelter, and the effect on it of eating, of a night and of harm.

Comes from: `night.py` (300); `layout.py` (80); `labour.py` (70); `needs.py` (49); `signs.py` (43); `day.py` (40) and others.

Gaps:
- heal: a wound mending (see types/body.yaml)
- a course of sickness (see types/body.yaml)


### farming

Crops: opening ground for seed, sowing, weeding, reaping and pulling, a crop's nights (coming up, growing, blight, frost, ripening, rotting), and what cropping, rest and dung spread by hand do to the soil.

Comes from: `features/farming/farm.py` (660); `features/farming/signs.py` (215); `features/farming/strips.py` (200); `founders.py` (135); `features/farming/state.py` (110); `verbs.py` (60) and others.

Gaps:
- Fire does not burn a standing crop and blight does not pass from field to field; both would arrive as the form set_back on the crop stock, by a spread web (R17).
- Rain, drought and wet ground do nothing to a crop; only cold does. They would be read from the place's facts in grow.
- A crop standing dead is never cleared by time, only by work or beasts.

Open:
- The away-going crop: today a household that loses its plots keeps its standing crop until it is reaped, because the crop is stored under the holder. With the crop a thing on the parcel, that custom is a claim on the crop (grounds: sown) that claims may make when it hears the event sown; the world needs nothing. Whether society wants that claim is society's design (paused).
- rest and herding's dung use one test (tonight's grazed mark) where today the fallow rule asks 'are beasts standing here now' and the stubble rule asks 'did beasts graze here tonight'. They differ only on a night a herd moves or is stalled.


### fire

Fire as a thing: lighting, feeding, burning down and going out, in a hearth, in a smoke room, in the open, or loose in a building; the heat of fuels; and the warmth and smoke it leaves as facts for others to read (R5).

Comes from: `features/processing/process.py` (130); `night.py` (90); `fuel.py` (29); `signs.py` (22); `features/building/signs.py` (20); `prompt.py` (20) and others.

Gaps:
- Fire does not spread beyond its parcel, and never from a hearth or an open fire.
- Smoke is written on the parcel but nothing yet carries it (the smell web reads it where it is).
- Cooking: 'grain boiled at a lit fire' is body's meal reading whether a fire is lit; there is no cooking act.


### fishing

the runs of fish along the rivers, the shallows at the water's edge, and people taking fish: by hand and with fishing crafts, with gear set in water, and with a weir's or a mill's gap

Comes from: `features/wild/runs.py` (340); `features/wild/river.py` (300); `features/wild/riverside.py` (250); `founders.py` (175); `features/wild/gear.py` (110); `features/wild/signs.py` (100) and others.

Gaps:
- what a weir or a shut gap holds back is fish only: water, silt and fouling are not carried downstream (waters' move web)

Open:
- The shallows are fish in water and refill from the water body's fish: they could as well be waters' stock. Kept here because R14 names them.
- R4 gives a weir one level. Today each section wears and is mended separately and a section's share depends on its own level. Here the weir's share is its sections' shares times the one level.


### foraging

wild food plants as stocks on parcels, each in its season and swinging between heavy and light years, and gathering them

Comes from: `features/wild/foraging.py` (150); `features/wild/plants.py` (134); `features/wild/rows.py` (45); `signs.py` (17); `renewal.py` (12); `features/wild/acts.py` (6) and others.

Gaps:
- wild food gathered at a stop on the road draws no stock (roads'); with stretches as places with a cover (R8) it would be this same gather


### game

wild animals as stocks on places: the one food web they live by, their year, sickness and movement between places, the bands that come near people and raid, their colonies, and how people keep them off (the night watch, the house shut up)

Comes from: `features/wild/groups.py` (650); `features/wild/kinds.py` (475); `features/wild/ecology.py` (400); `features/wild/signs.py` (330); `features/wild/sites.py` (155); `features/wild/conditions.py` (150) and others.

Gaps:
- the food web's nominal livestock food is not tied to the real herds (only bands kill real beasts); tying it would be form kill on herd, not designed
- wild boar and kept pigs, wolves and dogs do not meet as kinds: a kept beast's kind is herding's row, a wild one's is here

Open:
- A band, a colony and a legend each have a life of their own (P6) and the target has no type for them; here a band and a legend are records on the kind's stock at the place, and a colony is a stock. A band could instead be a herd of a wild kind.
- With one land (R7) the food web's grass, browse, mast, nuts, fruit and roots are the land's, the woods' and foraging's stocks growing by their owners' rules, not the food web's own growth curves. The animals' numbers were calibrated on the food web's curves: this needs a recalibration, not byte-identity (DR-1).


### gear

Made pieces with a life of their own: one wear model for every tool and piece of gear (uses, rot, breaking, mending), and gear laid in a set.

Comes from: `features/gear/gear.py` (520); `features/wild/placed.py` (270); `founders.py` (135); `rows/layers/gear.py` (130); `features/gear/state.py` (89); `features/gear/acts.py` (63) and others.

Gaps:
- A broken piece is kept for ever until mended or rotted; nothing is made of worn-out gear.


### herding

Kept beasts: herds watched, milked, slaughtered, driven and led; herds unwatched that wander, tread crops, break up, take the road and are lost; their feeding, hunger, calving, dung and sickness; and hens.

Comes from: `features/herding/herds.py` (425); `features/herding/state.py` (290); `features/herding/signs.py` (240); `features/herding/husbandry.py` (205); `features/herding/road.py` (150); `features/wild/herd_sickness.py` (75) and others.

Gaps:
- Hens are not fed, do not die of age, hunger or sickness and are not housed; only a predator takes them (through goods' form on the store).
- A herd on the road has no grass, water or weather of its own beyond the pack beast's rule.
- Beasts do not age: a calf stays young until slaughtered or driven off as a class.
- A herd's sickness reaches wild hosts nowhere: game reads no fact about sick herds (the query sickness is there for it).

Open:
- Hens: a second kind of kept beast (R14), but today a good in a store, carried, given and traded by the unit. Placed as a kept_beasts row held as goods, so nothing about them changes. Making a flock a herd thing housed at a building would let one rule lay, feed, sicken and be killed for both kinds, at the cost of hens no longer being goods. For Zach.
- A link society has not set: R13 does not say what a herd with no fed_from or housed_at does. Taken: nothing (it eats grass, stands out all winter), which is what a herd nobody holds does today; a world with no society gets P4's default once, at seeding.
- Searching for a herd by its owners' name ('the Reeds' cattle') needs society to resolve the words to a herd before the search starts; herding's own rule matches only the herd's name, kind and 'beasts'.


### hunting

people taking wild animals on land: the hunt as a search over ground, hunting parties, the one take rule and its methods, snares set and left, and taking from a colony

Comes from: `features/wild/hunting.py` (425); `features/wild/methods.py` (200); `features/wild/parties.py` (180); `features/wild/setgear.py` (120); `features/wild/kinds.py` (80); `features/wild/site_acts.py` (60) and others.

Gaps:
- a wound from a beast never heals (body's)


### life

Coming into the world and leaving it: making a body, growing through the stages of life, conception, pregnancy and birth, the care of the young, who dies each night and of what, and the dead (remains: buried, burnt, eaten). Birth and death touch only the body (R16); everything else that follows them is another feature reacting to the events born and died.

Comes from: `features/life/life.py` (330); `signs.py` (216); `things.py` (175); `verbs.py` (170); `world.py` (80); `owners/dead.py` (67) and others.

Gaps:
- Remains never end: there is no rule that removes bones.
- Carers are not a physical fact: an infant's carrier defaults to its mother, and who else may carry it is not modelled.

Open:
- A newborn's name by its line's custom (a forebear's name first) needs the family line, which is society's. Written here as: life gives a plain given name; households renames on born. If the first name should already be the line's, the name has to be an argument of a society step, and birth is then not wholly life's.


### pests

what the wild takes from people's food and what people do about it: pest levels harming fields, the wild kinds' grazing of standing crops, rats and mice in stores and at doors, the cat and the owl that stop them

Comes from: `features/wild/vermin.py` (205); `features/wild/kinds.py` (150); `features/wild/pests.py` (147); `features/wild/signs.py` (110); `features/wild/loads.py` (75); `features/stores/stores.py` (70) and others.

Gaps:
- blight and pests do not spread from field to field: a level is one number for the place (the spread web)
- the sickness of people itself (its course, recovery) is body's and not designed; pests only uses the form

Open:
- R14 gives pests 'flocks on crops'. A flock's raid is run by the one band rule (gather, approach, scare, raid), which is game's; pests has the grazing every night and the flocks' part no raid took.


### processing

Goods made into other goods by a recipe: at once at a fitting (grinding, milling, baking, cheese, smelting, coin, boiling salt, cord, salting), or over nights in a vessel or on a rack (smoking, hard curing, drying, retting).

Comes from: `features/processing/process.py` (430); `founders.py` (258); `features/processing/state.py` (150); `verbs.py` (140); `rows/layers/process.py` (95); `features/processing/api.py` (31) and others.

Gaps:
- Each stage of a cure is its own item; with goods as amounts this is the only way to say half done (paused, DA-21).
- A recipe done at once takes no time beyond the act: bread does not bake overnight.


### roads

All of travel: roads and their stretches, the act of setting off, moving a stretch a day, the night on the road (trouble at a ford, a bridge or a pass, good places, parties meeting, things found), arriving, hidden ways, and the marks travellers leave (R8).

Comes from: `features/roads/roads.py` (430); `features/roads/signs.py` (295); `owners/people.py` (85); `layout.py` (75); `verbs.py` (60); `data.py` (45) and others.

Gaps:
- What a good place gives is made from nothing; it should be drawn from a stock at the stretch (foraging's plants, land's grass).
- A bridge that falls or is mended: the fixture's soundness is structures', but nothing wears or mends a bridge today.
- Seeing or hearing from a stretch into the place ahead, beyond the one party seen coming in.
- A party overtaking another going the same way never meets it.

Open:
- The roads' night runs at nightfall, before waters' night, so a ford reads last night's river. That matches today (trouble follows the rain by a day); to read tonight's, the order would be turned when R21 is built.


### structures

Every built thing on the land, buildings and fixtures alike: raising and finishing, rooms and fittings, one soundness scale, wearing, breaking and mending, the door, where goods lie inside a building, and the lines written on what is built.

Comes from: `features/building/acts.py` (640); `features/building/buildings.py` (440); `features/building/state.py` (215); `features/farming/farm.py` (170); `features/wild/weir.py` (165); `features/building/signs.py` (165) and others.

Gaps:
- Fixtures other than weirs do not wear or break (see types/fixture.yaml).
- Nothing built is ever pulled down.

Open:
- Whether fittings become things (types/building.yaml).


### waters

Water itself: each lake and reach of river as one water, its level, flow, spate and ice written each night from the weather over its catchment, and the resident fish in it held once (R9).

Comes from: `features/wild/water.py` (130); `features/wild/river.py` (120); `features/wild/runs.py` (88); `features/waters/bodies.py` (60); `features/wild/areas.py` (46); `features/wild/riverside.py` (45) and others.

Gaps:
- Water carried downstream day by day, with silt and fouling (the move web along flows_to).
- Flood: water over its banks changing the ground beside it or harming what stands there.
- Fish moving between reaches by themselves; runs are fishing's and move on its own rule.


### weather

The sky: it draws each day's weather for the region and each place from the seed and the climate, and writes it as stored facts on places, stretches and parcels, once at dawn and once at night. Nothing asks it; everything reads the facts (R6).

Comes from: `features/weather/climate.py` (350); `signs.py` (102); `features/weather/environment.py` (70); `rows/weather.py` (60); `features/wild/conditions.py` (55); `features/wild/kinds.py` (55) and others.

Gaps:
- A registry of named conditions over the facts (a frost run of n nights, rain after dry) that several features could share; today each reader writes its own test on the facts.
- Wind direction; a storm's path as something others can follow.
- Weather harming things directly. It harms nothing: each feature reads the facts in its own step (woods a gale, structures frost and wind, goods the wet).

Open:
- A world with no climate block: R6 keeps the scheduler only, so such a world runs on the default climate's numbers, or loads without weather and has the floor's mild days. Old worlds made under spells then do not replay on the new code (DR-1 allows this).


### woods

Forest and scrub: trees, young growth, dead wood, mast and willow rods as stocks the woods grow themselves, what felling leaves, a gale's windfall, and a forest thinning to scrub and coming back.

Comes from: `features/woods/forests.py` (150); `founders.py` (95); `features/wild/willow.py` (74); `signs.py` (45); `features/wild/signs.py` (35); `features/wild/ecology.py` (30) and others.

Gaps:
- A wood spreading onto ground beside it, or scrub that was never forest growing into one.
- Fire in a wood (the spread web).


### agreements

Agreements and their legs: what is owed, settling it each day where payer and payee meet, crediting gifts against a debt, arrears, release.

Comes from: `agreements.py` (226); `world.py` (22); `here.py` (12); `verbs.py` (5); `view.py` (4).

Gaps:
- Breach: a leg never paid stays in arrears for ever; a nightly step here would decide when an agreement has failed and what follows. Not designed.
- A work leg's last day and purpose are not enforced.
- Those present when an agreement is struck are carried on the event struck for memory to keep; nothing in society reads witnesses.


### book

The household book and a person's own: standing rules in a fixed grammar that sort arriving goods, hold back a floor, order and share the meal, and spend spare time on chores.

Comes from: `book.py` (1370); `features/processing/process.py` (30); `here.py` (25); `founders.py` (15); `prompt.py` (15); `shapes.py` (14) and others.

Gaps:
- The head cannot take up or turn down a proposed rule; proposals pile up. The act would be an operation here.
- A rule kind's effect is its handler; a new kind is a row and code, never data alone.


### claims

Every claim over a thing, the rights it carries, and the one answer to 'may this person do that with this thing'. All ownership in the engine is a claim made here (R12).

Comes from: `features/farming/farm.py` (110); `verbs.py` (100); `world.py` (70); `features/life/life.py` (65); `state.py` (62); `features/farming/state.py` (40) and others.

Gaps:
- Nothing settles a dispute.
- Nothing joins two neighbouring strips again when one party comes to hold both; the operation is land's, the occasion would be claims'.
- A household's two holding customs cannot be changed after seeding or founding.

Open:
- Grounds left: today a heap in the open is 'nobody's' when taken from, though its leaver sees it listed as theirs. As a claim, taking from another's heap would become a theft that conflict records. The target keeps today's rule by giving the grounds left no right to exclude and having conflict ignore it; Zach may want it otherwise.


### conflict

Setting on a person, breaking into a building, standing guard over a building against people, taking what is not one's to take, and the fight that settles each. The harm itself is the body's; the call of the woken is reactions'.

Comes from: `settle.py` (190); `signs.py` (118); `fuse.py` (92); `verbs.py` (65); `features/roads/roads.py` (40); `features/wild/placed.py` (16) and others.

Gaps:
- Nothing follows a theft or a killing in society: no penalty, no feud, no outlawry; only what people come to know.
- A wound never heals (the body's gap); conflict only asks for it.
- Guarding a building by day has no effect on anything.


### exchange

Giving goods to a person or a household, and offers: making one, taking one up, withdrawing it, its lapse. It ends where an offer is taken: what is then owed is agreements'.

Comes from: `agreements.py` (240); `verbs.py` (85); `founders.py` (38); `here.py` (15); `day.py` (15); `world.py` (14) and others.

Gaps:
- An offer cannot be answered with a counter-offer; one makes a new offer.


### households

Households: who belongs and who heads, partners, the head's standing order for the children, and the household's side of every allocation the world needs: who eats what from where, who sleeps where, which store feeds and houses a herd, where goods that do not fit go.

Comes from: `features/life/life.py` (140); `verbs.py` (95); `world.py` (85); `founders.py` (70); `here.py` (70); `night.py` (70) and others.

Gaps:
- The customs of a household (who admits) cannot be changed by any act.
- A partnership has no effect on membership: partners may sit in two households.


### talk

What people say to each other and who hears it: speech aloud and private words by day, the evening at the hearth, and meetings called and held. It moves no goods and writes no mind: it announces what was said and to whom, and memory decides what each hearer keeps.

Comes from: `day.py` (180); `evening.py` (150); `prompt.py` (31); `verbs.py` (25); `here.py` (8); `state.py` (6) and others.

Gaps:
- Hearing is by place, not by the sound web: nobody overhears from next door or across a field.
- A meeting decides nothing.
- Speech between places (a message carried) does not exist.

Open:
- Talk is placed in society, not the mind: it has rules between people (who may speak where, who hears, how many private words, who shares a hearth, who came to a meeting) and state of its own (the meeting), and none of that is what one person knows. What a hearer comes to know is memory's, reached by the event said (P5). Put in the mind it could write minds directly, but the mind would then own a public thing (the meeting) and public acts.


### knowledge

What each person can do: the crafts they know and how well, the one rule by which practice, watching, being told and being taught raise them and neglect fades them, familiarity with kinds of animal, and lore (lines of handed-down knowledge that features contribute and a world seeds). It does not decide whether a craft can be done here now: that is acts'.

Comes from: `knowledge.py` (300); `learning.py` (200); `features/wild/methods.py` (122); `settle.py` (98); `founders.py` (90); `iface.py` (60) and others.

Gaps:
- The hunt's own curve (a multiplier from 1 to 8) has to be re-expressed as a learning class before the older counters can go (R24): the class's numbers are not set.


### memory

The one author of every mind (P5): what a person remembers, has noted, believes, knows of the world and intends. It writes a mind from what reached the person (signs), from what happened to them (events) and from their own reply; no world or society feature writes a mind.

Comes from: `perceive.py` (266); `memory.py` (259); `prompt.py` (107); `things.py` (75); `here.py` (75); `tags.py` (61) and others.

Gaps:
- Interests do not follow what is learnt after seeding (see types/mind.yaml).
- A mind does not forget what it knows of the world: beliefs, things and land carry a day but nothing fades them.

Open:
- The prompt's snapshot of what the morning message last showed (view, view_next) sits in the mind today. It is the prompt's bookkeeping, not something the person knows, so it is not a key of the mind here: it would be the prompt's own record on the person's seat in the cast. That is area H's to place.


### acts

doing what a person chose: reading a reply's acts into registered verbs, giving each person their turn within the day's units, finding the verb row or the face for the target, and running it; and the generic verbs themselves (gather, work, make, set, tend, take, give, guard, name), which do nothing but resolve a craft or a face that a feature registered

Comes from: `verbs.py` (400); `shapes.py` (330); `knowledge.py` (260); `features/farming/farm.py` (190); `day.py` (100); `modifiers.py` (85) and others.

Gaps:
- A person's position inside a place is still only the list of sites they acted at. If people come to stand somewhere, it is a kernel move of the person to the site, and `sites` goes.

Open:
- `rest` is kept as a verb row with no face and no effect, so that a reply can say it; it could as well be the reader's word for an empty plan.


### day

the clock and the order: the phases of a day, the derived order of every feature's registered steps inside them, and the two resets of scratch (the day's at dawn, the night's at nightfall). It holds no rule of the world

Comes from: `day.py` (60); `night.py` (20); `view.py` (5).

Gaps:
- A time of day that rules read (an hour of light, how long a walk leaves for work) does not exist: phases are an order, not a clock. If wanted it is this feature's, as a length each phase declares.


### prompt

what a person is told: it assembles each message (the system text, the morning, a round of talk, a night call, the evening, the memory request) from rows features registered, for one reader in their context, within a budget; it renders 'what you can do' from the verb and craft registries; and it fits a set of lines to a cap by a declared drop order. It states no fact of the world itself

Comes from: `iface.py` (250); `founders.py` (185); `prompt.py` (148); `view.py` (120); `core.py` (55); `knowledge.py` (37) and others.

Gaps:
- A section cannot yet say 'changed' in its own terms: the 'what changed since your last morning' pass compares what each row showed. A feature that wants a finer rule (a store down by a third) would give its row a change test.


### reactions

something is happening tonight (or to a party on the road), and those who detect it in time may answer before it is over: the registry of kinds of such happening, who may detect each through the sight and sound webs, one call a person a night, how many acts the time allows, and handing each answer to the kind's owner. The fuse made general (R19)

Comes from: `fuse.py` (125); `features/roads/roads.py` (45); `day.py` (40); `prompt.py` (15); `features/herding/road.py` (14).

Gaps:
- A house fire is a registered kind with no source: no fire breaks out in the night except a smoke room's, which burns without a call. A beast at the fold, a flood and a birth are not kinds.
- Events inside one night have an order but no clock: a call allows a number of acts, not a time.


### senses

what reaches a person: gathering the sign rows features registered for what is at a place, the one noticing rule (the row's plainness, the web for its sense, where the person was, their attention, their eye), the day's attention, and choosing what each person notices at dawn and in the evening. It hands each line that reached a person to the receivers the mind's features registered. It imports no feature, performs no act and writes no mind (R18)

Comes from: `perceive.py` (395); `things.py` (256); `signs.py` (255); `features/wild/river.py` (50); `features/roads/roads.py` (45); `layout.py` (30) and others.

Gaps:
- A sign of a raid as it happens reaches only those reactions wakes; neighbours not woken learn of it from the break-in mark next morning.
- Sickness and old age before a death show nothing, because the state holds nothing (body's and life's gaps).

Open:
- 'You had the feeling X was watching you' is a line the engine writes about a feeling. The senses guide forbids feelings a person did not choose. It is kept because it exists and reads real state (X's attention), but it is the one row that strains the guide; a plainer wording ('X's eyes were on you more than once today') would not.
- Shutting an open gate on noticing it goes (R18). If Zach wants the behaviour, it is a standing rule of the household in the book ('shut our gates when found open'), done as that person's act.


### play

running a world: the run loop over the day's phases with a checkpoint at each; the cast (which model, bot, record or human answers for whom); model calls and conversations; bots; the stops (a pause, a wait for a person, a day abandoned, the week's use); the script of a run; a person playing through a page or a terminal

Comes from: `features/wild/bot.py` (540); `day.py` (520); `run.py` (330); `features/bots/livelihood.py` (291); `api.py` (188); `converse.py` (77) and others.


### record

what people look at of a run, built from the journal and never authoritative: views of state, beliefs and calls; the nights and days of a run as rows; branching a run (rewind, fork, replicates, continue); the chronicle page; the files exported for publishing and for drawing

Comes from: `exchange.py` (301); `chronicle.py` (149); `views.py` (140); `branch.py` (135); `day.py` (40); `run.py` (40).

Open:
- The layout of places (a seeded spring model) and one frame a day leave the engine for c2viz: a position the state does not hold is a presentation choice (the visuals rule). record keeps state_at, which is all a drawing needs.


### world_build

making a world from a world file: reading and checking the file against what the loaded features declare, expanding each person's livelihood into the parts features contributed, and running the registered seed steps in their derived order, each through the kernel's apply

Comes from: `livelihoods.py` (420); `founders.py` (303); `features/wild/areas.py` (143); `world.py` (90); `variants.py` (45); `land_grid.py` (31) and others.

Open:
- Whether a livelihood's fill (which household gets which specialism) is world_build's keyed draw or a generator's outside the engine (landgen) is not settled here; the row type and the check are the same either way.


## Types

| Type | Realm | Families | What | Fields | Links | Kinds |
|---|---|---|---|---|---|---|
| **agreement** | society | record | What two parties agreed when an offer was taken: its legs, paid at once or left owing and settled day by day. | 1 | 3 | done_at_once, standing, seeded_debt |
| **body** | world | body | A living person as a physical thing: where it is, what it carries, how old it is, and what state it is in (fed, cold, sick, wounded). | 13 | 5 |  |
| **book** | society | record | A household's or a person's standing rules for the routine: where goods are kept, what is eaten first, how the meal is shared, what is done with spare time. | 0 | 1 | household, own |
| **building** | world | made_thing, place | A built thing people go into: a house or a camp, with rooms and fittings. Its store is a holder in it and its fires are fires in it; what happened to it are marks at it. | 11 | 2 | house, camp |
| **claim** | society | record | One party's standing over one thing: who, over what, on what grounds, with which rights, until when. Every way of owning in the engine is one of these (R12). | 1 | 3 | holding, leave, open_grant, disputed, working |
| **fire** | world |  | A place where something burns, lit or not: the fire of a building's hearths, the fire of a smoke room, a fire in the open for a night, or a fire loose in a building (R5). Whether it burns, its fuel and its heat are fire's record on it. | 1 | 3 | hearth, smoke, open, loose |
| **fixture** | world | made_thing | A fixed thing at a spot that is not entered, made or not (a landmark nobody built is one with no cost and no wear): a fence or wall, a gate, a weir, field works, a bridge or ford, a standing stone, carved post or cairn, a grave, gear set at a spot. Structures makes and ends every one; the feature that uses it attaches its own record (R4). | 4 | 5 | fence, gate, weir, field_works, bridge, ford, standing_stone, carved_post, cairn, grave, set_gear |
| **herd** | world | grouping, body | A group of kept beasts of one kind that stand and move together, at a parcel or at a stretch of road, counted by the classes its kind declares. | 5 | 6 | cattle |
| **holder** | world | holder | Anything that holds goods and nothing else: a person's hands, a building's store, a heap in the open, a cache, a vessel (a rack's loading, a set's catch). Was the container; the dead, set gear and lots are no longer told apart by its optional fields (R10). | 5 | 7 | hands, store, heap, cache, vessel |
| **institution** | society | party, grouping | A standing group of people with a head; today only the household. With a person it is one of the two sorts of party that can hold a claim, make an offer or be owed a debt. | 2 | 1 | household |
| **knowledge** | mind | store | What one person can do and is used to: a record for each craft they know anything of (level, skill, the counts that move them), and how familiar they are with each kind of animal. | 1 | 1 |  |
| **mark** | world | mark | Something that happened at a spot and can still be noticed there: tracks, blood on trampled ground, a door forced, ashes, a line cut over a door. One type for every dated happening a later comer may read; it fades by its kind's rule and then ends (R11, P7). | 5 | 1 |  |
| **meeting** | society | record | People called together at a place for a morning: who called it, where, for which day, about what, and who came. Today it is an unlisted field on the parcel or building where it is held (P6). | 2 | 2 | morning |
| **mind** | mind | store | Everything one person remembers, has noted, believes, knows of the world and intends: one store per person, every part a key in memory's registry (table mind_keys), every write made by memory. | 1 | 1 | rewriting, appending |
| **offer** | society | record | A proposed exchange made face to face: what the offerer gives and wants, to one person or to anyone there, in lots. It exists only while it is open. | 1 | 4 | to_one, to_anyone, on_road |
| **parcel** | world | place | A piece of ground inside a place, of one cover and a size, with soil. The unit where work is done and where things stand, lie and grow. A field held in parts is several parcels (R3). | 21 | 4 | field, pasture, meadow, forest, scrub, water, built, rock, heath, moor, fen, saltmarsh, plain, hills, mountain, river valley |
| **person** | society | party | Who someone is among others: their name, their kin, the household they belong to. Their body, where they are and what they carry are the body's; what they know is the mind's; which model plays them is the run's cast. | 1 | 7 |  |
| **place** | world | place, grouping | A named piece of the world one can be at: a village, a camp, or a tract of wild country. It groups parcels, has a position and a height, and carries the day's weather and the state of the ground as facts. | 20 | 3 | settlement, camp, tract |
| **region** | world | grouping | A stretch of country under one sky: it groups places, and holds what the weather keeps for all of them at once (the run of days it is in, the year's lean toward warm or wet). One region today. | 4 | 0 |  |
| **remains** | world | body, holder | The dead: what a person's body, or a beast's, becomes when it dies. It lies where the death was, holds what the dead carried (and a beast's meat, offal and hide), and is buried, burnt, eaten or left. | 8 | 2 | person, beast |
| **road** | world | grouping | A way between two places: it groups its stretches, in order. Not a place itself (people are at a stretch) and not a made thing (nothing builds or wears one). | 2 | 1 | track, path |
| **run** | run |  | the engine's own record of one run, inside the world's state: the clock, the one id counter, the seed and a branch's salt, which features are loaded, today's announced events, and the cast of who answers for whom | 11 | 0 | event |
| **stock** | world | stock | One amount of one kind of thing the land bears (trees, grass, fish, clay, a kind of game), at a parcel, a place, a stretch or a water body. Made and owned by the feature that registered its kind (R2). | 3 | 5 |  |
| **stretch** | world | place | A day's travel of a road, as a place: travellers, their beasts, things lying, landmarks and marks are at it. It has a cover as a parcel has, and the day's weather as a place has (R8). | 15 | 3 |  |
| **water_body** | world | grouping | A lake, or one reach of a river or brook: the water parcels on it are one water. It holds the water's own state (level, flow, ice) and, once, the fish in it (R9). | 9 | 3 | lake, river, brook |


## Row types

| Table | Owner | What | Contributors | Replaces |
|---|---|---|---|---|
| **access_words** | access | the words the access questions are asked in: the four uses of `may` and the purposes of `means`. A feature that asks about a new purpose registers it | 6 |  |
| **act_fillers** | acts | who may add acts for a person whose own plan is done with units left: asked in order by the turn loop | 3 | hook_points |
| **act_options** | acts | a way of doing an act that a person writes on it (hidden, a method such as dibbling or a cairn, on trouble push on): what it changes for the handler and what it adds to the cost | 8 | crafts, wild_methods |
| **answerers** | access | who answers the three access questions in a world with society loaded: a row a feature, a question and (for means) a purpose | 3 |  |
| **ask_rounds** | play | an occasion on which people are asked: registered by the feature whose occasion it is; play makes the calls (P14) | 5 |  |
| **bot_scripts** | play | a script that answers for a person in place of a model: registered by name, by a feature or for a livelihood; it reads the world through the same queries the prompt does and returns acts | 4 | registries |
| **buildables** | structures | Anything one can build: a building of a kind of room in a stuff, a camp, a room added, a monument, a fence or wall, a weir part, field works, a bridge, a grave. One row type; each becomes a way of using the build verb at load. | 6 | blueprints, fences, wild_weir_parts, landmarks |
| **built_of** | structures | What a building can be built of (wattle, timber, stone, camp stuff): how it wears and breaks, what it can carry (storeys, room kinds), what mends it. | 1 |  |
| **claim_grounds** | claims | The grounds a claim can rest on, and for each: the rights it starts with, what it may be a claim on, the event or act that makes it, whether it counts as holding, and what ends it. Every way of owning in the engine is a row here (R12). | 1 |  |
| **colonies** | game | one row per kind of colony people can work (heronry, rookery, beaver lodge): where it settles, its size and growth, its season, what troubles it, what it eats or harms beside it, what can be taken from it, and a lodge's dam | 1 | kinds.SITES (not in the map's inventory) |
| **covers** | land | What covers a piece of ground: a parcel's kind and a stretch's. One row says how it is called, what it lets sight and sound through, what it takes to clear, and what it gives a field made from it. Road terrains are rows here, not a second table. | 5 | covers, clearing, terrains |
| **crops** | farming | A crop family that can be sown: its seed and what it gives, how it grows by season, what it takes from and gives back to the soil. | 1 | tables/crops (rows/farming.py CROPS), rows/farming.py CROP_OF and SEED_CROP (derived lookups), the pack column (a feature is loaded or not, R23), strips.py PULL |
| **events** | kernel | every kind of event: a name, what it is on, and a typed payload. The kernel's four are the life of a thing; a feature's are what it did. An event carries no words: a sign row gives it words for whoever notices it | 29 | hook_points |
| **finishes** | structures | How finely a building is finished (plain, fine, rich, grand): the factor on materials and work, and its words. | 1 | tiers |
| **fittings** | structures | One kind of fitting put into a building. The row holds only what putting it in, the floor it takes and its wear need; what happens at it is a record attached by the feature whose rule that is. A row is contributed by the feature that uses the fitting. | 6 | fittings |
| **forest_kinds** | woods | A kind of woodland: how much standing timber, young growth and dead wood a unit of size bears, and how fast trees and young growth come back. | 1 | forest_kinds |
| **forms** | kernel | the effects one feature may have on a thing it does not own, by the family of the target (P12). The caller names the form; the owner of the target's kind answers in its own way; the caller never learns who that is | 11 | hook_points |
| **frame_lines** | prompt | A line of 'How life goes', told to everyone in the system text: one plain statement of one feature's fact. Each belongs to the feature it describes; a world without the feature has no such line, and a world setting can switch a clause. | 11 | prompt_core (core.py CORE, EVENING_CLAUSE, CHILDREN_OFF, VIEW_CLAUSE and the hand-written variants) |
| **gear_lives** | gear | How a made piece wears out: what a use is counted in, how many it has, how fast it rots wet and dry, whether and with what it is mended. It is gear's record on an item's row (tables/items, gear.life), kept as its own table because every row is gear's. One model for every tool (R24): the older tools' lives are rows here like any other. | 1 | gear_lives |
| **given_names** | life | Names a newborn may be given, by sex. | 1 | names.py MALE and FEMALE |
| **herd_diseases** | herding | A sickness of kept beasts: which kinds take it, how it passes between herds and in from wild hosts, how long it runs, how many it kills, what it costs in milk. | 1 | the kept columns of wild/kinds.py DISEASES (map: tables/wild_diseases), the herd and carcass entries of wild/kinds.py DISEASE_SIGNS (these become herding's rows |
| **items** | goods | One kind of good. The row itself says only what it is, its unit and its words; everything a good can do or suffer is a typed record attached by the feature whose rule reads it (P9). A row is contributed by the feature that produces the good. | 13 | items, wild_items, keeping_classes, store_containers, gear_lives |
| **keeping_conditions** | goods | One condition a portion of goods can lie under, and what it does to keeping: the risks it removes, eases or adds, or a factor or fixed share of its own. The one keeping rule (R24) is: a good's base rate from its keep_days, raised by every risk it meets that its conditions leave, times the conditions' own factors. | 4 | decay, keeping_classes, store_spaces, store_containers |
| **kept_beasts** | herding | A kind of beast people keep: its classes, what it eats, how it breeds, what it yields alive and dead, how it behaves unwatched and on the road. Everything about cattle that is today spread over herding's code, one parameter block, the slaughter craft row and the world's parameters. | 1 | herding/state.py ROLES and ROLE_WORD, rows/animals.py HERDS (as the cattle row's wandering, splitting, road and pack columns), the world's parameters under 'cat |
| **learning_classes** | knowledge | The classes of craft by how they are learnt: the odds of an untaught try at each level, the extra materials it wastes, the score each level takes, and the range of skill. | 1 | learning.py CLASSES, data.py SKILL (basic, trade and hard curves), learning.py CLASS_OF becomes the column craft_learning.class on each craft's row |
| **leg_kinds** | agreements | The sorts of leg an offer or an agreement can carry, and for each: the terms it holds, how a person writes it, when it falls due, what counts as paying it, and what happens when it is not paid. | 1 |  |
| **life_stages** | life | The stages of a life in order, each a share of the world's lifespan, with what each stage means to the features that care. | 1 | rows/life.py LIFE.shares and the per-stage blocks, PHYSICS youth_units, elder_units, beds by stage |
| **listeners** | kernel | how a feature reacts to an event: a row naming the event, the operation of its own that runs, and what it must follow. The only way society and mind learn what the world did (R16, P5) | 18 | hook_points |
| **livelihoods** | world_build | a way a household lives, used only when a world is made: a row that names parts other features contributed (crafts by band, the holdings it is likely to have, founders' lines by id) and is checked against them at load. Nothing reads it after the build | 13 | livelihoods, holdings |
| **lore** | knowledge | Handed-down knowledge as rows: a line a founder may be given at world build and keeps for good. Each row is contributed by the feature it is about; a world without the feature has no such line. | 13 | data.py LORE (one row), founders.py: the founders' lines by id, each moved to the feature it describes |
| **mark_kinds** | marks | A kind of mark: what happened, where such a mark may lie, how long it can be read, how it fades, what same-day marks do when they meet, and the small typed payload its signs read. | 15 | the trace type's kinds (tracks, ruts, ashes, fight), parcels.hunted, parcels.slaughter, parcels.fight, parcels.grazed, buildings.broke, buildings.fire_hit, buil |
| **mind_keys** | memory | The registry of every key of a mind: its shape, what fills it (an event, or signs of a kind), how it is shown, and whether a newborn is given its mother's. A key not here cannot be written; checked at load. | 1 | minds.py KEYS (eight keys), the unregistered keys of perceive.py's blank store (days, memory, kept, beliefs, kin, places, land, today, log), the eight mind fiel |
| **morning_sections** | prompt | A section, or a line within a section, of a message a person is sent: mostly the morning message's 'here, as you see it' and 'you', but every message kind is assembled the same way. Each row is given by the feature whose state it tells, with the query that makes its lines for a reader. | 24 | view.py's sections written in one function, prompt.py's place, beast, house, family, thing, kin and map lines, the talk, meeting, night-call, lighten and memory |
| **noticing** | senses | The factors of the one noticing rule as parameters, each with its named cases: what one's presence at a spot is worth, what attention multiplies, how far each sense carries. A parameter block with decided or calibrate on each value; the open-ended parts are columns elsewhere. | 2 | rows/senses.py NOTICING, the noticing entries of the weather block (ENV), the fixed chances of the raid's detection row (they are each role's plainness on the r |
| **operations** | kernel | every named change of state: the table kernel.apply reads. Replaces the primitives table; each feature registers its own, and the kernel's eight (make, end, move, change_kind, split, join, link, announce) are the only ones that touch structure | 33 | primitives |
| **params** | kernel | every number a world file may override: declared by the feature it belongs to, with its unit and its clock. Replaces the PHYSICS block, the central list of rate clocks, and the clocks hidden in content rows | 34 | physics, rate_clocks |
| **pest_kinds** | pests | one row per pest or other fast kind kept as a level (slugs, aphids, ladybirds, moles, leatherjackets, fungi): its ground, its seasons and weather, what it harms or feeds, what keeps it down, the guard against it, and the words for it | 1 | wild_loads |
| **processes** | processing | One way goods wait and become other goods over nights: how many nights, what must hold each night, the fuel a fire must have, what a failed night costs. Recipes that wait name one. | 1 | processes |
| **reaction_kinds** | reactions | A kind of happening that those who detect it may answer before it is over: where tonight's come from, who may detect one and how plainly, how much time it leaves, and what may be done about it. | 7 | rows/conflict.py FUSE, fuse.py SOURCES, DETECT, CHOICES, the words of each choice in prompt.py's night-call message, the roads' and herding's fuse rows |
| **recipes** | processing | Goods into goods: what goes in, what comes out, where it is done and with what. Done at once at a fitting or in hand, or by loading a lot that waits by a row of tables/processes. One of the four row types the crafts table becomes (R20). | 5 | crafts |
| **reply_fields** | acts | the fields of a reply: `actions` is acts' own; every other field (say, tell, notes, pins and forgets, rules, fallback, offers, memory) is registered by the feature that reads it | 5 |  |
| **reply_lines** | prompt | One key of a reply: how it is told to the person, its JSON shape, and which feature reads it. The told format and the schema are both made from these rows, so they cannot differ. One format (R24). | 9 | core.py reply_text, prompt.py SCHEMA and schema_for, prompt.py REPLY_LINES (retired, R24) |
| **rule_conditions** | book | The kinds of condition a rule's when and unless may be: each an object with stated fields, read only from what the household could know. | 1 |  |
| **rule_kinds** | book | The kinds of standing rule a book may hold, and for each: the fields it must and may carry, the moment of the day it is read at, and the handler that applies it. | 1 | rule_kinds |
| **scares** | game | what a watcher scares a band with (fire, clappers, a horn; and the dog, herders, a bare watch): what it needs held, what it burns, and the words for it | 2 | wild_scares |
| **seed_steps** | world_build | a step by which a world file becomes state: registered by the feature whose things it makes, with the section of the file it reads and what it must follow | 27 | seed_steps |
| **sense_receivers** | senses | What is done with a line that reached a person. Senses hands every delivered line to each receiver in order; the receiver decides what the person comes to know (P5). | 4 | perceive.py writing mind.today, mind.beliefs, mind.land, mind.places, mind.kin and mind.log, things.remember, herding's notice_own, knowledge.saw called from pe |
| **shapes** | acts | the eleven shapes a person's acts are listed under in the prompt (go, gather, set, tend, make, work, build, move, change, agree, force): a name, the arguments as written and one grammar line. What stands under a shape is derived from the verb, face and craft rows that name it | 1 | act_shapes |
| **shown_to** | prompt | A named condition on a person that a verb's face cites to say who is shown it (grown; a head; one with set gear standing). Display only: whether an act may be done is its handler's. Each name is registered by the feature that can answer it. | 7 | shown_to (iface.py WHO), the registry slot `who` |
| **sightings** | book | The things a household may have noticed that a rule's condition can name (the run, frost, the river rising, rats), with what a person may call each. Which signs count as each is said on the sign's own row, by id; no words are searched. | 1 | sightings |
| **sign_scopes** | senses | A named test or factor on a person and a sign, answered by the feature that knows: who may read a row, and how well. A sign row cites a scope by name; senses asks the answerer and never learns which feature it is. | 3 | the `who` values of sign rows (doer, others, inside, setter, seen, stranger), knows, lay and knack as code in perceive.py and signs.py, the eye rows of NOTICING |
| **signs** | senses | One possible sign of a state, a happening or a mark: its sense, its words, the named condition under which it holds, how plain it is, and who may read it. One row shape for every feature. Rows come in bundles: a feature registers a bundle for a subject, with the query that builds the bundle's context. Each observer meets each row on its own through the one noticing rule. | 23 | signs (the central rows), the wild's two helper row shapes, the covers' ambient tuples, EVENT_EXTENT, perceive.py ROUTINE, a row's condition and words as code,  |
| **spaces** | structures | A place goods lie inside a building: a fitting that stores (granary, cellar, bins, smoke loft, woodshed, vault) or a floor. Says how much it holds and what it takes; the sort fills spaces and vessels in the declared order. How goods keep there is the matching row of tables/keeping_conditions. | 1 | store_spaces |
| **spec_sections** | world_build | a section of a world file: declared by the feature that seeds from it, with its shape and how it is cut when a world is cut down to some places | 22 |  |
| **steps** | day | a step of the day or the night: registered by the feature that does it, with the phase it runs in and what it must follow. The order is derived, printed and pinned by a test (P10); target/day.yaml holds the frame and the constraints | 35 | day_steps, night_parts, hook_points |
| **stock_kinds** | land | A kind of stock the land can bear: its unit, who grows it, how the take answers its thinning, and, for a kind land grows, the numbers of the one regrowth rule. | 8 | resources, the renewal rules' registry (fast, threshold, finite, endless, accrues as columns here; slow, young, dead, periodic, seasonal, shallows, willow, popu |
| **taking_methods** | hunting | one row per general way of taking wild animals (hunt, stalk, drive, net, snare, den work, gather young; trap in water, gill net, set line): what a target must be like, what raises the take, the gear that helps, and for a method that is set and left, its gear's numbers and words | 2 | wild_methods, wild_gear_words (the set methods' nouns and phrases), the taking-method part of the shared crafts table (R20) |
| **verb_faces** | acts | a face of one of acts' generic verbs: what the verb means when aimed at one type and kind of thing, contributed by that kind's feature | 14 | verbs, act_shapes, wild_gear_words |
| **verbs** | acts | the acts a person can name in a reply: one row a verb, contributed by the feature the verb is about, with its arguments, its manual line, its one function and its cost together | 16 | verbs |
| **weather_day_types** | weather | A kind of day over the whole region, after Lamb's types: how often it comes, how long it holds, what it does to temperature, rain and wind, and which spell it is called. | 1 | the types block inside the climate parameters, the table from day type to spell |
| **weather_eras** | weather | A regime of the climate over years: its lean in warmth and wetness, how it shifts the day types, how long it lasts and what follows. Rare shocks (a dark year) are rows of the same shape with a chance and a length in years. | 1 | the eras and shocks blocks inside the climate parameters |
| **weather_kinds** | weather | The six names a day's weather is called by: clear, rain, heavy rain, fog, snow, gale. A name is cut from the stored facts for words and signs; no rule reads the name. | 1 | weather_kinds, spells |
| **webs** | webs | One way something travels: what is carried, whether it is copied, moved or spread, along which link, what the step rule reads, when it is worked out, and who owns the rule. The three senses are the floor's own rows; a move or spread web is registered by the feature whose rule it is, which calls webs' walk from its own night step. | 8 | webs.yaml of the map (13 entries), NOTICING.carry and NOTICING.within, the weather block's visibility entries (night, smoke, crop_high, felled, mask, snow_groun |
| **wild_foods** | game | one row per food of the food web: its quality, its fine and coarse parts, and where the food web finds it: a stock kind (the land's grass, the woods' mast and young growth, foraging's plants, waters' fish), one of game's own stocks, or a food source a feature registers (the standing crop, the exposed stores) | 2 | wild_foods |
| **wild_kinds** | game | one row per kind of wild animal: its biology for the food web, its traits, what it is like to hunt and what it gives, the body it gets through gaps with, how it behaves near people, and its leader and legend if it has them | 3 | wild_kinds, wild_near_people, wild_gear_words (the words for a beast's condition), the 18 animal rows of the shared resources table |
| **wild_plants** | foraging | one row per wild food plant: its layer, the good it gives, its seasons, how it comes back and rots, where it grows, what swings its year, how easy it is to gather, whether it poisons, and the words for it | 2 | wild_plants, the 10 plant rows of the shared resources table |
| **yield_crafts** | acts | a craft of gathering or work done at a site, whose result is worked out by a registered yield kind; one of the four row types the crafts table becomes (with recipes, act options and taking methods) | 13 | crafts, wild_crafts, clearing |
| **yield_kinds** | acts | the kinds of yield a yield craft may name: each with the one function that turns a work record into what came of it, and the owner's answer to 'can it be done here now'. The only route by which the craft worker reaches a feature | 10 | yield_kinds |


## Where today's largest modules go

| Module | Lines today | Goes to | Largest parts |
|---|---|---|---|
| `verbs.py` | 2253 | 24 | acts 400, goods 305, table:verbs 235, life 170, retire 161, processing 140, claims 100, households 95, exchange 85, land 85 ... |
| `founders.py` | 2029 | 22 | world_build 303, processing 258, prompt 185, fishing 175, farming 135, gear 135, structures 104, kernel 100, woods 95, knowledge 90 ... |
| `book.py` | 1418 | 4 | book 1370, table:items 25, acts 15, table:sightings 8 |
| `day.py` | 1189 | 14 | play 520, talk 180, acts 100, day 60, retire 59, roads 45, reactions 40, body 40, record 40, prompt 30 ... |
| `signs.py` | 1171 | 20 | senses 255, life 216, conflict 118, weather 102, goods 92, game 85, woods 45, body 43, fishing 41, land 40 ... |
| `features/farming/farm.py` | 1164 | 5 | farming 660, acts 190, structures 170, claims 110, retire 34 |
| `data.py` | 959 | 13 | goods 215, structures 150, table:yield_crafts 120, table:recipes 110, table:params 100, kernel 70, land 60, roads 45, knowledge 25, retire 24 ... |
| `features/wild/kinds.py` | 926 | 9 | game 475, pests 150, hunting 80, fishing 75, weather 55, herding 50, woods 30, kernel 6, structures 5 |
| `night.py` | 830 | 11 | body 300, retire 111, fire 90, goods 90, households 70, life 45, access 40, roads 30, land 22, day 20 ... |
| `perceive.py` | 782 | 8 | senses 395, memory 266, knowledge 51, retire 28, roads 16, land 12, body 8, structures 6 |
| `things.py` | 776 | 7 | senses 256, life 175, goods 115, fishing 100, memory 75, hunting 35, claims 20 |
| `features/wild/groups.py` | 713 | 5 | game 650, marks 25, structures 20, land 13, claims 5 |
| `here.py` | 668 | 20 | kernel 130, memory 75, households 70, claims 40, retire 30, goods 30, life 30, roads 30, access 25, body 25 ... |
| `features/building/acts.py` | 665 | 2 | structures 640, acts 25 |
| `features/roads/roads.py` | 640 | 8 | roads 430, senses 45, reactions 45, conflict 40, memory 35, acts 25, exchange 12, life 8 |
| `features/wild/signs.py` | 640 | 7 | game 330, pests 110, fishing 100, woods 35, herding 31, waters 20, senses 14 |
| `world.py` | 639 | 17 | retire 124, world_build 90, households 85, life 80, claims 70, land 50, goods 28, agreements 22, knowledge 18, exchange 14 ... |
| `prompt.py` | 629 | 18 | prompt 148, memory 107, households 47, goods 45, structures 35, roads 31, talk 31, land 30, retire 22, fire 20 ... |
| `features/life/life.py` | 620 | 7 | life 330, households 140, claims 65, play 40, memory 30, knowledge 8, body 7 |
| `features/processing/process.py` | 606 | 4 | processing 430, fire 130, book 30, structures 16 |
| `knowledge.py` | 597 | 3 | knowledge 300, acts 260, prompt 37 |
| `features/herding/herds.py` | 572 | 7 | herding 425, structures 40, memory 40, claims 25, life 20, roads 12, land 10 |
| `features/wild/bot.py` | 540 | 1 | play 540 |
| `features/building/buildings.py` | 523 | 4 | structures 440, memory 50, herding 18, households 15 |
| `livelihoods.py` | 521 | 6 | world_build 420, knowledge 30, structures 25, herding 25, farming 15, play 6 |
| `shapes.py` | 521 | 7 | acts 330, retire 85, table:verb_faces 40, knowledge 30, book 14, structures 12, fishing 10 |
| `features/gear/gear.py` | 520 | 1 | gear 520 |
| `features/wild/ecology.py` | 514 | 5 | game 400, land 40, woods 30, weather 25, retire 19 |
| `features/wild/river.py` | 497 | 4 | fishing 300, waters 120, senses 50, game 27 |
| `features/wild/hunting.py` | 488 | 5 | hunting 425, knowledge 30, game 15, marks 10, memory 8 |


## The day, as declared steps

**dawn**: the day begins: scratch reset, arrivals, the day's conditions, each person's dawn

`day.dawn`, `play.script_incidents`, `weather.day`, `life.grow`, `households.close_naming`, `roads.arrive_dawn`, `play.script_signs`, `herding.break_in`, `herding.follow`, `senses.dawn`

**decide**: each acting person is asked and their reply read

`prompt.morning`, `play.ask_morning`, `acts.read_replies`

**talk**: speech delivered, those woken answer, the morning meeting

`talk.deliver`, `play.ask_woken`, `talk.meeting`

**work**: the day's acts and what follows from them

`hunting.form_parties`, `acts.work`, `play.ask_lighten`, `hunting.settle_parties`, `knowledge.lessons`, `roads.walk_morning`

**evening**: the hearth: the day's noticing, late arrivals, the evening's ask and its free acts

`senses.evening`, `roads.arrive_evening`, `memory.close_day`, `prompt.evening`, `play.ask_evening`, `acts.evening_acts`

**close**: the day's work counted

`body.close_day`

**settle**: what two had to choose together, and what was seen

`households.settle`, `agreements.settle`

**nightfall**: night scratch reset, departures, the roads' night, the night's questions

`day.nightfall`, `roads.departures`, `roads.night`, `reactions.plan`, `play.ask_night`, `reactions.settle`

**night**: the night's rules

`weather.night`, `waters.night`, `conflict.fights`, `households.beds`, `body.bed_down`, `processing.demands`, `fire.burn`, `fire.loose`, `body.exposure`, `life.care`, `households.meal`, `body.settle_night`, `life.conceive`, `life.births`, `life.risk_night`, `processing.lots_night`, `structures.wear`, `goods.keep`, `processing.finish`, `land.regrow`, `woods.grow`, `farming.grow`, `herding.wander`, `herding.graze`, `farming.rest`, `woods.mast`, `herding.sickness_night`, `pests.pest_levels`, `pests.follow_harvest`, `game.food_web`, `game.disperse`, `game.disease`, `game.rare_regime`, `game.scavenge`, `game.bands_gather`, `pests.graze_crops`, `pests.raid_stores`, `pests.vermin_illness`, `pests.harm_fields`, `game.raids`, `pests.flocks_graze_rest`, `pests.food_at_doors`, `pests.store_beasts_turn`, `game.colonies`, `hunting.snares`, `fishing.shallows`, `fishing.simple_run`, `fishing.runs_cue`, `fishing.set_gear_night`, `fishing.runs_night`, `fishing.weir_strain`, `game.otters_rob`, `foraging.plant_year`, `foraging.grow`, `gear.rot`, `knowledge.fade`, `exchange.lapse`, `claims.lapse`

**night_end**: marks fade, the night's noticing, each person's day closed

`marks.fade`, `senses.night`, `senses.close_day`

**memory**: memories written at the end of a stretch

`memory.ask_rewrite`, `play.ask_memory`, `memory.childhood_night`


## The map's issues, answered

Resolved, by the ruling or file that answers them: R23 27, R20 25, R24 19, R18 19, R22 19, P9 13, R16 12, R4 11, R6 11, R12 11, R11 9, R14 9, R21 9, R2 8, R17 8, R15 8, R7 7, R9 7, R5 7, R8 6, tables/items.yaml 6, R1 6, P5 5, P8 5, R3 4, DESIGN.md 4, R19 4, R13 4, R10 4, types/run.yaml 4, mechanisms.yaml 4, P11 3, features/knowledge.yaml 3, types/person.yaml 3, features/talk.yaml 3, features/record.yaml 3, tables/params.yaml 3, tables/operations.yaml 3, types/parcel.yaml 2, features/woods.yaml 2.


### For Zach to decide

- `type:parcel#4`: answered by R3 if it is accepted: a field held in parts is several parcels, so the parcel is the unit of soil. That changes how worlds hold fields and is Zach's to decide; the alternative keeps soil varying inside a parcel by who holds it
- `type:road#1`: the target makes a road a grouping of stretches, not a made thing, because nothing builds, wears or mends one. Whether roads should be made and kept up is a mechanic for Zach; it would be a fixture along the stretches
- `feature:roads#5`: a bridge is a fixture with a soundness level, so it can be down and mended by structures' ordinary rules, and roads reads the level. But nothing wears a bridge today; whether one falls is a mechanic to decide (gap in features/roads.yaml)
- `table:wild_near_people#1`: the layers stay columns of the kind's row and name conditions; the target wants each condition to be a predicate registered by the feature whose fact it reads (frost run: weather; mast: woods; pressure, a wounded beast: game), evaluated by the registry for any feature's rows. No area owns that registry yet; whether the kernel should carry a general condition mechanism is the choice
- `type:institution#2`: whether a household's customs (who admits, whether members may let others in, how the dead's claims pass) should be changeable by an act. The target keeps today's rule (set at seeding or founding) and names it a gap in types/institution.yaml
- `feature:talk#3`: placed in society and argued in features/talk.yaml (open): it has rules between people and a public thing, and writes no mind, announcing said for memory. DESIGN.md section 6 leaves the choice to Zach
- `web:speech_and_news#1`: whether plain speech should be a sound (overheard next door, lost in a gale). It would change what 'tell' and 'say' promise a person; organisationally it would be talk announcing speech as an event with a sign row on the sound web


### Missing mechanics, named and not designed

- `feature:roads#6`: a stretch can hold stocks, so a good place would draw foraging's or land's stock through the form reduce; no such stock is seeded, so the food still comes from nothing
- `table:wild_kinds#2`: the resources table's animal rows go (a kind's stock is registered from its row). Wild and kept kinds stay two tables (game's, herding's) and nothing joins boar to pig or wolf to dog; a shared 'animal kind' would be a new mechanic
- `type:body#1`: Healing is a missing mechanic. It would be an operation of body (heal) run from its night step. Until Zach says a wound is meant to be for life, body.wounded has one writer (the form hurt) and none that clears it.
- `type:mind#3`: Interests following what is learnt later would be memory reacting to knowledge's event learned (declared). Not designed; whether it is wanted is Zach's to say.
- `type:agreement#2`: breach would be a nightly step of agreements over legs past their day; not designed (society's design is paused)
- `type:book#1`: the head taking up or turning down a proposal would be an operation of book on book_pages.proposals; not designed
- `feature:agreements#2`: enforcing a work leg's last day, and breach of any leg, would be a nightly step of agreements; not designed
- `feature:prompt#4`: the lines move with their features and each waits on a named gap in that feature's file: retting fouling water on the move web water_downstream (waters), timber seasoning (woods), bone hooks (gear). A lore row would carry `waits_on` naming the gap, checked at load, so the list of promised mechanics is in the features' own gaps and not in the prompt
- `table:noticing#3`: smell reads steps only, and sound is masked at the listener: both stay as they are, moved whole into the web. Wind direction, rain and cold on smell, and masking along the way are named in webs' gaps
- `web:sight#2`: sensing from one place to the next would be the sight web stepping along place.next_to; the links exist, the step does not
- `web:sound#1`: the step rule would read what each parcel on the way lets through; today only the source's cover counts
- `web:sound#2`: events have an order but no time inside the day, so masking is by the day (webs.scratch_day.noise)
- `web:smell#1`: a wind direction would be a fact of the place written by weather and an input of the smell rule
- `web:smell#2`: rows keep their own conditions for now; rain and cold as inputs of the smell rule are named in webs' gaps
- `web:night_calls#1`: house_fire is a registered kind with no source; a beast at the fold, a flood and a birth are not kinds. Each would be a row of tables/reaction_kinds given by its feature
- `web:weather#1`: a storm's path is weather's state on the region; wind direction as a fact of the place is the gap that fire and smoke would need
- `web:water_downstream#1`: the row water_downstream of tables/webs: water, silt and fouling passed along leads_to by waters' night step
- `web:sickness#1`: the row human_sickness of tables/webs; body's sick fact and the form sicken exist to receive it
- `web:sickness#2`: the row blight of tables/webs: a level today, a spread along parcel.next_to if built
- `web:fire#1`: the row fire_spread of tables/webs: exists among the buildings of one parcel; beyond that it would walk parcel.next_to (webs.near_pairs) and act through the forms damage and set_back
- `web:fire#2`: smoke is a fact of the parcel (fire writes it) that dims sight there; smoke seen from afar or smelt downwind needs sight between places and a wind direction
- `mechanism:scheduler#1`: the queue goes (the day is a derived list of steps). A one-off happening due on a later day has no kernel service; features keep a due day in their own state. Named in features/kernel.yaml gaps
- `mechanism:outcomes_as_distributions#1`: the mechanism is offered to every yield kind and recipe (the column dist); giving those owners' rules as distributions is work in each, not designed here


### Left open

- `table:signs_farm_herd#3`: a row's condition may read its own feature's state, bookkeeping and marks, which R18 allows (the row belongs to the feature whose state it reads). Whether a condition is data naming its fields or stays code is the signs row shape, which is the senses area's to settle.
- `type:container#5`: both measures leave the holder with the dead: they are remains' (area E's type, which keeps `eaten` as a share and a beast's flesh as goods). Whether a person's body should hold its flesh the same way as a beast's is life's to say; nothing in area D depends on it
- `feature:goods#1`: goods with identity is paused (DA-21); the target keeps amounts in holders and pieces only for gear
- `feature:processing#1`: paused with goods with identity (DA-21); stage items stay, tied to their source by processing's stage record on the item
- `feature:knowledge#4`: Knowledge needs only the sign of a craft seen done, with whether the person was watching (knowledge.see_done). Where the watch verb itself lives is the senses' and acts' areas' to say: senses performs no act (R18), so it is most likely a generic attention verb of acts. Not placed here.
- `table:rule_kinds#1`: a row now names its fields, its moment and its handler (tables/rule_kinds.yaml), so a kind is registered in one place, but its effect is still code: a kind cannot be added as data alone, by design
