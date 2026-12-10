# The target organisation: where everything should be after the restructure

Status: design only, discussion. Nothing here is decided. It answers Zach's ask of 10 Dec: "Not where would things be
directly mapped to, but where should they be after a restructure to an ideal organisation."

The map beside this folder (`../MAP.md`) says where each thing in the engine is today, sorted into the proposed frame. This
folder says where each thing should end up, and why. It has four parts:

- this file: the principles (P), the target types and features, and the rulings (R) that settle the cross-cutting problems;
- `types/`, `features/`, `tables/`: the target in the same checked format as the map, without `today:` pointers;
- `moves/`: for every field, module, table, verb and day-record key in the engine today, where it goes and how;
- `issues.yaml`: every open question the map raised, with the ruling that answers it, or why it is left open.

`check_target.py` checks all of it: the layering and floor rules below hold with no exception, every move lands on something
that exists in the target, and nothing in the engine or in the list of issues is left without an answer.

Limits. This organises the rules the engine has. It does not design new mechanics. Where the map found a missing mechanic
(a wound that never heals, an agreement that cannot fail, fire that does not spread) the target says where it would live and
marks it `gap`, no more. Design work on goods with identity, on society and on reacting within the day is paused (DA-21); the
target moves society's existing rules to one home each and adds none.

## 1. Principles

**P1. Five layers, one direction.** kernel, floor, world, society, mind. A layer may use the layers before it and never one
after it. So a world rule never asks society anything and never writes a mind; society may read and change the world through
the world's operations; the mind reads both. The floor is the part of the engine every feature stands on; it requires no
feature at all.

**P2. Callers are not floor.** The parts that run features (the order of the day, the dispatch of acts, the gathering of
signs, the assembling of the prompt, seeding a world, running one) may name any feature, but only as rows in an ordered list
that features registered. No feature imports a caller. Today the same core files are both stood on and callers; that, and
nothing else, is the import cycle.

**P3. Four field levels, divided by who may write** (unchanged from the map): structure (kernel), fact (anyone reads; several
features change it, each through a named operation), state (anyone reads; one author), bookkeeping (author only).

