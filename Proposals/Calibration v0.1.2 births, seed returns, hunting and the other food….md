---
id: docs/cybertron2/proposals/calibration_v0_1_2.md
kind: proposal
updated: "2027-01-01"
---
# Calibration v0.1.2: births, seed returns, hunting and the other food sources

*proposal · retrospective, accepted: D5-33 (the direction, Zach's words); the values are min · `docs/cybertron2/proposals/calibration_v0_1_2.md`*

> The engine as v0.1.2 (engine_versions.md, [[D5-34 The engine carries a version|D5-34]]). What changed, from what, and the evidence:


**Status:** retrospective, accepted: [[D5-33 Calibration v0.1.2|D5-33]] (the direction, Zach's words); the values are mine, built overnight 14 Dec ([[W-226 Overnight 14 Dec|W-226]]), for
Zach to confirm or change after the test runs
**Owner:** bench (the hunting and murrain rows are in 37.2's tables, `wild/methods.py` and `wild/kinds.py`: changed under [[W-226 Overnight 14 Dec|W-226]]
and named to 37.2 on the board)

## Summary

The engine as v0.1.2 (engine_versions.md, [[D5-34 The engine carries a version|D5-34]]). What changed, from what, and the evidence:

| Lever | Where | v0.1.1 | v0.1.2 | Why (overnight_14dec/) |
|---|---|---|---|---|
| Conception a night, units u | `LIFE conceive` | 0.8 (1 - e^(-0.5u)): 0.32 at 1 unit, 0.51 at 2 | 0.9 (1 - e^(-1.0u)): 0.57 at 1, 0.78 at 2 | births 1.18 per 40 fertile woman-days against about 2.4 for replacement; peoples that held 1.81 (demography.md §5) |
| Sowing's base return | `PHYSICS farming.ratio` | 3x seed (4.5x on broken ground) | 4x (5.5x) | fields 0.36 meals a unit net against about 1.6 nominal (food_returns.md §6); no farmer made a surplus (§25) |
| Weeding's ceiling | `weed_max`, `weed_tau` | +50%, tau 8 units a plot | +100%, tau 6 | the ceiling good tending reaches (Zach: "raise probably the baseline and the ceiling") |
| Rot after the reaping window | `rot` | 0.25 a night | 0.2 | untended sowings lost about 45% (seed_return_findings.md) |
| Manure's level | `manure` | soil toward 1.15 | toward 1.3 | the ceiling |
| A master farmer | `master_yield` | x1.2 | x1.35 | the farmer's trade an edge worth having |
| Gathering wild food | `gather wild food`, `forage` base | 1.2 | 1.8 | 0.16 meals a unit, the most acts of any source (§12) |
| Hunting: the take | `wild/methods.py TAKE_BASE` | hunt 0.25, stalk 0.06, drive 0.1, den 0.2 | 0.4, 0.1, 0.16, 0.3 | hunting 0.08 meals a unit, the weakest source (§13) |
| Hunting: meetings | `wild/kinds.py HUNT meet` | 0.21 | 0.3 | as above |
| The weir's first section | `WATER_WORKS weir first share` | 0.30 of the stretch's fish | 0.20 | 17 meals a take; 14% of all food from two weirs (§11) |
| Hot-smoked fish and meat | `KEEP_DAYS` | 7 days | 14 | 17% of each spoilt; the autumn catch lost before winter (§20) |
| Calving | `PHYSICS cattle.births` | 0.7 a cow a year | 0.8 | herds fell by half (§2, §18) |
| Murrain | `wild/kinds.py DISEASES murrain mortality` | 0.45 | 0.3 | beasts worth 4,867 meals died, 534 eaten (§18) |

Expected effects (first order, people acting as they did): births per 40 fertile woman-days 1.18 to about 1.5 at today's
partnering and trying, 1.81 to about 2.25 for peoples that held (demography.md §11); a woman trying on half her nights over her
adult span 1.96 to 2.9 births; a plain sowing 4.26x to about 5.7x seed, a weeded, manured, master farmer's from about 9x to about
15x; gathering about 0.24 meals a unit, hunting about 0.15 to 0.25. Nothing here makes a household that does not work its food
fed: a gatherer still needs most of its labour, and the fields need sowing, weeding and reaping in time.

## The proposal

The table above, as built. Left as they are, and why:
- **The 7-night cycle** (pregnancy 4, gap 2 at lifespan 64) sets the births ceiling (about 5 per 40 fertile woman-days); the
  odds barely raise it. What limits births in the runs is partnering (48% of fertile woman-days had a partner) and how often
  couples try (a third of their nights): the worlds' founders (bicultural_world_3.md) answer the first; the second is the
  players'.
- **Food values** (grain 0.7, fish 0.46, meat 0.6 meals a kg): set from real values ([[D2-258 The food values are put on one physical basis|D2-258]]); the yields were tuned instead.
- **Fish stocks, snares, angling, milk a cow, slaughter's meat**: on their nominal, and stocks were not depleted (§14, §15, §19).
- **Fox and stoat raids on hens** (84% of hens lost): a real pressure; worth a look, not changed tonight.

## Why

Zach, 14 Dec: "I want you to codesign (a) calibration fixes of increased birth success rates, higher returns on seed (raise
probably the baseline and the ceiling) as well as some tweaks to hunting etc and other sources" ([[D5-33 Calibration v0.1.2|D5-33]]).

## Alternatives considered

- **A standing try** (a couple who try once go on trying each night they share a bed, until one stops): would answer how seldom
  couples try, the larger loss, but changes what a person chooses each day; for Zach.
- **Ploughing over fresh seed as harrowing** (seed_return_findings.md option (a)): [[D5-29 A plough or hoe never turns a standing crop under unasked|D5-29]] already stops the plough turning a crop
  under unasked; runs 9 and 10, with it, reaped 2.7x to 3.7x seed.
- **Seed ratio 3 to 5 alone** ([[Q-253 Raise seed return or birth rate first|Q-253]]'s first proposal): raises the floor but not the reward for tending, which is where the models
  differ.
- **A longer lifespan:** fewer generations in 200 days.

## Open questions

1. The values, after the Twinmere test runs ([[W-226 Overnight 14 Dec|W-226]]).
2. Whether a standing try should be built.
3. The weir: whether 0.20 leaves it worth building (no one has built one in any run).

## Affects

`docs/cybertron2/spec/agents/` (life: conception), `spec/economy/production.md` (farming, gathering, hunting, keeping),
`spec/economy/livestock.md` (calving, murrain).

## History

- 14 Dec 2026 (bench, [[W-226 Overnight 14 Dec|W-226]]): built overnight at Zach's request, from the survival, fertility and food readings of every main run
  (overnight_14dec/demography.md, food_returns.md); conception committed first (112c08b8), the food values after.

## Sources

docs/review/40_bicultural/overnight_14dec/ (demography.md, food_returns.md, mechanics.md); seed_return_findings.md; [[Q-253 Raise seed return or birth rate first|Q-253]]; [[D5-33 Calibration v0.1.2|D5-33]].
