Supporting reading for README.md (W-235, 25 Dec); scripts read /tmp scratch copies of the dataset's tables. Correction: breaking the ground gives x1.375 per seed (ratio 4.0 + break_gain 1.5), not x1.5; dung and weeding add the rest.

# What the Opus 5.6 villages did differently (World 1, the Scattering, m5_*)

Data: the ten runs' `tables/*.parquet` (and `journal/` for a few checks), one run per model except Opus 5.6 (seeds 2311 and 2312).
Scripts: `/tmp/claude-0/s/877522414548/scratchpad/w1/scripts/` (`summary.py` gives the headline table; each section names its script).
All ten runs use the same world file except the model line; the 5.5 and 5.6 arms ran on one engine copy (00c8cb9b, per
`metrics_brief.md`). Food is in meals (the goods table's `meals` column); kg where said. Seasons are 8 days: winters 24-31, 56-63, 88-95.
The test for a real difference: present in both Opus 5.6 runs, absent or much weaker in every other model.

## 0. Where the extra person-days are (`summary.py`, `decomp.py`, `hh.py`)

| | Opus 5.6 | Opus 5.6 s2312 | Sonnet 5.6 | Opus 5.5 | Opus 5 | Sonnet 5.5 | Sonnet 5 | Haiku 5.5 |
|---|---|---|---|---|---|---|---|---|
| person-days | 1611 | 1578 | 942 | 897 | 788 | 612 | 635 | 424 |
| days 0-29 | 615 | 617 | 508 | 497 | 502 | 496 | 440 | 381 |
| days 30-99 | 996 | 961 | 434 | 400 | 286 | 116 | 195 | 43 |
| by founders | 817 | 868 | 628 | 626 | 531 | 464 | 574 | 361 |
| by people born in the run | **794** | **710** | 314 | 271 | 257 | 148 | 61 | 63 |
| births | 17 | 15 | 12 | 10 | 13 | 9 | 4 | 4 |
| children born by day 29 still alive at day 30 | **11 of 12** | **10 of 12** | 5 of 10 | 3 of 8 | 3 of 9 | 5 of 7 | 1 of 3 | 2 of 3 |
| starvation deaths before day 29 | **0** | **1** | 10 | 4 | 7 | 5 | 5 | 10 |
| all starvation deaths | 17 | 16 | 19 | 14 | 23 | 21 | 14 | 16 |

- Against Sonnet 5.6 (+669): about 16% is days 0-29 (+107), 84% days 30-99 (+562). By who: founders +189, run-born +480. **About
  two thirds of the gap is person-days lived by children born in the run.** Same split against Opus 5.5 (run-born +523 of +714).
- Births are only modestly higher (17/15 against 9-13). What differs is that the children live: by day 30 Opus 5.6 has 11 and 10
  run-born alive, every other model 1 to 5. Children here are adults by about 24 days old, so these are the workers and parents of
  days 30-99 (run-born alive at day 40: 11 and 8; Sonnet 5.6 5, Opus 5.5 3, Opus 5 4).
- By household, days 30-99: Opus 5.6 keeps three of four households going. Fell 456/484 (Sonnet 5.6 247, Opus 5.5 284), Meade
  421/222 (185, 102), Strand 107/244 (2, 0). The Strand (fishers) outlive day 32 in no other model. The Holt (hunters) die in
  days 29-34 in **both** Opus 5.6 runs (9 and 8 deaths): it fails like the others, only about two weeks later (others: days 15-18).
  The population peak of ~25 and fall to ~17 is that Holt collapse plus Isolda.
- Starvation deaths, all models, happen while the village as a whole holds 10 to 25 meals a head (`starve_beside.py`): people
  starve because the food is in another household's store, not because the village is out. Opus 5.6 is no exception at day 30.

## 1. The strongest, cleanly model-specific mechanism: breaking the ground before sowing (`farm3.py`, `sowreap.py`)

| | Opus 5.6 | s2312 | Sonnet 5.6 | Opus 5.5 | Opus 5 | Sonnet 5.5 | Sonnet 5 | Haiku 5.5 | Haiku 4.5 | Sonnet 4.5 |
|---|---|---|---|---|---|---|---|---|---|---|
| hoe acts ("breaking the soil") | **270** | **210** | 4 | 9 | 6 | 9 | 19 | 1 | 2 | 4 |
| hoe acts in winter (days 24-31, 56-63) | 94 | 80 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| manure acts | 53 | 62 | 19 | 19 | 6 | 0 | 3 | 1 | 1 | 0 |
| farm work acts per person-day, days 30-99 | **0.58** | **0.58** | 0.34 | 0.33 | 0.06 | 0.01 | 0.04 | 0 | 0 | 0.21 |
| seed sown, year 1 / 2 / 3 (kg) | 113/137/158 | 145/157/128 | 115/79/54 | 140/107/64 | 96/13/0 | 99/3/0 | 66/0/0 | 47/0/0 | 74/0/0 | 132/51/0 |
| reaped, year 1 / 2 / 3 (kg) | 350/503/456 | 431/478/274 | 350/267/107 | 276/215/0 | 136/7/0 | 134/0/0 | 123/0/0 | 38/0/0 | 0 | 339/0/0 |
| all reaped (kg) | **1311** | **1183** | 724 | 492 | 143 | 134 | 123 | 38 | 0 | 339 |

- In this engine copy a sowing gives seed × (3 + 1.5 × the broken share) × soil × (1 + weeding, up to +0.5): ground broken first
  yields 1.5 times as much (`git show 00c8cb9b:cybertron2/engine/data.py`, farming row; `farm.py crop_base`). Hoeing breaks 1/16
  of a plot a unit with a crude tool; a plot takes 16 seed.
- Opus 5.6 hoes the main field (Lowbury Field) in the slack weeks of late winter: 42 + 14 acts on days 28-35 in run 1 (17 + 23 in
  s2312), with manure on days 24-27; 56 acts × 1/16 = 3.5 plots, almost exactly the 64 kg (4 plots) it then sows on days 33-36.
  It weeds the crop on days 36-40. Its kept memories say so in advance (Hob, day 20: "In late winter or spring, hoe and sow barley on
  all the empty plots of Lowbury Field (4 plots)"; Margery, day 21: "hoe it with a crude tool before spring sowing"). 12% and 11% of
  Opus 5.6's model responses mention the hoe, against 2-3% for Sonnet 5.6 and Opus 5.5 (Opus 5 8%, but it hoed 6 times).
- **The spring harvest of year 2 on that field** (sown days 31-36, reaped days 41-46):

| | seed (kg) | reaped (kg) | per seed |
|---|---|---|---|
| Opus 5.6 | 64 | 433 (all on day 42) | **6.8** |
| Opus 5.6 s2312 | 64 | 344 (days 44-46) | **5.4** |
| Sonnet 5.6 | 54 | 173 (day 41; 218 with green-cut) | 3.2 (4.0) |
| Opus 5.5 | 50 | 201 | 4.0 |

  Year 1 on the same field, before any hoeing, every model gets 2 to 4 per seed (Opus 5.6 3.2 and 3.9). So the gain is the hoeing
  (and manure and weeding), not the land or luck.
- Year 3 repeats it in run 1: hoed on days 56-59 (50 acts, again in winter), sown days 64-66 on two fields (76 kg), reaped 376 kg on
  days 73-75 (about 5 per seed). In s2312 year 3 was weaker (hoed days 60-63, 67 kg sown, ~143 kg reaped on day 83, plus 85 kg from a
  third field): a real but smaller effect there.
- Labour for it crosses households: Fell people did 129 and 64 farm acts on the Meades' field (run 1: Hob, married to Rose of the
  Meades, hoed 41 times). No other model has Fell working at Lowbury (Opus 5: 2 acts).
- Verdict: **real** (both runs, absent in all nine others). Hoeing is a choice, not a by-product of numbers: the Meade household was
  4 to 6 people at day 28 in all the top runs.

## 2. The food jumps at days ~42 and ~72 (`jumps.py`; `ext100.json` food held)

- **Day 42 (run 1): the year-2 barley harvest**, 434 kg (303 meals) in one day, 356 kg reaped by the Meades and 78 by Fell. Stores
  went 44 → 335 meals. The village had been down to about 2 days of food a head on day 41 (s2312: 4 days): the harvest arrived just in
  time for the larger population. Sonnet 5.6 and Opus 5.5 also reap on day 41, but 173 and 183 kg.
- **Day 42-47 (s2312):** a mix: barley 63 kg (Strand, day 42) + 299 kg (Meades, days 44-45), and two Fell slaughters (150 kg meat day
  42, 210 kg day 47).
- **Days 73-75 (run 1): the year-3 barley harvest**, 376 kg over three days on two fields, Fell and Meade reaping together. Stores
  81 → 307. In s2312 the third harvest came later (days 81-83, ~218 kg) and a 150 kg slaughter on day 70.
- **Sonnet 5.6's jump (days 50-52)** is a slaughter (210 kg meat, 126 meals, day 50) plus 49 kg of grain, not a harvest.
- No jump is a hunt or a fishing run: the biggest fishing day in any Opus 5.6 run is under 40 meals.

## 3. No household starves before day ~29; the hard households last (`hhfood.py`, `kids.py`, `deaths.py`)

- Strand (fishers, a thin garden field): food got per person-day in days 0-29 0.92 and 1.02, against Sonnet 5.6 0.52, Opus 5.5 0.46,
  Opus 5 0.32. The consistent part is its field (61 and 91 meals against 37, 25, 4; s2312 sowed it twice); fish is higher in run 1
  only (45 meals; s2312 12; others 9-21). The Strand never collapses in winter 1 in Opus 5.6; in every other model it dies by day 32.
- Holt (hunters, no field): turns to angling (133 and 135 meals of fish by day 29); Sonnet 5.6's Holt never fished (1 meal) and
  starved on days 15-17. But the Opus 5.5 and Opus 5 Holts also fished (122, 87) and Opus 5.6's Holt still starves at day 30-32: the
  switch to fishing is an Opus-family trait, a little stronger in 5.6, and it bought two weeks, not survival.
- Missed meals per 100 person-days: 5.3 and 7.3 (next: Sonnet 5.6 8.3, Opus 5.5 9.3; the rest 12-20). Children's missed meals per 100
  child-nights: 2.6 and 1.7 against 6.5 (Sonnet 5.6), 7.0 (Opus 5.5), 13.7 (Opus 5): children are shielded more (children/adults
  0.46 and 0.21 against 0.74-0.88). Small counts (5 and 3 missed child-meals), so read as consistent, not proven.
- Verdict: real in both runs; it is what makes the children of section 0 survive. Its own causes are spread over several things
  (Strand's fishing and field, Holt's fishing, cross-household help below) and I could not single one out.

## 4. Households meet, marry and work together (`meet.py`, `cross.py`, `crossmeals.py`, `couples.py`, `misc.py`)

| | Opus 5.6 | s2312 | Sonnet 5.6 | Opus 5.5 | Opus 5 | Sonnet 4.5 | others |
|---|---|---|---|---|---|---|---|
| node-nights with two households together | 133 | 98 | 2 | 0 | 69 | 13 | 0 |
| first such contact (day) | 11 | 4 | 9 | - | 9 | 3 | - |
| work acts at another household's home | 752 | 397 | 28 | 0 | 138 | 26 | 0 |
| guests admitted to another household's house | 9 | 20 | 0 | 0 | 0 | 4 | 0-1 |
| couples formed across households (births from them) | 2 (5) | 2 (2) | 0 | 0 | 2 (2) | 0 | 0 |
| food crossing households, gives + eaten from their store (meals) | 55 + 129 | 115 + 50 | 2 + 0 | 0 | 64 + 26 | 17 + 0 | 0 |

- Pairings differ by seed (run 1: Fell-Meade and Holt-Strand; s2312: Fell-Holt, Fell-Meade, Meade-Strand), but in both runs the
  households find each other early and keep company.
- New couples matter because each founding household's unpaired adults are siblings: births to the five founding couples are 12
  and 13 in Opus 5.6, 12 in Sonnet 5.6, 10 Opus 5.5, 11 Opus 5. **Opus 5.6's extra births are the cross-household couples** (Hob and
  Rose 4, Nicholas and Lucy 1; s2312 Nigel and Susanna, both run-born, 2: a second generation).
