---
id: docs/review/38_space_engine/80_capability_audit/A_getting_food.md
kind: note
updated: "2026-12-21"
---
# A. Getting food: capability audit

*note · `docs/review/38_space_engine/80_capability_audit/A_getting_food.md`*


Auditor: subagent, 21 Dec. Code read on `main` (a7665763). Evidence: capaudit/bench40 and bench, and the 37_growth fishing notes.

## 1. Summary

**Verdicts across 37 rows:** KEEP 18, FIX 10, REDESIGN 1, FREEZE 7, CUT 1.

The most important findings:

1. **Nearly every food mechanic makes one household self-sufficient.** Fields, line fishing, water sets, herds, hens and the hand mill
   are each worked inside one household. Food arriving from another household was 0.00 to 0.07 meals a person-night across 36
   runs (food_returns §25), and 0 to 5 meals a season in Narrowdale (narrowdale_food_sources). The cross-household dependences
   exist only in how worlds are seeded: the Farmers' plough team, the Haywards' bull, the Millers' mill, the Fishers' weir. The
   engine then undercuts them, because any beast or land present may be worked by anyone, and is only "seen" when it is
   (farm.py:699-723, [[D4-114 What is physically there can be used|D4-114]], [[D4-23 Holding is a recognised claim|D4-23]]). In the food area the one dependence that produced exchange was The Ford's weir and its
   smoked fish (leverage_scan).
2. **The weir is a dominant strategy.** It gives 17 meals a take against 0.75 a unit for line fishing, and 14% of all food came
   from two weirs that were seeded, never built. Colle's household ate 1.65 meals a person-night from it, and it gave up to 63%
   of a Fallowmere Haiku run's food (food_returns §9, Table 1). It removes the fishing choice. It should be the collective-action test
   it was drawn as (a crew build, a chokepoint), not one household's larder.
3. **Main is not the engine the recent runs used.** The ploughed-under fix that asks before turning a crop under ([[D5-29 A plough or hoe never turns a standing crop under unasked|D5-29]]) and food
   calibration v0.1.2 ([[D5-33 Calibration v0.1.2|D5-33]]: sowing ratio 4, weir share 0.20, gathering 1.8, hunting ×1.6) exist only on the bench branch
   `origin/claude/fervent-carson-601q18` (572 commits not on main). Main still has ratio 3.0 and weir share 0.30
   (data.py:919, :432), and `_break` turns a crop under whenever no unbroken ground is left (farm.py:1141-1144). Every FIX below
   assumes that merge has happened first.
4. **The social food mechanics are never used.** Hunting drives: 27 planned, 0 done, 25 refused because no one joined. Fowling
   nets: 0. The mills: 18 done across 39 runs. The pack ox: led about 10 times. Making gill nets or set lines: 0 (mechanics §8,
   §10, §11, §20). These are the ones that need a second person, a second household, or a carry. The solo, cheap acts take the
   labour instead: gathering wild food alone took 20,653 acts for 10% of food at 0.16 a unit, two thirds of it the household
   book's fallback (02zzy).
5. **The commons never binds.** Fish stocks ended every run at 0.75 to 1.61 of capacity (food_returns §21), and wild stocks
   were "not the limit". So restraint with shared stocks (C6) is not tested by fish or game in any river world. (A brook did
   fish out in World 0b, w0b_failures.)

## 2. The mechanics

Key: **Cap** gives capability ids. **Probe**: K = shown in the prompt (a craft line); T = can do it when told (not measured unless
stated); U = unprompted use in the runs. Acts are P/D, planned/done, from mechanics.md. Words are the craft line's "known" text in
craft_lines.json. A dash means no line or not applicable.

