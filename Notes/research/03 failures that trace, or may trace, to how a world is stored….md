---
id: docs/review/37_growth/02zzzq_pipeline/research/03_failures_fable.md
kind: note
updated: "2026-12-08"
---
# 03: failures that trace, or may trace, to how a world is stored, handed on or loaded

*note · `docs/review/37_growth/02zzzq_pipeline/research/03_failures_fable.md`*


For [[WV-6 The generator redesign|WV-6]] (the generator redesign). Research note, read-only, 8 Dec 2026, by a subagent (Fable). Code lines as of `5984ce41`.
"Checked" means re-read in the code or a record for this note; the rest is the cited document's own claim. "Inferred" marks my
reading, not a record's.

## 0. The answer

Zach's question (8 Dec): is there anything about how a world is stored that should be redesigned, given the failings that seem to
come from it?

Yes, but less of it is "storage" than it looks. Of about twenty cases, sorted strictly:

1. **The world file is a lossy summary, and what it loses has been needed again and again.** The cells were dropped from every run
   until 6 Dec; the engine still loads none; a lake of 12.9 km² beside a village could not be fished because the village held no
   parcel on it; a reach's fish are sized by two allotted cells, not the river; soil, rain, exposure and depth are written and unread.
   A different representation would have prevented these.
2. **The same quantity is held in several forms with no single owner**, so they drift: capacity (five models), water (counted twice
   by the ecology until 16 Nov), fish (a parcel stock, a body stock and the food web's fish, about 60 times apart), area (a cell of
   about 2 ha against a plot yielding like 0.1 ha), a parcel's size in the file against its cells.
3. **A world file is not self-describing**: it carries no version of the spec it was written to, no engine commit, no hash of its
   cells, and no record of the patches applied after generation. So old worlds break silently on engine changes, are mended by
   one-off scripts, cannot be regenerated even at their own commit, and are checked before they are patched.
4. **Part of every world is made at load, not at generation**: the wild layer's ten years of history, the shallows, hens, every
   person's trapping, stock units rescaled, crafts renamed. The file therefore does not fix the world a run starts in; the engine
   version does.
5. **Several of the headline failures are not storage at all**: lakes of any size (hydrology by quota), the uniform floodplain-clay
   villages, the trench, the weather ignoring climate (the data was in the file; the engine did not read it), firewood, and the fisher
   refused in the prototype (a pack left off). These are model faults or check faults. A redesign of storage would not have fixed
   them, though some would have been found sooner.

## 1. The catalogue

Cause class: **R** representation (what a world holds, at what grain), **H** handoff between stages or files, **L** load-time
derivation, **V** versioning and provenance, **M** model, **C** check, **P** process. Capital where the evidence shows it, lower case
where suspected.

