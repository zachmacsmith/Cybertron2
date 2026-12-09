# The world's skeleton: shared structure in the kernel, state in three bins, typed records per feature

**Status:** discussion (9 Dec 2026). Nothing here is decided. It does not change the restructure now under way on
`claude/arch-overhaul`; the parts of this thinking that could be adopted at once went to that session as working instructions
(one public interface per feature, carve whole, typed fields, no new slots for features that are always present). This file is
the rest: the general structure that was deliberately held back.
**Owner:** none yet. Written at Zach's request ("Can u write up the proper proposal now", 9 Dec) by a review session that has
no session code, so it carries no record ids of its own. It needs an owner: arch (W-112) is the natural one; the critic's
encapsulation review (WR-2) is its nearest neighbour.
**Relates to:** [architecture_overhaul.md](architecture_overhaul.md), [architecture_kernel.md](architecture_kernel.md),
[architecture_world_rules.md](architecture_world_rules.md), [feature_packages.md](feature_packages.md),
`docs/review/41_architecture/layered_spine_note.md`, `docs/review/41_architecture/review_9dec_encapsulation.md`.

## Summary

The restructure's aim, in Zach's words, is "to improve encapsulation / locality bc I'm finding that agents are getting involved
with too much context, alongside extensibility / abstraction." The scoped design answers that with ownership of writes and with
removable packages. Measured on the branch, neither yet gives locality: an agent changing farming still has to read core
modules that import farming by name, and the five big records (parcels, people, containers, buildings, herds) still hold every
feature's fields side by side.

This proposal says what the kernel should hold so that locality follows from the structure itself:

1. **The kernel holds the world's shared structure**: the things that exist and the typed connections between them, plus
   time and the record of change. It holds no feature's state and names no feature.
