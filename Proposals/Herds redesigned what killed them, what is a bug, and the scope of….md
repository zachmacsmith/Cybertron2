---
id: docs/cybertron2/proposals/herds_redesign.md
kind: proposal
updated: "2027-01-02"
---
# Herds redesigned: what killed them, what is a bug, and the scope of the new one

*proposal · partly accepted: DD-15, DD-16 · `docs/cybertron2/proposals/herds_redesign.md`*

> what killed the herds and which causes are bugs; each beast a record; grass, hunger, wolves, breeding; steps and checks


**Status:** partly accepted: [[DD-15 Each kept animal is a record of its own, with its own body, age…|DD-15]] (each kept animal a record), [[DD-16 People can take a whole herd to another place on purpose|DD-16]] (whole herds taken to other places; winter grass feeds nothing). Asks: [[QD-20 Whether animals fatten on good feed, last longer hungry, give more…|QD-20]] (fattening, winter), [[QD-21 Whether each animal comes to know the people who tend it, so it…|QD-21]] (knowing people). Design only. Takes in [[DD-13 Any animal may do any work its strength allows|DD-13]] (work by strength) and [[DD-14 A calf is grown at about half the time a person takes|DD-14]] (growing up).
**Owner:** agent-D (author). Cattle are 37.2's, the herd code 37.4's, the body bodymind's ([[WF-1 The body and the mind closed behind declared interfaces|WF-1]]).
**Thread:** [[WD-1 Transport as a test of coordination|WD-1]]. The evidence, the states and the behaviours are in [working_animals.md](working_animals.md); this file says how it is put together and built.

## Summary

Each kept beast becomes a record of its own. A herd is only the beasts that stand together. A beast thins before it dies, and the weakest dies first; overgrazed grass keeps growing a little; a closed byre keeps wolves out. Cows carry
calves, and calves grow up. A model of one village herd says the largest cause is the land: a herd kept at home all year needs about 7 plots for ten cattle, and with less it must be taken to other grass (§2b).

## What killed them: bug or not

