# Births and deaths by model, the monocultures

Written by births_deaths.py. Rates per 100 person-days over each run's window, mean (SD across runs) for a model with repeats. pd/fd: person-days per founder-day.

| World | Model | Runs | pd/fd | Tries | Conceptions | Births | Starvation deaths | Other deaths | Conceptions per try |
|---|---|---|---|---|---|---|---|---|---|
| Fallowmere | Opus 5.5 | 1 | 1.05 | 7.00 | 0.79 | 0.66 | 0.00 | 0.53 | 0.11 |
| Fallowmere | Sonnet 5.5 | 3 | 0.85 | 3.06 (2.26) | 0.47 (0.33) | 0.40 (0.23) | 0.61 (0.61) | 0.45 (0.39) | 0.15 |
| Fallowmere | Haiku 5.5 | 6 | 0.43 | 0.89 (1.15) | 0.18 (0.27) | 0.18 (0.27) | 3.28 (1.90) | 0.65 (0.57) | 0.14 |
| The Scattering | Opus 5.5 | 1 | 0.88 | 11.79 | 1.42 | 1.42 | 1.28 | 1.14 | 0.12 |
| The Scattering | Sonnet 5.5 | 3 | 0.79 | 7.21 (0.72) | 1.48 (0.15) | 1.43 (0.08) | 3.05 (0.85) | 0.68 (0.20) | 0.21 |
| The Scattering | Haiku 5.5 | 6 | 0.59 | 4.97 (2.61) | 0.67 (0.16) | 0.67 (0.16) | 3.31 (0.45) | 0.54 (0.26) | 0.15 |

## Sonnet 5.5 (3 runs) against Haiku 5.5 (6 runs): exact two-sided permutation p on the per-run rates (84 splits)

| World | Tries | Births | Starvation deaths | Other deaths |
|---|---|---|---|---|
| Fallowmere | 0.071 | 0.214 | 0.048 | 0.571 |
| The Scattering | 0.167 | 0.012 | 0.631 | 0.44 |

Not corrected for the eight tests (Holm would leave none below 0.05; the Scattering's births, at the smallest p 84 splits allow, come
closest at 0.096). Opus 5.5 has one run a world and is not tested.
