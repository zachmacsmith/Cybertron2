---
id: docs/cybertron2/proposals/world_skeleton.md
kind: proposal
updated: "2027-01-02"
---
# The world's skeleton: typed things, three levels of data, features that declare what they need

*proposal · discussion (9 Dec, revised 10 Dec and 2 Jan) · `docs/cybertron2/proposals/world_skeleton.md`*

> what the world is made of: typed things and links, three levels of data by who may write, features that extend types and declare what they need, checked at load; families as contracts


**Status:** discussion (revised 10 Dec 2026; section 11 added 2 Jan 2027). Nothing here is decided.
**Owner:** none yet. Written at Zach's request by the review session (code F since 2 Jan). The architecture overhaul ([[W-112 Priority thread b|W-112]], session arch) is the natural owner.
**Relates to:** [architecture_overhaul.md](architecture_overhaul.md), [architecture_kernel.md](architecture_kernel.md),
[architecture_world_rules.md](architecture_world_rules.md), [feature_packages.md](feature_packages.md),
`docs/review/41_architecture/layered_spine_note.md`, `docs/review/41_architecture/review_9dec_encapsulation.md`.
**Worked out in full in:** `docs/review/42_world_map/` (the whole engine mapped to this design, as checked data files), which is on
the branch `claude/wonderful-hopper-uh7o6f` only, 306 files, not on main.

## Summary

The restructure's aim, in Zach's words, is "to improve encapsulation / locality bc I'm finding that agents are getting involved
with too much context, alongside extensibility / abstraction." By 10 Dec the restructure had given twelve features a folder and
an interface, and moved their rules into them. What it had not done is say what the world is made of. So every feature still
meets every other at the five big records, a feature's content (its craft rows, verb rows, text) still lives in central files,
and the one measure that was pushed (reads of a record from outside its owner) punished legitimate reads and produced getters
that hide nothing.

This proposal says what should be designed, and in what form, so that locality follows from the structure:

1. **Typed things.** The kernel holds the world's shared structure: things, each of a type and a kind, and typed links between
   them. A type declares its fields.
2. **Three levels of data above structure, divided by who may write.** A *fact* of the world (anyone reads; several features
   change it through named operations). *State* of a thing (anyone reads; one author). *Bookkeeping* (its author only).
   Privacy is for bookkeeping. The rest is declared, typed and public.
3. **Features extend types and declare what they need.** A feature attaches its own typed record to a kind of thing, and
   states what it requires of other features' kinds. The requirements are checked when the code loads and when a world loads,
   so a missing piece fails before anything runs.
4. **Content lives with its feature and joins shared tables when loaded.** The milking craft is declared in herding. The
   crafts table is the sum of what the features contribute, assembled by one function in a fixed order, viewable from a
   command line and pinned by tests.
5. **Facts, webs and forms are three different things.** A fact sits at a place or a region and is read. A web carries
   something along a kind of link with a step rule. A form says what an arriving effect may do to a stock, a made thing or a
   living body.
6. **Society and minds stay outside the physical skeleton** ([[DA-5 People enforce|DA-5]]). They refer to things by id and keep their own links.
7. **The design is written as checked data before it is built.** The map in `docs/review/42_world_map/` is that design for
   the whole engine.

## The proposal

### 1. Types, kinds and links: what the kernel holds

The kernel holds three things: the **skeleton** (things and typed links), **time** (the calendar, the order of the day, keyed
draws) and the **record of change** (the one way to write, and the journal). It names no feature.

A thing has an id, a **type** (parcel, building, herd, body, water body, road) and a **kind** (a field, a wood; a camp, a
wattle house). A type belongs to one or more **families**, defined by what a thing of that family can do:

| Family | What makes it one |
|---|---|
| place | has neighbours; things can be at it |
| grouping | a parent of other things; a fact about the set lives on it once, and members read up |
| holder | can contain goods |
| body | lives, ages, has needs, dies |
| made thing | built from materials; wears; can be mended, damaged, destroyed |
| stock | an amount at a place or grouping that grows and is drawn down |
| mark | something left at a place that can be noticed later |

