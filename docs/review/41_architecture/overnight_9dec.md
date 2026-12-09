# The overnight run of 9 to 10 Dec on the restructure (WA-12, under WA-11)

Zach's instruction (9 Dec), kept here so the run can be re-read after any compaction. Decisions: DA-19 (the bar, QR-5), DA-20
(record ownership, QR-6), DA-21 (what is paused, QR-7).

## The instruction

> Work through the night on the restructure and keep going until I explicitly tell you to stop. Don't stop to ask me anything:
> where you would ask, take the default you'd recommend, record it as "default taken", and continue.
>
> THE GOAL. A change to one feature or one record should touch only that feature's or owner's own files, plus at most one
> registration. In order of priority: encapsulation and locality first; abstraction and extensibility follow from them and are
> checked, not pursued separately.
>
> 1. MEASURE FIRST (on the AST, not text matching; ratchets that may only fall): writes to each record kind from outside its owner
>    (any spelling); reads from outside the owner; the largest import cycle; imports placed inside functions; each package's
>    imports into the engine; slot kinds per package. During the restructure, access from outside the owner is the measure that
>    moves.
> 2. RECORD OWNERSHIP. One owner per record, with named operations. Writes from outside the owner are banned now. Reads from
>    outside are counted and may only fall. Each record's defaults are declared once, at load. Operations must mean something in
>    the world (herd.lose, herd.calve), not a setter per field. The same job written in several places (LR-1) becomes one
>    operation under its owner. Pilot on herds. After herds, write a report: the list of named operations and the before and after
>    counts. Then continue to the body, goods, people, buildings, parcels.
> 3. THE BAR. Commits that only move code leave the behaviour check identical. Commits that change behaviour say so first, then
>    show the fields that differ. If a move changes output, find the cause before anything else: order of events only: relabel it,
>    and record the cause and the differing fields; an old bug exposed: fix it in its own behaviour-change commit; otherwise the
>    move is wrong: fix the move. Never relabel without a stated cause.
> 4. TESTS. Tests for an owned record go through its operations and queries. A move commit does not change an expected value.
>    Tests are rewritten in their own commits, not mixed with code.
> 5. ABSTRACTION AND EXTENSIBILITY, AS GUARDS. Don't move another package until wild's slots are merged into a few general hooks
>    (most are its old call sites renamed), checked against declared signatures at load. Only after ownership of the body and
>    goods: move a second package. Report how many new slots it needed and how many edits outside its own folder.
> 6. PAUSED. Design work on goods with identity, society and within-day reactions. Deleting features (QA-60). Nothing here waits
>    on QA-20, QA-25 or QA-40.
>
> ORDER: 1) the ratchets of point 1; 2) the cheap structural cleanups: hoist the imports that can move to the top without a cycle,
> fix the clashing aliases (PK means packs and packages); 3) the herds owner, then the report; 4) the body and goods owners,
> unifying their duplicated jobs; 5) people, buildings, parcels; 6) merge the slots; 7) the second package.
>
> HOW TO WORK. One small commit per step on claude/arch-overhaul, pushed after every commit. Rebase onto main when you start and
> every few hours. Never push to main. Records land through records-only pull requests. If a step can't be made to pass: revert
> it, record why under WA-11, and move to the next step.
>
> REPORTS: a thread for the run under WA-11, active; each milestone (steps 1 to 7, and every few hours) a child thread linked
> waits_on the one before, closed with what was done, the counts before and after, and what is next; the run thread's next set to
> the latest milestone. A default taken: an ask under that milestone, closed --by default. A step reverted: a deferred item under
> the run thread. The herds report and the second package's slot count in that milestone's closing note; longer detail here.

## Log

(Milestones are appended below as they close.)

### Milestone 1 (WA-13): the ratchets, closed 9 Dec

`tools/arch_measure.py` (counts on the syntax tree) and `tests/test_arch_ownership.py` (ceilings that only fall), commit a5ac7d3f5.

