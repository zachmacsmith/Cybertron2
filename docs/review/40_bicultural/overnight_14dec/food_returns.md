# Where food came from, what it cost, and what it returned (overnight 14 Dec)

Research for the overnight calibration of 14 Dec (W-226). It covers every main run in `/home/user/mono1/`, 36 in all: Narrowdale
1, 2, 3, 7, 8, 9 and 10 (10 was still running and was read up to its day 91); Marchwater 1 and 2; the Fallowmere monocultures
(m1b_*); the Scattering monocultures (m5_*); and the four heads arms. No run was started or resumed, and no model was called.
Everything here comes from the engine's own ledger in each `run.db`, the checkpoints and `days.jsonl`. The script is
`food_returns.py`, the numbers are in `food_returns.json`, and the tables at the foot of this file are written by the script.

A **meal** is the food value of a good (ITEMS `food`, meals a kg, D2-258); a person eats about 1.0 to 1.3 meals a night. A
**unit** is a technique's TECHNIQUES `units` (the engine keeps no per-act record of units). A person has about 4.1 units a night.
**Made** means brought into being by a source. Smoking, drying, milling and baking turn one food into another and are not counted
as made.

## Findings

**The whole picture**

1. Across 36 runs and 23,007 person-nights, people made 32,495 meals (1.41 a person-night) and ate 25,106 (1.09). They lost 13,232
   meals, 41% of what they made.
2. The stores they began with fell from 12,916 meals to 3,854 (−70%). Herds fell from 366 head to 178, and hens from 834 to 136.
   A good part of what was eaten came from running down stocks, not from income.
3. Food work took 54% of all units (42% to 70% by run). Hungry nights were 0.125 a person-night.
4. **Shares of food made:** fields 19%, slaughter 18%, line fishing 14%, the weir 14%, gathering 10%, water sets 7%, milk 6%,
   eggs 5%, snares 2%, hand-fishing 2%, active hunting 1%.
5. **Diet (share of meals eaten):** fish 29%, grain and beans 25%, meat 17%, wild plants 12%, milk and cheese 11%, eggs 6%.
   Food binds, but in most worlds no single source dominates. The exceptions are the weir in Fallowmere and slaughter in the
   Scattering (point 13).

**Return per unit of work**

The rules' nominal return is set against what people got, pooled over all runs.

6. **Fields:** 0.89 meals a unit gross and **0.36 net of seed**. The nominal for a hoed, weeded plot is 1.6 net. Reaped over seed
   (food value) ranged from 0 to 3.67 by run. The best runs were Narrowdale 10 (3.67, Opus and Fable heads) and Narrowdale 8
   (3.18). The cleaner measure, by sowing, is in `../seed_return_findings.md`: base 4.26× seed at sowing, 68% of seed sown into
   sowings later turned under, and 1.74× reaped where a sowing was left untended.
7. **Line fishing:** 0.75 a unit (0.36 to 1.34 by run). That is above its nominal of 0.46 to 0.69, helped by skill and the autumn
   run of fish. A third of a household's labour on lines feeds it.
8. **Water sets** (wicker traps, nets, set lines): 1.10 a unit, counting one tending act a set a day. Nominal is about 1.5. They
   are the best return any household can get without a weir.
9. **The weir:** 17 meals for each act of taking from it. A weir needs no other work. Only two weirs stood, and both were there
   from the start (Colle's at The Ford in Fallowmere, the Fishers' at Upper Reach in Narrowdale). No one built a weir in any run.
   They gave 14% of all food. Colle's household made 2.79 meals a person-night, 1.65 of it from the weir. **It is too strong.**
10. **Snares:** 0.50 a unit, on nominal.
11. **Milk:** 1.68 meals a milking act, against a nominal of up to 4.6 (six cows in milk at 3 kg). Herds are small, so an act
    usually milks fewer cows. A cow in milk gave a median 0.78 meals a day; nominal is 0.77.
12. **Gathering wild food:** 0.16 a unit (0.10 to 0.26 by run), against a nominal of about 0.3 to 0.7. It took the most acts of
    any source (20,633) and gave 10% of food. Watercress (14,019 kg at 0.041 meals a kg) and greens (12,945 kg at 0.098) make
    up most of what was picked: plenty of weight, little food.
13. **Slaughter:** 26 meals a unit (a cow is 90 meals for 2 units). This is capital being eaten, not a return. It was 30% of the
    Scattering's food and up to 60% in one run (Scattering, Sonnet 4.5).
14. **Hand-fishing:** 0.21 a unit (nominal 0.28).
15. **Active hunting** is the weakest source, at 0.08 a unit (hunt the wild 1,017 acts for 193 meals; stalk 414 acts for 84).
    The nominal is uncertain (about 0.15 to 0.5 a unit; see the caveats). Drives and nets were never used, den work only 24
    times. Hunting is 1% of food.
16. **Eggs** take no work: 0.071 meals a hen-day (median; nominal 0.084 averaged over the seasons), 5% of food. But foxes and
    stoats took most of the hens (834 down to 136).

**Return on capital**

17. **Seed** returned 1.36× in food value pooled (seed_return), and 0 to 3.67 by run here. The rules allow 4.26× at sowing for a
    novice on half-broken ground, and about 6.75× to 9.3× with full breaking, weeding, manure and a master. People get a third
    to a half of the base, because of turned-under sowings and losses on sowings left untended (night draws, rot, frost, blight).
18. **Model matters most for fields.** Haiku 5.5 reaped 0.68× seed, which is net negative. Opus monocultures reaped 1.5× and
    1.9×; Opus heads 2.4× to 3.2×; Opus and Fable heads 2.7× and 3.7× in Narrowdale.
19. **A field household** (Narrowdale's Farmers) made 0.85 meals a person-night from fields, out of 1.39 in all. Fallowmere's
    Ashby made 0.49 and the Scattering's Meade 0.47. None of them makes a real surplus.
20. **Herds** are a wasting asset. Births (0.7 a cow a year) do not keep pace with slaughter and murrain. Murrain killed beasts
    worth 4,867 meals, and only 534 of that meat was taken up; 56% of those deaths came in winter.

**Sustainable or drawing down**

21. Fish are not depleted. At the end of every run, fish stocks stood at 0.75 to 1.61 of capacity, and the shallows at 0.84 to
    1.0. Fishing and the weir are sustainable at these numbers of people.
22. Stores (−70%), herds (−51%) and hens (−84%) are all drawn down. Wild plants hold up, but in winter gathering falls to 10% of
    its yearly take.
23. **Losses are 41% of food made.** Of the 11,304 meals spoilt, fresh fish was 20%, hot-smoked fish 17%, hot-smoked meat 17%
    and fresh meat 17%. Hot-smoked food keeps only 7 days (KEEP_DAYS). A further 3,943 meals were carcass meat left to go off,
    and 712 were eaten in store by wild kinds.
24. **Salt is almost unused**: salt fish 13 meals, salt meat 38. Without it, autumn's fish (52% of line fishing and 50% of the
    weir fall in autumn) cannot be carried into winter.

**Can each kind of household feed itself?**

25. A person needs about 1.1 meals a night and has about 4.1 units. A household that spends half its labour on food therefore
    needs about **0.54 meals a unit**; one that spends all its labour on food needs 0.27. On the measured returns:
    - Gatherers (0.16 a unit) and hunters (0.08) cannot feed themselves even on all their labour.
    - Line fishers (0.75) need about 36% of their labour.
    - Water sets (1.1) need about 25%.
    - Fields at 0.36 net need about 75%. Narrowdale's 0.61 needs 45%, and the best farmers' 0.82 to 1.14 needs 25% to 33%.
    - A weir feeds a village in season.

    Per household, Narrowdale's Fisher made 1.73 a person-night, Hayward 1.57 (milk 0.42, slaughter 0.58), Farmer 1.39, Miller
    1.10 (lines), Forester 0.68 and Smith 0.51. The Smith's household ate 1.00, but only 0.00 to 0.07 a person-night came to any
    household from another's store or hands. Households without a food craft live off their starting store. There is almost no
    exchange of food between households.

## What to change (calibration levers)

Estimates are first-order: they assume people act as they did. Per unit means meals a unit of work.

