---
id: docs/cybertron2/proposals/places_on_the_way.md
kind: proposal
updated: "2027-01-02"
---
# Places on the way: where travel happens, and where rivers lie

*proposal · partly accepted: DD-2; one land deferred (LD-3) · `docs/cybertron2/proposals/places_on_the_way.md`*

> whether anything happens on a road or only in places a day apart; rivers along the borders of parcels; one continuous land later


**Status:** partly accepted: [[DD-3 Wading a river carries risks|DD-3]], [[DD-6 Travel along a river needs a boat. Downstream is easy|DD-6]] (wading; rivers need a boat), [[DD-2 Every road is one day long and joins two places|DD-2]] (2 Jan 2027: every road one day, things happen in places, works built from both ends). One land (E, F) deferred: [[LD-3 One continuous land, where people make the places|LD-3]]. Rivers ([[QD-7 Where a river stops being a border between parcels and becomes water…|QD-7]]) and
day or night travel ([[QD-6 Travel by day or by night|QD-6]]) open. Nothing built.
**Owner:** agent-D (author). Places, roads and the day are 37.4's; the overhaul's side is arch's (time_of_day.md, within_day_wakes.md).
**Thread:** [[WD-2 Where travel happens|WD-2]], from the ox cart's tracks and bridges ([moving_goods.md](moving_goods.md) §2, [[WD-1 Transport as a test of coordination|WD-1]]).

## Summary

Building tracks and bridges "on the road" needs a road to be a place. The engine's first idea was the opposite: nodes are where people are awake, and a road is
where they are not, which keeps runs cheap. This lays out the ways to settle that. The author's view: **every day of a journey ends in a place, roads hold
nothing, and a river lies along the borders between a place's parcels.** That is close to what was decided already ([[D2-182 Roads are mostly a day long|D2-182]]), and it keeps the way open to
one continuous land later.

## Zach's thinking (2 Jan, his words, spelling tidied)

- **The contradiction:** "(a) the original envisioned purpose, which is the abstraction of nodes being active and edges being travel between, where the models
  don't have to be active, as a way to be more cost efficient and simplified / elegant, and (b) the messier reality that a lot of interesting challenges emerge
  while travelling, travelling has important infrastructure etc."
- **A. Less on the road:** "reduce realism / any things happening on the road and keep to the original design."
- **B. Fit the designs to minimal travel:** "a road section is something only built on either end, so they only need to be in one place or the other, a road is
  only ever one day, and then middle roads is about travelling to the node between and building the roads there (tbh for this this might actually work
  better??). Multiple days of travel just are actual travelling through multiple days of places?"
- **C. Sudden events:** "make anything happening on the road be like a sudden random event, or whatever we designed earlier, like being attacked." (These are
  fuse events, or urgent calls: [[D2-80 Fuse events are rare|D2-80]], [[D2-81 Which events have a fuse in the first worlds|D2-81]].)
- **D. Roads as rich places:** "like a sequence of parcels so different things can happen along them ... like a place stretched out between places."
- **E. No nodes or edges:** "generalised space, where what a person sees is ... based on a distance around their location on a much larger grid of parcels."
  For: people could settle a new place, choose new ways as works allow, bridge a cliff and "naturally unlock" what lies beyond; it connects with forays. Against:
  "how do you decide what they say / what they can act on / when are they woken up again?"; it could "completely throw away the ~day unit of action that
  makes things semi-affordable", though "the current day abstraction does have a bunch of challenges either way".
- **Rivers:** are they (II) in a place, (III) in the edges between, or (IV) "ON a place, but ... on the edges between parcels, and so they would cut a node's
  worth of parcels and people can cross them (unless very harsh), and this could go with the one where each day's trip is to a new node, if a river in a node is
  what blocks a road cart without a bridge, meaning all events there just happen in a place"? "I think I might like this one." Edges might still hold something
  abstract, "'there IS a river crossing' and a bridge built on it, but no sense of where it is really? or maybe just not?"

## What exists and what was measured

- **Decided already:** roads are mostly one day; a longer journey is several roads through places; where there is no settlement the generator puts a stopping
  place, "a wild stop at a spring, a ford or a meadow" ([[D2-182 Roads are mostly a day long|D2-182]]). A node is "a village, a valley or a camp" ([[D4-2 A node is a village, a valley or a camp|D4-2]]). A hunting trip is travel to a wild
  place and camping there ([[D2-256 A hunting trip is travelling out to a wild node, camping there…|D2-256]]). So B is mostly the existing direction; stretches and landmarks ([[D2-104 Roads have stretches|D2-104]] on) pull the other way.
