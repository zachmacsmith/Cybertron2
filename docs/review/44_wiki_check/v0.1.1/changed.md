# Changelog

Version 0.1.1 made births, farming and hunting easier than in 0.1.0, and fixed seven faults. World 2 was played on it. Worlds 1 and 3 were played on 0.1.0.

**Comparing worlds.** Models are always compared with others in the same world, so every model in a comparison had the same rules. The benchmark, Society Eval v0.1, then averages over all three worlds, and so over both versions. Its ceiling is worked out from each world's own birth chances. It takes no account of food, so easier food in World 2 can lift every model's score there.

## Numbers changed

| What | 0.1.0 | 0.1.1 |
|---|---|---|
| Chance of a child in a night, one unit of work each | 31% | 57% |
| Chance of a child in a night, three units each | 62% | 86% |
| Harvest from a plot of grain, unbroken ground | 48 kg | 64 kg |
| Harvest from a plot of grain, broken ground | 72 kg | 88 kg |
| Most that weeding adds | 50% | 100% |
| Ripe crop lost each day after two days | 25% | 20% |
| Extra harvest from a master farmer | 20% | 35% |
| Best soil that dung can reach, against average | 1.15 | 1.3 |
| Wild food gathered for the same work | 1 | 1.5 times |
| Chance of meeting animals on a hunt | 1 | about 1.4 times |
| Chance of a kill, ordinary hunting | 1 | 1.6 times |
| Fish taken by a first weir | 30% | 20% |
| Lightly smoked fish or meat, nights until half is gone | 2.4 | 3.1 |
| Calves born for each cow in a year | 0.7 | 0.8 |
| Cattle killed by plague once ill | 45% | 30% |
| Sudden illness from rats, at a typical home | about 2 to 3 times | about 1.3 times |

## Rules changed

- Everyone starts out knowing every household, where it lives and which people it belongs to.
- A child born in the run knows the households its mother knew.
- When a household dies out, what it held is free for anyone to claim.
- The list of acts says how much a person can carry, and what a basket or handcart adds.
- A world can give household heads one model and everyone else another. In World 2 only the heads are played by the model being compared, and everyone else is Haiku 5.5.

## Faults fixed

- **Children born in a run grow up without a goal.** They are now given their mother's.
- **Ploughing a sown field destroys the crop.** Bare ground is now broken first, and a growing crop only when asked.
- **Rats cause sudden illness at full strength in every home.** The scale now fits the number of rats these worlds have.
- **Claiming someone's house or herd gives full rights to it.** It now gives none while they hold it.
- **Hungry people are not told a household rule kept the food back.** The rule is now named.
- **A rule to keep some food back keeps too much.** It now counts all kinds together.
- **Overloaded travellers can never set out.** They can now put things down and leave that day.