Features register kinds. The kernel never lists kinds.

The **links** the kernel knows: next to (place to place), part of (thing to grouping), at (thing to place), in (thing or
goods to holder), leads to (a directed or weighted way: a road, downhill for water). Three rules found by trying to break
the model:

- A link with state of its own, or more than two ends, is a thing (a road with wear; an agreement).
- A link that can be worked out from others is computed, not stored (a person's home; whether one place can see another).
- A feature may register a link type of its own (a beast led by a person). The kernel walks it without understanding it.

A thing's kind can change during a run (clearing turns meadow into a field). The kernel therefore announces three events of
a thing's life, which features subscribe to: made, changed kind, gone. A feature's record on a thing is created, checked
again, or retired when they fire.

### 2. The line between shared and private: three levels above structure

The levels differ by who may **write**. They do not differ by who may read, except the last.

| Level | Who reads | Who writes | Test | Examples from the engine |
|---|---|---|---|---|
| **Fact** | anyone | several features, each through a named operation | It would still be true and meaningful if the feature that last wrote it were removed. Someone standing there could observe it. | cover, height, wetness, snow lying, soil fertility, the head that grazed a parcel, smoke from a hearth |
| **State** | anyone | one feature, its author | It describes the thing in a way others use, but one feature knows how it changes | a standing crop's kind, stage and amount; a herd's head by class; a building's structure, condition, rooms and fittings |
| **Bookkeeping** | its author | its author | It is how a rule keeps count, not something about the world | calves accrued toward the next birth; the day a herd was last milked; plots dug toward the next strip |

Consequences:

- **Privacy buys one thing:** freedom to change a representation without telling anyone. Only bookkeeping needs it.
- **A fact needs an owner of its definition** (its type, unit and range) even when several features write it. That owner is
  the type, not a feature. Soil fertility is declared on the parcel; farming, herding and weather change it through `reaped`,
  `manured`, `dunged`, `leached`.
- **A query is for a rule, not for a field.** `standing(parcel)` stays a query because it is a rule. A building's name is a
  field and is read as one. The line between a feature and its callers is who owns the rule, not who may see the data.
- **What is measured changes.** Count writes from outside an operation, and reads of bookkeeping from outside its author.
  Do not count reads of facts and state.
- **Locality comes from the type definition.** An agent reads one small declaration per type, not every reader of a record.

"Private" here means no other feature's *rules* read it. Perception, the generators and the visualiser read facts and state
through the same declarations as everyone else, and never bookkeeping.

### 3. A feature extends types and declares what it requires

```python
# features/farming/types.py  (illustrative)
@extends("parcel", when=cover_is("field"))
class Crop:
    kind:   State(str)
    stage:  State(Literal["sown", "growing", "ripe", "stubble", "dead"])
    amount: State(float, unit="kg standing")
    _area_left: Bookkeeping(float)

# features/fire/manifest.py  (illustrative; fire is not designed)
REQUIRES = {
    "made thing": {"dry_mass": (float, "kg"), "ignites": Literal["never", "slowly", "easily"]},
    "stock":      {"dry_mass": (float, "kg per plot")},
    "parcel":     {"wetness": Fact},
}
```

This is a requires-and-provides contract. It is checked twice:

- **When the code loads, with no world.** Every registered kind of made thing must supply the row fire asks for. This runs in
  the tests, so a missing row fails in CI.
- **When a world loads.** Every thing in that world must carry the fields its type and its features' records require, with
  the right types. A world that fails is refused, naming the feature, the thing and the field.

Two rules keep the cost of a new feature from landing on every other feature: a requirement asks for a **physical property**
(dry mass), never a response to one hazard (how it burns); and a form may supply a **default by material**.

The check covers data that is present and typed. It does not check that a rule is right.

### 4. Content lives with its feature and joins shared tables

Today a feature's rules are in its folder and its content is not. Milking is herding's, and on 10 Dec it was still in
fourteen engine files outside herding: the craft row in the central data file (tagged as farming's), the dispatch inside
farming, the list of act names in knowledge, the trade in livelihoods, the text in the founders' words.

```python
# features/herding/content.py  (illustrative)
CRAFTS = {"milk": {"verb": "work", "requires": "a cow in milk", "yield": {"kind": "milk", "cows": 6, "each": 3.0}}}
ITEMS  = {"milk": {"weight": 1, "food": 0.256, "spoil": 1.0}}

# engine/tables.py
FEATURES = (land, weather, farming, herding, building, ...)     # one explicit, ordered list

def crafts(features=FEATURES):
    return merge_checked("crafts", [f.content.CRAFTS for f in features])
```

This is the registry pattern in its declared form: a feature exposes plain data, and one function gathers it from a listed
set of features. It is not self-registration at import, because the engine's determinism depends on the order of tables.
`merge_checked` refuses a name given twice and records which feature gave each row, so a command can show any table with the
contributing feature beside each row, and a test can pin each assembled table.

One line is held: **register data, not the order of what happens.** Tables of content are assembled from features. Which
feature's night step runs before which stays written out in the caller, because that order is a decision about the world.

The engine already has the mechanism, used for two features: the package manifest, the rows registry and the load check that
refuses two registries sharing a name ([[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]]). This extends it to all features for content.

### 5. Facts, webs and forms

These were blurred in the first version of this proposal and in the layered-spine note.

- **A fact at a place or a region.** Weather is not a web: it is a condition of a region that every place in it reads. Mud,
  snow, fertility and light are facts on a parcel. Each has a declared owner of its definition and named writers.
- **A web.** Something travels along a kind of link with a step rule. It carries a *copy* (a sign: smoke seen, a bell heard;
  the source keeps it), a *move* (conserved: water, a herd, goods; what arrives has left) or a *spread* (it changes what it
  reaches: fire, blight, sickness). Only four things in the world propagate: water, the senses, spread by adjacency, and
  contact between bodies. News is not one of them: it moves only with people and objects, which is what keeps ignorance real.
- **A form.** What an arriving effect may do, by family: reduce or set back a stock; damage or destroy a made thing; hurt,
  sicken or kill a body. Each kind answers in its own way. With forms, a new hazard costs one feature. Without them it costs
  one change in every feature it can touch.

Rules for webs: a sign carries an observable ("dark smoke to the west"), never a cause; anything in transit is saved state,
so a restart keeps it; the salience gate (is it a change, is it strong enough to wake someone) lives once, in perception.

### 6. Groupings in one form

A wild area, a water body, a climate cell, a village and the people who use a house are each a set of things with a fact
that belongs to the set. Each is a grouping with "part of" links. A fact about the set lives on the grouping once, and a
member reads up; nothing is pushed down. Groupings over the same places need not nest. A grouping made during a run (a new
household, a hamlet people found) is data.

### 7. What stays outside

- **Society** (claims, rights, households as institutions, agreements) keeps its own records and links over the ids of
  things. It may read the skeleton; the skeleton never reads it ([[DA-5 People enforce|DA-5]]). Where physics needs a set that society also cares
  about (who sleeps in this house tonight), the physical grouping is in the skeleton and the institution is in society.
- **Minds** are keyed by a person and are not links in the skeleton.
- **The generators and the visualiser** read types, facts and state through the declarations, and write a world that passes
  the load check.

### 8. The design is written as checked data first

Most of this can be designed before it is built. The form is one small data file per type, feature and table, in levels
where each refers only to the levels above, with a checker that enforces the rules of sections 2 to 4 on the design itself
and requires every field, table, verb and module of the engine to be placed exactly once. That map is
`docs/review/42_world_map/`. A file that survives review is most of a feature's manifest.

### 9. How this differs from the scoped design, and from what was built on 9 and 10 Dec

It keeps: one-way imports between the parts; the manifest; build locally and promote at the second user; one owner for
writes ([[DA-20 (Unconfirmed, 2 Jan|DA-20]], [[DA-22 (Unconfirmed, 2 Jan|DA-22]]); a folder and one interface for each feature ([[DA-23 Every feature lives in one folder under the engine…|DA-23]], [[DA-24 (Unconfirmed, 2 Jan|DA-24]]).

It departs in three places:

1. **A larger kernel.** The scoped kernel names no world content. This one holds types, families and link types. For: a
   structure each feature defines for itself is what forces an agent to read five features to change one. Against: every
   family the kernel fixes is costly to undo, and the list is drawn from today's engine.
2. **Reads are not the fault.** The locality queues ([[DA-24 (Unconfirmed, 2 Jan|DA-24]], [[DA-25 (Unconfirmed, 2 Jan|DA-25]]) drove down reads of a record from outside its owner. Under
   this proposal that is right for bookkeeping and wrong for facts and state. Two things done under those queues would be
   reversed: soil facts moved into farming's own record go back to the parcel as facts; getters that only wrap a public
   field are removed.
3. **Content registers; steps do not.** The instruction "no new slots for a feature that is always present" stands for the
   order of what happens and is lifted for tables of content.

### 10. Order, if it is taken up

1. Declare every field of every record at a level, with type and unit (the map does this as design).
2. Re-aim the measures: writes outside operations; reads of bookkeeping from outside its author.
3. Move content to its feature, one table at a time, with the assembled table pinned by a test first so the move changes
   nothing.
4. Add the two load checks.
5. Groupings in one form, starting with water bodies and wild areas.
6. Webs and forms only when the first feature that needs one is designed.

### 11. Types and families as contracts (1 and 2 Jan; under discussion, not Zach's decisions)

From a conversation on what a beehive would be. Where a point is Zach's it says so; the rest is the review session's answer to him.
Where this section differs from sections 1 and 3, this is the later thought.

**What set it off.** A small beekeeping feature was tried in a throwaway copy of the restructured engine. It worked from one folder and
three small core edits. It broke where section 1 says it would: the engine keeps fixed lists of what a thing can be, so a hive could
not be found by name, and a claim on one was accepted though the engine could not say where it was.

**A family is a contract.** Zach, 2 Jan: "Families are about requiring certain things (mechanisms, behaviors, data types etc) ... it
could be requires xyz mechanisms, xyz data and xyz explained?" So a family says four things:

| | For a made thing, say | What a check can catch |
|---|---|---|
| **what you must have** (data) | what it is made of, its weight, its condition | missing or of the wrong type |
| **what you must answer** (mechanisms) | being damaged, being mended | that there is an answer, not that it is sensible |
| **what you must explain** | what it is and does, in the words people in the world read; for builders, what it is for, what happens if nobody touches it, what it leaves out | that it is there, not that it is true ([[QA-5 Whether every feature declares a manifest|QA-5]]) |
| **what you get in return** | wear, mending, damage; being located, named, claimed and looked at | |

In the 10 Dec redesign the families did nothing: building and fixture were both made things, and each had its own copy of condition and
mending. With nothing to gain from a family, every type rebuilt its own.

**When a new feature asks something of a family,** the answer is looked for in this order: a **property** the thing already has; the
**family's default**; the **thing's own answer**. If there is none, loading fails and names what is missing. Defaults used are listed
("fire: 14 things use the default"), or a default hides that nobody thought about it. Zach's point (2 Jan) is that editing several
files is right when each answers "how would x new thing respond to y". The limit: ask what a fence is made of once, not how it takes
fire, then flood, then frost. A contract does not settle two features that are truly entangled, such as herds trampling a ripe crop.

**Features may declare new types,** not only new kinds, if the type joins a family there is (Zach, 1 Jan: "features can declare new
types or build on existing types"). Types do not inherit from types.

**Four rules for a type:**
1. A type or kind says what something **is**.
2. Where it is and whose it is are **links**.
3. What can change back and forth is **state**.
4. What people do with it is a **record the feature attaches**.

**Animal group is a type; a herd is one kind of it** (Zach, 2 Jan: "Is a herd not a type of a thing, not a fundamental thing
itself?"). Today's herd record mixes three layers:

| Layer | Fields today | Bees too? |
|---|---|---|
| any group of animals | count, place, home, fed or hungry, births, losses, what it split from | yes |
| this kind of animal | cows, bulls, oxen, in milk | no: a queen, honey, swarming |
| being kept by people | herders, driven, in the pack | partly |

Cattle, bees and wolves are kinds. Being kept is a record herding attaches, so wild and kept cattle are one kind. A kind picks how it
feeds and moves from a few patterns, and says what its number measures, since nobody counts bees. Most wild animals stay amounts per
area and become a group only when they act as one. People are individuals and not a group. A hive is three things: the skep (a made
thing), the colony (an animal group) and the honey (goods in a holder).

**Types in the 10 Dec redesign that break these rules** (`docs/review/42_world_map/target/types/`, on the review branch; the files are
not changed):

| Type | Wrong | Correction |
|---|---|---|
| stock | packs, heronries and lodges held as amounts, though a pack has a leader and a memory | to animal group; stock keeps spread-out wildlife |
| body | defined as a living person | a person is one kind of body |
| fixture | joins things that only share standing outdoors; the name is close to fitting | built structures only, renamed |
| fire | an unlit hearth counts; the kinds are where it burns | something burning; the hearth is a fitting |
| stretch of road | copies about a dozen of place's fields | a kind of place |
| place | settlement and camp are fixed kinds | worked out from who lives there |
| remains | in the family of things that live | out of it |

Smaller: pasture and meadow differ mainly by use; a cache is a hidden heap; some kinds of offer, agreement, claim and book repeat a link
or a state; the mind's two kinds are run settings; "track" repeats a field of the road. Nine types look right: building, institution,
knowledge, mark, meeting, person, region, water body, run.

**A living thing steps through its states** (Zach, 2 Jan: "Is each body / type of living thing like a little state machine, they have
hteir state, then they have needs or inpouts at different times that could potnetially change state, that might change other
aspects"). The idea, with the review session's working out:

- **Its state** is several conditions side by side, not one: hungry, with young and wounded can all hold at once, and some are amounts
  (nights without enough) with named steps on them (hungry, failing).
- **Its needs** are rows the kind declares: what, how much, how often, from which sources in order. The amount may depend on the state
  (a pregnancy, a day's heavy work, winter). Any living thing may have them; a kind may have none.
- **Inputs** are needs met or missed, and things that happen to it: a wound, a cold night, an infection, a remedy.
- **A step** works out every change from the state as it stood, then applies them together, so the result does not depend on which
  condition was looked at first. What one condition does to another shows at the next step.
- **A need's shortfall** goes to a condition, or to a modifier as shelter's does ([[DA-15 Shelter is a need in the needs table|DA-15]]).
- **Consequences** are declared on the condition: less work, less milk, a smaller yield, a death, a sign others can sense, a line felt.
- **How often** is declared. Today people, herds and wildlife all step once a day; a need may come due less often.
- **A group** steps as one with a count, so a consequence may take one head and not all.
- Never a feeling the person did not choose (the senses guide).

Today hunger is written three ways: a person's, a herd's nights without enough, and a wild kind's share of what it needed.

**The body grows inside and stays closed outside.** Zach, 2 Jan (spelling corrected): "the internals of people's bodily functions could grow
in complexity over time as I add new diseases or different health requirements ... in a way that does interact with the world but is
somewhat enclosed to editing that internal system itself". The review session's working out, not decided:

| Crosses the edge | What |
|---|---|
| in | what was eaten or drunk; work done; the night (cold, sheltered, slept); a wound; an exposure (close to the sick, foul water, a bite); a remedy or care |
| out | what it needs now; how much it can do; what the person feels; what others can sense; that it died; what it gives off to others |

- **Already decided ([[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]], 8 Dec):** the body is apart from the person, written only by its own processes, and read three ways: felt lines to oneself,
  signs to others, full state to analyses. The table and rules here add to that; [mind_and_body.md](mind_and_body.md) compares the two.
- **In play, nothing outside asks which condition a person has** (analyses may). Work asks how much they can do, never whether they are wounded. What others know
  comes only as signs, so this agrees with public facts: what shows is public, the cause is not.
- **Inside, conditions meet through a few shared amounts** (strength, reserves, warmth, and the like; decided, [[DF-2 A body's conditions affect each other through a few shared amounts|DF-2]], with a named
  link only where really needed), and do not name each other. A fever
  lowers strength and raises the food needed; so does a wound; the two together need no rule. Otherwise every new disease must be written
  against all the others. A special pairing may be written inside the body where it truly matters.
- **A disease has two halves.** What it does to a body is inside. How it travels (water, rats, closeness) is the world's: it ends in an
  exposure at the edge.
- **The test:** a new disease is one file inside the body and its words, with no edit outside, if it uses the exposures and effects there
  are. A new kind of exposure or need (thirst) adds one line to the edge, and that is a change to look at.
- **The main risk is choosing the wrong shared amounts,** since every condition is built on them. Start with very few, and try them on paper
  against hunger, a wound, a pregnancy, a fever and old age before building.
- **One body for people and beasts** lets a disease pass between them and hunger be written once. The cost: a change made for people can change herds,
  so each kind says which conditions it can have, and the herds' results are checked when the body changes.
- **How features plug in is learned here.** Zach pinned that features should be pluggable, "not yet sure how". Build the body and living things, add a
  fever and a named dog, write down each list they had to join, and design the plug-in from that. New features use the lists from the start,
  since agents copy the style they find; existing ones move when touched.
- **Today** people's hunger, wounds and missed meals are read directly in the night's step, yields, signs, the prompt, the household book and
  foraging, and a death from hunger is worked out in the night's step. What they want to know comes to the few things in the table.
- **Still open:** which shared amounts; how clear-headed the body leaves the mind, as one of them. Beasts use the same
  body (Zach, 2 Jan: "I think animals should share the same body system"). The mind, and the door between: [mind_and_body.md](mind_and_body.md).

**Not fitted to bees.** Other features that could come, tried on paper:

| Feature | What it strains | Result |
|---|---|---|
| a fever, in people and beasts | a condition added to kinds other features own; it spreads | fits: a condition row on living things, each kind's answer a default or its own |
| a dog with a name (today a fitting of a house) | one animal, known and led | **breaks "animal group"**: a living thing may be one or a group, and the steps must be the same for both |
| fruit trees | alive for years, no hunger, never moves | **breaks "every living thing eats"**: needs may be empty; growth and blight are states |
| thirst | a need met by a place, not a store | a need's source may be a place or a store |
| a boat | not alive; made, holds goods, is a place, moves | one type in three families; asks nothing of the living step |
| bees and hives | numbers that are not head; what they make | fits, with the number's meaning declared |

So the type above "animal group" is **living thing**, one or many, and a person is one.

**The test.** Two unlike features built as tests, a fever and a named dog, and the rest kept as paper checks, so the shape is not drawn round
bees. As first written: split the herd into its three layers, then add bees and hives. If that needs a core edit beyond the install list, or a
change to the animal-group code beyond a feeding or moving pattern, the line is in the wrong place. Bees do not test a new type: a boat
would, being a place that moves.

**Order.** Living things and made things first, since herds and buildings need them now. The rest when something asks for them.

## Why

- **Measured on 10 Dec, after two days of restructuring:** the number of engine files outside a feature that mention its own
  concepts had not fallen for any of eight concepts traced (milking 16 to 14 files, a ripe or sown crop 14 to 17, wattle 13
  to 23), though the lines mentioning them halved for herding, farming, roads and life. Rules had moved; content had not.
- **The reads measure misled.** Building's outside reads fell from 282 to 179 while the names it exported rose from 52 to
  57: one getter per field. A text count of mentions of the five big records was flat before and after (parcels 294 and 295).
- **Untyped things hide requirements.** Farming's typed record declares its crop as "a dict", with the keys in a comment.
- **Extensibility was tested by trying to break it:** roads with wear, rivers, seasons by region, disease, fire, a boat as a
  moving place, hamlets people found, a second storey. Each fits as a kind, a grouping, a web or a form.

## Alternatives considered

- **Privatise all feature state** (the first version of this proposal, and the direction of [[DA-24 (Unconfirmed, 2 Jan|DA-24]] and [[DA-25 (Unconfirmed, 2 Jan|DA-25]]). It makes
  writes safe and gives a clean count. It hides data that is properly public, turns every read into a getter, and put soil
  fertility inside farming.
- **Keep the five records and police writes only** ([[DA-20 (Unconfirmed, 2 Jan|DA-20]], [[DA-22 (Unconfirmed, 2 Jan|DA-22]] as scoped). Cheapest. It leaves "what must a thing carry"
  unanswered and content where it is.
- **A plain entity-component system.** Close to this for a feature's own records. It has no notion of typed links, and this
  world is a graph first.
- **A strict containment hierarchy** (region, village, parcel, room). Wrong for this world: a climate cell, a wild area and
  a village overlap without nesting.
- **Self-registering content** (a decorator at import). Simpler to write; order then depends on import order, and tables can
  only be inspected after importing everything.
- **One general propagation mechanism for every web.** The webs share a shape, not a base class: their links, time scales
  and what they carry differ.
- **Four consolidated layers** (ambient and surface, hydrology, ecology, a sensory bus), from the layered-spine discussion.
  The sensory bus is taken. "Ambient and surface" as one layer would rebuild the overloaded parcel, and "ecology" as one
  layer would merge features that were just separated; what crops, trees and wild animals share is a form, not a layer.

## Open questions

1. **Is the larger kernel wanted?** If not, sections 2 to 4 stand on their own over today's records.
2. **Who owns the definition of a fact two features write,** when it is not obviously the land's (dung, fodder, smoke)?
3. **The households question:** which physical groupings does physics need (who uses this house, who eats from this store),
   and where exactly does the institution begin?
4. **Three strains:** a thing that is both a place and movable (a boat); a grouping whose members change every day (who is
   in earshot); a conserved flow along links every day (water down a river), where reading up costs a walk per reader.
5. **Time.** Fire and anything that reacts within the day need a finer step than a day and a night. Design work on reacting
   within the day is paused ([[DA-21 (Unconfirmed, 2 Jan|DA-21]]). Webs that spread wait on it.
6. **Line of sight.** The engine holds a coarse height per parcel and downhill links, and the wild's areas summarise the
   land's grid; the full grid is not in the run state. Whether the engine runs on the full world decides whether "can see"
   is computed when a world is built or during a run.
7. **Failing a world or a feature** when a load check fails.
8. **Who owns this.** It has no thread of its own.
9. **Which clauses of [[DA-19 (Unconfirmed, 2 Jan|DA-19]] to [[DA-22 (Unconfirmed, 2 Jan|DA-22]], [[DA-24 (Unconfirmed, 2 Jan|DA-24]] and [[DA-25 (Unconfirmed, 2 Jan|DA-25]] hold** ([[QF-1 Which clauses of the six restructure rulings written by agents|QF-1]]). Agents wrote them; where this proposal keeps or departs from
   them (section 9), it is not weighing rulings of Zach's.

10. **How much a family may ask** before adding a simple thing means answering thirty questions (section 11).
11. **Whether pasture and meadow grow differently,** before they are made one kind.

## Affects

If accepted: `spec/core/architecture.md` and `spec/architecture/kernel.md` (what the kernel holds; [[DA-24 (Unconfirmed, 2 Jan|DA-24]] and [[DA-25 (Unconfirmed, 2 Jan|DA-25]]'s
measures), `spec/core/world_schema.md` (fields gain a level, a type and a unit), the kernel and world-rules proposals above,
`c2viz/ENGINE.md`, the output of `landgen` and `peoplegen`. Nothing in the spec changes while this is in discussion.

## History

- **9 Dec 2026:** proposed. From a review of the restructure branch (at `adc5e16`) and a conversation with Zach on what a
  feature is, what the kernel should hold and where state lives. Zach's framing: features "own the specifics and data
  attached to the skeleton, and what to do about it"; the kernel "is about the shared structure that everything
  interconnects onto ... the WHAT of the world"; "structure would have a lower bar" than state; "we don't have types of
  things, that enforce what they need." That version put state in three bins: structure, published facts, and private
  feature state read by no one else.
- **9 Dec 2026, later:** stress-tested. Four breaks: "read by no one else" is false (perception, the generators and the
  visualiser read feature state); published facts were said to have one writer and several; a kind can change during a
  run; households appeared on both sides of the line between physics and society.
- **10 Dec 2026:** revised, after two days of the restructure and Zach's objection: "Why should that not be public? if
  anything could interact with it? ... I feel like the solution is in design and more clearly defining the required
  interface / data / interactions of each type of things than JUST privatisation of everything." The three bins became
  three levels divided by who may write; privacy kept for bookkeeping only. Added: features declare what they require,
  checked at load (Zach: "so things can fail at 'compile time' so to speak if everything needed by a feature isn't
  implemented"); content with its feature, joining shared tables when loaded and viewable by tests and a command line
  (Zach); facts, webs and forms told apart, after the layered-spine discussion; the events of a thing's life; the design
  as checked data. The four breaks are answered in sections 1, 2 and 7. The whole engine was mapped to this design in
  `docs/review/42_world_map/` the same night.
- **2 Jan 2027:** brought to main with Zach's yes, still under discussion. [[DA-19 (Unconfirmed, 2 Jan|DA-19]] to [[DA-22 (Unconfirmed, 2 Jan|DA-22]], [[DA-24 (Unconfirmed, 2 Jan|DA-24]] and [[DA-25 (Unconfirmed, 2 Jan|DA-25]] marked unconfirmed
  ([[QF-1 Which clauses of the six restructure rulings written by agents|QF-1]]; `docs/review/41_architecture/unconfirmed_rulings_2jan.md`). Nothing in the design changed.

- **2 Jan 2027, compared:** section 11's body set beside [[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]], [[DA-15 Shelter is a need in the needs table|DA-15]] and the overhaul's section 6, which it had not cited.
- **2 Jan 2027, mind and body:** the body's risk, its sharing with beasts and how plug-ins are to be learned from it added; the mind in its own proposal.
- **2 Jan 2027, last:** the body closed outside and free to grow inside, at Zach's wish; its edge and its shared amounts are proposals. Zach
  pinned public facts, and features being pluggable with the how left open.
- **2 Jan 2027, later still:** Zach confirmed types of thing for the overhaul ("1 yes"), and needs as one table ("5 definitely"), with
  needs by state and kind and living things as small state machines. Section 11 gains that and six features tried on paper, after "we
  don;t want to now overfit to bees as our example"; two of them changed the design. The details are the review session's, not decided.
- **2 Jan 2027, later:** section 11 added with Zach's yes ("yes, add those ideas to the skeleton proposal"), under discussion: families
  as contracts, how an answer is found, features declaring types, four rules for a type, animal group in place of herd, seven types to
  correct. How the idea was first had (16 Nov), dropped (8 Dec) and had again is in
  `docs/review/41_architecture/design_ledger_2jan.md`.

## Sources

- The branch `claude/arch-overhaul` at the commit named in `docs/review/42_world_map/inventory.json` (world schema 18), and
  at `adc5e16` for the first version; `main` at `3e5a9173` as the state before any restructuring.
- Counts in "Why": syntax-tree and text traces made in the review session over both commits; not committed.
- Decisions read: [[DA-5 People enforce|DA-5]], [[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]], [[DA-18 The engine's restructure is built on one long-lived branch|DA-18]] to [[DA-25 (Unconfirmed, 2 Jan|DA-25]], [[DR-1 Substitute, don't layer|DR-1]], [[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]], [[D2-354 The architecture is a healthy balance, not a strict one|D2-354]].
- `architecture_overhaul.md` §2 and §8; `architecture_kernel.md`; `architecture_world_rules.md` §4 and §5;
  `feature_packages.md` §4; `docs/review/41_architecture/layered_spine_note.md`, `review_9dec_encapsulation.md`.
- `docs/cybertron2/guides/senses.md` for what a sign must be.