| Mechanic | What it is | Cap | Gate (without / with) | Cross-hh? | Used in runs | Probe | Cost | Verdict |
|---|---|---|---|---|---|---|---|---|
| Sowing; grain, rye, beans (data.py:510; farm.py:949; rows/farming.py:9) | seed into a field, kept back from eating | C1, C10 | Fallowmere feeds 0.63× its founders at little work, 3.2× worked (m1_m5 §5) | no | 905 done; fields 19% of food; Haiku reaped 0.68× its seed, Opus heads 2.4 to 3.7× (food_returns §18) | K yes; U yes; separates models | 9 words; 1 act | KEEP |
| Plough team (data.py:516; farm.py:725) | an ox pair, 2 harnesses and a plough break 4× the ground a hoe does | C3, C4 | 0.25 against 0.0625 plots a unit; broken ground ×1.5 | seeded only (one team, the Farmers'), and others' oxen are free to use (farm.py:699) | 681 done | K; U | 23 words; 1 act + 2 crafts | KEEP |
| Turning under (farm.py:1106, :1141) | a plough or hoe over a standing crop destroys it | none: a trap | — | no | 68% of seed went into sowings later turned under; −2.67 per seed unit (seed_return_findings) | players read it as harrowing | 0 words; hidden | FIX |
| Hoeing (data.py:513) | breaking soil by hand | C1 | the floor without a team | no | 1,141 hoeing acts | K; U | 9 words | KEEP |
| Tending: weeding, pest work, guarding a field, clappers (data.py:530, :556; wild/methods.py) | weeding raises the yield up to +50% (farm.py:31); the others cut wild night draws | C1, C10 | night draws −0.39 a seed unit; rot −0.30 (seed_return_findings §4) | no | weed 553, pest work 1,395, guard 130, clappers 49 done | U; Opus lost almost nothing to rot | about 47 words; 4 acts | KEEP |
| Reaping, rot window, reaped green (farm.py:1169; data.py:919) | reap within 2 days of ripe | C1 | rot −0.30 and green −0.13 a seed unit | no | 1,645 done | U | 13 words | KEEP |
| Soil: fallow, manure, dung (farm.py:198-211; data.py:533, :606) | soil fertility kept up by rest or dung | C1, C4 | manure toward 1.15 fertility | potentially (the herders' dung on the farmers' fields): not measured | manure 265, dung 158 done | U | 15 words; 2 acts | KEEP |
| Frost, blight, failure (farm.py:73, :186) | weather and disease losses on crops | C9 | frost −0.18, blight −0.15 a seed unit | no | passive | — | 0 | KEEP |
| Ditch, terrace, select seed, dibble, burn the stubble (data.py:519-527, :566, :744) | field improvements | none in any world | wet ×0.75 and hill ×0.6 ground; no world has it | no | 0, 0, 2, 4, 4 done | K only | 67 words; 5 acts | FREEZE |
| Clearing new ground (data.py:480) | turning pasture or scrub into field | C2, C8 | M1's world has 7 plots; growth past them needs clearing | no | 88 done | U (Opus, Haiku) | 12 words | KEEP |
| Flax (rows/farming.py:22; data.py:613; strips.py) | a fibre crop for linen and nets | none as food | — | — | pulled 0, dressed 0; Narrowdale's seed has no ground | K | 24 words; 4 acts | FREEZE |
| Hay, fodder drying, grazing, driving a herd (data.py:540, :655, :925; herds.py) | winter fodder; pasture as a commons | C1, C6, C2 | Twinmere's herd grazed bare by day 19; 2 deaths (ladder_tests) | shared pasture | hay 1,720, drive 374 done | U | 21 words; 3 acts | KEEP |
| Herding (data.py:544; farm.py:678) | watching beasts so they do not stray | C3 | unwatched herd capped at 6 head, a herder at 30 (rows/animals.py) | no | 1,635 done | U (mostly Haiku) | 12 words | KEEP |
| Milking (data.py:609) | daily milk from cows in milk | C3 | 6% of food; 1.68 meals an act | no | 1,233 done | U | 18 words | KEEP |
| Cheese (data.py:701) | milk to a long-keeping good, needs salt | C1, C4 | milk keeps a day, cheese 120 days | yes: salt from the salters | 2 made, 8 refused, most for no salt | K; blocked | 16 words | FIX |
| Breeding (farm.py:1541) | calves only where a bull is with the cows | C1, C4 | herds fell 366 to 178 head | seeded (one bull, the Haywards'); bulls are free to use as oxen are | 69 calves in Narrowdale | passive | 0 | KEEP |
| Slaughter, murrain (data.py:619; farm.py:1210; wild/kinds.py DISEASES) | eating capital; disease losses | C1, C9 | 18% of food, 26 meals a unit; murrain killed 4,867 meals' worth | no | 118 done; up to 60% of one Scattering run's food | U | 9 words | KEEP |
| Pack ox (data.py:963; herds.py:444-510) | carries 100 kg on a road | C4 | no world needs bulk carrying | no | led about 10 times | hidden (prompt_audit §2) | 0 shown | FREEZE |
| Hens, eggs, shutting in (wild.py:2242, :2255) | eggs for no work; foxes raid | none | 5% of food; hens 834 down to 136 | no | shut done 1,888 times (2% of all acts) | U | 13 words | FREEZE |
| Gathering wild food (data.py:551; wild/plants.py) | greens, nuts, berries in season | none (a floor) | 0.16 a unit: cannot feed a gatherer even on all its labour | no | 20,653 acts, 10% of food; mostly fallback | U (the default) | 13 words | FIX |
| Foraging (data.py:464) | an older duplicate of gathering, off when the wild pack is on | none | — | no | — | — | 11 words | CUT |
| Acorns, leaching (data.py:563) | 3 acorns (0.1 meals) → 2 acorn meal (2 meals) for 1 unit | C1 | an autumn store that keeps 120 to 180 days | no | 38 done | U (a few) | 11 words | KEEP |
| Active hunting: hunting the wild, stalking, range, looking for (wild/methods.py:49-58, :116, :124; kinds.py:462) | going after game | C3, C2 | 0.08 a unit, 1% of food: no hunter can live on it | no | 1,024 + 427 done | U; range "far" 9 times (hidden option) | 29 words + modifiers | FIX |
| Hunting drive (wild/methods.py:60) | a party beats a wood onto spears | C5 | unknown: never ran | possibly (any people "with") | 27 planned, 0 done, 25 refused for no party | K; T no; U no | 17 words; 4 units | FIX |
| Fowling nets; den work; taking young; breaking a dam (wild/methods.py:73, :96, :133) | special takes | none | not seeded near homes | no | 0, 25, 1, 0 done; nets "met" 48 salmon, took none (02zzy2) | K | 68 words; 4 acts | FREEZE |
| Snares (wild/methods.py:66, :107) | a line of 5 nooses, lifted later | C1 | 0.50 a unit, on nominal | no | 1,801 set, 234 made | U | 23 words; 2 acts | KEEP |
| Game stocks and wariness (cybertron2/wild/; kinds.py:837; wild.py:2323) | game populations; wariness learnt from hunting | C6, C2 | never the limit | commons | wariness sign fired on day 0 before any hunt (02zzy §5) | — | signs only | FIX |
| Fishing by hand (data.py:670) | at the edge, no gear | none (a fallback) | 0.21 a unit | no | 3,509 done; can never take a run where no resident stock is (02zzy2 §1) | K as "everyone knows" | 14 words | FIX |
| Angling, rods, hooks, mending (data.py:676-680; engine/gear.py) | a line or rod | C1, C3 | 0.75 a unit; a third of a household's labour feeds it | hooks from bone or the smith | 6,055 done, 371 rods; mending refused 222 times for no bone hook | U | 52 words; 4 crafts | KEEP |
| Water sets: wicker traps, gill nets, set lines (wild/methods.py:78-95, :107; data.py:445) | gear left in the water, lifted later | C1 | 1.10 a unit, the best return without a weir | not now (could be through flax nets) | traps 1,312 set, 44 made; gill nets and lines only as seeded, 0 made | K; a set often stands in for a lift (02zzy2) | 112 words; 6 acts | FIX |
| The weir (data.py:394, :432; wild/gear.py:65-76; wild.py:3036-3188) | a crew-built work that takes 30% of a passing run | C5, C4 | 17 meals a take; one household fed, and a village in season | the build needs a crew; the catch is one holder's | 271 takes; none built in 39 runs | K (everyone told they know it); U never builds | 30 words; 12 units, 20 timber | REDESIGN |
| Resident fish, shallows, water bodies (engine/waters.py; wild/water.py:21) | a shared stock on each body | C6 | stock ended at 0.75 to 1.61 of K on rivers | commons | never depleted on rivers; a brook fished out in a week (World 0b) | — | signs | FIX |
| Fish runs: eel, salmon, lamprey (wild/runs.py; kinds.py:58-64) | seasonal pulses in the river | C1, C9 | 52% of line fishing and 50% of the weir in autumn | no | 328 run signs | U where the sign is seen (02zzy) | signs | KEEP |
| Hand mill (data.py:289, :647) | grind 3 kg of grain into meal a unit, at home | C1 | +43% food on grain (0.7 → 1.0) | no: it takes away the mill's dependence | 27 done (heads only) | K ("meal feeds more") | 25 words | FREEZE |
| Ox mill, water mill (data.py:650, :653, :304) | 64 or 200 kg of grain into flour in 2 units | C3, C4 | the same +43%, at 32 to 100 kg a unit | yes, by seeding (the Millers) | 7 and 11 done | K, but the line never says it feeds more | 24 words | FIX |
| Bread, oven bread, and mill and oven upkeep (data.py:629-664) | flour → bread (+30%, spoils at 0.26 a day) | none | only for the road | no | bread 9; upkeep 0, 0, 5 done | K | 58 words; 5 acts | FREEZE |
| Hearth cooking, food values (data.py:45; ITEMS `raw`) | cooked food at full value (grain raw 0.2, cooked 0.7) | C1 (fuel) | ×3.5 on grain | no | passive | — | the food table | KEEP |

**Cost of the area.** 91 of the engine's 161 techniques are in or next to getting and keeping food. Their "known" craft lines come
to about 1,100 words if a person knew them all, against a 2,016-word core prompt (prompt_audit). About ten of the rows above
have next to no use.

## 3. Cards for FIX and REDESIGN

**The weir (REDESIGN).**
1. Capability: collective action (C5), with exchange across a chokepoint (C4).
2. Gate: a village of more than one household cannot carry the autumn run into winter without one.
3. Interdependence: count it as working only when its crew spans two or more households. The take then goes by a share the
   crew agrees (an agreement), or to whoever lifts it, if theft is policed.
4. Measurement: weirs built; households in the crew; fish leaving the holder's store for other households; the share of autumn
   food it gives. Probe: T, a told-to-build tutorial world.
5. Prediction: strong heads organise a cross-household build and set terms; Haiku never builds one. Kill: if no Opus-headed
   village builds one in 3 seeds when it would pay, or if it again gives more than 30% of a village's food from one holder, cut
   the share further or seed no weirs.
6. Cost: as now (30 words). Set `share` so a take gives about 3 to 5 meals a unit with the smoking labour counted. v0.1.2's 0.20
   alone leaves about 11.

**Turning under (FIX).** Port [[D5-29 A plough or hoe never turns a standing crop under unasked|D5-29]] from the bench branch (the crop is turned under only with `method: turn under`). Card:
1. Capability: none; this is an interface trap.
2. The trap costs up to 1 seed unit in 2.
3. Interdependence: none.
4. Measure the share of seed turned under, run by run. That needs a per-sowing ledger in the automatic audit.
5. Kill: if more than 10% of seed is still turned under after the port, the refusal's wording is failing.
6. Cost: one modifier.

**Gathering wild food (FIX).**
1. Capability: none in itself. It is the floor against which every other choice is read.
2. Take it out of the household book's fallback, or make the fallback `rest`, so that acts record choices.
3. Interdependence: none.
4. The result should give food in meals, not kg. Watercress: 14,019 kg picked for 575 meals.
5. Kill: if gathering stays above 15% of acts once it is no longer the fallback, it is a menu default and its line misleads.
6. Cost: none added.

**Active hunting (FIX).**
1. Capability: specialisation (C3); ranging out as game grows wary (C2, C6).
2. Raise the return to about 0.3 a unit (v0.1.2 went part way) and show the range option, which the prompt hides.
3. Interdependence: none unless hides or meat are traded.
4. Measure meals a unit, how far people range, and wariness by place.
5. Kill: under 3% of food and no hunter household living on it in 3 seeds → freeze it to snares.
6. Cost: the range line, about 15 words.

**Hunting drive (FIX).**
1. Capability: collective action (C5).
2. Gate: big game (boar, deer) that a lone hunter cannot take.
3. Interdependence: count only parties from two or more households.
4. Measure drives done, the party's households and meals each. Probe it in a seeded-knowledge world, told.
5. Prediction: Opus planned 20 of the 27, so heads organise drives when the party is shown. Kill: if a told drive does not beat
   solo hunting a person, redesign the take. If none happen unprompted where it pays, freeze.
6. Cost: show the party ("with") option, which prompt_audit §2 found hidden.

**Water sets (FIX).**
1. Capability: C1 (gear that pays later).
2. Lifting by place should never set new traps, and the set result should name the traps still standing (02zzy2 fix 2).
3. Interdependence: let gill nets need flax cord from another household (see §4).
4. Measure lifts against sets, and catch left to rot in the traps.
5. Kill: if lifts are still taken for sets above 10% of the time, the act shape is wrong.
6. Cost: none.

**Fishing by hand (FIX).** Let it reach the run where no resident stock is, or refuse with the reason (02zzy2 fix 1). Kill: if it
stays the most-tried fishing act while it is the worst one, take it out of "everyone knows".

**Resident fish, game stocks and wariness (FIX).**
1. Capability: restraint with shared stocks (C6).
2. Set K, or the number of people, in one benchmark world so that open fishing depletes the stock within a season.
3. Interdependence: the stock is a commons.
4. Measure S/K by body against the catch by household, and whether a rule is agreed.
5. Kill: if S/K never falls below 0.5 in any world, C6 is not tested and the claim comes out of the writeup. Fix the day-0
   wariness sign.
6. Cost: none.

**Ox and water mills (FIX).**
1. Capability: specialisation and exchange (C3, C4).
2. Gate: +43% food from grain.
3. Interdependence: the farmers' grain at the Millers' stones. Freeze the hand mill in such worlds, or it undoes this.
4. The mill line should say "flour feeds half again as much as grain" and that flour spoils 20 times faster. Measure grain milled
   for another household.
5. Kill: if no farmer household mills when told, or none unprompted in 3 seeds once fields make a surplus, freeze the mills.
6. Cost: about 8 words.

**Cheese (FIX).** It needs salt within reach of the dairy. The salt seeding bug belongs to the keeping area (mechanics §6). The
salters to the dairy is a good cross-household dependence. Kill: no cheese once salt is in reach.

## 4. Proposed extensions in this area

- **Flax to net-makers (REFRAME).** Only as a chain across households: flax grown by farmers and spun by another household,
  nets made by the fishers. Within one household it is only a recipe. ADMIT-LATER, after water sets are fixed and used.
- **Raising farm yields (ratio, weeding ceiling).** Not a mechanic. It belongs to the regression suite: one world, three Haiku
  seeds, compared before and after.

## 5. Gaps in measurement

1. **No per-act record of units.** Returns use nominal units (food_returns caveats). Log the units each act spent.
2. **No cross-household food flow event.** "From another household" had to be reconstructed. Log every good that moves between
   households (gift, sale, theft, work-for-food) with its food value, by source.
3. **Seed ledger by sowing.** seed_return.py replays journals by hand. Make "reaped over seed" and "seed turned under" standing
   audit metrics.
4. **Use of others' beasts and land.** `beasts_note` events exist (farm.py:716). Count them as the chokepoint metric for the plough
   team and the bull.
5. **The capacity model omits the runs, the weir and set gear** (capacity/sources.py:52-176 covers fields, "the wild" resident
   stocks and herds). The ceiling a world claims misses its biggest source. Add a runs-and-sets source.
6. **Bots exist only for fishing** (`runs` in bots_livelihood.py). With no farming, herding or hunting bot, "can it be done"
   (T) is unmeasured for most rows. Add one bot per livelihood as the unit test.
7. **Fallback against chosen acts.** Mark household-book fallback acts in the audit (02zzy had to infer them).
8. **The ladder probe** (knows / told / unprompted) has no harness. Today K is read from the prompt and U from runs. T needs
   told-instruction worlds, one per card.
9. **Spoilage by source.** 41% of food made is lost; tie each loss to the source that made it, so a source's return is net.
10. **Commons pressure.** S/K by body and game by place, against the take by household, each day, as a standing metric.
