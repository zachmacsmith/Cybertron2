---
id: docs/cybertron2/proposals/architecture_world_rules.md
kind: proposal
updated: "2026-12-09"
---
# The world rules: features, shared mechanisms, write ownership, and the lifecycle of a mechanism

*proposal · discussion (8 Dec, OA-8). Open: QA-2, QA-4, QA-5, QA-7, QA-11, QA-12, QA-36. · `docs/cybertron2/proposals/architecture_world_rules.md`*

> the world rules: features as data, shared mechanisms, write ownership through named operations, the lifecycle of a mechanism, the promotion queue counted on current code, physics that reads society


**Status:** discussion (8 Dec 2026). Decided beneath it: [[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]], [[D2-354 The architecture is a healthy balance, not a strict one|D2-354]], [[D2-350 Every act and every technique a person can take is registered with…|D2-350]], [[D2-356 A technique's name, what it does, what it needs and its working hints…|D2-356]], [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]], [[DA-5 People enforce|DA-5]] (spec/architecture/world_rules.md).
**Owner:** arch ([[W-112 Priority thread b|W-112]]). Each feature's code keeps its own owner, named on merges ([[D2-237 Code changes live under a thread|D2-237]]).
**Thread:** [[W-112 Priority thread b|W-112]]. Part 2 of [architecture_overhaul.md](architecture_overhaul.md).

## Summary

The world rules are the physical world: features (water, the wild, farming, herds, buildings, roads, life, the climate, ...) and the
shared mechanisms promoted from them. A feature is mostly rows on shared mechanisms ([[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]]). Each feature owns its records and is
reached only through its public interface. A feature that needs a mechanism nothing shared offers builds it inside itself; when a
second feature needs the same shape, it is promoted. Physics never asks whose a thing is ([[DA-5 People enforce|DA-5]]; architecture_society.md).

## The proposal

### 1. What a feature is

A feature declares a **manifest** ([[QA-5 Whether every feature declares a manifest|QA-5]]): its name, what it `requires` and is `unless`, its public names, its registrations, its
state fragment and its row files. A one-module feature with a manifest is allowed (33 engine modules were under 250 lines on 6 Dec);
a folder is used when a feature grows. It contributes:
- **rows** to registries (techniques, items, fittings, covers, kinds), each row holding properties, links to other rows by name, and
  a chosen behaviour with its parameters, never code;
- **a state fragment**: the records it owns (architecture_kernel.md §1);
- **named operations**, the only writers of its records, journaled through `apply`;
- **queries**, read-only;
- **act handlers** (a yield kind), returning a result `{ok, code, text, data}`;
- **pure rules** (§3);
- **phases and seed steps**, registered and placed by the day's one list;
- **sign rows and prompt lines**, registered where minds read them (architecture_overhaul.md §2, knot 1).

### 2. Write ownership (target.md §19; [[QA-12 Whether to record as a rule|QA-12]])

Each record kind has one owning feature. Others change it only through that feature's named operations (`herd.move`,
`herd.lose(n, cause)`, `building.damage`, `building.mend`), not through the generic `set` on its fields. The kernel's goods
primitives stay public to everyone: moving goods is everyone's business.
- **The public interface is meaningful operations,** not a setter per field, which would hide nothing.
- **A missing operation is added to its owner by whoever needs it,** in the owner's module and in public ([[D2-237 Code changes live under a thread|D2-237]] lets any session
  change code; the owner is named on the merge). It is never a back door.
- **Many callers of one operation is health,** not a reason to promote. `farm`, `roads` and `wild` all calling `herd.lose` is the
  design working.
- **Measured at d2a08834:** 236 generic `set` and `set_thing` calls over 99 fields; 24 fields are written from two or more modules
  (a herd's `count` from farm, herds, roads and wild; a building's `condition` from buildings, night, process and verbs). A counter
  of generic calls may only fall (contracts.md §5).
- **Why it did not hold:** one state dict by design; Python enforces nothing; the easy path was generic; no one owned the
  boundaries. So ownership is logical (each feature owns keys in one dict) and checked by CI: a test that finds a feature's tables
  written outside it, and the counter.

### 3. Pure rules apart from phases

A rule is a pure function of its parameters, a row and a read-only context (`rule(params, row, ctx) -> value`), which a phase, the
capacity model and a bot all call (functional core, imperative shell; target.md §15 item 3). This is what keeps [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]] true over time.
Already rules: the renewal rules, `outcomes.py`, `yields.dist`, `night.spoil_rate`, `needs.py`. A rule welded into a procedure:
the night's meal loop (`night.py`), which the capacity model copies. A rule that draws also gives a distribution form for analyses,
as `yields.dist` does. The conformance test calls each rule twice on a deep copy, bans `w` from its signature, and checks it reads
only declared keys.

