---
id: docs/cybertron2/proposals/core_events.md
kind: proposal
updated: "2026-12-09"
---
# Core events answered by their owners: a death, a birth, plots changing hands, a building raised

*proposal · discussion · `docs/cybertron2/proposals/core_events.md`*

> a death, a birth, plots changing hands and a building raised: each primitive keeps its own record, every other owner answers through after-hooks in an order declared once


**Status:** discussion
**Owner:** arch (the engine's architecture overhaul, [[WA-11 Building wave 1 of the overhaul's build plan|WA-11]])

## Summary

Four primitives in `engine/world.py` change several owners' records at once. Each writes those records itself:

| primitive | what it changes | deferral |
|---|---|---|
| `p_die` | the person; what they carried (to a killer, or to their remains); the household's head and heirs (`life.on_death`, in the import cycle); the partner, widowed | [[LA-6 Death and birth|LA-6]] |
| `p_born` | a new person; the household's members; what a child knows (knowledge); what it perceives (perceive); its goal (memory); the places and kin it knows (mind), and its kin's knowledge of it | [[LA-6 Death and birth|LA-6]] |
| `p_plots` | the giver's claims, the getter's new claim, the field's holdings (`holdings.sync`) | [[LA-10 Plots changing hands|LA-10]] |
| `p_raise` | the building's record, its store (goods), its rooms (`engine/buildings.py`), a monument checked, a package's fields (`building.made`) | [[LA-11 A building raised in play|LA-11]] |

The proposal:
- each primitive keeps only the change that is its own record's, made by that record's owner;
- every other owner or feature **answers** it, through the after-hooks `World.apply` already runs for every primitive
  (`w.hook("after", prim, fn)`, today used by the books, agreements and buildings' overflow);
- the answers run in an order declared once, as data, and checked at load.

## The proposal

1. **An answers table** (`engine/answers.py`, a leaf). It holds, for each of the four events, its answers in order, each by name and
   reference:
   ```python
   ANSWERS = {
       "die": (("remains", "cybertron2.engine.owners.dead:lay_down"),     # what one carried: to a killer, else the remains
               ("household", "cybertron2.engine.life:on_death"),          # head and heirs ([[D2-143 Inheritance and the head's succession are the household's own rules|D2-143]])
               ("partner", "cybertron2.engine.owners.people:widowed")),   # free to partner again
       "born": (("household", ...), ("knows", ...), ("perceives", ...), ("goal", ...), ("places", ...), ("kin", ...)),
       "raise": (("store", ...), ("rooms", ...), ("monument", ...), ("package", "the building.made point")),
       "plots": (("holdings", "cybertron2.engine.owners.holdings:sync"),),
   }
   ```
   - The world registers them at set-up, in this order, as after-hooks.
   - Each reference is checked at load the way the package hooks are: it exists, and it takes `(w, call, out)`. The source is read,
     not imported.
   - A package can answer too, through a hook point for that event (the `building.made` point already is one).
2. **The primitive keeps its own record's change:**
   - `die`: the person marked dead, by the people's owner;
   - `born`: the person made;
   - `plots`: the claims moved, by a claims owner (claims have none yet);
   - `raise`: the building's record, by the buildings' owner.
3. **Answers write through their owners' operations,** as every other change does ([[DA-20 Every record has one owner with named operations that mean something…|DA-20]]).
4. **`world.py` no longer imports `life`, `generate`, `knowledge`, `perceive`, `memory` or `things`** for these four. That cuts the
   edges that hold `life.on_death` in the import cycle.
5. **Built one event at a time, each a pure move:** death first, then birth, then a building raised, then plots (after claims have
   an owner). Each step leaves the world identical. Where an answer moves a direct write into an owner's operation, the journal
   gains `within` entries; that is an instrument change, stated in its commit.

## Why

- **Locality.** A change to what a death does to a household is life's alone, and today it is reached through `world.py`. The
  answers table names every effect of an event in one place, and each effect lives with its owner.
- **The writes from outside an owner fall.** The twelve writes to people ([[LA-6 Death and birth|LA-6]]) come from these primitives, as do the one to parcels
  ([[LA-10 Plots changing hands|LA-10]]) and the three to buildings ([[LA-11 A building raised in play|LA-11]]).
- **The import cycle (38 modules) loses edges** that run through `world.py` to `life`, `knowledge` and `perceive`.
- **No new mechanism:**
  - after-hooks per primitive exist, are journalled and are deterministic;
  - the order is declared, the same as the night's parts and the seed steps;
  - the check at load is the packages' check.

## Alternatives considered

- **Leave the four in `world.py`** (as now). Every effect of a death stays edited in one place outside its owner, and the cycle stays.
- **Move each into one owner** (death into the people's owner). That pulls the goods, the dead, life and the households into a
  leaf, and puts the people's owner into the cycle ([[LA-6 Death and birth|LA-6]]'s reason for waiting).
- **An event bus with subscribers registered from anywhere.** The order would be implicit (import order). The order of a death's
  effects matters: the remains take what one carried before the household's heirs are named. Rejected for determinism.
- **The package hooks (`HOOKS` in `packages.py`) for core owners too.** That is one mechanism, not two, but it makes the core's
  own answers look like a package's, and HOOKS is a table of points the core calls. Kept as the way a *package* answers an event.

## Open questions

- **May the journal change?** An answer that writes through an owner's operation adds `within` entries where `world.py` wrote
  directly; the world's state stays identical. The default for a pure move would be to keep the direct writes in the answer first
  (journal identical), then move each into its owner's operation in its own stated commit.
- **Claims have no owner.** `plots` waits on one: a claims owner, or the holdings' owner taking claims.
- **A package answering a core event.** The wild's crew, gap and sections already answer a building made (`building.made`). Should
  every event get a hook point (`event.die`, `event.born`), so that packages answer the same way?

## Affects

`engine/world.py` (the four primitives); the owners in `engine/owners/`; `engine/life.py`; `engine/packages.py` (the check at load,
reused); deferrals [[LA-6 Death and birth|LA-6]], [[LA-10 Plots changing hands|LA-10]], [[LA-11 A building raised in play|LA-11]] and [[LA-13 Events several core owners answer|LA-13]].

## History

- 9 Dec: proposed by arch ([[LA-13 Events several core owners answer|LA-13]]), after milestone 8. Milestones 6 to 8 showed how a package's own events move (hooks checked at
  load); these four are the core's own, answered by core owners.

## Sources

- `engine/world.py` (`apply` with its before- and after-hooks; `p_die`, `p_born`, `p_plots`, `p_raise`); `engine/book.py`,
  `engine/agreements.py` and `engine/buildings.py` (today's after-hooks).
- [feature_packages.md](feature_packages.md) §3 (the core's hooks for the nine callouts).
- [41_architecture/overnight_9dec.md](../../review/41_architecture/overnight_9dec.md): milestones 6 to 8.
