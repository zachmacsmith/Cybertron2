---
id: docs/cybertron2/proposals/working_animals.md
kind: proposal
updated: "2027-01-02"
---
# Cattle and other working animals: their work, states, behaviour and breeding

*proposal · partly accepted: DD-13, DD-14 · `docs/cybertron2/proposals/working_animals.md`*

> any beast does any work its strength allows; cattle's states, behaviour and breeding; how the herds died in the runs


**Status:** partly accepted: [[DD-13 Any animal may do any work its strength allows|DD-13]] (any animal may do any work its strength allows), [[DD-14 A calf is grown at about half the time a person takes|DD-14]] (calves grown in about half a person's time). States, behaviour and breeding are discussion. Design only.
**Owner:** agent-D (author). Cattle and their numbers are 37.2's; the herd code is 37.4's; the shared body is the overhaul's.
**Thread:** [[WD-1 Transport as a test of coordination|WD-1]]. Builds on [moving_goods.md](moving_goods.md) (the three carts) and [mind_and_body.md](mind_and_body.md) §8 (animals share the body system and have a simpler mind).

## Summary

Work that needs a beast asks for an amount of pull or back, not for "an ox". Each kind and role of animal has a few numbers: how hard it pulls, what it carries, how long before it tires, how calm it is, what it eats. So a cow can pull a
cart, worse than an ox, and a horse or donkey added later needs only its numbers.

## The proposal

**1. Work asks for strength.** An ox pulls 1.

| Work | Pull it needs | With less |
|---|---|---|
| cart | load is 200 kg for 1; a second beast adds 150 | a smaller load |
| plough, light soil | 1 | cannot |
| plough, heavy clay | 2 | cannot |
| turning a mill | 1 | slower |
| sled, towing a boat | as the load | a smaller load |
| a load on the back | its own number, not pull | |

A plough pulled with more than it needs goes faster, up to twice: today's rate is a pair's. One beast on light soil would do half.

**2. What each animal is like.** First guesses, to calibrate. Only cattle exist now; the others show that the rows hold them.

| | Pull | On its back | Works before it tires | Calm, once trained | The cost of using it |
|---|---|---|---|---|---|
| **Ox** | 1 | 100 kg | 4 units a day | very | keeping it: it gives no milk or calves |
| **Cow** | 0.6 | 60 kg | 2 | fairly | less milk that day; none while heavy with calf |
| **Bull** | 1.1 | 100 kg | 3 | poorly: may bolt or gore | the herd's breeding, if it is hurt |
| **Calf** | no | no | | | |
| **Donkey** (later) | 0.4 | 70 kg | 4 | fairly; balks | little: eats poor grass |
| **Horse** (later) | 1.2 | 100 kg, or a rider | 4, and walks faster | less | grain on working days |

Goats, sheep and dogs fit too, with small numbers. They need no rule of their own.

**3. Tiredness is the body's.** Animals share the people's body system (Zach, 2 Jan), so work, hunger, cold and wounds tire them by the same rules. Worked past its limit a beast is slower the next day; day after day it goes lame. Hard work
makes it eat more. A day on the road with a load is a day's work.

**4. Being difficult is the mind's.** An animal's mind is simple: what it is wary of and what it is used to.
- **Trained or not.** Any grown beast can be trained to harness: some days of a person's work (about 6 units for a steer, more for a cow or bull; 12 for a horse, review 02o). Untrained, it mostly refuses.
- **On a working day it may balk** (a unit lost), **bolt** (the load tips) or **kick or gore** (the handler is hurt). Odds for a day, trained: ox 1%, cow 3%, bull 15%. Higher when it is tired, hungry or frightened, lower with someone it knows.
- So who works a beast matters, by what the beast is used to, with no rule about whose it is.

**5. People are told in words,** as with anything they see: "the red cow is thin and limping"; "the bull pulls at his rope and will not stand".

## What happened to the cattle in the runs (2 Jan)

Read from the stored changes of 73 runs of 40 days or more that had cattle. Deaths are from the carcasses in all stored runs.

| | At the start | At the end |
|---|---|---|
| cattle, all 73 runs | 1,025 | 173 |
| oxen among them | 302 | 46 |
| runs of 89 days or more left with no cattle at all | | 25 of 35 |

| How they died | Number |
|---|---|
| starved | 399 |
| killed by wolves | 220 |
| slaughtered by people (the 73 runs) | 254 |
| cattle disease (murrain) | 70 |
| on a road, strayed | 24 |

Births in the 73 runs: 159.

**1. In three worlds the herds could not have lived** ([[BD-10 In Wealdmarch, Fairwater and Twinmere nearly all the cattle start on…|BD-10]]). In Wealdmarch, Fairwater and Twinmere the herds start on "the Common", which those worlds hold as ploughland: "a garden field, dug and fenced with hurdles". No grass grows on
ploughland. What is left, a meadow and a fen, feeds about 5 head, and 10 stand there. A herd of 10 needs about 7 plots of grass for grazing and winter hay; it has 2.5. In these 22 runs 321 starved, of 516; the first often by day 5 or 6, in spring.
Where the commons are pasture (51 runs, 509 head) 57 starved. The likely cause is the rule that every household gets a garden field (`bicultural_world_3.md`): the herders' was laid over the common. The script that did it was not found.
Wild grazers eat the same grass, so the real margin is smaller still.

People saw it and worked at it: they moved the herd from parcel to parcel, cut hay, walked a day to fetch more, asked neighbours, slaughtered a beast before hunger took it. They could not win. Some also sowed the common, since it was a field.

**2. Wolves take most of the rest, in winter.** Kills for each 100 nights a herd spent so:

| In winter | Kills |
|---|---|
| open ground, nobody with them | 11.7 |
| fenced | 7.1 (98 nights, few) |
| open, herded that day | 3.8 |
| fenced and herded | 1.8 |

So guarding works, and people did it on under half the winter nights. But **stalls do not protect** ([[BD-11 Beasts shut in stalls are as open to wolves as beasts outside|BD-11]]), though people drove beasts to the byre to be safe; and no byre in Wealdmarch has stalls in it.

**3. The youngest always dies first.** Hunger and wolves both take a calf, then a cow, then an ox, then the bull. So a herd loses its future first, every time.

**4. The oxen plough, for their own house only.** In Wealdmarch 1,736 units of ploughing in 15 runs, all but 4 by the house that owns the team, 13 of them for someone else. Up to 16 units in one day in a village with one team. Against that, 9,721 units of
hoeing. Pack oxen were led on the road 16 times in all the runs, and the ox mill was hardly used. In runs 10 and 12 lending oxen comes up in 16 of 14,500 plans, mostly after a team was lost, and raising a calf for an ox in none: it cannot be done.

**What this means for results.** In the two-peoples worlds both peoples lost their herds alike, so comparing them still holds. But those runs say nothing about how people keep cattle, and every one of them has less milk, dung and ploughing than was meant.

## The states a beast can be in

From the shared body unless said. Numbers to calibrate.

| State | Comes from | What it does | What people see |
|---|---|---|---|
| **Condition** (strong, fair, thin, failing) | food over many days | sets strength, milk, calving, and the odds of dying | "ribs showing" |
| **Tired** | work, long roads, no rest | slower; then lame | "stands with its head down" |
| **Lame or hurt** | overwork, wolves, a fall | no work until healed; some never | "favours a foreleg" |
| **Sick** | exists: murrain | as now | as now |
| **Cold and wet** | winter outside, rain | eats more; loses condition | "coat staring" |
| **In calf** | breeding | eats more; no hard work near the end | "heavy with calf" |
| **In milk** | calving | milk falls with hunger and work | as now |
| **Age** (calf, young, grown, old) | days | strength and breeding by stage | words |
| **Trained**, and to whom (mind) | a person's time | will work; calmer with them | "comes to Alys's call" |
| **Frightened** (mind) | wolves, fire, dogs, blows | will not work, may break out | "wild-eyed, pressed to the fence" |

**Condition matters most.** Today a beast is perfectly well for three hungry nights and may die on the fourth. Instead it should thin day by day, losing milk and strength first, and die within a season (numbers in [herds_redesign.md](herds_redesign.md) §3). Then hunger is a slope people can act on.

## How they behave

**There already:** graze, wander to better food or a ripe crop, break out in the heat, come home at dusk to be milked, stray onto a road, eat straw and hay from the store.

**Worth adding, in this order:**
1. **The weakest dies first,** not the youngest by rule: thin, old, small or hurt.
2. **Bunch and face wolves.** A herd of ten with a bull is hard to take; two oxen alone are not. This gives a reason to run herds together.
3. **Remember.** They go back to where they fed well, shy from where a wolf struck, and know who feeds and drives them.
4. **Push through a fence when hungry,** more the hungrier.
5. **Stay by their calf.** A cow lets down less milk with the calf gone.
6. **Bulls** fight when two are kept together, and are dangerous to handle.

## Breeding and growing up

**Now:** where a bull and fed cows share a parcel, a count builds up and a calf appears. No cow is in calf, calves never grow, nothing ages.

**Proposed:**
- **Conceiving** needs a bull with her, and a cow in fair condition. A thin cow does not conceive.
- **In calf** 4 days, once a year with the new grass ([herds_redesign.md](herds_redesign.md) §5); then a calf, and milk begins. The calf takes part of the milk until weaned at about 4 days.
- **Growing up:** grown at about 12 days. That is half the 24 days a person takes in a 64-day life ([[D2-153 The lifespan is a world setting that scales every part of a life|D2-153]]), and should move with that setting. On the food calendar, 32 days a year, a real cow would take 96 days, longer than most people live here.
- **A male calf** is left a bull or cut for an ox, by choice, and trained in about 6 units of someone's time.
- **Old** from about 64 days: weaker, then dies.
- **Inbreeding, colour and named lines:** not now.

**What it opens up:** replacing a lost ox takes about two weeks and somebody else's bull. Milk now or a calf, an ox or meat, feeding the herd through winter or killing some in autumn: each is a real choice.

**Faster growth has a cost:** herds can double within a year where grass allows, so pasture, not breeding, must be the limit.

## What to build first

Worked out in [herds_redesign.md](herds_redesign.md), which replaces this list.

1. Pasture that can feed the herds, in the worlds. Nothing else is worth testing before that.
2. Condition in place of the four-night rule; the weakest dies first; stalls that keep wolves out.
3. Growing up, in calf, training an ox.
4. Tiredness and lameness, with the cart.
5. Temper, fear and memory.

## Why

- Zach, 2 Jan: "Can we generalise different animals to doing things like pulling carts or [ploughing] etc some are just more suited to it so will get less tired or be less feisty etc?"
- **Cows do the work of households that own no oxen.** In the Wealdmarch runs four households had a pair each and nobody else had any; nine and eleven people ever ploughed.
- It poses real choices: milk or pull; the strong bull or the safe ox; work the beasts hard at sowing or keep them sound.
- One set of numbers replaces a rule for each animal.

**What it gives up.** Oxen stop being the only way to plough, so the households that hold them have less hold over the others. That is a real loss for any experiment built on few oxen, and such a world should then hold few cattle of any kind.

## What the engine does now

- Two works name oxen outright: `plough` (2) and `mill` (1). A pack ox is a row of its own.
- Oxen never tire and have no day's limit: one pair can plough for any number of people on one day ([[BD-9 Working beasts never tire and have no day's limit|BD-9]]).
- Calves never grow up, so no ox can be raised or trained, and a lost one is never replaced ([[BD-8 Calves never grow up|BD-8]]). The spec says the role changes by training or growing up ([[D4-41 Oxen are a role within cattle, not a kind|D4-41]]).
- No animal refuses work or hurts anyone by being worked.
- That calves do not grow was a choice made for runs of 20 to 30 days (review 02o). Runs are now about 100 days, so the reason is gone.

