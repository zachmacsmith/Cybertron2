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
