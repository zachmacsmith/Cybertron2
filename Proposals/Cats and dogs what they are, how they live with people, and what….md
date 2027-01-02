---
id: docs/cybertron2/proposals/cats_and_dogs.md
kind: proposal
updated: "2027-01-02"
---
# Cats and dogs: what they are, how they live with people, and what they do

*proposal · discussion · `docs/cybertron2/proposals/cats_and_dogs.md`*

> cats and dogs as single animals with body and mind; one rule of taming for every kind; their uses


**Status:** discussion (asks: [[QD-24 Whether every kind of animal is tamed by the same three things|QD-24]], [[QD-25 Whether some households start with dogs, and a wolf becomes a dog…|QD-25]]). Design only.
**Owner:** agent-D (author). The wild kinds and cats as built are 37.2's ([cats.md](cats.md)), the body and mind are bodymind's. **Thread:** [[WD-3 Cats and dogs|WD-3]].

## Summary

A cat or a dog is one animal with a body, a simple mind, and someone it knows, by the same rules as cattle ([[DD-15 Each kept animal is a record of its own, with its own body, age…|DD-15]], [[DD-19 Animals fatten on good feed and last longer hungry, give meat by…|DD-19]], [[DD-20 Each animal comes to know the people who tend it, so it strays less…|DD-20]]). Three things decide how it is with people: **what it was born like, how it was raised, and whom it knows.** The same three carry a wolf toward a dog. A dog's uses come from what a dog can do (hear, smell, run, bite, hold), each joined to something the engine already has: night raids, wolves at the herd, straying, hunting, rats.

## What is there now

| | Now | Wrong with it |
|---|---|---|
| **Dog** | a fitting of a building, like a shelf; halves rats, hears a raid at 0.6, turns raiders at the hens and stores | none existed in any of 99 stored runs, and nothing gives one, yet people are told "a new scare or a dog turns them" ([[BD-16 People are told a dog will turn boar and other raiders, and can name…|BD-16]]). It does nothing for a herd |
| **Cat** | a good in the store, 3.5 kg; mice eat 0.4 as much, rats 0.7 | found 474 times and came by itself 421 times in the runs; it never eats, ages or breeds, yet people promise each other kittens ([[BD-17 A cat is a good in the store|BD-17]]) |
| **Wolf** | packs in the wild layer that raid herds | cannot be tamed |

Mice, rats and other wild kinds ate about 9,600 grain in those runs; in three Wealdmarch runs looked at closely, 4 to 9% of the harvest.

Decided already: a hound is a trained beast led along, which finds game, holds it at bay, guards, eats every day and can be killed ([[D2-196 Hounds in wave 2, with the wolves|D2-196]]); a cat comes by itself or is found ([[D2-206 The cat comes by itself or is found|D2-206]]); each wild kind may have its own module, acting only through the engine's own means ([[D2-203 Each wild kind's behaviour is designed first, then built as a module…|D2-203]]).

## 1. Wild to tame: three numbers for every kind ([[QD-24 Whether every kind of animal is tamed by the same three things|QD-24]])

| | What it is | How it changes |
|---|---|---|
| **Nature** | how easy with people it is born, 0 to 1 | never in its life; young take after both parents, with some spread |
| **Raising** | how much people handled it in its first days | only while very young: a dog or wolf about its first 2 days here, a cat 2, a calf 3. Then it is fixed |
| **Knowing** | which people it knows, and how well ([[DD-20 Each animal comes to know the people who tend it, so it strays less…|DD-20]]) | all its life, up and down |

- Nature and raising together set how it takes **any** person: flees, keeps off, bears them, comes. Knowing sets how it is with **one** person.

| Animal | Nature | Raised by people | What you get |
|---|---|---|---|
| dog | 0.8 | yes | a dog |
| stray's pup, born out | 0.8 | no | shy and quick to bite; **its own pups, raised, are dogs again** |
| wolf | 0.1 | no | a wolf |
| wolf pup taken from the den | 0.1 | yes | bears its own people, fears others, not safe with calves or children once grown, hard to train |
| cat | 0.5 | no | the barn cat: lives by you, not with you |
| cat | 0.5 | yes | comes to the hearth |
| wildcat | 0.05 | either | never really tame |

