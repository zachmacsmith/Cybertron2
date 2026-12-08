---
id: docs/review/37_growth/02zzzo_landfill/results.md
kind: note
updated: "2026-12-08"
---
# 02zzzo: the prototype's results (7 Dec 2026)

*note · `docs/review/37_growth/02zzzo_landfill/results.md`*


**Corrected 8 Dec ([[WV-5 An audit for over-fitting|WV-5]], `../02zzzp_overfit/README.md` §2):** the sweep graded the fill by its own search predicate. Read from the
written parcels of the generator's own allocator, the fill meets every fact in 43 of 72 seed-1 stated worlds (70 on its own cells),
today's pins in 11 (7); salt marsh holds in 5 of 17 places, downs in 3 of 18. (The fisher's refusal is withdrawn: see the correction under §3.) The use stage's "16 of 18 pass" is the objective the draw optimised, not evidence the worlds work. The lake's sweep numbers come
from an earlier version of the tarn than the committed code.

For [[WV-4 The land generator redesigned, scoped|WV-4]] and `proposals/generator_fill_repair.md` §7.2 and §8.1. The code is `proto/landfill/`. Raw results:
`proto/landfill/results/` (`baseline.json`, `battery.json` and `summary.md`, `uses.json`, `edits.json`).

## 1. Default worlds, today's generator (no statement)

54 worlds (18 configurations, seeds 1 to 3), generated with people (`baseline.py`):

- refused at generation: 2 of 54 (fen with islands seed 3: a laid river; isthmus seed 2: food over the run at 1.03);
- warnings: succession 53, dependence 30, chokepoint 23, food over the run 13;
- about 63 s a world (two passes with people).

The run gate at the run's start (`gate_check.at_start`) refuses **all 18** seed-1 worlds: P3 (no livelihood row) on every household,
M6 (no one able to make wicker traps within a day) on every household, P21 (no beliefs view) on every world, P2 (no keeper line) in 9.

## 2. Stated worlds: siting and land repair (`battery.py`, full sweep)

270 cases: 18 configurations x seeds 1 to 3 x five statements. Today = today's pins (`settle.choose_sites`, with write.py's word
primitives). Fill = the prototype (joint siting, then land control points).

| Statement | Today: refused | Today: sited, a fact unmet (silently) | Today: all met | Fill: met by siting alone | Fill: met with land repair | Fill: refused by name |
|---|---|---|---|---|---|---|
| none (control) | 1 | 0 | 53 | 54 | 0 | 0 |
| river and salt | 27 | 27 | 0 | 7 | 45 | 2 |
| copper and grain | 8 | 27 | 19 | 30 | 24 | 0 |
| fen and downs | 3 | 51 | 0 | 6 | 48 | 0 |
| lake and woods | 51 | 3 | 0 | 3 | 50 | 1 |

Fill met 267 of 270; today's pins met every fact in 72 of 270, and in none of the stated worlds but copper and grain. Facts today's pins
cannot say, dropped before siting: woods (108 places), fishes, salt marsh, fen, downs (54 each).

Repairs by fact (fact met at the end / repairs): lake 51/52, fen 50/50, salt marsh 42/46, copper 41/42, by the sea 37/38, in the hills
33/33, on big river 5/7.

Locality (worlds met by a local repair): cells changed (terrain or river class), median / 90th percentile: 34% / 54% within 3 km;
2.5% / 20% at 3 to 6 km; 0.1% / 6% at 6 to 12 km; nothing beyond. A coast added where the window had no sea (35 worlds) changed a
median 6% of the whole window.

The three refusals, each by name: two places that could not stand together after the spacing gave (isthmus 1; twin bays 2), and a
saltmarsh not made after two repairs (scarp and vale 1).

About 13 s a case (siting and repair; no people).

### 2.1 The lake