| Lever | Where | Now | Suggested direction | Estimated effect |
|---|---|---|---|---|
| Field base ratio (`ratio`) | `cybertron2/engine/data.py:977` | 3.0 (+ `break_gain` 1.5 on broken ground) | 4.5 | Base at sowing from 4.26× to about 5.8× seed (×1.35). Measured net per unit from 0.36 to about 0.65. A field household reaches a surplus. |
| Weeding ceiling (`weed_max`, `weed_tau`) | `engine/data.py:977`; formula `engine/farm.py:31` | 0.5, 8.0 units a plot | 1.0, 6.0 | Raises the ceiling for good tending only (fully tended plot ×1.5 → ×2.0). Widens the gap between a careful farmer and a careless one. |
| Losses on a sowing left untended (`rot`, `lie_loss`, `frost_loss`, `fail`, `green`) | `engine/data.py:977-980` | 0.25, 0.08, 0.3, [0.05, 0.15], [0.3, 0.7] | lower `rot` and `frost_loss` | Untended sowings lose about 45% now (seed_return). Halving rot and frost takes about 0.24 of seed back (1.74 → about 2.0 reaped). |
| Turning under | behaviour (`farm.py:66-69`; `turned_under` 0.02) | 68% of seed went into sowings later turned under | the "harrowing" fix in seed_return_findings | Pooled reaped over seed from 1.36 to about 2.35 (seed_return). The biggest single field gain. |
| Master farmer (`master_yield`) | `engine/data.py:973` | 0.2 | 0.3 to 0.5 | Ceiling from ×1.2 to ×1.3–1.5, for the trade farmer only: a comparative advantage. |
| Weir catch (`share`, `hold`) | `engine/data.py:462` (WATER_WORKS) | 0.30 of the passing run, up to 100 kg a night; cost 12 units, 20 timber, 10 withies | `hold` 40, or `share` 0.15 | 17 meals for each act of taking now. Halving either roughly halves the autumn take (Colle 1.65 → about 0.8 meals a person-night). Still the best food asset. |
| Wild food (`base` of gather wild food, forage) | `engine/data.py:597`, `:507` | 1.2 | 2.0, or more food a kg in watercress and greens | 0.16 → about 0.27 a unit: enough for a gathering household to live on all its labour, not on half. |
| Food in watercress and greens | `engine/data.py:71` (greens 0.098), watercress row | 0.098 and 0.041 meals a kg | leave alone (true to life) | Raise the plants' kg or the gatherer's skill instead. |
| Hunting take (`TAKE_BASE`) | `cybertron2/wild/methods.py:124` | hunt the wild 0.25, stalk 0.06, drive 0.1, net 0.25, den 0.2 | hunt the wild 0.5, stalk 0.2 | 0.08 → about 0.15 a unit. Hunting would still need the meeting rate (below). |
| Hunting meetings (`HUNT` meet, take_k) | `cybertron2/wild/kinds.py:462` | meet 0.21, take_k 0.25, set_meet 0.03 | meet 0.4 | With TAKE_BASE doubled, about 0.3 a unit: a hunter matches hand-fishing and can live off the hunt in a good season. UNSURE: the meeting draw, flight and gear factors make this estimate rough. |
| Hunting sweep (`SWEEP`) | `wild/methods.py:116` | stalk 0.4, hunt the wild 1.0, drive 2.0 | — | Drives and nets were never used, so tune them only once someone uses them. |
| Units a hunt costs | TECHNIQUES hunt the wild 2, stalk 3 | — | hunt the wild 1 | Doubles per unit without changing the take. |
| Game given (`TAKEN`) | `wild/kinds.py:640-664` | red deer 33 kg meat, roe 8.1, boar 29, hare 1.25 | — | Already true to life. |
| Snares (`SETS` snare) | `wild/methods.py:107` | life 4, line 5, meet 0.08 | — | 0.50 a unit, on nominal. |
| Water sets (`SETS`, trap in water) | `wild/methods.py:107` | holds 20, meet 0.3 | — | 1.1 a unit. Strong but fair; it is what a fisher household should rely on. |
| Angling (`angle` base, rod, line) | `engine/data.py:720-721` | base 1.0, spread 0.5; rod 1.5, line 1.0 | — | 0.75 a unit. Fine. |
| Fish by hand | `engine/data.py:715` | base 0.6, spread 0.5 | — | 0.21 a unit; a no-gear fallback. |
| Fish regrowth, autumn run | `engine/night.py:706`; `specs/make_mono_worlds.py:473` | r 0.3, 0.01(K−S) fast; run_K = 4K, run_r 0.35 | — | Stocks are not depleted (S/K 0.75 to 1.61 at the end). There is room for more fishers. |
| Milk (`yield` cows, each) | `engine/data.py:652` | 6 cows, 3.0 kg each | — | 0.78 meals a cow-day, on nominal. |
| Herd growth (`cattle` births, survive, in_milk_share) | `engine/data.py:983` | births 0.7, survive 0.85, in_milk_share 0.6 | births 0.9 | Herds fell 51%. More births alone cannot outrun slaughter and murrain. |
| Murrain (`mortality`, `arrive`, `beta`) | `wild/kinds.py:775-777` | arrive 0.06, beta 1.6, mortality 0.45 | mortality 0.25, or arrive 0.03 | Murrain killed beasts worth 4,867 meals (0.8× all slaughter of live beasts). Halving it keeps about 25 more head across the runs. |
| Slaughter (`gives`) | `engine/data.py:666` | cow 150 kg meat, ox 210, young 48 | — | True to life. The fix is herd growth, not yield. |
| Hens and their raiders | `engine/wild.py:2252` (lay 5, 4, 2, 0.5 eggs a hen-day by season; `EGG_KG` 0.045 at `:25`); fox and stoat rows in `wild/kinds.py` | hens 834 → 136 | weaker fox and stoat take, or `shut` that works | Eggs are 5% of food for no work, while the hens last. |
| Hot-smoked food keeping (`KEEP_DAYS`) | `engine/data.py:138-143` | hot-smoked fish and meat 7 days; fish 1.5; meat 3 | hot-smoked 14 to 21 | Hot-smoked food is 34% of the 11,304 meals spoilt (about 3,800). Tripling the keep saves perhaps half: about 1,900 meals, or 6% of food made. |
| Salt | salt fish and salt meat at `engine/data.py:739` and the next row; salt sources in the worlds | used for 51 meals | salt at more places, or a cheaper salting step | Lets autumn's fish reach winter. UNSURE why it is unused: salt is scarce in most worlds, or people did not think of it. |
| Food values (`ITEMS` food) | `engine/data.py:23` grain 0.7, `:26` beans 0.6, `:50` fish 0.46, `:62` meat 0.6, `:63` milk 0.256, `:67` egg 0.6 | — | — | Set from FDC kcal (D2-258). Do not tune; tune the yields. |
| Skill (`SKILL`) | `engine/data.py:865` | trade [0.5, 2.0], basic [1.0, 1.5], tau 50 | — | The spread a skilled worker gets. A comparative-advantage lever. |
| Plant regrowth (`refuge`, `regrow_winter`, `game_threshold`) | `engine/data.py:958-960` | 0.1, 0.25, 0.15 | — | Wild stocks were not the limit. |

**For worlds where every household has some food source:**

- Give the farmers a ratio that makes a surplus (ratio 4.5; the harrowing fix).
- Give every other household one small own source at about 0.5 to 1.0 a unit:
  - a fisher: water sets and a line;
  - a herder: milk from a herd that grows;
  - a forester: snares, plus hunting raised to about 0.3;
  - a smith or miller: a garden plot and hens.
- That covers a third to a half of a household's food. The rest comes from its craft, through exchange. Exchange of food between
  households is near zero now (0.00 to 0.07 a person-night), so that half of the design needs a reason to trade as well.
- Cut the weir so that one household cannot feed a village from it.

## Caveats

- **Units are nominal.** Each act counts its technique's units. A unit of work is not recorded, so long acts and short acts weigh
  the same.
- **Fields are measured over a window.** Sowings still standing at the end count as seed spent with nothing reaped (Narrowdale 9
  had 154 kg standing). For the clean measure, read `../seed_return.json` and `seed_return_findings.md`.
