# What the repeat runs showed: within-model against between-model variation

Session notes, W-220, 12 Dec 2026. Zach asked for a write-up of overall thoughts after the repeat-run comparisons. This is analysis,
not a decision: the recommendations at the end are proposals for Zach.

Sources: `stats_tests.md` (every test and table), `seed_spread.json`, `paired_seeds.json`, `founder_meals.json`, `all_hunger.json`,
and the charts named below. "Person-days" means person-days per founder-day over the window (Fallowmere days 0–59, the Scattering
days 0–49). "Missed meals" means missed meals per 10 person-days.

## What was run

| World | Haiku 5.5 | Sonnet 5.5 | One run each |
|---|---|---|---|
| Fallowmere (12 founders) | 6 runs, $0.94–2.42 each | 3 runs, $26–36 each | Opus 5.5 ($129), Opus heads/Haiku rest ($34), Fable heads/Haiku rest ($73) |
| The Scattering (16 founders) | 6 runs, $2.25–3.05 each | 3 runs, $31–32 each | Opus 5.5 ($113), Sonnet 5 ($112), Sonnet 4.5 ($111), Haiku 4.5 ($36), Opus heads/Haiku rest ($28) |

Seeds 2311 to 2316 (Haiku) and 2311 to 2313 (Sonnet). The repeats cost about $35 for Haiku and $190 for Sonnet. Fallowmere's
Sonnet seed 2313 ran on a build with one engine fix from day 38 (0ac02b0f, below).

## The findings

### 1. The model matters more than the run, in the Scattering

- Haiku 5.5 and Sonnet 5.5 have the same person-days SD there (0.048), and the gap between them is four times that (0.19).
- Every Sonnet run beats every Haiku run in both worlds: exact permutation p = 0.012, the smallest possible with 3 against 6.
- Across all seven arms, the model accounts for about 90% of a single run's variance. The SD between models is 3.1 times the SD
  within one.
- Person-days follows ECI across the six single-model arms: Spearman ρ = 0.83, Pearson r = 0.89. One run's noise is worth about
  3 ECI points.

### 2. Fallowmere is noisy at the bottom and saturated at the top

- **Noise.** Haiku 5.5's person-days SD in Fallowmere is 0.127, against 0.048 in the Scattering (Brown–Forsythe p = 0.031).
  Across its six runs, the people alive at day 59 range from 0 to 6. Sonnet's SD there is 0.18.
- **Saturation.** Opus 5.5 and Fable heads both kept all 12 alive (person-days 1.04 and 1.02). With births, person-days can pass
  1.0, but the world doesn't press strong arms enough to separate them.
- **Cost of noise.** A 0.1 gap in person-days needs about 34 runs per model in Fallowmere, against 4 in the Scattering.
- **Conclusion.** Fallowmere tells weak from strong, but not neighbours. The Scattering has no saturation at the top (Opus 0.87,
  9 alive) and low noise, so it is the better instrument for ranking.

### 3. Single runs misled us once, in the direction that mattered

- Fallowmere's first Sonnet run (0.68) was its worst. The other two reached 1.04 and 0.92, for a mean of 0.88.
- On the first run alone, Sonnet sat below Opus heads/Haiku rest (0.89). With three runs the two are level (gap 0.01).
- Any reading drawn from one run per model in Fallowmere should be treated as provisional, including the earlier ones.

### 4. The size of a model's advantage depends on the world

- Sonnet's advantage over Haiku is +0.19 in the Scattering and +0.44 in Fallowmere. That interaction is significant in a two-way
  model (p = 0.039).
- Fallowmere rewards what Sonnet does better than Haiku more than the Scattering does.
- A benchmark score averaged over worlds will therefore depend on which worlds are in the set. This argues for reporting per world
  and for a deliberate world set, not a convenient one.

### 5. The measures: person-days carries it; missed meals is a second figure

- **Person-days** separates the models and has the lowest within-model noise. It stays the headline.
- **Missed meals** ranks the six model means in exact ECI order (ρ = −1.00). But within a model it is noisy: Sonnet in the
  Scattering ranges 1.04–1.86. So it does not separate neighbours: about 35 runs per model for Haiku 5.5 against Sonnet 5.
- **Two confounds in the cumulative missed-meals rate.** First, a person who starves leaves the count after 3 to 6 missed nights,
  so letting the hungry die can score better than keeping them alive and hungry. Second, runs that die out are read over a shorter,
  easier window.
- **The founder-normalised version** (meals not eaten per founder-night) removes both confounds, but it correlates −0.986 with
  person-days, so it adds almost nothing as a number. Its over-time chart is the clearest view of when hunger bites.
- **Alive at the end** is the worst measure. Outcomes split between dying out and holding on (the Scattering's Sonnet runs: two
  died out at days 41 and 42, one held at 5). An end count turns a small difference in timing into all or nothing.

