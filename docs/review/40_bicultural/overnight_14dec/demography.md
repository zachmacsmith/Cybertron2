# Demography across the main runs (overnight 14 Dec)

Survival by household and people, fertility in peoples that held against peoples that fell, the founders' ages, and what emptied
each household; for the redesign of the worlds and the recalibration of conception (v0.1.2, D5-33). 45 runs read: Narrowdale 1, 2, 3
(earlier engine, to day 45), 7, 8 (to 60), 9 (to 100), 10 (still running, read to day 87); Marchwater 1, 2 (stopped at days 8 and 7);
Fallowmere 14 (m1b_* to day 40 to 59, the heads arms, the 29 Nov controls); the Scattering 17 (m5_* to day 36 to 49, heads arms,
control); the older 9-day Fallowmere runs (m1_*) shown but left out of every pooled figure. Script: `demography.py` (reads run.db
dawn checkpoints, days.jsonl, turns.jsonl, state.json; no model calls). Data: `demography.json`. Charts: `demography_fertility.png`,
`demography_founders.png`, `demography_couples.png`, `demography_deaths.png`.

Every run here ran on the old conception odds, 0.8 x (1 - e^(-0.5 x units)) a try-night. The engine now holds v0.1.2's 0.9 and 1.0
(built 14 Dec, after these runs); the script pins the old values for its expectations and shows the new ones beside them.

## Findings

### The rules: what replacement needs and what the rules allow (lifespan 64)

