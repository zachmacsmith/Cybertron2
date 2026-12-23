# Measuring the models: where the statistics stand (brief, 23 Dec 2026)

A hand-over for an agent thinking about better metrics. It says what is run, what is measured, what has been tried, what each
attempt showed, and what is still unsolved. Zach's question behind all of it: **how much better does a society do when it is run
by one model rather than another, in a way that holds across worlds?**

Every script named here is in `docs/review/39_monoculture/` unless it says `40_bicultural/`. Run data is in `/home/user/mono1/`
(local) and on Hugging Face (`zachmacsmith/cybertron2-runs`).

## 1. The experiments

### Monocultural worlds: every person is played by the same model

| World | Founders | Notes |
|---|---|---|
| Fallowmere (World 1) | 12 (3 adult couples, youths, children) | rich; even weak models live a while; "saturates" |
| the Scattering (World 5) | 16 (5 adult couples, youths, children) | harsh, households far apart and never meet |

- Five models, **one main run each**, seed 2311: Opus 5.6, Sonnet 5.6, Opus 5.5, Sonnet 5.5, Haiku 5.5. Each extended to day 99
  (`ext100.json`), except the Sonnet 5 run (m5_sonnet5), still waiting at day 50.
- Older models also ran: Haiku 4.5, Sonnet 4.5, Sonnet 5 (the ECI charts use them).
- **Repeat runs for seed noise:** Haiku 5.5 (6 seeds in all) and Sonnet 5.5 (3 seeds), up to about days 49 to 59
  (`seed_series.json`). No repeats of the 5.6 models or of Opus.
- Engine copies: the monocultures run older engines (00c8cb9b, 008566eb) with conception 0.8 × (1 − e^(−0.5 × units)) a night.

### Bicultural world: Wealdmarch, two peoples side by side

- Two peoples, the Ashfolk and the Reedfolk, 32 founders each, 8 households each, identical ages and sexes, different land and
  starting food (977 vs 954). Seed 3984; engine v022 (conception 0.9 × (1 − e^(−units))).
- **Only each household's head plays the named model; everyone else is Haiku 5.5.** So the effect of the model is diluted.
- **Every pairing is run both ways round** (Zach: "you should be doing 4 runs bc u should do swapped as well"), so each model has
  one run in each village:

| Run | Ashfolk heads | Reedfolk heads |
|---|---|---|
| 10 | Opus 5.5 | Opus 5.6 |
| 12 | Opus 5.6 | Opus 5.5 |
| 11 | Sonnet 5.6 | Sonnet 5.5 |
| 13 | Sonnet 5.5 | Sonnet 5.6 |
| 4, 5 | Fable 5.2 against Opus 5.5, swapped (earlier, 100 days) | |
| 6, 6b | all Haiku 5.5 (identical setups, different only by API randomness: the noise measure) | |
| 7, 7b | all Haiku 5.5, worded as one people | |
| 8, 9 (+14, 15 swapped) | Sonnet heads against all-Haiku and against Opus; waiting at the weekly limit | |

- **The Haiku 5.5 cell in Wealdmarch is the all-Haiku run 6**, not a heads run against a rival. So it is a different kind of
  comparison from the other four models' cells.
- **Each Wealdmarch cell also depends on the opponent.** Opus 5.5's two values come from playing against Opus 5.6; Sonnet 5.5's
  from playing against Sonnet 5.6. The two peoples share a river and can trade, raid or help, so a model's number is partly the
  rival's doing. Ignored so far; noted as a source of dependence.

### Life rules that shape every metric (engine LIFE table)

- Lifespan 64 days. Infant to age 4, child to 12, youth to 24, adult to 64, then elder. Only adults try for children.
- Pregnancy 4 days; a 2-day gap after a birth, so at most one child per woman every 7 days.
- Founders age through: all are elders by about day 53, and many die of old age after day 80. Late falls in the Opus runs are
  mostly old age (22 founders in run 10, 15 in run 12, after day 80).