| record | writes outside its owner | reads outside its owner |
|---|---|---|
| containers (goods) | 175 | 196 |
| parcels | 105 | 382 |
| people | 86 | 221 |
| buildings | 83 | 352 |
| herds | 42 | 85 |

Largest import cycle 44 modules; imports inside functions 1135; wild into the engine 146 statements naming 27 modules; wild's slot
kinds 44. What counts as a write: any store, delete or mutating call through `w.s`, an alias of it, a view's live records or a name
bound to any of these, and every primitive by the kind it changes; a write through a function's parameter is not seen (the
measure's known blind spot).

### Milestone 2 (WA-14): cheap structural cleanups, closed 9 Dec

- **Aliases, one module each.** 29 clashing short names renamed on their minority side (`packages` is now `PKG`, `packs` keeps `PK`;
  `craft_lines` CLN, `wild.ecology` WEC, `scheduler` SCH, ...). Commits f9e4755d5, e157b488c, ecad36944 (tests alone), check
  e75a7380a.
- **Imports to the top.** Every function-level import that can sit at its module's top without closing a cycle in the top-level
  graph moved there (the package manifests' dotted paths count as edges). Commits cd690541d and check 48f8a7829.
  - imports inside functions 1135 -> 424; repeats deleted 19; kept 464 names (would close a cycle, in a try, or the engine's
    imports of wild);
  - wild's import statements into the engine 146 -> 137;
  - the largest cycle stays 44: those edges existed inside functions; breaking it needs the owners, not moves.
- Behaviour check identical on all six worlds (state, prompts, reply schemas, act tours); suite 988 passed.
- Default taken: none.

### Milestone 3 (WA-15): the herds' owner and its report, closed 9 Dec

**The owner.** `cybertron2/engine/owners/herds.py`, a leaf module: it imports only `tags`, so it sits outside the import cycle
and any module may import it. Every write to `s["herds"]` goes through it. Acts call an operation through `here.do(op, ...)`
(acts do not reach the world behind `Here`); the night, the roads and the wild call it with the world.

**Named operations (31), each a thing that happens to a herd:**

| group | operations |
|---|---|
| load (defaults declared once: `DEFAULTS`, `ROLES`) | `seed`, `tags_at_start` |
| coming to be | `p_new_herd`, `p_split_herd` (the store's primitives), `apart`, `break_off`, `tag_new` |
| beasts come and go | `lose(n)`, `calve`, `part`, `merge`, `gone`, `recount` |
| body | `hunger`, `gestate`, `lactate`, `sicken`, `ate` |
| work on it | `watch`, `tend`, `milk`, `driven` |
| where it is | `move`, `settle`, `along`, `strayed`, `onto_road`, `off_road`, `in_with` |
| led as a pack beast (D2-136) | `pack`, `led`, `unled`, `on_road_again` |

Queries: `head`, `herd_words`, `ROLE_OF`, `ROLE_WORD`.

**Counts before and after** (`tools/arch_measure.py`):

| measure | before | after | cause |
|---|---|---|---|
| herd writes outside the owner | 42 | **0** (banned: the ceiling is 0) | |
| herd reads outside the owner | 85 | 109 | herds.py was the owner before; its 29 reads now count (QA-63) |
| wild's imports into the engine | 137 statements, 27 modules | 138, 28 | its herd deaths call the owner (QA-62) |
| largest import cycle | 44 | 44 | the owner is a leaf (QA-61) |
| imports inside functions | 424 | 424 | |

Where the 109 reads are: herds.py 29, farm 18, perceive 11, signs 11, wild/layer 10, roads 9, here 6, verbs 3, the rest 1 or 2.

**Duplicated jobs made one (LR-1), each its own behaviour-change commit:**
- `lose(n)` replaces `lose(dry=)` and `die_off`. A dead cow's milk now goes with her everywhere: predation, sickness and road
  deaths left it behind (4 cows in milk, one killed: 3 cows, 4 in milk), and slaughter capped one cow too low (3 cows, 2 in milk),
  an old bug. Now 3 and 3 (2e4ad4502).
- `merge` replaces `round_up`: strays rounded up on the road now bring their milk back (before: the herd 4 cows, 2 in milk, the
  empty group 2 in milk; after: 4 and 4) (9d524717e).
- Both: the behaviour check's six worlds unchanged, none meets the case in six days; shown on a constructed herd.

**Tests** go through the operations (a71b7363a): eighteen writes in seven files; three tests that gave the cattle oxen after
load now load a world written with them. Kept: statistical tests that restore a herd to the same start before each sample.

**Defaults taken:** QA-61 (a leaf module per record, acts through `here.do`), QA-62 (the wild's ceiling +1, with its cause),
QA-63 (the reads ceiling +24, with its cause).

**Next:** milestone 4, the body and goods (containers) owners, unifying their duplicated jobs: drawing a need from ordered stores
(the night's eating, acting's consume, verbs' top-up, house fires, smoke, fodder, a pack ox's hay, an open fire), carry capacity,
ration weights.

### Milestone 4 (WA-16): the goods, the dead, the set things and the body, closed 9 Dec

Four leaf owners, each the one writer of its record or of its fields on another's (a facet, counted by `(kind, field)` in
`tools/arch_measure.py`):

| owner | holds | its operations |
|---|---|---|
| `engine/owners/goods.py` | containers, their goods, wear and pieces | primitives transfer, create, destroy, wear, new_thing; load hands, stock, lying, kept_from_the_start, given; query amount; `use_up`, `fetch` |
| `engine/owners/dead.py` | what becomes of remains and carcasses | cairn, under_cairn, in_grave, by_the_road, dug_at, burnt, eaten, dug_open, cached, birds |
| `engine/owners/sets.py` | a set thing's state, catch and laid gear | sprung, spent, iced, thawed, night, tended, taken_up, set_again, moved; caught, catch_now, catch_gone, emptied, robbed, robbed_in_the_night; worn, pieces_now, gear_left, lost, laid_now; primitive gear_night |
| `engine/owners/body.py` | a person's body | primitive harm; walked, tired, slept_out, grew, conceived, lost_child, delivered, cared |

**Counts before and after** (`tools/arch_measure.py`):

| measure | before | after | cause |
|---|---|---|---|
| container writes outside the owner | 175 | **5** | the five left are gear's pieces (lay, unlay, rot, mend), deferred to goods with identity (LA-5) |
| container reads outside the owner | 196 | 192 | |
| people writes outside an owner | 86 | 70 | the body's fields and harm |
| people reads outside an owner | 221 | 222 | a hunger read on a harm line, uncounted while harm was a write |
| wild's imports into the engine | 138 statements | 142 | the wild's writes to goods, the dead and set things now name their owners |
| largest import cycle | 39 | 39 | the owners are leaves |
| imports inside functions | 422 | 422 | |

**Duplicated jobs made one (LR-1):**
- *What one may take from a store* (goods less what the book holds back), written in six places: `book.free`, `here.free` (pure).
- *A need met from stores in order*: `goods.use_up`, used by the night's eating, a craft's inputs (`acting.consume`), fuel
  (`forests.burn`: house, open and smoke fires; the smoke fire's own loop gone) and a herd's fodder. Stated changes: fuel's and
  fodder's amounts are no longer rounded (to six and four places) before they are destroyed; the stores are still rounded.
- *Goods brought to hand from stores*: `goods.fetch`, the top-up before giving (pure).
- *Ration weights*: the bots plan by the night's rule (`life.ration_factor`) where they had their own (a youth 0.6 against the
  night's 0.8 since D2-330; no child, infant or pregnancy). A stated change to the bots' plans.
- All: the behaviour check's six worlds unchanged; the full suite 988 passed at each step.

**Not made one, asked:** a house fire burns from one store alone while the smoke fire pools store and woodpile, and the person is
told the pooled figure (QA-65); what one can carry is the best of foot, pack, cart and ox in the engine but added together in the
wild's hunt (QA-66). Both kept as they are by default. A pack ox's hay is one destroy, not a loop: left.

**Defaults taken:** QA-64 (an owner's primitive applied is a call of the owner), QA-65, QA-66.

**Next:** milestone 5, the people, buildings and parcels owners.

### Milestone 5 (WA-17): the people, buildings and parcels owners, closed 9 Dec

Four more leaf owners, each the one writer of its record (or, with facets, of its fields on another's):

| owner | holds | its operations |
|---|---|---|
| `engine/owners/people.py` | a person's record apart from the body | load person, placed, seeded; primitives depart, arrive, transit, partner; the way (chose, carried, by_day, noticed, delayed, stopped, turned_back, passed, came_in); saw_home, guarded, minded_by |
| `engine/owners/buildings.py` | a building's record; the shelter levels' tables | load building, monument, seeded, refloored, levelled, fitted_as; at_level, lost_condition, repaired, fell_in, broke, mending; works, rooms_now, rebuilt_in, finer, fitting_work, fittings, unfinished, finished; described, line_written, line_gone, line_faded, changed; door, fire_died, fire_tonight, went_off, boiled |
| `engine/owners/holdings.py` | a field's holdings (moved whole from farm.py) | the holdings' queries; sync; primitives set_share, shares; reaped; crop_now, soil_now, broken_now, dead_now, crop_ended, strip_dug_now, strips_now |
| `engine/owners/parcels.py` | a parcel's ground, stocks, fence and the day's marks | load parcel, joined, stock_made, stock_gone, stock_seeded; primitives draw, add_res, set_res; stands, dead_wood, dunged, bears, year_swing; became, clearing, clearing_built, cleared_for_building, cleared_to_field; fence; hunted, slaughtered, fought |

Facets (a feature the one writer of its fields on another's record): a building's smoke and the fire that hit it (process.py),
a fitting's wear (wear.py), a raid or theft (settle.py), vermin and a weir's sections (wild/layer.py), a weir's work and gap
(wild/weir.py); a field's works (farm.py).

**Counts before and after** (`tools/arch_measure.py`):

| measure | before | after | cause |
|---|---|---|---|
| people writes outside an owner | 70 | **12** | 21 were the measure mapping learn and the household primitives to people (now know, institutions); the 12 left are death and birth (LA-6) |
| buildings writes outside the owner | 83 | **1** | a weir's crew, gap and sections, the wild's fields, written by world when a building is made (LA-7) |
| parcels writes outside an owner | 105 | **1** | 17 were the measure (copies counted as records); the one left is plots changing hands, which moves claims and holdings at once (LA-10); three building raises now count under buildings |
| buildings writes, after the raise remap | 1 | 4 | `raise` makes a building; world._new_building is not yet a leaf (LA-11) |
| offers writes | 9 | 5 | the measure: an agreement's legs made anew from an offer's |
| people reads | 222 | 218 | |
| buildings reads | 352 | 353 | the measure: a comprehension's name no longer an alias outside it |
| parcels reads | 382 | 378 | |
| imports inside functions | 422 | 414 | the holdings' and the stocks' primitives out of world; the weir reads the levels from the owner |
| wild's imports into the engine | 142 statements | 146 | the wild's writes to parcels now name the owner (four files) |
| largest import cycle | 39 | 39 | the owners are leaves |

**The measure, made truer twice:** a name bound in a comprehension stands for records only inside it; a name stands for what it
was last bound to, and a new list of records is not a record (so `wk = dict(wk)` before a change, or today's kills gathered in a
new list, is not a write). Both lowered counts only; no site appeared.

**Duplicated jobs made one (LR-1):**
- *A building's level and condition together*: `at_level`, used by the shelter's breaking (`set_level`, which keeps the camp's
  clamp), a mend and a weir's mend; each had its own three writes.
- *A building's rooms and its size*: `rooms_now` (four sites wrote both).
- *Today's list of a mark on the ground* (a hunt's kills, a slaughter's, the night's fights): `_today`, used by four sites in
  verbs, farm, settle and the wild that each rebuilt it.
- *What a building's people will notice changed*: `changed`, used by the writing verbs and the night's fading (the verbs' own
  `_changed` gone).
- All: the behaviour check's six worlds unchanged and the full suite green at each verified step.

**What routing did not finish (deferred):** several operations still take a shape the caller builds (a building's works, a
fitting's work, a mending; a holding's crop; a fence), so a change to that shape still touches the caller (LA-8, LA-12); the
fence is one feature spread over farm.py, herds.py and perceive.py (LA-12); tests set buildings' fields straight into the store
(LA-9).

**Next:** milestone 6, the wild's slots merged into general hooks, with death and birth, a building made and a parcel's plots
changing hands as one event each that the owners answer.

### Milestone 6 (WA-18): the wild's slots merged into general hooks, closed 9 Dec

**What a manifest fills now (engine/packages.py):** three kinds of slot, every reference checked at load from its source (no
package code imported to check it; QA-67, amended to what was built):
- **5 hooks, 25 declared points**, each with the positional arguments the core passes: `work` 7 (lead, check, meet, extra,
  notices, ready, tend), `day` 6 (dawn, plans, act_cost, after_acts, taught, bot_spare), `signs` 6 (place, parcel, parcel_context,
  facts, kill_reading, practised), `building` 3 (made, line, fitting_rate), `place` 3 (spate, rats, stocked). The core reads
  `hook("work.lead")`.
- **2 keyed records, 8 declared parts:** `renewal` (a rule: rule, context, after) and `monuments` (a monument kind: site, upgrade,
  repair, sound, broke_signs), found by `keyed(name, key)`: a weir's five parts are one record, found by the building's monument,
  where five slots each asked every package and each weir function tested "is this a weir" itself.
- **12 registries**, declared with their key's uniqueness and what each reference is (a function of n arguments, a class, a name,
  a module with its protocol): rows, night, here, yields, when, faces, who, goods_kinds, seed, builds, sets, bot_policies.

| Measure | Before | After | Note |
|---|---|---|---|
| slot kinds the wild fills | 44 | 19 | mostly nesting: the same 45 extension points are now 25 points, 8 parts and 12 registries |
| extension points checked at load against declared arguments | 0 | all 45 | the instruction's gate |
| the core's read sites of the packages (new measure) | 46 | 45 | night.py reads none (the renewal record); one more for `building.made` (LA-7), which took a write away |
| buildings writes from outside the owner | 4 | 3 | the wild's crew, gap and sections given through `building.made` and written by the owner (LA-7 closed) |
| imports inside functions | 414 | 400 | the packages imported once at the top of each engine module (packages.py imports nothing from the engine) |
| largest import cycle | 39 | 39 | |
| a world's making imports package code to check it | yes (first form) | no | the check reads the source |

**What was not built, and why:**
- *How a point's results combine* is not declared: the core's sites keep their own (first truthy, first not-None, fold, sum, any,
  union, concatenate); declaring them would have needed a variant for each test of an answer, and the moves had to stay identical.
- *The parties' steps as one group*: the hooks are grouped by the core's point; the parties' functions sit in one wild file.
- *Death and birth, plots changing hands, a building raised as one event each that the owners answer* (LA-6, LA-10, LA-11): not a
  package's slots. Each changes several core owners at once, and life.on_death sits in the import cycle; they wait on a core
  events design of their own (LA-13), proposed after the second package.

**Checks:** every step's behaviour check identical on the six worlds; full suite green at each verified step (996 passed, 16
skipped at the last); the five hook moves and the source check were verified as one batch before they were pushed.

**Next:** milestone 7, the second package: report the new slots it needed and the edits outside its own folder.

### Milestone 7 (WA-19): the second package, the woods, closed 9 Dec

**What moved (QA-68):** engine/forests.py is cybertron2/woods/forests.py: the forest stocks seeded on a parcel at a world's making,
the trees' growth, young growth's regrowth, dead wood shed and rotting, a gale's throw, a forest thinned to scrub and back, and the
woods' three renewal rules (slow, young, dead), moved in from renewal.py. Its manifest is eleven lines (woods/package.py).

**First, a core move:** the fire's fuel (heat_of, fuel_order, burn, fuel_words) left forests.py for engine/fuel.py. It was the
fire's, the smoke's and the open fire's (day, process, prompt, night, verbs), not the woods'; five core files changed their import.

**The count Zach asked for:**

| | Count | What |
|---|---|---|
| new slots | 0 | none: the woods fills existing slots (`place` hook, `renewal` records, `night` registry) |
| new points or parts in existing slots | 2 | `place.stocks` (stocks seeded from a parcel's state at a world's making); the renewal record's `nightly` flag (a value part: the woods' own night runs its rules, as forests.night did) |
| edits outside its folder, in the core | 4 files | packages.py (the point, the part, INSTALLED), world.py (the stocks point in place of forests.seed), night.py (the call gone), renewal.py (three rules gone, the flag read) |
| edits outside its folder, beyond the core | 2 files | landgen/settle.py and capacity/fuel.py import the growth steps from the package (generators and the capacity model) |
| tests changed | 4 files | the fuel test's module, the woods' module, the unplug test removing only the wild, the night's parts (26: the woods' own, after growth) |
| the core move before it | 6 files | engine/fuel.py made; day, process, prompt, night, verbs import it |

**What stays in the core, and what that costs:**
- *The woods' tables* (FORESTS, engine/rows/woods.py): founders (frozen, OA-14) and the capacity model read them.
- *The woods' rows in the data* (the `wood`, `young` and `dead` resources; felling and gathering): the core's goods and verbs name
  them.
- *So the woods cannot be uninstalled yet:* with it off, making a world whose parcels carry `wood: {kind, ...}` fails in
  world.seed_places (the core reads the key as a stock of its own resource and finds no S). Checked by hand; recorded as a deferred
  item (LA-14). The wild can be uninstalled (its unplug test passes); the woods is a package in where its code lives and how the
  core reaches it, not yet in whether a world can run without it.

**Checks:** the fuel move and the woods' move verified as one batch before they were pushed: behaviour identical on the six
worlds; the full suite's one failure was the night's parts counted 25 (now 26, the woods' night its own part), fixed in its own
commit; 996 passed, 16 skipped otherwise.

**Measures:** the core's read sites of the packages 45 -> 46 (`place.stocks`); the largest import cycle 39 -> 38 (forests left the
engine); imports inside functions 400 -> 399; the woods' own: 6 import statements into 6 engine modules, 3 slot kinds.

**What it says about the hooks:** a feature with its own seeding, renewal and night moved with no new slot kind and two declared
additions, each checked at load; the core edits were the call sites the feature had in it (one each in world, night and renewal).
The cost is in data, not code: a feature's tables and rows still live in the core's data, and its world-file state is read by core
seeding, so a package's data and state keys are the next seam (LA-14).

**Next:** milestone 8 (WA-20), the woods made a package a world can run without (LA-14): its rows through the rows slot, its
state key taken by `place.stocks` and refused by name when it is off; then the core events design (LA-13).

## Milestone 8 (WA-20): the woods a world can run without (LA-14)

**What moved, each step its own commit:**
- **The woods' rows** (the `wood`, `young` and `dead` stocks; felling, gathering firewood, cutting young growth) are in
  `cybertron2/woods/rows.py`, joined through the `rows` slot.
  - Appended at the end of their tables they changed behaviour in 5 of the 6 check worlds. The tables' order is load-bearing: the
    scripted bots take the first ten candidates (`knowledge.doable`), and the crafts in the prompt follow the table.
  - So a rows entry may now add its rows right after a named row, `("after", row)`, checked at load and at the join. The woods'
    rows sit where they were, and every public name in `data.py` is identical.
- **A parcel's stock that no package takes is refused by name:** "parcel X: no stock 'wood' (its package is not installed)". It
  was a KeyError before, or a silent drop for an older world's `wood: {S, K, r}`.
- **Felling's brash** (the branches left as dead wood) is the woods' `work.extra`, not `verbs._y_fixed`'s.
- **The woods' stocks as work meets them** (none there, too little left to take, no standing timber) are the woods' `work.ready`,
  not `knowledge.ready`'s.
- **Fields on the rows now carry what the core used to name:**
  - what working a stock leaves one remembering is the resource row's `remembered` (was `perceive.LAND_DRAWS`, a core table naming
    timber and dead wood);
  - a draw open to anyone is its technique's `open` (was `verbs` naming dead wood).