| Cause | What it is | Mended by |
|---|---|---|
| Commons held as ploughland ([[BD-10 In Wealdmarch, Fairwater and Twinmere nearly all the cattle start on…|BD-10]]) | **bug in three worlds** | new versions of them, when next run ([[LD-12 New versions of Wealdmarch, Fairwater and Twinmere with pasture…|LD-12]]) |
| Wolves ignore stalls ([[BD-11 Beasts shut in stalls are as open to wolves as beasts outside|BD-11]]) | **bug in the engine** | §4 |
| The youngest always dies first ([[BD-12 Hunger and wolves always take a calf first, then a cow, then an ox…|BD-12]]) | **a shortcut that does harm** | §3, §4 |
| Grass grazed to a twentieth hardly regrows; then no harm for three nights, then a death a night ([[BD-13 A herd can graze a pasture down to a twentieth, where it hardly…|BD-13]]) | **a shortcut that does harm** | §2, §3 |
| Calves never grow up ([[BD-8 Calves never grow up|BD-8]]) | a choice for 25-day runs, out of date | §5 |
| Oxen never tire ([[BD-9 Working beasts never tire and have no day's limit|BD-9]]) | never built | §6 |
| Wolves kill in winter | **working as meant:** herding and a fence cut it from 11.7 to 1.8 in 100 nights | nothing |
| Cattle disease, straying | working as meant | nothing |
| People keep more beasts than the grass feeds | **a real problem for people to solve,** as long as they can see it coming | §7 |

## The design

### 1. Each beast is a record; a herd is who stands together

| A beast has | A herd has |
|---|---|
| kind, sex, day born, whether it is a bull, a cow or an ox | where it stands, and where home is |
| its body: condition, tiredness, hurts, sickness, in calf, in milk | which beasts are in it |
| its mind: how well trained, whom it is used to, what frightened it | who is with it today |
| who claims it | nothing about ownership |

- **Why single beasts.** Tiredness, training, being in calf and being the weakest all belong to one animal. As counts, each would need counts of its own, as sickness has now (so many sick, so many immune). It also answers a difficulty the
  body's owner found: a herd does not fit the body's calls, one beast does. Worlds hold 9 to 24 cattle, so the cost is small.
- **Ownership moves from the herd to the beast.** Today two households' cattle cannot be one herd. Then they can run together, share a bull and a herder, and stand together against wolves, each beast still known as its owner's. The engine only
  lets them stand together; any common herd is people's own doing.
- **Wild herds stay counts.** Deer and the like number in the hundreds and nobody works one. A caught one becomes a record ([[L-119 Wildlife pack K6 keeping|L-119]], later).

### 2. Grass

- **What cannot be grazed rises from 5% to 15% of a pasture's best.** Roots and stubble are left, so a bare pasture still feeds a few.
- Growth is otherwise as now: about 2 grown beasts a plot while it stands half grown, almost none in winter.
- A calf eats half.
- Hay is cut from the same grass. That stays: hay and grazing compete.

### 2b. Taking the herd to other grass ([[QD-19 Whether whole herds can be taken to graze at other places, and winter…|QD-19]])

Zach, 2 Jan: could people take the herd to neighbouring fields, or "herding them through mountainous fields that are more lush", then bring them back after the season to slaughter some?

**The land is already there.** In every two-people world checked the grass by the village is short and a place one day off is nearly empty:

| World | Cattle in the main village | Plots of grass there | A day away |
|---|---|---|---|
| Wealdmarch | 10 | 2.5 | Westvale 75, Eastvale 77 |
| Fairwater | 10 | 2.5 to 3.5 | 73 |
| Twinmere | 10 | 2.2 to 2.5 | 73, and Longmere 28 |
| M5 (Highcairn) | 7 | 3.8 | Tarn 27, Highmoor 23 (high ground) |
| M1 (Fallowmere) | 11 | 7 | Southmead 72 |

**People planned exactly this, and could not do it ([[BD-14 A herd cannot be taken on the road on purpose|BD-14]]).**
- Fallowmere (M1, day 20): hay for 8 days, 11 needed; the family packs five nights' food to graze the herd at Southmead. Next day: "we can't lead the herd on the road without a harness". They kill a calf and talk of killing a second.
- Reedholme (Wealdmarch 5, day 16 to 18): the Cowherds pay 5 cheese to hire an ox and harness "to lead our herd to Eastvale". Leading moves one ox, never a herd, so the payment could not have bought what they wanted.
- Others fetched hay back from Eastvale by hand instead.

**What the engine does today:** `drive` moves a herd between parcels of one place (used about 1,750 times in 73 runs). Between places: one harnessed ox can be led, and a herd already loose on a road can be taken along if met. Nothing starts a whole herd on a road.

**The design**
- **A traveller names the beasts in what they take on setting off** ([[DD-16 People can take a whole herd to another place on purpose|DD-16]]; the same list as the load and the cart, [[DD-1 A journey names the load it takes|DD-1]]): `"take": {"grain": 8}, "with": ["handcart", "the Cowherd herd"]`. Beasts are not weighed as a load. Any number that are theirs to take. No harness: a harness is for pulling and packs. They go at a walking herd's pace, and graze where the road passes grass.
- About 10 head a drover on a road, as now decided ([[D2-128 Herd size and splitting|D2-128]]); past that some may break away.
- **They stay where they are taken,** with whoever stays by them. Unminded they wander, as at home. A rough shelter, food and fire for the herders are the ordinary ones.
- **Milk is made where the cows are.** It spoils on the way home, so the herders make cheese there or drink it.
- **In winter grass feeds nothing:** it is dead or under snow. Today it can be grazed all winter, so a herd brought home to rested grass needs no hay at all. With this, the summer away frees the home meadow, and hay cut there carries the winter.
- **High ground** differs in season, not in being richer: it greens later, grows hard from late spring to early autumn, and is shut by snow from late autumn. Today height changes nothing about grass.

**In the model** (away from day 4 to day 24 of each year, ten plots of far grass, one or more herders with them, brought home and killed down in autumn, nothing to graze in winter; `herd_away_model.py`):

| Plots at home | Hay cut a day outside winter | Kept through winter | Cattle at the end | None left |
|---|---|---|---|---|
| 4 | none | 8 | 0 | 96% |
| 4 | 1 unit of work | 8 | 4.0 | 2% |
| 4 | 2 | 8 | 6.6 | 0% |
| 2.5 | 2 | 8 | 6.6 | 0% |
| 4 | 3 | 12 | 10.3 | 0% |

- So the herd can also **grow**, which it cannot at home.
- **The price is people:** someone is away from the fields for about 20 days of 32, in the sowing and reaping seasons. Houses sharing one herder would save most of that, which is theirs to find.
- The model leaves out the road, the herders' food, wolves being worse out there, and wild beasts on the same grass, so it is too kind.

### 3. Hunger is a slope

**Condition** runs from 0 to 1, in words: strong, fair, thin, failing.

| | A day |
|---|---|
| fed | +0.05: thin to strong takes about a season |
| no food at all | -0.12; half fed, half that |
| worked hard, or out in winter wet | eats a quarter more |

- **It must fit the calendar** (Zach, 2 Jan, of a first draft at 12 to 16 days: "That is way too fair. It should match the length of season times"). A season is 8 days and a year 32. A real cow lives about two months without food, a sixth of a
  year, which is 5 to 6 days here.

| Food | First death | Half the herd dead |
|---|---|---|
| none | day 6 | day 8 |
| half of what they need | day 7 | day 10 |
| three quarters | day 9 | day 17 |
| today, anything under nine tenths | day 4 | about day 8, ten beasts |

- So a herd with nothing to eat in winter does not see it out, and one on half rations loses several. (If it can still graze in winter it may: see §2b.) Signs come from about day 2 ("ribs showing" at thin). What is gentler than today is only short rations: now 89% of the food counts as none.
- **Thin** (under 0.5): does not conceive, gives half the milk, pulls a third less.
- **Failing** (under 0.2): cannot work; 25% a day to die.
- Within a herd the strong eat first, so the weak fall behind. That picks who dies, with no rule about calves.

### 3b. Fattening, and winter ([[QD-20 Whether animals fatten on good feed, last longer hungry, give more…|QD-20]])

Zach, 2 Jan: would better feed "fatten them up over time up to some amount (which is visible in that they look fatter) which allows them to last a good amount longer without food as they skinny down (maybe [it should] also give more food?)". Yes to all, with one thing added to keep it a challenge.

- **Condition goes past strong, to fat.** A beast gets there only on **good** feed: grass that is more than half grown, or hay to spare. Bare pasture keeps it strong at best. About 12 days from strong to fat, so a summer and a bit. Moving a herd to fresher grass is what does it.
- **It looks it:** ribs showing, lean, in good flesh, sleek and fat.
- **Fat lasts longer without food:** first failing after about 9 days, against 7 from strong and 3 from thin.
- **It gives more:** meat and tallow go by condition, about 0.7 of today's when thin, 1 when strong, 1.25 when fat. Today a starving cow gives as much meat as a fat one. Feeding grain for meat must always lose food; a test holds that.
- **Added: winter out of doors takes half as much again.** A hungry beast in the open fails in 5 days if strong, 6 if fat; in stalls 7 and 9. Winter is 8 days.

**Why the last is needed.** On open grass with fattening but without it, a herd left wholly alone never died out (0 of 150 tries, about 10 head at the end). With it (`herd_fat_model.py`, grass without limit, 100 days, ten at the start):

| Kept how | Winter | Hay a day | Cattle at the end | None left |
|---|---|---|---|---|
| left alone, can fatten | open | none | 0 | 100% |
| fat, kept to 10 | open | 2 units | 2.9 | 7% |
| strong, kept to 10 | stalls | none | 0.1 | 94% |
| **fat**, kept to 10 | stalls | none | 6.3 | 0% |
| fat, kept to 10 | stalls | 2 units | 8.7 | 0% |
| fat, none killed | stalls | 2 units | 19.3 | 0% |

- So fattening in summer is a second way through winter, beside hay. It costs: the herd comes out thin, and thin cows do not calve that spring.
- And a well kept herd doubles in three years, which is the room to grow Zach asked for.
- **Kinds differ,** as rows: pigs fatten fastest and most, sheep and cattle slowly, horses little.

### 3c. Knowing people ([[QD-21 Whether each animal comes to know the people who tend it, so it…|QD-21]])

Zach, 2 Jan: should herds "recognise people that lead / feed them more often and be less likely to stray", show it, and let those people lead more; built up over time, and differing by kind?

- **Each beast keeps how well it knows a few people** (the five it knows best), from 0 to 1. It grows with herding, feeding, milking, leading and tending when sick, about 0.05 a day of it, most of the way in two or three weeks. It fades slowly apart, and drops sharply when a person hurts it or kills another in its sight.
- **This lives in the animal's mind, not its body.** The body says how it is; the simple mind what it knows and fears ([[LF-5 The mind as its own system, closed inside as the body is, with one…|LF-5]]). It is the same store as what frightened it.
- **What it does**

| | A stranger | Someone it knows well |
|---|---|---|
| head one person can take on a road | 10 | up to 20 |
| head one person can mind on pasture | 30 | up to 45 |
| straying when nobody is with it | as now | less, and it comes home oftener |
| work and milking | may balk, holds back milk | steady |
| being led off by a thief | follows slowly, lows | to the one it knows, easily |

- **A herd follows its leaders:** if the older cows know you, the rest come.
- **Signs:** "the red cow comes to you at the gate"; "they shy from you". They show only what the store holds, and never say what the animal feels.
- **Kinds differ,** as rows: dogs fastest and deepest, horses and cattle next, sheep know a shepherd as a flock, cats know who feeds them but do not follow.
- **Why it matters for people:** a herder becomes worth something that cannot be handed over in a day. Losing one, or hiring one, then counts.
- The numbers are first guesses.

### 4. Wolves

- **In a closed building with stalls:** cannot be reached. A door left open, or a beast too many for the stalls, can.
- **They take the weakest they can reach:** thin, hurt, small, old or apart from the rest.
- **Numbers help:** six or more grown beasts with a bull among them halve an attack's odds. First guess.
- A fence and a herder count as now.
- A beast that survives is frightened for some days, and shies from that ground.

### 5. Breeding, growing, ageing

Two clocks run here. Hunger, grass and breeding follow the **seasons**, 32 days a year. Growing and ageing follow a **life**, 64 days for a person. Zach asked whether these match: in the first draft they did not. A cow was in calf 8 days, twice
a woman's 4 in the same world.

| Stage | Days | Clock |
|---|---|---|
| a cow comes into season | spring to early summer, day 3 to day 12 of the year, and only in fair condition or better | seasons |
| in calf | 4, as a woman | life |
| calves | **at most once a year for each cow,** in late spring and early summer | seasons |
| calf, drinking part of the milk | 0 to 4 | life |
| young | 4 to 12 | life ([[DD-14 A calf is grown at about half the time a person takes|DD-14]]) |
| grown | from 12 | life |
| old: dies at about 3% a day | from 64 | life |

- **Against today:** now a fed herd with a bull gets 0.6 calves a cow each year, in any season, drawn from the herd as a whole. Here it is for each cow, about 0.85 a year in the model. So it is faster, and calves grow up to breed in turn.
- **What the seasons then ask:** calves come with the new grass, are nearly grown when the leaves fall, and the hay is counted then: which are kept through the winter, and which are killed? A cow that wintered badly is not in fair condition
  by spring, and misses the year.
- A male is a bull unless **cut** for an ox. Two grown bulls in one herd fight.
- **Training** to harness: about 6 units of someone's time, from 10 days old.

### 5b. Disease

- **A disease is a condition of one body,** a beast's or a person's, by the same rules (the body is shared: [mind_and_body.md](mind_and_body.md)). It is caught, runs its course, weakens, and ends in death or in not catching it again.
- Each disease says which kinds can have it, so one could pass between beasts and people. It acts through the body's shared amounts ([[DF-2 A body's conditions affect each other through a few shared amounts|DF-2]]): a sick beast eats less and loses condition, and a thin one fares worse.
- **How it spreads stays with the world:** who stood or slept near whom.
- The murrain works today on counts in a herd. It stays as it is until the body is built, then becomes the first disease on it. Diseases of people follow on the same footing ([[L-9 Disease (mortality, the sick, immunity, nursing, a healer)|L-9]]).

