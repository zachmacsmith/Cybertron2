---
id: docs/cybertron2/proposals/architecture_levels.md
kind: proposal
updated: "2026-12-08"
---
# Levels of abstraction: behaviour and recipes at levels behind one interface

*proposal · exploration (8 Dec); decided beneath it: DA-6. Open: QA-19, QA-24. · `docs/cybertron2/proposals/architecture_levels.md`*

> levels of abstraction: behaviour and recipes at levels behind one interface; compression apart from granting ([[WA-5 Levels of abstraction|WA-5]])


**Status:** discussion, exploration (8 Dec 2026). Decided beneath it: [[DA-6 No abstracted societies run elsewhere in a world, for now|DA-6]] (no abstracted societies run elsewhere in a world, for
now). The rest is open ([[QA-19 Whether behaviour|QA-19]], [[QA-24 Whether levels of abstraction|QA-24]]).
**Owner:** arch (thread [[WA-5 Levels of abstraction|WA-5]], under [[W-112 Priority thread b|W-112]]; [[QA-24 Whether levels of abstraction|QA-24]] asks whether it stands beside the overhaul instead).
**Thread:** [[WA-5 Levels of abstraction|WA-5]]. Moved here from target.md §18f and §21.

## Summary

Zach (8 Dec): "The question I guess is if we want to be able to abstract more if we want to allow higher level behaviors at lower
costs? It's the question of where to draw the line for abstraction. Should we support multiple lines, and how messy would that
get?" Then: "I don't want the abstracted societies running elsewhere, at least for now. I think potentially just behavior and
recipes but idk I would be wary" ([[DA-6 No abstracted societies run elsewhere in a world, for now|DA-6]]).

Two different things are both called abstraction:
- **compression:** the same world computed more cheaply (a population as a count, a chain cut to one recipe, a person played by a
  bot);
- **granting:** a capability given free that the world would otherwise make people produce (the engine keeping a register). That
  is a different society, so it is an experiment arm, declared in the world file, never a hidden level of detail.

## The proposal

1. **Hold identity and media at full resolution always:** who exists, their kin, holdings and names; documents, marks, coin, a
   carved law. They are cheap as records and are what people remember, trade, forge and fight over.
2. **Let behaviour and production vary:**
   - behaviour: a model; a smaller model; a bot; a habit (the book). A rate for a whole group is ruled out with coarse regions
     ([[DA-6 No abstracted societies run elsewhere in a world, for now|DA-6]]).
   - production: the full chain; one recipe (parchment and a scribe's day make a page); supply from outside the map at a price.
3. **Three rules for any level:**
   - **one interface:** a coarse level speaks the same acts, goods and signs as the fine one, as bots already do (the player port,
     [[QA-8 Whether the players and readers keep two contracts|QA-8]]);
   - **calibrated:** a coarse level is measured against the fine one by a conformance test, within a tolerance;
   - **one rule for changing level:** by contact, importance or the world file; deterministic; never both levels for one thing at
     once.
4. **Recipes by pack:** one depth per world, never two depths of one good in a world.
5. **Granting only as whole-feature packs,** switched by the world's `society` section, each a research arm with its null arm. No
   per-mechanic toggles.
6. **What may not be compressed away:** that writing needs a literate hand and materials someone controls, and that a page can be
   lost, forged or burned. A compressed chain keeps its chokepoint and its failure; it drops only steps.

The limit, said plainly: a coarse level cannot originate. A village run as rates never invents a tithe, a court or a feud. Every
result must say which levels the world ran at.

## Why

- The engine already compresses at three places: the ecology (animals as counts, promoted on contact), minds at several costs
  (models of different sizes, [[D4-117 A youth's model is its household's|D4-117]]; livelihood bots, [[D2-256 A hunting trip is travelling out to a wild node, camping there…|D2-256]]), and the past (a seeded history, [[D4-21 Worlds are seeded as a society with a past|D4-21]]).
- Free mixing of levels per mechanic would be unmanageable; the rules above keep it to a few, each tested.

## Alternatives considered

- **Coarse regions around a detailed core,** with notables promoted on contact: ruled out for now ([[DA-6 No abstracted societies run elsewhere in a world, for now|DA-6]]). Hard because promoted
  people must match every rumour and memory of them.
- **No levels at all:** simple, but leaves cost to bound the world's size.

## Open questions

[[QA-19 Whether behaviour|QA-19]] (whether behaviour and recipes have levels under these rules); [[QA-24 Whether levels of abstraction|QA-24]] (whether this thread stands beside the overhaul, as [[WA-2 Time within a day as a spine seam|WA-2]]
and [[WA-3 Reacting within the day|WA-3]] do).

## Affects

The player port (architecture_day.md); rows and packs (recipes); the world file's `society` section.

## History

- **8 Dec 2026:** explored as target.md §18f; narrowed by [[DA-6 No abstracted societies run elsewhere in a world, for now|DA-6]] the same day and placed in §21. Ask [[QA-19 Whether behaviour|QA-19]].
- **8 Dec 2026:** moved into this file, as [[WA-5 Levels of abstraction|WA-5]]'s own proposal at the rewrite ([[OA-8 Write the architecture itself as spec records in specarchitecture|OA-8]]). Nothing in the substance changed.

## Sources

target.md §18f, §21; [[DA-6 No abstracted societies run elsewhere in a world, for now|DA-6]]; living_populations.md; [[D4-21 Worlds are seeded as a society with a past|D4-21]], [[D4-117 A youth's model is its household's|D4-117]], [[D2-256 A hunting trip is travelling out to a wild node, camping there…|D2-256]].
