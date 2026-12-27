# The locality queue (DA-24; thread WA-21): notes

Zach's redirect of 9 Dec: carve features by rules A to E so an agent changing one feature reads its folder and a few small
interfaces. Before and after numbers for each item go here; the end-of-day report is at the end.

## Baseline (9 Dec, commit 178affd91, before item 1)

Counted with a syntax-tree script (imports of a feature's folder and the names used from it, by importing module; a feature's own
modules are not outside). The review's numbers in brackets.

| feature | core modules importing it | other features importing it | outside the engine | names used from outside | used by one module only |
|---|---|---|---|---|---|
| herding | 7 (7) | 2 (farming's farm, the wild's layer) | 0 | 40 (38) | 34 |
| farming | 16 (17) | 2 (herding's herds, the wild's layer) | 6 (capacity, landgen) | 56 (55) | 38 |
| building | 10 (10) | 3 | 3 | 70 (68) | 46 (46) |
| wild | 1 (founders) | 0 | 3 (landgen, specs) | 27 | 24 |
| woods | 0 | 0 | 2 | 5 | 4 |
| life | 11 | 1 | 2 | 24 | 15 |

Heaviest users: herding's names from farming's farm 22, roads 10, world 6; farming's from signs 17, verbs 13, herding's herds 12,
world 10; building's from verbs 40, night 17, world 14, prompt 9.

Reads of `s["herds"]` outside the herds' state owner: 109, of which 29 are herding's own herds.py; 80 from outside the folder
(farming's farm 18, perceive 11, signs 11, the wild's layer 10, roads 9, here 6, verbs 3, and 12 more of one to two).

Herd husbandry that lives in farming's farm.py: `drive`, `_slaughter`, `_herd_on` (work on a herd), `_herds` (the herds' night:
grazing, fodder, breeding, dung), `herd_capacity`; and the two-sided plough team (`usable_herds`, `beasts_note`,
`team_shortfall`), trampling, grazing and dung, which are item 2's.

## Item 1: herding

State on 9 Dec, night (claude/arch-overhaul at 343056327; the measure is tools/arch_measure.feature_use, the ratchet
tests/test_arch_ownership.py FEATURES).

| measure | before (ef8ccf157) | peak (mid-carve) | now |
|---|---|---|---|
| core modules importing herding | 9 | 11 | 10 |
| other features importing herding | 2 (farming, the wild) | 2 | 3 (farming, the wild, the woods: the woods read herd records before, a dependency the measure did not see) |
| outside the engine | 0 | 0 | 0 |
| names used from outside | 38 before it had an interface; 30 once it had one (the figure Zach quoted) | 48 | 37 |
| modules imported past its interface | 0 (no interface: every importer reached its modules) | 0 | 0: everything outside imports `herding.api` only |
| outside direct reads of `s["herds"]` | 80 | | 16 |