### 6. Work

By [[DD-13 Any animal may do any work its strength allows|DD-13]]: work asks for pull, and any beast may give it. Each has a number of units a day; beyond it, it tires, and tired day after day it goes lame. A beast works for one party at a time.

### 7. What people can do and see

**Acts.** As now: herd, drive, milk, slaughter, lead. New: **train**, **cut** (a young male), **shut in** and **let out** (a byre). Slaughter and drive can name which: "the thin red cow", "the old ox".

**Seen,** once a day for the herd one is with, in a line or two, the unusual ones only:
> Your cattle on the Meadow, 9: 5 cows (one heavy with calf, two thin), a bull, 2 oxen, a calf. The grass is half gone; there is hay for about 6 days.

- **The land's measure** is what farmers would know: "this grass keeps about 6 beasts through the summer". Without it people find out when the first one dies. It states the land and gives no advice.

## Does it work? A small model

One village, ten cattle at the start, 100 days, 300 tries a row (`docs/review/42_transport/herd_model.py`). Wolves at the rate measured in the runs. It is rough: grass, hay, condition, wolves, breeding, age; no disease, work or wild grazers.
"Kept well" is hay cut daily outside winter, fenced, herded, and killed down each autumn to the number given.

| Plots of grass | Kept how | Cattle at the end | No cattle left |
|---|---|---|---|
| 2.5 (as in Wealdmarch) | well, 8 | 0.2 | 82% |
| 5 | well, 8 | 2.4 | 20% |
| 6 | well, 8 | 2.2 | 28% |
| 6 | well, 7 | 5.6 | 0% |
| **7** | **well, 8** | **6.6** | **0%** |
| 7 | hay and guard, no autumn killing | 3.9 | 10% |
| 7 | left alone | 2.8 | 26% |
| 8 | left alone | 2.9 | 24% |