- **The bots gather firewood by the best technique that gives it,** tagged fuel (`bots_livelihood._fuel_way`). Before, they named
  `cut` and `firewood`, and would have raised a KeyError with the woods off as soon as a household ran short of fuel.
- **Clearing ground has its own rows module** (`rows/clearing.py`). `rows/woods.py` holds FORESTS only.
- **What a node keeps for good** (`engine/capacity.py`, with the woods' firewood flow) is a design-time model, read only by the
  generator. It moved to `cybertron2/capacity/keeps.py`.

**The test:** the unplug probe names the package it removes. With the woods off and any import of it refused:
- `barleyfield_s1` and combe with its woods taken out each run two days;
- combe as it is is refused at its wood.

**What stays in the core:**

| what | where | waits on |
|---|---|---|
| the woods' signs | 25 mentions in `signs.WILD` | stable sign names (LA-15): a sign's id is its row's place in its table |
| the FORESTS table | `engine/rows/woods.py`, re-exported by `data.py`; read by founders' seeded lines (16 mentions), the clocks' paths and the package itself | founders frozen (OA-14) |
| `cut withies` falling back to young growth | core row | tolerates the woods off |
| content naming woods techniques | the livelihoods' work lists, the children's standing work, the scripted bots' defaults | nothing: a name refused when the package is off |

**Counts:**
- The woods' slot kinds 3 -> 5: `rows`, and the work hook's `extra` and `ready` points.
- The core's reads of the packages stay 46.
- Mentions of the woods' names and table in the engine fall:
  - `data.py` 24 -> 11 (what is left is the firewood good and other features' rows);
  - `verbs.py` 8 -> 4 (none the woods');
  - `knowledge.py` 5 -> 0;
  - `capacity.py` 5 -> gone from the engine.

**Checks:**
- **The row move:** proved by a dump of every public table, identical in order and content, then the behaviour check.
- **Each later step:**
  - the behaviour check, locally until 16:30, after that by CI;
  - from Zach's word that afternoon ("you should be using CI so that the tests run while you move onto the next thing"), CI compares
    each push with the one before it and gives each push its own run (OA-17).
- **The full suite:** 1002 passed and 16 skipped, at the refusal step.

**What it says:** the woods' code moved in milestone 7 with no new slot kind. Its data and its words needed three small general
things:
- rows placed in a table;
- a stock's remembered word on its row;
- a draw's openness on its technique.

Each replaced a core table or branch that named the woods.

The two things a hook cannot reach yet are signs, whose ids are positional, and founders, which is frozen. Both are recorded.