| # | Case | When | Ids and evidence | Cause | Answered by | Would another representation have prevented it? |
|---|---|---|---|---|---|---|
| 1 | Runs kept none of their land | to 6 Dec | [[D2-208 The world keeps the land it runs on|D2-208]], [[W-25 Keeping each world's full 150 m land with it|W-25]], `land_kept.md`, dc431f01 | R, V | a copy at a run's start (`keep_land`) | yes |
| 2 | c2viz drew invented plans over real sites | 9 Nov to 6 Dec | [[WV-3 The c2viz map caught up to the engine|WV-3]], `c2viz_land_and_water.md` | R (cells absent), then P | drawn on cells; cells remade | yes |
| 3 | The engine's weather ignores the generated climate | found 16 Nov; open | [[D2-220 The weather takes each place's climate from the generated land|D2-220]], [[Q-56 How the weather should follow each place's climate from the generated…|Q-56]], [[W-51 Testing the weather across dry, cold, coastal and mountain worlds…|W-51]], 02zzo | M (reader); H in part | not yet built | partly |
| 4 | Land fields written and never read | found 16 Nov; open | 02zzo §2, [[Q-56 How the weather should follow each place's climate from the generated…|Q-56]] | H (no contract) | listed | yes, by a declared contract |
| 5 | The mere could not be fished | 16 Nov | 38.74, [[Q-57 Fishing, from the lake run|Q-57]], cf3e2fe2 | R and M | generator fix; lake world remade (seed 9) | yes |
| 6 | A laid lake comes out any size, or drains | 13 to 20 Nov; open | [[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] fault 9, [[L-75 The generator's lakes and heat target|L-75]], 3a2c15b2, 02zzzo §2.1 | M (file says shape, not outcome: r) | exemption from the cap; lakes as meres on a river | no for the hydrology; yes for stating the outcome |
| 7 | No resident fish in generated water | 13 Nov on; open | [[L-75 The generator's lakes and heat target|L-75]], [[D4-120 A lake's fish by its size|D4-120]], [[D2-229 One fish stock per water body|D2-229]], [[OV-6 Seed each water body's resident fish at a world's making in the wild…|OV-6]], generality.md | H and R | four scripts stock by hand | yes |
| 8 | A village's water is two cells whatever the river | 20 Nov; open | [[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] fault 1, `settle.py:328-337` (checked) | M (quota), R (water only as parcels) | one-parcel rule built and reverted in a day (13faf6fe, e70dcd0c) | partly |
| 9 | The ecology's water counted twice | 16 Nov | [[W-60 Fixing the ecology's water counted twice, then rechecking the…|W-60]], 4a0a98f4 | R (two encodings of one water) | measure fixed; replay pin changed | yes |
| 10 | Parcels in pieces; adjacency the ground lacks | 7 Dec; open | [[QV-5 Whether the generator should keep each parcel in one piece|QV-5]], 02zzzn §2.4, [[OV-5 c2viz a generated world's river claims its own ground close up|OV-5]], [[OV-8 c2viz draw a generated world's river on its own cells and drop…|OV-8]] | R (parcel as bookkeeping), M | c2viz hides it ([[OV-5 c2viz a generated world's river claims its own ground close up|OV-5]]) | yes |
| 11 | World file and its cells disagree | 6 Dec | `ground.fit`, ENGINE.md §12 | H, V | fitted at draw time, listed | yes |
| 12 | Capacity by several models | 8 Nov on; open | generation_redesign §2, survey §0.2, audit G2 | M duplicated; H | tolerance widened; `warn_only`; seed searches | no (one model, not one format) |
| 13 | The economy check passed a world that starved | 7 Nov | [[Q-28 The economy check counts crops that winter will clear|Q-28]], 38.59 | M duplicated (check against engine) | proposed: call the capacity package | no |
| 14 | Old water worlds could not set traps | 23 to 24 Nov | [[Q-100 Old water worlds|Q-100]], wave_regressions §1, 07a58063 | V, L | `seed_water_traps.py` patched five files | yes |
| 15 | A craft renamed; stocks re-based; pins re-pinned | 20 to 25 Nov | [[Q-109 The hunting method 'drive'|Q-109]], [[D2-261 The older generic game stocks are counted in the new meat unit|D2-261]], 047ef82d, f8e5a971 | V, L | shims at load (`world.renamed`, `spec_unit`) | partly |
| 16 | The wild layer rebuilt at every load | since 9 Nov | `engine/wild.py:86-126` (checked) | L | none | yes |
| 17 | Worlds patched after generation, checked before | 10 Nov on | patch_scripts.md, audit S1 | H, P | none | yes |
| 18 | No base world: settings silently lost | 13 to 14 Nov | 38.71 §2.1 | R (no shared base), P | a settings line and warning at run start | yes |
| 19 | A generated world cannot run (no livelihoods) | 23 Nov on | survey §0.1, 02zzzo §1 | H | one script calls `livelihoods.fill` | yes |
| 20 | Handoffs inside the generator | 2 to 17 Nov | 67a7356f, b92dbd76, 80e66b6b, survey §5 | H | each fixed | partly |
| 21 | People built apart from the land | 14 Nov; partly open | generation_redesign §3, [[WV-2 The backward family-tree build bridged into world generation as an…|WV-2]] | M, H | backward build merged, opt-in | partly |
| 22 | Regeneration does not reproduce | 6 Dec | `c2viz_land_and_water.md` Alternatives | V | cells remade, parcels fitted | yes |

## 2. "The land was not being used": five different things

Zach's memory covers at least five separate facts. They should not be merged.

**2.1 Runs kept none of their land (case 1).** `land_kept.md` (10 Nov) states it: the cells were dropped when a world was made
in memory, saved beside the file as `<name>.cells.npz` when written to disk, never loaded by the engine, and "never part of a run".
Zach: "Even just for reproducibility purposes WTF would we throw it away?" ([[D2-208 The world keeps the land it runs on|D2-208]]). The origin is a decision, not an accident:
[[D2-177 The generator's first stage writes today's world format plus the…|D2-177]] had stage 1 write "today's world format plus the mesh, with no engine change", and [[D2-174 A world under the graph|D2-174]] said the mesh "is kept as the ground
truth". It was kept only as a side file. [[D2-208 The world keeps the land it runs on|D2-208]] was accepted in principle on 10 Nov; [[W-25 Keeping each world's full 150 m land with it|W-25]] has waited since 20 Nov on "the how
(tile size, past runs)". On 6 Dec the c2viz session built the least step (dc431f01): `engine/run.py:862-883` `keep_land` copies the
cells into the run as `land.npz` with a sha256 in `run.json` (checked). What still holds today (checked):

- the engine reads no cells (`run.py:866`: "The engine itself does not read it yet"; no `np.load` anywhere in `cybertron2/engine`);
- cells are not in git (`.gitignore:24-26`; `git ls-files` has no `.cells.npz`), so a run keeps its land only if someone generated or
  remade the cells on that machine before the run: otherwise `run.py:876` prints "land: not kept";
- `publish_hf.py:33` FILES still lists no land; `exchange.py:103` LAND_FILES does. Which path a given publish took I did not trace;
- runs published before 6 Dec carry no land (`c2viz_land_and_water.md`, Open questions).

Cause: representation (the summary was treated as the world) and provenance (no hash tying file to cells). Preventable: yes.

**2.2 c2viz drew invented land (case 2).** Until 6 Dec a generated world's places were "invented shapes laid over the true site at
half scale" (`c2viz_land_and_water.md`, Why), against CLAUDE.md's rule that a picture shows only what the state holds. Zach, 6 Dec:
"it seems like this isn't utilising the actual underlying land data?" The renderer could not have done otherwise for a run, since the
run held no cells (2.1); for worlds with cells beside them it was a choice. A second miss followed the same day: the first rebuild
was not compared with the generator's own picture ("Did you compare to the land visualiser?"). Cause: storage for runs; process for
the rest.

**2.3 The engine's weather is independent of the generated climate (case 3).** 02zzo (16 Nov): the engine's weather reads one thing
about a place, its height; a dry world (390 to 480 mm) and a wet one both get about 1,000 mm; the dry world's rivers flood as often as
the wet one's; "the same seed means the same weather, whatever the world says its climate is". Zach: "weather should DEFINITELY NOT
be independent from the generator? How many other things are generated but not used?" ([[D2-220 The weather takes each place's climate from the generated land|D2-220]]). Strictly: for rain this is **not** a
storage fault. `rain_mm` has been on every node since 5ef36fe8 (8 Nov); the engine does not read it (checked today: the only
`rain_mm` in `engine/`, `wild/` and `capacity/` is a physics constant, `climate.py:251`, `data.py:1022`). For the world's
temperature gradient, the wind and the sea's distance it **is** a handoff fault: 02zzo §2 item 2, "These are not written to the node
at all". [[D2-220 The weather takes each place's climate from the generated land|D2-220]] is accepted in principle; [[Q-56 How the weather should follow each place's climate from the generated…|Q-56]] is open; nothing is built. The consequence reaches the ecology: the calibration suite's
cold north grows the lowland's ecosystems and gets the lowland's weather (02zzt §8).

**2.4 Fields written and not read, and read and not written (case 4).** 02zzo §2 lists what the generator writes that nothing reads:
node rain; parcel `drain_rate`, `exposure`, `rain_factor`, `depth`, `elevation`, `terrain`; the cells file; and thinly read:
`texture`, `held_mm`, `position`. In the other direction, readers ask for keys nothing writes: farming's wet ground reads a parcel
key `ground` (`farm.py:845`, checked) that the generator never sets (`write.py:141` sets a word in the description, not the key,
checked); the fisher's lore reads `river_class` and `world["lampreys"]` "which nothing writes", and the ford's pinch "reads a field
the generator never writes" (generality.md, 24 Nov). Cause: no declared contract between writer and reader. A world schema exists
(`engine/schema.py`, version 15) but it describes the run state `World.s`, not the world file, and `parcels.land` is one opaque
field in it (checked). Preventable by a schema of the world file with a named reader for each field: yes.

**2.5 The land that matters is a sliver, and its variety does not reach the fields (not storage).** 02zzzn §2.6: in a world
generated on 7 Dec the settlements hold 175 of 111,111 cells, 0.16%. [[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] fault 11: 69 of 72 calibration villages farm floodplain
clay, so "the soils the suite varies never reach the arable". This is allocation by quota (model), not representation. I list it
because it is the likeliest thing to be mistaken for "the land not being used".

**Also found, with no incident recorded:** a hand-made world has no wild land at all. `engine/wild.py:90-92` (checked): no
`wild.land` in the spec, so "nothing lives yet". Nine of the eighteen world-making scripts build by hand (patch_scripts.md §1). So a
hand-made world with the wild pack runs with an empty wild layer. Whether any run was misread because of this I could not find.

## 3. Lakes, water and fish

**3.1 The mere that could not be fished (case 5).** The first lake run (38.74, 16 Nov, $11): "The mere (about 12.9 km² of lake in
Meresby's ring) was never fished: the village has no parcel on it, and fishing works only at a parcel". The village's only fish
water was a pond the generator named the Brook, fished out in ten days. [[Q-57 Fishing, from the lake run|Q-57]] calls it "37.2's generator bug" (a pin `on: lake`
satisfied by a pond); cf3e2fe2 fixed the pin and remade the world on seed 9. Two causes, both shown. The generator's (model): a pin
fell back to something lesser, silently; the fallback is still there (`settle.py:100`: `else L.lake`, checked). The representation's:
the engine knows water only as parcels a village was allotted, so water in the ring that no parcel names does not exist for people,
though the wild summary holds it. [[Q-57 Fishing, from the lake run|Q-57]] (a) asked whether fishing should reach the ring's water as the hunt reaches "the wood
around"; it was folded into forays ([[L-105 Forays as their own track|L-105]]), which waits on [[D2-208 The world keeps the land it runs on|D2-208]]. Preventable by representation: yes, if a place's reach onto a
water body were part of the world and not a side effect of two cells.

**3.2 A laid lake comes out any size (case 6).** 38.71 §2.4 (14 Nov): "Hollows rarely fill. Lakes became meres on a river". [[L-75 The generator's lakes and heat target|L-75]]
(13 Nov) records it. [[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] fault 9 (20 Nov): the same primitive at the same place held 0, 0.9, 1.2, 1.4, 1.5, 31.5 and 37.2 km².
Answer: 3a2c15b2 keeps a laid lake outside the lake cap (`physical.py:295-297`, checked), which the audit grades over-fit (G1): the
quota remains, and the same world's seed 2 holds a 37 km² "mere". The prototype's tarn (02zzzo §2.1) states the outcome (an area, a
level, a rim): 52 of 52 at area, but 96% of the rim raised (a reservoir on a bank), and it was tuned on its own 17 cases (audit §2.4).
Strictly: the hydrology is a **model** fault (lakes are a count of the largest hollows, not catchment, depth and water balance), and
no storage format fixes it. What is representational is narrower and suspected, not shown: the file states a lake as a *shape to
dig*, not an *outcome to hold* ("so the file says how big the lake is", fault 9's proposed fix). Fault 10 (upland lakes too many, too
large) is model only.

**3.3 Fish missing from generated water (case 7).** Shown, and the clearest handoff failure in the records. `landgen/write.py`
writes no fish stock (generality.md §2; checked: no `fish` stock written in `write.py`). [[D2-229 One fish stock per water body|D2-229]] (17 Nov) put one stock on each water
body, with "the generator writes the water bodies ... the engine holds the stock on the body". As built, `waters.seed`
(`engine/waters.py:24-49`, checked) makes a body's stock by **summing its parcels' own S and K**. So if no script stocked the
parcels, the body has none. Four scripts stock by hand, by three different rules (survey §0.5; generality.md). The numbers then
inherit case 8: K follows the cells allotted, at most two, not the lake or reach. [[D4-120 A lake's fish by its size|D4-120]] on 17 Nov went 16, then 19,575 with a
pond's regrowth ("absurd"), back to 16, then to area × 7,500 with a threshold rule (`catch_and_lakes.md`, History): one day of
re-basing a quantity that had no home in the world. RESIDENT_FISH = 2.2 later restored the old balance after the food values moved
(audit S5). And the people's fish and the food web's fish are two stocks "about 60 times apart, linked one way" (generality.md;
[[L-116 The wild layer's fish and a water body, two ways|L-116]], deferred). [[OV-6 Seed each water body's resident fish at a world's making in the wild…|OV-6]] offers to seed the body's fish at World build from the ecology.

The 8 Dec correction matters for strictness: the prototype's "fisher refused by M1 in 18 of 18 worlds" was **not** this fault. The
worlds were made without the `water` pack (audit §2.2). With it, generated water has shallows and runs and lacks only resident
stock. That mistake is itself evidence of a storage weakness (packs as a list a maker must remember, read through a module global,
survey §5), but it was a setting, not a missing fish.

**3.4 Two cells of water (case 8).** [[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] fault 1: of 72 villages, 50 have two water cells, 3 one, 19 none, with a median 6.6 km of
stream in reach; `near_water[:2]` (`settle.py:335-337`, checked). On 17 Nov a village's water was made one parcel of two cells "(one
weir, one stock)" (13faf6fe), and reverted the same day at Zach's word (e70dcd0c): "the fish split it hid is fixed by one stock per
water body". That is a representation being bent to hide a stock-keeping problem, then the stock given its proper home. Model
(quota) first; representation second.

**3.5 Water counted twice (case 9).** 37.4 found on 16 Nov that the ecology's water measure counted each lake and the large river
twice: "the water cover already holds lakes and the large river's cells, so they are no longer added again by area and length"
(4a0a98f4). The fix halved the water feature (river world 44 to 20 km²) and moved a replay pin; the fish-eaters needed re-checking
([[W-60 Fixing the ecology's water counted twice, then rechecking the…|W-60]]). Cause, shown: the same water present in the summary in two encodings (as cover area, and as lake area and river length)
with nothing saying which is authoritative. Preventable: yes.

**3.6 Kinds of water the bodies cannot say.** generality.md §1: a fen is a cover, never a body; sea cells are outside the wild land,
so a sea parcel becomes a "pool" that freezes after two nights of frost; a lake cell is not river, and the sea and the window's edge
are one "out". No run is recorded as harmed. Listed because "it needs to support ecologies" will meet these first.

## 4. Parcels

**4.1 Parcels in pieces (case 10).** [[QV-5 Whether the generator should keep each parcel in one piece|QV-5]] (7 Dec): a sixth of generated parcels are in separate pieces even counting corners, a
third joined only at a corner; on the moor world 12 of 30. 02zzzn §2.4 gives the mechanism: a single cell of a use is joined to the
nearest piece "even if apart"; a forced merge silently changes cells' use and cover; "the parcel graph is forced connected by adding
adjacency between the nearest parcels that do not touch"; a parcel's terrain, soil and height are the mode or mean of its cells.
[[QV-5 Whether the generator should keep each parcel in one piece|QV-5]] notes "the engine uses only a parcel's size and neighbours", so no run failed; the harm so far is to the picture, and to c2viz's
honesty: [[OV-5 c2viz a generated world's river claims its own ground close up|OV-5]] gives cut-off pieces to the wild ground, which the audit (§2.6) calls a patch that hides state, and [[OV-8 c2viz draw a generated world's river on its own cells and drop…|OV-8]] offers to
undo. Cause: representation (a parcel is a count of cells and a list of neighbours, not a region) plus the allocator. It will become
a run-level fault the day anything reads a parcel's shape: routes, forays, flood, fire, a herd's position.

**4.2 A world file and its cells disagree (case 11).** `ground.fit` exists because "a world edited after generation differs from
its cells": parcels resized or added by a maker script, covers changed (Eelmouth's alder carr is a fen in the file and forest in the
cells). The fit lists what it moved; the cover mismatch "is not caught". Cause: two artefacts, one patched and one not, with no hash
and no patch log between them.

## 5. One quantity, several models

**5.1 Capacity (case 12).** generation_redesign.md (14 Nov, measured on `45ea678`): 31 of 36 worlds refused, all by the capacity
check; in a refused world every village got exactly the plots and wood the allocator wanted and the engine still read 0.75 against a
target of 0.69. "The allocator and the check use two models of the same quantity, and they drift whenever the engine's rules change
([[D4-103 The engine overhaul goes ahead, in phases|D4-103]], [[D4-112 The land's base fertility, multiplicative|D4-112]])". On 8 Nov 1 of 16 tries passed. The survey (8 Dec) counts five models; `hearth_heat` is defined three times
(`engine/capacity.py:18`, `landgen/settle.py:60`, `capacity/fuel.py:21`, checked), and `make_peoples.py:43` notes the generator's
reads a shorter year than the world's ([[L-75 The generator's lakes and heat target|L-75]]'s second half). Answers so far: a relative tolerance (67a7356f, 2 Nov), `warn_only`
(3933be82, 10 Nov) now in every generate-then-patch maker, `food_share` searches, `heat_share` by hand, seed loops. The audit
re-ran it: 24 of 24 calibration worlds refused. Strictly this is a **duplicated model**, not a storage fault: the world file holds
what both models need. A storage redesign helps only if it makes one model the sole reader of one form.

I could not reconcile two figures: 31 of 36 refused on 14 Nov, against 2 of 54 at generation on 7 Dec (02zzzo §1; neither for
capacity). Inferred: tolerance, `warn_only` or the configurations differ; not checked.

**5.2 The economy check against the engine (case 13).** [[Q-28 The economy check counts crops that winter will clear|Q-28]] (7 Nov): the takeover world passed the food check at 881 of 720; its
oats (ripe day 34) were cleared by winter on day 14, and both 60-day runs starved from day 20. The check counted crops the engine
would kill, and a crop "the engine recorded ... as sown on day 26, in the future". Same class as 5.1: a second model of the engine's
rules, living in the generator. The world it failed on was hand-built, so there was no generator to blame.

**5.3 Area ([[W-96 Space unified everywhere|W-96]]).** Zach, 23 Nov: "unifying all space everywhere which we considered in the past but I think didn't fully
implement. This is def needed": a cell of about 2 ha beside a field plot "yielding like about 0.1 ha". Benched. It is the same
fault in units: the cells, a unit of size, a plot, a stock's K per unit and a building's ground are separate scales joined by
constants in several files (`vocab.PER_UNIT` against `World`'s default grass, survey §3).

## 6. Old worlds and engine changes

**6.1 Old water worlds could not set traps (case 14).** [[W-98 Build stage 2, taking and making|W-98]] (23 Nov) made setting a trap lay wicker traps from the hands, and
making them a craft. The worlds written before seeded neither: in `water/river` 26 people knew `trap in water`, in `water/lake` 14,
in `water/runs` 45; none held a trap or could make one (wave_regressions §1). The gate check refused the worlds; `World()` ran them
anyway; stage 2's report had said a later unit would seed them, and it seeded only Eelmouth. Answer: `seed_water_traps.py` rewrote
five world files in place, with a comment line as the only record (checked in `water/river.yaml`'s head), and a gate at a run's start
(e69a8979). Cause, shown: a world file stores *state at one engine version* (who knows what, who holds what) with nothing saying
which version, so a change in what a craft needs cannot be told from a world that is merely poor. Had the file stored the intent
("this household traps") and the holdings been derived at build, the engine change would have carried: that is what
`livelihoods.fill` does for Eelmouth alone.

**6.2 Shims at load (case 15).** Three kinds, all checked in the code:

- names: `world.RENAMED_TECHNIQUES = {"drive": "hunting drive"}` and `renamed()` (`world.py:89-101`), after [[Q-109 The hunting method 'drive'|Q-109]]: the hunting method
  shared a name with the herd act, "Eelmouth refused a hunting drive, the Scattering drove a household's cattle into a wood". The
  clash itself was a registry fault, not storage; the shim is the storage cost;
- units: "a spec's game x 2.5 as the world is built" (`world.py:84-86`, [[D2-261 The older generic game stocks are counted in the new meat unit|D2-261]], f8e5a971), so the number in an old file means
  something else than the same number in a new one, and only the engine knows;
- copies: "hunt" copied to "hunt the wild" at build (`engine/wild.py:120-122`).

Each is reasonable alone. Together they mean a world file's meaning is fixed only by the engine that loads it.

**6.3 Versions exist for the state, not for the world.** `engine/schema.py` (WORLD_SCHEMA 15, fingerprints, a test that fails on an
undeclared field) is the project's one working contract, and it covers `World.s` and the journal. The world file's `generated:` block
holds `by`, `seed`, `configuration` and the people's seed and try (`write.py:431`; checked in `water/river.yaml`). No spec version,
no generator or engine commit, no cells hash. `land_kept.md` item 1 asked for "its content hash and the generator's version"; not
built.

**6.4 Pins re-pinned.** The commit log shows the pattern often: "the 4c replay pin changes with it" (4a0a98f4); "the 4c fingerprint
re-pinned for the water counted once" (5520c624); "tests re-pinned" (b7e2f25e, 7904f6a3); "the raids' replay pin re-pinned"
(dc60ae5c); "the forward hashes re-pinned from today's main" (9e3ffaa1). And tests that encode a layout: [[W-53 Floodplains in the generator|W-53]]'s merge left "15 fail
on tests built on the old layouts"; [[Q-57 Fishing, from the lake run|Q-57]], "four of 37.4's fowl tests encode the old layout". Mostly this is honest upkeep after a
decided change. The storage point is narrower: because worlds are remade by scripts (new seed, new layout) rather than kept and
versioned, a test on a generated world is a test on whichever layout the last remake gave.

**6.5 The wild layer is rebuilt at every load (case 16).** `engine/wild.py:86-126` (checked): at each `World()` the ecology starts
from `initial()` and is stepped through `history_years` (10) of the world's years, then plants, sites, legends, methods by land and
hens are seeded. So the animals a run starts with are a function of the engine's ecology code on the day of the run, not of the world
file; a world cannot be inspected for its starting game without building it; and every change to the ecology moves every world's
start. No single failure is recorded against this. Suspected costs, inferred: the replay pins above; E5 in the audit (rat illness
set against "today's rat densities"); and the over-fit prototype building a World to learn that "every person knows 'trap in water'
... once the world is built, which the spec does not show" (02zzzo §3). For "it needs to support ecologies" this is the central
storage question: is the ecology's starting state part of the world, or recomputed?

## 7. After generation: patches, bases, and the world that cannot run

**7.1 Patch scripts (case 17).** 18 `make_*.py` scripts, 3,365 lines; 9 by hand, 5 generate then patch, 4 load and patch
(patch_scripts.md). The audit's S1: every generate-then-patch maker checks first and patches after, "so the world that runs is never
checked"; the food check refuses `nutrition/eelmouth.yaml` and `runs_low.yaml` as written while their reports say `refused: []`.
The report file beside a world therefore describes a world that no longer exists. Cause: handoff. The patches are not inputs to the
generator and leave no record in the world; the report is not regenerated.

**7.2 No base world (case 18).** 38.71 §2.1 (14 Nov): the peoples worlds ran without `view: beliefs`, `evening`, `tags`, `ages`
because "every builder writes its own settings block, and nothing compares a world against the current standard"; §3: "anything not
restated is silently lost". The same note's founders-too-old and stores-before-harvest failures are **not** storage: they are
temporal checks nobody ran. Answered by a settings line at a run's start. `base:` exists (`world.load_spec`, merged again at run
time, survey §1) but is not a shared standard.

**7.3 A generated world cannot run (case 19).** Survey §0.1 (checked: the only `LV.fill` callers are `make_eelmouth.py:86` and
`peoplegen/calibration.py:105`). The run gate refuses all 18 default seed-1 worlds: P3 on every household, M6, P21 (02zzzo §1). The
last stage of the pipeline lives in one hand script.

**7.4 Hand-built against generated.** No record shows a hand-built world failing *because* it diverged; the hand-built probes are
deliberate (audit §5). The divergences that exist are structural: no cells, no wild land (§2), no `land:` block so base fertility
1.0 ([[D4-112 The land's base fertility, multiplicative|D4-112]]), no water bodies unless written by hand. They are two kinds of world behind one loader, told apart by absent keys.

## 8. Handoffs inside the generator (case 20) and the people (case 21)

- "features and configuration_params were dropped" on the way through (67a7356f, 2 Nov).
- The second sizing pass renamed places, "so the people changed" ([[W-53 Floodplains in the generator|W-53]]); fixed by keeping the first pass's names (b92dbd76). The
  people were keyed by place name, and the name was an output of a later stage.
- A world differed with PYTHONHASHSEED: ties broke by a set's order (80e66b6b, found remaking the lake world).
- Parallel calibration runs "raced on one file (calibration.json), which was rebuilt by hand from the logs" (38.71 §2.3).
- `packs.CURRENT` is a module global set by every `World()` (`packs.py:19, 35`, checked); the generator builds about four Worlds a
  pass. `tree_forward` mutates the caller's base (survey §5). No failure recorded; the 8 Dec pack mistake (§3.3) is its near relative.
- The people: 0 of 148 kin ties crossed villages; 13 spouses came from "Ashby", a place not in the world (generation_redesign,
  14 Nov). Model, not storage; the backward build ([[WV-2 The backward family-tree build bridged into world generation as an…|WV-2]], merged 8 Dec, opt-in) answers part. The storage part is the two passes: land
  sized, people made, land sized again.

**Regeneration (case 22).** "Regenerating Eelmouth even at its own commit gives cells that differ (three parcels fitted, one cover
different)" (`c2viz_land_and_water.md`). So "a world is remade exactly from its seed" (`make_calibration_worlds.py:14`) is not safe
for worlds that were patched, and `land_kept.md` rejected regeneration for this reason on 10 Nov. Separately, three live runs
(about $63) were lost when a container was rebuilt ([[L-147 Live runs kept durably as soon as they finish|L-147]]): durable storage of runs, not representation.

## 9. Patterns across the cases

1. **A summary was promoted to the world.** Cases 1, 2, 5, 8, 10, 11 and the deferred designs waiting on [[D2-208 The world keeps the land it runs on|D2-208]] (forays, animals
   placed by habitat, clearing at grain, [[L-105 Forays as their own track|L-105]]) all come from the parcel graph being the only thing the engine holds. [[D2-222 The environment's places|D2-222]] (17 Nov)
   deliberately keeps cells unstepped, with parcels and areas holding the stocks; "one grid or several" ([[Q-50 One grid or several|Q-50]]) was closed in triage
   without a decision. The decision [[W-25 Keeping each world's full 150 m land with it|W-25]] waits on is this one.
2. **Things between the cells and the parcels have no home.** A lake, a reach, a wood, a fen, a shore: each first appeared as a side
   effect of parcels, then got its own table after a failure (water bodies, [[D2-229 One fish stock per water body|D2-229]], after the lake runs). Fens, the sea and woods
   have not yet. An ecology needs exactly these.
3. **Writer and reader are not bound.** Fields written and unread, fields read and unwritten, fish that the engine sums from stocks
   nobody wrote, packs a maker must remember. The state has a schema; the world file has none.
4. **One quantity, several holders.** Capacity, water, fish, area, a parcel's size. Each disagreement was met at the check or with a
   constant (audit §6), because no holder was the authority.
5. **The file stores consequences, not intent, and not its version.** Who holds traps, how many fish, K in old units. When the engine
   changes what those mean, the file is wrong and nothing says so. Where intent is stored and consequences derived (Eelmouth's
   livelihood rows), an engine change carried.
6. **Made in two places.** Part at generation, part by script, part at load. The check, the report, the cells and the picture each
   see a different one of these worlds.
7. **Found by Zach or by a live run, not by a check.** The land thrown away (10 Nov), the weather (16 Nov), the mere ($11 run), the
   invented plans (6 Dec), parcels overlapping the river (7 Dec). The two checks that should have caught unmet pins are hard-coded
   true (`write.py:618, 671`, checked).

## What a redesign must prevent

- A run without the exact land it ran on, hashed and tied to its world file; a picture or analysis that must regenerate.
- A world file that does not say what it is: spec version, generator and engine commit, cells hash, packs, and every patch applied
  after generation, in order.
- A check or report that describes a world other than the one that runs (checks after the last change, not before).
- A quantity with two holders: one authority each for capacity, a water body's size and stock, area, and a parcel's extent.
- Fields with no reader and readers with no field: a declared contract for the world file, tested as `schema.py` tests the state.
- Features that exist only as side effects of parcels: water bodies, reaches, shores, fens and woods as things a place can reach,
  with their own stocks, so "a lake beside the village" is fishable by construction.
- Pins and settings that fall back or vanish silently (`on: lake` to a pond; settings not restated).
- Load-time construction that is invisible in the file: either the starting ecology, shallows, methods and holdings are stored (and
  hashed), or the file names the rule and version that derives them.
- Two kinds of world behind one loader told apart by missing keys: hand-built worlds should state what they lack.
- Engine changes that silently break stored worlds: stored intent where it can be derived, migrations with a version where it cannot.

## What is not a storage problem

- Lake hydrology (faults 9 and 10), the trench, the breach cap, rain spent on the coast, chalk everywhere, wood at 30% in all 24
  worlds, tree line by annual mean: generator models.
- Every village on floodplain clay; two water cells; uniform households: allocation by quota.
- Capacity refusals: a duplicated model. The takeover world's starvation: a second model of the engine's seasons.
- The weather ignoring rain already in the file: an unbuilt reader ([[D2-220 The weather takes each place's climate from the generated land|D2-220]]).
- The peoples run's old founders and empty larders: temporal checks not run. Ashby and no kin between villages: the people model.
- Firewood taking half of all acts (a prompt example); the drive name clash (registries); the prototype's fisher (a pack left off);
  `warn_only`, P17, P20 (checks changed); tuning to the world in front of the session (process, audit §6).
- The three lost live runs (durable run storage, [[L-147 Live runs kept durably as soon as they finish|L-147]]).

## Open questions

1. Are the cells the base space, with parcels, areas and bodies as groupings of cells ([[Q-50 One grid or several|Q-50]], closed without a decision), or do the
   layers stay separate with declared maps ([[D2-222 The environment's places|D2-222]])? Everything in §2, §3.1 and §4 turns on it.
2. Is the ecology's starting state stored with the world, or recomputed at load from a named, versioned rule? At what cost in file
   size and in freedom to recalibrate?
3. Where do cells live ([[W-25 Keeping each world's full 150 m land with it|W-25]]: about 7 MB a world, not in git)? Without an answer, "a run keeps its land" holds only on the machine
   that generated it.
4. Past runs: which can have their land remade and verified, and which are marked "land not kept" (`land_kept.md` item 5)? How many
   published runs are in each class is not recorded anywhere I found.
5. Does a world file store intent (livelihoods, "fishes here", a lake of 3 km²) with consequences derived at build, or consequences
   with a version? The trap case argues for intent; reproducibility argues for stored consequences. Probably both, with a hash.
6. Should `World()` refuse a world its version cannot read, or keep shims? Today shims, and a gate only where a paid model acts.
7. The 14 Nov and 7 Dec capacity refusal rates (31 of 36; 2 of 54) are not reconciled.
8. Did any hand-made world run with the wild pack on and an empty wild layer, and was it read as evidence? Not found either way.
9. Which publish path carried land after 6 Dec (`publish_hf.py` FILES has none; `exchange.py` LAND_FILES has)? Not traced.

## Sources

Records (read with `tools/records.py show`): [[W-25 Keeping each world's full 150 m land with it|W-25]], [[D2-208 The world keeps the land it runs on|D2-208]], [[D2-174 A world under the graph|D2-174]], [[D2-177 The generator's first stage writes today's world format plus the…|D2-177]], [[D2-220 The weather takes each place's climate from the generated land|D2-220]], [[D2-222 The environment's places|D2-222]], [[D2-229 One fish stock per water body|D2-229]], [[D2-261 The older generic game stocks are counted in the new meat unit|D2-261]], [[D4-102 Carrying capacity is measured, by level, from the engine's own rules|D4-102]], [[D4-103 The engine overhaul goes ahead, in phases|D4-103]], [[D4-112 The land's base fertility, multiplicative|D4-112]],
[[D4-120 A lake's fish by its size|D4-120]], [[L-75 The generator's lakes and heat target|L-75]], [[L-105 Forays as their own track|L-105]], [[L-116 The wild layer's fish and a water body, two ways|L-116]], [[L-147 Live runs kept durably as soon as they finish|L-147]], [[Q-28 The economy check counts crops that winter will clear|Q-28]], [[Q-45 The generation redesign|Q-45]], [[Q-50 One grid or several|Q-50]], [[Q-56 How the weather should follow each place's climate from the generated…|Q-56]], [[Q-57 Fishing, from the lake run|Q-57]], [[Q-100 Old water worlds|Q-100]], [[Q-109 The hunting method 'drive'|Q-109]], [[QV-5 Whether the generator should keep each parcel in one piece|QV-5]], [[QV-6 What the world generator is for|QV-6]], [[OV-5 c2viz a generated world's river claims its own ground close up|OV-5]], [[OV-6 Seed each water body's resident fish at a world's making in the wild…|OV-6]], [[OV-8 c2viz draw a generated world's river on its own cells and drop…|OV-8]], [[W-51 Testing the weather across dry, cold, coastal and mountain worlds…|W-51]], [[W-53 Floodplains in the generator|W-53]], [[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]], [[W-56 One fish stock per water body, the engine half|W-56]],
[[W-60 Fixing the ecology's water counted twice, then rechecking the…|W-60]], [[W-96 Space unified everywhere|W-96]], [[WV-3 The c2viz map caught up to the engine|WV-3]] to [[WV-6 The generator redesign|WV-6]]. Notes: `survey.md`, `../02zzzp_overfit/README.md`, `../02zzzo_landfill/patch_scripts.md` and `results.md`,
`../02zzzn_generator_review.md`, `../02zzt_calibration_suite.md` §5, `../02zzo_weather_conditions.md`,
`../02zzzh_hunt_fish/wave_regressions.md`, `../02zzzl_waters_calib/generality.md`, `../02zzf_generator_speed.md`,
`docs/review/38_space_engine/71_world_building_gaps.md`, `74_lake_run1.md`. Proposals: `land_kept.md`, `c2viz_land_and_water.md`,
`generation_redesign.md`, `catch_and_lakes.md`. Code: `engine/run.py`, `world.py`, `wild.py`, `waters.py`, `schema.py`, `packs.py`,
`landgen/settle.py`, `physical.py`, `write.py`, `publish_hf.py`, `engine/exchange.py`. Commits as cited.
