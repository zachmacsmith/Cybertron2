---
id: docs/cybertron2/proposals/moving_goods.md
kind: proposal
updated: "2027-01-02"
---
# Moving goods: what people are told, packing a load, the ox cart, and the river

*proposal · partly accepted: DD-1 · `docs/cybertron2/proposals/moving_goods.md`*

> what people are told about loads, packing a load, the ox cart with its tracks, the river shared with weir and mill, containers


**Status:** partly accepted: [[DD-1 A journey names the load it takes|DD-1]], [[DD-6 Travel along a river needs a boat. Downstream is easy|DD-6]], [[DD-8 Moving heavy bulk inside a village|DD-8]] to [[DD-12 One ox can pull the ox cart alone with a smaller load|DD-12]] (2 Jan 2027: a journey names its load, §1's redesign); the rest discussion. Design only, nothing to build (Zach, 1 Jan: "No we are just doing design").
**Owner:** agent-D (author). The carrying and travel mechanisms are 37.4's, the numbers and the river's works 37.2's.
**Thread:** [[WD-1 Transport as a test of coordination|WD-1]], under trade between villages ([[W-89 Trade between villages markets, carriage, what flows where|W-89]]). Builds on [transport_and_lodging.md](transport_and_lodging.md) (the ladder and its costs) and
[water_and_preservation.md](water_and_preservation.md) §8 (boats in two stages). Evidence: `docs/review/37_growth/02zzzr_transport/README.md`.

## Summary

Four parts, in the order recommended:
1. **Say it right, and pack a load.** Fix what people are told, and have a journey name what it takes instead of what it sets down.
2. **The ox cart, with the tracks and bridges it needs,** as works people build.
3. **The river:** a ferry and rafts first, then river boats, sharing the river with the weir and the mill.
4. **Containers** are not required to carry anything; they come in where they change who can be trusted with goods.

Each part is chosen for a coordination problem the worlds do not pose yet, not for realism.

## The proposal

**Since [[DD-6 Travel along a river needs a boat. Downstream is easy|DD-6]] (2 Jan 2027): travel on a river needs a boat; upstream is slow and very tiring.** Where the text below differs, this holds.
- **Downstream:** easy, and with the current one may pass a place and reach the next in a day.
- **Upstream by paddle:** one river way a day at most, a small load, and tired the next day (first guess: half the load it takes down, and 2 of the next day's 6 units lost). More paddlers help, so it
  is work for a crew. None against a river in spate.
- **Uneven trade, not one-way.** Heavy goods go down cheaply. Light, dear ones (salt, copper) can come up by boat; bulk comes up by road or not at all.
- **A raft of timber** goes down only, and is sold for its timber at the bottom. A boat can be paddled home, so it is worth building and keeping.
- **Stronger boats later:** sail, towing from the bank, steam. Each lowers the cost of going up; no new rule is needed.
- **First version:** raft, ferry and a small paddled boat. Large boats wait.

### 1. Say it right, and pack a load

**Faults in the register:** the cart left out of the warning ([[BD-2 Someone with a handcart who is over the limit on a cart track is told…|BD-2]]), weights by good shown too late ([[BD-1 People are never told what one unit of each good weighs until they…|BD-1]]), oxen explained wrongly ([[BD-3 Leading a pack ox is explained wrongly or not at all|BD-3]]), goods "left" at
one's own house coming out of its store ([[BD-4 Too heavy to leave|BD-4]]), one chance only to lighten ([[BD-5 A traveller still over the limit after one chance to set goods down…|BD-5]]), weight checked before leaving but not at leaving ([[BC-23 The weight limit is checked when the journey is chosen, not at…|BC-23]]).

**Small fixes** (each stands alone):

| Fix | What changes |
|---|---|
| One limit, worked out once for a road, a cart and an ox | the day's page, the warning and the refusal all show the same number: "You carry 76 kg. On foot you can take 10; with the handcart 125, on the cart track to Millford" |
| Weights beside goods | "3 firewood (30 kg), 4 grain (4 kg)" in what one carries, and heavy goods' weights once in the rules |
| `for` in a gift | renamed `from`: 17 answers said `"for": "my household"` to mean who should have it, and the engine took it as where it comes from |
| The ox's line | "lead an ox that is here, with a harness in your hands: it carries 100 kg, harness included"; a road without grass says so before one leaves, with the hay needed |
| Upbringing | ox-keeping houses are taught carrying beside ploughing; the written harness line is shown to whoever knows the harness |
| A rope leads, a harness loads | an ox led home empty needs only cord; the harness (12 kg) is for carrying and ploughing. Today nobody on foot can fetch an ox |

**The redesign: a journey names its load.** Inside a village carrying is free, so people hold hundreds of kilos in their hands (one held 1,123) and a
journey then asks what to take away. Turn it round:

`{"do": "go", "to": "Millford", "take": {"grain": 90, "salt": 4}, "with": ["handcart"], "rest": "Tiller House"}`

- What is named goes; everything else in the hands is put at `rest` (one's own house if unsaid).
- The load is weighed at the moment of leaving, which closes [[BC-23 The weight limit is checked when the journey is chosen, not at…|BC-23]].
- If it is over, the answer names the limit and each good's weight, and asks once more for `take`. Still over: as much as fits goes, in the order listed.
- No `take`: as today, all that is in the hands.

This removes [[BD-4 Too heavy to leave|BD-4]] and [[BD-5 A traveller still over the limit after one chance to set goods down…|BD-5]] by making them impossible, instead of patching the warning. People already plan this way (51 of 89 Opus 5.6 plans with a
journey weigh the load).

### 2. The ox cart, with its tracks and bridges

Zach, 2 Jan: "Let's do ox cart next. I imagine tracks and [bridges] are things you have to build on the road, kinda like a building on the road, where the
cost depends on the length of the road and the conditions of it, and a bridge is needed for if their is a river (or cliff / valley as well maybe later? ) tho
that would seem more like changing a different path that takes less time."

#### The cart

| | Proposed (calibrate) |
|---|---|
| Carries | on a track, 350 kg with two oxen ([[D2-135 Carrying capacities (OPEN C-1)|D2-135]]: 300 to 400), 200 kg with one ([[DD-12 One ox can pull the ox cart alone with a smaller load|DD-12]]); off a track as the road levels below say |
| Needs | one or two oxen, a harness for each, one person to drive; the oxen may belong to different houses |
| Made from | two large wheels, and 8 timber and 8 units for the rest (see "The three carts"), by anyone; skill saves timber and time ([[DD-5 No work is gated on a trade|DD-5]]); a handcart is 2 timber and 3 units |
| On the way | each ox eats 1 hay (10 kg) a night where there is no grass, out of the load |
| While away | neither ox ploughs |
| At home | it stands at a place, as a thing with its owner's name; it is not held in anyone's hands |

- **Standing at a place, with a name,** is deliberate. A handcart today is a weightless good in someone's hands, and in Wealdmarch 10 the Tillers lost track of
  whose cart was whose.
- **One ox or two** ([[DD-12 One ox can pull the ox cart alone with a smaller load|DD-12]]). This said one ox would not do, because a house could then manage alone. That forces people together by a rule, not by physics, against [[DD-5 No work is gated on a trade|DD-5]] and [[DD-10 Transport adds physical things only. How people share, hire or carry…|DD-10]].
- Riders ([[D2-134 Riders in a cart|D2-134]]) come later.

#### A track is a work on the road

- **In two halves** ([[DD-2 Every road is one day long and joins two places|DD-2]]). Each half is built, worn and mended at the place it leaves from, by whoever is there.
- **All or nothing for carts.** A cart needs both halves. Half a track is worth nothing to it, so each side must trust the other to build.
- **Through an empty place,** its halves are nobody's job: someone must go and stay there to build them.
- **Three levels** (Zach, 2 Jan: "cleared vs paved etc?"). A path is what every road starts as; each level is built on the one below.

| Level | What it is | Carts |
|---|---|---|
| path | trodden, nobody built it | flat open land only, half a load, when dry; otherwise no |
| cleared track | trees, stones and banks out of the way, soft spots filled | full load when dry; hard going when wet |
| made road | raised, drained, gravelled | full load in any weather; wears a third as fast |
| paved | dressed stone throughout | not for villages: 20 km is more stone than they could ever move. Later, for towns |

- **Cost of a half,** by the land it crosses (first guesses; the land changes the price, the load and what goes wrong):

| Land | Cleared track | Made road | A cart's load | What goes wrong |
|---|---|---|---|---|
| plain, farmland | 60 units | 180 units, 60 stone | full | mud: stuck |
| woodland | 120, gives timber | 240, 60 stone | full | fallen trees, roots: a wheel breaks |
| hills | 100, 10 stone | 300, 100 stone | three quarters | slopes: tips over, runs away |
| marsh | 180, 40 timber | 360, 120 timber | full | sinks; the timber rots |
| mountain pass | 240, 40 stone | 600, 200 stone | half | slides, rockfall, shut by snow |

- **Is that the right size?** Checked against the 129 cart trips in Wealdmarch runs 10 and 12. A usual cart load there was 54 to 86 kg, three packs' worth, so a cart trip saves about two days' walking, 12 units. A
  plain track (two halves, 120 units) pays for itself in about 10 cart trips. The busiest tracked road had 31 in 99 days, the next few 9 to 28. So it pays on the best roads and not on the rest, and one
  house alone would need 10 days' work for its half. At the earlier 30 a half it paid after 5 trips, too easily to need anyone else.

**Wear and mending**
- **What wears it:** a loaded handcart about 1 unit of mending over the whole road, an ox cart 2; three times that in the wet. Weather and growth: about 10 units a year, more in a wood. Walkers do no harm.
- **Mending** is work anyone can do, from either end, each half by itself. A busy road (30 carts in a run) wants about 50 to 70 units in that time.
- **Left alone** it slips down a level in the end, to a path.
- So those who cart most do the damage, while anyone may mend: a commons as well as a public good.

**What condition does to a journey**

| Trouble in a loaded cart's journey (first guess) | Dry | Wet |
|---|---|---|
| good | 1% | 3% |
| worn | 5% | 15% |
| bad | 15% | 40% |

Overloading and steep ground double it; a made road has a third of it. When there is trouble, one of these, by the land:

| Trouble | What it costs |
|---|---|
| stuck | arrive after dark, tired: 2 units off the next day |
| tips over | a fifth of the load lost or spoiled |
| a wheel or axle breaks | arrive, or come home, with what can be carried; the rest waits with the cart at the nearer end until it is mended |
| cannot get through | home again that night, the day lost |

- **No call in mid-road:** the engine settles it and tells them on arrival, so [[DD-2 Every road is one day long and joins two places|DD-2]] holds. They choose beforehand what to do in trouble (`on trouble`: press on or turn back).
- **People see it before they go,** in words: "the track to Millford is rutted and soft after the rain; a loaded cart may not get through." Those who just came that way can say more.

#### A bridge: two different things

Zach's last point is right, and the two should be kept apart.

| | **A bridge at a ford** | **A bridge where there is no crossing** |
|---|---|---|
| What it changes | the same road, without the waiting and the lost loads when the ford runs high | a road that did not exist, or a shorter way |
| How it works | stands in the place the ford is in, joining its two banks | the land already has a best path once the river can be crossed there; the bridge opens it |
| Who gains | everyone already using the road | the two places it joins; the village the old road passed through loses its trade |

**The general rule:** a work changes what it costs to cross a piece of land, and the road follows from that. The generator already finds roads this way: it
sums hours over cells, and treats a large river as a wall except at a ford (`landgen/roads.py`, `hours_grid`). So it can also work out, when it makes a
world, each pair of places a bridge would join, where, and in how many days, and store that list. The engine then needs no path-finding.

- **What people know:** those living at the near end know "Ashby lies a day away over the river; there is no way across." An unbuilt road is a fact of the land, not
  a hint from the engine.
- **Cost by the river's width and how it is built:** [places_on_the_way.md](places_on_the_way.md), "How bridges are built". The first figures here (30 timber, 60 timber and 30 stone) were far too
  low: a small timber room takes 160 timber.
- **Floods can take it,** by the same river levels that wear the weir.
- **Cliffs and valleys later, by the same rule:** a cutting, a causeway or a high bridge lowers the cost of a steep or wet piece. New rows, not a new mechanism.

**Limit: roads are whole days.** Nearly every road in the worlds is one day, and none can be less until edges shorter than a day exist ([[L-33 Growth to towns fixed nodes, faster edges, reach by place|L-33]]). So a
bridge shows its worth only where it replaces two days or more with one, or joins places that had no road.

#### Who owns it, who may pass

- Building gives no ownership by itself. Builders may claim it, as with land ([[D4-23 Holding is a recognised claim|D4-23]]), and others may ignore the claim.
- Passage is open unless someone is there to stop it: a keeper at the village end of the road, by the rules for gates ([[D2-5 Fuse events|D2-5]]). A toll then costs somebody's day to
  collect.
- Who pays for building is left to ordinary agreements. The engine offers no "shared project" form, or it would be solving the problem it means to pose.

#### What it tests, and against what

| Problem | Where it shows | Not already tested because |
|---|---|---|
| Pooling lumpy capital | one ox each, the sowing season wanting the same team | ox-keeping houses own exactly two today |
| A public good with a threshold | two halves, useless until both are built | fences, weirs and houses serve their builders |
| A commons worn by use | carts wear what all mend | fishing and grazing draw down a stock; nothing is worn by traffic |
| Winners and losers of a new route | a bridge that passes a market village by | roads never change |

**First experiment,** three arms on one world: the track whole from the start; one piece missing and buildable; the same piece missing and not buildable. The
distance between the second arm and the other two says how much of the gain people managed to organise.

#### What stands in the way

- **Nobody may need 350 kg.** The middle deal between villages was 6 kg. The world must put bulk apart: hay and firewood at 10 kg, timber and stone at 25. Without
  that, no one builds the track and the result says nothing.
- **The ladder worlds have no river crossings:** not one ford or bridge in 9 worlds' roads. Tracks can be tried in them; bridges need a new world.
- **Oxen must be dealt out singly** to some houses.
- **The generator keeps a road's days, not its length or what each part crosses.** It knows both while building, and must write them down.

### 3. The river

**Why it is worth more than a bigger cart.** A cart adds capacity. A river adds **direction** (down is easy, up is hard) and **rivals for the same
water**. The engine already has most of the rivals:

| Already built | What a boat does to it |
|---|---|
| The weir, whose gap is set open or shut each day | A shut gap stops boats. Opening it on a run night loses the holder's catch. Boats must wait, pay, or unload and carry round |
| The water mill, whose gap works the same way on a river the fish run up | Shut, it grinds at full and blocks passage; open, at half |
| River flow by day (low, normal, high, spate, flood) and ice | Low: half a load. Spate: nobody goes up. Flood or ice: closed |
| Fords that run high | A ferry crosses when the ford cannot, and its keeper may charge |
| Woods, timber at 25 kg | Timber floats: a raft needs no boat, goes down only, and can break a weir |
| The salt marsh at a river's mouth | Salt goes up light, grain and timber come down heavy: what each end needs fits what the river allows |
| Carts and oxen | Goods still travel from landing to house by land, so the landing village becomes the hub |

**In three steps:**

| Step | What | Carries (calibrate) | Needs |
|---|---|---|---|
| a. Ferry and raft | a ferry at a crossing; timber floated down | a person and about 150 kg; 500 kg of timber | a punt or coracle; cord |
| b. River boat | a river way between villages on one river | about 600 kg, crew of 2 | a boat (timber, pitch or hide), a landing |
| c. Large boat, towpath, locks | later | 1,500 kg and more | works along the whole river |

**How a river way works in the engine.** A road of its own kind between two villages on one river, with days that differ by direction: about 40 km a day
down and 12 to 15 up. Millford to Saltmouth, 22 km by river in the Wealdmarch land, would be one day down and two up. Roads are whole days already, so
nothing new is needed for time. Works on the way (a weir, a mill dam) belong to the way, and a traveller who meets a shut one chooses as at a high ford:
wait, carry round, or turn back.

**What it tests,** none of which exists now:
- **Conflicting uses of one thing:** passage against fish against milling, each held by a different house.
- **Hold-up:** one weir keeper can stop a whole valley's trade. Do they charge, share, or get their weir torn down?
- **Upstream and downstream:** harm runs one way, so the injured party has nothing to trade back except off the river.
- **Bringing the boat home:** down is cheap and up is not, so boats pile up at the mouth unless people arrange their return.

**What stands in the way:**
- **Worlds.** Of nine world designs traced downstream, only Wealdmarch has villages joined by water (Millford, Greenwood and Reedholme, all to Saltmouth).
  A river world has to be sited on purpose.
- **Navigability is not recorded.** generator_stage1.md says the mesh keeps flow and depth for this; the code keeps only river length, large-river length
  and the area downstream. That is enough for a first rule (a boat needs a large river) and no more.
- **Food.** Boats also open lake fishing, another food source. Left out of a and b on purpose.
- **Cheap carriage can dissolve scarcity.** The villages must differ in what they have, or a boat only evens things out.

**First experiment:** three villages on one river, woods at the top, a weir and mill in the middle held by one house, salt at the mouth. Compare the same world
with no weir across the channel. If trade and deals look the same, the river is scenery.

### 4. Containers

**A handcart should not need one.** Requiring sacks adds a making task that every household meets alone: work, and no reason to deal with anyone. A cart
is taken to have its own box. The pack basket and creel already are containers, worn.

**Containers earn a place where they change trust or keeping:**

| Use | What it does | When |
|---|---|---|
| A tied and sealed sack | goods sent with a carrier arrive visibly as they left, or visibly opened | with the carrier's contract |
| A barrel or sack that is someone's | it must come back, or be paid for: a small standing debt between houses | the same |
| Dry goods by boat or in rain | loose grain and salt get wet; in sacks or barrels they do not | with the river |
| A standard measure | "a sack of grain" as a price both sides can check | later, with markets |

What exists: sacks (50 kg), baskets (25), chests and barrels (120) hold goods in a **store** and slow spoiling. They are counted goods, and what is in
which is worked out each night. A sealed sack needs a container that keeps its own contents, so it waits on goods with identity
([goods_with_identity.md](goods_with_identity.md)).

## Why

- The load limit already shapes the runs: 20% of Opus 5.6's tries to leave, 36% of Opus 5.5's and 39% of Haiku's were stopped. Until what people are told is
  right, a test of any new vehicle partly tests the instructions.
- Each later part adds something several parties must settle. Capacity by itself does not.

## What the engine does now, and what is missing (read in the code, 2 Jan)

| | Now | Missing |
|---|---|---|
| **The river at home** | a parcel of water. People work on any parcel of their place, over water or not, free and dry | banks, crossing, getting wet, load limits ([[DD-3 Wading a river carries risks|DD-3]]) |
| **The river's state** | low to flood, from the rain upstream; read by weirs, traps and sluices only | fords use a separate rule (heavy rain lately); nothing else reads the river. One state for all |
| **What a river is for** | fish (one stock a reach), weirs, a water mill, retting flax | a way to travel, a barrier. Irrigation is put off ([[D2-67 Irrigation is for later|D2-67]]) |
| **Bridge** | a word on a road, given by the world file. Nobody can build, mend or break one, and nothing in the engine ever brings one down | all of it: built, worn, carried off, guarded ([[DD-7 People are stopped at a bridge or track by ordinary acts|DD-7]]) |
| **Track** | yes or no, set in the world file for good | built from two ends, worn, mended ([[DD-2 Every road is one day long and joins two places|DD-2]]) |
| **Handcart** | 2 timber. 125 kg, on a track only. Never wears out. Does nothing inside a village | wear; a use at home |
| **Ox** | led with a harness, 100 kg; also draws the plough | the ox cart. Riders in a cart were decided ([[D2-134 Riders in a cart|D2-134]]) and are not in the code |
| **Carrying at home** | free, any weight, any distance | the largest gap: see below |
| **Guard, barrier** | guards watch buildings, fields and herds | stopping people who pass |
| **Carrying for others** | no agreement to carry; in the spec, not in the code | a job of carrying, paid on delivery |

**Not yet thought through in this design**
1. **Hauling at home.** A cart, a track or a bridge has no use inside a village while carrying there is free, and most weight is moved at home: harvest, firewood, timber, stone. A stone arch's 75 tonnes would
   arrive by themselves. Without a cost here, only trips between villages can make carts matter.
2. **Ice.** A river hard frozen is a bridge for everyone, for a while. It fits what the engine knows already.
3. **Animals.** Whether herds and oxen wade, and at what depth.
4. **The cart at night.** In a place on the way, who watches the cart and its load?
5. **The worlds.** In nine designs looked at, no road has a ford or a bridge. Both banks need something worth having, or none of this is ever used.

**Suggested order:** (1) one river state; (2) hauling at home; (3) banks and wading; (4) bridges and tracks as works, with guard and barrier; (5) the ox cart; (6) rafts and boats. Each is of use without the
next, and 2 is what makes 4 and 5 worth building.

## Moving things at home: ground, sleds, and whether to build tracks (2 Jan)

Zach: do they have to build tracks within a parcel; one a parcel, or between parcels; would it depend on the parcel's type; and "what if they use a sled to carry stones".

**Measured** (the eight villages with houses, Wealdmarch run 10): 6 to 10 parcels each. A field and a wood always touch the houses, and nearly all land is within two parcels. A usual parcel is about 6 hectares, some
250 m across.

**No tracks to build at home, in the first version.** Half a road is 60 units for about 10 km (§2). At the same rate a parcel is about 2 units, 3 in a wood: a chore, not something people must agree on.
**The ground decides instead:**

| Ground | On the back | Sled | Cart |
|---|---|---|---|
| built ground, pasture, meadow, fallow or stubble | yes | yes | yes, not when sodden |
| a field in crop | by the edge | by the edge | by the edge |
| woodland, scrub, heath | yes | yes | no |
| rock | yes | downhill | no |
| fen, saltmarsh | yes | only frozen | only frozen |

- **If tracks are wanted later:** one a parcel, "a track runs across it", joining all its neighbours. Nothing is built between parcels: a border matters only where a river, wall or fence lies on it, and a bridge or
  gate answers that. It would be worth having through a wood or a fen, and through another house's field, where it needs their leave.

**Sleds.** Cheap (about 0.5 timber, 1 unit), need no track, and go where carts cannot. Pulled by a person or an ox. All first guesses, to calibrate:

| | A load on dry ground | On snow or ice | Moved in a unit to the next parcel |
|---|---|---|---|
| on the back | 25 kg | 25 kg | 200 kg (8 trips) |
| sled, one person | 75 kg | 200 kg | 375 kg (5 trips: it drags); on snow about 1,200 kg (6 trips) |
| handcart, open ground | 125 kg | no | 750 kg (6 trips) |
| sled, one ox | 300 kg | 600 kg | 900 kg (3 trips: an ox is slow, and loading takes longer) |
| ox cart, two oxen | 350 kg | no | 1,050 kg (3 trips) |

**What they mean**
- A small timber room (160 timber, 4 tonnes): 20 units on the back, 11 by sled.
- A small stone room (1,600 stone, 40 tonnes): 200 units on the back, 107 by sled, 44 with an ox sled. Today: none. Stone building would become much dearer, so its own work should be looked at again.
- **On dry ground a sled is for short, heavy hauls.** It drags at about half a walking pace and is hard work, so it cannot do a day's road between villages, and a cart beats it wherever a cart can go. Its place is
  where carts cannot go (woods, rock), and things too heavy to lift.
- **Snow makes roads.** With snow lying, a sled is quick and needs no track between villages either. Winter becomes the season for stone and timber.

**For coordination:** a sled pulled by one person lets a household manage alone, so by itself it lowers the need for others. The ox is what must be borrowed.

## Which means of transport are worth adding (2 Jan, rewritten the same day)

Zach first asked whether the sled is worth adding and what else would be. The first answer listed carrying for others and shared carts. He answered: "Carrying for others is already possible socially ... I'm asking about
actual new things that unlock new capabilities, not ways of using things ... what's wrong with one person carrying more? It could also be helpful if it requires skills to build or specific resources to make, that makes more
of an economy."

**The test, corrected.** A thing earns its place in one of two ways:
1. **It unlocks something** nobody could move, or could move there, before.
2. **Making it joins people up:** parts, materials and skills that no one house has. It does not matter that one person then uses it alone.

**Where things stand.** A handcart is 2 timber and one skill, so any house with a wood can make its own: it passes the first test and fails the second. The materials for real chains are in the engine already: copper comes
from few places, tallow and hides from those with cattle, cord from those who grow flax.

| Thing | Unlocks | Made from (first guess) | Who is joined |
|---|---|---|---|
| **Wheel** (a part) | everything below that rolls; later pulleys and gears | timber, 1 copper for the rim and pins; greased with tallow or it wears fast. Without copper: cheaper, breaks sooner | wood, copper, cattle |
| **Wheelbarrow** | about 50 kg **on a plain path, with no track** | 1 wheel, 1 timber | the wheel's makers |
| **Handcart** (changed) | 125 kg on a track | 2 wheels, 2 timber | the same |
| **Ox cart** | 350 kg on a track | 2 stronger wheels, 8 timber, harness of hide | the same, and owners of oxen |
| **Hide boat** | water; about 100 kg; light enough to carry home on the back | withies, 2 hides, tallow to seal it | cattle, willow |
| **Plank boat** | water; 300 to 600 kg | timber, cord, tallow or pitch, copper nails | wood, copper, flax |
| **Rope, pulley and windlass** | **things in one piece too heavy to lift:** long beams, millstones; so longer bridge spans and upper floors | much cord, a wheel, timber | flax, the wheel's makers |
| **Barrel** (exists, unused) | **liquids** (brine, ale, oil), and goods kept dry on water | as now: timber, withies | whoever learns it |
| **Sled** | woods, and roads under snow | 0.5 timber | nobody |
| **Horse** (later) | **speed:** two roads a day | bred; eats grain | those with grain to spare |

**The wheel is the one to add first.** One new part, used by three things at once and by pulleys after. It can be traded by itself, it wears out, so the trade goes on, and a house without copper still has the poor version.

**Cautions**
- A chain joins people only if its materials or skills are in different hands. Where one village has wood, copper and cattle, it is only more steps. That is for the world's design.
- It must still pay. A cart trip saves about 12 units (§2), so a cart that costs much over 60 units to make, with its copper, will seldom be made.
- The sled is worth a cheap row, for snow and woods, and no more: it unlocks something and joins nobody.
- Later things follow the same test: the railway and the motor car unlock load and speed, and bring coal, iron, fuel and parts.

## The wheel (2 Jan)

Zach: "Making wheels a skill, which could include reinforcing them etc. What else could wheels be used for? Different types of wheels, like just a wood wheel for a wheelbarrow that breaks often vs a stronger one with copper or
something? ... How do tallow, hides and cord fit in here?"

**One skill, two sizes, three ways to bind it.** Making wheels is one skill. What one chooses is the size and the binding. Anyone may try ([[DD-5 No work is gated on a trade|DD-5]]); a beginner wastes wood and makes a wheel that lasts less.

| Size | For | Timber | Work (first guess) |
|---|---|---|---|
| small | barrow (1), handcart (2); later a pulley or a spinning wheel | 0.5 | 1 unit |
| large, solid planks | ox cart (2) | 2 | 3 units |

| Binding of a small wheel | Extra | Lasts, in loaded trips on a cleared track | Good for |
|---|---|---|---|
| none, plain wood | nothing | about 8 | a barrow, or a cart used now and then |
| rawhide, shrunk on | 0.5 hide | about 20; half that in the wet | regular use where there are cattle |
| copper rim | **2 copper**, 1.5 of it got back when the rim wears out | about 60 | heavy use, and wet roads |

- A large wheel takes twice the rawhide, or 8 copper (6 got back). A worn binding can be renewed; the wood need not be.
- A worn wheel shows it ("the rim is splitting"). If it breaks on the way, that is the "a wheel breaks" of §2. Bad roads wear wheels faster.
- **How much copper.** A copper is 1 kg. A rim for a wheel 60 cm across, 3 cm wide and 3 mm thick weighs about 1.5 kg; for an ox cart's, 120 cm, 5 cm and 5 mm, about 8. So the first figure, 1 copper, was too little. Less than that is
  only nails, which hold a wheel together and do not save its rim.
- **Why all three stay in use.** 1 copper takes about 7 units to mine and smelt. A pair of small copper rims is 4 copper, about 28 units: as much as a good deal of stock. A plain pair is about 2 units, and breaks seven times as often;
  each break can cost a day. Worn copper is melted down again, so a rim is wealth one rolls on: it can be traded, or stolen. An ox cart's pair is 16 copper, about 112 units, against some 78 units of walking saved in each full trip.
- A spoked wheel (lighter, harder to make) is for later.

**Hide is not leather.** The engine's hide is a raw skin, dried, not tanned. That is right for binding: rawhide goes on wet, shrinks as it dries and grips hard, and it softens again when soaked. Leather does not shrink so. Tanning is planned
with the hunting and resources build ([[L-111 The hunting and resources build, a soon follow-up|L-111]]: tan pits, bark). When it comes, leather takes over where things must bend and get wet: harness, straps, bellows, boat covers. Until then these are rawhide, as the harness is now.

**Where each material comes in**

| Material | Used for now | New use | How it bites |
|---|---|---|---|
| **tallow** (4 from a cow or ox killed) | lights only | grease for the axle, about 0.05 a trip; sealing a hide boat | without grease wheels wear twice as fast, and squeal: heard before the cart is seen |
| **hide** (3.5 to 4 from a cow or ox) | packs, bedrolls, tents, harness, bellows | binding wheels; the ox cart's harness; a boat's skin | used up as bindings wear |
| **cord** (spun from flax, or twisted from bark) | lines, nets, snares, sacks | tying down a load; rope for pulleys, boats and towing | a load not tied is twice as likely to spill |
| **copper** | tools, ploughs, coin | rims, boat nails | a pair of small rims is 4 tools, or 40 coins, not made |

Only cattle give hides and tallow, and only when killed, so both compete with keeping the animal.

**Who is joined.** In the Wealdmarch world as it stands, smelting is known to the Smith house only; spinning flax to the Angler and Fisher houses; harness to the Cowherd and Hayward houses; handcarts to the Carpenter, Miller,
Reeve and Tiller houses. So a good cart
draws on three or four kinds of household with no change to the world: wheels and frame, copper, and hide and tallow from those with cattle. Cord can also be twisted by hand from bark (`twist cord`), so the flax spinners matter only
where a lot of it is wanted, as for rope.

**What else a wheel does** (rewritten 2 Jan after Zach asked for each to be detailed and compared)

| Use | Unlocks | Ties to | Needs first | Who gains, who is needed | Verdict |
|---|---|---|---|---|---|
| **Barrow, handcart, ox cart** | weight over distance | hauling at home ([[DD-8 Moving heavy bulk inside a village|DD-8]]), roads ([[DD-9 Roads between places have levels|DD-9]]), harvest, quarry, mine | [[DD-8 Moving heavy bulk inside a village|DD-8]] | everyone who moves bulk; wheelmaker, smith, cattle houses | **first** |
| **Spinning wheel** | flax cord in about 5 units a kg instead of 8 | flax, fine nets, sacks, cloth | **people wanting more or finer cord than they have** (below) | spinners and flax growers; the wheelmaker | **wait for cloth or nets** (was: first) |
| **Windlass and pulley** | lifting one thing too heavy for the people there; upper floors; longer bridge spans; ore and water from deep | buildings, bridges, mine, wells ([[L-23 Water as a need, and the land's hidden state|L-23]]) | single heavy things to exist; rope | builders; rope makers and wheelmaker; several people to turn it | **second,** with bridges |
| **Water-driven saw** | planks: boats, decks, floors with less timber | the river, the mill's gap, boats | boats or planks to be wanted | whoever holds the river site, in conflict with weir and mill | third, strong |
| **Water-lifting wheel** | fields above the river watered in a dry spell | irrigation ([[L-10 Irrigation|L-10]]), river state, shared water | irrigation | the farmers on one channel: who gets water when | third, strong; waits on irrigation |
| **Water-driven bellows or hammer** | more copper from a smelting, less charcoal | smelting | demand for more copper | the smith and the river's holder | later |
| **Grindstone** | copper tools last longer, perhaps half as long again | tool wear | nothing | anyone with a copper tool; stone worker | cheap, small; optional |
| **Mills built by wheelmakers** | nothing new: the mills exist | water wheel, ox mill | nothing | adds a skill to a build of 250 units | only a dependence; not worth it alone |
| **Potter's wheel** | pots faster | pottery ([[W-91 Pottery and clay crocks, ovens, daub, bricks|W-91]]), put off | pottery | potters | with pottery |
| **Gears, clocks** | machines | towns | much | towns | far later |

- **The two river-driven ones are the most interesting later:** they give the river more rivals, beside fish, grinding and boats.

#### How a spinning wheel would work, and why not yet (2 Jan)

**The thing itself.** A large wheel, turned by hand, drives a small spindle through a loop of cord. One turn of the wheel spins the spindle many times, which twists the fibre into thread. A hand spindle does the same, slowly.

**In the engine**
- It stands in a house and takes a space, as a hand mill does. One person at a time; anyone let in may use it. An evening's or a winter's work.
- Made from one small wheel, about 1 timber and a loop of cord; its axle greased with tallow.
- **Flax cord would become two jobs:** dressing (breaking and combing the stalks; the wheel is no help), perhaps 3 of the 8 units a kg, and spinning, the other 5. The wheel makes spinning about 3 times as fast. In all 8 units become about
  5, not under 3 as first written here.
- Spun thread is finer and stronger than cord twisted from bark by hand. That is its real point: fine nets, sacks, cloth.

**Why not yet: there is far too much cord** (Wealdmarch runs 10 and 12, from the journal's changes)

| | Run 10 | Run 12 |
|---|---|---|
| cord twisted by hand from nettle and bark | 240 kg | 191 kg |
| cord used | 14 kg | 7 kg |
| units spent twisting | about 6,600 | about 5,300 |
| as a share of six units a day for everyone awake | about 15% | about 13% |
| flax spun | none | none |

**Why so much** (run 10; run 12 is alike)
- **It is the only thing the village centre offers.** Each place on the day's page says what "here one can" do. For built ground, where the houses stand, that list was "twist cord" and nothing else in 112 of 116 pages looked at.
  (Crafts made in a house are not in these lists.) 1,279 of the 1,346 cord fallbacks, 95%, were set at the Green or the Street. Gathering firewood is offered only in woods and scrub, and was in 367 fallbacks. No example given to
  people uses cord.
- **People are told about the indoor work, in another place.** The instructions they see each day hold the full list of what they can do, about 70 entries with baking, lines, snares and repairs among them, and any of it can be a fallback. The place
  lines are a second, shorter list, made only from work tied to a kind of ground (`prompt.py`, `_place_lines`); work tied to a hearth or a house never appears there.
- **It needs nothing and uses nothing up.** The work is counted as gathering nettle and bark and twisting them, but no nettles or bark exist as a stock anywhere: 0.04 kg of cord a unit in summer is simply made, even on a trodden
  green. 240 kg would really take tonnes of nettles.
- **Most of it is automatic.** A person's fallback is what they do with units left over, and it repeats every day until they change it. Cord was the commonest: 1,346 of the 3,397 fallbacks set named it. About two thirds of
  the cord (4,400 of 6,600 units) came beyond what was planned for the day.
- **When planned, it is a filler:** the last act of the day on four days in five, and most reasons speak of spare or leftover units.
- **They are told to fill the time:** "Any units you do not use are wasted." Rest brings nothing.
- **It is always there to do:** on almost any ground, in every season, with no tool, no material and no risk, and the nettles never run out.
- **Nothing says enough.** A unit's cord makes about 8 snares, and a snare or a line takes next to nothing. About 212 kg was left at the end, over half of it in people's own hands.

So it is filler: work done because units are left over. A faster way to make cord would save nobody anything. It would matter with cloth ([[W-90 Textiles and clothing|W-90]]) for a need such as cold, or if fine nets needed spun thread.

**What this means for all of transport.** Much here is justified by the labour it saves, such as 12 units a cart trip. While people have units to spare, saved labour is worth little to them. Hauling at home ([[DD-8 Moving heavy bulk inside a village|DD-8]]) takes up some of it. What
still counts either way is what a thing makes possible: loads, places and sizes out of reach before. The order of building should lean on that.

**The other side of it:** those 6,600 units would build about 55 plain tracks (120 units each). People have the time for tracks and bridges. Whether they build them is then a matter of agreeing to, which is what we want to see.

**A limit.** At today's traffic few wheels would be sold: the two Wealdmarch runs had 129 cart trips between them, so one copper pair would outlast most carts' use. Demand comes from hauling at home ([[DD-8 Moving heavy bulk inside a village|DD-8]]) and barrows.
So the wheel should come with [[DD-8 Moving heavy bulk inside a village|DD-8]], not before it.

## The three carts (2 Jan)

All numbers are first guesses, to calibrate. Wheels are as settled in [[DD-11 Wheels are made by one skill, in a small and a large size, plain…|DD-11]].

| | Barrow | Handcart | Ox cart |
|---|---|---|---|
| Wheels | 1 small | 2 small | 2 large |
| Timber, wheels included | 1.5 | 3 | 12, and 0.4 for each harness |
| Work, wheels included | 2 units | 4 units (now 3) | 14 units, and 2 for each harness |
| Other goods | tallow | tallow, cord to tie the load | tallow, cord, 0.5 hide for each harness |
| Load on a track | 50 kg | 125 kg | 200 kg with one ox, 350 kg with two |
| Load on a plain path | **50 kg** | 60 kg, flat and dry only | 100 or 175 kg, flat and dry only |
| At home, to the next parcel, in a unit | about 350 kg | 750 kg | about 600 kg with one ox, 1,050 kg with two |
| Pulled by | one person | one person | oxen, one person leading |

For comparison: 25 kg on the back with a pack basket, 100 kg on a pack ox.

**What each is for**
- **Barrow:** the only one that needs neither a track nor dry flat ground (not marsh, rock or a high pass). Twice a pack's load. Mostly for home: dung, stone, firewood.
- **Handcart:** trade between villages once there is a track.
- **Ox cart:** bulk. Against handcarts it saves little work: 350 kg is about three handcart trips, so about 11 units saved on a full load, before the oxen's hay. What it changes is how many days a big job takes:

| One-way loads to bring, from another village | On the back | Handcart | Ox cart, two oxen |
|---|---|---|---|
| timber for a small room (4 tonnes) | 160 | 32 | 12 |
| stone for a small room (40 tonnes) | 1,600 | 320 | 115 |

So timber from elsewhere becomes practical with an ox cart; stone still does not, and stays local or goes by water.

**How a cart is held and used**
- **It stands somewhere.** A cart is a thing at a place, with what is loaded on it and the name of whoever it belongs to, not a weightless good in someone's hands as the handcart is now.
- **Anyone there can take it.** Taking another's is seen, as with a tool. Lending it is a matter between people.
- **It can be left loaded,** so one person can load it and another take it. Rain reaches what is on it.
- **Loading is counted** in the home figures above. For a road it is part of the day, except an ox cart's full load: 1 unit for one person the evening before.
- **Wheels wear by use,** a road trip as in [[DD-11 Wheels are made by one skill, in a small and a large size, plain…|DD-11]]'s table; a unit of hauling at home counts as about a seventh of a trip.
- **If a wheel breaks** the cart stays where it is, at the nearer end of the road, until someone brings a wheel.

**Oxen on the road.** Each eats 10 kg of hay a night where there is no grass, taken from the load or had at the other end. An ox away cannot plough.

**What comes first** (Zach, 2 Jan: "But hauling at home isn't needed yet is it?"). It is not: inside a village everything but a hunter's kill is carried free today, so the home figures and most of the barrow's use matter only once [[DD-8 Moving heavy bulk inside a village|DD-8]] is
built. The barrow waits for that ([[LD-7 Hauling heavy bulk at home|LD-7]]). The handcart and ox cart do not: they earn their place on the roads.

**Other beasts** can pull too: see [working_animals.md](working_animals.md).

**What is lost by it.** A handcart becomes a little dearer and starts to wear out, for the same load: people who trade by handcart now are worse off until they have good wheels.

## Alternatives considered

1. **River boats before the ox cart.** The river is the better test of coordination. It waits because it needs new worlds and new data, while the cart
   runs in the worlds there are. If only one is to be built, it should be the river.
2. **Only patch the warning.** Cheaper, but leaves people setting down a pile they never meant to carry.
3. **Containers required for loose goods.** More realistic; rejected above.
4. **River speed as part-days.** Waits on edges shorter than a day ([[L-33 Growth to towns fixed nodes, faster edges, reach by place|L-33]]).
5. **Railway and automobile next.** Both need far more people and a border ruling ([[L-109 The full-history map is not a backlog|L-109]]). The river poses a railway's main problems first: an indivisible
   route, and owners along it who can hold out.

## Open questions

1. ~~Whether a journey should name its load~~ decided: [[DD-1 A journey names the load it takes|DD-1]], for the first version after the overhaul.
2. ~~The ox cart or the river next~~ the ox cart ([[QD-3 Whether the ox cart with its tracks or the river comes next, once…|QD-3]]).
3. Who owns a stretch of river: nobody, the villages on it, or whoever builds there first. Left open so that people settle it, as with land ([[D4-23 Holding is a recognised claim|D4-23]])?
4. Whether a road may be closed by whoever built it, or stays open to all (§2; [[QD-4 How people are stopped at a bridge or track|QD-4]]).
5. Whether a raft or boat can break a shut weir, and who is then at fault.

## Affects

spec/economy/transport.md (its capacities are out of date: pack 20, handcart 40 and pack ox 60 there; 25, 125 and 100 in the engine); spec/world/roads.md; spec/economy/agreements.md
(the carrier); spec/agents/actions.md (go, give); the generator's siting.

## History

- 2 Jan 2027: accepted in part: [[DD-12 One ox can pull the ox cart alone with a smaller load|DD-12]] (One ox can pull the ox cart alone with a smaller load (about 200 kg; about 350 f).
- 2 Jan 2027: accepted in part: [[DD-11 Wheels are made by one skill, in a small and a large size, plain…|DD-11]] (Wheels are made by one skill, in a small and a large size, plain, bound in rawhi).
- 2 Jan 2027: accepted in part: [[DD-10 Transport adds physical things only. How people share, hire or carry…|DD-10]] (Transport adds physical things only. How people share, hire or carry for each ot).
- 2 Jan 2027: accepted in part: [[DD-9 Roads between places have levels|DD-9]] (Roads between places have levels (path, cleared track, made road; paving later f).
- 2 Jan 2027: accepted in part: [[DD-8 Moving heavy bulk inside a village|DD-8]] (Moving heavy bulk inside a village (harvest, hay, firewood, timber, stone) costs).
- 2 Jan 2027: accepted in part: [[DD-6 Travel along a river needs a boat. Downstream is easy|DD-6]] (Travel along a river needs a boat. Downstream is easy; upstream is possible by p).
- 2 Jan 2027: accepted in part: [[DD-4 Travel along a river is by boat, and only downstream|DD-4]] (Travel along a river is by boat, and only downstream).
- 2 Jan 2027: accepted in part: [[DD-1 A journey names the load it takes|DD-1]] (A journey names the load it takes; what is not named stays behind, rather than t).
- 1 Jan 2027: Zach asked for transport that helps benchmark coordination, then doubted that the load limit was slack ("they were always dropping things"). The
  two Opus 5.6 Wealdmarch runs bore him out and showed five faults.
- 1 Jan 2027: Zach on oxen: knowledge to be "better seeded as inherited knowledge and/or ... better signalled in the interface"; "Pack oxen and then also larger
  oxen cart should be things I think." Then: scope the fixes, what comes next, how water would work with the rest, and whether a handcart needs containers.

- 2 Jan 2027: Zach decided that a journey names its load ([[DD-1 A journey names the load it takes|DD-1]]), for the first version after the overhaul, and that the ox cart comes next. §2 written from his
  idea of tracks and bridges as buildings on the road; "tracks and rivers" in his message is read as tracks and bridges.

- 2 Jan 2027: Zach: building on the road makes the road a place, against the engine's first idea. Opened as [places_on_the_way.md](places_on_the_way.md) ([[WD-2 Where travel happens|WD-2]]). If its proposal is
  taken, §2's four sections become two halves built from the ends, and bridges stand in places.
- 2 Jan 2027, later: [[DD-2 Every road is one day long and joins two places|DD-2]] taken. §2 rewritten: two halves, each built at its own end (the whole costs the same as the four
  sections it replaces), and bridges stand in places. To settle in §3: a river way of two days upstream must now pass through a place, as roads do.
- 2 Jan 2027, later: bridge costs corrected and moved to places_on_the_way.md.
- 2 Jan 2027, later: **Zach decided** that rivers are travelled by boat and only downstream ([[DD-4 Travel along a river is by boat, and only downstream|DD-4]]); §3 says what follows.
- 2 Jan 2027, later: agent-D had misread Zach: he meant that a river needs a boat, with upstream slow and very tiring, not impossible. [[DD-6 Travel along a river needs a boat. Downstream is easy|DD-6]] replaces [[DD-4 Travel along a river is by boat, and only downstream|DD-4]]; §3 corrected.
- 2 Jan 2027, later: Zach asked how it all works now and what is missing. Section added from the code; hauling at home found to be the largest gap. Guard and barrier taken for the first
  version ([[DD-7 People are stopped at a bridge or track by ordinary acts|DD-7]]).
- 2 Jan 2027, later: Zach asked about tracks at home and sleds. Section added: ground decides, no tracks at home at first, sleds from the start.
- 2 Jan 2027, later: Zach asked what roads should cost, whether there are levels, and for wear, risk and the land to matter. §2 rewritten: three levels, costs by land, wear by carts, trouble by
  condition. A plain half raised from 30 to 60 units.
- 2 Jan 2027, later: Zach: "surely sleds are slower". Yes: trips corrected by speed for sleds, carts and oxen.
- 2 Jan 2027, later: **Zach agreed** to hauling at home ([[DD-8 Moving heavy bulk inside a village|DD-8]]) and the roads ([[DD-9 Roads between places have levels|DD-9]]). He asked whether the sled is worth it and what else is: section added; the author now advises against the sled.
- 2 Jan 2027, later: Zach: physical things, not ways of using them ([[DD-10 Transport adds physical things only. How people share, hire or carry…|DD-10]]), and making can be what joins people. "Which means of transport" rewritten: the wheel, boats, lifting gear.
- 2 Jan 2027, later: Zach: wheels as a skill, kinds of wheel, other uses, and where tallow, hides and cord fit. "The wheel" added.
- 2 Jan 2027, later: Zach: is hide treated; more copper in a strong wheel; compare the other uses. Copper raised from studs (1) to a rim (2, or 8 for an ox cart) that can be melted down again; uses compared.
- 2 Jan 2027, later: Zach: how could a spinning wheel work? Worked out, and withdrawn from the first version: cord is made at 17 to 29 times what is used, and flax is never spun.
- 2 Jan 2027, later: **Zach settled the wheel** ([[DD-11 Wheels are made by one skill, in a small and a large size, plain…|DD-11]]), and asked why so much cord is made: a fallback that repeats, and being told that unused units are wasted.
- 2 Jan 2027, later: Zach asked whether the place list or an example causes the cord: the list does, for the village centre; and the cord comes from no stock.
- 2 Jan 2027, later: **Zach pinned the cord redesign** for the version after the overhaul ([[LD-5 Redesign cord|LD-5]]): gathered where it grows, from a stock. A fallback that stops at enough is left to people.
- 2 Jan 2027, later: **Zach pinned one list of actions** ([[LD-6 One list of actions|LD-6]]), beside the cord redesign. The three carts worked out; the reason against a one-ox cart withdrawn ([[QD-14 Whether one ox can pull the ox cart alone with a smaller load, 200 kg…|QD-14]] asks).
- 2 Jan 2027, later: **Zach: one ox can pull alone** ([[DD-12 One ox can pull the ox cart alone with a smaller load|DD-12]]). Hauling at home and the barrow wait ([[LD-7 Hauling heavy bulk at home|LD-7]]).

## Sources

`docs/review/37_growth/02zzzr_transport/README.md`; 02g §3; river_and_water.md (the weir, the mill's gap); [[L-5 Building on landmarks|L-5]], [[L-34 Works on the land's physical facts wait for the landscape generator|L-34]], [[L-38 Travel by water|L-38]], [[L-53 Transport and traders, built out|L-53]], [[L-125 Brief 5's fen and boats half (pack K4's rest)|L-125]]; [[W-92 Boats, barrels and the cooper|W-92]].