- **Food values are today's ITEMS values,** applied to old runs too. Older runs used other values in play, but this keeps the
  sources comparable.
- **Marchwater is 8 to 9 days.** Nothing ripened, and its people lived off stores. It is left out of Table 0 and the per-unit
  chart.
- **Narrowdale 10 was still running** and was read to day 91.
- **The hunting nominal is rough.** It depends on meetings (about 1 a trip), a take of 1 − e^(−0.25·gear·skill·(1 − flee)), and
  the game's flight.
- **Set and weir catch has no actor.** It is credited to households by their tending acts, and "taken" is what was lifted out.
- **"Beasts died" is not counted as made.** The carcass meat of herd beasts that died is listed apart.

## Charts

- `food_returns_by_run.png`: food made by source, run by run. Beasts that died are hatched and not counted.
- `food_returns_per_unit.png`: meals a unit by source and world group, against the rules' nominal (dashed). The scale is symlog.

<!-- the tables below are written by food_returns.py; edit above this line -->

## Table 0. By source, all runs pooled (Narrowdale, Fallowmere, the Scattering, the heads arms; Marchwater's 8 days left out)

Fields' nominal is net of seed (a hoed, weeded plot); milk's is a full act (6 cows in milk); slaughter's a cow. Eggs take no act. The weir's acts are the takings from it.

| Source | Meals made | Share of food made | Acts | Units of work | Meals an act | Meals a unit | Rules' nominal a unit | Capital it needs |
|---|---|---|---|---|---|---|---|---|
| fields | 6007 | 19% | 6626 | 6745 | 0.91 | 0.89 (net of seed: 0.36) | 1.6 | seed, field plots, oxen and plough (to break ground) |
| gathering | 3282 | 10% | 20653 | 20653 | 0.16 | 0.16 | 0.45 | none |
| fishing: line | 4628 | 14% | 6134 | 6134 | 0.75 | 0.75 | 0.46 | a hand line or rod |
| fishing: by hand | 718 | 2% | 3380 | 3380 | 0.21 | 0.21 | 0.28 | none |
| fishing: weir | 4604 | 14% | 271 | 271 | 16.99 | 16.99 | - | a weir (built: 12 units, 20 timber, 10 withies) |
| fishing: water sets | 2405 | 7% | 2187 | 2187 | 1.10 | 1.10 | 1.5 | wicker traps, gill nets, set lines |
| hunting: active | 277 | 1% | 1450 | 3336 | 0.19 | 0.08 | 0.5 | a weapon (x2 to x6) |
| hunting: snares | 777 | 2% | 1557 | 1557 | 0.50 | 0.50 | 0.5 | snares |
| milk | 1964 | 6% | 1171 | 1171 | 1.68 | 1.68 | 4.6 | cows in milk |
| slaughter | 5908 | 18% | 114 | 228 | 51.82 | 25.91 | 45.0 | the herd itself (drawn down) |
| eggs | 1610 | 5% | 0 | 0 | 0.00 | 0.00 | - | hens |

## Table 1. Food made by source, every run (meals; share of all food made in brackets)