2. **State lives in one of three bins**: structure (kernel), published facts (one owner, a unit, physical meaning, read by
   anyone), and private feature state (kept by the feature, keyed by a thing's id, read by no one else).
3. **A feature declares typed records** for the kinds of thing it attaches to; the declaration is checked when a world loads.
4. **Groupings are things**: a wild area, a water body, a climate cell and a household are parents of other things, in one
   common form, so maps over the same ground agree.
5. **Effects that cut across features use a small set of shared forms** (a stock, a made thing, a living body), each with
   per-kind rows, so a new hazard is written once and not once per feature.
6. **Society and minds stay outside the physical skeleton** (DA-5): they refer to things by id and keep their own webs.

It is a refinement of the scoped design in most respects and a departure in two, both named in "How this differs" below.

## The proposal

### 1. What the kernel holds

Today the kernel is described as state, the chokepoint, goods, draws, the calendar, the journal and a registry
(`architecture_kernel.md`). That is the machinery of time and change. It does not say what the world is made of, so every
feature defines that for itself by adding fields to whichever record is nearest. `parcels` has 32 fields, `people` 47,
`containers` 43, `buildings` 36, `herds` 29 (schema v16); by my sort of the 187, 48 are structure, 7 are facts about the land,
and 132 are some feature's state.

The kernel should hold three things and no more:

- **The skeleton.** Things, each with an id, a family and a kind; and typed connections between things. This is the WHAT that
  every feature acts on.
- **Time.** The calendar, the order of the day's phases, keyed draws.
- **The record of change.** The chokepoint every write goes through, and the journal.

The kernel defines **families** by what a thing of that family can do, not by a list of kinds:

| Family | What makes it one | Kinds today (registered by features) |
|---|---|---|
| place | has neighbours; things can be at it | parcel, node (village), room |
| grouping | a parent of other things | wild area, water body, climate cell, village, household, herd |
| holder | can contain goods | container, building store, a person's pack, a cart |
| body | lives, ages, has needs, dies | person, beast |
| made thing | built, wears, can be repaired or destroyed | building, fitting, tool, road |
| stock | an amount of something at a place that grows or runs down | crop, trees, fish, game, pasture |

A thing may belong to more than one family (a herd is a grouping of bodies; a building is a made thing and a holder). Features
register kinds. The kernel never lists kinds.

**Connections** the kernel knows, by type:

| Connection | Between | Notes |
|---|---|---|
| next to | place, place | the parcel graph; carries a cost and a side |
| part of | any thing, grouping | the common form for every grouping |
| at | thing, place | where a thing is |
| in | goods or thing, holder | containment |
| leads to | place, place | roads, water courses: a directed or weighted variant of "next to" registered by a feature |

Three rules for connections, found by trying to break the model:

- A connection that has state of its own, or more than two ends, is a thing (a road with wear; a contract).
- A connection that can be worked out from others is computed, not stored (a person's home from use and membership).
- Rights, membership, kinship and office are **not** kernel connections. They belong to society, which holds its own web over
  thing ids. Physics never asks whose (DA-5).

### 2. Where state lives: three bins

| Bin | Who writes | Who reads | Rule |
|---|---|---|---|
| **Structure** | the kernel, through named operations | anyone | ids, families, kinds, connections; nothing a single feature invented |
| **Published fact** | exactly one owner | anyone | a physical quantity with a unit, about a thing; stays true whichever features are present (slope, soil depth, water present, cover, heat, dung laid, grazing pressure) |
| **Private state** | the feature | the feature only | kept under the feature's own key, indexed by thing id; others get it only through the feature's public interface |

The test for a published fact: could a second feature use it without knowing which feature wrote it? `fertility` passes;
`crop_stage` does not. A published fact is **additive where more than one feature contributes** (dung from herding and from
farming both add to one quantity), so features uncouple by writing a physical quantity at the place instead of calling each
other. This is the way farming and herding should stop importing each other (about 20 names one way and 10 the other on the
branch).

Bars for entry differ on purpose. Structure has a **low** bar: a second kind of place or grouping should enter the skeleton
early, because structure that is private to one feature is invisible to every map, sense and web. State has a **high** bar:
it stays private until a second feature has a physical reason to read it, and then it is published as a fact, not shared as a
field. So "promotion" in `architecture_world_rules.md` means two different things, and this proposal separates them:
promotion of structure (cheap, early) and publication of a fact (deliberate, with a unit and one owner). Promotion of a
*mechanism* at its second user stays as that document has it.

### 3. Typed records per feature

A feature's manifest declares, for each family or kind it attaches to, a typed record:

```python
# farming/records.py  (illustrative)
@record(on="parcel", when=lambda p: p.cover == "field")
class Crop:
    kind: str
    sown_day: int
    stage: Literal["sown", "growing", "ripe", "stubble"]
    yield_est: float = 0.0
```

- The record lives in the feature's own state (`s["farming"]["crops"][parcel_id]`), not on the parcel.
- When a world loads, every declared record is checked: required fields present, types right, the thing it is keyed to
  exists and is of the declared family. A world that fails is refused with the feature, the thing and the field named.
- A feature may **require** information from another feature's kinds. Fire needs to know how each made thing and each stock
  burns. That goes in a per-kind row declared by the feature that owns the kind, against a schema declared by the shared form
  (section 5), and checked at load. With fire off, the rows are inert data.

This is where "what data must a thing of this type carry" is finally answered and enforced. Today nothing enforces it; a
missing field is found when a rule reads it.

### 4. Groupings in one form

A wild area, a lake, a climate cell, a village and a household are each a set of things with state that belongs to the set.
Today each is built its own way: lake fish stock is copied onto every water parcel (`waters.py`), wild areas keep their own
membership tables, a village is a node. In this proposal each is a **grouping** thing with "part of" connections.

- A fact about the set lives on the grouping, once. A member reads it by going up; nothing is pushed down ("down is a read,
  not a push").
- Several groupings may cover the same places (a parcel is part of a village, a wild area and a climate cell). They do not
  need to nest. Each is a separate map over the same skeleton, and because they share ids they can be laid over one another.
- A grouping's kind is registered by a feature; a grouping invented during a run (a new household, a hamlet that agents
  found) is data, not code.

### 5. Webs, and effects that cut across features

Something that spreads (fire, sound, smell, disease, a sign) travels along a named type of connection with a step rule:
which connection, what it costs to cross, what it does on arrival. `layered_spine_note.md` has this as "one anatomy, many
webs". The kernel supplies the walk; the feature supplies the rule.

What a spreading effect does when it arrives is the hard part. Without a shared form, fire needs to know how to burn a crop,
a wood, a house, a store and a person, and each of those features needs to know about fire: the cost is hazards times
features. With shared forms it is hazards plus features:

| Shared form | Operations any feature may call | Per-kind row supplies |
|---|---|---|
| stock | reduce by a fraction, set back a stage, report the amount | how it burns, floods, is grazed, regrows |
| made thing | damage, destroy, report condition | materials, how it burns, what is left |
| living body | hurt, sicken, kill, report state | the body's own rules (DA-14) |

A kind may override the default for its form when its physics really differs. The forms are few on purpose; a fourth is added
only when a real effect cannot be expressed through the three.

### 6. What stays outside

- **Society** (claims, rights, households as institutions, law, office) refers to things by id and keeps its own connections.
  It may read the skeleton; the skeleton never reads it (DA-5).
- **Minds** (memory, beliefs, notes, attention) are keyed by a person's id and are private state of the minds part. A belief
  about a thing is not a connection in the skeleton.
- **The generator and the visualiser** are separate tools. They read the skeleton and the published facts through the same
  interface as a feature and import nothing else from the engine; the engine imports nothing from them (five such imports
  exist on the branch today).

### 7. How this differs from the scoped design

Mostly it refines it:

- One-way imports between the six parts, the manifest, "use what exists, build locally, promote at the second user", and
  ownership of writes (DA-20, DA-22) all stand.
- `feature_packages.md` §4.1 already sketches a manifest with fields per record and categories of kind. Section 3 here is
  that idea made strict and moved off the shared record.

It departs in two places, and both should be argued, not assumed:

1. **A larger kernel.** The scoped kernel names no world content at all. This one holds families and connection types. The
   case for it: structure that each feature defines for itself is exactly what forces an agent to read five features to
   change one. The case against: every family the kernel fixes is a decision that is costly to undo, and the list above is
   drawn from today's engine and will be wrong somewhere.
2. **Feature state leaves the shared records.** DA-20 and DA-22 keep the five records and police who writes them. This
   proposal empties them of feature state over time. That is a behaviour-neutral change to the saved state at each step, but
   it is a schema change at each step (DA-19: labelled, not a move commit) and it touches c2viz and every saved world.

### 8. Order, if it is taken up

Nothing here should start before the carving now queued on the branch is done, because carving shows which fields are truly
one feature's. After that:

1. Sort the 187 fields into the three bins, as a table reviewed by each owner. No code.
2. Groupings in one form, starting with water bodies (removes the copied fish stock) and wild areas.
3. Typed records and the load check, one feature at a time, each moving its fields into its own state.
4. Published facts with units, starting with the ones farming and herding exchange.
5. Shared forms, only when the first cross-cutting hazard (fire) is actually designed.

Each step is useful if the next never happens.

## Why

- **Locality is the stated aim, and import ownership does not deliver it alone.** On the branch the largest import cycle is
  36 modules and 21.8k of 44.0k engine lines, held open only by 75 imports inside functions; core imports farming from 17
  modules, building from 10, herding from 7; outside code uses 68 of building's names, 55 of farming's, 38 of herding's.
  Reads of records from outside their owner: parcels 378, buildings 353, people 218, containers 192, herds 109. Writes are
  at zero, which is what was targeted. Reads are what an agent has to load into context.
- **The shared records are where features meet.** Two features that never import each other are still coupled if both keep
  fields on `parcels` and one reads the other's. Private state keyed by id removes the meeting place.
- **Untyped things hide requirements.** Nothing says what a field parcel must carry, so each new feature discovers it by
  failing at run time, and each agent discovers it by reading every reader.
- **Extensibility was tested by trying to break it.** Roads with wear, rivers, seasons by region, disease, fire, a boat as a
  moving place, agent-founded hamlets, a second storey: each fits as a new kind, grouping or web without a new family. Three
  strain it and are listed under open questions.

## Alternatives considered

- **Keep the scoped design as is** (ownership of writes, removable wild and woods, the folder cut). Cheapest, and already
  under way. It makes writes safe; it does not shrink what an agent must read, and it leaves "what must a thing carry"
  unanswered.
- **An entity-component system** (every thing an id, every feature a component table, systems that query). This proposal is
  close to it for private state. It differs in keeping typed connections and families in the kernel: a plain ECS has no
  notion of "next to" or "part of", and the world here is a graph first.
- **A strict containment hierarchy** (world, region, village, parcel, room). Simple to reason about, and wrong for this
  world: a climate cell, a wild area and a village overlap without nesting. Hence groupings as parents that need not nest.
- **Put fire's data in fire** (fire attaches burn rates to other features' kinds). Keeps fire whole, but fire then names
  every kind and breaks when one is added. Rows declared by the kind's owner against a schema from the shared form keep both
  sides ignorant of each other.
- **Everything removable.** Rejected already in the instructions to the branch: only wild and woods are worth switching
  off; a slot for a feature that is always present is indirection with no payer.

## Open questions

1. **Is the larger kernel wanted?** This is the main decision. If no, sections 2 and 3 still stand on their own with the
   five records kept as the skeleton.
2. **The family list.** Is "stock" one family or should crops, trees and animals at large differ? Is a herd a grouping of
   bodies or a body with a count (today it is the second)?
3. **Three strains found in the stress tests:** a thing that is both a place and movable (a boat, a cart someone rides in);
   very large groupings whose members change every day (who is in earshot); and a quantity that flows along connections
   each day (water down a river) where "a read, not a push" costs a walk per reader.
4. **Where does the load check live,** and does a failed check refuse the world or only the feature?
5. **Saved worlds.** DR-1 says past runs reproduce at their commit, so no migration is owed; is a one-way converter for the
   worlds now in use still wanted?
6. **Who owns this.** It has no session code and no thread.

## Affects

If accepted: `spec/core/architecture.md` (what the kernel holds), the kernel and world-rules proposals above, the state
schema and its version, `c2viz/ENGINE.md` and every c2viz reader of the five records, `landgen` and `peoplegen` output.
Nothing in the spec changes while this is in discussion.

## History

- **9 Dec 2026:** proposed. Came out of a review of the restructure branch (at `adc5e16`) and a long conversation with Zach
  on what a feature is, what the kernel should hold and where state lives. Zach's framing, which the proposal follows:
  features "own the specifics and data attached to the skeleton, and what to do about it"; the kernel "is about the shared
  structure that everything interconnects onto ... the WHAT of the world"; "structure would have a lower bar" than state;
  and "we don't have types of things, that enforce what they need." The immediately usable parts were sent to the arch
  session as working instructions the same day; they are not repeated here.

## Sources

- The branch `claude/arch-overhaul` at `adc5e16`: schema v16; `cybertron2/engine/packages.py`; `engine/features/`;
  `engine/owners/`; `engine/waters.py`; `tools/arch_measure.py`; `tests/test_arch_ownership.py`, `test_arch_unplug.py`.
- Import and name-use counts: an AST trace of every import (top-level, in-function, dynamic, manifest strings) over the
  branch and over `main`, made in the review session; not committed.
- Decisions read: DA-5, DA-14, DA-18 to DA-23, DR-1, D2-353, D2-354.
- `architecture_overhaul.md` §2 and §8; `architecture_kernel.md`; `architecture_world_rules.md` §4 and §5;
  `feature_packages.md` §4; `overhaul_build_plan.md`; `docs/review/41_architecture/layered_spine_note.md`,
  `review_9dec_encapsulation.md`, `wild_split_map.md`.
