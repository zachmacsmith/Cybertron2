# The engine's target organisation: where everything should be after the restructure

**Status:** discussion (10 Dec 2026). Nothing here is decided.
**Owner:** none yet. Written at Zach's request by a review session that has no session code, so it carries no record ids of
its own. The architecture overhaul (W-112, session arch) is the natural owner.
**Relates to:** [world_skeleton.md](world_skeleton.md) (the design this organises the engine by),
[architecture_overhaul.md](architecture_overhaul.md), [overhaul_build_plan.md](overhaul_build_plan.md).
**Worked out in full in:** `docs/review/42_world_map/target/` (`DESIGN.md` the spine, `TARGET.md` the readable detail, the
rest checked data files).

## Summary

The map of the engine (`docs/review/42_world_map/MAP.md`) raised 433 open issues: rules split across files, shared data with
ten writers, the physical world asking who owns what, content held in central files. This proposal is the redesign that
answers them: for every field, module, table, verb and day-record key in the engine, where it should live in an ideal
organisation, and the order to get there. It is design only and changes no code.

## The proposal

Fourteen principles, a table of layers, 25 types, 40 features and 24 rulings, all in `target/DESIGN.md`. In short:

- **Five layers, one direction:** kernel, floor, world, society, mind. The floor (land, goods, access, webs, marks)
  requires no feature. A world feature never asks society anything and never writes a mind.
- **Callers are not floor.** The day's order, the dispatch of acts, the gathering of signs, reactions at night and the
  prompt name features only through rows the features registered.
- **A lower layer declares a slot; a higher layer fills it.** This replaces every place the world asks society today:
  the floor's access questions, effects answered by the kind of the target, and five more registries.
- **Allocation is society's; the effect is the world's.** Households decide who eats what; the body eats.
- **A thing with a life of its own is a thing:** stocks, fences, weirs, fires, meetings, the dead. **What happened is a
  mark:** one fading type replaces every stamp field and three trace stores.
- **Content, steps, parameters and scratch belong to their feature,** assembled and ordered by registries, checked at load.
- **The wild becomes five features** (game, hunting, fishing, foraging, pests); building becomes structures and fire;
  stores, things and livelihoods dissolve; access, marks, webs, reactions, talk and senses are new or renamed.

Checked by `target/check_target.py`: the layer rules hold with no exception; every one of the engine's 240 fields, 43
day-record keys, 29 top-level keys, 192 modules, 258 tables and 40 verbs has a move that lands on something in the target;
every one of the 433 issues has an answer (397 resolved by the organisation, 23 named as missing mechanics, 7 for Zach, 6
left open); events, steps and forms are named the same by both sides. No target feature receives more than about 3,300 lines.

The order to restructure in is `DESIGN.md` section 8: decide the land questions and guard the layers; build the kernel's
mechanisms; build the floor; empty the shared files by owner (the parallel stage); turn the world's questions round; keep
one rule where two are live; then the redesigns of what the world holds, each its own decision.

## Why

Zach, 10 Dec: "Now you've listed a bunch of issues and weird things being split across. I want you to do a deep dive and
make a redesign that fixes these. Not where would things be directly mapped to, but where should they be after a restructure
to an ideal organisation." His stated aim for the restructure is locality: an agent working on one feature should need that
feature's files and a few type definitions, no more.

## Alternatives considered

- **Keep the map's 33 features and only move code.** Leaves the wild at 10,000 lines, society with no home, and the floor
  requiring features in 21 places.
- **Let the world ask society through one narrow query.** Tried first as "may this person use this thing". It did not cover
  the meal, beds, overflow or fodder; the areas' designs needed slots filled from above in seven places, which became a
  principle.
- **Soil varying inside a parcel instead of strips as parcels (R3); the wild keeping its own land (R7).** Both keep the
  engine as it is and both keep the problem they were meant to fix. Written beside each ruling.

## Open questions

For Zach, before anything is built on them:

1. Is a field strip a parcel (R3)?
2. Does the wild's land become ordinary places (R7)? It forces recalibrating the animals.
3. Is a road stretch a place with one coarse parcel, as tracts are?
4. Is talk society's or the mind's?
5. Should plain speech be a sound?
6. Should a household's customs be changeable by an act?
7. Can roads and bridges wear and be mended?
8. Are hens goods or a herd? Is a fitting a thing?

Behaviour that changes as a side effect of the organisation, each wanting his eye: a heap left in the open gives its leaver
a claim with no right to exclude; a crop sown on another's strip stays the sower's; a theft is seen when it happens, not
rolled for at night; the `rule` verb is retired for the reply field; a camp wears by level instead of falling in on a fixed
day; a weir has one level instead of one per section.

Limits of the work: eight designers wrote the areas from the map and the code, under one spine, in two rounds. The checker
proves coverage and the layer rules; it does not prove each placement is right. Line counts are estimates. Design on society
is paused (DA-21): society's existing rules are moved, none added.

Also open: what checks the engine against these declarations. The target says "checked at load" without designing the
checker; a note on a linter, a load check and a world check reading one set of declarations is in
`docs/review/42_world_map/target/CHECKING.md`.

## Affects

Every part of the engine; the overhaul's build plan; the world schema (generated from type declarations); c2viz (layout and
frames leave the engine's `views.py`).

## History

- **10 Dec 2026:** proposed. The spine was written first, then tested by eight area designs; round one changed it (P14,
  `before` on steps, five wild features, the scheduler and the action record dropped; `DESIGN.md` section 7). Round two made
  the areas agree with each other.

- **10 Dec 2026, later:** note added on how the declarations get checked (`target/CHECKING.md`), from Zach's question of
  whether the engine can have a compilation layer.

- **10 Dec 2026, corrected:** round one had dropped the scheduler and the time of day, against DA-16 (Zach, 8 Dec: time
  within the day on a more general scheduler). Zach caught it. The schedule is now the kernel's, with today's phases placed
  on it as recurring events at their times (`DESIGN.md` R21).

- **10 Dec 2026, checked against the decisions log** (`target/DECISIONS_CHECK.md`): two more contradictions corrected (a
  weir's sections keep their own levels, D2-210; only possession can make the engine refuse, DA-5); eight places where the
  target would replace a standing decision are listed for Zach, the largest being its registries and slots against DA-24
  and DA-25; three decided things it left out are named (DA-7, DA-14, DA-22).

## Sources

`docs/review/42_world_map/` (the map, its 433 issues, the inventory of the engine at `claude/arch-overhaul` 3cd436f2);
Zach's messages of 9 and 10 Dec quoted above and in [world_skeleton.md](world_skeleton.md).