**P4. Allocation is society's; the effect is the world's.** Who eats from which store, who sleeps in which bed, where goods
that do not fit go, whose crop is reaped: these are allocations. A world rule is told the allocation (as an argument, as a
link on the thing, or by asking the floor's access question) and applies the effect. With no society loaded, the floor's
default allocation is "whatever is at hand at this place".

**P5. Knowing is the mind's.** A world or society feature never writes a mind. It leaves a sign, a mark or an event; the
mind's features decide what a person comes to know from it.

**P6. A thing with a life of its own is a thing.** If it is made, wears, is mended, moves or ends on its own, it is a thing
with an id and a kind, not a field of the thing it stands on. (A fence, a weir, a fire, a standing crop's plot, a meeting.)

**P7. What happened is a mark.** A dated happening at a place that others may notice later is one type, the mark, which
fades. No more "last time this happened" stamp fields kept only so that a sign can show them.

**P8. A day's scratch is its feature's own.** Each feature declares its working record for the day and for the night; the
kernel makes them blank at dawn. There is no shared day record and no shared night record.

**P9. Content lives with its feature.** Rows, verbs and their faces, signs, parameters, lore lines, prompt lines, seed steps:
each is contributed by the feature it is about and assembled by one registry, in a declared order, checked at load. A feature
adds columns to another's row type by attaching a typed record to the row (as it attaches a record to a thing).

**P10. Order is declared.** Every step of the day, the night and the seeding says what it must follow. The order is derived,
printed and pinned by a test; nothing fails silently if a step is moved.

**P11. One way to write.** Every change goes through a named operation applied by the kernel. There is no "set any field".
Making a thing, ending it, moving it, changing its kind, splitting and joining are the kernel's, asked for by a feature.

**P12. Effects on others go through forms.** A feature that harms, feeds on or damages something it does not own calls the
form of the target's family (reduce a stock, damage a made thing, hurt a body). The target's owner answers in its own way.
The caller never learns who the owner is.

**P13. One rule per question.** Where two generations of a mechanism are both live, the target keeps one (DR-1).

## 2. Layers and roles

| Role | May require | Members |
|---|---|---|
| kernel | nothing | kernel |
| floor | kernel, floor | land, goods, access, webs, marks |
| feature, world | kernel, floor, world features | weather, waters, woods, farming, herding, structures, fire, game, fishing, foraging, pests, gear, processing, body, life, roads |
| feature, society | the above, society features | claims, households, exchange, agreements, conflict, book, talk |
| feature, mind | the above, mind features | memory, knowledge |
| caller | anything, by registered rows only | day, acts, senses, reactions, prompt |
| harness | anything | world_build, play, record |

Checked: a `requires` or `reads` that points against this table is an error in the target, not a warning.

## 3. Target types

World.

| Type | Families | What changed from today |
|---|---|---|
| region | grouping | new: groups places; holds the day's weather type, storms, the year's anomaly. One region today (R6) |
| place | place, grouping | gains kinds (settlement, camp, tract) and the facts weather writes each day; wild areas become places of kind tract (R7) |
| parcel | place | loses the stocks dict, the fence, the marks and the meeting; gains soil facts; a field held in parts is several parcels (R3) |
| stock | stock | new: one amount of one kind at a parcel, place or water body, registered by its owner (R2) |
| stretch | place | a road's day of travel becomes the place; has a cover like a parcel (R8) |
| road | grouping | groups its stretches |
| water_body | grouping | holds its fish once; gains water itself as facts: level, flow, ice (R9) |
| building | made_thing, place | one soundness scale; no stamps; its store and its fires are things in it |
| fixture | made_thing | new: a built thing that is not entered: fence, gate, weir, field works, bridge, ford, cairn, grave, set gear, a written line's board (R4) |
| fire | (none; a process at a place) | new: a burning thing in a hearth, in a smoke room, in the open or loose in a building (R5) |
| holder | holder | was container; only what holds goods: hands, store, heap, cache, pack, vessel. Lots, remains and set gear stop being told apart by optional fields (R10) |
| remains | body, holder | new: the dead, a person's or a beast's; life's (R10) |
| herd | grouping, body | kinds of beast are rows; no stored head count; where it is housed and fed are links (R13) |
| body | body | gains cold and sickness as facts; wounds heal (gap) |
| mark | mark | was trace, plus the parcel's day marks, the building's six stamps, the wild's traces and written lines (R11) |

Society: person, institution, claim, offer, agreement, book, meeting (new, talk's).
Mind: mind (one store, all keys registered), knowledge.
Run: run (counters, events, the cast of who plays whom, the action record).

## 4. Target features

Changes from the 33 in the map:

- `access`, `marks` join the floor (R1, R11). `webs` stays on it.
- `perception` is renamed `senses` and keeps only the gatherer, the noticing rule and attention (R18).
- `reactions` is new, a caller: the night's "something is happening, those who detect it may answer" (was the fuse) (R19).
- `building` becomes `structures`: every built thing, buildings and fixtures alike (R4).
- `fire` is new (R5).
- `wild` splits into `game`, `fishing`, `foraging`, `pests` (R14). Its land becomes places (R7).
- `livelihoods` dissolves into content each feature contributes to `world_build` (R22).
- `stores` and `things` stay dissolved. `talk` stays.

## 5. Rulings

Each ruling names the problem in the map, the answer, and the principle it follows. An area's files must follow these; where
an area's detail shows a ruling is wrong, the area's report says so and the ruling is revisited, never quietly departed from.

### The floor

**R1. Access: the one way the world learns an allocation.** Floor feature `access` declares three questions and answers
each with a default when no society is loaded:
`may(person, thing, right)` (default yes); `means(person, purpose)`, the holders a person draws on for a purpose such as
eating, a craft's materials, fodder (default: their hands and any holder at the place they could reach);
`shelter(person)`, where they sleep (default: any building at the place with room).
Society features register answerers (claims: may; households and book: means and shelter). `may` is answered only by claims
and only on possession (entering, drawing on a store): no rule of a household or an institution makes the engine refuse
an act (DA-5, D4-23). Every "physics asks society" in
the map (about 30) becomes one of: a call to access; an argument handed in by a society step (R15); a link society set on
the thing (R13); or a society feature reacting to an event (R16). P4.

**R2. Stocks are things.** `parcels.res` goes. Each amount is a `stock` with a kind, at a parcel, place or water body.
`amount` is a fact (writers: the owner's growth, and the forms reduce and set_back). Capacity and rate are the owner's state.
Everything else in a stock's record today is the owner's bookkeeping. Kinds are registered by their owners: trees, young
growth, dead wood, mast (woods); grass (land); wild plants (foraging); game by kind (game); fish (waters); clay, stone,
turf, reeds and the like (land). The land owns the one regrowth rule; an owner that grows its own stock (woods) says so and
the land skips it. P6, P12.

**R3. Soil is the parcel's; a strip is a parcel.** Fertility, broken ground, wetness, snow lying and frozen are facts of the
parcel with named writers (farming's tillage and cropping, herding's dung, weather's night). A field held in parts is
several parcels of cover field, split and joined by the kernel (size conserved, soil carried by area). Claims point at
parcels. Farming's per-holder copies of crop and soil, its list of who holds a field whole, and soil that splits when a claim
changes all go. This would replace four decisions (D2-163 plot shares within a parcel, D2-172 one crop for each holding on one field,
D4-23 plots never split, D2-323) and needs Zach's decision; the alternative (soil varies
inside a parcel by a patch record) keeps physics keyed by a social fact. P3, P4, P6.

**R4. Structures: one owner for every built thing.** `structures` owns building, wearing, mending and breaking of every
made thing on the land: buildings and fixtures. "A thing one can build" is one row type (today: blueprints, rooms,
monuments, fences, weir parts, field works). The feature that uses a structure attaches its own record to it: land says what
a fence stops; fishing holds a weir's gap and catch; farming says what drains do; herding what stalls hold. The fence stops
being a field of the parcel written from five places. A weir is an ordinary structure. One soundness
scale (the level); a structure built in sections (a weir, D2-210; a fence along a border, D2-322) keeps a level for
each section on that scale. P6, P9, P13.

**R5. Fire is a thing and a feature.** A `fire` is at a hearth, in a smoke room, in the open, or loose in a building. It has
fuel, heat and whether it is lit. `fire` owns lighting, feeding, burning down and going out, and the heat of fuels. It
writes two facts others read: warmth (on the building or the spot) and smoke (on the parcel). A house fire is a loose fire;
what it does to the building and its store goes through the forms damage and reduce. One building, one hearth fire record;
the smokehouse's second fire record goes. Spread beyond the building is the spread web, a gap. The `fire` verb (a fire in
the open for one sleeping out) is this feature's. P6, P12.

**R6. Weather writes facts; nothing asks weather.** The day's conditions (temperature, rain, wind strength, fog, daylight)
and the ground's (wet, snow lying, frozen, days since heavy rain) are facts on the place, declared by the floor with mild
defaults, written by `weather` once a day and once a night, and stored. Region-wide state is on the region. Elevation and
position are facts of the place. The wild's own weather memory (soil wetness, frozen nights, degree days, seasonal means)
goes: those are weather's facts. Visibility is not weather's: it is the sight web's step rule (R17). The scheduler is the
one way of making weather; spells go. So day, land, senses and webs no longer require weather. P1, P3, P13.

**R7. One land.** A wild area becomes a place of kind `tract`, with coarse parcels; the wild's area graph becomes kernel
links between places (next_to, and leads_to for downhill). Animal populations are stocks on places. A village's own land is
its own place, so game on home land is counted once and reads the land as it is now (a cleared wood is no longer habitat).
The untyped wild blob and `set_wild` go. Needs Zach's decision, because it fixes how the engine holds the generated world.
P6, P11.

**R8. A stretch is a place.** People, things, marks and herds are at a stretch. A stretch has a cover (the terrains table
folds into covers). Landmarks with a state (a ford, a bridge) are fixtures at a stretch. `roads` owns all of travel: the
verb, setting off, arriving, the night on the road. Today only the last is in its folder.

**R9. Waters holds water.** Level, flow, ice, water type and spate are facts of the water body, written by `waters` from the
weather's facts over its catchment; a ford being high reads them. Fish is a stock on the water body, held once. Carrying
water, silt and fouling downstream is the move web, a gap.

**R10. Holders hold; other things are other things.** `holder` keeps kind, goods and what it is in or at. A lot is
processing's record on a holder. The dead are `remains` (life's): the body's thing changes kind at death, by the kernel. Set
gear is a fixture with a holder for its catch. `by` and `of` stop being overloaded: who put something somewhere is a mark or
a claim (R12); what killed a beast is a field of the remains.

**R11. Marks.** Floor feature `marks` owns the one type: kind, where, day, how plain, how fast it fades, and a small typed
payload its kind declares. Fading is a nightly step, not a side effect of adding. Kinds are registered by features: tracks,
ruts and ashes (roads); a hunt, a kill, animal traces, a raided store (game, pests); a fight, a break-in, a theft (conflict);
a break or a collapse (structures); a burn (fire); goods gone off (goods); grazed ground, a slaughter (herding); a written
line (structures). Signs read marks. P7.

### Ownership

**R12. All ownership is a claim.** A heap's `by`, set gear's household and crew, a carcass's holders, a lot's `by` and
household, a weir's crew: each becomes a claim made by `claims` when it hears the event (R16), with its own grounds (left,
set, killed, hung, built, cleared, found). Whether a taking is theft is `conflict` asking `claims`. Rights are kept as an
index, not recomputed by scanning. A claim to `anyone` is a kind of claim (open grant).

**R13. Standing arrangements are links.** Where a world rule needs to know which store feeds a herd, which stalls house it,
or which store takes what does not fit, society sets a link on the thing (fed_from, housed_at, overflows_to) through the
world feature's own operation, and the world rule follows the link. It never asks who holds what. A herd's home pasture, its
leader and the herd it split from are links too.

**R14. The wild is four features.** `game`: wild animals as stocks on places, their year, dispersal, what they do near
people, hunting and hunting parties, trapping on land. `fishing`: runs of fish, the shallows, fishing crafts, gear set in
water, the use of weirs and mill gaps. `foraging`: wild plants and gathering them. `pests`: vermin in stores, pests and
flocks on crops, rats and illness, the cat. Herd sickness is herding's, with game contributing the wild hosts. Hens are
herding's (a second kind of kept beast). Mast is woods'. Familiarity with animals is knowledge's. Every effect on crops,
stores, herds and stocks goes through forms. The river bot is a livelihood script in the harness.

**R15. Society's steps hand allocations to the world.** The meal: `households` (with the book's order and shares) decides who
eats what from where, then calls `body.eat`. Beds: `households` allots, `body` takes the night's exposure from where it
slept. Overflow and keep rules: `book` sets overflows_to links and calls `goods.move`. Children's work: `households` turns
the head's order into acts. A craft's materials: `acts` asks access.means. P4.

