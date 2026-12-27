# The second locality queue: Zach's redirect of 10 Dec (DA-25, amends DA-24; thread WA-21)

Zach's instruction, as given (from a review), kept whole. The work notes are in `locality_queue.md`; the report in
`end_of_day_9dec.md`.

---

Redirect for the restructure (WA-21). Record it as my decision, amending the locality queue (DA-24). Work through it in order, all
night, without waiting for me.

## Why the redirect

The first queue is done and the small physical features are nearly carved. That went well. But breadth is no longer where the gain
is. Three things have not moved, and they are what still makes an agent read too much:

1. Building's record is still public. 281 reads of it from outside its folder.
2. Sixteen core files are both stood on by features and import features. This is what the import cycle really is, and it broke the
   load check on e90950fe3 and 055443a7d.
3. Several interfaces export their internals, not questions.

Finish gear and processing, merge them, and then stop carving new features until this queue is done.

## The goal, unchanged

Locality. An agent changing one feature reads that feature's folder and a few small interfaces, and nothing else. A good interface
name is a question a caller would ask or an event that happens, taking ids, returning answers. It is not a formula piece, a constant
the caller does arithmetic with, or a function the caller must hand the raw record to.

## How to keep going

- Do not stop to ask me. Where a choice is open, take the default that best serves the goal, record it as an ask with "default
  taken", and carry on.
- If an item is blocked, record why, move to the next, and come back.
- Keep the behaviour check identical on every commit that is a move or a reshaping (DA-19). Label any behaviour change as one, in its
  own commit.
- Run the full test suite before each merge to the main lane, not only the touched modules.
- At most three lanes at once. Never two lanes that both change saved state.

## Rules for this queue