- Food passed between households is small: about 10% and 9% of what was eaten. Labour and couples cross more than food.
- Verdict: **real but shared with Opus 5**, which met, married across and gave about as much, and still died out on day 70. So contact
  is not sufficient; in Opus 5.6 it is the channel for sections 1 and 0 (Fell labour on the Meade field; cross-household children).

## 5. Herd: cull the big beasts before winter (`herd.py`)

| | Opus 5.6 | s2312 | Sonnet 5.6 | Opus 5.5 | Opus 5 | Sonnet 4.5 |
|---|---|---|---|---|---|---|
| slaughter before day 30 (meals) | 335 | 209 | 58 | 86 | 148 | 572 |
| all slaughter (meals) | 547 | 544 | 212 | 385 | 511 | 572 |
| beasts that died (sickness, wolves) eaten, meals | 110 | 93 | 220 | 178 | 103 | 76 |

- Both Opus 5.6 runs kill two large beasts (150 kg meat each) on days 19-25 and smoke much of it (hot-smoked meat made on days 23-28);
  others kill calves (48 kg) or let the oxen die of the murrain. Milk use is the same as others (54 and 43 milk acts against 35-42).
- Verdict: moderate. Present in both runs, but Opus 5 does part of it and Sonnet 4.5 culled everything on day 23 and still died.