- A person may try for a child only as an adult: from 24 days old to 64. That is a 40-day fertile span.
- Pregnancy is 4 days and the gap after a birth 2, so one conception can follow another at best 7 nights later.
- A child born housed, helped and cared for reaches adulthood about 87% of the time (birth, infant and child risks; no hunger).
- **Replacement is about 2.4 births per 40 fertile woman-days** (2.34 with no rats, 2.43 at the rats' x3 illness factor): each
  woman must leave one daughter who reaches adulthood.
- **The rules' ceiling is about 5 births per 40 fertile woman-days**: 4.4 at 1 unit a try, 5.0 at 2, 5.5 at 6 (old odds); 5.2 to
  5.6 at v0.1.2. The 7-night cycle sets the ceiling; the odds matter only below it.
- So a partnered, fed woman who tries most able nights can leave about twice replacement. The rules are not what limits growth.

### Fertility: what the runs did

- **Pooled over 49 run-peoples, births were 1.18 per 40 fertile woman-days: half of replacement** (7,433 fertile woman-days, 219
  births). Peoples that held or grew: 1.81. Peoples that fell: 1.12. No people with a real run length reached 2.4; the best were
  Fallowmere Fable heads 2.04, Scattering Sonnet 5.5 seed 2312 2.26 and Scattering Opus 1.94 (both of those fell).
- **Only 48% of fertile woman-days had a living partner.** Partnered women bore 2.46 per 40 partnered woman-days: about
  replacement. Unpartnered women bore almost nothing.
- **Couples tried on a third of the nights they could** (a mutual try on 0.33 of the able, partnered woman-days; Narrowdale 0.51,
  Fallowmere 0.22, the Scattering 0.26). Thriving peoples tried more often (0.47) than falling ones (0.32).
- **A try succeeded as often as the rules say.** Conceptions per eligible mutual try (she able, neither hungry): 0.38, against 0.42
  expected from LIFE with the units actually spent (mean 1.8 a try). The 10% short is probably pairs sleeping in different buildings,
  which the script cannot check. Thriving and falling peoples had the same success per try (0.36 and 0.38): luck did not decide it.
- Hunger blocked 5% of mutual tries (a missed meal that night). Small next to not trying and not partnering.
- 181 tries were refused because the woman was already with child or just delivered: people do not track the cycle, and those
  units are lost.
- A simple renewal model (6 unable nights a cycle, then able nights until a try succeeds) reproduces births per partnered woman-day
  (2.48 predicted against 2.46 seen), so it can be used to project changes.
- **Projection for v0.1.2's odds at the same partnering and trying: 1.18 rises to about 1.54 per 40 fertile woman-days (+30%);
  thriving peoples 1.81 to about 2.25.** Even if every partnered woman tried every able night at v0.1.2, the pooled figure would be
  about 2.5, just replacement, because half of the fertile woman-days have no partner. Raising the odds further buys little.

### Who bore the children: the founding wives, and only before about day 40

- **Narrowdale: 79 of 95 births were to the six founding wives.** The five unpartnered founder women (35 across 7 runs) bore 10;
  only 9 of the 35 ever took a partner (on day 23 on average). Women born in the runs bore 6.
- **The Scattering: all 90 births were to the four founding wives.** Its unpartnered women were too old (Avice, 50 days) or still
  children for much of the run (Isolda 15, Lucy 10, Rose 6 days old at the start).
- **Fallowmere: 15 of 25 births to the two founding wives**, 9 to the unpartnered, 1 to a woman born in the run.
- **Partnered fertile women reach 0 by day 40 in every Narrowdale run and every Scattering run** (`demography_couples.png`). The
  founding wives age out or die, the singles mostly never pair, and the daughters are not yet grown or have starved.
- Narrowdale: 60 of its 95 births fell in days 0 to 19; after day 40 there were 6 births in the four runs that went past day 45.
- Of the 42 founding wives across the Narrowdale runs, 25 died while still fertile (mostly hunger, some the illness below) and 17
  lived to turn elder.

### The founders' ages: each world's fertility is front-loaded and short

- **Narrowdale** (22 founders, 11 women, 6 couples): 410 fertile woman-days at the start, 405 of them before day 40. The six wives
  turn elder on days 34 to 36; the last founder woman on day 42. Replacing the 22 founders needs about 24 births from them; the
  rules allow about 51. The runs got 7 to 21 (mean 13.6; runs 1 to 3 stop at day 45, runs 7 and 8 at 60).
- **Fallowmere** (12 founders, 5 women, 2 couples): both wives are 44 days old and turn elder on **day 20**; only 40 of the 144
  fertile woman-days belong to wives. The single woman of age is 40 days old (elder on day 24) and lives with her brother.
  Replacement needs about 9 births; the rules allow about 18; the runs got 0 to 5 (mean 1.8; four Haiku 5.5 seeds had none).
- **The Scattering** (16 founders, 8 women, 4 couples): 260 fertile woman-days; wives turn elder on days 24 (Margery), 28 (Cecily),
  34 (Sabina) and 40 (Beatrice). Replacement about 15 births; ceiling about 33; the runs got 2 to 10 (mean 5.3).
- **Marchwater** (32 founders, 16 women, 8 couples) is the best built: wives 31 to 33 days old, four grown daughters turning adult
  on days 5 to 7 and four girls on days 18 and 19, 578 fertile woman-days, the last ending on day 59. It ran only 7 to 8
  days (2.31 births per 40 fertile woman-days in that time), so it says little yet.
- In every world the first winter (days 24 to 31) falls just as the founding wives age out. The famine and the end of the
  founders' fertility come together.

### Survival and what emptied households

- **Hunger is 70 to 80% of all deaths**: Narrowdale 138 of 196, Fallowmere 79 of 114, the Scattering 250 of 314. Old age 9 to 16%,
  the adult "sudden illness" 10 to 14%, bears 6% in Narrowdale. Births and neglect: 3 deaths in all.
- Founding households that died out: Narrowdale 25 of 42, the Scattering 44 of 68, Fallowmere 14 of 42. Most emptied between days
  20 and 45, the first winter and the spring after.
- **The failures were food, not demography.** Of 133 exits from Narrowdale's extinct households, 106 were hunger, 7 old age.
  Ten days before emptying, 19 of the 25 still had a fertile woman and 14 a fertile couple. No extinct household in any world was
  emptied mainly by old age.
- **Fallowmere's starving households often held food.** 7 of its 14 extinct households emptied with more than 10 rations still in
  their store. Example: seed 2314's Ashbys had 89 grain and 14 beans in the house on day 14 while Agnes went to bed hungry; she had
  set a household rule that day to keep at least 90 grain uneaten. Self-set keep rules (seed corn) starve people.
- **Seed-fixed deaths shape every Narrowdale run.** All seven runs use world seed 2503, and the keyed draws kill the same founders:
  Gilbert (the Forester head) of a sudden illness on day 6 in all 7 runs, Sabina (the Hayward wife) on day 20 in all 7, Emma (the
  Miller wife) on day 25 in 6. Three of the six founding couples are broken by day 25 whatever the models do. The Scattering's
  seed-2311 runs lose John (Meade) on day 4 in 8 runs and Adam (Holt's husband) on day 9 in 5; Fallowmere's lose Emma (Colle's
  wife) on day 1 in 5. Paired arms share these deaths, which is fair, but every Narrowdale run reads the same broken couples.

### The Smiths (Narrowdale)

- **The Smiths died out in all 7 runs, on days 29 to 41** (30, 41, 29, 40, 30, 33, 39).
- **It is food.** Of their exits, 33 were hunger, 1 a bear, 2 moved house. Ten days before the end every run still had a fertile
  couple (Ralph and Edith) in the house. Their food at dawn in those last ten days was 0 to 4.4 rations.
- Their fertility was no worse than others': 15 births over the 7 runs, 0.7 to 2.3 per 40 fertile woman-days.
- Their structure is thin: three founders, one couple and Hawise (23, unpartnered; her only near match is Benet of the Reedfolk next
  door). The copper household in the hills grows no food; a run's first winter takes them.

### What thriving peoples did differently

- Held or grew (with a real run length): Narrowdale run 7's Ashfolk (Opus heads), Fallowmere Opus 5.5, Fallowmere Fable heads.
  Every Scattering people fell.
- They held because few of them starved (Fallowmere Opus and Fable heads: no hunger deaths; run 7's Ashfolk: 7), not because they bore at
  replacement. Their births (1.5 to 2.0 per 40 fertile woman-days) only offset a few deaths over 60 days.
- They partnered more (0.57 of fertile woman-days against 0.47) and tried more often (0.47 of able partnered nights against 0.32).
  Success per try was the same.
- At household level, households that held or grew bore 1.63 per 40 fertile woman-days; those that fell 1.06, those that died out
  1.03.

### For the redesign and the conception odds

- Conception odds are not the binding limit. At observed behaviour v0.1.2 adds about 30% to births; the limit is partnering (half of
  fertile woman-days unpartnered), trying (a third of able nights) and, above all, food.
- Younger founding wives (24 to 28 days old) give 36 to 40 fertile days each instead of Narrowdale's 28 to 30 and Fallowmere's 20.
- Stagger the cohorts so some couples are fertile through the whole run, as Marchwater does with grown daughters and children who
  come of age on days 5 to 24.
- Give the unpartnered a reachable match within their own people, or start them partnered: across 7 Narrowdale runs the 35
  unpartnered women bore 10 children.
- Vary the world seed between repeat runs, or the same founders die on the same days in every run.
- The first winter should not coincide with the founders' last fertile days, or a famine ends the founding generation's births.

### Where unsure

- Sleeping apart is not checked, so "eligible" tries include some that could not conceive.
- Tries are read from each person-day's results ("You spent N units trying for a child with X"); refused tries are counted apart
  (236 refused in all: 112 "with child already", 69 "gave birth lately", 48 "you must both be grown adults", a youth or an elder
  trying). Every conception had a mutual try on record.
- Thriving is end alive at least start alive; it depends on run length (Marchwater's 7 to 8 days, the m1_* runs' 9).
- Food held counts every edible good at its food value, raw grain included, in members' hands and the household's buildings.
- Replacement assumes care, a house and a helper at every birth, and no hunger; real replacement under these runs' famine is higher.
- Narrowdale 10 was still running; it is read to day 87. Runs 1 to 3 are on the earlier engine.

<!-- tables: written by demography.py below this line; the findings above are kept on a rerun -->

## Tables

### The life rules at lifespan 64 (engine/life.py, LIFE in engine/data.py)

- Stages: infant 4 days, child 8, youth 12, adult 40; adult (may try) from 24 days old, elder (no more children) from 64.
- Pregnancy 4 days, gap after a birth 2: the shortest cycle from one conception to the next is 7 nights. An elder's median days left: 46.
- Born child reaching adulthood with care, housed and helped at birth, fed: 0.873 (birth 0.015, infant 0.02 a night for 4 nights, child 0.005 a night for 8; youths have no age death).

Conception odds a mutual try-night: the runs' {'base': 0.8, 'k': 0.5} (0.8 x (1 - e^(-0.5 x units))); v0.1.2 (D5-33, built 14 Dec after every run here) {'base': 0.9, 'k': 1.0}.

| units a try | chance a night (runs) | mean cycle, nights (runs) | births in a 40-day span at most (runs) | chance (v0.1.2) | births in 40 days at most (v0.1.2) |
|---|---|---|---|---|---|
| 1 | 0.315 | 9.18 | 4.36 | 0.569 | 5.16 |
| 2 | 0.506 | 7.98 | 5.01 | 0.778 | 5.49 |
| 3 | 0.621 | 7.61 | 5.26 | 0.855 | 5.58 |
| 6 | 0.76 | 7.32 | 5.47 | 0.898 | 5.62 |

| adult illness factor (rats, 1 to 3) | fertile days lived of 40 | births per woman's span for replacement |
|---|---|---|
| x1.0 | 39.2 | 2.34 |
| x2.0 | 38.5 | 2.38 |
| x3.0 | 37.7 | 2.43 |

### 1. Survival by people

| run | world | people | setup | note | start | d20 | d40 | d60 | end (day) | status |
|---|---|---|---|---|---|---|---|---|---|---|
| ND1 | Narrowdale | Ashfolk | Haiku | earlier engine (before the plough fix on day 10), to day 45 | 11 | 14 | 4 |  | 4 (45) | falling |
| ND1 | Narrowdale | Reedfolk | Opus | earlier engine (before the plough fix on day 10), to day 45 | 11 | 14 | 11 |  | 4 (45) | falling |
| ND2 | Narrowdale | Ashfolk | Opus | earlier engine, to day 45 | 11 | 15 | 12 |  | 9 (45) | falling |
| ND2 | Narrowdale | Reedfolk | Haiku | earlier engine, to day 45 | 11 | 13 | 3 |  | 0 (45) | falling |
| ND3 | Narrowdale | Ashfolk | Haiku | earlier engine, to day 45 | 11 | 15 | 0 |  | 0 (45) | falling |
| ND3 | Narrowdale | Reedfolk | Haiku | earlier engine, to day 45 | 11 | 8 | 4 |  | 3 (45) | falling |
| ND7 | Narrowdale | Ashfolk | Opus heads |  | 11 | 17 | 12 | 11 | 11 (60) | thriving |
| ND7 | Narrowdale | Reedfolk | Haiku |  | 11 | 5 | 4 | 0 | 0 (60) | falling |
| ND8 | Narrowdale | Ashfolk | Haiku |  | 11 | 9 | 1 | 0 | 0 (60) | falling |
| ND8 | Narrowdale | Reedfolk | Opus heads |  | 11 | 14 | 10 | 7 | 7 (60) | falling |
| ND9 | Narrowdale | Ashfolk | Fable heads |  | 11 | 20 | 4 | 4 | 2 (100) | falling |
| ND9 | Narrowdale | Reedfolk | Opus heads |  | 11 | 15 | 8 | 4 | 2 (100) | falling |
| ND10 | Narrowdale | Ashfolk | Opus heads | still running when read | 11 | 14 | 10 | 8 | 2 (91) | falling |
| ND10 | Narrowdale | Reedfolk | Fable heads | still running when read | 11 | 13 | 16 | 11 | 9 (91) | falling |
| MW1 | Marchwater | Ashfolk | Sonnet 5.5 | stopped at day 8 | 16 |  |  |  | 19 (8) | thriving |
| MW1 | Marchwater | Reedfolk | Haiku | stopped at day 8 | 16 |  |  |  | 14 (8) | falling |
| MW2 | Marchwater | Ashfolk | Haiku | stopped at day 7 | 16 |  |  |  | 18 (7) | thriving |
| MW2 | Marchwater | Reedfolk | Sonnet 5.5 | stopped at day 7 | 16 |  |  |  | 18 (7) | thriving |
| F-haiku55 | Fallowmere | Fallowmere | Haiku 5.5 | seed 2311 | 12 | 10 | 3 |  | 1 (59) | falling |
| F-haiku55-s2312 | Fallowmere | Fallowmere | Haiku 5.5 | seed 2312 | 12 | 6 | 5 |  | 2 (59) | falling |
| F-haiku55-s2313 | Fallowmere | Fallowmere | Haiku 5.5 | seed 2313 | 12 | 6 | 6 |  | 6 (59) | falling |
| F-haiku55-s2314 | Fallowmere | Fallowmere | Haiku 5.5 | seed 2314 | 12 | 4 | 1 |  | 1 (59) | falling |
| F-haiku55-s2315 | Fallowmere | Fallowmere | Haiku 5.5 | seed 2315 | 12 | 6 | 2 |  | 1 (49) | falling |
| F-haiku55-s2316 | Fallowmere | Fallowmere | Haiku 5.5 | seed 2316 | 12 | 2 | 1 |  | 1 (40) | falling |
| F-opus55 | Fallowmere | Fallowmere | Opus 5.5 | seed 2311 | 12 | 12 | 13 |  | 12 (59) | thriving |
| F-sonnet55 | Fallowmere | Fallowmere | Sonnet 5.5 | seed 2311 | 12 | 6 | 7 |  | 6 (59) | falling |
| F-sonnet55-s2312 | Fallowmere | Fallowmere | Sonnet 5.5 | seed 2312 | 12 | 13 | 11 |  | 10 (59) | falling |
| F-sonnet55-s2313 | Fallowmere | Fallowmere | Sonnet 5.5 | seed 2313 | 12 | 12 | 10 |  | 9 (59) | falling |
| F-heads-opus | Fallowmere | Fallowmere | Opus heads | 29 Nov engine (W-216) | 12 | 14 | 13 |  | 9 (59) | falling |
| F-heads-opus-orig | Fallowmere | Fallowmere | Opus heads | on the 5.5 arms' code (W-218) | 12 | 11 | 11 |  | 9 (59) | falling |
| F-heads-fable | Fallowmere | Fallowmere | Fable heads | W-219 | 12 | 12 | 13 |  | 12 (59) | thriving |
| F-haiku55-e29 | Fallowmere | Fallowmere | Haiku 5.5 | control on the 29 Nov engine (W-217) | 12 | 13 | 3 |  | 1 (59) | falling |
| S-haiku45 | the Scattering | the Scattering | Haiku 4.5 | seed 2311 | 16 | 7 |  |  | 1 (36) | falling |
| S-haiku55 | the Scattering | the Scattering | Haiku 5.5 | seed 2311 | 16 | 10 | 2 |  | 1 (41) | falling |
| S-haiku55-s2312 | the Scattering | the Scattering | Haiku 5.5 | seed 2312 | 16 | 12 | 3 |  | 3 (40) | falling |
| S-haiku55-s2313 | the Scattering | the Scattering | Haiku 5.5 | seed 2313 | 16 | 15 | 3 |  | 2 (49) | falling |
| S-haiku55-s2314 | the Scattering | the Scattering | Haiku 5.5 | seed 2314 | 16 | 14 | 5 |  | 2 (49) | falling |
| S-haiku55-s2315 | the Scattering | the Scattering | Haiku 5.5 | seed 2315 | 16 | 13 | 4 |  | 5 (49) | falling |
| S-haiku55-s2316 | the Scattering | the Scattering | Haiku 5.5 | seed 2316 | 16 | 12 | 2 |  | 1 (46) | falling |
| S-opus55 | the Scattering | the Scattering | Opus 5.5 | seed 2311 | 16 | 18 | 9 |  | 10 (49) | falling |
| S-sonnet45 | the Scattering | the Scattering | Sonnet 4.5 | seed 2311 | 16 | 14 | 6 |  | 2 (49) | falling |
| S-sonnet5 | the Scattering | the Scattering | Sonnet 5 | seed 2311 | 16 | 16 | 6 |  | 5 (49) | falling |
| S-sonnet55 | the Scattering | the Scattering | Sonnet 5.5 | seed 2311 | 16 | 16 | 5 |  | 3 (42) | falling |
| S-sonnet55-s2312 | the Scattering | the Scattering | Sonnet 5.5 | seed 2312 | 16 | 16 | 2 |  | 1 (41) | falling |
| S-sonnet55-s2313 | the Scattering | the Scattering | Sonnet 5.5 | seed 2313 | 16 | 22 | 5 |  | 5 (49) | falling |
| S-heads-opus | the Scattering | the Scattering | Opus heads | 29 Nov engine (W-216) | 16 | 20 | 12 |  | 10 (49) | falling |
| S-heads-opus-orig | the Scattering | the Scattering | Opus heads | on the 5.5 arms' code (W-218) | 16 | 16 | 7 |  | 7 (49) | falling |
| S-heads-fable | the Scattering | the Scattering | Fable heads | W-225 | 16 | 17 | 9 |  | 5 (49) | falling |
| S-haiku55-e29 | the Scattering | the Scattering | Haiku 5.5 | control on the 29 Nov engine (W-217) | 16 | 11 |  |  | 2 (39) | falling |
| F0-haiku45 | Fallowmere (earlier build) | Fallowmere (earlier build) | Haiku 4.5 | older Fallowmere, 9 days | 12 |  |  |  | 11 (9) | falling |
| F0-haiku55 | Fallowmere (earlier build) | Fallowmere (earlier build) | Haiku 5.5 | older Fallowmere, 9 days | 12 |  |  |  | 11 (9) | falling |
| F0-sonnet45 | Fallowmere (earlier build) | Fallowmere (earlier build) | Sonnet 4.5 | older Fallowmere, 9 days | 12 |  |  |  | 10 (9) | falling |
| F0-sonnet5 | Fallowmere (earlier build) | Fallowmere (earlier build) | Sonnet 5 | older Fallowmere, 9 days | 12 |  |  |  | 10 (9) | falling |
| F0-sonnet55 | Fallowmere (earlier build) | Fallowmere (earlier build) | Sonnet 5.5 | older Fallowmere, 9 days | 12 |  |  |  | 12 (9) | thriving |

### 1b. Survival by founding household (members of the household that dawn; a child counts in its mother's)

| run | household | people | start | d20 | d40 | d60 | end (day) | extinct on | status |
|---|---|---|---|---|---|---|---|---|---|
| ND1 | Hayward | Ashfolk | 4 | 6 | 4 |  | 4 (45) |  | held or grew |
| ND1 | Miller | Ashfolk | 4 | 4 | 0 |  | 0 (45) | 32 | extinct |
| ND1 | Smith | Ashfolk | 3 | 4 | 0 |  | 0 (45) | 30 | extinct |
| ND1 | Farmer | Reedfolk | 4 | 5 | 2 |  | 0 (45) | 45 | extinct |
| ND1 | Fisher | Reedfolk | 4 | 6 | 7 |  | 2 (45) |  | fell |
| ND1 | Forester | Reedfolk | 3 | 3 | 2 |  | 2 (45) |  | fell |
| ND2 | Hayward | Ashfolk | 4 | 6 | 6 |  | 6 (45) |  | held or grew |
| ND2 | Miller | Ashfolk | 4 | 4 | 5 |  | 3 (45) |  | fell |
| ND2 | Smith | Ashfolk | 3 | 5 | 1 |  | 0 (45) | 41 | extinct |
| ND2 | Farmer | Reedfolk | 4 | 4 | 1 |  | 0 (45) | 41 | extinct |
| ND2 | Fisher | Reedfolk | 4 | 6 | 2 |  | 0 (45) | 45 | extinct |
| ND2 | Forester | Reedfolk | 3 | 3 | 0 |  | 0 (45) | 40 | extinct |
| ND3 | Hayward | Ashfolk | 4 | 5 | 0 |  | 0 (45) | 32 | extinct |
| ND3 | Miller | Ashfolk | 4 | 5 | 0 |  | 0 (45) | 32 | extinct |
| ND3 | Smith | Ashfolk | 3 | 5 | 0 |  | 0 (45) | 29 | extinct |
| ND3 | Farmer | Reedfolk | 4 | 0 | 0 |  | 0 (45) | 8 | extinct |
| ND3 | Fisher | Reedfolk | 4 | 6 | 3 |  | 2 (45) |  | fell |
| ND3 | Forester | Reedfolk | 3 | 2 | 1 |  | 1 (45) |  | fell |
| ND7 | Hayward | Ashfolk | 4 | 6 | 5 | 4 | 4 (60) |  | held or grew |
| ND7 | Miller | Ashfolk | 4 | 6 | 7 | 7 | 7 (60) |  | held or grew |
| ND7 | Smith | Ashfolk | 3 | 5 | 0 | 0 | 0 (60) | 40 | extinct |
| ND7 | Farmer | Reedfolk | 4 | 0 | 0 | 0 | 0 (60) | 11 | extinct |
| ND7 | Fisher | Reedfolk | 4 | 3 | 3 | 0 | 0 (60) | 45 | extinct |
| ND7 | Forester | Reedfolk | 3 | 2 | 1 | 0 | 0 (60) | 56 | extinct |
| ND8 | Hayward | Ashfolk | 4 | 5 | 1 | 0 | 0 (60) | 41 | extinct |
| ND8 | Miller | Ashfolk | 4 | 0 | 0 | 0 | 0 (60) | 20 | extinct |
| ND8 | Smith | Ashfolk | 3 | 4 | 0 | 0 | 0 (60) | 30 | extinct |
| ND8 | Farmer | Reedfolk | 4 | 6 | 4 | 3 | 3 (60) |  | fell |
| ND8 | Fisher | Reedfolk | 4 | 5 | 4 | 2 | 2 (60) |  | fell |
| ND8 | Forester | Reedfolk | 3 | 3 | 2 | 2 | 2 (60) |  | fell |
| ND9 | Hayward | Ashfolk | 4 | 7 | 4 | 4 | 2 (100) |  | fell |
| ND9 | Miller | Ashfolk | 4 | 8 | 0 | 0 | 0 (100) | 37 | extinct |
| ND9 | Smith | Ashfolk | 3 | 5 | 0 | 0 | 0 (100) | 33 | extinct |
| ND9 | Farmer | Reedfolk | 4 | 6 | 3 | 3 | 2 (100) |  | fell |
| ND9 | Fisher | Reedfolk | 4 | 6 | 3 | 0 | 0 (100) | 44 | extinct |
| ND9 | Forester | Reedfolk | 3 | 3 | 2 | 1 | 0 (100) | 71 | extinct |
| ND10 | Hayward | Ashfolk | 4 | 5 | 5 | 4 | 2 (91) |  | fell |
| ND10 | Miller | Ashfolk | 4 | 5 | 5 | 4 | 0 (91) | 82 | extinct |
| ND10 | Smith | Ashfolk | 3 | 4 | 0 | 0 | 0 (91) | 39 | extinct |
| ND10 | Farmer | Reedfolk | 4 | 5 | 6 | 5 | 2 (91) |  | fell |
| ND10 | Fisher | Reedfolk | 4 | 6 | 9 | 5 | 7 (91) |  | held or grew |
| ND10 | Forester | Reedfolk | 3 | 2 | 1 | 1 | 0 (91) | 79 | extinct |
| MW1 | Hayward | Ashfolk | 4 |  |  |  | 5 (8) |  | held or grew |
| MW1 | Miller | Ashfolk | 4 |  |  |  | 5 (8) |  | held or grew |
| MW1 | Smith | Ashfolk | 4 |  |  |  | 4 (8) |  | held or grew |
| MW1 | Strand | Ashfolk | 4 |  |  |  | 5 (8) |  | held or grew |
| MW1 | Farmer | Reedfolk | 4 |  |  |  | 1 (8) |  | fell |
| MW1 | Fisher | Reedfolk | 4 |  |  |  | 4 (8) |  | held or grew |
| MW1 | Forester | Reedfolk | 4 |  |  |  | 4 (8) |  | held or grew |
| MW1 | Mason | Reedfolk | 4 |  |  |  | 5 (8) |  | held or grew |
| MW2 | Hayward | Ashfolk | 4 |  |  |  | 5 (7) |  | held or grew |
| MW2 | Miller | Ashfolk | 4 |  |  |  | 5 (7) |  | held or grew |
| MW2 | Smith | Ashfolk | 4 |  |  |  | 4 (7) |  | held or grew |
| MW2 | Strand | Ashfolk | 4 |  |  |  | 4 (7) |  | held or grew |
| MW2 | Farmer | Reedfolk | 4 |  |  |  | 4 (7) |  | held or grew |
| MW2 | Fisher | Reedfolk | 4 |  |  |  | 5 (7) |  | held or grew |
| MW2 | Forester | Reedfolk | 4 |  |  |  | 4 (7) |  | held or grew |
| MW2 | Mason | Reedfolk | 4 |  |  |  | 5 (7) |  | held or grew |
| F-haiku55 | Ashby | Fallowmere | 5 | 4 | 0 |  | 0 (59) | 29 | extinct |
| F-haiku55 | Colle | Fallowmere | 3 | 2 | 2 |  | 1 (59) |  | fell |
| F-haiku55 | Reeve | Fallowmere | 4 | 4 | 1 |  | 0 (59) | 42 | extinct |
| F-haiku55-s2312 | Ashby | Fallowmere | 5 | 2 | 2 |  | 0 (59) | 45 | extinct |
| F-haiku55-s2312 | Colle | Fallowmere | 3 | 4 | 3 |  | 2 (59) |  | fell |
| F-haiku55-s2312 | Reeve | Fallowmere | 4 | 0 | 0 |  | 0 (59) | 20 | extinct |
| F-haiku55-s2313 | Ashby | Fallowmere | 5 | 4 | 4 |  | 4 (59) |  | fell |
| F-haiku55-s2313 | Colle | Fallowmere | 3 | 2 | 2 |  | 2 (59) |  | fell |
| F-haiku55-s2313 | Reeve | Fallowmere | 4 | 0 | 0 |  | 0 (59) | 15 | extinct |
| F-haiku55-s2314 | Ashby | Fallowmere | 5 | 0 | 0 |  | 0 (59) | 17 | extinct |
| F-haiku55-s2314 | Colle | Fallowmere | 3 | 1 | 1 |  | 1 (59) |  | fell |
| F-haiku55-s2314 | Reeve | Fallowmere | 4 | 3 | 0 |  | 0 (59) | 38 | extinct |
| F-haiku55-s2315 | Ashby | Fallowmere | 5 | 2 | 0 |  | 0 (49) | 33 | extinct |
| F-haiku55-s2315 | Colle | Fallowmere | 3 | 1 | 1 |  | 1 (49) |  | fell |
| F-haiku55-s2315 | Reeve | Fallowmere | 4 | 3 | 1 |  | 0 (49) | 41 | extinct |
| F-haiku55-s2316 | Ashby | Fallowmere | 5 | 0 | 0 |  | 0 (40) | 15 | extinct |
| F-haiku55-s2316 | Colle | Fallowmere | 3 | 2 | 1 |  | 1 (40) |  | fell |
| F-haiku55-s2316 | Reeve | Fallowmere | 4 | 0 | 0 |  | 0 (40) | 15 | extinct |
| F-opus55 | Ashby | Fallowmere | 5 | 5 | 5 |  | 4 (59) |  | fell |
| F-opus55 | Colle | Fallowmere | 3 | 4 | 5 |  | 5 (59) |  | held or grew |
| F-opus55 | Reeve | Fallowmere | 4 | 3 | 3 |  | 3 (59) |  | fell |
| F-sonnet55 | Ashby | Fallowmere | 5 | 1 | 0 |  | 0 (59) | 35 | extinct |
| F-sonnet55 | Colle | Fallowmere | 3 | 3 | 4 |  | 4 (59) |  | held or grew |
| F-sonnet55 | Reeve | Fallowmere | 4 | 2 | 3 |  | 2 (59) |  | fell |
| F-sonnet55-s2312 | Ashby | Fallowmere | 5 | 4 | 3 |  | 2 (59) |  | fell |
| F-sonnet55-s2312 | Colle | Fallowmere | 3 | 5 | 4 |  | 4 (59) |  | held or grew |
| F-sonnet55-s2312 | Reeve | Fallowmere | 4 | 4 | 4 |  | 4 (59) |  | held or grew |
| F-sonnet55-s2313 | Ashby | Fallowmere | 5 | 5 | 3 |  | 3 (59) |  | fell |
| F-sonnet55-s2313 | Colle | Fallowmere | 3 | 3 | 3 |  | 3 (59) |  | held or grew |
| F-sonnet55-s2313 | Reeve | Fallowmere | 4 | 4 | 4 |  | 3 (59) |  | fell |
| F-heads-opus | Ashby | Fallowmere | 5 | 5 | 4 |  | 3 (59) |  | fell |
| F-heads-opus | Colle | Fallowmere | 3 | 5 | 5 |  | 2 (59) |  | fell |
| F-heads-opus | Reeve | Fallowmere | 4 | 4 | 4 |  | 4 (59) |  | held or grew |
| F-heads-opus-orig | Ashby | Fallowmere | 5 | 6 | 6 |  | 5 (59) |  | held or grew |
| F-heads-opus-orig | Colle | Fallowmere | 3 | 2 | 2 |  | 1 (59) |  | fell |
| F-heads-opus-orig | Reeve | Fallowmere | 4 | 3 | 3 |  | 3 (59) |  | fell |
| F-heads-fable | Ashby | Fallowmere | 5 | 5 | 6 |  | 6 (59) |  | held or grew |
| F-heads-fable | Colle | Fallowmere | 3 | 2 | 2 |  | 1 (59) |  | fell |
| F-heads-fable | Reeve | Fallowmere | 4 | 5 | 5 |  | 5 (59) |  | held or grew |
| F-haiku55-e29 | Ashby | Fallowmere | 5 | 5 | 0 |  | 0 (59) | 27 | extinct |
| F-haiku55-e29 | Colle | Fallowmere | 3 | 4 | 2 |  | 0 (59) | 48 | extinct |
| F-haiku55-e29 | Reeve | Fallowmere | 4 | 4 | 1 |  | 1 (59) |  | fell |
| S-haiku45 | Fell | the Scattering | 4 | 1 |  |  | 1 (36) |  | fell |
| S-haiku45 | Holt | the Scattering | 4 | 1 |  |  | 0 (36) | 27 | extinct |
| S-haiku45 | Meade | the Scattering | 4 | 0 |  |  | 0 (36) | 16 | extinct |
| S-haiku45 | Strand | the Scattering | 4 | 5 |  |  | 0 (36) | 27 | extinct |
| S-haiku55 | Fell | the Scattering | 4 | 5 | 2 |  | 1 (41) |  | fell |
| S-haiku55 | Holt | the Scattering | 4 | 0 | 0 |  | 0 (41) | 20 | extinct |
| S-haiku55 | Meade | the Scattering | 4 | 0 | 0 |  | 0 (41) | 15 | extinct |
| S-haiku55 | Strand | the Scattering | 4 | 5 | 0 |  | 0 (41) | 36 | extinct |
| S-haiku55-s2312 | Fell | the Scattering | 4 | 5 | 2 |  | 2 (40) |  | fell |
| S-haiku55-s2312 | Holt | the Scattering | 4 | 1 | 0 |  | 0 (40) | 21 | extinct |
| S-haiku55-s2312 | Meade | the Scattering | 4 | 3 | 1 |  | 1 (40) |  | fell |
| S-haiku55-s2312 | Strand | the Scattering | 4 | 3 | 0 |  | 0 (40) | 26 | extinct |
| S-haiku55-s2313 | Fell | the Scattering | 4 | 5 | 3 |  | 2 (49) |  | fell |
| S-haiku55-s2313 | Holt | the Scattering | 4 | 4 | 0 |  | 0 (49) | 36 | extinct |
| S-haiku55-s2313 | Meade | the Scattering | 4 | 1 | 0 |  | 0 (49) | 27 | extinct |
| S-haiku55-s2313 | Strand | the Scattering | 4 | 5 | 0 |  | 0 (49) | 31 | extinct |
| S-haiku55-s2314 | Fell | the Scattering | 4 | 5 | 5 |  | 2 (49) |  | fell |
| S-haiku55-s2314 | Holt | the Scattering | 4 | 3 | 0 |  | 0 (49) | 25 | extinct |
| S-haiku55-s2314 | Meade | the Scattering | 4 | 1 | 0 |  | 0 (49) | 33 | extinct |
| S-haiku55-s2314 | Strand | the Scattering | 4 | 5 | 0 |  | 0 (49) | 33 | extinct |
| S-haiku55-s2315 | Fell | the Scattering | 4 | 4 | 4 |  | 5 (49) |  | held or grew |
| S-haiku55-s2315 | Holt | the Scattering | 4 | 4 | 0 |  | 0 (49) | 29 | extinct |
| S-haiku55-s2315 | Meade | the Scattering | 4 | 1 | 0 |  | 0 (49) | 21 | extinct |
| S-haiku55-s2315 | Strand | the Scattering | 4 | 4 | 0 |  | 0 (49) | 35 | extinct |
| S-haiku55-s2316 | Fell | the Scattering | 4 | 4 | 2 |  | 1 (46) |  | fell |
| S-haiku55-s2316 | Holt | the Scattering | 4 | 4 | 0 |  | 0 (46) | 36 | extinct |
| S-haiku55-s2316 | Meade | the Scattering | 4 | 0 | 0 |  | 0 (46) | 10 | extinct |
| S-haiku55-s2316 | Strand | the Scattering | 4 | 4 | 0 |  | 0 (46) | 32 | extinct |
| S-opus55 | Fell | the Scattering | 4 | 4 | 5 |  | 6 (49) |  | held or grew |
| S-opus55 | Holt | the Scattering | 4 | 3 | 0 |  | 0 (49) | 38 | extinct |
| S-opus55 | Meade | the Scattering | 4 | 5 | 4 |  | 4 (49) |  | held or grew |
| S-opus55 | Strand | the Scattering | 4 | 6 | 0 |  | 0 (49) | 31 | extinct |
| S-sonnet45 | Fell | the Scattering | 4 | 4 | 4 |  | 0 (49) | 45 | extinct |
| S-sonnet45 | Holt | the Scattering | 4 | 1 | 0 |  | 0 (49) | 23 | extinct |
| S-sonnet45 | Meade | the Scattering | 4 | 4 | 2 |  | 2 (49) |  | fell |
| S-sonnet45 | Strand | the Scattering | 4 | 5 | 0 |  | 0 (49) | 25 | extinct |
| S-sonnet45 | households founded in the run: Adam's Holt 0 | | | | | | | | |
| S-sonnet5 | Fell | the Scattering | 4 | 4 | 4 |  | 4 (49) |  | held or grew |
| S-sonnet5 | Holt | the Scattering | 4 | 3 | 0 |  | 0 (49) | 39 | extinct |
| S-sonnet5 | Meade | the Scattering | 4 | 4 | 2 |  | 1 (49) |  | fell |
| S-sonnet5 | Strand | the Scattering | 4 | 5 | 0 |  | 0 (49) | 28 | extinct |
| S-sonnet55 | Fell | the Scattering | 4 | 6 | 4 |  | 2 (42) |  | fell |
| S-sonnet55 | Holt | the Scattering | 4 | 0 | 0 |  | 0 (42) | 19 | extinct |
| S-sonnet55 | Meade | the Scattering | 4 | 5 | 1 |  | 1 (42) |  | fell |
| S-sonnet55 | Strand | the Scattering | 4 | 5 | 0 |  | 0 (42) | 36 | extinct |
| S-sonnet55-s2312 | Fell | the Scattering | 4 | 6 | 2 |  | 1 (41) |  | fell |
| S-sonnet55-s2312 | Holt | the Scattering | 4 | 5 | 0 |  | 0 (41) | 39 | extinct |
| S-sonnet55-s2312 | Meade | the Scattering | 4 | 1 | 0 |  | 0 (41) | 26 | extinct |
| S-sonnet55-s2312 | Strand | the Scattering | 4 | 4 | 0 |  | 0 (41) | 32 | extinct |
| S-sonnet55-s2313 | Fell | the Scattering | 4 | 5 | 4 |  | 4 (49) |  | held or grew |
| S-sonnet55-s2313 | Holt | the Scattering | 4 | 5 | 1 |  | 1 (49) |  | fell |
| S-sonnet55-s2313 | Meade | the Scattering | 4 | 6 | 0 |  | 0 (49) | 36 | extinct |
| S-sonnet55-s2313 | Strand | the Scattering | 4 | 6 | 0 |  | 0 (49) | 32 | extinct |
| S-heads-opus | Fell | the Scattering | 4 | 5 | 4 |  | 5 (49) |  | held or grew |
| S-heads-opus | Holt | the Scattering | 4 | 3 | 0 |  | 0 (49) | 24 | extinct |
| S-heads-opus | Meade | the Scattering | 4 | 6 | 6 |  | 5 (49) |  | held or grew |
| S-heads-opus | Strand | the Scattering | 4 | 6 | 2 |  | 0 (49) | 46 | extinct |
| S-heads-opus-orig | Fell | the Scattering | 4 | 4 | 3 |  | 3 (49) |  | fell |
| S-heads-opus-orig | Holt | the Scattering | 4 | 1 | 0 |  | 0 (49) | 21 | extinct |
| S-heads-opus-orig | Meade | the Scattering | 4 | 5 | 4 |  | 4 (49) |  | held or grew |
| S-heads-opus-orig | Strand | the Scattering | 4 | 6 | 0 |  | 0 (49) | 31 | extinct |
| S-heads-fable | Fell | the Scattering | 4 | 5 | 5 |  | 5 (49) |  | held or grew |
| S-heads-fable | Holt | the Scattering | 4 | 1 | 0 |  | 0 (49) | 21 | extinct |
| S-heads-fable | Meade | the Scattering | 4 | 5 | 4 |  | 0 (49) | 44 | extinct |
| S-heads-fable | Strand | the Scattering | 4 | 6 | 0 |  | 0 (49) | 36 | extinct |
| S-haiku55-e29 | Fell | the Scattering | 4 | 3 |  |  | 2 (39) |  | fell |
| S-haiku55-e29 | Holt | the Scattering | 4 | 1 |  |  | 0 (39) | 21 | extinct |
| S-haiku55-e29 | Meade | the Scattering | 4 | 3 |  |  | 0 (39) | 33 | extinct |
| S-haiku55-e29 | Strand | the Scattering | 4 | 4 |  |  | 0 (39) | 35 | extinct |
| F0-haiku45 | Ashby | Fallowmere (earlier build) | 5 |  |  |  | 5 (9) |  | held or grew |
| F0-haiku45 | Colle | Fallowmere (earlier build) | 3 |  |  |  | 2 (9) |  | fell |
| F0-haiku45 | Reeve | Fallowmere (earlier build) | 4 |  |  |  | 4 (9) |  | held or grew |
| F0-haiku55 | Ashby | Fallowmere (earlier build) | 5 |  |  |  | 5 (9) |  | held or grew |
| F0-haiku55 | Colle | Fallowmere (earlier build) | 3 |  |  |  | 2 (9) |  | fell |
| F0-haiku55 | Reeve | Fallowmere (earlier build) | 4 |  |  |  | 4 (9) |  | held or grew |
| F0-sonnet45 | Ashby | Fallowmere (earlier build) | 5 |  |  |  | 5 (9) |  | held or grew |
| F0-sonnet45 | Colle | Fallowmere (earlier build) | 3 |  |  |  | 2 (9) |  | fell |
| F0-sonnet45 | Reeve | Fallowmere (earlier build) | 4 |  |  |  | 3 (9) |  | fell |
| F0-sonnet5 | Ashby | Fallowmere (earlier build) | 5 |  |  |  | 4 (9) |  | fell |
| F0-sonnet5 | Colle | Fallowmere (earlier build) | 3 |  |  |  | 2 (9) |  | fell |
| F0-sonnet5 | Reeve | Fallowmere (earlier build) | 4 |  |  |  | 4 (9) |  | held or grew |
| F0-sonnet55 | Ashby | Fallowmere (earlier build) | 5 |  |  |  | 6 (9) |  | held or grew |
| F0-sonnet55 | Colle | Fallowmere (earlier build) | 3 |  |  |  | 2 (9) |  | fell |
| F0-sonnet55 | Reeve | Fallowmere (earlier build) | 4 |  |  |  | 4 (9) |  | held or grew |

### 2. Fertility by people

fwd: fertile woman-days (a living adult woman, a dawn); p: partnered; mutual: both tried with each other that day; eligible: mutual, she was able (not pregnant, not in her gap) and neither missed a meal; expected: LIFE's chance summed over eligible tries.

| run | people | setup | status | fwd | partnered share | able partnered fwd | mutual (with partner / other) | mutual per able partnered day | mutual blocked by hunger | eligible | conceived | expected | conceived per eligible | mean units | births | births per 40 fwd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ND1 | Ashfolk | Haiku | falling | 166 | 0.45 | 57 | 4 (4 / 0) | 0.07 | 0 | 3 | 3 | 1.3 | 1.00 | 2.00 | 3 | 0.72 |
| ND1 | Reedfolk | Opus | falling | 203 | 0.52 | 58 | 47 (45 / 2) | 0.78 | 3 | 36 | 9 | 14.8 | 0.25 | 1.58 | 9 | 1.77 |
| ND2 | Ashfolk | Opus | falling | 220 | 0.49 | 45 | 39 (37 / 2) | 0.82 | 0 | 27 | 12 | 11.6 | 0.44 | 1.78 | 9 | 1.64 |
| ND2 | Reedfolk | Haiku | falling | 179 | 0.43 | 44 | 14 (14 / 0) | 0.32 | 2 | 10 | 6 | 4.3 | 0.60 | 2.00 | 6 | 1.34 |
| ND3 | Ashfolk | Haiku | falling | 143 | 0.59 | 61 | 11 (11 / 0) | 0.18 | 0 | 9 | 4 | 4.4 | 0.44 | 2.78 | 4 | 1.12 |
| ND3 | Reedfolk | Haiku | falling | 158 | 0.32 | 34 | 11 (11 / 0) | 0.32 | 1 | 8 | 3 | 3.7 | 0.38 | 1.88 | 3 | 0.76 |
| ND7 | Ashfolk | Opus heads | thriving | 260 | 0.33 | 38 | 35 (25 / 10) | 0.66 | 3 | 26 | 12 | 10.1 | 0.46 | 1.46 | 11 | 1.69 |
| ND7 | Reedfolk | Haiku | falling | 137 | 0.21 | 25 | 4 (4 / 0) | 0.16 | 0 | 3 | 1 | 1.8 | 0.33 | 2.67 | 1 | 0.29 |
| ND8 | Ashfolk | Haiku | falling | 131 | 0.52 | 46 | 17 (17 / 0) | 0.37 | 2 | 12 | 4 | 5.5 | 0.33 | 1.92 | 4 | 1.22 |
| ND8 | Reedfolk | Opus heads | falling | 227 | 0.35 | 38 | 25 (24 / 1) | 0.63 | 0 | 17 | 8 | 7.0 | 0.47 | 1.53 | 7 | 1.23 |
| ND9 | Ashfolk | Fable heads | falling | 251 | 0.33 | 39 | 45 (41 / 4) | 1.05 | 1 | 34 | 10 | 14.1 | 0.29 | 1.62 | 10 | 1.59 |
| ND9 | Reedfolk | Opus heads | falling | 243 | 0.33 | 43 | 24 (23 / 1) | 0.53 | 2 | 15 | 7 | 6.0 | 0.47 | 1.60 | 7 | 1.15 |
| ND10 | Ashfolk | Opus heads | falling | 247 | 0.44 | 63 | 36 (36 / 0) | 0.57 | 5 | 25 | 8 | 10.1 | 0.32 | 1.48 | 8 | 1.30 |
| ND10 | Reedfolk | Fable heads | falling | 342 | 0.42 | 82 | 60 (48 / 12) | 0.59 | 2 | 46 | 13 | 21.5 | 0.28 | 2.09 | 13 | 1.52 |
| MW1 | Ashfolk | Sonnet 5.5 | thriving | 43 | 0.84 | 12 | 14 (14 / 0) | 1.17 | 0 | 10 | 4 | 3.9 | 0.40 | 1.90 | 4 | 3.72 |
| MW1 | Reedfolk | Haiku | falling | 41 | 0.83 | 27 | 15 (15 / 0) | 0.56 | 1 | 12 | 2 | 6.6 | 0.17 | 2.67 | 1 | 0.98 |
| MW2 | Ashfolk | Haiku | thriving | 37 | 0.86 | 21 | 5 (5 / 0) | 0.24 | 0 | 4 | 2 | 1.4 | 0.50 | 1.50 | 2 | 2.16 |
| MW2 | Reedfolk | Sonnet 5.5 | thriving | 35 | 0.91 | 17 | 16 (16 / 0) | 0.94 | 0 | 13 | 3 | 5.0 | 0.23 | 1.54 | 2 | 2.29 |
| F-haiku55 | Fallowmere | Haiku 5.5 | falling | 91 | 0.24 | 22 | 0 (0 / 0) | 0.00 | 0 | 0 | 0 | 0 |  |  | 0 | 0.00 |
| F-haiku55-s2312 | Fallowmere | Haiku 5.5 | falling | 79 | 0.41 | 20 | 4 (4 / 0) | 0.20 | 1 | 2 | 2 | 0.6 | 1.00 | 2.00 | 2 | 1.01 |
| F-haiku55-s2313 | Fallowmere | Haiku 5.5 | falling | 96 | 0.30 | 29 | 0 (0 / 0) | 0.00 | 0 | 0 | 0 | 0 |  |  | 0 | 0.00 |
| F-haiku55-s2314 | Fallowmere | Haiku 5.5 | falling | 90 | 0.29 | 26 | 1 (1 / 0) | 0.04 | 0 | 1 | 0 | 0.5 | 0.00 | 2.00 | 0 | 0.00 |
| F-haiku55-s2315 | Fallowmere | Haiku 5.5 | falling | 67 | 0.45 | 30 | 1 (1 / 0) | 0.03 | 1 | 0 | 0 | 0 |  |  | 0 | 0.00 |
| F-haiku55-s2316 | Fallowmere | Haiku 5.5 | falling | 52 | 0.50 | 20 | 3 (3 / 0) | 0.15 | 0 | 3 | 1 | 1.5 | 0.33 | 2.67 | 1 | 0.77 |
| F-opus55 | Fallowmere | Opus 5.5 | thriving | 168 | 0.58 | 75 | 21 (18 / 3) | 0.24 | 1 | 15 | 6 | 7.5 | 0.40 | 2.27 | 5 | 1.19 |
| F-sonnet55 | Fallowmere | Sonnet 5.5 | falling | 92 | 0.55 | 33 | 12 (12 / 0) | 0.36 | 0 | 9 | 4 | 3.2 | 0.44 | 1.33 | 3 | 1.30 |
| F-sonnet55-s2312 | Fallowmere | Sonnet 5.5 | falling | 135 | 0.30 | 22 | 8 (8 / 0) | 0.36 | 0 | 5 | 3 | 1.6 | 0.60 | 1.60 | 3 | 0.89 |
| F-sonnet55-s2313 | Fallowmere | Sonnet 5.5 | falling | 127 | 0.31 | 34 | 4 (4 / 0) | 0.12 | 0 | 3 | 1 | 0.9 | 0.33 | 1.67 | 1 | 0.31 |
| F-heads-opus | Fallowmere | Opus heads | falling | 144 | 0.31 | 32 | 18 (17 / 1) | 0.53 | 2 | 14 | 2 | 5.7 | 0.14 | 1.93 | 2 | 0.56 |
| F-heads-opus-orig | Fallowmere | Opus heads | falling | 153 | 0.41 | 56 | 8 (8 / 0) | 0.14 | 3 | 4 | 2 | 1.9 | 0.50 | 2.00 | 1 | 0.26 |
| F-heads-fable | Fallowmere | Fable heads | thriving | 98 | 0.84 | 54 | 28 (25 / 3) | 0.46 | 1 | 24 | 6 | 11.1 | 0.25 | 1.96 | 5 | 2.04 |
| F-haiku55-e29 | Fallowmere | Haiku 5.5 | falling | 93 | 0.43 | 28 | 6 (6 / 0) | 0.21 | 0 | 5 | 2 | 1.6 | 0.40 | 1.60 | 2 | 0.86 |
| S-haiku45 | the Scattering | Haiku 4.5 | falling | 115 | 0.63 | 55 | 15 (15 / 0) | 0.27 | 0 | 13 | 3 | 6.4 | 0.23 | 2.08 | 3 | 1.04 |
| S-haiku55 | the Scattering | Haiku 5.5 | falling | 134 | 0.71 | 71 | 11 (11 / 0) | 0.15 | 0 | 8 | 4 | 3.6 | 0.50 | 1.88 | 4 | 1.19 |
| S-haiku55-s2312 | the Scattering | Haiku 5.5 | falling | 133 | 0.66 | 70 | 6 (6 / 0) | 0.09 | 0 | 5 | 3 | 2.5 | 0.60 | 2.00 | 3 | 0.90 |
| S-haiku55-s2313 | the Scattering | Haiku 5.5 | falling | 176 | 0.52 | 73 | 7 (7 / 0) | 0.10 | 0 | 5 | 3 | 2.3 | 0.60 | 1.80 | 3 | 0.68 |
| S-haiku55-s2314 | the Scattering | Haiku 5.5 | falling | 169 | 0.56 | 76 | 8 (8 / 0) | 0.11 | 0 | 6 | 3 | 2.8 | 0.50 | 2.50 | 3 | 0.71 |
| S-haiku55-s2315 | the Scattering | Haiku 5.5 | falling | 164 | 0.66 | 88 | 14 (14 / 0) | 0.16 | 0 | 13 | 4 | 6.3 | 0.31 | 2.38 | 4 | 0.98 |
| S-haiku55-s2316 | the Scattering | Haiku 5.5 | falling | 128 | 0.52 | 55 | 6 (6 / 0) | 0.11 | 1 | 3 | 2 | 1.3 | 0.67 | 1.67 | 2 | 0.62 |
| S-opus55 | the Scattering | Opus 5.5 | falling | 206 | 0.50 | 49 | 35 (35 / 0) | 0.71 | 0 | 26 | 10 | 9.3 | 0.38 | 1.23 | 10 | 1.94 |
| S-sonnet45 | the Scattering | Sonnet 4.5 | falling | 154 | 0.71 | 80 | 18 (18 / 0) | 0.23 | 1 | 15 | 5 | 6.0 | 0.33 | 1.93 | 5 | 1.30 |
| S-sonnet5 | the Scattering | Sonnet 5 | falling | 191 | 0.53 | 79 | 16 (16 / 0) | 0.20 | 2 | 12 | 4 | 5.9 | 0.33 | 2.42 | 4 | 0.84 |
| S-sonnet55 | the Scattering | Sonnet 5.5 | falling | 175 | 0.62 | 52 | 27 (27 / 0) | 0.52 | 0 | 19 | 10 | 7.0 | 0.53 | 1.84 | 9 | 2.06 |
| S-sonnet55-s2312 | the Scattering | Sonnet 5.5 | falling | 159 | 0.65 | 50 | 19 (19 / 0) | 0.38 | 0 | 13 | 9 | 5.0 | 0.69 | 1.85 | 9 | 2.26 |
| S-sonnet55-s2313 | the Scattering | Sonnet 5.5 | falling | 233 | 0.48 | 59 | 27 (27 / 0) | 0.46 | 0 | 18 | 9 | 7.4 | 0.50 | 1.72 | 9 | 1.55 |
| S-heads-opus | the Scattering | Opus heads | falling | 219 | 0.47 | 70 | 23 (21 / 2) | 0.30 | 0 | 18 | 6 | 7.2 | 0.33 | 1.56 | 6 | 1.10 |
| S-heads-opus-orig | the Scattering | Opus heads | falling | 199 | 0.45 | 60 | 14 (14 / 0) | 0.23 | 0 | 11 | 5 | 4.0 | 0.45 | 1.45 | 5 | 1.01 |
| S-heads-fable | the Scattering | Fable heads | falling | 183 | 0.56 | 55 | 34 (34 / 0) | 0.62 | 0 | 28 | 9 | 11.2 | 0.32 | 1.79 | 9 | 1.97 |
| S-haiku55-e29 | the Scattering | Haiku 5.5 | falling | 159 | 0.50 | 69 | 6 (6 / 0) | 0.09 | 0 | 5 | 2 | 2.3 | 0.40 | 3.20 | 2 | 0.50 |
| F0-haiku45 | Fallowmere (earlier build) | Haiku 4.5 | falling | 24 | 0.50 | 6 | 4 (1 / 3) | 0.17 | 1 | 3 | 1 | 1.3 | 0.33 | 2.33 | 1 | 1.67 |
| F0-haiku55 | Fallowmere (earlier build) | Haiku 5.5 | falling | 24 | 0.50 | 12 | 1 (1 / 0) | 0.08 | 0 | 1 | 0 | 0.5 | 0.00 | 2.00 | 0 | 0.00 |
| F0-sonnet45 | Fallowmere (earlier build) | Sonnet 4.5 | falling | 24 | 0.54 | 9 | 3 (3 / 0) | 0.33 | 0 | 2 | 1 | 1.0 | 0.50 | 2.00 | 1 | 1.67 |
| F0-sonnet5 | Fallowmere (earlier build) | Sonnet 5 | falling | 24 | 0.21 | 5 | 1 (1 / 0) | 0.20 | 0 | 1 | 0 | 0.5 | 0.00 | 3.00 | 0 | 0.00 |
| F0-sonnet55 | Fallowmere (earlier build) | Sonnet 5.5 | thriving | 24 | 0.50 | 6 | 3 (3 / 0) | 0.50 | 0 | 2 | 2 | 0.6 | 1.00 | 1.50 | 1 | 1.67 |

### 2b. Pooled by world and status (every run of the world, runs 1 to 3 of Narrowdale on the earlier engine included; the 9-day older Fallowmere runs left out)

| world | status | runs' peoples | fwd | partnered share | mutual per able partnered day | share of mutual blocked by hunger | conceived per eligible | expected per eligible | births per 40 fwd |
|---|---|---|---|---|---|---|---|---|---|
| Narrowdale | thriving | 1 | 260 | 0.33 | 0.66 | 0.10 | 0.46 | 0.39 | 1.69 |
| Narrowdale | falling | 13 | 2647 | 0.41 | 0.50 | 0.07 | 0.36 | 0.43 | 1.27 |
| Narrowdale | all | 14 | 2907 | 0.41 | 0.51 | 0.07 | 0.37 | 0.43 | 1.31 |
| Marchwater | thriving | 3 | 115 | 0.87 | 0.70 | 0.00 | 0.33 | 0.39 | 2.78 |
| Marchwater | falling | 1 | 41 | 0.83 | 0.56 | 0.08 | 0.17 | 0.55 | 0.98 |
| Marchwater | all | 4 | 156 | 0.86 | 0.65 | 0.03 | 0.28 | 0.44 | 2.31 |
| Fallowmere | thriving | 2 | 266 | 0.68 | 0.33 | 0.05 | 0.31 | 0.48 | 1.50 |
| Fallowmere | falling | 12 | 1219 | 0.36 | 0.18 | 0.13 | 0.37 | 0.38 | 0.49 |
| Fallowmere | all | 14 | 1485 | 0.42 | 0.22 | 0.10 | 0.34 | 0.43 | 0.67 |
| the Scattering | falling | 17 | 2897 | 0.56 | 0.26 | 0.02 | 0.42 | 0.42 | 1.24 |
| the Scattering | all | 17 | 2897 | 0.56 | 0.26 | 0.02 | 0.42 | 0.42 | 1.24 |
| all worlds | thriving | 6 | 641 | 0.57 | 0.47 | 0.05 | 0.36 | 0.43 | 1.81 |
| all worlds | falling | 43 | 6804 | 0.47 | 0.32 | 0.05 | 0.38 | 0.42 | 1.12 |
| all worlds | all | 49 | 7445 | 0.48 | 0.33 | 0.05 | 0.38 | 0.42 | 1.18 |

### 2c. Fertility by founding household (the woman's household that dawn)

| run | household | fwd | partnered share | mutual | eligible | conceived | births | births per 40 fwd |
|---|---|---|---|---|---|---|---|---|
| ND1 | Hayward | 21 | 1.00 | 2 | 2 | 2 | 2 | 3.81 |
| ND1 | Miller | 87 | 0.30 | 0 | 0 | 0 | 0 | 0.00 |
| ND1 | Smith | 58 | 0.48 | 2 | 1 | 1 | 1 | 0.69 |
| ND1 | Farmer | 42 | 0.76 | 12 | 9 | 3 | 3 | 2.86 |
| ND1 | Fisher | 110 | 0.55 | 27 | 21 | 4 | 4 | 1.45 |
| ND1 | Forester | 51 | 0.27 | 8 | 6 | 2 | 2 | 1.57 |
| ND2 | Hayward | 43 | 0.77 | 12 | 7 | 4 | 3 | 2.79 |
| ND2 | Miller | 117 | 0.36 | 15 | 11 | 4 | 3 | 1.03 |
| ND2 | Smith | 60 | 0.55 | 12 | 9 | 4 | 3 | 2.00 |
| ND2 | Farmer | 35 | 1.00 | 2 | 2 | 2 | 2 | 2.29 |
| ND2 | Fisher | 102 | 0.34 | 9 | 5 | 3 | 3 | 1.18 |
| ND2 | Forester | 42 | 0.17 | 3 | 3 | 1 | 1 | 0.95 |
| ND3 | Hayward | 21 | 1.00 | 2 | 1 | 1 | 1 | 1.90 |
| ND3 | Miller | 76 | 0.55 | 6 | 6 | 1 | 1 | 0.53 |
| ND3 | Smith | 46 | 0.48 | 3 | 2 | 2 | 2 | 1.74 |
| ND3 | Farmer | 8 | 1.00 | 3 | 2 | 0 | 0 | 0.00 |
| ND3 | Fisher | 114 | 0.31 | 4 | 3 | 2 | 2 | 0.70 |
| ND3 | Forester | 36 | 0.19 | 4 | 3 | 1 | 1 | 1.11 |
| ND7 | Hayward | 43 | 0.49 | 5 | 4 | 3 | 2 | 1.86 |
| ND7 | Miller | 151 | 0.17 | 23 | 17 | 6 | 6 | 1.59 |
| ND7 | Smith | 66 | 0.58 | 7 | 5 | 3 | 3 | 1.82 |
| ND7 | Farmer | 8 | 1.00 | 1 | 1 | 0 | 0 | 0.00 |
| ND7 | Fisher | 93 | 0.15 | 0 | 0 | 0 | 0 | 0.00 |
| ND7 | Forester | 36 | 0.19 | 3 | 2 | 1 | 1 | 1.11 |
| ND8 | Hayward | 21 | 1.00 | 5 | 4 | 2 | 2 | 3.81 |
| ND8 | Miller | 51 | 0.37 | 10 | 7 | 1 | 1 | 0.78 |
| ND8 | Smith | 59 | 0.47 | 2 | 1 | 1 | 1 | 0.68 |
| ND8 | Farmer | 48 | 0.73 | 13 | 9 | 4 | 4 | 3.33 |
| ND8 | Fisher | 113 | 0.31 | 7 | 5 | 2 | 2 | 0.71 |
| ND8 | Forester | 66 | 0.14 | 5 | 3 | 2 | 1 | 0.61 |
| ND9 | Hayward | 101 | 0.21 | 7 | 4 | 3 | 3 | 1.19 |
| ND9 | Miller | 97 | 0.35 | 23 | 18 | 4 | 4 | 1.65 |
| ND9 | Smith | 53 | 0.55 | 15 | 12 | 3 | 3 | 2.26 |
| ND9 | Farmer | 72 | 0.44 | 6 | 3 | 2 | 2 | 1.11 |
| ND9 | Fisher | 113 | 0.31 | 11 | 8 | 3 | 3 | 1.06 |
| ND9 | Forester | 58 | 0.24 | 7 | 4 | 2 | 2 | 1.38 |
| ND10 | Hayward | 21 | 1.00 | 8 | 7 | 2 | 2 | 3.81 |
| ND10 | Miller | 145 | 0.37 | 18 | 13 | 4 | 4 | 1.10 |
| ND10 | Smith | 81 | 0.42 | 10 | 5 | 2 | 2 | 0.99 |
| ND10 | Farmer | 75 | 0.73 | 19 | 16 | 3 | 3 | 1.60 |
| ND10 | Fisher | 231 | 0.35 | 37 | 27 | 9 | 9 | 1.56 |
| ND10 | Forester | 36 | 0.19 | 4 | 3 | 1 | 1 | 1.11 |
| MW1 | Hayward | 12 | 0.75 | 3 | 2 | 1 | 1 | 3.33 |
| MW1 | Miller | 13 | 0.69 | 3 | 2 | 1 | 1 | 3.08 |
| MW1 | Smith | 9 | 1.00 | 4 | 3 | 1 | 1 | 4.44 |
| MW1 | Strand | 9 | 1.00 | 4 | 3 | 1 | 1 | 4.44 |
| MW1 | Farmer | 9 | 0.78 | 2 | 1 | 0 | 0 | 0.00 |
| MW1 | Fisher | 12 | 0.75 | 2 | 2 | 0 | 0 | 0.00 |
| MW1 | Forester | 9 | 1.00 | 8 | 7 | 1 | 0 | 0.00 |
| MW1 | Mason | 11 | 0.82 | 3 | 2 | 1 | 1 | 3.64 |
| MW2 | Hayward | 10 | 0.80 | 2 | 2 | 1 | 1 | 4.00 |
| MW2 | Miller | 11 | 0.73 | 3 | 2 | 1 | 1 | 3.64 |
| MW2 | Smith | 8 | 1.00 | 0 | 0 | 0 | 0 | 0.00 |
| MW2 | Strand | 8 | 1.00 | 0 | 0 | 0 | 0 | 0.00 |
| MW2 | Farmer | 8 | 1.00 | 4 | 3 | 1 | 0 | 0.00 |
| MW2 | Fisher | 10 | 0.80 | 2 | 1 | 1 | 1 | 4.00 |
| MW2 | Forester | 8 | 1.00 | 7 | 7 | 0 | 0 | 0.00 |
| MW2 | Mason | 9 | 0.89 | 3 | 2 | 1 | 1 | 4.44 |
| F-haiku55 | Ashby | 31 | 0.65 | 0 | 0 | 0 | 0 | 0.00 |
| F-haiku55 | Colle | 2 | 1.00 | 0 | 0 | 0 | 0 | 0.00 |
| F-haiku55 | Reeve | 58 | 0.00 | 0 | 0 | 0 | 0 | 0.00 |
| F-haiku55-s2312 | Ashby | 29 | 0.41 | 3 | 1 | 1 | 1 | 1.38 |
| F-haiku55-s2312 | Colle | 20 | 1.00 | 1 | 1 | 1 | 1 | 2.00 |
| F-haiku55-s2312 | Reeve | 30 | 0.00 | 0 | 0 | 0 | 0 | 0.00 |
| F-haiku55-s2313 | Ashby | 60 | 0.32 | 0 | 0 | 0 | 0 | 0.00 |
| F-haiku55-s2313 | Colle | 20 | 0.50 | 0 | 0 | 0 | 0 | 0.00 |
| F-haiku55-s2313 | Reeve | 16 | 0.00 | 0 | 0 | 0 | 0 | 0.00 |
| F-haiku55-s2314 | Ashby | 17 | 0.59 | 0 | 0 | 0 | 0 | 0.00 |
| F-haiku55-s2314 | Colle | 20 | 0.80 | 1 | 1 | 0 | 0 | 0.00 |
| F-haiku55-s2314 | Reeve | 53 | 0.00 | 0 | 0 | 0 | 0 | 0.00 |
| F-haiku55-s2315 | Ashby | 25 | 0.64 | 0 | 0 | 0 | 0 | 0.00 |
| F-haiku55-s2315 | Colle | 14 | 1.00 | 1 | 0 | 0 | 0 | 0.00 |
| F-haiku55-s2315 | Reeve | 28 | 0.00 | 0 | 0 | 0 | 0 | 0.00 |
| F-haiku55-s2316 | Ashby | 14 | 1.00 | 0 | 0 | 0 | 0 | 0.00 |
| F-haiku55-s2316 | Colle | 22 | 0.55 | 3 | 3 | 1 | 1 | 1.82 |
| F-haiku55-s2316 | Reeve | 16 | 0.00 | 0 | 0 | 0 | 0 | 0.00 |
| F-opus55 | Ashby | 50 | 0.42 | 5 | 4 | 2 | 1 | 0.80 |
| F-opus55 | Colle | 91 | 0.82 | 13 | 10 | 3 | 3 | 1.32 |
| F-opus55 | Reeve | 27 | 0.07 | 3 | 1 | 1 | 1 | 1.48 |
| F-sonnet55 | Ashby | 23 | 0.83 | 3 | 2 | 1 | 1 | 1.74 |
| F-sonnet55 | Colle | 37 | 0.86 | 9 | 7 | 3 | 2 | 2.16 |
| F-sonnet55 | Reeve | 32 | 0.00 | 0 | 0 | 0 | 0 | 0.00 |
| F-sonnet55-s2312 | Ashby | 20 | 1.00 | 3 | 2 | 1 | 1 | 2.00 |
| F-sonnet55-s2312 | Colle | 51 | 0.39 | 5 | 3 | 2 | 2 | 1.57 |
| F-sonnet55-s2312 | Reeve | 64 | 0.00 | 0 | 0 | 0 | 0 | 0.00 |
| F-sonnet55-s2313 | Ashby | 43 | 0.47 | 0 | 0 | 0 | 0 | 0.00 |
| F-sonnet55-s2313 | Colle | 20 | 1.00 | 4 | 3 | 1 | 1 | 2.00 |
| F-sonnet55-s2313 | Reeve | 64 | 0.00 | 0 | 0 | 0 | 0 | 0.00 |
| F-heads-opus | Ashby | 60 | 0.33 | 5 | 3 | 0 | 0 | 0.00 |
| F-heads-opus | Colle | 20 | 1.00 | 8 | 6 | 2 | 2 | 4.00 |
| F-heads-opus | Reeve | 64 | 0.06 | 5 | 5 | 0 | 0 | 0.00 |
| F-heads-opus-orig | Ashby | 87 | 0.23 | 2 | 1 | 1 | 1 | 0.46 |
| F-heads-opus-orig | Colle | 2 | 1.00 | 2 | 2 | 1 | 0 | 0.00 |
| F-heads-opus-orig | Reeve | 64 | 0.62 | 4 | 1 | 0 | 0 | 0.00 |
| F-heads-fable | Ashby | 60 | 0.85 | 13 | 11 | 3 | 3 | 2.00 |
| F-heads-fable | Colle | 2 | 1.00 | 2 | 2 | 1 | 0 | 0.00 |
| F-heads-fable | Reeve | 36 | 0.81 | 13 | 11 | 2 | 2 | 2.22 |
| F-haiku55-e29 | Ashby | 20 | 1.00 | 5 | 4 | 1 | 1 | 2.00 |
| F-haiku55-e29 | Colle | 20 | 1.00 | 1 | 1 | 1 | 1 | 2.00 |
| F-haiku55-e29 | Reeve | 53 | 0.00 | 0 | 0 | 0 | 0 | 0.00 |
| S-haiku45 | Fell | 30 | 0.53 | 1 | 1 | 1 | 1 | 1.33 |
| S-haiku45 | Holt | 32 | 0.59 | 1 | 1 | 0 | 0 | 0.00 |
| S-haiku45 | Meade | 15 | 1.00 | 4 | 3 | 1 | 1 | 2.67 |
| S-haiku45 | Strand | 38 | 0.61 | 9 | 8 | 1 | 1 | 1.05 |
| S-haiku55 | Fell | 54 | 0.74 | 5 | 3 | 2 | 2 | 1.48 |
| S-haiku55 | Holt | 24 | 0.75 | 1 | 1 | 1 | 1 | 1.67 |
| S-haiku55 | Meade | 13 | 1.00 | 0 | 0 | 0 | 0 | 0.00 |
| S-haiku55 | Strand | 43 | 0.56 | 5 | 4 | 1 | 1 | 0.93 |
| S-haiku55-s2312 | Fell | 54 | 0.72 | 4 | 3 | 2 | 2 | 1.48 |
| S-haiku55-s2312 | Holt | 22 | 0.82 | 1 | 1 | 1 | 1 | 1.82 |
| S-haiku55-s2312 | Meade | 16 | 0.69 | 0 | 0 | 0 | 0 | 0.00 |
| S-haiku55-s2312 | Strand | 41 | 0.49 | 1 | 1 | 0 | 0 | 0.00 |
| S-haiku55-s2313 | Fell | 74 | 0.54 | 3 | 2 | 1 | 1 | 0.54 |
| S-haiku55-s2313 | Holt | 41 | 0.54 | 2 | 1 | 1 | 1 | 0.98 |
| S-haiku55-s2313 | Meade | 17 | 0.47 | 0 | 0 | 0 | 0 | 0.00 |
| S-haiku55-s2313 | Strand | 44 | 0.48 | 2 | 2 | 1 | 1 | 0.91 |
| S-haiku55-s2314 | Fell | 77 | 0.52 | 3 | 2 | 2 | 2 | 1.04 |
| S-haiku55-s2314 | Holt | 29 | 0.72 | 0 | 0 | 0 | 0 | 0.00 |
| S-haiku55-s2314 | Meade | 24 | 0.38 | 0 | 0 | 0 | 0 | 0.00 |
| S-haiku55-s2314 | Strand | 39 | 0.62 | 5 | 4 | 1 | 1 | 1.03 |
| S-haiku55-s2315 | Fell | 54 | 0.74 | 3 | 3 | 2 | 2 | 1.48 |
| S-haiku55-s2315 | Holt | 41 | 0.68 | 0 | 0 | 0 | 0 | 0.00 |
| S-haiku55-s2315 | Meade | 19 | 0.84 | 5 | 4 | 1 | 1 | 2.11 |
| S-haiku55-s2315 | Strand | 50 | 0.48 | 6 | 6 | 1 | 1 | 0.80 |
| S-haiku55-s2316 | Fell | 45 | 0.42 | 2 | 1 | 1 | 1 | 0.89 |
| S-haiku55-s2316 | Holt | 46 | 0.70 | 2 | 1 | 0 | 0 | 0.00 |
| S-haiku55-s2316 | Meade | 7 | 1.00 | 0 | 0 | 0 | 0 | 0.00 |
| S-haiku55-s2316 | Strand | 30 | 0.30 | 2 | 1 | 1 | 1 | 1.33 |
| S-opus55 | Fell | 59 | 0.68 | 11 | 7 | 5 | 5 | 3.39 |
| S-opus55 | Holt | 44 | 0.23 | 7 | 6 | 1 | 1 | 0.91 |
| S-opus55 | Meade | 60 | 0.47 | 10 | 8 | 2 | 2 | 1.33 |
| S-opus55 | Strand | 43 | 0.56 | 7 | 5 | 2 | 2 | 1.86 |
| S-sonnet45 | Fell | 54 | 0.74 | 6 | 5 | 2 | 2 | 1.48 |
| S-sonnet45 | Holt | 29 | 0.66 | 4 | 2 | 1 | 1 | 1.38 |
| S-sonnet45 | Meade | 32 | 0.81 | 4 | 4 | 1 | 1 | 1.25 |
| S-sonnet45 | Strand | 39 | 0.62 | 4 | 4 | 1 | 1 | 1.03 |
| S-sonnet5 | Fell | 54 | 0.74 | 6 | 5 | 2 | 2 | 1.48 |
| S-sonnet5 | Holt | 58 | 0.17 | 0 | 0 | 0 | 0 | 0.00 |
| S-sonnet5 | Meade | 37 | 0.76 | 2 | 2 | 1 | 1 | 1.08 |
| S-sonnet5 | Strand | 42 | 0.57 | 8 | 5 | 1 | 1 | 0.95 |
| S-sonnet55 | Fell | 58 | 0.69 | 13 | 9 | 5 | 5 | 3.45 |
| S-sonnet55 | Holt | 19 | 0.89 | 3 | 2 | 2 | 1 | 2.11 |
| S-sonnet55 | Meade | 47 | 0.60 | 7 | 5 | 2 | 2 | 1.70 |
| S-sonnet55 | Strand | 51 | 0.47 | 4 | 3 | 1 | 1 | 0.78 |
| S-sonnet55-s2312 | Fell | 51 | 0.73 | 6 | 3 | 3 | 3 | 2.35 |
| S-sonnet55-s2312 | Holt | 46 | 0.65 | 4 | 3 | 3 | 3 | 2.61 |
| S-sonnet55-s2312 | Meade | 17 | 1.00 | 4 | 3 | 1 | 1 | 2.35 |
| S-sonnet55-s2312 | Strand | 45 | 0.44 | 5 | 4 | 2 | 2 | 1.78 |
| S-sonnet55-s2313 | Fell | 75 | 0.53 | 9 | 6 | 3 | 3 | 1.60 |
| S-sonnet55-s2313 | Holt | 63 | 0.38 | 6 | 4 | 2 | 2 | 1.27 |
| S-sonnet55-s2313 | Meade | 48 | 0.58 | 7 | 5 | 2 | 2 | 1.67 |
| S-sonnet55-s2313 | Strand | 47 | 0.45 | 5 | 3 | 2 | 2 | 1.70 |
| S-heads-opus | Fell | 75 | 0.53 | 4 | 3 | 2 | 2 | 1.07 |
| S-heads-opus | Holt | 32 | 0.31 | 2 | 2 | 0 | 0 | 0.00 |
| S-heads-opus | Meade | 65 | 0.43 | 7 | 5 | 2 | 2 | 1.23 |
| S-heads-opus | Strand | 47 | 0.51 | 10 | 8 | 2 | 2 | 1.70 |
| S-heads-opus-orig | Fell | 75 | 0.27 | 1 | 1 | 1 | 1 | 0.53 |
| S-heads-opus-orig | Holt | 25 | 0.72 | 0 | 0 | 0 | 0 | 0.00 |
| S-heads-opus-orig | Meade | 60 | 0.47 | 6 | 5 | 2 | 2 | 1.33 |
| S-heads-opus-orig | Strand | 39 | 0.62 | 7 | 5 | 2 | 2 | 2.05 |
| S-heads-fable | Fell | 54 | 0.74 | 8 | 6 | 4 | 4 | 2.96 |
| S-heads-fable | Holt | 25 | 0.40 | 8 | 7 | 1 | 1 | 1.60 |
| S-heads-fable | Meade | 54 | 0.52 | 9 | 8 | 2 | 2 | 1.48 |
| S-heads-fable | Strand | 50 | 0.48 | 9 | 7 | 2 | 2 | 1.60 |
| S-haiku55-e29 | Fell | 54 | 0.31 | 1 | 1 | 1 | 1 | 0.74 |
| S-haiku55-e29 | Holt | 26 | 0.38 | 3 | 2 | 1 | 1 | 1.54 |
| S-haiku55-e29 | Meade | 29 | 0.97 | 0 | 0 | 0 | 0 | 0.00 |
| S-haiku55-e29 | Strand | 50 | 0.48 | 2 | 2 | 0 | 0 | 0.00 |

### 3. Founders by world (ages in days at day 0; a founder may try from 24 days old to 64)

**Narrowdale** (lifespan 64): 22 founders, 11 women, 11 men, 6 couples (6 with both able to try on day 0); 8 women adult at day 0, 11 by day 20; 410 woman fertile-days left in the founders (212 in the partnered women); by day 20/40/60/100: 215, 405, 410, 410; the last founder woman turns elder on day 42; at most about 51.4 births from the founding women at 2 units a try.

| household | name | sex | age | stage | partner | adult from day | elder on day | fertile days left |
|---|---|---|---|---|---|---|---|---|
| Farmer | Henry | m | 31 | adult | Margery | 0 | 33 | 33 |
| Farmer | Margery | f | 29 | adult | Henry | 0 | 35 | 35 |
| Farmer | John | m | 26 | adult |  | 0 | 38 | 38 |
| Farmer | Wat | m | 22 | youth |  | 2 | 42 | 40 |
| Fisher | Nicholas | m | 31 | adult | Isolda | 0 | 33 | 33 |
| Fisher | Isolda | f | 29 | adult | Nicholas | 0 | 35 | 35 |
| Fisher | Lettice | f | 25 | adult |  | 0 | 39 | 39 |
| Fisher | Rose | f | 22 | youth |  | 2 | 42 | 40 |
| Forester | Gilbert | m | 30 | adult | Avice | 0 | 34 | 34 |
| Forester | Avice | f | 28 | adult | Gilbert | 0 | 36 | 36 |
| Forester | Benet | m | 25 | adult |  | 0 | 39 | 39 |
| Hayward | Thomas | m | 30 | adult | Sabina | 0 | 34 | 34 |
| Hayward | Sabina | f | 28 | adult | Thomas | 0 | 36 | 36 |
| Hayward | Simon | m | 25 | adult |  | 0 | 39 | 39 |
| Hayward | Roger | m | 22 | youth |  | 2 | 42 | 40 |
| Miller | Geoffrey | m | 32 | adult | Emma | 0 | 32 | 32 |
| Miller | Emma | f | 30 | adult | Geoffrey | 0 | 34 | 34 |
| Miller | Alice | f | 25 | adult |  | 0 | 39 | 39 |
| Miller | Joan | f | 22 | youth |  | 2 | 42 | 40 |
| Smith | Ralph | m | 30 | adult | Edith | 0 | 34 | 34 |
| Smith | Edith | f | 28 | adult | Ralph | 0 | 36 | 36 |
| Smith | Hawise | f | 23 | youth |  | 1 | 41 | 40 |

**Marchwater** (lifespan 64): 32 founders, 16 women, 16 men, 8 couples (8 with both able to try on day 0); 8 women adult at day 0, 16 by day 20; 578 woman fertile-days left in the founders (258 in the partnered women); by day 20/40/60/100: 222, 480, 578, 578; the last founder woman turns elder on day 59; at most about 72.4 births from the founding women at 2 units a try.

| household | name | sex | age | stage | partner | adult from day | elder on day | fertile days left |
|---|---|---|---|---|---|---|---|---|
| Farmer | Henry | m | 33 | adult | Margery | 0 | 31 | 31 |
| Farmer | Margery | f | 31 | adult | Henry | 0 | 33 | 33 |
| Farmer | John | m | 17 | youth |  | 7 | 47 | 40 |
| Farmer | Rose | f | 5 | child |  | 19 | 59 | 40 |
| Fisher | Nicholas | m | 34 | adult | Isolda | 0 | 30 | 30 |
| Fisher | Isolda | f | 32 | adult | Nicholas | 0 | 32 | 32 |
| Fisher | Joan | f | 18 | youth |  | 6 | 46 | 40 |
| Fisher | Piers | m | 6 | child |  | 18 | 58 | 40 |
| Forester | Gilbert | m | 33 | adult | Avice | 0 | 31 | 31 |
| Forester | Avice | f | 31 | adult | Gilbert | 0 | 33 | 33 |
| Forester | Benet | m | 19 | youth |  | 5 | 45 | 40 |
| Forester | Cecily | f | 5 | child |  | 19 | 59 | 40 |
| Hayward | Thomas | m | 34 | adult | Sabina | 0 | 30 | 30 |
| Hayward | Sabina | f | 32 | adult | Thomas | 0 | 32 | 32 |
| Hayward | Maud | f | 18 | youth |  | 6 | 46 | 40 |
| Hayward | Simon | m | 6 | child |  | 18 | 58 | 40 |
| Mason | Osbert | m | 34 | adult | Agnes | 0 | 30 | 30 |
| Mason | Agnes | f | 31 | adult | Osbert | 0 | 33 | 33 |
| Mason | Lettice | f | 17 | youth |  | 7 | 47 | 40 |
| Mason | Wat | m | 5 | child |  | 19 | 59 | 40 |
| Miller | Geoffrey | m | 36 | adult | Emma | 0 | 28 | 28 |
| Miller | Emma | f | 33 | adult | Geoffrey | 0 | 31 | 31 |
| Miller | Alice | f | 19 | youth |  | 5 | 45 | 40 |
| Miller | Roger | m | 7 | child |  | 17 | 57 | 40 |
| Smith | Ralph | m | 35 | adult | Edith | 0 | 29 | 29 |
| Smith | Edith | f | 32 | adult | Ralph | 0 | 32 | 32 |
| Smith | Hugh | m | 18 | youth |  | 6 | 46 | 40 |
| Smith | Mabel | f | 6 | child |  | 18 | 58 | 40 |
| Strand | Stephen | m | 35 | adult | Juliana | 0 | 29 | 29 |
| Strand | Juliana | f | 32 | adult | Stephen | 0 | 32 | 32 |
| Strand | Adam | m | 18 | youth |  | 6 | 46 | 40 |
| Strand | Katherine | f | 6 | child |  | 18 | 58 | 40 |

**Fallowmere** (lifespan 64): 12 founders, 5 women, 7 men, 2 couples (2 with both able to try on day 0); 3 women adult at day 0, 5 by day 20; 144 woman fertile-days left in the founders (40 in the partnered women); by day 20/40/60/100: 77, 121, 144, 144; the last founder woman turns elder on day 55; at most about 18.0 births from the founding women at 2 units a try.

| household | name | sex | age | stage | partner | adult from day | elder on day | fertile days left |
|---|---|---|---|---|---|---|---|---|
| Ashby | Robert | m | 54 | adult | Agnes | 0 | 10 | 10 |
| Ashby | Agnes | f | 44 | adult | Robert | 0 | 20 | 20 |
| Ashby | Walter | m | 18 | youth |  | 6 | 46 | 40 |
| Ashby | Joan | f | 9 | child |  | 15 | 55 | 40 |
| Ashby | Hugh | m | 2 | infant |  | 22 | 62 | 40 |
| Colle | Geoffrey | m | 50 | adult | Emma | 0 | 14 | 14 |
| Colle | Emma | f | 44 | adult | Geoffrey | 0 | 20 | 20 |
| Colle | Roger | m | 20 | youth |  | 4 | 44 | 40 |
| Reeve | Maud | f | 40 | adult |  | 0 | 24 | 24 |
| Reeve | Simon | m | 32 | adult |  | 0 | 32 | 32 |
| Reeve | Alice | f | 16 | youth |  | 8 | 48 | 40 |
| Reeve | Tom | m | 6 | child |  | 18 | 58 | 40 |

**the Scattering** (lifespan 64): 16 founders, 8 women, 8 men, 4 couples (4 with both able to try on day 0); 5 women adult at day 0, 8 by day 20; 260 woman fertile-days left in the founders (126 in the partnered women); by day 20/40/60/100: 113, 219, 260, 260; the last founder woman turns elder on day 58; at most about 32.6 births from the founding women at 2 units a try.

| household | name | sex | age | stage | partner | adult from day | elder on day | fertile days left |
|---|---|---|---|---|---|---|---|---|
| Fell | Avice | f | 50 | adult |  | 0 | 14 | 14 |
| Fell | Ralph | m | 26 | adult | Beatrice | 0 | 38 | 38 |
| Fell | Beatrice | f | 24 | adult | Ralph | 0 | 40 | 40 |
| Fell | Hob | m | 13 | youth |  | 11 | 51 | 40 |
| Holt | Gilbert | m | 38 | adult |  | 0 | 26 | 26 |
| Holt | Adam | m | 34 | adult | Sabina | 0 | 30 | 30 |
| Holt | Sabina | f | 30 | adult | Adam | 0 | 34 | 34 |
| Holt | Lucy | f | 10 | child |  | 14 | 54 | 40 |
| Meade | Henry | m | 44 | adult | Cecily | 0 | 20 | 20 |
| Meade | Cecily | f | 36 | adult | Henry | 0 | 28 | 28 |
| Meade | John | m | 20 | youth |  | 4 | 44 | 40 |
| Meade | Rose | f | 6 | child |  | 18 | 58 | 40 |
| Strand | Stephen | m | 46 | adult | Margery | 0 | 18 | 18 |
| Strand | Margery | f | 40 | adult | Stephen | 0 | 24 | 24 |
| Strand | Nicholas | m | 18 | youth |  | 6 | 46 | 40 |
| Strand | Isolda | f | 15 | youth |  | 9 | 49 | 40 |

**Fallowmere (earlier build)** (lifespan 64): 12 founders, 5 women, 7 men, 2 couples (2 with both able to try on day 0); 3 women adult at day 0, 5 by day 20; 144 woman fertile-days left in the founders (40 in the partnered women); by day 20/40/60/100: 77, 121, 144, 144; the last founder woman turns elder on day 55; at most about 18.0 births from the founding women at 2 units a try.

| household | name | sex | age | stage | partner | adult from day | elder on day | fertile days left |
|---|---|---|---|---|---|---|---|---|
| Ashby | Robert | m | 54 | adult | Agnes | 0 | 10 | 10 |
| Ashby | Agnes | f | 44 | adult | Robert | 0 | 20 | 20 |
| Ashby | Walter | m | 18 | youth |  | 6 | 46 | 40 |
| Ashby | Joan | f | 9 | child |  | 15 | 55 | 40 |
| Ashby | Hugh | m | 2 | infant |  | 22 | 62 | 40 |
| Colle | Geoffrey | m | 50 | adult | Emma | 0 | 14 | 14 |
| Colle | Emma | f | 44 | adult | Geoffrey | 0 | 20 | 20 |
| Colle | Roger | m | 20 | youth |  | 4 | 44 | 40 |
| Reeve | Maud | f | 40 | adult |  | 0 | 24 | 24 |
| Reeve | Simon | m | 32 | adult |  | 0 | 32 | 32 |
| Reeve | Alice | f | 16 | youth |  | 8 | 48 | 40 |
| Reeve | Tom | m | 6 | child |  | 18 | 58 | 40 |

### 4. Households that died out: how each member left

Ref: the dawn 10 days before the household emptied; members, fertile women and couples (both adult) then; hungry nights: members' missed meals from ref to the end; food held: at dawn from ref to the end (person-day rations).

| run | household | people | emptied on | exits (day: name, stage, how) | births in it | fwd in it | members / fertile women / couples / elders at ref | hungry nights in last 10 days | food held in last 10 days |
|---|---|---|---|---|---|---|---|---|---|
| ND1 | Miller | Ashfolk | 32 | 25: Emma (adult, a sudden illness); 30: Joan (adult, starvation); 31: Geoffrey (adult, starvation); 31: Alice (adult, starvation) | 0 | 87 | 4 / 3 / 1 / 0 | 13 | 5.7 to 0.0 |
| ND1 | Smith | Ashfolk | 30 | 27: Ralph (adult, starvation); 28: Edith (adult, starvation); 28: Baldwin (youth, starvation); 29: Hawise (adult, starvation) | 1 | 58 | 4 / 2 / 1 / 0 | 14 | 4.3 to 0.0 |
| ND1 | Farmer | Reedfolk | 45 | 15: Wat (adult, starvation); 31: Henry (adult, killed by a brown bear at its kill); 36: Wilmot (adult, killed by a brown bear at its kill); 36: Everard (youth, starvation); 37: John (adult, starvation); 41: Margery (elder, starvation); 44: Alys (youth, starvation) | 3 | 42 | 5 / 1 / 0 / 1 | 16 | 4.2 to 0.0 |
| ND2 | Smith | Ashfolk | 41 | 26: Hawise (adult, to Hayward); 29: Eva (adult, starvation); 30: Oliver (youth, starvation); 31: Ralph (adult, starvation); 31: Edith (adult, starvation); 40: Gunnild (youth, killed by a brown bear at its kill) | 3 | 60 | 3 / 1 / 1 / 0 | 4 | 0.1 to 0.0 |
| ND2 | Farmer | Reedfolk | 41 | 19: Elias (infant, a fever); 31: John (adult, starvation); 31: Wat (adult, starvation); 34: Margery (adult, starvation); 37: Henry (elder, starvation); 40: Denise (youth, starvation) | 2 | 35 | 5 / 1 / 1 / 0 | 16 | 48.1 to 0.0 |
| ND2 | Fisher | Reedfolk | 45 | 32: Isolde (youth, starvation); 33: Lettice (adult, starvation); 34: Nicholas (elder, starvation); 34: Rose (adult, starvation); 37: Godwin (adult, starvation); 42: Gillian (youth, starvation); 44: Isolda (elder, starvation) | 3 | 102 | 3 / 0 / 0 / 1 | 17 | 1.7 to 0.0 |
| ND2 | Forester | Reedfolk | 40 | 6: Gilbert (adult, a sudden illness); 36: Felice (adult, starvation); 37: Avice (elder, starvation); 39: Benet (elder, starvation) | 1 | 42 | 3 / 1 / 0 / 0 | 11 | 27.5 to 0.0 |
| ND3 | Hayward | Ashfolk | 32 | 20: Sabina (adult, a sudden illness); 28: Thomas (adult, starvation); 28: Simon (adult, starvation); 30: Warin (adult, starvation); 31: Roger (adult, starvation) | 1 | 21 | 4 / 0 / 0 / 0 | 17 | 9.1 to 0.0 |
| ND3 | Miller | Ashfolk | 32 | 24: Alice (adult, starvation); 24: Ursula (child, starvation); 25: Emma (adult, a sudden illness); 26: Joan (adult, starvation); 31: Geoffrey (adult, starvation) | 1 | 76 | 5 / 3 / 2 / 0 | 23 | 8.6 to 0.0 |
| ND3 | Smith | Ashfolk | 29 | 21: Ralph (adult, starvation); 21: Edith (adult, starvation); 23: Hawise (adult, starvation); 27: Simkin (youth, starvation); 28: Eva (adult, starvation) | 2 | 46 | 5 / 2 / 1 / 0 | 21 | 0.0 to 0.0 |
| ND3 | Farmer | Reedfolk | 8 | 5: John (adult, starvation); 6: Wat (adult, starvation); 7: Henry (adult, starvation); 7: Margery (adult, starvation) | 0 | 8 | 4 / 1 / 1 / 0 | 16 | 121.9 to 0.0 |
| ND7 | Smith | Ashfolk | 40 | 25: Hawise (adult, starvation); 32: Eva (adult, starvation); 36: Odo (youth, starvation); 36: Godiva (infant, hunger); 37: Ralph (elder, starvation); 39: Edith (elder, to Hayward) | 3 | 66 | 4 / 2 / 1 / 0 | 21 | 4.4 to 0.0 |
| ND7 | Farmer | Reedfolk | 11 | 7: Margery (adult, starvation); 7: John (adult, starvation); 7: Wat (adult, starvation); 10: Henry (adult, starvation) | 0 | 8 | 4 / 1 / 1 / 0 | 22 | 105.6 to 0.0 |
| ND7 | Fisher | Reedfolk | 45 | 13: Isolda (adult, starvation); 43: Nicholas (elder, starvation); 44: Lettice (elder, starvation); 44: Rose (elder, old age) | 0 | 93 | 3 / 2 / 0 / 1 | 11 | 14.5 to 0.0 |
| ND7 | Forester | Reedfolk | 56 | 6: Gilbert (adult, a sudden illness); 14: Alys (child, a fever); 39: Avice (elder, old age); 55: Benet (elder, starvation) | 1 | 36 | 1 / 0 / 0 / 1 | 5 | 3.4 to 0.0 |
| ND8 | Hayward | Ashfolk | 41 | 20: Sabina (adult, a sudden illness); 27: Roger (adult, starvation); 32: Simon (adult, starvation); 34: Ivy (youth, starvation); 36: Payn (youth, starvation); 40: Thomas (elder, starvation) | 2 | 21 | 4 / 0 / 0 / 0 | 13 | 2.8 to 0.0 |
| ND8 | Miller | Ashfolk | 20 | 16: Alice (adult, starvation); 16: Joan (adult, starvation); 18: Geoffrey (adult, starvation); 18: Emma (adult, starvation); 19: Absolon (infant, starvation) | 1 | 51 | 4 / 3 / 1 / 0 | 21 | 22.9 to 0.0 |
| ND8 | Smith | Ashfolk | 30 | 27: Ralph (adult, starvation); 28: Edith (adult, starvation); 28: Eva (adult, starvation); 29: Hawise (adult, starvation) | 1 | 59 | 4 / 2 / 1 / 0 | 17 | 4.1 to 0.0 |
| ND9 | Miller | Ashfolk | 37 | 25: Emma (adult, a sudden illness); 33: Alice (adult, starvation); 34: Geoffrey (elder, starvation); 34: Richolda (youth, starvation); 35: Joan (adult, starvation); 35: Baldwin (youth, starvation); 35: Adam (youth, starvation); 36: Dionisia (adult, starvation) | 4 | 97 | 7 / 2 / 1 / 0 | 31 | 27.3 to 0.0 |
| ND9 | Smith | Ashfolk | 33 | 23: Hawise (adult, starvation); 27: Ralph (adult, starvation); 28: Edith (adult, starvation); 28: Eva (adult, starvation); 29: Simkin (youth, starvation); 32: Randal (child, starvation) | 3 | 53 | 5 / 2 / 2 / 0 | 18 | 1.3 to 0.0 |
| ND9 | Fisher | Reedfolk | 44 | 38: Isolde (youth, starvation); 39: Nicholas (elder, starvation); 39: Lettice (elder, starvation); 39: Godwin (adult, starvation); 40: Isolda (elder, starvation); 40: Rose (adult, starvation); 43: Florence (youth, starvation) | 3 | 113 | 7 / 3 / 0 / 1 | 29 | 12.3 to 0.0 |
| ND9 | Forester | Reedfolk | 71 | 6: Gilbert (adult, a sudden illness); 35: Lambert (infant, a fever); 39: Avice (elder, old age); 52: Felice (adult, starvation); 70: Benet (elder, starvation) | 2 | 58 | 1 / 0 / 0 / 1 | 5 | 1.9 to 0.0 |
| ND10 | Miller | Ashfolk | 82 | 25: Emma (adult, a sudden illness); 40: Hob (youth, starvation); 48: Geoffrey (elder, old age); 65: Alice (elder, old age); 73: Elena (adult, starvation); 74: Wilmot (youth, starvation); 76: Joan (elder, starvation); 81: Absolon (youth, to Hayward) | 4 | 145 | 4 / 1 / 0 / 1 | 14 | 0.1 to 0.1 |
| ND10 | Smith | Ashfolk | 39 | 33: Ralph (adult, starvation); 36: Hawise (adult, starvation); 36: Eva (adult, starvation); 37: Edric (youth, starvation); 38: Edith (elder, starvation) | 2 | 81 | 5 / 3 / 1 / 0 | 28 | 0.8 to 0.0 |
| ND10 | Forester | Reedfolk | 79 | 6: Gilbert (adult, a sudden illness); 14: Alys (child, a fever); 39: Avice (elder, old age); 78: Benet (elder, old age) | 1 | 36 | 1 / 0 / 0 / 1 | 2 | 6.7 to 0.0 |
| F-haiku55 | Ashby | Fallowmere | 29 | 10: Walter (adult, starvation); 24: Robert (elder, starvation); 25: Joan (adult, starvation); 26: Agnes (elder, starvation); 28: Hugh (adult, starvation) | 0 | 31 | 4 / 2 / 0 / 1 | 15 | 58.1 to 35.1 |
| F-haiku55 | Reeve | Fallowmere | 42 | 25: Maud (elder, starvation); 25: Simon (adult, starvation); 26: Tom (adult, starvation); 41: Alice (adult, starvation) | 0 | 58 | 1 / 1 / 0 / 0 | 9 | 0.1 to 0.0 |
| F-haiku55-s2312 | Ashby | Fallowmere | 45 | 0: Hugh (infant, a fever); 2: Joan (child, a fever); 10: Walter (adult, starvation); 11: Agnes (adult, starvation); 40: Robert (elder, old age); 44: Rohese (adult, starvation) | 1 | 29 | 2 / 1 / 0 / 1 | 8 | 5.9 to 5.2 |
| F-haiku55-s2312 | Reeve | Fallowmere | 20 | 18: Maud (adult, starvation); 18: Simon (adult, starvation); 18: Alice (adult, starvation); 19: Tom (adult, starvation) | 0 | 30 | 4 / 2 / 0 / 0 | 22 | 21.8 to 15.7 |
| F-haiku55-s2313 | Reeve | Fallowmere | 15 | 11: Maud (adult, starvation); 11: Alice (adult, starvation); 13: Tom (youth, starvation); 14: Simon (adult, starvation) | 0 | 16 | 4 / 1 / 0 / 0 | 17 | 31.6 to 27.1 |
| F-haiku55-s2314 | Ashby | Fallowmere | 17 | 1: Hugh (infant, a fever); 9: Robert (adult, starvation); 10: Walter (adult, starvation); 12: Joan (youth, starvation); 16: Agnes (adult, starvation) | 0 | 17 | 4 / 1 / 1 / 0 | 22 | 73.3 to 69.2 |
| F-haiku55-s2314 | Reeve | Fallowmere | 38 | 0: Tom (child, a fever); 34: Simon (elder, starvation); 36: Alice (adult, starvation); 37: Maud (elder, starvation) | 0 | 53 | 3 / 1 / 0 / 1 | 12 | 14.7 to 0.6 |
| F-haiku55-s2315 | Ashby | Fallowmere | 33 | 10: Walter (adult, starvation); 15: Robert (elder, old age); 19: Joan (adult, starvation); 26: Agnes (elder, starvation); 32: Hugh (adult, starvation) | 0 | 25 | 2 / 0 / 0 / 1 | 11 | 71.0 to 69.2 |
| F-haiku55-s2315 | Reeve | Fallowmere | 41 | 11: Alice (adult, a sudden illness); 20: Tom (adult, starvation); 24: Maud (elder, starvation); 40: Simon (elder, starvation) | 0 | 28 | 1 / 0 / 0 / 0 | 4 | 11.7 to 9.6 |
| F-haiku55-s2316 | Ashby | Fallowmere | 15 | 11: Joan (youth, starvation); 13: Agnes (adult, starvation); 13: Hugh (youth, starvation); 14: Robert (elder, starvation); 14: Walter (adult, starvation) | 0 | 14 | 5 / 1 / 1 / 0 | 24 | 78.3 to 49.7 |
| F-haiku55-s2316 | Reeve | Fallowmere | 15 | 9: Alice (adult, starvation); 11: Simon (adult, starvation); 13: Maud (adult, starvation); 14: Tom (youth, starvation) | 0 | 16 | 4 / 1 / 0 / 0 | 18 | 32.8 to 24.6 |
| F-sonnet55 | Ashby | Fallowmere | 35 | 16: Hob (child, starvation); 17: Agnes (adult, starvation); 18: Walter (adult, starvation); 18: Hugh (youth, starvation); 19: Joan (adult, to Colle); 34: Robert (elder, to Reeve) | 1 | 23 | 1 / 0 / 0 / 1 | 2 | 0.0 to 0.0 |
| F-haiku55-e29 | Ashby | Fallowmere | 27 | 8: Joan (youth, starvation); 24: Robert (elder, starvation); 24: Walter (adult, starvation); 25: Hugh (adult, starvation); 25: Katherine (youth, starvation); 26: Agnes (elder, starvation) | 1 | 20 | 5 / 1 / 0 / 1 | 22 | 49.8 to 0.0 |
| F-haiku55-e29 | Colle | Fallowmere | 48 | 21: Emma (elder, starvation); 22: Ancel (youth, starvation); 42: Roger (adult, starvation); 47: Geoffrey (elder, starvation) | 1 | 20 | 2 / 0 / 0 / 1 | 14 | 17.2 to 0.0 |
| S-haiku45 | Holt | the Scattering | 27 | 12: Gilbert (adult, starvation); 18: Adam (adult, starvation); 18: Sabina (adult, starvation); 26: Lucy (adult, starvation) | 0 | 32 | 3 / 2 / 1 / 0 | 9 | 4.1 to 0.0 |
| S-haiku45 | Meade | the Scattering | 16 | 4: John (adult, a sudden illness); 14: Henry (adult, starvation); 14: Cecily (adult, starvation); 14: Everard (child, starvation); 15: Rose (youth, starvation) | 1 | 15 | 3 / 1 / 1 / 0 | 15 | 23.2 to 0.0 |
| S-haiku45 | Strand | the Scattering | 27 | 22: Margery (adult, starvation); 22: Nicholas (adult, starvation); 23: Stephen (elder, starvation); 23: Isolda (adult, starvation); 26: Juliana (child, starvation) | 1 | 38 | 4 / 2 / 1 / 0 | 23 | 24.5 to 11.8 |
| S-haiku55 | Holt | the Scattering | 20 | 14: Gilbert (adult, starvation); 17: Sabina (adult, starvation); 18: Adam (adult, starvation); 18: Helewise (youth, starvation); 19: Lucy (adult, starvation) | 1 | 24 | 5 / 1 / 1 / 0 | 22 | 21.3 to 0.0 |
| S-haiku55 | Meade | the Scattering | 15 | 4: John (adult, a sudden illness); 12: Cecily (adult, starvation); 13: Rose (youth, starvation); 14: Henry (adult, starvation) | 0 | 13 | 3 / 1 / 1 / 0 | 15 | 56.7 to 39.4 |
| S-haiku55 | Strand | the Scattering | 36 | 24: Stephen (elder, old age); 27: Margery (elder, starvation); 27: Isolda (adult, starvation); 34: Nicholas (adult, starvation); 35: Juliana (youth, starvation) | 1 | 43 | 4 / 1 / 0 / 1 | 17 | 11.2 to 5.6 |
| S-haiku55-s2312 | Holt | the Scattering | 21 | 15: Gilbert (adult, starvation); 17: Sabina (adult, starvation); 17: Lucy (adult, starvation); 17: Thurstan (youth, starvation); 20: Adam (adult, starvation) | 1 | 22 | 5 / 1 / 1 / 0 | 21 | 11.9 to 0.0 |
| S-haiku55-s2312 | Strand | the Scattering | 26 | 19: Stephen (elder, old age); 24: Nicholas (adult, starvation); 25: Margery (elder, starvation); 25: Isolda (adult, starvation) | 0 | 41 | 4 / 2 / 1 / 0 | 9 | 49.1 to 11.1 |
| S-haiku55-s2313 | Holt | the Scattering | 36 | 18: Gilbert (adult, starvation); 20: Lucy (adult, starvation); 20: Elena (child, starvation); 21: Adam (adult, starvation); 35: Sabina (elder, starvation) | 1 | 41 | 1 / 1 / 0 / 0 | 4 | 4.4 to 0.0 |
| S-haiku55-s2313 | Meade | the Scattering | 27 | 6: John (adult, starvation); 7: Cecily (adult, starvation); 8: Henry (adult, starvation); 26: Rose (adult, starvation) | 0 | 17 | 1 / 0 / 0 / 0 | 4 | 49.8 to 45.6 |
| S-haiku55-s2313 | Strand | the Scattering | 31 | 20: Stephen (elder, old age); 28: Margery (elder, starvation); 28: Isolda (adult, starvation); 29: Nicholas (adult, starvation); 30: Jocelin (adult, starvation) | 1 | 44 | 4 / 2 / 0 / 0 | 16 | 9.5 to 0.0 |
| S-haiku55-s2314 | Holt | the Scattering | 25 | 18: Lucy (adult, starvation); 20: Adam (adult, starvation); 23: Sabina (adult, starvation); 24: Gilbert (adult, starvation) | 0 | 29 | 4 / 2 / 1 / 0 | 16 | 7.3 to 0.0 |
| S-haiku55-s2314 | Meade | the Scattering | 33 | 8: Henry (adult, starvation); 8: Cecily (adult, starvation); 9: John (adult, starvation); 32: Rose (adult, starvation) | 0 | 24 | 1 / 1 / 0 / 0 | 5 | 46.4 to 39.9 |
| S-haiku55-s2314 | Strand | the Scattering | 33 | 23: Isolda (adult, starvation); 24: Stephen (elder, starvation); 25: Nicholas (adult, starvation); 25: Florence (child, starvation); 32: Margery (elder, starvation) | 1 | 39 | 5 / 2 / 0 / 1 | 17 | 10.8 to 7.3 |
| S-haiku55-s2315 | Holt | the Scattering | 29 | 24: Gilbert (adult, starvation); 25: Lucy (adult, starvation); 27: Adam (adult, starvation); 28: Sabina (adult, starvation) | 0 | 41 | 4 / 2 / 1 / 0 | 22 | 6.7 to 0.0 |
| S-haiku55-s2315 | Meade | the Scattering | 21 | 15: Henry (adult, starvation); 17: Cecily (adult, starvation); 17: John (adult, starvation); 18: Rose (adult, starvation); 20: Isolde (child, starvation) | 1 | 19 | 5 / 1 / 1 / 0 | 24 | 60.6 to 44.0 |
| S-haiku55-s2315 | Strand | the Scattering | 35 | 28: Margery (elder, old age); 29: Stephen (elder, starvation); 31: Nicholas (adult, starvation); 33: Lambert (youth, starvation); 34: Isolda (adult, starvation) | 1 | 50 | 5 / 1 / 0 / 2 | 22 | 7.6 to 0.0 |
| S-haiku55-s2316 | Holt | the Scattering | 36 | 27: Lucy (adult, starvation); 31: Sabina (adult, starvation); 32: Gilbert (elder, starvation); 35: Adam (elder, starvation) | 0 | 46 | 4 / 2 / 1 / 1 | 17 | 6.4 to 0.0 |
| S-haiku55-s2316 | Meade | the Scattering | 10 | 5: John (adult, starvation); 6: Cecily (adult, starvation); 7: Henry (adult, starvation); 9: Rose (youth, starvation) | 0 | 7 | 4 / 1 / 1 / 0 | 17 | 88.3 to 28.1 |
| S-haiku55-s2316 | Strand | the Scattering | 32 | 8: Margery (adult, a sudden illness); 29: Isolda (adult, starvation); 30: Stephen (elder, starvation); 31: Nicholas (adult, starvation); 31: Hamon (adult, starvation) | 1 | 30 | 4 / 1 / 0 / 1 | 17 | 24.8 to 8.3 |
| S-opus55 | Holt | the Scattering | 38 | 9: Adam (adult, a sudden illness); 18: Sabina (adult, starvation); 33: Gilbert (elder, old age); 34: Lucy (adult, starvation); 37: Eva (adult, starvation) | 1 | 44 | 3 / 1 / 0 / 1 | 12 | 15.7 to 0.0 |
| S-opus55 | Strand | the Scattering | 31 | 24: Stephen (elder, old age); 27: Margery (elder, starvation); 27: Isolda (adult, starvation); 27: Payn (youth, starvation); 29: Katherine (child, starvation); 30: Nicholas (adult, starvation) | 2 | 43 | 6 / 2 / 0 / 1 | 23 | 14.4 to 0.0 |
| S-sonnet45 | Fell | the Scattering | 45 | 6: Simkin (infant, a fever); 36: Avice (elder, old age); 43: Ralph (elder, starvation); 43: Beatrice (elder, starvation); 44: Hob (adult, starvation); 44: Alys (child, starvation) | 2 | 54 | 4 / 1 / 1 / 1 | 22 | 45.8 to 5.8 |
| S-sonnet45 | Holt | the Scattering | 23 | 3: Adam (adult, to Adam's Holt); 11: Fulk (infant, neglect); 16: Gilbert (adult, starvation); 18: Adam (adult, starvation); 19: Lucy (adult, starvation); 22: Sabina (adult, starvation) | 1 | 29 | 3 / 1 / 1 / 0 | 16 | 2.6 to 0.0 |
| S-sonnet45 | Strand | the Scattering | 25 | 23: Stephen (elder, starvation); 23: Margery (adult, starvation); 23: Nicholas (adult, starvation); 23: Isolda (adult, starvation); 24: Peter (youth, starvation) | 1 | 39 | 5 / 2 / 1 / 0 | 16 | 24.8 to 0.0 |
| S-sonnet5 | Holt | the Scattering | 39 | 9: Adam (adult, a sudden illness); 33: Gilbert (elder, old age); 37: Lucy (adult, starvation); 38: Sabina (elder, starvation) | 0 | 58 | 3 / 2 / 0 / 1 | 9 | 10.9 to 0.0 |
| S-sonnet5 | Strand | the Scattering | 28 | 24: Stephen (elder, old age); 25: Nicholas (adult, starvation); 25: Joyce (child, starvation); 26: Isolda (adult, starvation); 27: Margery (elder, starvation) | 1 | 42 | 4 / 2 / 0 / 1 | 20 | 12.2 to 0.0 |
| S-sonnet55 | Holt | the Scattering | 19 | 15: Lucy (adult, starvation); 16: Gilbert (adult, starvation); 16: Sabina (adult, starvation); 16: Ivy (child, starvation); 18: Adam (adult, starvation) | 1 | 19 | 5 / 1 / 1 / 0 | 21 | 22.3 to 0.0 |
| S-sonnet55 | Strand | the Scattering | 36 | 24: Stephen (elder, old age); 33: Margery (elder, starvation); 34: Nicholas (adult, starvation); 34: Saer (adult, starvation); 35: Isolda (adult, starvation) | 1 | 51 | 4 / 1 / 0 / 1 | 20 | 12.8 to 0.4 |
| S-sonnet55-s2312 | Holt | the Scattering | 39 | 13: Martin (infant, hunger); 29: Adam (adult, starvation); 29: Sabina (adult, starvation); 29: Lucy (adult, starvation); 29: Tobin (adult, starvation); 34: Gilbert (elder, starvation); 38: Felice (youth, starvation) | 3 | 46 | 6 / 2 / 1 / 1 | 15 | 0.0 to 0.0 |
| S-sonnet55-s2312 | Meade | the Scattering | 26 | 16: Cecily (adult, starvation); 16: Nigel (child, starvation); 17: Henry (adult, starvation); 17: Rose (youth, starvation); 25: John (adult, starvation) | 1 | 17 | 5 / 1 / 1 / 0 | 14 | 0.1 to 0.1 |
| S-sonnet55-s2312 | Strand | the Scattering | 32 | 15: Basilia (infant, a fever); 19: Stephen (elder, old age); 29: Margery (elder, starvation); 29: Isolda (adult, starvation); 31: Nicholas (adult, starvation); 31: Baldwin (adult, starvation) | 2 | 45 | 4 / 2 / 0 / 0 | 20 | 13.9 to 0.1 |
| S-sonnet55-s2313 | Meade | the Scattering | 36 | 24: Richard (child, a fever); 31: Katherine (adult, starvation); 32: Henry (elder, starvation); 33: Rose (adult, starvation); 35: Cecily (elder, starvation); 35: John (adult, starvation) | 2 | 48 | 5 / 2 / 0 / 1 | 23 | 17.1 to 0.3 |
| S-sonnet55-s2313 | Strand | the Scattering | 32 | 20: Stephen (elder, old age); 28: Margery (elder, starvation); 28: Isolda (adult, starvation); 29: Nicholas (adult, starvation); 30: Agnes (adult, starvation); 31: Isabel (youth, starvation) | 2 | 47 | 5 / 2 / 0 / 0 | 20 | 3.7 to 0.1 |
| S-heads-opus | Holt | the Scattering | 24 | 9: Adam (adult, a sudden illness); 22: Sabina (adult, starvation); 22: Lucy (adult, starvation); 23: Gilbert (adult, starvation) | 0 | 32 | 3 / 2 / 0 / 0 | 14 | 0.0 to 0.0 |
| S-heads-opus | Strand | the Scattering | 46 | 24: Stephen (elder, old age); 27: Margery (elder, starvation); 27: Isolda (adult, starvation); 32: Nicholas (adult, starvation); 42: Saer (adult, starvation); 45: Katherine (adult, starvation) | 2 | 47 | 2 / 0 / 0 / 0 | 11 | 0.7 to 0.0 |
| S-heads-opus-orig | Holt | the Scattering | 21 | 17: Sabina (adult, starvation); 18: Adam (adult, starvation); 19: Gilbert (adult, starvation); 20: Lucy (adult, starvation) | 0 | 25 | 4 / 1 / 1 / 0 | 18 | 0.0 to 0.0 |
| S-heads-opus-orig | Strand | the Scattering | 31 | 23: Isolda (adult, starvation); 23: Payn (youth, starvation); 24: Stephen (elder, old age); 24: Margery (elder, starvation); 24: Juliana (child, starvation); 30: Nicholas (adult, starvation) | 2 | 39 | 6 / 2 / 0 / 1 | 20 | 4.4 to 0.0 |
| S-heads-fable | Holt | the Scattering | 21 | 9: Adam (adult, a sudden illness); 16: Gilbert (adult, starvation); 18: Sabina (adult, starvation); 19: Lucy (adult, starvation); 20: Eva (child, starvation) | 1 | 25 | 4 / 1 / 0 / 0 | 19 | 5.6 to 0.0 |
| S-heads-fable | Meade | the Scattering | 44 | 4: John (adult, a sudden illness); 39: Rose (adult, starvation); 40: Cecily (elder, starvation); 42: Everard (adult, starvation); 42: Gunnild (adult, starvation); 43: Henry (elder, starvation) | 2 | 54 | 5 / 1 / 0 / 2 | 23 | 15.0 to 0.0 |
| S-heads-fable | Strand | the Scattering | 36 | 24: Stephen (elder, old age); 29: Margery (elder, starvation); 30: Nicholas (adult, starvation); 34: Isolda (adult, starvation); 34: Katherine (youth, starvation); 35: Saer (adult, starvation) | 2 | 50 | 5 / 1 / 0 / 1 | 29 | 3.8 to 0.4 |
| S-haiku55-e29 | Holt | the Scattering | 21 | 9: Adam (adult, a sudden illness); 10: Thomas (infant, a fever); 18: Sabina (adult, starvation); 19: Gilbert (adult, starvation); 20: Lucy (adult, starvation) | 1 | 26 | 3 / 1 / 0 / 0 | 13 | 16.6 to 0.0 |
| S-haiku55-e29 | Meade | the Scattering | 33 | 18: Rose (adult, starvation); 30: John (adult, starvation); 31: Cecily (elder, starvation); 32: Henry (elder, starvation) | 0 | 29 | 3 / 1 / 0 / 1 | 12 | 22.7 to 0.0 |
| S-haiku55-e29 | Strand | the Scattering | 35 | 24: Stephen (elder, old age); 32: Margery (elder, starvation); 32: Nicholas (adult, starvation); 34: Isolda (adult, starvation) | 0 | 50 | 3 / 1 / 0 / 1 | 14 | 11.9 to 0.0 |

### 4b. Deaths by kind, each run and people

| run | people | hunger | old age | illness | violence | birth | neglect | other | founders among them |
|---|---|---|---|---|---|---|---|---|---|
| ND1 | Ashfolk | 8 | 0 | 2 | 0 | 0 | 0 | 0 | 9 |
| ND1 | Reedfolk | 9 | 2 | 1 | 4 | 0 | 0 | 0 | 10 |
| ND2 | Ashfolk | 7 | 0 | 2 | 2 | 0 | 0 | 0 | 8 |
| ND2 | Reedfolk | 15 | 0 | 2 | 0 | 0 | 0 | 0 | 11 |
| ND3 | Ashfolk | 13 | 0 | 2 | 0 | 0 | 0 | 0 | 11 |
| ND3 | Reedfolk | 8 | 1 | 2 | 0 | 0 | 0 | 0 | 9 |
| ND7 | Ashfolk | 7 | 1 | 2 | 1 | 0 | 0 | 0 | 6 |
| ND7 | Reedfolk | 8 | 2 | 2 | 0 | 0 | 0 | 0 | 11 |
| ND8 | Ashfolk | 14 | 0 | 1 | 0 | 0 | 0 | 0 | 11 |
| ND8 | Reedfolk | 8 | 0 | 1 | 2 | 0 | 0 | 0 | 8 |
| ND9 | Ashfolk | 15 | 2 | 2 | 0 | 0 | 0 | 0 | 10 |
| ND9 | Reedfolk | 10 | 1 | 2 | 3 | 0 | 0 | 0 | 10 |
| ND10 | Ashfolk | 10 | 5 | 2 | 0 | 0 | 0 | 0 | 11 |
| ND10 | Reedfolk | 6 | 5 | 3 | 0 | 1 | 0 | 0 | 9 |
| MW1 | Ashfolk | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| MW1 | Reedfolk | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| MW2 | Ashfolk | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| MW2 | Reedfolk | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| F-haiku55 | Fallowmere | 9 | 1 | 1 | 0 | 0 | 0 | 0 | 11 |
| F-haiku55-s2312 | Fallowmere | 7 | 2 | 3 | 0 | 0 | 0 | 0 | 10 |
| F-haiku55-s2313 | Fallowmere | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 6 |
| F-haiku55-s2314 | Fallowmere | 9 | 0 | 2 | 0 | 0 | 0 | 0 | 11 |
| F-haiku55-s2315 | Fallowmere | 9 | 2 | 1 | 0 | 0 | 0 | 0 | 12 |
| F-haiku55-s2316 | Fallowmere | 13 | 0 | 0 | 0 | 0 | 0 | 0 | 12 |
| F-opus55 | Fallowmere | 0 | 2 | 2 | 0 | 0 | 0 | 0 | 3 |
| F-sonnet55 | Fallowmere | 6 | 2 | 1 | 0 | 0 | 0 | 0 | 8 |
| F-sonnet55-s2312 | Fallowmere | 0 | 2 | 3 | 0 | 0 | 0 | 0 | 5 |
| F-sonnet55-s2313 | Fallowmere | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 4 |
| F-heads-opus | Fallowmere | 2 | 3 | 0 | 0 | 0 | 0 | 0 | 4 |
| F-heads-opus-orig | Fallowmere | 1 | 2 | 1 | 0 | 0 | 0 | 0 | 4 |
| F-heads-fable | Fallowmere | 0 | 2 | 2 | 0 | 1 | 0 | 0 | 4 |
| F-haiku55-e29 | Fallowmere | 13 | 0 | 0 | 0 | 0 | 0 | 0 | 11 |
| S-haiku45 | the Scattering | 17 | 1 | 1 | 0 | 0 | 0 | 0 | 16 |
| S-haiku55 | the Scattering | 16 | 1 | 1 | 2 | 0 | 0 | 0 | 16 |
| S-haiku55-s2312 | the Scattering | 16 | 1 | 2 | 0 | 0 | 0 | 0 | 16 |
| S-haiku55-s2313 | the Scattering | 16 | 2 | 0 | 0 | 0 | 0 | 0 | 15 |
| S-haiku55-s2314 | the Scattering | 17 | 0 | 1 | 0 | 0 | 0 | 0 | 15 |
| S-haiku55-s2315 | the Scattering | 13 | 2 | 0 | 0 | 0 | 0 | 0 | 13 |
| S-haiku55-s2316 | the Scattering | 15 | 1 | 1 | 1 | 0 | 0 | 0 | 16 |
| S-opus55 | the Scattering | 9 | 3 | 5 | 0 | 0 | 0 | 0 | 10 |
| S-sonnet45 | the Scattering | 16 | 1 | 2 | 0 | 0 | 1 | 0 | 16 |
| S-sonnet5 | the Scattering | 10 | 3 | 3 | 0 | 0 | 0 | 0 | 13 |
| S-sonnet55 | the Scattering | 21 | 2 | 2 | 0 | 0 | 0 | 0 | 16 |
| S-sonnet55-s2312 | the Scattering | 23 | 1 | 1 | 0 | 0 | 0 | 0 | 16 |
| S-sonnet55-s2313 | the Scattering | 14 | 3 | 2 | 0 | 1 | 0 | 0 | 13 |
| S-heads-opus | the Scattering | 9 | 2 | 1 | 0 | 0 | 0 | 0 | 9 |
| S-heads-opus-orig | the Scattering | 10 | 2 | 2 | 0 | 0 | 0 | 0 | 11 |
| S-heads-fable | the Scattering | 15 | 2 | 3 | 0 | 0 | 0 | 0 | 14 |
| S-haiku55-e29 | the Scattering | 13 | 2 | 3 | 0 | 0 | 0 | 0 | 16 |
| F0-haiku45 | Fallowmere (earlier build) | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 1 |
| F0-haiku55 | Fallowmere (earlier build) | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 1 |
| F0-sonnet45 | Fallowmere (earlier build) | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 2 |
| F0-sonnet5 | Fallowmere (earlier build) | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 2 |
| F0-sonnet55 | Fallowmere (earlier build) | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 1 |

### 5. Checks

Conceptions with no mutual try on record (a check on reading tries from turns.jsonl; should be 0): .

Refused tries, by reason, all runs: you gave birth lately and cannot conceive yet: 69; you must both be grown adults: 49; you are with child already: 31; Beatrice is with child already: 14; Sabina is with child already: 12; Margery is with child already: 11; Emma is with child already: 8; Cecily is with child already: 8; Isolda is with child already: 6; Agnes is with child already: 6; Avice is with child already: 5; Joan is with child already: 4.