**What it says**
- **These are herds that never leave the village.** With 2.5 plots at home nothing saves them there; taking them to other grass does (§2b).
- A herd that stays all year needs **about 7 plots for ten cattle**. Zach, 2 Jan, against giving less: villages need room to grow ([[DD-17 Villages have room to grow|DD-17]]). The open country round them gives it: [village_land.md](village_land.md). Kept well a herd holds; left alone it shrinks to a few. More grass hardly helps careless keepers, since the herd grows until it is short again.
- **Killing the right number each autumn decides it.** At 6 plots, keeping 7 through the winter is safe and keeping 8 loses most of them. Where households share the grass, that is a choice they must share.
- The first draft, with slow hunger, let a neglected herd live at 7 plots. This one does not.

## Scope: what changes

| Part | Now | Becomes |
|---|---|---|
| the record | counts in a herd (`world.py`) | a beast record and a herd of members |
| eating, hunger, births (`farm.py`, `_herds`) | by herd | by beast, through the body's calls |
| wandering, splitting, roads, pack ox (`herds.py`) | by herd | the same, moving members; a pack ox is any beast led |
| wolves and disease (`wild.py`) | count down a role | asks for the weakest in reach; disease is a condition of one body |
| milk, slaughter, plough, mill (`farm.py`, `verbs.py`) | by role | by beast and by strength |
| claims | on the herd | on the beast |
| signs and the day's page (`signs.py`, `perceive.py`, `prompt.py`) | counts | the line above |
| world files and the generator | `cows: 5` | the same short form, opened into beasts with ages when a world starts |
| pictures (`c2viz`) | counts | counts taken from the beasts |