The old lake primitive digs a bowl and the water finds its own spill: nothing below a threshold, 10 to 49 km² above it ([[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] fault 9).
The prototype's `tarn` is an outcome primitive: a lake of a stated area, cut into the elevation in real space after the shapes, with a
water level and a rim.

- **Area:** 52 of 52 tarns in the sweep came out at the stated area (1.87 to 3.19 km² for 2.0 and 3.2 stated; median 2.0). Before it,
  the lake statement was met in 10 of 27.
- **Two faults found and fixed on the way:** a tarn beside a natural hollow that filled higher merged with it, the whole was not land
  that allows a lake, and the engine drained both (0 km²); and the centre at the lowest ground beside the site put the lake on a slope.
  The centre now goes where the ground across the lake is flattest.
- **The rim is the open problem.** With the level at the 40th percentile of the ground round it and above any water standing beside
  it (the sweep's version), 96% of the rim was raised (median), 20 m at its highest (median, 47 m at most): a reservoir on a bank,
  not a lake in a hollow. With the level at the 15th percentile and the rim kept only shallower than a lake's depth under the water
  beside it (17 cases after the sweep): still 17 of 17 at area, but 20% to 100% of the rim raised (median about 75%), 4 to 42 m at
  its highest (median about 14 m).
- **Why:** the tarn is cut into the raw elevation, which is pitted nearly everywhere before the engine breaches it; what looks like
  water standing beside it is mostly not water. A lake of a stated area belongs in `physical.build`'s lake stage, on the breached land
  (keep this hollow, at this level), not in the elevation. That is an engine change ([[W-54 The twelve calibration worlds and an audit of the generator across…|W-54]] fault 9), outside the prototype.

## 3. The use stage: livelihoods drawn and the gate in the loop (`uses.py`)

The 18 default worlds of seed 1, generated with people. For each: livelihoods drawn for every household; `livelihoods.fill`; the
beliefs view set (P21: a writer's default); the run gate (`at_start`) inside the loop, with M8 (the make probe) only on the last
round.

The draw:

- a village affords the built livelihoods whose `fits` its parcels meet (covers; a brine spring; a mill site, read as a parcel on a
  river, the prototype's reading);
- each village's first household takes its food living (farmer on field, else herder, fisher, hunter);
- the rest are drawn one at a time to meet the most unmet needs within a day: the rows' `depends.needs`, and the gate's needs read
  as needs (M6: the maker of the gear a known craft sets). Never two of one living in a village, nor one already in reach while
  others are not; chokepoint holdings first; a keyed draw on ties;
- the needs are read off the world as built after the fill (the draw runs twice): every person knows "trap in water" at known
  once the world is built, which the spec does not show;
- a household refused by P3 or M1 has its core living banned in its village, with the gate's reason, and the draw is made again (M1
  is a fact of the ground and the stores: no living drawn elsewhere changes it).

| | Before | After |
|---|---|---|
| Worlds passing their own run gate | 0 of 18 | **16 of 18** |
| Refusals | P3 18, M6 18, P21 18, P2 9 (worlds) | M6 1 (2 households), P5 1 |
| Rounds | | 1 in 5 worlds, 2 in 11, 3 in 2 |

Drawn (core livings, 142 households): farmer 71, basket maker 31, miller 29, builder 6, hunter 4, herder 1.

What it shows:

**Correction, 8 Dec (later):** the fisher's refusal was this session's error, not the generator's: the prototype's worlds were made with the calibration suite's packs (`wild` only). With the `water` pack on, generated water holds the shallows (every water and fen parcel) and the wild layer's eel, salmon and lamprey runs, and M1's fish within a day passes. What a generated world lacks is each water body's resident fish stock (`waters.py`, [[D2-229 One fish stock per water body|D2-229]]; drawn by angling), which only the world-making scripts write ([[L-75 The generator's lakes and heat target|L-75]]). The use stage's whole run (§3) was made without the water pack, so its draws, its bans and its 16 of 18 are to be re-run with it.

1. **(Withdrawn, see above.) No fisher survives in a generated world.** The fisher was drawn and refused by M1 in **18 of 18** worlds: the generated water
   parcels carry no fish stock, so "drying fish needs fish, and none is to be had within a day". The fisher fits by its cover
   (`water`) and fails by the stock. The patch scripts add fish by hand for this reason (`patch_scripts.md`). A livelihood's fit has to
   be tested by its source (the stock the gate reads), not its cover, and the generator's water has to carry its fish (the land's
   ecology, or the household layer's stated runs). Cord and nets was banned twice the same way.
2. **The society is shaped by a universal craft.** Every person sets traps at known, so every household needs a wicker-trap maker
   within a day (M6, refuse), and the draw put a basket maker in 31 of 142 households, nearly one per village. Whether everyone is
   meant to set traps (the build's default) or the trap is a fisher's craft is a design question, not the generator's. It decides the
   shape of every generated village.
3. **Copper is a need nobody meets:** of the 106 village needs left unmet, 71 are copper; then flour (13), stone and timber (6 each),
   salt (5), snares (3), traps (1), hay (1). Copper is short in every world (P11, a warning: a farmer's living needs copper; no default
   village has rock, so no smith). 89 of the gaps have no lever but the land (no village affords the living); 17 a link (a village a
   little more than a day off affords it). Whether default worlds should be short of copper (a designed scarcity) or have a smith in
   reach is [[QV-8 Whether a place is stated by its livelihoods|QV-8]]'s dependence question.
4. **The two left refused:** estuary and fens: the only trap maker is more than a day from one village (M6 x2): the next lever is a
   link (the roads stage), not prototyped. Watershed divide: `livelihoods.fill` gave one person 21 seeded lines, over the gate's cap
   of 20 (P5): a fault in the fill (a second trade's lines added past the cap), not the generator's.
5. **The gate's cost:** `at_start` took 45 s a world (with other work running), nearly all of it M8's make probe, which deep-copies
   the whole world for each village and each make technique. In the loop it runs on the last round only (M8 is report-level: a check
   on the code). Without it a round is a few seconds.

Warnings after: M3 and M4 in 18 (traps not made by the first run; no stone within a day), P11 in 18 (copper), P7 in 18 (crafts without
lessons), P18 (the village rule) in 13, down from 18.

## 4. Determinism and edits (`edits.py`)

Six cases: the same statement gives the same sites, 6 of 6. A must added to one place moved no other place in 4 of 6; in 2, one
unpinned place moved, pushed by the spacing (soft pins are for that).

## 5. Not prototyped

Use within bounds and the aims' ladder (food and heat: the capacity package in the loop); the household layer from holdings
(buildings, herds, gear, stores, fish and salt sized to the ground); links as road constraints; soft pins.