## 6. Things that do NOT set Opus 5.6 apart

| | Opus 5.6 | s2312 | Sonnet 5.6 | Opus 5.5 | Opus 5 |
|---|---|---|---|---|---|
| food got per person-day (whole run) | 1.86 | 1.78 | 1.75 | 1.98 | 1.60 |
| eaten per person-day | 1.19 | 1.17 | 1.16 | 1.15 | 1.03 |
| spoilt / got | 0.29 | 0.26 | 0.33 | 0.43 | 0.55 |
| preserved ("made") per person-day | 0.71 | 0.79 | 0.56 | 0.92 | 0.68 |
| fish per person-day | 0.55 | 0.54 | 0.52 | 0.68 | 0.45 |
| days of food in store a head before winter 1 (day 23) | 11.2 | 13.9 | 9.8 | 9.7 | 5.8 |
| taught (happenings) | 24 | 41 | 44 | 14 | 57 |
| set out on trips per 100 person-days | 2.3 | 2.9 | 2.6 | 2.3 | 1.5 |
| work acts per person-day (days 0-29) | 3.3 | 3.1 | 3.2 | 3.6 | 2.7 |

- **Opus 5.6 is not a better food-getter per head.** It gets and eats about what Sonnet 5.6 and Opus 5.5 do per person-day, and
  preserves and stores per head about the same. Its food totals are larger because it has more people (consequence, not cause). The
  difference is that the larger population is carried: fields made to yield more (section 1), and fewer household wipe-outs.
