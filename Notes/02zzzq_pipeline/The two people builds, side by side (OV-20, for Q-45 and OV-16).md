---
id: docs/review/37_growth/02zzzq_pipeline/people_builds.md
kind: note
updated: "2026-12-08"
---
# The two people builds, side by side (OV-20, for Q-45 and OV-16)

*note · `docs/review/37_growth/02zzzq_pipeline/people_builds.md`*


8 Dec 2026, c2viz. Zach: "and then do an evaluation comparing the two people builds".

**The two builds.** Both end in the same writer (`engine/generate.spec_from_tree`); everything around them is the same stage.
- **Forward** (the default): `engine/generate.tree_forward` simulates the villages from their founding couples and fits the
  result.
- **Backward** (`population: {build: backward}`): `peoplegen/world.py` draws the present households and builds their past back
  from them.

**What was run** (scripts and raw rows: c2viz's scratchpad, `pe/`):
- **Builds:** the 18 named configurations at seeds 1, 2 and 3, each built both ways (108 builds). The statements and land
  settings were the same in both arms; the only difference was the build.
- **One land refusal:** fen with islands at seed 3 was refused in both arms by a land check (laid rivers). That leaves 53 worlds
  an arm.
- **A remeasure:** the kin counts across villages were measured again at seed 1, after fixing a fault in the first measure.
- **Bot runs:** four configurations at seed 1 (plain, fen with islands, upland and moor, coast), 32 days (one year at 8-day
  seasons), with the engine's smoke-test bots and no model calls, both builds.

## What is the same

| | Forward | Backward |
|---|---|---|
| Households (the world's lines, the same in both) | 9.3 | 9.3 |
| People | 34.0 (25 to 44) | 37.2 (21 to 44) |
| Household size | 3.7 | 4.0 |
| Field plots a head (the land is sized to the people made: one pass) | 1.06 | 1.05 |
| Refused | 0 of 53 | 0 of 53 |
| Run gate passed | 51 of 53 | 52 of 53 (twin bays seed 2 fails in both) |
| Time to build the world | 40 s | 40 s (the people take under a second of it) |

The economy check's succession warning fires in every world of both arms (106 of 106). A check that always fires tells nothing.
It counts anyone with a 25% or more chance of dying in the run. Forward flags 7.4 people a world (the founders, 41 to 46%);
backward flags 2.9 (heads near 30%).

## What differs

| | Forward | Backward |
|---|---|---|
| Elders | 23% (11 to 37% a world) | 4% (0 to 7%) |
| Youths and children | 15% | 28% |
| Grown people with a living parent (seed 1; the kin rows below are seed 1 too, 18 worlds an arm) | 41% | 46% |
| Grown people with kin in another household | 38% | 100% |
| Grown people with a sibling in another house of the village | 18% | 35% |
| Grown people with a sibling in another village | **0%** | **57%** |
| Spouses married in from another house or village | 29% | 63% |
| The past: people in the tree, of them dead | 53, 19 | 100, 63 |
| Generations | 3 | 5 |
| The oldest born | 34 years ago | 71 years ago |
| History lines | 36 | 71 |
| Distinct populations in 18 configurations at one seed | 15 to 16 | **1 to 2** |
| Old-age deaths in a year's bot run (4 worlds) | 5 to 8 a world | 1 to 3 |

**Reading one village** (plain, seed 1, Watworth):

- **Forward:**
  - Every village was founded in the same year, 21 years ago, by two unrelated couples, and every house is still its founders'.
  - The Haywards are Aldric (an elder) and Sibyl, with their son Drew; the Holts are Wat, Ursula and their son Piers.
  - Nobody has kin outside their own house, and the history is the eight foundings.
- **Backward:**
  - Meadton was founded 39 years ago from elsewhere, and Watworth, Marworth and Marford were settled from it in turn.
  - William (head of the Haywards) and Nigel (head of the Holts) are brothers, sons of Ivo and Agnes.
  - William's wife Joyce is from Meadton, and her sister Lettice is married there.
  - The children have uncles, aunts, cousins and a grandmother in other houses.

**The bot runs separate the builds on old age only.**
- **The finding that matters more:** with the smoke-test bots, both builds starve. People go from 27 to 31 down to 1 to 4 by day
  32, once the houses' stores run out (deaths from about day 16).
  - Two causes: the bots do not farm, and with their default travel on, a bot whose name has an even number of letters walks
    to the next village every fourth day and sleeps out hungry.
  - The deaths above are with travel switched off (`bot_travel: false`, `bot_reap: ripe`).
  - There is no farming livelihood bot (`engine/bots_livelihood.py` has `runs` only), so no dry run can yet say whether a
    farming world keeps its people.
- **What the runs do show:** forward's elders die of old age in the first year. Five to eight a world is a quarter of the
  founders' generation.

## Assessment

**Backward gives a society; forward gives a camp of founders.**
- **Forward:** a world of unrelated couples who all arrived the same year 21 years ago, with no kin between houses or villages
  and an elder generation that dies off in the run's first year.
- **Backward:**
  - villages with an order of settlement;
  - kin across every house and most villages, which is what makes feuds, inheritance, help and marriage politics possible
    in play;
  - a present that can be stated household by household (`households:`, forms, pins), which is what a world statement
    needs (generation_redesign.md §4.3; [[DV-5 The generator is rebuilt now, lean|DV-5]]).

**Backward's two faults, both fixable without the forward build:**
1. **It does not read the world.** At one seed it makes the same people in every configuration (1 or 2 distinct populations
   in 18), because the households are drawn from the seed and the line names alone.
   - This is a fault for range reports across configurations.
   - It is a virtue for a controlled comparison: the same people on different land.
   - The fix is to key the present's draws on the places as well as the seed, with a statement word to hold the people fixed
     when that is wanted.
2. **Its default mix is too young:** 4% elders against forward's 23% ([[QV-2 What share of a backward-built population should be elders|QV-2]] found the same on the calibration set). A
   pre-modern village had roughly a tenth of its people past 60 (*not checked here*). The forms' mix and the span set this;
   the forward number is no target either, since it is the founders ageing together.

**Recommendation: one build, backward ([[OV-16 Cut the people stage to one build|OV-16]]).**
- **What goes:** `tree_forward` and its fit leave the generator. Forward survives nowhere else in the generator: both builds
  already end in the same writer.
- **The cost:**
  - `engine/generate.py` is engine code (37.4 named on the merge);
  - 11 hand-written specs build their people forward through `generate.build`: under [[DR-1 Substitute, don't layer|DR-1]] they move to the backward build or
    keep the worlds they have;
  - the two faults above are fixed first or with it.

**Not settled by this:** whether either build's households can live on their land. That waits on a farming livelihood bot or
model runs. It is the same land in both arms, sized to the same people per plot.