Rule by rule (E):
1. Outside imports only the interface: yes (0 past it).
2. Nothing outside reads its records: 16 left. 12 are the wild's (layer 10, renewal 1, signs 1), on lane 2's split (wild_split_map.md).
   4 are tools reading a live world's herd records (capacity/levels.py 167 and landgen/economy.py 114 and 213 sum oxen, cows and
   cows in milk, by place; capacity/model.py 86 hands each herd's record to capacity's flow sources). Not fixed: they want one
   aggregate query (head by role, by place, with the tools' own rule for a herd on a road), and capacity's sources take a herd
   record by design. Left for section 3 (tests and tools onto interfaces).
3. The core reaches it through its interface or a slot: yes; the core calls it by name (rule D).
4. A small behaviour change touching only its folder: beasts housed in stalls in winter are not counted as grazing (94fcd8a3b;
   its test e83f4afc4 is in tests/, where herding's tests stay for now). The whole diff:

```diff
@@ -244,7 +244,9 @@ def feed(w, rec):   (engine/features/herding/husbandry.py)
         PA.dunged(w, node, pid, round(dS + n * float(cp["dung"]) * kept / year, 4))
-        PA.grazed(w, node, pid, n)
+        out = int(round(n * (1 - stalled)))                                    # the beasts out on it, not those in the stalls (D2-45)
+        if out > 0:
+            PA.grazed(w, node, pid, out)
         HG.recount(w, node, hid)
```

Typed fields (rule C): a herd's fields declared once with type, unit and default (state.FIELDS, SPEC for the world file),
checked at load naming the herd and field; the per-read defaults removed.

What moved into engine/features/herding/ (each move only, behaviour check identical, unless stated):
- `api.py`: the one interface; the records' queries at the top, behaviour loaded on first use.
- `husbandry.py`: the acts on a herd (herd, milk, slaughter) as one yield table (YIELDS), driving, herd capacity, feeding, the
  readiness check, the beasts one may work (from farming's farm.py).
- `signs.py`: the herd, fence, slaughter and driven sign rows and contexts (from engine/signs.py).
- `road.py`: herds met on the road, groups breaking off a driven herd, their fuse kinds (from roads.py).
- `rows.py`: the drive act's verb row and act shape (from verbs.py).
- `state.py`: named queries answering ids, names and places (QA-76): where a herd is (place), the herds at a place or on a
  parcel (names_at), grazed parcels (grazing_at), a herd by a word (find).
- `herds.py`: remembering one's beasts (from perceive.py), the beasts one leads (from Here.led), a herd straying into a crop at
  dawn (from day.py).

Against the 30 Zach quoted, 37 is 7 more. What the 7 bought: the core asks herding by name where it read herd records (reads
50 at that point, 16 now), the act rows, the yields table, the road's fuse registration, the beasts one may work. Several cuts
below merged names by giving one query a parameter (names_at's parcel, grazing_at's place); the count is not pushed further that
way.

How the names came down from 48: merges of names that answered one question (parcel_of and home_at into place; on_parcel into
names_at; led_name into leading; KINDS and act into YIELDS; pack_with into pack_oxen, a stated behaviour change in a rare case);
dead code removed (unready, unreachable: knowledge.ready hands herd, milk and slaughter to farming's ready before its own
branch). One name added (working) to take two record reads and a herd's roles out of farming.

What is left of herding's 37 names, by who uses them (a name used in two files counts in each): Here 9 (its herd forwarders),
verbs 6 (the drive act's row, shapes and handler, the yields, watch, own_or_free), farming 5 (ROLE_WORD, names_at, not_ready,
own_or_free, working), the wild's layer 4 (lane 2), the night 4, signs 4, the day 3, the world 3 (seed, primitives, pack oxen),
perceive 2, roads 2, layout 1, the woods 1, founders 1 (frozen, OA-14).

Found and fixed on the way: farm.ready called `herd_capacity` after the husbandry move (NameError, untested); the run record
imported the wild's signs with the wild off (the unplug test); the road's fuse kinds registered only on the first night on a road;
farm.py's dropped re-export of `head` broke four tests and c2viz (fixed in d1b59d0ed and de52cb834).

Withdrawn: QA-80 (the wild's renewal asking a herd's 'count': herds do carry it).

## Item 2: farming and herding uncoupled through the parcel

The smallest form (DA-24): a physical quantity at the parcel, written by one feature through a named operation of the parcels'
owner, with a unit, read by the other without importing it.

| quantity | unit | written by | read by | was |
|---|---|---|---|---|
| dung where beasts stand (`res["dung"]`) | dung | herding's feed, `PA.dunged` | the gathering technique draws it like any stock; manuring spends the gathered dung | already a parcel stock: nothing to change |
| head that grazed it tonight (`par["grazed"] = {day, head}`) | head | herding's feed, `PA.grazed` | farming's `grazed_stubble`, after the herds feed | herding wrote farming's soil itself (`soil_now`), once per herd |
| fences (`fence_need`, `fence_word`) | parcel's fence | the parcels' owner (moved from farm.py) | both | herding imported farming for them |

Behaviour change stated first (QA-79): the stubble gain is once a night per grazed field, not once per herd. Measured: w0b and
runs differ only by the new field; in w4 each village field has two herds, so its soil after 4 days is 1.0124 and 1.0238 where it
was 1.0238 and 1.0439.

Left as imports, and why (they do not fit a quantity at the parcel):
- trampling and the stray's reach (herds.py): herding reaps a crop and marks it trampled; the crop is farming's record, and the
  amount eaten depends on what stands. A quantity would need farming to answer "what stands" before herding writes, a two-way
  exchange inside one night step.
- the trampled sign (herding/signs.py): reads farming's crop for its kind and what was trampled.
- the stray at dawn (now herding's `stray`): reaps the crop it broke into, by what stands in each holding.
- the plough team: farming asks herding's `working` for the beasts it may use, `own_or_free` for whose they are, and `ROLE_WORD`
  for their words. It reads no herd record now, but it imports herding: a team is beasts, and their number and holders are
  herding's.
- the readiness dispatch: farming's `ready` hands herd acts to herding's `not_ready` (the act table sends a parcel's acts to
  farming first).

The pair's imports after item 2: herding imports farming in herds.py (trampling, the stray: FM.standing, FM.record, HL.crop_now)
and signs.py (the trampled sign: FM.standing, FM.main_crop); husbandry.py no longer imports farming. Farming imports herding in
farm.py only (working, own_or_free, names_at, not_ready, ROLE_WORD).

World schema numbering on this branch (until the WV-8 branch's version 17, the weir fields, reaches main): the code counts
on from main's 16 (grazed is 17 here; item 3's farming move will be 18 here); world_schema.md numbers them as they will stand
after WV-8 (grazed 18, item 3's move 19). At the merge, the second to reach main renumbers its code and recomputes its fingerprint.

## Item 3: farming (done by rule E, 9 Dec; its surface still wide)

Farming's measure (tools/arch_measure.feature_use), before and now. Its reads were not counted until its fields left the parcel
(landing B: `FEATURE_RECORDS["farming"] = ("farming",)`, and `farming` a record kind owned by farming/state.py).

| step | core | features | outside | names | past interface | reads |
|---|---|---|---|---|---|---|
| before item 3 (after item 2) | 14 | 3 | 6 | 46 | 23 | not counted |
| its interface (api.py; CROP_OF from data) | 14 | 3 | 6 | 45 | 0 | not counted |
| the seed step out of world.py (seed_soil, seed_field) | 14 | 3 | 6 | 46 | 0 | not counted |
| lane 2 merged (the split's modules each counted) | 14 | 6 | 6 | 46 | 0 | not counted |
| its signs into farming/signs.py | 14 | 6 | 6 | 42 | 0 | not counted |
| landing A: one accessor, field(x, pid) | 14 | 7 | 7 | 46 | 0 | not counted |
| landing B: the fields off the parcel | 14 | 7 | 7 | 45 | 0 | 0 |
| primitives as one table; a herd's trampling as farming's operation | 14 | 7 | 7 | 41 | 0 | 0 |

- **The seed step** (65ebc8191): the soil fields come from `seed_soil` in the parcel's own key order (the journal hash keeps key
  order), the seeded works and standing crop from `seed_field`. Behaviour check identical. `seed_soil` goes with the state move.
- **The signs** (d3731c6f0): CROP, FIELD, HOLDING_ROWS, the crop's part of a parcel's sign context (`crop_context`), the view of
  a field as one holding shows it (`sign_view`) and their emitting (`field_signs`) in farming/signs.py; every sign keeps its key
  (table `crop` or `field`) and its place. Behaviour check identical. The core asked twelve farming names for these; now three.
- **knowledge.ready's crop checks** were unreachable (sow, crop and tend go to farming's `ready` first) and are removed, as
  herding's `unready` was.
- **Landing A** (7259b1558, tests 3612c7053, ratchet 0718dd9ba): every read and write of a parcel's crop and soil fields goes
  through `field(x, pid)`, which then returned the parcel itself; farming's helpers take (x, pid). Writers outside farming moved
  in: `works_now`, `became_field`, `built_over` (the parcels owner's clearing now sets only the cover and the clearing); the
  wild's plants take fertility as an argument (foraging asks `FM.fertility`); landgen's gates ask `standing`. Behaviour check
  identical. Features 6 -> 7 and the wild's imports 106 -> 107 (foraging imports farming's interface); outside 6 -> 7 (gates);
  names 42 -> 46 (field, fertility, became_field, built_over). CI then found `._w` 65 -> 66 (the accessor reached a view's world):
  fixed in landing B by `Here.table(key)` and `NodeView.table(key)`.
- **Landing B**: `field(x, pid)` reads `s["farming"]["crops"][pid]`. The twelve fields (crop, fertility, broken, last_crop,
  last_kind, fallow_since, shares, held_whole, works, strips, strip_dug, dead) leave the parcel's list in the world's shape
  (WORLD_SCHEMA 18 here, 19 in the spec; `schema.NESTED` declares a table inside a top-level record, QA-87); their types are
  declared in farming/state.py (FIELDS, LATER: rule C) and checked as each record is seeded. Every parcel has a record (QA-86).
  World's seeding asks `seed_record` (the pack check moved into farming with it): names 46 -> 45. Measure: farming a record
  kind owned by farming/state.py, its primitives (reap, shares, set_share) with it; outside reads and writes of it 0; parcels
  reads 379 -> 368.
  - Checked by a run of the four worlds with a tripwire on every parcel (a dict that raises on any read or write of the twelve
    names): none. The checkpoints projected back to the old shape (farming's records folded onto the parcels, sorted keys) are
    identical to landing A's, all 128; the change journal, the events, perception, memory and turn logs byte-identical.
  - The whole suite with the tripwire: every hit was a test writing a crop onto a parcel (test_wild's `_summer_world`, which
    eight wild test files share, and four others). No engine path. Without the tripwire those tests failed quietly (the crop
    written where nothing reads it), as the raiders' and the range digest's did.
- **The surface** (ff12d62bc): world registers farming's primitives as one table (PRIMITIVES), as herding's; herding's trample
  asks farming's `trampled` where it read the holding's record and wrote its crop itself. Names 45 -> 41. Move only.
- **Rule E's demonstration** (d2b6a5d30, test e02df9d81): beasts grazing a field eat down a dead crop standing (QA-88). The diff
  touches engine/features/farming/farm.py only; the behaviour check is identical (no grazed field had a dead crop in 4 days).

Rule by rule (E):
1. Outside imports only the interface: yes (0 past it).
2. Nothing outside reads its records: yes by the measure (0; farming's record kind counted from landing B, and a view's
   `table("farming")` counted too). Not yet in substance: `standing()` (13 outside modules) and `sign_view` hand out farming's
   live crop records, and their readers take `left`, `area_left`, `ripe_day` and `crop` off them. The measure counts reads of
   s["farming"], not of the dicts the interface returns. Copies or named queries would close it; left for section 3.
3. The core reaches it through its interface or a slot: yes; the core calls it by name (rule D).
4. A small behaviour change touching only its folder: yes (QA-88).

What is not achieved: the surface. 41 names, from 46 at the start of item 3. Where they go:
- capacity's planning model computes yields and soil with farming's own formulas (crop_base, weed_gain, fail_chance,
  fallow_gain, manure_gain, soil_step, grow_days, season_run): 8 names, pure arithmetic with no state. Kept: bundling them under
  one name would only lower the count.
- verbs.py: 12 names (the act and its words: act, against, named, possessive, names_of, holdings, LAND, beasts_note; the clearing:
  fertility, base, became_field, built_over). The clearing could move into farming, but fertility and base have other users, so
  the count would not move; the words are the prompt's and the verbs' shared vocabulary of holdings.
- The core's signs: 3 (sign_view, crop_context, field_signs); prompt: crop_words, held_words, ready; night: night,
  grazed_stubble; world: PRIMITIVES, seed_record, seed_crops; the rest one or two users each (standing has 13).
- So the carve made the boundary real (no reads, no writes, no imports past it) but not narrow. A narrower one wants the verbs'
  farming acts in farming (as building's lane does for its acts) and the prompt's farming words behind one call: section 3.

- **The state move, as planned**: to `s["farming"]["crops"][pid]`, in two landings: (A) one accessor in farming/state.py for a parcel's
  farming record, every live read through it and the functions that read live fields taking the world and the pid, hashes
  identical; (B) the accessor flipped, the seeding, the schema (the fields leave the parcel's list, so `unknown()` names a missed
  writer), the fields declared (rule C), `FEATURE_RECORDS`. Checked by a run with the accessor flipped and a tripwire on the
  parcels for the eleven names, and by comparing the state projected back to the old shape (sorted keys) before and after.
  Writers outside farming to move: the parcels owner's `cleared_to_field` and `built` (crop, shares, last_crop, broken,
  fertility). Readers outside: c2viz's extract, the wild's plants (fertility, with farming off too), exchange, verbs' clearing,
  landgen's gates, signs' context.

## Item 4: building (lane 4, merged 9 Dec, 934f54a1d)

Lane 4 on claude/arch-building-lane, merged onto item 3.

| measure | before | after |
|---|---|---|
| building's names | 68 | 46 |
| past its interface | 16 | 0 |
| reads of building records outside the folder | 347 | 283 |
| core importers | 10 | 12 |
| largest import cycle (whole engine, at the merge) | 42 | 48 |
| imports inside functions (at the merge) | 306 | 298 |

What moved into `features/building/`:
- its interface, `api.py`;
- its acts, from verbs.py;
- its sign rows and context, from signs.py;
- its seed steps, from world.py;
- its night: camps falling in, breaks, wear in levels;
- its prompt words.

Rules:
- **C:** `state.py` declares 16 record fields and a world file's entry types; they are checked at seeding, not yet at a raise.
- **E.1 and E.3:** met.
- **E.2:** not met. Two named queries (`name_of`, `store_of`) replaced 36 reads, and 283 remain. Other features keep 17 fields on
  the record (LA-20).
- **E.4:** met: a painted line on wattle fades with a lost level (QA-90).

The behaviour check: 4 worlds x 4 days, identical to label lf. The whole suite with the tripwire: 1013 passed, 16 skipped.

The cycle grew by six because each moved module still calls back into the core. Defaults: QA-90, QA-91.

## Item 5: the wild (lane 2, merged)

Lane 2 (WA-22, claude/arch-wild-lane) split features/wild/layer.py along wild_split_map.md and gave the wild its interface
(api.py, a table of 87 names loaded on first use). Merged at 20439c6ab; behaviour check identical to the commit before; the wide
wild suite and the ownership ratchets pass (412 passed on the lane; 232 on the merge's subset).

| measure | before the split | after the merge |
|---|---|---|
| layer.py lines | 3,477 | 311 |
| the wild's imports out of its folder | 141 (Zach's figure: 143) | 106 |
| modules the wild imports | 35 | 34 |
| imports inside functions (the whole engine) | 388 | 315 (316 after farming's signs) |
| core reads of the packages | 48 | 48 |
| the core's modules reaching the wild | 1 | 1 |

Modules: mills, vermin, conditions, foraging (plants.py existed), sites, site_acts, pests, beside the earlier groups, hunting,
riverside, setgear, herd_sickness, carrion; layer.py keeps the ecology's core loop (the map's ECO unit). The fall in imports is
mostly each wild module importing a core module once at its top rather than inside each function (149 -> 101); each module moved
out adds its own imports back to the count (the measure counts per module), with no new dependency.

Defaults taken: the module names and the sites split in two (QA-84); the wild's renewal still finds grazed parcels from herd
records, not the parcel's grazed quantity, since switching changes behaviour (QA-85). The lane's 78376b32b and 3e3163d71 are not
bisectable: signs.py read a name the commit had moved (fixed in fcbeedab8). The lane also corrected the measure's owner map (a
building's vermin and sections fields: vermin.py and mills.py), so buildings writes from outside their owner read 3 again.

Left: methods.py and rows.py keep their inner imports of data (data loads them while it is made, so a top import is a cycle);
mills.py and weir.py import building's modules (building has no interface: item 4); bot.py imports life (no interface).

## After the queue: the woods and life (9 Dec)

| feature | step | core | features | outside | names | past interface | reads |
|---|---|---|---|---|---|---|---|
| woods | before | 0 | 0 | 2 | 4 | 2 | (none of its own) |
| woods | its interface (api.py) | 0 | 0 | 2 | 4 | 0 | (none of its own) |
| life | before | 10 | 1 | 3 | 23 | 14 | not counted |
| life | its interface (api.py, loaded on first use) | 10 | 1 | 3 | 23 | 0 | not counted |

**The woods, by rule E:**
1. Outside imports only its interface: yes. landgen's settling and capacity's fuel take seed and the stocks' growth from
   woods.api.
2. Nothing outside reads its records: it has none of its own. Its stocks (wood, young, dead) are the parcels' resources, read
   through the general resource model (S, K, r) by the wild's bot, landgen and capacity (rule D: the resource model is the core's).
3. The core reaches it only through its package's slots (place.stocks, work.ready and work.extra, renewal, the night).
4. A small behaviour change touching only its folder: dead wood rots slower in winter (QA-89). Also removed: forests.brash, which
   nothing called.

**Life, rule A only.** Its interface loads life.py on first use, so importing it is a leaf. The thirteen modules that imported
life.py inside functions (here.py 4, world.py 3, perceive, signs, lore, the wild's bot, learning 2) import the interface at their
top. learning.py keeps its own, being a leaf. Imports inside functions 316 -> 306; the largest cycle 41 -> 42 (the interface sits
in it, as farming's does).

What life does not meet:
- **E.2:** its state (stage, born, pregnant, partner, cared and the rest) is on the people records, owned by owners/people.py. A
  state move like farming's belongs with the body and needs interfaces (after the queue).
- **E.4:** not tried. A change made only to pass the test would be a design choice with nothing asking for it.

## The remaining physical features, smallest first (9-10 Dec, QA-94)

The order counts each engine module's importers. Shared models (renewal, clocks, outcomes, yields, labour, needs) are not counted
as features; they become small interfaces. Society, minds, the day and the body are the interfaces phase.

**A fitting's wear: into building.**
- `engine/wear.py` (1 importer) moved to `building/fitting_wear.py`. It is a leaf, imported at the top of building's interface,
  with its functions renamed to building's terms.
- Building's names 46 -> 52 (verbs asks six wear names through the interface), reads 283 -> 281.
- The building record's foreign fields 17 -> 16 (LA-20).
- Hashes identical.
- Its first commit carried only the rename. The fix is 42e9bf203; b29b09fbd and 10b03ac02 are not bisectable.

**Keeping: removed.**
- `engine/keeping.py` (2 importers) held process.py's names as aliases for older callers, plus one query. Removed by DR-1.
- day.py asks process for a night fire; `near_spring` is Here's.
- Hashes identical.

**Water bodies: a feature folder, rule E met.**

| measure | before (engine/waters.py) | after (features/waters) |
|---|---|---|
| importing modules (engine) | 7 (core 2, features 3, capacity 1, plus 3 tools) | core 2, features 3, outside 1 |
| names | 5 | 6 (`body` added) |
| past interface | (no interface) | 0 |
| reads of s["waters"] outside the owner | 8 | 0 |
| largest import cycle | 48 | 47 |

- Rule C: a body's fields are declared once and checked at seeding. All 14 world files with bodies seed.
- E.4 (QA-95): a body's fish rate is the K-weighted rate of its parcels under the largest parcel's renewal rule.
  - Before, it was the largest parcel's rate alone.
  - None of today's 20 multi-parcel bodies changes, so the evidence is its test.
- Hashes identical.
- 041c13590 is not bisectable: a build commit carrying tools was refused, and its check commit went first.

**Weather: climate and environment into features/weather.**
- One interface; nothing stored.
- Before: 19 importing modules (core 10, features 9) using 18 names, no interface. After: the same modules, past the interface 0.
- Where the two modules share a name (spell, place), the interface gives the day's environment's, which asks the scheduler.
- Each importing file now imports the interface once, at its top; world.py keeps its import inside the function, because climate
  imports world.
- Imports inside functions 298 -> 285.
- The largest cycle 47 -> 48: the weather's interface joins it through climate's import of world.merge.
- The wild's import statements 106 -> 108: one statement split in two. The modules the wild imports fall 33 -> 32.
- Hashes identical.

**Stores: features/stores, one interface.**
- `engine/stores.py` moved to `features/stores/stores.py` behind `api.py`; nothing stored, so no reads to count.
- After: core 5, features 4, outside 0, names 22, past interface 1 (founders.py, frozen by OA-14, keeps a path to the module and
  uses `_cap` twice; the interface names it `space_cap`; PRIVATE ceiling `cybertron2: {"stores": 2}`).
- The largest cycle 48 -> 49.
- Hashes identical.

**Roads: features/roads (lane 5, merged 10 Dec).**

| measure | before (engine/roads.py) | after (features/roads) |
|---|---|---|
| names used from outside | 15 | 18 (`folk`, `age_words`, `since` made public) |
| past interface | 6 | 0 |
| reads of road records outside the folder | 41 | 33 |
| writes outside the folder | 4 | 0 |

- Rules A, C (44 world files, 321 roads checked at seeding), E.1 and E.3 met.
- E.4: marsh tracks read "sunk deep in the mud" (511519302 on the lane), touching only the folder.
- E.2 not met: 33 reads remain (herding 10, layout 6, perceive 5, capacity 4, landgen 3, here 2, climate 2, environment 1); B
  partial: night's ox-leading and departure steps, the day's waves loop and the prompt's road words stay outside (LA-22).
- The lane's defaults are QA-96.
- On the merge: the largest cycle 49 -> 52 (roads' api, signs and seed join it); imports inside functions 285 -> 276; the core's
  package reads 42 -> 41; the weather's feature importers 10 -> 12 (roads' modules count as features now).
- Hashes identical on each lane commit and on the merge.