- Cold spells on days 24–31, 56–63 and 88–95 in every Wealdmarch run.

## 2. What is measured

### The outcome: person-days lived

- **Main outcome:** person-days lived, the sum of people alive at each dawn from day 0 to a day H (H = 98, the last day every
  panel has for every model). It counts both growth and survival, and does not hinge on one end day the way "alive at day 99"
  does.
- **Secondary outcomes:**
  - people alive at H (the end state);
  - deaths from hunger;
  - missed meals per 10 person-days (a rate: hunger, not size);
  - conceptions and births;
  - food held.

### The estimand

θ_m = Σ_w π_w [ E ln Y(m, w) − E ln Y(Opus 5.5, w) ]

- Y is person-days, w a world (Fallowmere, the Scattering, Wealdmarch), and π_w the world weights (equal so far).
- In Wealdmarch, ln Y(m) is the mean over the model's two villages: its crossover position.
- Read it as: how much more life a model's society produces than Opus 5.5's, as a typical ratio across these worlds.
- **Estimator:** the plug-in with one run per cell. It is unbiased with fixed weights and consistent as runs per cell grow.
- **It does not generalise to other worlds.** That needs worlds drawn at random from some population, and the floor on its error
  is τ/√k (τ the between-world spread, k the number of worlds). With k = 3 that floor is large.

### Why log ratios

- They are scale-free: founder count and world size drop out.
- Gaps between models do not depend on the baseline. Any baseline gives the same pairwise ratios; only the zero, the shape of the
  lines over time and the significance change.
- Opus 5.5 is the baseline. It lives in every world, is not extreme, and is not distorted early on. Other baselines were compared
  in `baselines.py` / `baselines.png`. Sonnet 5.5 and Haiku 5.5 die out or flatten early, which distorts the ratios.

### Noise

Seed noise is the σ of the log person-days of one run.

| World | at day 69 | at day 98 |
|---|---|---|
| Fallowmere | 0.27 | |
| the Scattering | 0.074 | |
| Wealdmarch | 0.063 | 0.104 |

- **The two peoples of one Wealdmarch run move together.** Run 6 against 6b moved almost in lockstep: the design effect of a shared
  world. So Wealdmarch counts as one world, not two panels.
- **Asymmetry between the villages**, ln(Ash/Reed) in person-days at day 69:
  - −0.16 and −0.17 in the all-Haiku runs 6 and 6b;
  - +0.03 and +0.10 in runs 7 and 7b;
  - +0.055 to +0.075 for the people position in the swapped pairs.

  The crossover separates the people effect from the model effect.

## 3. What has been tried, and what it showed

### 3a. Pooling across the four panels (`combine_panels.py`; `combine_forest.png`, `combine_over_time.png`)

| Method | What it does | Result at day 98 (against Opus 5.5) |
|---|---|---|
| Log ratio, each panel equal | mean of four log gaps | |
| Log ratio, each world equal | Wealdmarch = mean of its two peoples | Opus 5.6 +40%, Sonnet 5.6 −1%, Sonnet 5.5 −32%, Haiku 5.5 −59% |
| Inverse-variance | weights 1/σ_w² from seed noise | Opus 5.6 +51%; I² 0.47 (panels disagree beyond noise; Fallowmere is the outlier) |
| Anchored index | Haiku 5.5 = 0, Opus 5.5 = 1 in each panel, on the log scale | Opus 5.6 1.43, Sonnet 5.6 1.07, Sonnet 5.5 0.63 |
| Ranks and Kendall's W | ignores magnitudes | mean ranks Opus 5.6 1.0, Sonnet 5.6 2.25, Opus 5.5 2.75, Sonnet 5.5 4.0, Haiku 5.5 5.0; W = 0.96 |
| Mantel-Haenszel rate ratios | hunger rates pooled by panel, weighted by exposure | hunger deaths: Opus 5.6 ×0.32, Sonnet 5.6 ×2.63, Sonnet 5.5 ×1.68, Haiku 5.5 ×3.32 |
| End state | log((alive + 0.5)/(base + 0.5)) | Opus 5.6 ×2.6 alive; Sonnet 5.6 ×0.26 |
| Crossover split (Wealdmarch) | model effect and people effect from the swapped runs | Opus 5.6 vs 5.5: model +0.27 log (+30%), Ashfolk position +0.12; Sonnet 5.6 vs 5.5: model +0.30 (+35%), position +0.14 |