**R16. Society reacts; the world does not reach up.** The kernel announces thing-life events (made, changed kind, moved,
ended) and features announce named events (built, cleared, found, set, left, killed, born, died, goods moved with its
cause). `claims` makes claims on built, cleared, found, set, left, killed. `households` does succession and `claims`
inheritance on died. `agreements` sees goods moved and counts a debt paid. `memory` and `knowledge` write minds on born.
`play` reseats models. Birth and death are life's operations and touch only the body. P1, P5.

### Senses, acts, prompt, the day

**R17. The senses are webs.** `webs` (floor) holds sight, sound and smell as copy webs with one step rule each, taking the
floor's facts (cover, crop height as a fact of the parcel, smoke, the day's conditions, dark). Touch is at the spot. The road
uses the same rule with stretches as steps. The noticing rule is `senses`' and is the only one. Water downstream is the one
move web; fire, blight and sickness are spread webs (gaps beyond what exists).

**R18. Senses gathers; features show.** Every sign row belongs to the feature whose state it reads and is registered with
its bundle and context. One row shape. `senses` keeps the gatherer, the roll, attention and what reaches a person; it
imports no feature and performs no act (shutting a gate on sight goes; if wanted it is a household rule in the book).
Sighting rules match a sign's id, not its words. The place view's 150 pass-through methods go: a handler gets the kernel's
scope (what is at this place) and asks features' queries.

