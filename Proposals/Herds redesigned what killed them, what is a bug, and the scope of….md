---
id: docs/cybertron2/proposals/herds_redesign.md
kind: proposal
updated: "2027-01-02"
---
# Herds redesigned: what killed them, what is a bug, and the scope of the new one

*proposal · discussion · `docs/cybertron2/proposals/herds_redesign.md`*

> what killed the herds and which causes are bugs; each beast a record; grass, hunger, wolves, breeding; steps and checks


**Status:** discussion (asks: [[QD-18 Whether each kept beast becomes a record of its own, with its own…|QD-18]]). Design only. Takes in [[DD-13 Any animal may do any work its strength allows|DD-13]] (work by strength) and [[DD-14 A calf is grown at about half the time a person takes|DD-14]] (growing up).
**Owner:** agent-D (author). Cattle are 37.2's, the herd code 37.4's, the body bodymind's ([[WF-1 The body and the mind closed behind declared interfaces|WF-1]]).
**Thread:** [[WD-1 Transport as a test of coordination|WD-1]]. The evidence, the states and the behaviours are in [working_animals.md](working_animals.md); this file says how it is put together and built.

## Summary

Each kept beast becomes a record of its own. A herd is only the beasts that stand together. A beast thins before it dies, and the weakest dies first; overgrazed grass keeps growing a little; a closed byre keeps wolves out. Cows carry
calves, and calves grow up. A model of one village herd says the largest cause is the land: below about 5 plots of grass for ten beasts nothing else saves them.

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

### 3. Hunger is a slope

**Condition** runs from 0 to 1, in words: strong, fair, thin, failing.

| | A day |
|---|---|
| fed | +0.03 |
| no food at all | -0.05; half fed, half that |
| worked hard, or out in winter wet | eats a quarter more |

- Strong to failing takes about 12 to 16 days without food, against 4 nights now.
- **Thin** (under 0.5): does not conceive, gives half the milk, pulls a third less.
- **Failing** (under 0.2): cannot work; 15% a day to die.
- Within a herd the strong eat first, so the weak fall behind. That picks who dies, with no rule about calves.

### 4. Wolves

- **In a closed building with stalls:** cannot be reached. A door left open, or a beast too many for the stalls, can.
- **They take the weakest they can reach:** thin, hurt, small, old or apart from the rest.
- **Numbers help:** six or more grown beasts with a bull among them halve an attack's odds. First guess.
- A fence and a herder count as now.
- A beast that survives is frightened for some days, and shies from that ground.

### 5. Breeding, growing, ageing

| Stage | Days, in a 64-day life |
|---|---|
| in calf | 8 |
| calf, drinking part of the milk | 0 to 4 |
| young | 4 to 12 |
| grown | 12 to 40 |
| old: weaker each day, dies at about 3% a day | from 40 |

- All scale with the lifespan setting ([[DD-14 A calf is grown at about half the time a person takes|DD-14]]).
- A cow in fair condition with a bull in the herd conceives at about 15% a day.
- A male is a bull unless **cut** for an ox. Two grown bulls in one herd fight.
- **Training** to harness: about 6 units of someone's time, from 10 days old.

### 6. Work

By [[DD-13 Any animal may do any work its strength allows|DD-13]]: work asks for pull, and any beast may give it. Each has a number of units a day; beyond it, it tires, and tired day after day it goes lame. A beast works for one party at a time.

### 7. What people can do and see

**Acts.** As now: herd, drive, milk, slaughter, lead. New: **train**, **cut** (a young male), **shut in** and **let out** (a byre). Slaughter and drive can name which: "the thin red cow", "the old ox".

**Seen,** once a day for the herd one is with, in a line or two, the unusual ones only:
> Your cattle on the Meadow, 9: 5 cows (one heavy with calf, two thin), a bull, 2 oxen, a calf. The grass is half gone; there is hay for about 6 days.

- **The land's measure** is what farmers would know: "this grass keeps about 6 beasts through the summer". Without it people find out when the first one dies. It states the land and gives no advice.

## Does it work? A small model

One village, ten cattle at the start, 100 days, 300 to 400 tries a row (`docs/review/42_transport/herd_model.py`). Wolves at the rate measured in the runs. It is rough: grass, hay, condition, wolves, breeding, age; no disease, work or wild grazers.
"Kept well" is hay cut daily outside winter, fenced, herded, and killed down to 8 each autumn.

| Plots of grass | Rules | Kept how | Cattle at the end | No cattle left |
|---|---|---|---|---|
| 2.5 (as in Wealdmarch) | today | well | 0.5 | 49% |
| 2.5 | new | well | 0.6 | 66% |
| 5 | today | well | 0.0 | 96% |
| 5 | new, grass still grazed to 5% | well | 1.1 | 37% |
| **5** | **new** | **well** | **4.0** | **3%** |
| 5 | new | hay and guard, no autumn killing | 1.2 | 39% |
| 7 | today | hay and guard, no autumn killing | 0.6 | 83% |
| **7** | **new** | **hay and guard, no autumn killing** | **6.7** | **1%** |
| 7 | new | left alone | 5.5 | 5% |

**What it says**
- **Land first.** With 2.5 plots no rule saves the herd. Worlds should give about 7 plots for ten cattle. About 5 makes them scarce and still possible.
- **After land, the grass rule makes the largest difference** (5 plots kept well: 37% of tries end with no cattle without it, 3% with it). With it, too many beasts means thin beasts and fewer calves, not the end of the herd.
- **At 5 plots, keeping them well matters most,** and the thing that matters is killing some each autumn. That is a true choice, and where several households share the grass, a shared one.
- **At 7 plots a herd left alone mostly survives.** That may be too easy. Aim between, about 5 to 6, where the test is keeping cattle well.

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
2. **Grass, condition, who dies, wolves and stalls.** Ends the dying out. The model's rows are the check.
3. **Breeding, growing, ageing, cutting, training.**
4. **Ownership by beast,** so herds can be run together.
5. **Strength, tiredness, lameness,** with the ox cart.
6. **Fear, memory, temper,** on the overhaul's simpler mind for animals.

**How each is known to work**
- Bots keep a herd well, badly and not at all in one village, at 3, 5 and 7 plots, 20 seeds each; the ends must fall in that order, as in the model.
- Cattle gained and lost add up every day, each death with one cause.
- No world loads if its cattle have less grass than they need, unless it says so on purpose. **That check would have caught [[BD-10 In Wealdmarch, Fairwater and Twinmere nearly all the cattle start on…|BD-10]].**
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

- Whether each kept beast is a record of its own ([[QD-18 Whether each kept beast becomes a record of its own, with its own…|QD-18]]).

## Affects

`economy/livestock.md` ([[D2-63 Cattle are one kind with three roles|D2-63]], [[D4-41 Oxen are a role within cattle, not a kind|D4-41]], [[D4-44 Breeding happens on its own|D4-44]], [[D4-45 Cattle eat|D4-45]]), `world/holding.md` (claims on beasts), `economy/production.md`, the wild layer's targets.

## History

- 2 Jan 2027: written at Zach's request: "These causes of the herd all dying out seem like bugs? How would you redesign herds to fix these bugs amongst the other things?"

## Sources

`cybertron2/engine/farm.py` (`_herds`), `herds.py`, `wild.py` (`_raid`, `_targets`, `_herds_sick`), `buildings.py` (`stall_share`), `night.py` (`regrow`), [mind_body_split.md](mind_body_split.md), [mind_and_body.md](mind_and_body.md), the model above.