About twenty files read herds today. The old counts go entirely ([[DR-1 Substitute, don't layer|DR-1]]).

## Steps, in order

1. **Beasts as records,** with nothing else changed: herds behave as now. Waits on the body's interface from the overhaul.
2. **Grass, condition, who dies, wolves and stalls, and taking a herd to another place.** Ends the dying out. The model's rows are the check.
3. **Breeding, growing, ageing, cutting, training.**
4. **Ownership by beast,** so herds can be run together.
5. **Strength, tiredness, lameness,** with the ox cart.
6. **Fear, memory, temper,** on the overhaul's simpler mind for animals.

**How each is known to work**
- Bots keep a herd well, badly and not at all in one village, at 3, 5 and 7 plots, 20 seeds each; the ends must fall in that order, as in the model.
- Cattle gained and lost add up every day, each death with one cause.
- No world loads if its cattle have less grass than they need, at home or within a day, unless it says so on purpose. **That check would have caught [[BD-10 In Wealdmarch, Fairwater and Twinmere nearly all the cattle start on…|BD-10]].**
- One short run with models, read by hand: did anyone see the thinning, and act on it in time?

## What it costs, and the risks

- **More to read each day** for those who keep cattle: two lines.
- **People may not kill beasts in autumn** and lose them slowly. That is a result, if they were told what the grass keeps.
- **Cattle become a better living** than before, which shifts how much households need the farmers. To check on the first world.
- **A common herd may never be made.** Nothing in the engine should push it.

## Alternatives considered

- **Mend the faults and keep counts.** Step 2's grass, condition (one number for the herd), stalls and wolves all work on counts, and would be quicker. But training, tiredness, age and ownership would each need counts, and it would be done twice.
- **Make wolves rarer.** They are the part that works.
- **Feed herds from a hidden store.** Hides the problem people should have.

## Open questions

- Fattening, meat by condition, and winter out of doors ([[QD-20 Whether animals fatten on good feed, last longer hungry, give more…|QD-20]]).
- Animals knowing people ([[QD-21 Whether each animal comes to know the people who tend it, so it…|QD-21]]).

## Affects

`economy/livestock.md` ([[D2-63 Cattle are one kind with three roles|D2-63]], [[D4-41 Oxen are a role within cattle, not a kind|D4-41]], [[D4-44 Breeding happens on its own|D4-44]], [[D4-45 Cattle eat|D4-45]]), `world/holding.md` (claims on beasts), `economy/production.md`, the wild layer's targets.

## History

- 2 Jan 2027: accepted in part: [[DD-20 Each animal comes to know the people who tend it, so it strays less…|DD-20]] (Each animal comes to know the people who tend it, so it strays less and one pers).
- 2 Jan 2027: accepted in part: [[DD-19 Animals fatten on good feed and last longer hungry, give meat by…|DD-19]] (Animals fatten on good feed and last longer hungry, give meat by their condition).
- 2 Jan 2027: accepted in part: [[DD-16 People can take a whole herd to another place on purpose|DD-16]] (People can take a whole herd to another place on purpose: animals are named amon).
- 2 Jan 2027: accepted in part: [[DD-15 Each kept animal is a record of its own, with its own body, age…|DD-15]] (Each kept animal is a record of its own, with its own body, age, training and ow).
- 2 Jan 2027, last: Zach decided [[DD-15 Each kept animal is a record of its own, with its own body, age…|DD-15]], [[DD-16 People can take a whole herd to another place on purpose|DD-16]] and [[DD-17 Villages have room to grow|DD-17]], and asked for fattening (§3b) and animals that know people (§3c). Leading a herd on purpose was never decided or built before: [[D2-127 Driving a found herd|D2-127]] covers only one found loose on a road, [[D2-128 Herd size and splitting|D2-128]] how many a drover holds.
- 2 Jan 2027, later still: Zach asked about taking herds to other grass. §2b added: families had planned it and could not ([[BD-14 A herd cannot be taken on the road on purpose|BD-14]]). This corrects "land first, nothing else saves them": that held only for herds that stay. The seasonal moves are [[L-36 Livestock kinds beyond cattle and herds moved with the seasons|L-36]], flagged 3 Nov.
- 2 Jan 2027, later: Zach: hunger far too slow, and is breeding matched to the seasons. Hunger now kills within a season; cows calve once a year with the new grass; a cow is in calf 4 days, as a woman; old from 64 days; 7 plots, not 5 to 6. Disease set out as a condition of the shared body.
- 2 Jan 2027: written at Zach's request: "These causes of the herd all dying out seem like bugs? How would you redesign herds to fix these bugs amongst the other things?"

## Sources

`cybertron2/engine/farm.py` (`_herds`), `herds.py`, `wild.py` (`_raid`, `_targets`, `_herds_sick`), `buildings.py` (`stall_share`), `night.py` (`regrow`), [mind_body_split.md](mind_body_split.md), [mind_and_body.md](mind_and_body.md), the model above.
