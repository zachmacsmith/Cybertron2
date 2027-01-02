---
id: docs/cybertron2/proposals/working_animals.md
kind: proposal
updated: "2027-01-02"
---
# Working animals: any beast does any work its strength allows

*proposal · discussion · `docs/cybertron2/proposals/working_animals.md`*

> any beast does any work its strength allows; tiring by the shared body, balking by the animal's mind


**Status:** discussion (asks: [[QD-15 Whether any animal may do any work its strength allows, so that a cow…|QD-15]]). Design only.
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

Both faults matter more than the new table: without them fixed, beasts cost nothing to use and cannot be bred for work.

## Alternatives considered

- **Keep oxen only.** Simple, and keeps oxen scarce; but it is not how cattle are, and each new animal needs its own rules.
- **A "tame" score alone, without tiredness.** Then a strong animal has no cost in use.

## Open questions

- Whether any animal may do any work its strength allows ([[QD-15 Whether any animal may do any work its strength allows, so that a cow…|QD-15]]).
- Whether beasts are followed one by one or as a count in a herd, as now. Tiredness and habit need at least the working ones to be single animals: for the overhaul.

## Affects

`economy/livestock.md` ([[D2-18 Cattle on the farm|D2-18]], [[D2-63 Cattle are one kind with three roles|D2-63]], [[D4-41 Oxen are a role within cattle, not a kind|D4-41]]), `economy/production.md` (the plough), `economy/transport.md` (the pack ox [[D2-136 The pack ox|D2-136]], the cart [[D2-135 Carrying capacities (OPEN C-1)|D2-135]]).

## History

- 2 Jan 2027: written after Zach asked for it.

## Sources

`cybertron2/engine/data.py` (`plough`, `mill`, `cattle`), `cybertron2/engine/farm.py` (`usable_herds`, births), `docs/review/37_growth/02o_livestock.md`, Wealdmarch runs 10 and 12.