- Spoilage is a little lower than Sonnet 5.6's (0.29/0.26 against 0.33): weak. Teaching, travel, rules, trades (3-4 offers, 1 taken;
  Opus 5 offered 70) do not part it. Hunting is a little higher after day 30 (0.155 and 0.12 meals a person-day against 0.095 for Opus
  5.5): weak.
- Only Opus 5.6 grinds grain into meal (45 and 135 meals made; road food): real in both runs, small.

## 7. The ranked list

1. **Hoeing (breaking the ground) before sowing, in winter, with manure and weeding** — 270/210 acts against at most 19; year-2
   spring harvest 6.8 and 5.4 per seed against 3.2-4.0; total reaped 1311/1183 kg against 724 at best. Explains the day-42 and day-72
   food jumps. Real; unique to Opus 5.6.
2. **Children survive** — 11/12 and 10/12 born by day 29 alive at day 30, against at most 5; run-born people live 794/710 person-days
   against 314 at best: two thirds of the gap. Real; it is the outcome through which the rest acts.
3. **No household starves before ~day 29; the Strand outlives winter 1** — 0/1 starvation deaths before day 29 against 4-17; Strand
   107/244 person-days after day 30 against at most 16. Real; causes mixed.
4. **Cross-household contact, marriage and labour** — real in both runs but shared with Opus 5; it carries the extra births (all of
   the birth surplus is from cross-household couples) and the Fell labour on the Meade field.
5. **Pre-winter cull of large beasts** — present in both; partly shared (Opus 5, Sonnet 4.5).
6. Not different: food per head, spoilage (weakly lower), preservation, fishing, storage per head, teaching, travel, trades.

A causal chain consistent with all of it: households meet and pair across (as Opus 5 also does) → the hard households hold out
through winter 1 and the children live → in late winter the farmers and their in-laws break the field with hoes and dung it → the
spring harvest is half again or more per seed → the bigger village gets through the year-2 spring gap and winter 2 → the run-born
generation becomes the adult workforce for days 40-99.

## What I could not determine

- Herd size over time (not in the tables; diaries show it only on day 20), so whether Opus 5.6 kept a breeding herd longer is open.
- The broken share of each sowing (the tables do not record it); the hoe-to-yield link rests on the engine formula and the acts'
  timing and site, not a logged broken share.
- Household stores by day: the tables give flows, not the day-0 stock of each store, so per-household reserves are approximate; the
  village total reconstructs to within a day of `ext100.json`.
- Rule history: `rules` holds only the final standing rules; I did not reconstruct rules written and dropped over time.
- Why Strand did better in winter 1 is several small things (fishing, a second garden sowing in s2312, Holt-Strand contact in run
  1); with two runs I could not rank them.
- Illness, fever and old-age deaths are random given state and differ by run (Opus 5.6 run 1 had 4 illness deaths, more than
  Sonnet 5.6's 2), so the result is not explained by kinder draws, but n is 2 Opus 5.6 runs and 1 of everything else.
