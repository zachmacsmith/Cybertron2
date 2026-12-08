---
id: docs/cybertron2/proposals/architecture_kernel.md
kind: proposal
updated: "2026-12-08"
---
# The kernel: state, the chokepoint, goods, draws and the journal, naming no feature

*proposal · discussion (8 Dec, OA-8). Open: QA-1, QA-7, QA-37; goods with identity QA-40 to QA-43. · `docs/cybertron2/proposals/architecture_kernel.md`*

> the kernel: state and its fragments, the chokepoint, places, keyed draws, the journal, the diagnostics stream


**Status:** discussion (8 Dec 2026). Nothing decided beyond the spine already in spec/core/architecture.md ([[D4-34 Rebuild the M1 engine on the designed general core|D4-34]], [[D4-35 Everything happens in a place|D4-35]], 37.4's).
**Owner:** arch ([[W-112 Priority thread b|W-112]]). The kernel's code is 37.4's, named on any merge ([[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|DA-4]], [[D2-237 Code changes live under a thread|D2-237]]).
**Thread:** [[W-112 Priority thread b|W-112]]. Part 1 of [architecture_overhaul.md](architecture_overhaul.md).

## Summary

The kernel is what every world has and every part imports. It names no feature. It holds the state, the chokepoint and the generic
primitives, goods and their pieces, keyed draws, the calendar, the per-world context, the gateway an act reads and writes through,
the journal's writer and a plain registry helper. The spine is decided and holds ([[D4-34 Rebuild the M1 engine on the designed general core|D4-34]], [[D4-35 Everything happens in a place|D4-35]]). What this proposal adds is
ownership of the state's parts, a context per world instead of a module global, one gateway for acts, goods told apart one by one,
and one stream for what the engine itself notices.

## The proposal

1. **The state stays one dict** (`World.s`), since the journal, checkpoints and replay want it whole ([[D4-34 Rebuild the M1 engine on the designed general core|D4-34]]). Its schema is
   assembled from **fragments each feature declares**: the tables and fields it owns, `today`'s keys included, with types and units
   ([[QA-7 Whether each feature declares the state keys it writes and reads…|QA-7]]). The shape is already declared and versioned (`schema.py`, version 16 at d2a08834); what it lacks is an owner per table and
   field, and units. `today` holds about 40 keys with no owner (target.md §14, not recounted).
2. **The chokepoint.** Every write to a world table goes through `apply` with its cause ([[D4-34 Rebuild the M1 engine on the designed general core|D4-34]]). The kernel keeps the generic
   primitives: goods (`transfer`, `create`, `destroy`, `wear`), places and bodies. A feature's own operations (`herd.lose`,
   `building.mend`) are registered under its name, so names are unique by construction (target.md §16 item 6, §19). The generic
   `set` stays for the kernel's own use; other modules' calls to it fall (architecture_world_rules.md, write ownership).
3. **Per-world context.** Which packs are on is read from the world in hand, never from a module global. Today `packs.CURRENT`
   (`packs.py:19`) is set by every view and read directly once (`verbs.py:876`) and by default in about 10 calls that pass no
   packs. It is a hazard wherever two worlds share a process (branch arms, the capacity model, c2viz, tests). No bleed has been
   shown.
4. **The place-scoped gateway.** An act reads and writes only through a view of where the person is (`Here`) and their own mind
   ([[D4-35 Everything happens in a place|D4-35]]). The gateway is that view, made the only way in: `Here`'s private world is reached from 73 places outside `here.py`
   today, and a counter of them may only fall.
5. **Goods with identity** ([goods_with_identity.md](goods_with_identity.md), [[WA-1 Goods with identity|WA-1]]). Gear's per-piece store moves into the kernel
   as the one store; counts stay the quantity; an item's row may declare condition pieces (anonymous, as gear's) or identity pieces
   (an id and declared fields); the goods primitives may name pieces; the kernel never reads what a field means. It is the first
   change to the kernel's primitives since the spine was set, so it goes before features that would use pieces. Sized on current
   code: a container's goods are read or written at 135 sites in 19 engine files (by pattern, d2a08834). Asks [[QA-40 Whether goods with identity is built as proposed|QA-40]] to [[QA-43 Whether every per-unit state becomes explicit pieces|QA-43]].
