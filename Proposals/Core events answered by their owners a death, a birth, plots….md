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

Four primitives in `engine/world.py` change several features' records at once, each writing them itself:

| primitive | what it changes | deferral |
|---|---|---|
| `p_die` | the person; what they carried (to a killer, or to their remains); the household's head and heirs, and the dead's claims (`life.on_death`); the partner, widowed | [[LA-6 Death and birth|LA-6]] |
| `p_born` | a new person; the household's members; what a child knows (knowledge); what it perceives (perceive); its goal (memory); the places and kin it knows (minds), and its kin's knowledge of it | [[LA-6 Death and birth|LA-6]] |
| `p_plots` | the giver's claims, the getter's new claim, the field's holdings (farming's `sync`) | [[LA-10 Plots changing hands|LA-10]] |
| `p_raise` | the building's record, its store, its rooms, a monument checked, a package's fields (`building.made`) | [[LA-11 A building raised in play|LA-11]] |

The proposal (revised 9 Dec under [[DA-22 engineowners keeps only the owners of records the kernel holds for…|DA-22]] and [[DA-23 Every feature lives in one folder under the engine…|DA-23]]): each primitive keeps only what is the kernel's (the person's core record, the
goods, the claims); **every feature that answers the event declares its answer in its own manifest, as a package hook point the
primitive calls where it now calls that feature's code** (`person.died`, `person.born`, `plots.moved`; `building.made` already is
one). The feature's writes and its behaviour stay in one place, and `world.py` no longer calls it for the event. It does not cut the
import cycle: `world.py` still imports life for a person's stage, weight carried and units (checked 9 Dec).

## The proposal

1. **A hook point per event,** declared in `packages.py` with its arguments, checked at load like the others: `person.died`
   `(w, person)`, and later `person.born`, `plots.moved`. The primitive calls each installed feature's answer in the packages' load
   order, at the place in the primitive where the feature's code runs today, so the order of a death's effects is unchanged.
2. **Each answering feature has a manifest,** so a core feature is carved into `engine/features/<name>/` first (life before death,
   move only). A feature every world needs says so in its manifest (`required`), and the unplug test does not switch it off.
3. **Death first:** life answers `person.died` with `on_death` and the widowing, moved verbatim; `p_die` keeps the death marked, what
   one carried and the remains (whose owner is [[QA-70 Where the dead's owner goes|QA-70]]). Proof: the tests that kill someone, and a state dump of a forced death (a
   household head with a partner, heirs and a field claim) before and after, since the behaviour check's six worlds may hold no
   death.
4. **Birth next,** when its answerers (knowledge, perceive, memory, minds) are features. With several answerers to one event, the
   order is the packages' load order unless an answer names one to follow; that ordering is designed then, not now.
5. **Plots and a building raised** follow. The event is wider than plots changing hands: a claim made or ended on a parcel moves
   its holdings too, so the hook point is `parcel.claims` `(w, parcel, carry)`, "the claims on this parcel changed", raised by one
   kernel call (`w.claims_changed`) from the claim primitives (`p_claim`, `p_end_claim`, `p_plots`), the world's seeding and
   life's inheritance; farming answers it with `sync`, from its manifest. A building raised keeps `building.made`.

## Why

- **Locality.** What a death does to a household is life's, and today it is reached through `world.py`.
- **One mechanism.** The package hook points are already declared, checked at load and resolved from the installed packages each
  time they are called; a second registry for core answers would be a second mechanism.
- **Nothing is skipped silently.** An after-hook registered when a world is set up is missed by any world built another way, and a
  death would then leave no heir with no error; a hook point is resolved from the installed packages at each call.
- **The journal is unchanged:** the answer runs inside the primitive, where the feature's code runs today.

## Alternatives considered

- **Leave the four in `world.py`.** Every effect of a death stays outside its feature.
- **After-hooks on the primitive** (`w.hook("after", "die", fn)`, registered at set-up, with an answers table in `engine/`). The
  first version of this proposal. Rejected: a second registry beside the packages'; hooks registered per world can be skipped; an
  after-hook runs outside the primitive, so changes it applies are journaled as top-level where they were inside.
- **An event bus with subscribers registered from anywhere.** The order would be the import order. Rejected for determinism.

## Open questions

- **The order of several answers to one event** (birth): the load order, or anchors (`after`) as the night's parts have. Designed
  when birth is built.
- **Claims have no owner.** `plots` waits on one: the kernel's (claims are society's record of who may use what).
- **Whether `required` is a manifest field** or the installed list says it; default taken: a field, since [[DA-23 Every feature lives in one folder under the engine…|DA-23]] puts what a feature
  is in its manifest.

## Affects

`engine/world.py` (the four primitives); `engine/packages.py` (new hook points); life, farming and building as features answering;
deferrals [[LA-6 Death and birth|LA-6]], [[LA-10 Plots changing hands|LA-10]], [[LA-11 A building raised in play|LA-11]] and [[LA-13 Events several core owners answer|LA-13]].

## History

- 9 Dec: proposed by arch ([[LA-13 Events several core owners answer|LA-13]]), after milestone 8. Milestones 6 to 8 showed how a package's own events move (hooks checked at
  load); these four are the core's own, answered by core owners.

- 9 Dec (revised, after [[DA-22 engineowners keeps only the owners of records the kernel holds for…|DA-22]] and [[DA-23 Every feature lives in one folder under the engine…|DA-23]]): the answers are each feature's, declared in its manifest as package hook points the
  primitive calls in place; the answers table in `engine/` and the after-hooks dropped (one mechanism, nothing skipped, the
  journal unchanged). Death first, after life is carved into its folder; the behaviour check may hold no death, so a forced death
  is dumped before and after.
- 9 Dec (death built): life answers `person.died` from its manifest (marked `required`); the widowing is a people-owner operation
  (`people.widowed`) that life calls. Plots revised: the hook is `parcel.claims`, raised whenever the claims on a parcel change
  (a claim made or ended, plots moving, seeding, inheritance), since all of these move a field's holdings, not only a sale.

## Sources

- `engine/world.py` (`apply` with its before- and after-hooks; `p_die`, `p_born`, `p_plots`, `p_raise`); `engine/book.py`,
  `engine/agreements.py` and `engine/buildings.py` (today's after-hooks).
- [feature_packages.md](feature_packages.md) §3 (the core's hooks for the nine callouts).
- [41_architecture/overnight_9dec.md](../../review/41_architecture/overnight_9dec.md): milestones 6 to 8.
