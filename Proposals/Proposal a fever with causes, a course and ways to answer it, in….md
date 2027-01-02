---
id: docs/cybertron2/proposals/fever.md
kind: proposal
updated: "2027-01-02"
---
# Proposal: a fever with causes, a course and ways to answer it, in place of the random deaths

*proposal · partly accepted: DF-4 (2 Jan) · `docs/cybertron2/proposals/fever.md`*

> a fever with causes, a course, signs and ways to answer it, in place of the random deaths


**Status:** partly accepted: that it is built, and in the overhaul ([[DF-4 The random death by fever is replaced by a real fever, built in the…|DF-4]]). Everything under "To design" is open.
**Owner:** the session on [[WF-1 The body and the mind closed behind declared interfaces|WF-1]]; item [[LF-9 A fever with causes, a course of some days, signs, and ways to answer…|LF-9]]. **Parent:** [[W-112 Priority thread b|W-112]].

## Summary

Zach, 2 Jan: "the test should be changing the chrrrwnt random chance of dying from fever to an actual internal fever with mechanisms etc as a test that I think
we'll just include in the overhaul since I had wanted to do it anyways. Where they can get sick, will be sick for a s few days with some things increasing the
chances of them getting better or much worse, and signs for both themselves and others in their different states and then maybe they die. Rather than just
randomly "x died in the night of fever". This also reintroduces the fact that I think most things should have some ways to respond to them or affect them rather
than being completely out of their control."

## What he decided

- A person can fall ill, is ill for a few days, and may die of it or recover.
- Some things make recovery likelier; some make it much worse.
- Each state has signs, for the sick person and for others.
- It replaces the random death; it is not added beside it.
- It is in the overhaul, an exception to [[DR-10 The next engine version is the overhaul, its bug fixes, and redesigns…|DR-10]].

## What it replaces (the overhaul branch, 115e6968d)

| Who | Today | Where |
|---|---|---|
| a child | 0.005 a night, x4 if unminded; "a fever" | `features/life/life.py` `_young` |
| an infant | 0.02 a night cared for, 0.08 not; more if hungry, cold or badly housed; "a fever", "hunger" or "neglect" | the same |
| an adult | 0.001 a night, times vermin's factor ([[D5-15 Vermin's sudden illness is scaled to the worlds' own rat densities|D5-15]]); "a sudden illness" | `_old_age`, `stores.illness` |

An elder's old age ([[D2-149 Old age is tuned to a chosen life expectancy under each health regime|D2-149]]) is not a fever and stays.

## To design

- **The states** and how long each lasts.
- **What gives it:** candidates already in the world: rats at the stores ([[D5-15 Vermin's sudden illness is scaled to the worlds' own rat densities|D5-15]]), a cold or wet night, hunger, nearness to someone ill.
- **What helps and harms:** candidates: rest, food, warmth and being nursed; working on, hunger and cold.
- **Nursing.** The care act takes only infants and children (`verbs._care`), so nobody can nurse a sick adult today.
- **How many die.** Lives are 32 days by default, a childhood 4, so a few days ill is a large part of a life. Whether deaths stay near today's rates is Zach's to say.
- **Catching it from each other, and immunity after.** Zach has not asked for either.
- **Infants:** whether a baby's nightly risk becomes this fever too, or only the part called a fever.

Limits that hold: a body's conditions affect each other through shared amounts ([[DF-2 A body's conditions affect each other through a few shared amounts|DF-2]]); felt lines to oneself, signs to others ([[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]]); no act or feeling the person did
not choose ([[D4-72 No sign asserts an act or a feeling the person did not choose|D4-72]]); signs by the guide (`guides/senses.md`).

## Read first

[[L-9 Disease (mortality, the sick, immunity, nursing, a healer)|L-9]] and [[Q-16 Disease mortality, the units of the sick, immunity, nursing, a healer|Q-16]] (disease), [[W-87 Health, fatigue and illness|W-87]] (health and rest), [[L-26 Care's effects beyond survival|L-26]] (care's effects), [[L-123 Wildlife pack K10 illness and the hidden|L-123]], [environment_catalogue.md](environment_catalogue.md) section 3, [wild_plants.md](wild_plants.md) (healing herbs), and
`features/wild/herd_sickness.py`, where herds already fall ill, show it, spread it and become immune.

## Affects

The body, life, stores (vermin), the night, acts (care), signs.

## History

- 2 Jan 2027: accepted in part: [[DF-5 Most things that happen to people have some way for them to respond…|DF-5]] (Most things that happen to people have some way for them to respond to it or aff).
- 2 Jan 2027: accepted in part: [[DF-4 The random death by fever is replaced by a real fever, built in the…|DF-4]] (The random death by fever is replaced by a real fever, built in the overhaul as ).
- **2 Jan 2027:** written from Zach's words and a reading of the code.

## Sources

The conversation of 2 Jan; the code at 115e6968d; [[D2-149 Old age is tuned to a chosen life expectancy under each health regime|D2-149]], [[D2-150 Care bears on survival only for now|D2-150]], [[D5-15 Vermin's sudden illness is scaled to the worlds' own rat densities|D5-15]], [[DF-2 A body's conditions affect each other through a few shared amounts|DF-2]], [[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]].