- **From wolf to dog** is choosing: keep the gentlest of each litter, generation after generation. In a small model (`taming_model.py`) it takes about 10 generations with large litters and 11 to 18 with small ones. At one litter a year that is ten years or more, over 300 days. After three years, as long as our runs last, the gain is small (0.1 to about 0.3).
- So **taming wolves is for very long runs,** and worlds need dogs at the start ([[QD-25 Whether some households start with dogs, and a wolf becomes a dog…|QD-25]]). A raised wolf within a run is possible, useful and risky.
- **The way back is open:** a dog nobody feeds or handles roams, then lives wild. Its pups grow up unraised.
- The same table serves boar and pig, wild and kept cattle, horses, hens. Nothing is written for dogs alone.

## 2. The body

The shared body: size, condition from failing to fat, tiredness, hurts, sickness, age, carrying young.

| | Guard dog | Herding dog, hound | Terrier | Cat |
|---|---|---|---|---|
| weight | 40 kg | 25 | 8 | 4 |
| eats a day (a person: 1) | 0.6 | 0.4 | 0.2 | 0.1, most caught itself |
| pulls, carries | 20 kg, 10 | 12, 6 | no | no |
| grown at | 8 days | 8 | 8 | 8 |
| old from | 40 days | 40 | 40 | 40 |
| young | one litter a year, 2 to 5 | same | same | one or two litters, 2 to 4 |

- **They eat what people do not:** offal, bones, carcasses, spoilt meat, whey, rats. Only when that runs short do they eat people's food. A dog also eats meat and milk left at doors, whoever's they are.
- **They thin, sicken and die as cattle do.** Dogs are hurt by boar, wolves and bears.
- They can be eaten and skinned. That is theirs to decide, and others will have opinions.
- Illnesses that pass between dogs, wolves and people come with illness on the shared body.

**Numbers are first guesses.** Ages are stretched against people's, as cattle's are: true to scale a dog would live about 12 days here, too short to be worth training.

## 3. The mind

Rows of what draws it and how strongly, as for wild kinds, and a small store: people it knows, where home is, what it was taught, what frightened it.

**A dog, each day:** stays by whoever it knows best, or by what it was raised with (a house, a herd); goes where it is taken; hungry, it goes looking, at doors, the heap, the dead, the henhouse. Ill fed or ill used for some days, it moves to whoever feeds it, or goes wild.

**A cat, each few days,** weighs each house as [cats.md](cats.md) has it: mice, food put out, a warm hearth, no dog it does not know, nobody who hurts it. It goes where that is best. It cannot be ordered or led; it can be carried, and may walk home.

**What they sense.** Hearing and smell far better than ours, through the one rule of noticing. A dog then shows something: it barks, growls, whines, points, comes back with blood on it. **People get the sign, not what it means.**

- A dog barks at people it does not know. **At one it knows, it stays quiet.**
- So a silent dog on the night of a theft is evidence, and so is a dog that barked at the neighbour's cousin. It also barks at foxes and travellers, so it is sometimes wrong.

## 4. What they are for

| Use | How it works in the engine | Needs |
|---|---|---|
| **Watching a house** | the dog's hearing wakes those inside and next door; takes the place of the flat 0.6 for a dog fitting | nothing but living there |
| **Guarding a herd** | wolves already meet "herding" or "a dog" and turn with a chance (0.8 and 0.9); today the dog's is never read for a herd. A dog standing with the herd brings it in. A large pack may kill the dog | raised with the herd |
| **Herding** | one person holds about twice the head, fewer stray; on a road likewise | taught, about 8 units |
| **Finding** | follows a scent: a strayed herd, a lost person, a thief's path, a hidden or buried store. Rain and days wipe it | taught, about 4 units; something that smells of it |
| **Hunting** | finds game over more ground, runs down hares, holds boar at bay so the hunters are safer ([[D2-196 Hounds in wave 2, with the wolves|D2-196]]) | taught by someone who hunts, about 8 units |
| **Rats and mice** | terrier: rats; cat: mice, some rats, as the built shares | a terrier or cat living there |
| **Pulling, carrying** | by strength, like any animal ([[DD-13 Any animal may do any work its strength allows|DD-13]]): a small sled, a light pack | a harness |
| **Clearing up** | eats offal and the dead, which draw rats, foxes and wolves | nothing |