- **R1. Ids in, answers out.** A public function takes an id (or a place, or a person's name), never a record the caller fetched. If
  a caller reads s["<record>"] in order to call the feature, the query is wrong.
- **R2. One question, one call.** If a caller makes three or more calls to one feature to assemble one answer, or does arithmetic on
  a feature's constant, the feature gets one query that returns that answer.
- **R3. Callers and floor.** A core file is either floor (features stand on it) or caller (it runs features). Floor files name no
  feature. Features import no caller file. A helper a feature needs from a caller file moves down into a floor file.
- **R4. Do not add a general mechanism to do this.** No new registry, slot kind or event system unless two items below need the same
  one; then build it once, small, and say so in the notes.
- **R5.** An interface name used by no engine code is removed from the interface. Tests that need it move into the feature's folder.

## The queue

### 1. Building: make the record private

Now: 52 names used from outside, 281 outside reads. Callers do BL.floor(b), BL.level(b), BL.room_for(b, stock, item) with a record
they fetched themselves, then read fields off it. The fields read most from core are stock, fittings, node, structure, name, parcel,
unfinished, smoke, fire, condition. The files with the most reads are verbs, process, founders, night, book, things, signs, here,
perceive, and the wild's groups and weir.

Do:

- a. Change every public query to take a building id (R1).
- b. Move the logic that is building's out of core:
  - night.py decides warmth from b["structure"] == "camp" and floor space, and maps levels 0 to 5 to shelter words. Building answers
    shelter for a sleeper: the state word and the warmth.
  - verbs.py runs fitting wear as wear_on, wear_factor, wear_by_use and worn_words around its own arithmetic. Building answers one
    call for work done at a fitting: the output factor, the words, and the wear applied.
  - stores.py computes free floor from floor, fitting_spaces and footprint. Building answers the free space.
- c. Replace the remaining direct field reads with named queries, a few per commit, lowering the ratchet each time.

Done when: outside reads are under 30, each of the rest listed with its reason; names used from outside are under 35; no core file
tests a structure type by name; and adding a new structure type would touch only building's folder and data rows. Show that last one
with a real change.

### 2. Callers and floor: the sixteen files

First add the measure to tools/arch_measure.py and a ratchet: the count of core modules (engine, outside features/) that are imported
by any feature module and also import any feature module, counting imports inside functions. It is 16: agreements, book,
bots_livelihood, here, knowledge, layout, lore, memory, night, perceive, process, renewal, signs, things, verbs, world. The target is
0. This replaces the size of the largest cycle as the number to watch; keep reporting the cycle, but do not treat its growth from
splitting files as a regression.

Work the list in this order, one file per commit series:

- a. here.py (the place view). 12 feature modules import it; it imports building, herding and life. It wraps nine herd lookups one
  for one (at, names_at, place, counted_at, tag_of, by_tag, find, leading, pack_ox_for) and seven life calls. Take the
  feature-specific methods off the place view. The code that needs herds at a place asks herding; herding still uses the place view
  to read the world.
- b. world.py (the state). It imports five features for seeding, primitives and a person's carried weight and units. Seeding and the
  primitives table belong to a caller: move them to the file that builds a world, and leave the state naming no feature. The
  person's carried weight and work units that depend on life are asked of life by whoever needs them.
- c. knowledge, layout, things, process, renewal, agreements, book, lore, memory, bots_livelihood: each names one or two features.
  For each, either the feature-specific part moves into that feature, or the file is a caller and the helper that features import
  from it moves down.
- d. signs, verbs, night, perceive. These are callers and may name features. The fault is the other direction: feature modules import
  them (signs by 6, perceive by 3, verbs by 2, night by 1). Find what each feature takes from them and move that helper into a floor
  file.

Done when: the count is 0, or each file left is listed with why; and importing any single engine module first, in a fresh process,
succeeds. Add that as a test over every engine module, so load order cannot break silently again.

### 3. Narrow the wide interfaces

- a. Farming (41 names). The verbs file still assembles the shared-field code from LAND, holdings, names_of and possessive, and
  clearing from fertility, base and became_field. Each becomes one act of farming's. Remove the names no engine code uses.
- b. Life (23 names). The place view builds a person's life status from on, dial, in_gap, lifespan, showing, grows_in and age_line:
  one status query. lifespan and MINOR are read by 6 and 4 modules that do their own age arithmetic: replace with queries (is this
  person a minor, what stage).
- c. Herding (37 names). After 2a, check whether its lookups collapsed. Remove the two raw reads left: the wild's groups file reading
  herd parcels, and founders reading count.
- d. Stores. One module still imports past its interface. Fix it.

Done when, per feature: no caller does arithmetic on a feature's constant, no caller makes three or more calls for one answer, and
the ratchet is lowered.

### 4. One entry for the tools

The capacity model and the rotation tool import formula pieces: from farming weed_gain, soil_step, fallow_gain, manure_gain,
fail_chance, crop_base, projected_ripe, frost_kills, ground_mult, started; from the woods trees_step, young_step, shed_a_night; and
others from life and building. Any change to how soil or trees work breaks them.

Give each feature one projection entry (for farming: the yield and soil of a rotation over a number of years; for the woods: the
stand over a number of years) that runs the feature's own step code. The tools call that and nothing else. Remove the formula pieces
from the interfaces. The tools' outputs must not change; show it.

### 5. Tests behind the interfaces

Tests use names that are not public: herding 26, farming 11, building 9, life 9, the wild about 150, and 106 underscore names in all.

- a. A test of a feature's internals moves into the feature's folder (engine/features/<name>/tests/), where it may import anything of
  its own.
- b. A test outside the folder uses the interface only.
- c. Add one test per feature that reads every name its interface lists, so a name that was removed or misspelt fails at once. The
  interfaces load behaviour on first use, so nothing else catches this.
- d. Ratchet: underscore names used from outside a feature's folder, tests included, to 0.

### 6. Make lanes cheaper

Every lane conflicts in tests/test_arch_ownership.py and tools/arch_measure.py because all the numbers live in one table. Move each
feature's ceilings into a small file in its own folder, read by the one test. Do this early if you run lanes for items 3 to 5.

## What can run in parallel

- Item 1 on its own lane from the start.
- Item 2 on the main lane. It touches the shared core files, so nothing else that edits here.py or world.py runs beside it.
- Items 4 and 5 can each be a lane once item 6 is in.
- Item 3 follows 2a, on the main lane.

## When the queue is done

1. Resume carving the remaining physical features, smallest first, but each one must meet rules R1, R2, R3 and R5 before it is called
   done.
2. People and containers. Their records have 218 and 192 outside reads and nothing has touched them. Do not move code. Write named
   queries on their owners for the reads that recur most, replace those reads, and lower the ratchets. Report the ten most common
   remaining read patterns for each, so I can decide what they should become.
3. Parcels: the same, for its 367 outside reads. Report which fields are read by which features.
4. Always available: lower any ratchet with slack, hoist imports inside functions that are now safe at the top, delete code nothing
   calls.

## Do not

- Do not make another feature removable. Only the wild and the woods are.
- Do not change behaviour to make a carve easier. A demonstration change is one small labelled commit, and not one you picked because
  it fits; pick the change most likely to leak out of the folder, and say whether it did.
- Do not rewrite history on a branch a lane has forked from.
- Do not start design work on goods with identity, society, or reacting within the day (DA-21 still holds).

## The demonstration changes so far

Six behaviour changes went in as demonstrations on defaults taken: beasts housed in stalls do not graze; grazing eats down a dead
standing crop; dead wood rots slower in winter; a painted line on wattle fades with a lost level; a water body's fish rate weighted
by its parcels; tracks on a marsh stretch sunk in mud. List them in one place with their commits and asks so I can accept or revert
each. Make no more of this kind until I have.

## Report

When you stop, and at least every four hours, write to the end-of-day report: per item, done or not and the evidence; the table of
numbers (outside reads per record, names per feature, the two-way core files, imports inside functions, the largest cycle); every
default taken; what was harder than expected; and whether the full suite passes, with the count.
