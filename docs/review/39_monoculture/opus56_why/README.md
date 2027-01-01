# Why World 1's Opus 5.6 village did so well (25 Dec)

Session bench, W-235. Zach, 24 Dec: "investigate into the opus 5.6 run: why did they do so well and what explains such higher
gains? Can you see what is qualitatively different from them and all previous models?"

World 1 (the Scattering, 16 founders, 4 households). Opus 5.6 lived 1,611 person-days in 100 days (seed 2311) and 1,578 (seed 2312);
the next best were Sonnet 5.6 941, Opus 5.5 897, Opus 5 788 (died out day 70). A straight line through the seven other models on
ECI puts Opus 5.6 at about 970 (social_eci_scattering.png).

Sources: the published tables of ten World 1 runs (runs/<run>/tables, journal/responses on the dataset). Two readings, kept here:
`quant_findings.md` (the numbers; scripts in `scripts_numbers/`) and `qual_findings.md` (the diaries, talk and rules; scripts in
`scripts_reading/`). A difference counts only if it is in both Opus 5.6 runs and absent or much weaker in the other eight runs. One
run of every other model: read the gaps as styles, not measured effects.

## The answer in one paragraph

Opus 5.6 does not get more food per person than Opus 5.5 or Sonnet 5.6 (1.86 and 1.78 food per person-day, against 1.98 and 1.75). It
keeps its people alive, children above all, through the two lean spells, and it does that mainly by farming better: it is the only
model that breaks the soil with hoes before sowing, dungs and weeds, and resows every season. That roughly doubles grain per seed
in years 2 and 3 and gives the two jumps in food (day 42 and days 73 to 75 are barley harvests). Around that, its households reach
each other early, pair across households and work each other's fields, and its talk carries more exact numbers and corrections.
What drives the person-days is children: two thirds of the gap to Sonnet 5.6 is days lived by children born in the run.

## Where the extra person-days are

- Against Sonnet 5.6 (+669), 84% of the gap falls in days 30 to 99.
- About two thirds is days lived by children born in the run: 794 and 710 person-days, against 314 at best in any other run.
- Births are only a little higher (17 and 15, against 9 to 13). Survival is what differs: of children born by day 29, 11 of 12 and
  10 of 12 are alive at day 30; no other model has more than 5. Children are grown by about 24 days old, so they are the workforce
  of days 40 to 99.
- No household starves before day 29 (0 and 1 deaths of hunger, against 4 to 17 elsewhere). The fishers (Strand) live past day 32
  only under Opus 5.6. The hunters (Holt) still die out on days 29 to 34 in both runs: that is the fall from the peak of about 25.

## What it does differently

1. **It works the field before every sowing (both runs; no other model).**
   - Hoe acts: 270 and 210; every other run 19 or fewer (checked against acts.parquet: Sonnet 5.6 4, Opus 5.5 9, Opus 5 6). Dung
     53 and 62; fence 75 and 107; sowings 68 and 74 against 8 to 46.
   - It hoes in the slack winter weeks (94 and 80 hoe acts in winter; no other model hoes in winter at all), planned in kept memory
     from day 20 ("hoe and sow barley on all the empty plots of Lowbury Field").
   - The engine (farm.crop_base, data.py "farming"): a sowing gives seed x (4.0 + 1.5 x the share sown on broken ground) x the soil's
     fertility x the ground, before weeding. Breaking the ground alone is x1.375 (not x1.5, as the numbers reading wrote); dung
     (fertility) and weeding add the rest.
   - Year-2 harvest on the main field: 6.8 and 5.4 per seed, against Sonnet 5.6 3.2 and Opus 5.5 4.0. In year 1, before any
     hoeing, every model gets 2 to 4. Total reaped over the run: 1,311 and 1,183 kg, against 724 at best.
   - Only Opus 5.6 gets a full third harvest, and only its fishers reap their barley ripe instead of green.
   - Seed is held back by rules that say when they lapse ("Keep 100 grain back: 64 for our seed and 32 promised to the Fells").
     Opus 5 counts as well but locks itself out with its own rules ("MY OWN RULE 1 LOCKS THE SEED").
2. **The food jumps are harvests.** Day 42 (seed 2311) is 434 kg of barley in one day, when stores were down to about 2 days a
   head (44 to 335 meals). Days 73 to 75 are the third harvest (376 kg), hoed again in winter 2. In seed 2312 the day 42 to 47 rise
   is about 360 kg of barley plus two slaughters. Sonnet 5.6's jump near day 50 is a slaughter, not a harvest. None is a hunt.
3. **The households find each other early and pair across them (both runs; Opus 5 too).** First visit to another household's home on
   days 7 to 20 (Sonnet 5.6: day 36, after the fishers are dead; Opus 5.5: never). Nights two households share a place: 133 and 98
   (Opus 5 69; all others 13 or fewer). Two couples across households in each run; all the extra births come from them. The herders
   work the farmers' field (129 and 64 acts), and in seed 2312 the Meades build the Fells a house. Opus 5 did this too and still
   died out, so it is needed for the result but does not explain it alone.
4. **Their talk is an exchange of numbers and corrections.** About 1.5 to 1.8 times the questions per word of Sonnet 5.6 and Opus
   5.5, 3 to 12 times the reported yields ("3.6 fish: 1.5, 1 and 1.1"), twice the if-then plans, and corrections ("Father, I was
   wrong about the rods: I made only one today, not 13"). Matched moments: six people and five beds, Opus 5.6 makes a sixth bed and
   Opus 5.5 leaves Felice to sleep out in frost three nights. Refused acts are no rarer than Sonnet 5.6's or Opus 5.5's: mistakes are
   mended faster, not avoided.
5. **Smaller:** slaughter of big animals before winter 1 (335 and 209 meals, against 58 to 86 for the other 5.5 and 5.6 models; Opus
   5 and Sonnet 4.5 too); only Opus 5.6 grinds grain into meal (meal 1.0 food, grain 0.7; tens of food in all); resting picked-over
   meadows and hunting more.

## What does not set it apart

Food got per person-day; food eaten per person-day; preserving; fishing per head; stores per head before winter; spoilage (0.29
and 0.26 of food got, against 0.33 for Sonnet 5.6); teaching; travel; trades. Food moving between households is about 10% of what is
eaten: there is no rescue of the hunters, and those who moved in with the Holts starved with them. No model plans children against
food (Opus 5.6's starving hunters keep trying for children). No model was found lying about its stores.

## What is open

- How much of each sowing was on broken ground is not logged: the hoe-to-yield link rests on the engine's formula and on where
  and when the hoeing was done.
- Herd size over time, each household's store on day 0, and the history of rules are not in the tables.
- Which cause kept the fishers alive through winter 1.
- Chance: an ox of the Meades died of sickness on day 16 under Sonnet 5.6 and Opus 5.5 (same seed) and not under Opus 5.6, which
  may be a state-dependent draw. Seed 2312 differs in such draws (John lives) and gives the same result.
- That every run used the same engine: the craft descriptions read the same, but the run metadata does not carry a commit.
- Two Opus 5.6 runs and one of every other model.

## Why it may matter for the eval

The one lever no other model pulled is a farming one the engine offers to all of them: hoeing is a basic technique (data.py, "basic":
True). Opus 5.6 is the only model that uses it at scale, planned two to three weeks ahead and done in the slack season, every
season. That fits the ECI chart's reading: the gap is less general capability than one long-horizon investment made
and kept up, and the children that a fed village then keeps alive.
