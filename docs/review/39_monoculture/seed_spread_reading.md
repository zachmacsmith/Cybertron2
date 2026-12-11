# Haiku 5.5 across six seeds (11 Dec 2026)

Five more Haiku 5.5 runs in each world, seeds 2312 to 2316, each on its world's original engine (Fallowmere 008566eb, the
Scattering 00c8cb9b), with the original arm (seed 2311): six per world. Script `seed_spread.py`, chart `seed_spread.png`, numbers
`seed_spread.json`. Windows as on the cost charts: Fallowmere days 0 to 59, the Scattering 0 to 49. All published.

| | Fallowmere (12 founders) | The Scattering (16 founders) |
|---|---|---|
| Person-days per founder-day | mean 0.44, sd 0.13, 0.27 to 0.61 | mean 0.59, sd 0.05, 0.53 to 0.66 |
| Missed meals per 10 person-days | mean 2.06, sd 0.73, 1.40 to 3.41 | mean 1.72, sd 0.11, 1.54 to 1.80 |
| Alive at the window's end | 0, 0, 1, 1, 2, 6 | 0, 0, 0, 1, 1, 5 |
| Cost | $0.94 to $2.42 | $2.25 to $3.05 |

The reading:

- Alive at the end is mostly noise: 0 to 6 in Fallowmere and 0 to 5 in the Scattering from one model and one map. Person-days and
  missed meals are the measures to read.
- Fallowmere is much noisier than the Scattering (person-days sd 0.13 against 0.05).
- Opus 5.5, Fable heads and Opus heads lie far outside Haiku's spread in both worlds, on both measures.
- Sonnet 5.5 against Haiku 5.5 is the close one. In Fallowmere Sonnet's person-days (0.68) is above all six seeds but near the best
  (0.61), and its missed meals (1.39) equal the best seed (1.40). In the Scattering its person-days (0.75) clears the best seed (0.66)
  and its missed meals (1.51) sit just under the best (1.54).
- The Scattering's older models against Haiku 5.5 on missed meals: Sonnet 5 1.88 and Sonnet 4.5 2.08 lie above all six seeds (max
  1.80); Haiku 4.5 2.47 well above. The ECI ordering on missed meals survives Haiku's seed spread. On person-days Sonnet 4.5 (0.62)
  lies inside Haiku's range.
- Limit: the other models have one run each. Haiku's spread is a guide to theirs, not a measure of it.

## The food jumps in the Scattering (11 Dec)

Zach: "Compare some of the jumps: Is this them making specific different choices?" Every jump in food held of more than about 60
meals is the Fell household (the one household with cattle, at Highcairn) slaughtering a beast; read from each run's turns.jsonl.

| Seed | Slaughters (day, beast, who) | Fell's last day | Alive at day 49 |
|---|---|---|---|
| 2311 | 26 cow (Avice) | 39 | 0 |
| 2312 | 20 calf (Hob), 22 cow (Avice), 22 cow (Ralph) | 39 | 0 |
| 2313 | 19 calf (Avice), 29 cow (Beatrice), 39 cow (Ralph) | 49 | 1 (Fell) |
| 2314 | 28 bull, 30 cow, 40 calf (all Ralph) | 49 | 1 (Fell) |
| 2315 | 27 calf, 35 calf, 39 cow (all Ralph) | 49 | 5 (four Fell, one child) |
| 2316 | 22 calf, 27 calf (both Avice) | 45 | 0 |

- The same decision in every run: the Byre's hay falls under the household's floor of 20 and the store is near empty, around the
  turn from autumn to winter (autumn ends day 23), and someone kills a beast "to spare the herd" and feed the house. It is reactive,
  not a cull planned in autumn.
- What differs is which beast (calf 48 kg of meat, cow 150, bull 210), when (days 19 to 30 for the first), and how many; these follow
  when the hay runs out and what the herd has already lost, more than any different plan.
- Fell is the last household alive in every run; every survivor at day 49 is Fell's (or a child). The other three households are gone
  by days 8 to 39. The meat goes into Fell House's store only: no run passes any to another household.
- The size of the jump does not order the outcome: 2314 took the most meat (bull, cow and calf, 408 kg) and kept one person; 2315
  kept five with two calves and a cow (246 kg).