### 4. The lifecycle of a mechanism ([[QA-36 Whether a mechanism has a lifecycle|QA-36]])

target.md §4, as revised by §15 item 6, §16 item 5 and §19:
1. **Use what exists.** A new feature first looks for a registry that takes it: a yield kind, a renewal rule, a process row, a sign
   subject. It adds rows, and registers a behaviour from its own module where needed. No shared module is edited.
2. **Bring your own, locally.** If none fits, the feature builds its own mechanism inside itself, in a plain registry of its own.
   It may not branch inside a shared module or another feature to get it. Nothing outside the feature imports it.
3. **Promote at the second user.** When a second feature needs the same shape, the mechanism moves to the shared layer, both
   features register into it, and the first copy goes ([[DR-1 Substitute, don't layer|DR-1]]: substitute, don't layer). The promotion is its own small piece of work,
   done before the second feature is built. "The second" rather than the textbook third, because here a copy spreads within a day.
4. **Shared is not the kernel.** A mechanism enters the kernel only if every world needs it, which is rare.

The list of local mechanisms is **generated from the manifests,** never kept by hand. An import of another feature's private name
fails the import test, and that failure is the promotion signal.

### 5. The shared-mechanism queue (target.md §5; [[QA-4 Whether the overdue promotions|QA-4]])

Every entry below has two or more copies, so by the lifecycle each promotion is overdue. They are **not a programme**: each is done
with the content that needs it (§15 item 10), and new content waits only for the promotion it uses. Copies are the patterns survey's
counts on 82f8b92c (24 Nov) unless marked; they were **not recounted**. The engine's Python grew about 2,000 lines and lost about 750
since then, mostly in the interface (`iface.py`, `verbs.py`, `prompt.py`, `shapes.py`, `book.py`); the modules holding works,
wear, keeping, draws and stocks changed little.

| Mechanism | Copies | Content that needs it | Risk |
|---|---|---|---|
| **Act effects** (yield kinds) | recounted at d2a08834: 35 kinds in 161 technique rows; `verbs._technique` dispatches in 23 branches, one sending 14 farming kinds on to `farm.py`, and tests the kind 5 more times | every new act; the capacity model reading every kind | low: a structural move, checked on the reference runs |
| **The resolver** (names in replies to things) | 12 + 9 + 5 across three survey areas, overlapping (82f8b92c, not recounted); the interface rebuild (`iface.py`, `shapes.py`) has changed it since | [[W-109 The prompt's interface restored|W-109]]'s parse; refusals on World 0b ([[L-189 Interface and resolver faults from World 0b's refusals|L-189]]) | medium: it parses agents' text |
| **Conditions and sign names** | 4 or more condition readers; 5 sign-row formats, about 20 walkers (82f8b92c, not recounted) | the book's "seen" rules; the founders' lines; [[W-103 Signs and what people can know of the state of things|W-103]]'s signs | high for the stimulus: needs prompt snapshots |
| **Works** (a change built up in units over days, then an effect) | 9 (82f8b92c, not recounted) | stage 5 ([[W-106 Stage 5 of the wave, works|W-106]]: works in sections, site material, [[D2-357 D2-306 as meant|D2-357]]) | medium: a schema change, works in flight migrated |
| **Lives and wear** | 9 (82f8b92c, not recounted) | the oven, millstones, the weir, a house and fence mended by one act | medium to high: weir wear ([[D2-210 The weir in sections, capped, with upkeep by the river|D2-210]]) and shelter are calibrated |
| **Keeping by risk and remedy** | 7 loss rules (82f8b92c, not recounted) | 5b part 1 (taking, making and stores) | low to medium |
| **Draws from ordered sources** (eating, fodder, fuel, inputs) | 6 loops (82f8b92c, not recounted) | the meal order ([[D2-339 The household book's grammar|D2-339]]); society's default-sources port | medium: calibrated |
| **Stocks: habitat and couplings** | 9 seeders, 6 coupling readers (82f8b92c, not recounted) | [[W-108 The waters calibrated across many generated environments|W-108]]'s general waters | medium to high: calibrated takes |
| **Records with terms, matching, familiarity, the mind's dated records** | 5, 7, 3, 7 (82f8b92c, not recounted) | people's systems; the memory interface ([[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]]); society | medium |
| **What a good is for** (uses as a field of the good's row) | none general: fodder, bedding, light and a tool's use are names in code (target.md §17) | the economy atlas ([[OA-2 Build the economy atlas as a reader|OA-2]]); bedding, the tallow light, hens laying as a process row | low to medium |

Movement along a network (the runs, the ranging packs, storms) stays owned by each system: three dynamics, one copy each.

### 6. What a system may own ([[D2-354 The architecture is a healthy balance, not a strict one|D2-354]])

A system may keep its specifics inside itself where they truly belong to it: the wild food web its eating, condition and breeding;
the runs their movement on the river network; the climate its driven layer's tables; buildings, farming and life their tiers, shares
and stages. Each meets the rest only through its rows, its operations and queries, the predicates it registers, and its sign rows.
The generator's catalogue, the founders' prose and the bots' policies are satellites' own (architecture_satellites.md), not world
rules.

### 7. Two places where physics reads society today

The world rules hold possession, not rights ([[DA-5 People enforce|DA-5]]; spec/world/holding.md "Possession (physics)"). About 90 calls in 18 modules read
claims as truth (`rights`, `may_take`, `can_enter`, `holders`, `claims_on`; d2a08834). Three paths make a physical act depend on
society's records: a barred door admits only holders of `access` (`world.py`, `can_enter`); putting goods into another's store is
refused (`verbs.py`); `say` into a building checks `access` (`run.py`). What replaces them is society's design
(architecture_society.md, [[QA-16 Whether a law decides only what the society layer holds|QA-16]], [[QA-18 Where the line is for what the engine may know about a society|QA-18]]).

## Why

- [[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]] and [[D2-354 The architecture is a healthy balance, not a strict one|D2-354]] decide the aim; this is how a feature keeps to it without Zach asking each time.
- The surveys found copies, not missing categories: nine works, nine wears, six draw loops. A shape for promotion turns them into a
  queue instead of a rewrite.
- target.md §19: coupling sits at the joins because nothing owns a record.

## Alternatives considered

- **Decide the general mechanisms first** (the past plans): content that did not fit was built around them, with nothing to mark
  it. Rejected for the lifecycle.
- **Promote everything with two copies now:** most of the 35 to 52 days of the 24 Nov estimate, for uniformity alone. Rejected: done
  with content.
- **A setter per field:** hides nothing. **Abstract classes:** no type checker runs, so they would be prose (contracts.md §1).

## Open questions

[[QA-36 Whether a mechanism has a lifecycle|QA-36]] (the lifecycle); [[QA-4 Whether the overdue promotions|QA-4]] (promotions paced by content); [[QA-12 Whether to record as a rule|QA-12]] (write ownership); [[QA-5 Whether every feature declares a manifest|QA-5]] (manifests and documentation as data);
[[QA-7 Whether each feature declares the state keys it writes and reads…|QA-7]] (state fragments); [[QA-11 Whether the programme's contracts are expressed as row schemas…|QA-11]] (what a contract is); [[QA-2 Whether conditions that another system reads|QA-2]] (named predicates); shelter as a need row ([[QA-54 Whether shelter becomes a need row in the needs table|QA-54]]). ([[QA-35 Whether the architecture overhaul Zach opened on 24 Nov|QA-35]] was answered
by [[DA-13 The engine's rework is no longer postponed|DA-13]].)

## Affects

Every feature module; `verbs.py`, `night.py`, `data.py`, `world.py`; the capacity model ([[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]]); spec/process/how_we_work.md (the
brief and review rules of [[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]]).

## History

- 9 Dec 2026: accepted in part: [[DA-22 engineowners keeps only the owners of records the kernel holds for…|DA-22]] (engine/owners/ keeps only the owners of records the kernel holds for everyone (g).
- **8 Dec 2026:** written from target.md §3 to §6, §15 (items 3, 6, 9, 10), §16 (items 5, 6, 7), §17 and §19, as part of the
  rewrite of the architecture into current files ([[OA-8 Write the architecture itself as spec records in specarchitecture|OA-8]]). The yield kinds and the write counts were taken again on main at d2a08834;
  the survey's other copy counts were not.

## Sources

target.md §3 to §6, §15 to §19; contracts.md §3, §5; map.md (24 Nov); the patterns survey (docs/review/37_growth/02zzzm_patterns/);
feature_packages.md (P1 to P8); the code at d2a08834 (`verbs.py`, `data.py`).