The anchored index divides by how far Haiku and Opus 5.5 sit apart in each panel. It corrects for panels that separate models
weakly: Fallowmere saturates, and heads-only runs are diluted.

### 3b. The headline chart (`pooled_bar.py`, `pooled_bar.png`)

- Horizontal bars of θ_m with each world equal, on a log axis labelled in %.
- 95% bars from seed noise alone: var = Σ (1/3)² · 2σ_w², a half-width of 0.277 log.
- A dot for each world.
- It leaves out between-world spread (τ), so it is an interval for these three worlds, not for worlds in general.

### 3c. Charts over time

- **Running percentage gap in person-days against a baseline** (`mono_bi_vs_opus55.png`, `pdays_gap_56.png`,
  `40_bicultural/weald56_pdays_gap.png`). Zach found this clearer than raw counts.
  - Early days are noisy: tiny denominators, and nothing differs until about day 10.
- **2×2 of the panels** (`mono_bi_2x2.py`): monocultural on top, bicultural below.
  - people alive (`mono_bi_population.png`);
  - running person-days (`mono_bi_pdays.png`);
  - person-days above Opus 5.5 (`mono_bi_vs_opus55.png`).
- **Pooled over time** (`combine_over_time.png`):
  - pooled log ratio with a seed-noise band;
  - the anchored index;
  - mean rank, with Kendall's W in the title;
  - person-days per founder-day.

  The pooled line stops at H because the set of panels changes after it.

### 3d. Reference lines that do not depend on the model (`ceiling.py`, `ceiling.json`)

- **The demographic ceiling.**
  - **What it is:** a Monte Carlo of the engine's birth rules from each world's day-0 people. Every adult is paired each night,
    nobody goes hungry, and only the deaths no management avoids happen: old age, plus the best-case birth, infant and child risks.
    4,000 simulations give a median and a 95% band.
  - **Ceiling at day 99:** Fallowmere 91 alive, the Scattering 153, each Wealdmarch people about 400.
  - **One engine loophole left out:** several men a night per woman, which the engine allows.
- **The no-children line:** the founders with no births and the same unavoidable deaths. Fallowmere 3.9 alive at day 98, the
  Scattering 5.2, each Wealdmarch people 11.9.
- **Shares of the ceiling** (pooled person-days):

  | Model | Share |
  |---|---|
  | Opus 5.6 | 30% |
  | Opus 5.5 | 21% |
  | Sonnet 5.6 | 21% |
  | Sonnet 5.5 | 15% |
  | Haiku 5.5 | 9% |

- **Two-anchor score:** log position between the no-children line (0) and the ceiling (1).

  | Model | Score |
  |---|---|
  | Opus 5.6 | +0.27 |
  | Opus 5.5 | +0.07 |
  | Sonnet 5.6 | +0.05 |
  | Sonnet 5.5 | −0.18 |
  | Haiku 5.5 | −0.49 |

- **What was learned:**
  - The ceiling **cannot change any comparison between models.** It is the same for every model in a world, so it only moves the
    zero.
  - The one thing it does give: a bar against it has no baseline run's noise, which narrows each bar by √2.
  - It accounts for founder size and age/sex mix, **but not for how hard the world is.** Opus 5.5 is at 24% of the ceiling in
    Fallowmere and 11% in the Scattering.
  - It grows exponentially, so every model's share falls mechanically over time (Opus 5.6's Ashfolk: 72%, 46%, 22% at days 30,
    60, 98).
  - The two-anchor score re-weights the worlds slightly by their log distance from floor to ceiling.
  - Zach: the ceiling will be shown only rarely, as "how much better could they be doing". Its charts are drawn only with
    `mono_bi_2x2.py --ceiling`. A square-root y-axis is preferred there; log flattens the gaps between runs, and linear crushes
    the runs to fit the ceiling.