Both faults matter more than the new table: without them fixed, beasts cost nothing to use and cannot be bred for work.

## Alternatives considered

- **Keep oxen only.** Simple, and keeps oxen scarce; but it is not how cattle are, and each new animal needs its own rules.
- **A "tame" score alone, without tiredness.** Then a strong animal has no cost in use.

## Open questions

- Whether beasts are followed one by one or as a count in a herd, as now. Tiredness and habit need at least the working ones to be single animals: for the overhaul.

## Affects

`economy/livestock.md` ([[D2-18 Cattle on the farm|D2-18]], [[D2-63 Cattle are one kind with three roles|D2-63]], [[D4-41 Oxen are a role within cattle, not a kind|D4-41]]), `economy/production.md` (the plough), `economy/transport.md` (the pack ox [[D2-136 The pack ox|D2-136]], the cart [[D2-135 Carrying capacities (OPEN C-1)|D2-135]]).

## History

- 2 Jan 2027: accepted in part: [[DD-14 A calf is grown at about half the time a person takes|DD-14]] (A calf is grown at about half the time a person takes (about 12 days in a 64-day).
- 2 Jan 2027: accepted in part: [[DD-13 Any animal may do any work its strength allows|DD-13]] (Any animal may do any work its strength allows: work asks for an amount of pull ).
- 2 Jan 2027: written after Zach asked for it.
- 2 Jan 2027, later: **accepted in part** ([[DD-13 Any animal may do any work its strength allows|DD-13]]). Zach asked about states, behaviour and breeding, and for how cattle fared in the runs: both added.

## Sources

`cybertron2/engine/data.py` (`plough`, `mill`, `cattle`), `cybertron2/engine/farm.py` (`usable_herds`, births), `docs/review/37_growth/02o_livestock.md`, Wealdmarch runs 10 and 12.