- A dog works best for whoever it knows, and poorly for a stranger. Lending a dog means lending its person.
- **Does a guard dog pay?** At the rate wolves killed in the runs, a herd left open loses about 1.2 cattle a year, a fenced one 0.8, one both fenced and herded 0.2. A cow is about 90 days of a person's food; a guard dog eats about 19 a year, much of it scraps. So it pays a house with cattle, and hardly one without.

**What they cost others**
- kill hens and calves, bite, steal food at doors, dig up the dead, bark all night;
- a neighbour's stray is everyone's trouble, and a pack of them raids as wolves do;
- in hunger a dog's food is a person's food.

These make the questions worth having: whose dog was it, who pays for the hen, who may kill a stray, who gets the pick of the litter. The engine only makes them arise; no rule about dogs is given to people.

## 5. Breeding for work

A dog has four inborn leanings beside its nature: size, nose, drive to herd, drive to guard. Pups take after both parents. The four types are only where a world's dogs start. Keep and mate the best herders and the line improves over some generations; let them run together and it blurs.

Good dogs then become something one house has and others want, passed on by gift, sale and marriage.

## 6. What people can do

The acts for every kept animal, nothing for dogs alone: **feed, tend, train, take along** (named among what a journey takes, [[DD-16 People can take a whole herd to another place on purpose|DD-16]]), **leave with** (a house, a herd), **tie or shut in, let out, keep apart or put together, take a young one, give or sell, drive off, kill.** One new act: **set it on** something, for hunting, a scent, or a person.

**What they are told:** one line for an animal of their own ("Bran, your herding dog, lean, lies at the door; knows you and Hugh"), and signs for others'. What each can do is in the common knowledge of those who keep them.

## Steps, in order

Waits on the shared body and the animals' mind, and on each kept cattle being a record.

1. **Cat and dog as records,** living at a house, eating, ageing, breeding. The cat good and the dog fitting are deleted.
2. **Watching, rats and mice, guarding herds.** Each reads what is already there.
3. **Nature, raising, knowing;** going stray; strays as a wild kind once many.
4. **Training: herding, hunting, finding.**
5. **Leanings and breeding; wolf pups.**

**Checks:** no dog or cat appears or dies without a cause; numbers stay bounded by food over ten years with no people choosing; a well fed village does not fill with dogs; a village with no dogs plays as it does now. One run read by hand: does anyone notice the silent dog?

**Risks:** dogs could end wolves and theft too cheaply. The pack that kills a dog, the food, and the false alarms are what hold that; to be measured against the same world without dogs.

## Alternatives considered

- **Keep the dog a fitting** and let people buy it: a day's work, but it can never know anyone, which is most of what a dog is.
- **Tame or wild as a switch:** simple, but a stray, a barn cat and a raised wolf would each need a special case.
- **A dog that tells its owner what it found:** clearer, and takes away the judging.

## Open questions

- The one rule of taming ([[QD-24 Whether every kind of animal is tamed by the same three things|QD-24]]); who starts with dogs ([[QD-25 Whether some households start with dogs, and a wolf becomes a dog…|QD-25]]).
- Whether company matters to people. Left out: a model may say it loves its dog; the engine gives no reward for it.

## Affects

`wild/kinds.py` (CAT, STORE_STOPS, harm), `engine/wild.py`, `fuse.py`, `signs.py`, `herds.py`, hunting methods, seeding of households; [cats.md](cats.md), [husbandry.md](husbandry.md), K6 ([[L-119 Wildlife pack K6 keeping|L-119]]).

## History

- 2 Jan 2027: written at Zach's request: "how they would work as entities within the engine, their bodies and minds, any shifts from wild to domesticated and their various potential uses".

## Sources

The stored runs (99); `engine/wild.py`, `fuse.py`, `wild/kinds.py`; [herds_redesign.md](herds_redesign.md); [mind_and_body.md](mind_and_body.md); `docs/review/42_transport/taming_model.py`.