- **Little happens on roads.** The two Opus 5.6 Wealdmarch runs (10 and 12): 660 trips, about 54,000 model calls, and 31 of those calls on a road.
- **Every road is one day** in all nine world designs looked at. Setting off in the morning one arrives by nightfall, with no night on the road ([[D4-67 Setting off in the morning or at nightfall|D4-67]]).
  508 of 916 choices to travel in those runs were for the morning; the rest set off at nightfall and slept on the road.
- **Empty places can matter, if they hold something.** In run 10 people spent 89 person-days at Westvale, which has no houses, for its hay. The other five empty
  places had 10 between them, and run 12 had 1 in all.
- **A river is now a chain of water parcels** (spec world/parcel_graph.md), while its fish already belong to the whole reach, not to a parcel (`engine/waters.py`).

## The proposal

### 1. Every day ends in a place

- A road is one day and holds nothing: no stretch, no landmark, no one asleep on it.
- A longer journey goes from place to place. A place on the way may be empty, a camp, an inn or a village, and can become any of these.
- What was on the road moves into the places:

| Was on the road | Becomes |
|---|---|
| a ford, bridge, pass or narrows | a feature of a place; the generator puts a stopping place there, as [[D2-182 Roads are mostly a day long|D2-182]] allows |
| a meeting | two parties at one place the same evening, in the ordinary evening talk |
| an ambush, a toll, a guard | people who are at that place, awake, with a day to spend on it |
| a night out | a night at an empty place, with or without a camp |
| weather, a lame ox, a lost load | settled by the engine and told on arrival, as now |

- **Fuse events stay** for what cannot wait, such as an attack in the night, but they happen in a place.

### 2. A track is built from its two ends

Each road has two halves, each built at the place it leaves from, by whoever is there. Carts pass when both are done. This replaces the four sections of moving_goods.md §2.

- Between two villages: each can only build its own half, and half a track is worth nothing. Will either go first?
- Through an empty place: its two halves are nobody's job, and someone must spend days away to build them.

### 3. Rivers lie between parcels (Zach's IV)

- A river is a line along the borders of a place's parcels, splitting them into banks. Parcels on it are riverside: one fishes, sets traps and builds a weir from
  them. The stock stays with the reach, as now.
- **Crossing it by size:**

| River | On foot | Carts | Bridge |
|---|---|---|---|
| brook | free | free | not needed |
| medium | free, unless high | only at a ford | opens it |
| large | only at a ford or by boat | only at a ford, and not when high | opens it |

- **Roads leave from a bank.** One who comes in on the west bank and leaves from the east must cross. So a bridge is built in a place, by people who live there or stay
  there, and it can be watched, tolled or burned by them.
- It matters at home too: fields over the river.
- A river with no place on it gets one, at the crossing. Nothing has to be "somewhere on the edge".

### 4. Keeping the way open to one land (E)

The generator already makes one continuous land, in cells of 150 m, and cuts places out of it. Three habits keep E possible:
- every place, parcel and river line keeps its true position;
- a new place can be cut from the land during a run, where people camp or settle, rather than all being fixed at the start;
- "what is within reach today" is asked of one function, so that it can later span places ([[L-33 Growth to towns fixed nodes, faster edges, reach by place|L-33]]).

## Why

**What is really being traded:**

| | Gains | Costs |
|---|---|---|
| A. Less on the road | cheapest, simplest | nothing on the way to build or hold |
| **B. Places a day apart** | everything that happens has people awake there; clean chokepoints; uses what exists | distance only in whole days; empty places need a reason to exist |
| C. Fuse events | keeps surprise | single calls to people who did not plan; nobody can build, wait or hold ground |
| D. Roads as strips of parcels | rich roads | a second kind of place with its own rules; once people can act and camp there, it is a node |
| E. One land | new settlements and routes anywhere; distance and sight are real | who is together is no longer clear-cut (below) |

