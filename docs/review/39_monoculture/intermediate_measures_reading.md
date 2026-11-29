# Which intermediate measures part the models (Fallowmere m1b and the Scattering m5, days 0 to 29)

Zach, 29 Nov: "which key intermediary measures are most distinct between models in Fallowmere or the Scattering? ... to see if we
can see the distinctions in their weaknesses or strengths and if there are any particularly stronger submeasures". Nine runs (the
three 5.5 models in both worlds; Sonnet 5, Sonnet 4.5 and Haiku 4.5 in the Scattering), one run each, a common window of days 0 to
29. Data: `intermediate_measures.py` and `.json`. Measures are read from the result lines and day records; food by ITEMS' food a
kg. One run per cell: read the patterns, not the second decimal.

## Tracking survival (Spearman over the nine runs; alive at day 30 / founders, and fewer missed meals)

| Measure | with survival | with fewer missed meals | the 5.5 models' order, Fallowmere / Scattering |
|---|---|---|---|
| refused / acts | -0.66 | -0.77 | all 5.5 models 0.08 to 0.10; Sonnet 4.5 0.18, Haiku 4.5 0.28 |
| births / founder | +0.64 | +0.52 | Opus > Sonnet > Haiku in both |
| spoiled / food got | -0.49 | -0.63 | Opus least, Haiku most, in both (0.12, 0.27, 0.30; 0.31, 0.32, 0.46) |
| share of food from fish | +0.50 | +0.54 | Opus > Sonnet > Haiku in both |
| units done by fallback / units used | -0.59 | -0.40 | Haiku most in both (0.33, 0.26), Sonnet least |
| herd kept at day 30 | +0.48 | +0.41 | Sonnet keeps it (1.18, 1.0); Opus eats it (0.27, 0.67) |
| food got / person-day | +0.47 | +0.35 | Opus highest in both (2.9, 1.6) |
| units used / units had | +0.36 | +0.37 | Opus > Haiku > Sonnet in both (0.98/0.97; Sonnet 0.70/0.81) |
| food held before winter / person | +0.34 | +0.32 | Opus highest in both (21, 11) |

Weak or not parting the models: hunting's share (0 to 0.11 everywhere), the share preserved (Haiku highest, but of the least
food), teaching, places seen, cold hearths, agreements (none at all in the Scattering).

## Each model's profile

- **Opus 5.5:** gets the most food (most of it fish), spoils the least, uses nearly all its units, holds the most food into
  winter, has the most children; eats its herd (keeps 27% and 67% of it by day 30).
- **Sonnet 5.5:** keeps its herd whole and leans least on fallbacks; leaves the most units unused (30% and 19%), cuts green in
  Fallowmere (49% of all it reaped); more milk and foraging. The Scattering arm was well at day 30 and died out by day 42.
- **Haiku 5.5:** leans most on fallbacks (a third of its work in Fallowmere), spoils the most of the 5.5 models, has the fewest
  children, gets little from fish in the Scattering (13%).
- **The older models:** refuse far more of what they try (Sonnet 4.5 18%, Haiku 4.5 28% of acts), lose half or more of what they
  get to spoilage (Haiku 4.5 84%); Haiku 4.5 lived on foraging (60% of its food) and starved first; Sonnet 4.5's food was its herd
  (63%, the day-22 cull).

## The strongest sub-measures

1. **Spoilage share** (food that went off over food got): the same order in both worlds, tracks hunger closely, and parts the
   generations (0.12 to 0.32 for Opus and Sonnet 5.5; 0.46 to 0.84 for Haiku 5.5 and the older models).
2. **Fallback share** (units the household's standing rules did rather than the person's own plan): Haiku's weakness in both
   worlds.
3. **Refusals per act:** the clearest line between model generations; flat among the 5.5 models.
4. **Fish share and food per person-day:** Opus's strength; both lean on the river, which is the world's one strong source.
5. **Units used:** Sonnet's weakness, doing less with its day.

The herd measure goes against survival within the 5.5 models: the model that eats its herd lives best, over 30 days.