Food made = the food value of every good the source brought into being (the engine's `create` ledger), days 0 to the run's last day. Not counted as made: herd beasts that died (`died`: their meat lay as a carcass; `taken`: what of it anyone took up). Lost = spoilt in store, gone off in hand or in a set, eaten in store or robbed by wild kinds. Eaten and stores in meals; a person eats about 1.0 to 1.3 a night.

| Run | Days | Person-nights | fields | gather | line | hand-fish | weir | water sets | hunt | snares | milk | slaughter | eggs | made a person-night | eaten a person-night | lost | store at start (a head) | store at end | died / taken |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Narrowdale** | | | | | | | | | | | | | | | | | | | |
| Narrowdale 1 (Ash haiku55, Reed opus55) | 46 | 988 | 29 (2%) | 150 (13%) | 219 (19%) | 17 (1%) | 130 (11%) | 267 (23%) | 26 (2%) | 59 (5%) | 117 (10%) | 58 (5%) | 100 (8%) | 1.19 | 1.09 | 494 | 483 (22) | 16 | 76 / 0 |
| Narrowdale 2 (Ash opus55, Reed haiku55) | 46 | 1015 | 164 (13%) | 146 (12%) | 199 (16%) | 44 (4%) | 73 (6%) | 163 (13%) | 21 (2%) | 14 (1%) | 76 (6%) | 241 (19%) | 99 (8%) | 1.22 | 1.07 | 443 | 483 (22) | 108 | 38 / 0 |
| Narrowdale 3 (Ash haiku55, Reed haiku55) | 46 | 708 | 74 (11%) | 98 (14%) | 50 (7%) | 44 (6%) | 61 (9%) | 152 (22%) | 1 (0%) | 40 (6%) | 74 (11%) |  | 98 (14%) | 0.98 | 1.08 | 336 | 483 (22) | 101 | 110 / 0 |
| Narrowdale 7 (Ash heads opus55, Reed haiku55) | 61 | 1092 | 143 (10%) | 215 (15%) | 231 (16%) | 34 (2%) | 28 (2%) | 254 (18%) | 6 (0%) | 30 (2%) | 126 (9%) | 263 (19%) | 79 (6%) | 1.29 | 1.09 | 600 | 483 (22) | 107 | 138 / 3 |
| Narrowdale 8 (Ash haiku55, Reed heads opus55) | 61 | 1038 | 250 (19%) | 154 (12%) | 174 (13%) | 29 (2%) | 156 (12%) | 176 (13%) | 25 (2%) | 47 (4%) | 86 (6%) | 155 (12%) | 72 (6%) | 1.28 | 1.07 | 564 | 483 (22) | 62 | 61 / 36 |
| Narrowdale 9 (Ash heads fable52, Reed heads opus55) | 101 | 1526 | 311 (15%) | 219 (11%) | 444 (22%) | 37 (2%) | 139 (7%) | 234 (11%) | 5 (0%) | 114 (6%) | 196 (10%) | 259 (13%) | 90 (4%) | 1.34 | 1.09 | 812 | 483 (22) | 13 | 147 / 78 |
| Narrowdale 10 (Ash heads opus55, Reed heads fable52) | 94 | 1985 | 867 (27%) | 276 (9%) | 546 (17%) | 69 (2%) | 358 (11%) | 330 (10%) | 9 (0%) | 66 (2%) | 142 (4%) | 443 (14%) | 95 (3%) | 1.61 | 1.13 | 1201 | 483 (22) | 98 | 212 / 27 |
| **Marchwater** | | | | | | | | | | | | | | | | | | | |
| Marchwater 1 (Ash sonnet55, Reed haiku55) | 9 | 295 |  | 31 (18%) | 27 (15%) | 7 (4%) |  | 39 (22%) |  | 2 (1%) | 20 (12%) |  | 48 (28%) | 0.60 | 1.02 | 107 | 693 (22) | 432 | 0 / 0 |
| Marchwater 2 (Ash haiku55, Reed sonnet55) | 8 | 262 | 2 (1%) | 15 (10%) | 33 (21%) | 6 (4%) |  | 26 (17%) |  | 10 (6%) | 18 (12%) |  | 46 (30%) | 0.59 | 1.05 | 77 | 693 (22) | 369 | 0 / 0 |
| **Fallowmere, monocultures** | | | | | | | | | | | | | | | | | | | |
| Fallowmere haiku55 s2311 | 60 | 339 | 148 (21%) | 43 (6%) | 18 (2%) | 1 (0%) | 407 (57%) | 28 (4%) |  | 3 (0%) | 32 (4%) |  | 30 (4%) | 2.09 | 1.02 | 368 | 242 (20) | 88 | 552 / 0 |
| Fallowmere haiku55 s2312 | 60 | 372 | 44 (6%) | 77 (11%) | 12 (2%) | 19 (3%) | 456 (63%) | 26 (4%) |  | 14 (2%) | 27 (4%) |  | 50 (7%) | 1.95 | 1.06 | 386 | 242 (20) | 103 | 116 / 0 |
| Fallowmere haiku55 s2313 | 60 | 429 | 44 (5%) | 90 (10%) | 74 (8%) | 9 (1%) | 383 (41%) | 28 (3%) | 5 (1%) | 8 (1%) | 11 (1%) | 252 (27%) | 29 (3%) | 2.18 | 1.10 | 514 | 242 (20) | 78 | 0 / 0 |
| Fallowmere haiku55 s2314 | 60 | 245 | 8 (3%) | 27 (10%) | 58 (22%) | 6 (2%) | 64 (24%) | 28 (10%) | 1 (0%) | 11 (4%) | 27 (10%) |  | 36 (14%) | 1.09 | 1.03 | 142 | 242 (20) | 72 | 428 / 0 |
| Fallowmere haiku55 s2315 | 50 | 282 | 42 (8%) | 58 (11%) |  | 3 (1%) | 263 (52%) | 38 (8%) | 1 (0%) | 21 (4%) | 50 (10%) |  | 31 (6%) | 1.80 | 0.98 | 323 | 242 (20) | 115 | 14 / 6 |
| Fallowmere haiku55 s2316 | 41 | 200 |  | 34 (26%) |  | 3 (2%) | 5 (4%) | 27 (21%) |  | 3 (2%) | 18 (14%) |  | 38 (29%) | 0.64 | 0.87 | 64 | 242 (20) | 73 | 53 / 0 |
| Fallowmere opus55 s2311 | 60 | 752 | 343 (21%) | 55 (3%) | 393 (24%) | 8 (0%) | 581 (36%) | 82 (5%) | 1 (0%) | 51 (3%) | 44 (3%) | 29 (2%) | 51 (3%) | 2.18 | 1.17 | 423 | 242 (20) | 262 | 578 / 0 |
| Fallowmere sonnet55 s2311 | 60 | 474 | 73 (11%) | 78 (12%) |  | 32 (5%) | 232 (36%) | 32 (5%) |  |  | 82 (13%) | 86 (13%) | 28 (4%) | 1.36 | 1.04 | 245 | 242 (20) | 31 | 41 / 7 |
| Fallowmere sonnet55 s2312 | 60 | 684 | 332 (23%) | 65 (4%) | 288 (20%) | 24 (2%) | 385 (27%) | 30 (2%) | 1 (0%) |  | 84 (6%) | 173 (12%) | 60 (4%) | 2.11 | 1.10 | 505 | 242 (20) | 186 | 0 / 0 |
| Fallowmere sonnet55 s2313 | 60 | 661 | 578 (43%) | 87 (6%) | 358 (27%) | 4 (0%) | 42 (3%) | 31 (2%) | 10 (1%) |  | 86 (6%) | 115 (9%) | 34 (2%) | 2.04 | 1.12 | 286 | 242 (20) | 321 | 7 / 0 |
| **the Scattering, monocultures** | | | | | | | | | | | | | | | | | | | |
| Scattering haiku45 s2311 | 37 | 314 |  | 44 (40%) | 9 (8%) | 9 (8%) |  | 4 (3%) | 1 (1%) | 5 (5%) | 9 (8%) |  | 30 (27%) | 0.35 | 1.01 | 73 | 349 (22) | 13 | 187 / 0 |
| Scattering haiku55 s2311 | 42 | 423 | 26 (8%) | 69 (22%) | 12 (4%) | 14 (4%) |  | 30 (10%) |  | 14 (4%) | 30 (10%) | 90 (28%) | 31 (10%) | 0.75 | 1.05 | 215 | 349 (22) | 37 | 227 / 67 |
| Scattering haiku55 s2312 | 41 | 492 | 30 (6%) | 79 (16%) | 11 (2%) | 26 (5%) |  | 22 (4%) |  | 32 (6%) | 47 (10%) | 209 (43%) | 30 (6%) | 0.99 | 1.06 | 244 | 349 (22) | 12 | 93 / 17 |
| Scattering haiku55 s2313 | 50 | 473 | 40 (8%) | 82 (16%) | 29 (6%) | 19 (4%) |  | 38 (8%) |  | 22 (4%) | 34 (7%) | 209 (42%) | 25 (5%) | 1.05 | 1.08 | 264 | 349 (22) | 36 | 72 / 9 |
| Scattering haiku55 s2314 | 50 | 490 | 1 (0%) | 78 (14%) | 65 (11%) | 16 (3%) |  | 35 (6%) | 3 (0%) | 29 (5%) | 54 (9%) | 245 (43%) | 47 (8%) | 1.17 | 1.06 | 358 | 349 (22) | 38 | 177 / 12 |
| Scattering haiku55 s2315 | 50 | 522 | 53 (10%) | 88 (16%) | 87 (16%) | 17 (3%) |  | 38 (7%) |  | 30 (6%) | 47 (9%) | 148 (27%) | 36 (7%) | 1.04 | 1.10 | 282 | 349 (22) | 68 | 114 / 66 |
| Scattering haiku55 s2316 | 47 | 444 | 28 (8%) | 58 (17%) | 57 (17%) | 9 (3%) |  | 22 (7%) |  | 38 (12%) | 41 (12%) | 58 (17%) | 21 (6%) | 0.75 | 1.07 | 144 | 349 (22) | 28 | 166 / 28 |
| Scattering opus55 s2311 | 50 | 695 | 320 (26%) | 89 (7%) | 336 (27%) | 8 (1%) |  | 46 (4%) |  | 66 (5%) | 62 (5%) | 295 (24%) | 32 (3%) | 1.80 | 1.14 | 452 | 349 (22) | 210 | 113 / 32 |
| Scattering sonnet45 s2311 | 50 | 488 | 202 (21%) | 75 (8%) | 4 (0%) | 15 (2%) |  | 25 (3%) |  | 4 (0%) | 28 (3%) | 572 (60%) | 32 (3%) | 1.96 | 1.04 | 621 | 349 (22) | 37 | 76 / 0 |
| Scattering sonnet5 s2311 | 50 | 565 | 44 (8%) | 106 (20%) | 117 (22%) | 50 (10%) |  | 25 (5%) |  | 5 (1%) | 40 (8%) | 115 (22%) | 32 (6%) | 0.94 | 1.09 | 246 | 349 (22) | 9 | 203 / 33 |
| Scattering sonnet55 s2311 | 43 | 614 | 84 (16%) | 81 (15%) | 181 (34%) | 38 (7%) |  | 32 (6%) | 1 (0%) | 8 (2%) | 37 (7%) | 29 (6%) | 36 (7%) | 0.86 | 1.04 | 159 | 349 (22) | 2 | 135 / 13 |
| Scattering sonnet55 s2312 | 42 | 587 | 10 (2%) | 104 (20%) | 160 (31%) | 32 (6%) |  | 26 (5%) |  | 6 (1%) | 49 (10%) | 86 (17%) | 38 (8%) | 0.87 | 1.09 | 176 | 349 (22) | 4 | 255 / 33 |
| Scattering sonnet55 s2313 | 50 | 673 | 58 (10%) | 156 (26%) | 85 (14%) | 22 (4%) |  | 30 (5%) | 72 (12%) | 5 (1%) | 39 (6%) | 86 (14%) | 44 (7%) | 0.89 | 1.09 | 189 | 349 (22) | 3 | 138 / 54 |
| **heads arms** | | | | | | | | | | | | | | | | | | | |
| Fallowmere heads: Opus heads, Haiku rest | 60 | 750 | 628 (38%) | 58 (4%) | 19 (1%) | 7 (0%) | 528 (32%) | 32 (2%) | 40 (2%) |  | 12 (1%) | 270 (16%) | 40 (2%) | 2.18 | 1.13 | 517 | 242 (20) | 258 | 173 / 0 |
| Fallowmere heads: Fable heads, Haiku rest | 60 | 738 | 366 (20%) | 65 (4%) | 85 (5%) | 6 (0%) | 313 (17%) |  | 28 (2%) | 22 (1%) | 52 (3%) | 853 (47%) | 40 (2%) | 2.48 | 1.14 | 708 | 242 (20) | 228 | 0 / 0 |
| the Scattering heads: Opus heads, Haiku rest | 50 | 759 | 607 (56%) | 79 (7%) | 145 (13%) | 22 (2%) |  | 32 (3%) | 10 (1%) | 4 (0%) | 56 (5%) | 86 (8%) | 41 (4%) | 1.43 | 1.10 | 258 | 349 (22) | 126 | 121 / 31 |
| the Scattering heads: Fable heads, Haiku rest | 50 | 665 | 59 (6%) | 100 (10%) | 162 (17%) | 24 (2%) |  | 37 (4%) | 11 (1%) | 5 (0%) | 49 (5%) | 482 (50%) | 32 (3%) | 1.45 | 1.06 | 450 | 349 (22) | 76 | 83 / 0 |

## Table 2. Work by source and its return, pooled by world (acts, units of work, meals an act and a unit)

Units: TECHNIQUES units an act (hunt the wild 2, stalk 3, a drive 4, slaughter 2, guard the field 2, most others 1); a working day is about 6 units. Fields: every field act (sow, hoe, plough, weed, reap, manure, pest work, guarding, clearing); the meals are gross, net of seed in Table 3. Sets: setting acts plus one tending act a set a day.

| Group | fields: acts / meals an act / a unit | gather: acts / meals an act / a unit | line: acts / meals an act / a unit | hand-fish: acts / meals an act / a unit | weir: acts / meals an act / a unit | water sets: acts / meals an act / a unit | hunt: acts / meals an act / a unit | snares: acts / meals an act / a unit | milk: acts / meals an act / a unit | slaughter: acts / meals an act / a unit |
|---|---|---|---|---|---|---|---|---|---|---|
| Narrowdale | 1833 / 1.00 / 0.98 | 7909 / 0.16 / 0.16 | 2331 / 0.80 / 0.80 | 1164 / 0.23 / 0.23 | 61 / 15.47 / 15.47 | 1353 / 1.17 / 1.17 | 547 / 0.17 / 0.08 | 698 / 0.53 / 0.53 | 379 / 2.16 / 2.16 | 34 / 41.72 / 20.86 |
| Marchwater | 204 / 0.01 / 0.01 | 211 / 0.22 / 0.22 | 127 / 0.47 / 0.47 | 75 / 0.16 / 0.16 | 0 | 74 / 0.89 / 0.89 | 6 / 0.00 / 0.00 | 19 / 0.63 / 0.63 | 18 / 2.16 / 2.16 | 0 |
| Fallowmere, monocultures | 1871 / 0.86 / 0.85 | 4289 / 0.14 / 0.14 | 1527 / 0.79 / 0.79 | 415 / 0.26 / 0.26 | 168 / 16.78 / 16.78 | 165 / 2.13 / 2.13 | 183 / 0.10 / 0.04 | 199 / 0.56 / 0.56 | 317 / 1.45 / 1.45 | 16 / 40.95 / 20.48 |
| the Scattering, monocultures | 1101 / 0.81 / 0.80 | 6351 / 0.17 / 0.17 | 1653 / 0.70 / 0.70 | 1447 / 0.19 / 0.19 | 0 | 506 / 0.74 / 0.74 | 428 / 0.18 / 0.08 | 565 / 0.47 / 0.47 | 358 / 1.44 / 1.44 | 40 / 53.55 / 26.77 |
| heads arms | 1821 / 0.91 / 0.90 | 2104 / 0.14 / 0.14 | 623 / 0.66 / 0.66 | 354 / 0.17 / 0.17 | 42 / 20.03 / 20.03 | 163 / 0.63 / 0.63 | 292 / 0.30 / 0.13 | 95 / 0.33 / 0.33 | 117 / 1.44 / 1.44 | 24 / 70.50 / 35.25 |
| all runs | 6830 / 0.88 / 0.86 | 20864 / 0.16 / 0.16 | 6261 / 0.75 / 0.75 | 3455 / 0.21 / 0.21 | 271 / 16.99 / 16.99 | 2261 / 1.09 / 1.09 | 1456 / 0.19 / 0.08 | 1576 / 0.50 / 0.50 | 1189 / 1.68 / 1.68 | 114 / 51.82 / 25.91 |

## Table 3. Fields: seed, reaped, and the return on seed and on work, by run

Reaped = grain, rye and beans reaped (green at their green value), all sowings, including crops standing at the start. Seed = grain, rye and beans used in sowing. Standing at start/end: the food a standing crop would give if reaped (its `left`, in kg of grain). Net = reaped minus seed, in meals. A unit of work is a field act's unit.

| Run | Field plots | Seed sown (kg) | Reaped (meals) | Reaped / seed (food value) | Standing at start (kg) | Standing at end (kg) | Field units | Net meals a unit | Field units a share of all work |
|---|---|---|---|---|---|---|---|---|---|
| Narrowdale 1 (Ash haiku55, Reed opus55) | 12 | 116 | 29 | 0.36 | 0 | 18 | 139 | -0.37 | 3.2% |
| Narrowdale 2 (Ash opus55, Reed haiku55) | 12 | 141 | 164 | 1.66 | 0 | 0 | 206 | 0.32 | 4.8% |
| Narrowdale 3 (Ash haiku55, Reed haiku55) | 12 | 41 | 74 | 2.57 | 0 | 0 | 136 | 0.33 | 4.2% |
| Narrowdale 7 (Ash heads opus55, Reed haiku55) | 12 | 84 | 143 | 2.42 | 0 | 0 | 119 | 0.70 | 2.4% |
| Narrowdale 8 (Ash haiku55, Reed heads opus55) | 12 | 112 | 250 | 3.18 | 0 | 0 | 192 | 0.89 | 4.3% |
| Narrowdale 9 (Ash heads fable52, Reed heads opus55) | 12 | 168 | 311 | 2.67 | 0 | 154 | 325 | 0.60 | 5.2% |
| Narrowdale 10 (Ash heads opus55, Reed heads fable52) | 12 | 340 | 867 | 3.67 | 0 | 0 | 766 | 0.82 | 9.0% |
| Marchwater 1 (Ash sonnet55, Reed haiku55) | 18 | 94 | 0 | 0.00 | 0 | 140 | 98 | -0.67 | 9.1% |
| Marchwater 2 (Ash haiku55, Reed sonnet55) | 18 | 211 | 2 | 0.01 | 0 | 265 | 108 | -1.35 | 11.7% |
| Fallowmere haiku55 s2311 | 10 | 167 | 148 | 1.26 | 0 | 0 | 208 | 0.15 | 14.7% |
| Fallowmere haiku55 s2312 | 10 | 84 | 44 | 0.75 | 0 | 0 | 87 | -0.17 | 5.2% |
| Fallowmere haiku55 s2313 | 10 | 144 | 44 | 0.44 | 0 | 0 | 141 | -0.39 | 7.2% |
| Fallowmere haiku55 s2314 | 10 | 61 | 8 | 0.18 | 0 | 0 | 106 | -0.33 | 10.5% |
| Fallowmere haiku55 s2315 | 10 | 59 | 42 | 1.01 | 0 | 0 | 85 | 0.01 | 7.5% |
| Fallowmere haiku55 s2316 | 10 | 88 | 0 | 0.00 | 0 | 0 | 141 | -0.43 | 20.9% |
| Fallowmere opus55 s2311 | 10 | 329 | 343 | 1.50 | 0 | 10 | 447 | 0.26 | 13.2% |
| Fallowmere sonnet55 s2311 | 10 | 161 | 73 | 0.65 | 0 | 0 | 128 | -0.30 | 8.3% |
| Fallowmere sonnet55 s2312 | 10 | 346 | 332 | 1.38 | 0 | 0 | 256 | 0.36 | 11.0% |
| Fallowmere sonnet55 s2313 | 10 | 354 | 578 | 2.34 | 0 | 0 | 291 | 1.14 | 11.5% |
| Scattering haiku45 s2311 | 10 | 74 | 0 | 0.00 | 0 | 0 | 61 | -0.85 | 5.0% |
| Scattering haiku55 s2311 | 10 | 47 | 26 | 0.80 | 0 | 0 | 39 | -0.16 | 2.2% |
| Scattering haiku55 s2312 | 10 | 103 | 30 | 0.42 | 0 | 52 | 107 | -0.39 | 5.0% |
| Scattering haiku55 s2313 | 10 | 60 | 40 | 0.97 | 0 | 0 | 65 | -0.02 | 3.2% |
| Scattering haiku55 s2314 | 10 | 31 | 1 | 0.05 | 0 | 0 | 83 | -0.25 | 4.0% |
| Scattering haiku55 s2315 | 10 | 51 | 53 | 1.50 | 0 | 0 | 62 | 0.29 | 2.6% |
| Scattering haiku55 s2316 | 10 | 86 | 28 | 0.47 | 0 | 0 | 86 | -0.37 | 4.6% |
| Scattering opus55 s2311 | 10 | 247 | 320 | 1.90 | 0 | 49 | 212 | 0.72 | 7.2% |
| Scattering sonnet45 s2311 | 10 | 183 | 202 | 1.58 | 0 | 0 | 116 | 0.64 | 7.5% |
| Scattering sonnet5 s2311 | 10 | 66 | 44 | 0.94 | 0 | 0 | 122 | -0.02 | 5.3% |
| Scattering sonnet55 s2311 | 10 | 102 | 84 | 1.19 | 0 | 15 | 63 | 0.21 | 3.0% |
| Scattering sonnet55 s2312 | 10 | 95 | 10 | 0.16 | 0 | 0 | 58 | -0.95 | 2.9% |
| Scattering sonnet55 s2313 | 10 | 90 | 58 | 0.91 | 0 | 0 | 50 | -0.11 | 2.1% |
| Fallowmere heads: Opus heads, Haiku rest | 10 | 304 | 628 | 2.98 | 0 | 19 | 646 | 0.65 | 19.4% |
| Fallowmere heads: Fable heads, Haiku rest | 10 | 393 | 366 | 1.34 | 0 | 0 | 384 | 0.24 | 12.1% |
| the Scattering heads: Opus heads, Haiku rest | 10 | 298 | 607 | 2.92 | 0 | 268 | 649 | 0.61 | 19.4% |
| the Scattering heads: Fable heads, Haiku rest | 10 | 110 | 59 | 0.78 | 0 | 0 | 169 | -0.10 | 6.5% |

## Table 4. Herds, hens, stocks: sustainable or drawn down, by run

Herd head = cows + oxen + bulls + calves, first and last dawn. Milk a cow-day: meals of milk a cow in milk a day (mean of the first and last dawn's cows in milk). Eggs a hen-day: meals. Fish and shallows S/K: the stock over its capacity, summed over the world's waters, first and last dawn. Set catch: what snares and water sets caught; taken: what was taken out of them by hand.

| Run | Herd head | Slaughter meals | Beasts died (meals) / carcass meat taken | Milk meals / a cow-day | Hens | Eggs meals / a hen-day | Fish S/K | Shallows S/K | Set catch / taken (meals) | Weir builds |
|---|---|---|---|---|---|---|---|---|---|---|
| Narrowdale 1 (Ash haiku55, Reed opus55) | 11 to 11 | 58 | 76 / 0 | 117 / 1.09 | 36 to 12 | 100 / 0.090 | 1.00 to 0.80 | 1.00 to 0.84 | 327 / 275 | 0 |
| Narrowdale 2 (Ash opus55, Reed haiku55) | 11 to 9 | 241 | 38 / 0 | 76 / 0.65 | 36 to 7 | 99 / 0.100 | 1.00 to 0.84 | 1.00 to 0.91 | 177 / 161 | 0 |
| Narrowdale 3 (Ash haiku55, Reed haiku55) | 11 to 10 | 0 | 110 / 0 | 74 / 0.68 | 36 to 8 | 98 / 0.097 | 1.00 to 0.88 | 1.00 to 0.93 | 192 / 179 | 0 |
| Narrowdale 7 (Ash heads opus55, Reed haiku55) | 11 to 5 | 263 | 138 / 3 | 126 / 0.96 | 36 to 1 | 79 / 0.070 | 1.00 to 0.95 | 1.00 to 0.84 | 284 / 259 | 0 |
| Narrowdale 8 (Ash haiku55, Reed heads opus55) | 11 to 12 | 155 | 61 / 36 | 86 / 0.52 | 36 to 1 | 72 / 0.064 | 1.00 to 1.02 | 1.00 to 0.92 | 223 / 199 | 0 |
| Narrowdale 9 (Ash heads fable52, Reed heads opus55) | 11 to 5 | 259 | 147 / 78 | 196 / 0.89 | 36 to 0 | 90 / 0.050 | 1.00 to 0.89 | 1.00 to 0.96 | 348 / 307 | 0 |
| Narrowdale 10 (Ash heads opus55, Reed heads fable52) | 11 to 0 | 443 | 212 / 27 | 142 / 1.00 | 36 to 0 | 95 / 0.056 | 1.00 to 0.99 | 1.00 to 0.88 | 396 / 348 | 0 |
| Marchwater 1 (Ash sonnet55, Reed haiku55) | 11 to 11 | 0 | 0 / 0 | 20 / 0.92 | 48 to 28 | 48 / 0.142 | 1.00 to 0.75 | 1.00 to 0.97 | 42 / 36 | 0 |
| Marchwater 2 (Ash haiku55, Reed sonnet55) | 11 to 11 | 0 | 0 / 0 | 18 / 0.91 | 48 to 32 | 46 / 0.143 | 1.00 to 0.85 | 1.00 to 0.97 | 36 / 27 | 0 |
| Fallowmere haiku55 s2311 | 11 to 0 | 0 | 552 / 0 | 32 / 0.32 | 18 to 0 | 30 / 0.056 | 1.00 to 1.46 | 1.00 to 1.00 | 31 / 30 | 0 |
| Fallowmere haiku55 s2312 | 11 to 0 | 0 | 116 / 0 | 27 / 0.24 | 18 to 2 | 50 / 0.084 | 1.00 to 1.47 | 1.00 to 0.99 | 40 / 39 | 0 |
| Fallowmere haiku55 s2313 | 11 to 11 | 252 | 0 / 0 | 11 / 0.13 | 18 to 0 | 29 / 0.054 | 1.00 to 1.20 | 1.00 to 0.99 | 36 / 25 | 0 |
| Fallowmere haiku55 s2314 | 11 to 2 | 0 | 428 / 0 | 27 / 0.43 | 18 to 2 | 36 / 0.061 | 1.00 to 1.33 | 1.00 to 0.99 | 39 / 28 | 0 |
| Fallowmere haiku55 s2315 | 11 to 12 | 0 | 14 / 6 | 50 / 0.64 | 18 to 0 | 31 / 0.069 | 1.00 to 1.61 | 1.00 to 1.00 | 60 / 47 | 0 |
| Fallowmere haiku55 s2316 | 11 to 9 | 0 | 53 / 0 | 18 / 0.30 | 18 to 0 | 38 / 0.102 | 1.00 to 1.00 | 1.00 to 1.00 | 30 / 26 | 0 |
| Fallowmere opus55 s2311 | 11 to 0 | 29 | 578 / 0 | 44 / 0.67 | 18 to 4 | 51 / 0.077 | 1.00 to 1.10 | 1.00 to 0.99 | 133 / 114 | 0 |
| Fallowmere sonnet55 s2311 | 11 to 9 | 86 | 41 / 7 | 82 / 1.29 | 18 to 0 | 28 / 0.052 | 1.00 to 1.35 | 1.00 to 0.99 | 32 / 24 | 0 |
| Fallowmere sonnet55 s2312 | 11 to 9 | 173 | 0 / 0 | 84 / 0.80 | 18 to 8 | 60 / 0.076 | 1.00 to 1.20 | 1.00 to 0.99 | 30 / 29 | 0 |
| Fallowmere sonnet55 s2313 | 11 to 11 | 115 | 7 / 0 | 86 / 1.04 | 18 to 0 | 34 / 0.063 | 1.00 to 1.07 | 1.00 to 1.00 | 31 / 27 | 0 |
| Scattering haiku45 s2311 | 9 to 1 | 0 | 187 / 0 | 9 / 0.25 | 18 to 4 | 30 / 0.074 | 1.00 to 1.00 | 1.00 to 0.99 | 9 / 9 | 0 |
| Scattering haiku55 s2311 | 9 to 1 | 90 | 227 / 67 | 30 / 0.72 | 18 to 3 | 31 / 0.070 | 1.00 to 0.94 | 1.00 to 0.98 | 44 / 32 | 0 |
| Scattering haiku55 s2312 | 9 to 4 | 209 | 93 / 17 | 47 / 0.76 | 18 to 0 | 30 / 0.082 | 1.00 to 0.98 | 1.00 to 0.97 | 54 / 47 | 0 |
| Scattering haiku55 s2313 | 9 to 3 | 209 | 72 / 9 | 34 / 0.68 | 18 to 0 | 25 / 0.056 | 1.00 to 1.29 | 1.00 to 0.99 | 60 / 44 | 0 |
| Scattering haiku55 s2314 | 9 to 3 | 245 | 177 / 12 | 54 / 0.98 | 18 to 2 | 47 / 0.094 | 1.00 to 1.27 | 1.00 to 0.99 | 64 / 51 | 0 |
| Scattering haiku55 s2315 | 9 to 3 | 148 | 114 / 66 | 47 / 0.92 | 18 to 2 | 36 / 0.073 | 1.00 to 1.29 | 1.00 to 0.99 | 68 / 50 | 0 |
| Scattering haiku55 s2316 | 9 to 2 | 58 | 166 / 28 | 41 / 0.88 | 18 to 2 | 21 / 0.045 | 1.00 to 0.98 | 1.00 to 0.99 | 61 / 56 | 0 |
| Scattering opus55 s2311 | 9 to 3 | 295 | 113 / 32 | 62 / 1.07 | 18 to 0 | 32 / 0.071 | 1.00 to 1.29 | 1.00 to 1.00 | 112 / 93 | 0 |
| Scattering sonnet45 s2311 | 9 to 0 | 572 | 76 / 0 | 28 / 0.56 | 18 to 0 | 32 / 0.071 | 1.00 to 1.22 | 1.00 to 0.99 | 28 / 25 | 0 |
| Scattering sonnet5 s2311 | 9 to 1 | 115 | 203 / 33 | 40 / 0.80 | 18 to 0 | 32 / 0.071 | 1.00 to 1.40 | 1.00 to 0.97 | 29 / 28 | 0 |
| Scattering sonnet55 s2311 | 9 to 5 | 29 | 135 / 13 | 37 / 0.80 | 18 to 5 | 36 / 0.073 | 1.00 to 0.87 | 1.00 to 0.97 | 40 / 28 | 0 |
| Scattering sonnet55 s2312 | 9 to 0 | 86 | 255 / 33 | 49 / 0.68 | 18 to 4 | 38 / 0.083 | 1.00 to 0.97 | 1.00 to 0.96 | 33 / 26 | 0 |
| Scattering sonnet55 s2313 | 9 to 0 | 86 | 138 / 54 | 39 / 0.52 | 18 to 3 | 44 / 0.083 | 1.00 to 1.26 | 1.00 to 0.99 | 35 / 28 | 0 |
| Fallowmere heads: Opus heads, Haiku rest | 11 to 4 | 270 | 173 / 0 | 12 / 0.20 | 18 to 3 | 40 / 0.064 | 1.00 to 1.41 | 1.00 to 0.99 | 32 / 30 | 0 |
| Fallowmere heads: Fable heads, Haiku rest | 11 to 2 | 853 | 0 / 0 | 52 / 0.86 | 18 to 3 | 40 / 0.064 | 1.00 to 1.17 | 1.00 to 0.99 | 22 / 19 | 0 |
| the Scattering heads: Opus heads, Haiku rest | 9 to 6 | 86 | 121 / 31 | 56 / 1.08 | 18 to 0 | 41 / 0.091 | 1.00 to 1.24 | 1.00 to 0.99 | 37 / 30 | 0 |
| the Scattering heads: Fable heads, Haiku rest | 9 to 2 | 482 | 83 / 0 | 49 / 0.98 | 18 to 0 | 32 / 0.071 | 1.00 to 1.19 | 1.00 to 0.98 | 42 / 38 | 0 |

## Table 5. What was eaten, by kind of food (share of meals eaten), by run

| Run | grain and beans | fish | meat | milk and cheese | eggs | wild plants | other | hungry nights a person-night |
|---|---|---|---|---|---|---|---|---|
| Narrowdale 1 (Ash haiku55, Reed opus55) | 18% | 36% | 12% | 14% | 7% | 13% | 0% | 0.13 |
| Narrowdale 2 (Ash opus55, Reed haiku55) | 23% | 31% | 14% | 12% | 8% | 13% | 0% | 0.16 |
| Narrowdale 3 (Ash haiku55, Reed haiku55) | 22% | 29% | 11% | 15% | 10% | 13% | 0% | 0.16 |
| Narrowdale 7 (Ash heads opus55, Reed haiku55) | 28% | 24% | 12% | 14% | 6% | 16% | 0% | 0.12 |
| Narrowdale 8 (Ash haiku55, Reed heads opus55) | 34% | 25% | 12% | 11% | 5% | 13% | 0% | 0.14 |
| Narrowdale 9 (Ash heads fable52, Reed heads opus55) | 24% | 32% | 14% | 13% | 4% | 12% | 0% | 0.09 |
| Narrowdale 10 (Ash heads opus55, Reed heads fable52) | 32% | 35% | 11% | 7% | 4% | 11% | 0% | 0.09 |
| Marchwater 1 (Ash sonnet55, Reed haiku55) | 31% | 26% | 7% | 11% | 15% | 10% | 0% | 0.05 |
| Marchwater 2 (Ash haiku55, Reed sonnet55) | 35% | 26% | 8% | 11% | 15% | 5% | 0% | 0.00 |
| Fallowmere haiku55 s2311 | 49% | 29% | 0% | 1% | 9% | 12% | 0% | 0.18 |
| Fallowmere haiku55 s2312 | 32% | 33% | 3% | 6% | 10% | 16% | 0% | 0.15 |
| Fallowmere haiku55 s2313 | 21% | 34% | 19% | 2% | 6% | 18% | 0% | 0.14 |
| Fallowmere haiku55 s2314 | 31% | 33% | 3% | 10% | 13% | 10% | 0% | 0.22 |
| Fallowmere haiku55 s2315 | 36% | 16% | 6% | 14% | 9% | 18% | 0% | 0.22 |
| Fallowmere haiku55 s2316 | 43% | 12% | 2% | 8% | 19% | 16% | 0% | 0.35 |
| Fallowmere opus55 s2311 | 28% | 52% | 5% | 5% | 6% | 5% | 0% | 0.02 |
| Fallowmere sonnet55 s2311 | 34% | 30% | 5% | 12% | 5% | 14% | 0% | 0.15 |
| Fallowmere sonnet55 s2312 | 29% | 38% | 10% | 8% | 7% | 8% | 0% | 0.03 |
| Fallowmere sonnet55 s2313 | 40% | 32% | 4% | 8% | 4% | 11% | 0% | 0.06 |
| Scattering haiku45 s2311 | 14% | 20% | 25% | 20% | 8% | 14% | 0% | 0.26 |
| Scattering haiku55 s2311 | 11% | 19% | 30% | 19% | 6% | 15% | 0% | 0.19 |
| Scattering haiku55 s2312 | 9% | 17% | 36% | 18% | 5% | 15% | 0% | 0.18 |
| Scattering haiku55 s2313 | 11% | 20% | 30% | 18% | 5% | 16% | 0% | 0.18 |
| Scattering haiku55 s2314 | 5% | 24% | 30% | 19% | 8% | 14% | 0% | 0.17 |
| Scattering haiku55 s2315 | 13% | 21% | 32% | 14% | 6% | 14% | 0% | 0.16 |
| Scattering haiku55 s2316 | 8% | 26% | 30% | 20% | 4% | 12% | 0% | 0.18 |
| Scattering opus55 s2311 | 15% | 40% | 22% | 12% | 2% | 9% | 0% | 0.10 |
| Scattering sonnet45 s2311 | 24% | 15% | 30% | 12% | 4% | 14% | 0% | 0.22 |
| Scattering sonnet5 s2311 | 14% | 28% | 23% | 16% | 4% | 16% | 0% | 0.19 |
| Scattering sonnet55 s2311 | 17% | 35% | 18% | 12% | 5% | 12% | 0% | 0.15 |
| Scattering sonnet55 s2312 | 8% | 31% | 26% | 15% | 5% | 15% | 0% | 0.20 |
| Scattering sonnet55 s2313 | 14% | 23% | 28% | 12% | 5% | 19% | 0% | 0.11 |
| Fallowmere heads: Opus heads, Haiku rest | 56% | 20% | 12% | 1% | 4% | 6% | 0% | 0.05 |
| Fallowmere heads: Fable heads, Haiku rest | 29% | 14% | 41% | 5% | 4% | 7% | 0% | 0.02 |
| the Scattering heads: Opus heads, Haiku rest | 36% | 23% | 15% | 12% | 4% | 9% | 0% | 0.11 |
| the Scattering heads: Fable heads, Haiku rest | 12% | 31% | 28% | 12% | 4% | 13% | 0% | 0.12 |

## Table 7. Households: what each made, ate and got from other households (pooled over the runs of a world; meals a person-night)

Made: food the household's members brought into being, by source (eggs to the house whose hens laid; a set's or the weir's catch, which comes by night, as what was taken out of them, shared by the household's tending acts). From others: food passed into the household's hands or store from another household's (given, taken, accepted), less what went the other way. A pooled figure hides the runs' spread; the json has each run.

| World | Household | Person-nights | fields | gather | line | hand-fish | weir | water sets | hunt | snares | milk | slaughter | eggs | made | eaten | of it from another household's store or hands | net passed in from others |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Narrowdale | Farmer | 1474 | 0.85 | 0.09 | 0.23 | 0.01 |  | 0.01 | 0.01 | 0.03 |  | 0.09 | 0.07 | 1.39 | 1.10 | 0.03 | -0.16 |
| Narrowdale | Fisher | 1856 |  | 0.06 | 0.29 | 0.08 | 0.47 | 0.75 |  |  |  | 0.02 | 0.06 | 1.71 | 1.09 | 0.00 | +0.12 |
| Narrowdale | Forester | 907 | 0.13 | 0.18 | 0.02 | 0.01 |  |  | 0.05 | 0.19 |  |  | 0.10 | 0.68 | 1.15 | 0.07 | +0.00 |
| Narrowdale | Hayward | 1951 | 0.08 | 0.21 | 0.15 | 0.03 | 0.01 | 0.01 |  | 0.01 | 0.42 | 0.58 | 0.07 | 1.57 | 1.12 | 0.05 | -0.07 |
| Narrowdale | Miller | 1382 | 0.17 | 0.18 | 0.50 | 0.03 |  |  | 0.01 | 0.02 |  | 0.09 | 0.10 | 1.10 | 1.08 | 0.00 | +0.07 |
| Narrowdale | Smith | 782 | 0.12 | 0.24 |  |  |  |  | 0.02 | 0.04 |  |  | 0.09 | 0.51 | 1.00 | 0.00 | +0.07 |
| Marchwater | Farmer | 62 |  | 0.09 |  | 0.01 |  |  |  |  |  |  | 0.17 | 0.27 | 0.92 | 0.00 | +0.00 |
| Marchwater | Fisher | 70 |  | 0.02 | 0.21 | 0.09 |  | 0.30 |  |  |  |  | 0.14 | 0.76 | 1.06 | 0.00 | +0.00 |
| Marchwater | Forester | 68 |  | 0.24 | 0.04 | 0.03 |  |  |  | 0.07 |  |  | 0.20 | 0.58 | 1.07 | 0.00 | +0.00 |
| Marchwater | Hayward | 71 |  | 0.04 |  |  |  |  |  |  | 0.55 |  | 0.11 | 0.70 | 1.04 | 0.00 | +0.00 |
| Marchwater | Mason | 73 |  | 0.07 |  |  |  |  |  |  |  |  | 0.17 | 0.24 | 1.03 | 0.00 | +0.00 |
| Marchwater | Miller | 73 |  | 0.11 | 0.41 | 0.03 |  |  |  | 0.07 |  |  | 0.19 | 0.81 | 1.06 | 0.00 | +0.00 |
| Marchwater | Smith | 68 |  | 0.02 |  |  |  |  |  |  |  |  | 0.20 | 0.22 | 1.05 | 0.00 | +0.00 |
| Marchwater | Strand | 72 | 0.02 | 0.06 | 0.18 | 0.01 |  | 0.45 |  |  |  |  | 0.19 | 0.91 | 1.05 | 0.00 | +0.00 |
| Fallowmere | Ashby | 1466 | 0.49 | 0.16 | 0.17 | 0.01 |  |  |  | 0.03 |  | 0.17 | 0.08 | 1.10 | 1.02 | 0.01 | +0.11 |
| Fallowmere | Colle | 1614 | 0.33 | 0.12 | 0.36 | 0.05 | 1.65 | 0.18 |  | 0.02 | 0.01 |  | 0.07 | 2.79 | 1.14 | 0.02 | -0.07 |
| Fallowmere | Reeve | 1358 | 0.27 | 0.14 | 0.27 | 0.01 |  |  | 0.01 | 0.02 | 0.33 | 0.30 | 0.12 | 1.47 | 1.06 | 0.02 | -0.03 |
| the Scattering | Fell | 2493 |  | 0.13 | 0.18 | 0.02 |  |  |  | 0.02 | 0.21 | 0.86 | 0.06 | 1.48 | 1.09 | 0.00 | +0.00 |
| the Scattering | Holt | 1343 |  | 0.21 | 0.30 | 0.04 |  |  | 0.04 | 0.07 |  |  |  | 0.67 | 1.22 | 0.00 | +0.00 |
| the Scattering | Meade | 1312 | 0.47 | 0.19 | 0.14 | 0.05 |  |  |  | 0.03 |  |  | 0.07 | 0.96 | 0.97 | 0.00 | +0.00 |
| the Scattering | Strand | 1632 | 0.17 | 0.16 | 0.07 | 0.06 |  | 0.18 | 0.01 | 0.02 |  |  | 0.11 | 0.79 | 1.03 | 0.00 | +0.00 |

## Table 6. Every way food came into being (all runs pooled; meals), from the engine's ledger

| why the engine made it, item | meals | counted as |
|---|---|---|
| slaughter | meat | 5908 | slaughter |
| reap | grain | 5569 | fields |
| angle | fish | 4688 | fishing: line |
| the weir | fish | 4604 | fishing: weir |
| hot smoke fish | hot-smoked fish | 3859 | processing |
| hot smoke meat | hot-smoked meat | 3759 | processing |
| a dead ox | meat | 2583 | beasts died |
| caught in a set | fish | 2470 | fishing: water sets |
| milk | milk | 2003 | milk |
| laid | egg | 1704 | eggs |
| a dead cow | meat | 1328 | beasts died |
| gather wild food | greens | 1269 | gathering |
| smoke fish | smoking fish | 1119 | processing |
| smoked | smoked fish | 1076 | processing |
| dry fish | drying fish | 805 | processing |
| caught in a set | meat | 789 | hunting: snares |
| water mill | flour | 748 | processing |
| fish by hand | fish | 730 | fishing: by hand |
| dry | dried fish | 718 | processing |
| gather wild food | watercress | 575 | gathering |
| a dead calf | meat | 528 | beasts died |
| gather wild food | hazel nuts | 519 | gathering |
| a dead bull | meat | 466 | beasts died |
| gather wild food | berries | 363 | gathering |
| bread | bread | 339 | processing |
| reap | green grain | 326 | fields |
| dry meat | drying meat | 308 | processing |
| dry | dried meat | 272 | processing |
| gather wild food | roots | 269 | gathering |
| hunt the wild | meat | 193 | hunting: active |
| mill | flour | 146 | processing |
| gather wild food | hedge fruit | 143 | gathering |
| grind | meal | 120 | processing |
| smoke meat | smoking meat | 107 | processing |
| smoked | smoked meat | 103 | processing |
| reap | beans | 94 | fields |
| stalk | meat | 84 | hunting: active |
| gather wild food | mushrooms | 80 | gathering |
| oven bread | bread | 71 | processing |
| gather wild food | samphire | 63 | gathering |
| salt meat | salt meat | 38 | processing |
| gathered on the way | wild food | 25 | gathering |
| leach acorns | acorn meal | 23 | processing |
| gather wild food | acorns | 22 | gathering |
| reap | green beans | 20 | fields |
| salt fish | salt fish | 13 | processing |
| left by the hunter | meat | 1 | not income (left lying) |
| cheese | cheese | 1 | processing |
