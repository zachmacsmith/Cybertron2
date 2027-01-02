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

## Fallowmere alone (asked 29 Nov): the three 5.5 models over the whole run, days 0 to 59

| Measure | Opus | Sonnet | Haiku |
|---|---|---|---|
| alive at day 60 / founders | 1.0 | 0.5 | 0.08 |
| missed meals / person-day | 0.02 | 0.14 | 0.17 |
| food got / person-day | 3.66 | 1.31 | 1.86 |
| share from fish | 0.81 | 0.52 | 0.66 |
| spoiled / food got | 0.14 | 0.35 | 0.52 |
| preserved / perishables got | 0.05 | 0.26 | 0.34 |
| food held before winter (day 23) / person | 21.3 | 7.8 | 11.6 |
| harvest / seed sown | 1.37 | 0.33 | 1.2 |
| cut green / all reaped | 0.08 | 0.49 | 0.05 |
| units used / units had | 0.95 | 0.72 | 0.90 |
| units done by fallback / units used | 0.18 | 0.09 | 0.32 |
| births / founder | 0.42 | 0.25 | 0 |
| refused / acts | 0.095 | 0.089 | 0.103 |

Correction to the profile above: Opus's Fallowmere herd was not eaten. Its one slaughter aside, the Reeve cattle were lost to
sickness and straying (days 26 and 27) and the last two cows to sickness on day 58. Sonnet slaughtered three and kept most of
its herd; Haiku's died after its keepers.

Sonnet's two failures are its own: half of what it reaped it cut green, and it left over a quarter of its units unused. Haiku gets
more food than Sonnet and stores more for winter, yet dies first: half of what it gets spoils, and a third of its work is done by
fallback rules. Opus gets nearly three times Sonnet's food, mostly fish eaten fresh (it preserves little and spoils little).
Refusals do not part the 5.5 models.

## Correction (30 Nov): preserving on racks was not counted

`preserved / perishables got` counted only "You made ..." lines (hearth smoking, salting) and missed fish and meat hung on a rack
("You hung 30 kg of fish on the smoke racks ..."), which is how Opus 5.5 kept most of its catch. Fixed in `intermediate_measures.py`;
the measure now counts both. In Fallowmere over days 0 to 59, by fish weight: Opus 5.5 caught 2,663 kg and preserved 1,352 (51%:
1,217 hung on racks, 136 smoked at the hearth); Sonnet 5.5 caught 672 kg and preserved 221 (33%); Haiku 5.5 caught 935 and preserved
230 (25%, all at the hearth). So "Opus preserves little" above is wrong: it preserves about half of a catch four times Sonnet's.