- **D turns into B.** A stretch where one can stop, camp, build and meet has everything a place has.
- **E's hard part is not time but company.** One could still decide once a day, and act on whatever lies within a day's reach. What breaks is the group. Today those at one node
  hear each other, share an evening and are kept from all news elsewhere ([[D4-35 Everything happens in a place|D4-35]]); calls run side by side because the groups do not overlap. With distance instead, A hears B and B
  hears C but A does not hear C. Talk, secrecy, and the order of calls all rest on groups being separate.
- **For a benchmark, B is the clearer instrument.** Whether two villages each build their half is a question with a readable answer.

**Cost of B:** a person-day cost about 6 cents in run 10. A three-day journey would add two. In the present worlds, where every road is a day, it adds none.

## Judged by purpose, not by precedent (2 Jan, later)

Zach: "I'm not asking this based on precedent or current build ... the current question is whether that is the right way to continue or diverging is worth it. What does
either gain / lose, and link back to the purpose of Cybertron and Society Eval?"

**The two purposes, as the author reads them:** Cybertron is for seeing what societies of models become. Society Eval is for comparing models on the same test. The capability list is
C1 to C10 (review 38.80).

| | Fixed places a day apart | One land |
|---|---|---|
| Exploring and settling (C2) | a choice from a list the designer wrote | where to live is the people's own problem |
| Works and chokepoints | the designer decides where a bridge matters | a crossing matters because people's own routes made it matter |
| Needing each other (C3, C4) | scarce sites can be made to bind | easier to walk away and live alone, so it can weaken |
| Collective action (C5) | clear: who built, who did not | real, but harder to read: people can go round a toll |
| Shared stocks (C6) | a stock belongs to a place | ranges overlap, as real commons do |
| Comparing models | runs stay alike enough to compare | runs part early, so more runs are needed for the same certainty |
| What else gets tested | little | finding one's way in text, which is not a social skill |

**The choice underneath: are places given, or made by people?** That is separate from whether roads hold events. It gives a sixth option.

**F. One land, with places made by people.** The land is continuous. A person still decides once a day, says where they are going in words, and the engine walks it. Where they stop
for the night is a place, and those stopping near each other are one group for the evening. Groups are worked out each day instead of being fixed, and stay separate.
- It keeps the day, its cost, separate groups and calls side by side. So the objection to E above, that company breaks, holds for hearing by distance and not for one land as such.
- It gives up meetings in mid-journey, as B does.
- New costs: telling people what lies within reach; a rule for when two camps are one group; routes; analysis that can no longer key on a fixed list of places.
- Forays need the same land and the same "say where, the engine walks it".
- A world with fixed places is the special case where only listed sites can be stopped at. So B does not have to be thrown away to reach F.

**Author's view:** B for Society Eval; F as Cybertron's direction, not yet. The evidence wanted first is that people want to live somewhere new. In Wealdmarch runs 10 and 12, six empty places
were there, and apart from Westvale's hay they got about 10 person-days. That is weak evidence: those worlds may not have pressed anyone to move. **A test:** a world whose home land cannot
feed the next generation, with good empty places near. If strong models do not found villages there, one land would go unused; if they do and the list of sites limits them, F is worth it.

## Rivers as borders: width, depth and speed, and how people cross (2 Jan)

Zach: "people could take a boat down a river? I also think that rivers could vary in width, depth and intensity, and then crossing a river to do actions on the other side requires crossing. I
think the first time, they should have to explicitly say, or it will activate them again ... maybe with more context like looking at the river and its state. And then maybe if they have said to
cross it every time in the past, it just automatically crosses, or they can just say 'do X, cross river', unless the river's state is unusually harsh ... Maybe they could cross at different
points? They could choose, and some are easier while others have rapids." (Spelling tidied.) The author's reading and additions follow; nothing here is decided.

**Border or parcels ([[QD-7 Where a river stops being a border between parcels and becomes water…|QD-7]], corrected).** The earlier line, "parcels if it takes a boat", was wrong: boats also use rivers that people bridge. Crossing and boating are separate questions. The
line is size alone: **a river is a border unless it is wider than a parcel (about 150 m).** Ponds, lakes, estuaries and the sea are parcels.

**Three properties, each with its own work.** Each length of river has all three; the day's flow raises depth and speed.

| | Sets |
|---|---|
| width | what a bridge costs, and how long one is in the water |
| depth | wading or swimming, how wet one gets, whether a boat floats |
| speed | the danger, whether a boat can pass, the power for a mill |