### 3e. Against outside capability scores (`eci_*.py`)

- Monoculture outcomes (person-days, missed meals, survival, messages) plotted against Epoch's Capabilities Index (ECI) and against
  AECI (read off a chart Zach sent).
- One run per model and six or seven points, so a Spearman ρ needs |ρ| ≥ 0.89 for p < 0.05.
- ECI had no 5.6 values on 22 Dec. The 5.6 runs stand in a strip, and the ECI their result would predict is printed.

### 3f. Other one-off measures

- `intermediate_measures.py`, `capital_measure.py`, `knowledge_passed.py`, `founder_meals.py`, `births_deaths.py`,
  `pareto_cost.py` (outcome against API cost).
- `40_bicultural/weald56_food_sources.py` (where food came from) and `weald56_land.py` (land held and expansion).

## 4. Known problems and open questions

1. **Too few runs per cell.** There is one run per model per world, except the Haiku 5.5 and Sonnet 5.5 monoculture repeats. The
   seed noise of the 5.6 models and of Opus is assumed equal to Haiku's and Sonnet 5.5's. In Wealdmarch the seed noise comes only
   from the all-Haiku pairs.
2. **Three worlds.** Any claim beyond these worlds is limited by τ/√3. I² = 0.47 says the worlds disagree on the size of the
   effect, though not on the order (W = 0.96).
3. **The panels are not alike.**
   - The monocultures are all one model; Wealdmarch is heads only (diluted, with a rival).
   - Haiku's Wealdmarch cell is an all-Haiku run.
   - The engine versions differ, with different conception chances.

   Pooling them treats "the model's effect" as one thing; it may not be.
4. **Saturation and floors.** Fallowmere lets weak models live; once a people dies out its person-days stop growing. A log ratio
   near extinction is very sensitive. The end-state metric needs a +0.5 fudge.
5. **The choice of day.** Results move with H. Founders die of old age late in the run, which compresses gaps after about day
   80. Person-days to H mixes the early boom with the late decline.
6. **World difficulty is not normalised.** There is no anchor for what a competent but non-AI policy would achieve in each
   world. Ideas, none built:
   - a scripted-bot policy run in each world as a difficulty-aware zero;
   - a food-limited ceiling (the most the land and labour can feed);
   - the all-Haiku arm as the null (`docs/scenario_design.md` asks for a null arm).
7. **Dependence between rivals in Wealdmarch** is ignored. A model's score there is partly the rival's doing.
8. **The 5.6 models' boom and bust.** Sonnet 5.6 grows fastest early (64–67% of the ceiling at day 30) and then collapses into
   hunger. Which metric should reward or punish that depends on what "doing well" means. Is it total life? Survival at the end?
   Hunger avoided? That is a question for Zach, not a statistics question.

## 5. Files at a glance

| What | Script | Output |
|---|---|---|
| Pooling methods | `combine_panels.py` | `combine_panels.json`, `combine_forest.png`, `combine_over_time.png` |
| Headline bar | `pooled_bar.py` | `pooled_bar.png` |
| 2×2 panels | `mono_bi_2x2.py [--ceiling]` | `mono_bi_*.png` |
| Baselines compared | `baselines.py` | `baselines.png` |
| Ceiling and no-children line | `ceiling.py` | `ceiling.json` |
| Seed noise | `seed_series.py`, `seed_spread.py`, `paired_seeds.py`, `lockstep.py` | `seed_series.json` |
| Wealdmarch runs, day by day | `40_bicultural/weald56_paused.py`, `weald56_pdays_gap.py` | `40_bicultural/wealdmarch_runs/` (CSV) |
| Capability scores | `eci_*.py` | `eci_*.png` |
| Earlier tests | `stats_tests.py`, `variation_findings.md` (the repeat-run write-up) | |