6. **Keyed draws.** Held for the keys: 97 calls of `w.rng(purpose, day, entity...)`, none from a shared stream. Not held inside
   noticing: `perceive.py:421` makes one generator per person per day and every notice draws from it in turn, so a new sign shifts
   what is noticed of unrelated things; keying each draw by sign is carried in the overhaul's §14. The allowed list of seeded
   `random` uses outside `w.rng` (climate, the views' layout, the generator) is the critic's lint rule ([[WR-1 Record-keeping to enforcement redesign|WR-1]]).
7. **The journal** keeps its format as a contract (spec/record/journal.md, 37.1's). It gains an event's time within the day only
   if the timeline is decided ([[QA-20 Whether time within a day goes into the target and its build order as…|QA-20]]), as a field that may be empty.
8. **A diagnostics stream** ([[QA-37 Whether the engine gets one diagnostics stream|QA-37]]). One journal table, written by one call, with a small fixed vocabulary: a load error, a row or
   step skipped, a default used, an act refused with its code. It is never in the world state, a checkpoint or a prompt, and is left
   out of replay comparison. Every skip, fallback or refusal goes there instead of failing silently (14 broad `except` sites in
   `engine/` and `wild/` at d2a08834). The load check and the act results' refusal codes write into it.
9. **A plain registry helper:** a dict, a decorator and a check, nothing more until three registries share a form
   (architecture_overhaul.md §4).

## Why

- The spine holds; the faults are at the joins (target.md §19): nothing owns a record, and a module global carries a world's
  switches.
- Records as objects (documents, keys, tallies, seals) need goods told apart one by one (target.md §18d, §18e, §21). Gear already
  built a per-piece store; a second store for documents would be the duplication the overhaul exists to stop.
- Every regression found in the week of 24 Nov was found by hand (target.md §7). A stream of skips and refusals makes them a query.

## Alternatives considered

- **Leave `packs.CURRENT` global and set it carefully:** the hazard returns with every new caller.
- **A separate documents table with a `where` field:** a second location system beside containers (rejected in
  goods_with_identity.md).
- **Logging to a file or stderr:** not tied to the run, so not comparable across arms; the journal already is.

## Open questions

- [[QA-1 Whether the engine is split into six parts, each importing only the…|QA-1]]: whether the kernel is the first of six parts, importing nothing else in the engine.
- [[QA-7 Whether each feature declares the state keys it writes and reads…|QA-7]]: state fragments with owners.
- [[QA-37 Whether the engine gets one diagnostics stream|QA-37]]: the diagnostics stream.
- [[QA-40 Whether goods with identity is built as proposed|QA-40]] to [[QA-43 Whether every per-unit state becomes explicit pieces|QA-43]]: goods with identity and three of its questions. The proposal's other questions (what a person sees of
  another's piece; nesting; laid gear; references and prompts) need design first, by the owners named there.
- Which world-shape number goods with identity takes: 16 is on main ([[W4-1 Node positions|W4-1]]) and c2viz's pull request 25 takes 17.

## Affects

spec/core/architecture.md, world_schema.md (37.4's); spec/record/journal.md (37.1's); `world.py`, `schema.py`, `packs.py`,
`here.py`, `journal.py`, `gear.py`.

## History

- **8 Dec 2026:** written from target.md §7, §14 item 2, §15 (part 1 and items 4, 5), §16 item 6, §19 and §21 redesign 1, and
  goods_with_identity.md, as part of the rewrite of the architecture into current files ([[OA-8 Write the architecture itself as spec records in specarchitecture|OA-8]]). Counts taken again on main at
  d2a08834.

## Sources

target.md §7, §14, §15, §16, §19, §21; contracts.md §2, §5; goods_with_identity.md; review_8dec.md; spec/core/architecture.md;
the code at d2a08834 (`packs.py`, `here.py`, `world.py`, `schema.py`).