### 6. Seeds don't share difficulty, so pairing gains little

- **What a seed holds.** Founders' frailty and each person's nightly death roll. The cold nights are the same calendar in every run
  whatever the seed.
- **Wild food.** Its deviations from the average are driven by what the agents gather, not by the seed. Same-seed and
  different-seed runs correlate about equally, around zero.
- **What pairing bought.** In the Scattering, nothing: across seeds the Haiku–Sonnet correlation is 0.08. In Fallowmere a little:
  r = 0.75, and the SD of the differences falls from 0.195 to 0.140, but that rests on 3 pairs.
- **Implication.** Seed-matched designs are free, so keep them. But to make pairing pay, the seed would have to set hard world
  conditions every model meets alike: a bad harvest, a blight year, a hard winter.

### 7. The spreads themselves are barely known

- **How uncertain.** With 3 runs, an SD's 95% interval spans a factor of about 12; with 6, about 4. Sonnet's Fallowmere person-days
  SD is 0.18, with an interval of 0.10 to 1.15.
- **No test can tell Haiku's and Sonnet's spreads apart.** But that is lack of power, not evidence that they are equal.
- **Single-run comparisons borrow a spread.** The k column in `stats_tests.md` §2 shows which of them survive a wider own spread:
  - Opus 5.5 and Haiku 4.5 against Haiku 5.5 do, still separated at 1.7 to 2.5 times the borrowed SD.
  - Sonnet 5 against Haiku 5.5 does not: k = 1.0, so its separation rests on the borrowed spread exactly.
  - Opus 5.5 against Sonnet 5.5 is not separated in either world even at the borrowed spread.

### 8. Repeats test the engine too

The extra runs found a crash no single run had hit: a give made for a person one works for read their hands as a building's store.
It was fixed with a regression test. Two container replacements also cut the runs off, and both resumed cleanly from the journal.

## What I'm unsure of, and the weak points

- **n is tiny.** Every conclusion about Sonnet rests on 3 runs a world. Every conclusion about Opus 5.5, Sonnet 5, Sonnet 4.5 and
  Haiku 4.5 rests on one.
- **Two worlds, one ECI comparison.** The ECI fit uses six models in one world, with ECI rounded to whole points. Its p values are
  honest but its slope is not well pinned.
- **Measures chosen while looking at the data.** Person-days was the headline before these runs. The missed-meals forms and the
  founder-night measure were explored this session, after seeing results. Nothing here should be read as a pre-registered test of
  them.
- **The Scattering's window.** It ends at day 49, while several populations are still collapsing, and the ranking between Sonnet
  5.5 and Opus heads changes with the window. I haven't measured how sensitive the ranking is to the window's end.
- **The Scattering may be a single test.** Every arm declines from about day 28 as winter comes; the arms differ mainly in how long
  they delay the collapse. That may be one ability (winter provisioning) rather than general capability. The Fell cattle slaughters
  that decide Haiku's runs point the same way.
- **Possible ceiling in Fallowmere.** Its saturation could hide differences among strong models that a harder world would show.

## Recommendations (proposals for Zach, not decided)

1. **At least 3 runs per model per world before any comparison is reported.** 5 in the Scattering for models within about 5 ECI
   points. One-run results only as provisional.
2. **The Scattering as the ranking world.** Fallowmere as a second, harder-to-read world until its noise is understood, or made
   harder so strong models don't saturate.
3. **Measures.** Person-days per founder-day as the headline; missed meals among the living as a second figure, read over matched
   days; drop alive-at-end as a measure.
4. **Cheapest next runs that most change the picture,** in the Scattering at about the recorded per-run costs:
   - two more Haiku 4.5 runs, about $70, to confirm the bottom;
   - two more each of Sonnet 5 and Sonnet 4.5, about $450, to make the ECI curve rest on 3 runs per model;
   - two more Opus 5.5 runs, about $225, to settle Opus against Sonnet 5.5, which is not yet separated.
5. **A world-design question.** Should the seed vary world hardship (harvest, blight, winter severity), so that seeds become shared
   difficulty and pairing cuts the runs needed?
6. **When every arm has 3 or more runs:** fit one mixed model (model, world and their interaction, a spread per world) and report
   each model's world-averaged estimate with its interval. That replaces the borrowed-spread tests.

## Bottom line

The Scattering distinguishes models of different capability more than one run's noise does, and orders them consistently with ECI.
Haiku 5.5 against Sonnet 5.5 is a real, repeatable gap in both worlds. What is not yet shown is that it can separate neighbours
3 to 6 ECI points apart: that needs 3 to 5 runs per model, and today most models have one. Fallowmere adds a second view but is
too noisy, and too saturated at the top, to rank close models. The figures above are strong enough to keep building on, and too
thin for headline claims.