**R19. Reactions.** Caller `reactions` owns the registry of kinds of night happening, who may detect each (by the sound and
sight webs), one call a person a night, and putting the question to them. Kinds are registered by features: the raid
(conflict), a meeting, a find and a crossing on the road (roads), a herd loose (herding), a house fire (fire).

**R20. Acts.** One verb row, contributed by its feature, with arguments, manual line, handler and cost together; a handler
reports its own cost, so the second cost pass goes. Generic verbs (gather, work, make, set, tend, take, give, guard, name)
are owned by `acts` and take faces registered by features against a target's type and kind. A craft's yield rule is always a
registered yield kind. "Can this craft be done here now" is assembled by `acts` from the craft's row and its owner's answer;
it leaves knowledge. Old verb words and the second reply format go. `take` stops deciding robbery (R12). The crafts table
becomes four row types: yield craft, recipe, act option, taking method. P9, P13.

**R21. The day runs on the schedule (DA-16).** The kernel holds a general schedule: typed events at a day and a time
within it, run in order as they fall due, behind a border narrow enough that it can be swapped. Today's periods are a special
case placed on it: each phase is a recurring event at a time of day (`day.yaml` gives the times), and a registered step names
the phase it runs in and what it follows, so inside one phase the order is still derived. The schedule is general in three
ways the phases are not: a step may name a time instead of a phase; a feature may place a one-off event at a later day and
time, announced as its typed event when due (a thing due in three days needs no night step polling for it); and an act can
be placed at a time within the day, so only the people due are asked. One-off events are the run's state and are journalled,
so a resume keeps them (LA-4). `day` is the caller that drains the schedule and resets each feature's scratch; it places
nothing of a feature's. The meal, beds, fires, spoiling, regrowth, talk, model calls and bots leave it for their owners. The
night's 22 parts and the wild's fifteen steps are each a registered step with `after`. P8, P10.