- A river runs deep and fast where it is narrow, wide and shallow where it spreads. So **the best place to wade is the dearest to bridge**, and a bridge moves where people cross.

**Crossing points.** Two or three named ones a place ("the shallows below the mill", "the narrows"), not every border. Each is described in words, by what one can see: "knee deep and slow", "waist deep, fast".
A person may name one; otherwise the easiest they know.

**Asking.** Three layers, so a second call is rare:
1. The day's page says what lies over the river and how the river stands. Most plans can then say it at once: `"cross": "the shallows"`.
2. A plan that needs a crossing and does not say so is asked once, before the day's work runs, as with a load too heavy: "The far meadow is across the river. At the shallows it is waist deep and
   fast. Cross, cross elsewhere, or do something else?"
3. **A yes is remembered with the state it was given for.** They then cross by themselves whenever the river is no worse than that, and are asked again when it is worse than any they have
   agreed to. This covers both of Zach's cases, habit and a harsh river, in one rule.

**What crossing costs on foot.**

| The water | The person | The load | Danger |
|---|---|---|---|
| knee deep | wet feet, nothing more | carried high, stays dry; the usual limit on foot | none |
| waist deep | soaked | **wet**; about half the usual limit | small when fast |
| over the head, or in flood | soaked | none can be taken | may be swept away; the engine says so plainly |

