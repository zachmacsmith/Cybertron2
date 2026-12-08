---
id: docs/cybertron2/spec/seeding/populations.md
kind: spec
updated: "2026-12-08"
---
# Seeded populations

*spec · `docs/cybertron2/spec/seeding/populations.md` · area [[seeding - populations|seeding/populations]]*

> A world starts as a society with a past: a full family tree of everyone, living and dead, back to the founders, with every kin tie derived from it, and relationships, debts, holdings, standing, institutions and a short history, each written into each person's knowledge from that person's own positio


## Summary

A world starts as a society with a past: a full family tree of everyone, living and dead, back to the founders, with every kin tie
derived from it, and relationships, debts, holdings, standing, institutions and a short history, each written into each person's
knowledge from that person's own position.

## Decided

- [[H-4 Worlds are almost always seeded with an existing society|H-4]]: worlds are almost always seeded with an existing society.
- [[D4-21 Worlds are seeded as a society with a past|D4-21]]: worlds are seeded as a society with a past, with a full family tree of the whole population (living and dead, back to the
  founders; every kin tie derived from it), relationships, debts, holdings, standing, institutions and a short history, written
  into each agent's knowledge from its own position.
- [[D4-33 Seeded knowledge of other lines' crafts is awareness, not skill|D4-33]]: a seeded person's knowledge of other lines' crafts is awareness, not skill; a village's repute is the crafts of the lines
  born there.
- [[D4-19 Short childhoods counted in rounds|D4-19]]: runs start with people of every age; no time skips.
- [[D4-64 Lines kept for good, passed on through care, replacing customs|D4-64]]: customs are lines kept for good, seeded per person, household or place to those alive when a world starts, and to
  nobody born during a run; a world may fix them so they cannot be let go (replaces [[D4-57 A custom can be held by households, not only by places|D4-57]]'s fixed customs).
- [[DV-2 A craft a person brought by marriage from their birth house|DV-2]]: A craft a person brought by marriage from their birth house (known only by household members born into another house, and in none of the household's own livelihoods) never refuses a world at the gate check's making checks (M1) when nothing it needs is to be had within a day; it is a warning (warn: default taken, Zach: 'do what is best')
- [[DV-3 A seeded population may be young, with few or no elders|DV-3]]: A seeded population may be young, with few or no elders: the backward build sets no minimum share of elders, its default household mix stays as built (about 3% elders), and a world that wants an older society asks for it through its household mix or its pinned households

## Mechanics

- **The tree** is simulated forward from founding couples to the start of the run; every kin tie a person knows is read from it
  ([[D4-21 Worlds are seeded as a society with a past|D4-21]]).
- **Each person's knowledge** of the past is written from where they stand: their kin, their household's history, the feuds and
  debts they are part of ([[D4-21 Worlds are seeded as a society with a past|D4-21]]).
- **Crafts**: a person knows its own line's crafts (and its birth line's, if married in); of other lines' crafts it is only aware
  ([[D4-33 Seeded knowledge of other lines' crafts is awareness, not skill|D4-33]]).
- **Repute** of a village, as others know it, is the crafts of the lines born there ([[D4-33 Seeded knowledge of other lines' crafts is awareness, not skill|D4-33]]).
- **Customs** ([[D4-64 Lines kept for good, passed on through care, replacing customs|D4-64]]): a world file's custom is `{text, nodes?, households?, fixed?}`; a person may also be given lines of its own
  (`kept: [lines]`). Each becomes a line kept for good (information/memory.md) of everyone **alive when the world starts** whose
  household or birth household is named (one married in keeps both houses' ways), or, without `households`, of everyone at the
  named nodes. It is that person's own: shown at every opening under "Kept for good", taking a place, and it may be let go, unless
  `fixed`. **Nobody born during a run is seeded any**: what a child starts with is what its carers passed on (life/
  birth_and_death.md). A village's or household's custom is then what most of its people still hold.
- **Aims** a world file or a line gives are kept as data; no aim is shown to an agent ([[D4-29 No aims for now|D4-29]]).

## Data

The tree (every person, living and dead), the history, and each person's seeded memories and knowledge.

## Sources

38.09 §3c; cybertron2/m1/generate.py (moving to the rebuilt engine).

*Current as of 8 Dec 2026: [[H-4 Worlds are almost always seeded with an existing society|H-4]], [[D4-19 Short childhoods counted in rounds|D4-19]], [[D4-21 Worlds are seeded as a society with a past|D4-21]], [[D4-29 No aims for now|D4-29]], [[D4-33 Seeded knowledge of other lines' crafts is awareness, not skill|D4-33]], [[D4-64 Lines kept for good, passed on through care, replacing customs|D4-64]], [[DV-2 A craft a person brought by marriage from their birth house|DV-2]], [[DV-3 A seeded population may be young, with few or no elders|DV-3]].*