**R22. The prompt assembles; features speak. Livelihoods are content.** Frame lines, the morning's sections, reply-format
lines and founders' lore are rows contributed by the feature they describe; a world without the feature has no line. The
prompt keeps context, cap and drop order. Founders' lore is seeded knowledge: `knowledge` owns the lore registry,
`world_build` seeds it. A livelihood is a seed-time row in `world_build` naming parts that features contribute (crafts by
band, holdings by a feature's query, lines by id), checked at load. Which model plays whom is the run's cast, owned by
`play`; it leaves person and institution.

### Kernel

**R23. The kernel names no feature.** It keeps: state and apply; ids and tags (one service); making, ending, moving,
changing kind, splitting, joining; links; the scope check (every type says where it is); draws; the calendar; the journal;
the registry and the load checks (requires and provides, rows' references, parameters). Rights, households, homes and work
units leave the state class. `set`, `set_thing`, `set_wild` go. The schema is generated from the type declarations. Each
feature declares its parameters with unit and clock; an override of an unknown parameter fails at load. A feature is one
unit: loaded or not. Packs as a second idea go. An event is typed data; its words are a sign row's. Seeding goes through
apply.

**R24. One rule where two are live.** Kept: the weather scheduler; a life per piece for gear; a building's level; the newer
learning rule; one keeping rule for goods (a rate by item and by where it lies, contributed as conditions); the newer store
spaces; one reply format; one fire per hearth. Dropped: spells, the per-kind wear count, condition, wins and fails, spoil
and keep_days and the decay classes as separate rules, the older store weights, REPLY_LINES, old verb words, the bare road
switch, the YOUR GOAL line, the packs' older-world guarantee. Dead fields are retired: people.aim, people.order (if unread),
a building's keeper, agreement witnesses, a claim's since, the day record's heard, the top-level life log, fallow_since.

## 6. What the target does not settle

- The target has been read against the decisions log: `DECISIONS_CHECK.md`. Eight rulings or principles would replace
  a standing decision (R3, R7, R4's camps, R6, R2, R24, and P2, P9 and P14 against DA-24 and DA-25); three decided things
  are missing (DA-7, DA-14's needs registry, DA-22's person record). None is to be built on until Zach decides.

- R3 and R7 change how the engine holds land and need Zach's decision before anything is built on them.
- Whether talk is society's or the mind's.
- Gaps named but not designed: healing, sickness of people, breach of an agreement, a head answering a proposed rule, fire
  spreading, water carried downstream, wind direction, senses between places.
- Goods with identity (paused, DA-21): processing's stage items and the two wear models are noted, and R24 picks the newer
  wear model only because both are already built.

## 7. Revisions after round one

The eight area designs tested the spine. These changes follow from what they found; each replaces the wording above where
they differ.

**P14 (new). A lower layer declares a slot; a higher layer fills it.** Wherever a lower layer needs something only a higher
one knows, the lower one owns a registry and asks it, and never names who answers. Round one needed this seven times, so it
is a principle and not a special case: access answerers (society fills the floor's questions); form answerers, by the kind
of the target (so set gear and a fence answer damage differently); goods' placers (structures and processing say which
portion of a holder lies under which keeping conditions); senses' scopes and receivers (memory and knowledge say what a
person knows and take what senses delivers); acts' fillers (book and households supply acts for spare time and children);
rounds of asking (talk registers the evening and the meeting with the caller that makes model calls); reaction choices (one
feature adds a choice to another's kind).

**P10, extended: `before`.** A step says what it follows. A step of a later layer may also say `before` a step of an earlier
layer (households.meal before body.settle_night), because the earlier layer may not name it. `after` never points at a
later layer; the checker makes that an error. A step's name in its feature's file and in `day.yaml` must be the same.

**P8, corrected.** Day scratch is blanked at dawn; night scratch at nightfall, because the morning reads last night's.

**R1.** `shelter` also takes where the person wished to sleep and the bed share they take. Fodder is not a purpose of
`means`: it is the link fed_from (R13). The world asks `may` in four words (enter, take, use, manage); claims maps them to
rights. Each question folds: it starts from the default and each registered answerer narrows it, in declared order.

**R2.** A stock's capacity is a fact, not the owner's state: the floor needs fullness. The land's own regrowth rule is the
logistic one only; any other way of growing is its owner's step.

**R3, R6.** Snow lying and frozen ground are facts of the place only. The parcel keeps soil wetness.

**R5.** A building with smoke racks has two fires (hearth and smoke), one record type and one fuel rule.

**R10, R4.** The dead keep no grave fields: a grave and a cairn are fixtures. A landmark that nobody built (a pass, a spring)
is still a fixture, with no cost and no wear; "fixture" means a fixed thing at a spot, made or not.

**R14.** Five features, not four: `hunting` is split from `game` (the animals' own life, about 2,500 lines, against people
hunting and trapping them, about 1,200). Game is the one author of every wild animal stock and runs the one food web; the
flock's raid on crops is game's; willow is woods'; colonies are game's.

**R15.** Overflow: households sets the link overflows_to; structures spills along it when goods arrive. The book's keep rules
act on arrival by reacting to goods moved. Spare time and children's work are acts' fillers, not society calling acts.

**R17.** `webs` has no step of its own. It answers the senses as queries and offers the walk along links; the owner of each
move or spread web runs its own step.

**R18.** A theft, a fight or a raid is noticed when it happens, through marks and sign rows, not rolled for at night.

**R21, R23.** (R21 corrected on 10 Dec: round one dropped the scheduler and its minutes, against Zach's decision DA-16. The
schedule is kept as the kernel's and the phases are placed on it; see R21.) The action record goes: an act is the
typed event `acted`, and features that need a tally listen. Number words and the two faults stay in the kernel.

**Left open by round one, for Zach.** Whether a stretch should be a place of kind stretch with one coarse parcel, as R7 does
for tracts (area A recommends it; it removes a "parcel or stretch" case from every reader). Whether a fitting is a thing.
Whether hens are goods or a herd.

## 8. The order to restructure in

The target is reached in six stages. The first three change no behaviour and can keep the byte-identity guard the
restructure already uses for pure moves (DR-1 allows it for structural refactors). The last three change what the engine
holds or does; each needs its own decision and new golden snapshots, and none should be pinned to old output.

**Stage 0. Decide and guard.** Zach decides R3 (a strip is a parcel), R7 (one land) and the stretch question, because they
fix the shape of the land everything else stands on. The layer table becomes an import test in the code (a world module
imports no society or mind module; a floor module imports no feature; no feature imports a caller), started as a ratchet
at today's count and only allowed to fall.

**Stage 1. The kernel's mechanisms, with the old paths deleted as each lands.** Named operations with a scope on every row
(the primitives table, `set`, `set_thing` and `set_wild` go); events and listeners (the 33 hook points go); forms with
answerers by kind; declared steps with `after` and `before`, the derived order pinned to equal today's; each feature's own
day and night scratch (the shared day record goes); parameters declared by feature; content tables assembled from
features' rows. Nothing moves between files yet except what these mechanisms own.

**Stage 2. The floor.** `access` (rights, homes and households leave the state class; default answerers; society's
answerers registered from where the code is today). `marks` (road traces, the parcel's day marks, the building's stamps and
the wild's traces become one type). `goods`' one keeping pass. `land`'s stocks (the stocks dict becomes stock things: a
schema change, same numbers). After this stage the floor requires no feature and the test says so.

**Stage 3. Empty the shared files by owner.** `verbs.py`, `night.py`, `day.py`, `world.py`, `state.py`, `here.py`,
`founders.py`, `signs.py`, `things.py`, `data.py`, `layout.py`: each part goes to the feature `moves/` names. These are pure
moves once stages 1 and 2 exist, they do not depend on each other, and they are the bulk of the work, so this is the stage
to run in parallel, one feature a lane. Society's seven features get folders here. The wild splits into five, building
into structures, and senses out of perception here too.

**Stage 4. Turn the world's questions round.** The thirty places where a world rule asks society become access calls,
handed-in allocations, links and reactions (the table is in area F's report and `features/claims.yaml`). Birth and death
shrink to the body; the others react. World features stop writing minds. Behaviour is meant to stay the same, but order of
effects can shift, so each is verified by invariants and a read of the output, not by byte-identity.

**Stage 5. One rule where two are live (R24).** Each is a small behaviour change with its own snapshot: spells, the old
wear count, condition, the old learning counters, the three keeping rules, the old store weights, old verb words.

**Stage 6. The redesigns of what the world holds.** Each a decision of its own: weather as stored facts (R6); fire as a
thing (R5); structures owning fences, weirs and landmarks (R4); ownership as claims (R12); travel by stretch (R8); strips as
parcels (R3); one land, with the animals recalibrated (R7). R7 is last because it is the largest and forces recalibration.

What this buys, measured on the target: no feature receives more than about 3,300 lines (structures); today the wild alone
is about 10,100 and five shared files hold about 9,600 lines that belong to twenty other features. The floor requires no
feature. No world feature requires society or the mind.