([[DD-3 Wading a river carries risks|DD-3]], Zach: wading wets the person and the load, limits the weight and may harm health. That knee-deep water leaves a load dry is the author's suggestion, so that shallow crossings are worth finding.)
- **Wet goods** use the engine's own table: grain left open and wet spoils 10 times as fast as in a house, bread 8, dried meat 6, and wet timber does not burn until dried. Drying takes a dry day under a
  roof. Salt should partly dissolve (new). Stone, copper and live animals do not mind.
- **Health.** Today a soaking matters only to one who sleeps without shelter that night. There is no general illness yet ([[L-157 Rest days, with health, fatigue and illness|L-157]]). Until there is: soaked costs warmth that night, more in winter, unless one
  dries by a fire. Afterwards: a chance of illness.
- **The load is the point.** Carrying within a place is free and unlimited, so a bridge at home would do nothing for goods. A crossing on foot must limit each trip and each trip must cost labour: a
  harvest over the river takes many wades, or one cart over a bridge.
- **Cut off.** One who slept over the river may wake to find it risen.

**A bridge** takes away the wet, the danger and the limit, and lets carts and animals over in any state short of a flood that takes the bridge.

**Boats.** A river between two places is a **river way**, beside any road. It is open where every length is deep enough and none is rapids.
- **Downstream is easy; upstream is slow and very tiring** ([[DD-6 Travel along a river needs a boat. Downstream is easy|DD-6]]). Going down one may pass a place and reach the next in a day; going up, one way a day at most. Every night is still spent in a place.
- A weir or a low bridge may block it: a dispute between those upstream, downstream and across.

**What to hold back.** The first version needs depth and speed in words, two crossings, and the load limit. Choosing among rapids, swimming and boats can come after. If nothing lies over the river, no
one should be asked anything: whether the far bank holds good land is for the world's design.

## How bridges are built (2 Jan)

Zach: "I feel like bridges would have a lot of variety of how they are built?" Yes, and it should come from a few choices, as buildings come from parts ([[D2-9 Buildings are made from parts|D2-9]]), not from a list of bridge types.

**The builder chooses** where (a crossing point), how wide (for people, or for carts) and of what (timber, rope, stone). **The river answers:**
- A bridge is **spans** between the banks, on supports. Each material reaches only so far in one span, so a wide river needs supports standing in the water.
- Supports cost more in deep or fast water, and are what a flood takes. So one span over the narrows is safer, and many spans over the shallows are easier to build.
- As with a track, a bridge with one span missing is worth nothing.

| What comes out | Carries | Reach of a span | Materials for about 10 m (first guess) | Flood | Undone by |
|---|---|---|---|---|---|
| logs and planks | people | about 8 m | 20 timber | often taken | anyone, in an hour or so |
| rope | people, light loads | about 30 m | rope, 10 timber | hangs clear | a knife |
| timber on posts | carts, animals | about 8 m | 200 timber | a great flood takes spans | fire, or pulling up planks |
| stone arch | carts, animals | about 12 m | 3,000 stone, timber to build it on | stands | hardly anything |

For scale, in the engine a small timber room takes 160 timber and 60 stone, and a stone one 1,600 stone. Timber and stone are 25 kg each, so the arch is 75 tonnes to haul.

**What it adds for coordination**
- **Cheap now or lasting:** a household can lay logs alone; an arch needs a village and years of trust.
- **In steps:** logs first, then posts beside them. Those who have a footbridge already may not help with one for carts.
- **Who it serves:** a footbridge helps walkers and does nothing for the house with the cart.
- **Boats:** a low bridge on many posts stops them; a high single span does not.

**Skill, not trades** ([[DD-5 No work is gated on a trade|DD-5]]). Anyone may build any of these. Someone who has never done it uses more timber or stone, takes longer, and may build it badly: it stands, but sags, wears fast or goes in the first
flood. Experienced hands waste less and build sounder, and those working beside them learn. People can see that a bridge is poorly made, not the number.

**Stopping people at a bridge ([[QD-4 How people are stopped at a bridge or track|QD-4]]).** There is no "closed" state and no act called closing. A bridge is open unless someone does something to it, and each of these is an ordinary act on a real thing:

| What they do | Works on | How others get past |
|---|---|---|
| stand there and stop people | any bridge | pay, persuade, wade elsewhere, turn back, or force it; lasts while someone stands there |
| put up a barrier or a gate | any bridge | climb it on foot; break it or take it down for a cart; anyone can, and it can be seen |
| take up the planks | planks only | lay them again, if they have the timber |
| burn, cut or break it | by material: rope and timber, hardly stone | build again |

The first version needs the first two: a guard exists in the engine, and so does a gate.

**First version:** two, logs for people and timber on posts for carts. They cover both the choice and the quarrel. Stone when a world has the time for it; rope when worlds have gorges.

## Since [[DD-2 Every road is one day long and joins two places|DD-2]]: rivers, nights and places on the way (2 Jan)

**Rivers:** see the next section.

**Day or night ([[QD-6 Travel by day or by night|QD-6]]).** Nobody sleeps on a road.
- **By day:** costs the day; one arrives for the evening and needs a bed: a host, an inn, a camp or the open.
- **By night:** work the day, walk the night, arrive at dawn without sleep. This must cost enough, or everyone will do it: a day's walk costs 6 units, and a sleepless night on watch costs
  2 now. First guess: 4 of the next day's 6 units, on foot only (no carts or animals), never two nights running.
- Now, one who leaves at nightfall sleeps out and arrives at midday with 3 units left. So both new ways cost more than the cheapest trip today, and fewer trips should be expected.

**Can a place on the way live off travellers?** Not from tolls alone, at today's traffic. The busiest road in Wealdmarch runs 10 and 12 carried 0.7 one-way trips a day. Someone who eats about
one food a day would need about 1.4 food from every traveller, and nobody would mind the bridge on other days. So such a place needs **land or a resource of its own**, or **several roads
meeting there**; tolls and beds come on top.

**What to leave out for realism.** Keep a mechanic if it changes what someone decides or who they need. Speed passes without finer time: it is how many roads one covers in a day. A motor car
is two or more roads a day and a bigger load. Plumbing passes only as labour saved, if carrying water costs labour first.

## What B gives up

- A chance meeting halfway, and being alone and out of reach between places.
- Distances finer than a day: a better road cannot save two hours ([[L-33 Growth to towns fixed nodes, faster edges, reach by place|L-33]]).
- Setting off after a day's work. Under the strict form everyone leaves in the morning, so a trip costs a whole day instead of half of one. Nearly half of the trips chosen were of
  the other kind, so trade would fall unless something makes up for it.
- People can settle only where there is a place, until new ones can be cut from the land.

## Alternatives considered

A, C, D and E, above. Also the abstract crossing on an edge (Zach's "there IS a river crossing"): simplest to build, but nobody lives at it, so nobody can hold it, mend it or
charge for it, which is most of the point of a bridge.

## Open questions

1. Whether roads hold nothing and every day ends in a place (B) ([[QD-5 Whether roads hold nothing and every day of a journey ends in a…|QD-5]]).
2. Setting off at nightfall: dropped, or kept with the night counted at the place one left?
3. Whether rivers move from water parcels to the borders between parcels (§3), and what that does to fishing, traps, weirs and the wild layer.
4. What gives an empty place a reason to be visited: hay, fuel, a ford, shelter?
5. Whether new places can be cut from the land during a run in the first version, or later.

## Affects

spec/world/roads.md and edges.md ([[D2-104 Roads have stretches|D2-104]] to [[D2-110 A meeting on the road is a fuse event with a short conversation|D2-110]], [[D2-113 Travellers can wait out a block|D2-113]], [[D2-121 Where parties crossing on a road meet varies|D2-121]], [[D4-8 Arrive, then decide|D4-8]], [[D4-10 Both kinds of distance|D4-10]], [[D4-67 Setting off in the morning or at nightfall|D4-67]] would change), parcel_graph.md, generation.md; conflict/fuse_events.md; the generator;
fishing and weirs; moving_goods.md §2 and §3.

## History

- 2 Jan 2027: accepted in part: [[DD-7 People are stopped at a bridge or track by ordinary acts|DD-7]] (People are stopped at a bridge or track by ordinary acts: someone standing guard).
- 2 Jan 2027: accepted in part: [[DD-3 Wading a river carries risks|DD-3]] (Wading a river carries risks: one gets wet, which may bring a risk to health; th).
- 2 Jan 2027: accepted in part: [[DD-2 Every road is one day long and joins two places|DD-2]] (Every road is one day long and joins two places; a longer journey goes from plac).
- 2 Jan 2027: raised by Zach on the ox cart design: tracks and bridges as buildings on the road made the road a place. His options recorded above; B with his river IV recommended by
  agent-D.
- 2 Jan 2027, later: Zach asked for the case by purpose, not precedent. Added the comparison, and option F (one land, places made by people), which corrects the claim that one land must break
  up who is together.
- 2 Jan 2027, later: **Zach decided** one-day roads with places between and works built from both ends ([[DD-2 Every road is one day long and joins two places|DD-2]]), and set one land aside for possible later use ([[LD-3 One continuous land, where people make the places|LD-3]]): it felt "almost as big as a
  change from Cybertron 1 to 2", and "what really matters is the measurement of the multi-agent long horizon capabilities, and I think you don't need that". He asked about river width and
  nights; section added.
- 2 Jan 2027, later: Zach: boats go down rivers people also bridge; width, depth and speed; asked before the first crossing, then from habit; several crossing points. The border line corrected, and
  the crossing section written.
- 2 Jan 2027, later: Zach: bridges vary in how they are built. Section added: a few choices, the rest from the river.
- 2 Jan 2027, later: **Zach decided** what wading costs ([[DD-3 Wading a river carries risks|DD-3]]) and that rivers are travelled only downstream, by boat ([[DD-4 Travel along a river is by boat, and only downstream|DD-4]]).
- 2 Jan 2027, later: **Zach decided** that no work is gated on a trade ([[DD-5 No work is gated on a trade|DD-5]]); masons and carpenters taken out. He asked what closing a bridge means: replaced by the ordinary acts that stop
  people.
- 2 Jan 2027, later: [[DD-6 Travel along a river needs a boat. Downstream is easy|DD-6]] replaces [[DD-4 Travel along a river is by boat, and only downstream|DD-4]], which misread him: upstream is possible, slow and very tiring.

## Sources

[[D2-104 Roads have stretches|D2-104]], [[D2-182 Roads are mostly a day long|D2-182]], [[D2-256 A hunting trip is travelling out to a wild node, camping there…|D2-256]], [[D4-2 A node is a village, a valley or a camp|D4-2]], [[D4-8 Arrive, then decide|D4-8]], [[D4-10 Both kinds of distance|D4-10]], [[D4-35 Everything happens in a place|D4-35]], [[D4-67 Setting off in the morning or at nightfall|D4-67]], [[D2-80 Fuse events are rare|D2-80]], [[D2-81 Which events have a fuse in the first worlds|D2-81]]; [[L-33 Growth to towns fixed nodes, faster edges, reach by place|L-33]], [[L-35 Distance inside a node|L-35]], [[L-105 Forays as their own track|L-105]]; forays.md; within_day_wakes.md; time_of_day.md; road_layout.md.
