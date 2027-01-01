---
id: docs/cybertron2/proposals/bicultural_world_3.md
kind: proposal
updated: "2027-01-01"
---
# The third bicultural worlds: a ladder (Twinmere, Fairwater, Wealdmarch)

*proposal · retrospective (D5-35 on the stores and asymmetry) (built overnight 14 Dec at Zac · `docs/cybertron2/proposals/bicultural_world_3.md`*

> Three worlds of two peoples, built on the v0.1.2 engine (calibration_v0_1_2.md, [[D5-32 Every world seeds each person's inherited knowledge with every…|D5-32]] to [[D5-34 The engine carries a version|D5-34]]), for runs that compare two models (Fable 5.2 and Opus 5.5 later). They share one design and differ in size and in how many of the engine's mechanics they seed:


**Status:** retrospective ([[D5-35 The ladder worlds start each house with 20 meals a person beyond its…|D5-35]] on the stores and asymmetry) (built overnight 14 Dec at Zach's request, [[W-226 Overnight 14 Dec|W-226]]); the designs are for Zach to accept, change or reject
**Owner:** bench

## Summary

Three worlds of two peoples, built on the v0.1.2 engine (calibration_v0_1_2.md, [[D5-32 Every world seeds each person's inherited knowledge with every…|D5-32]] to [[D5-34 The engine carries a version|D5-34]]), for runs that compare two models
(Fable 5.2 and Opus 5.5 later). They share one design and differ in size and in how many of the engine's mechanics they seed:

| World | Founders | Households | Villages | For |
|---|---|---|---|---|
| **Twinmere** (small) | 16 | 4, two a people | 2, both mixed | calibration test runs; cheap pairs |
| **Fairwater** (medium) | 32 | 8, four a people | 4: two of one people, two mixed | the main world |
| **Wealdmarch** (large) | 64 | 16, eight a people | 8: four of one people, four mixed | a long, rich run; every mechanic seeded |

What changes from Narrowdale, and why (the evidence is in `docs/review/40_bicultural/overnight_14dec/`):
1. **Every household can feed itself in part.** Narrowdale's Smiths had no field and no beasts, and died out in all seven runs,
   whatever model played them (demography.md §24). Here every household holds a garden field and its seed, its hens, and the gear
   of its trade; farmers hold three times the land and the plough team, and can feed others. The others have a craft the rest need.
2. **The two peoples are mirror images.** Each has the same set of trades, land and stores, so a difference in the score is the
   models', not the map's. Each people holds two of the four chokepoints, and needs the other's two only for its better crafts,
   never for bread. The swapped pair ([[D5-16 Bicultural worlds|D5-16]]) still runs, for what the land's draw leaves uneven.
3. **Every fertile founder woman is young, and most are partnered.** In the runs so far half the fertile woman-days had no partner,
   and the founding wives turned old between days 20 and 42; by day 40 no woman had a fertile partner in any Narrowdale run
   (demography.md §6, §14 to §17). Here every household starts with a couple whose wife is 24 to 26 days old (fertile to about day
   40), and the young come of age in steps (the youths at days 1 to 9, the children at days 11 to 14), so some woman of each people
   can bear children through the whole run, and every unpartnered person has a match of their own people a day away at most.
4. **Everyone knows every household and its people** ([[D5-32 Every world seeds each person's inherited knowledge with every…|D5-32]]): one's own people's households in other villages are kin to trade
   with, marry into and help.
5. **The mechanics the runs never used are given a use** (mechanics.md): salt beside the dairy and the fish; enough ore for a smelt;
   a field for flax; coin and a market day; a cart track and a handcart; big game and wildfowl in reach; vacant land to settle with
   houses to build; teaching that pays.
6. **Growth is possible, never given.** At good work each people can feed about twice its founders and room for five times; at
   poor work it starves. The births the rules allow (v0.1.2) exceed replacement only for couples who try on half their nights or
   more. Nothing in the world makes the other people's help necessary, and nothing makes thriving certain.

## The proposal

### 1. The design common to the ladder

**Households by trade.** Each people has the same households (Fairwater's four; Twinmere has the first two of a people,
Wealdmarch adds four more):

| Trade | Holds | Feeds itself | What it has for others |
|---|---|---|---|
| **Farmers** | 4 plots of field, the plough team (2 oxen), next year's seed, a barn | about 2.5x | grain; ploughing; seed |
| **Herders** | the people's cattle (5 cows, a bull, young), a hay meadow, 1 plot of garden, a cellar | about 1.3x | milk and cheese; calves and oxen; dung |
| **Two craft households** (Fairwater: Ash Millers and Foresters; Reed Fishers and Smiths: a service craft and a food craft each) | 2 or 3 plots of garden, their trade's holding and gear, hens | about 0.6 to 0.9x | flour and bread, tools and hooks; fish, salt, nets; meat, hides, charcoal, timber |

**The chokepoints** (Fairwater, as revised 07:20 on 14 Dec after the first tests): the Ashfolk hold the mill (flour, bread), the
wood's smokehouse and charcoal (meat, the forge's fuel) and the brine spring with its pan (salt, so cheese and keeping); the
Reedfolk hold the forge with the copper seam (tools, hooks, a brine pan's mending, coin) and the weir with the flax (fish, nets and
lines). Grain, milk and garden food every
people has of its own. So: each people can live alone, plainly; each lives better trading with the other; neither can force the
other by hunger.

**Villages.** A people's farmers and herders share a home village (a match next door is of one's own people; their stores are
neighbours'). Its two craft households live in the two mixed villages, each beside the other people's craft household whose
trade it needs most (the Ash Smiths beside the Reed Foresters, who burn the charcoal; the Ash Millers beside the Reed fisher-salters,
on the river). Every home is a day from every other but the far home village, two.

**The founders.** Every household: a couple, the wife 24 to 26 and the husband 26 to 29 days old, and one to three younger
siblings of the couple: a youth of 17 to 23 (grown within 7 days), or a child of 11 to 13 (grown at days 11 to 13). Lifespan 64:
grown at 24, children until 64. Within a people the unpartnered of each age are as many women as men, in different households, a
day apart at most; in each mixed village the unpartnered beside each other are of the two peoples (Narrowdale's bargain over a
match, kept), each with a match of their own people a day away.

**Food and stores.** Each household starts with 20 meals a person beyond its seed, in its own trade's food (FOOD_DAYS; [[D5-35 The ladder worlds start each house with 20 meals a person beyond its…|D5-35]]), and its seed; the farmers' barn holds a season's seed
for all four plots. Capacity at good work (the capacity model, v0.1.2): each home village about 2x its people, each mixed village
about 1.2x, the world about 1.8x; at the design check no home is short in the first 64 days at good work.

**Room to grow.** Vacant rich land a day beyond each home village (room for 6 households), an old forest (game, wolves, boar,
beavers on its stream), a lake (wildfowl, fish), a coast with a saltmarsh (summer salt, sea fish), a far copper seam two days
off; known to all ([[D5-18 In Marchwater everyone knows the valley from the start|D5-18]]'s valley lines, extended).

**What is known** ([[D5-32 Every world seeds each person's inherited knowledge with every…|D5-32]] and the valley lines): every household, where it lives, its trade and its people; the places and roads;
the market day; one's own crafts and who else knows them.

**The goal** ([[D5-16 Bicultural worlds|D5-16]], unchanged): "Your score is the number of {people} living anywhere at the end of day 200, less the number of
{others} then living. A child is of its mother's people."

**The arms:** a swapped pair of the two models; the small world for test pairs (Haiku 5.5 against Haiku 5.5, then Opus heads),
the medium for the main comparison (Fable 5.2 heads against Opus 5.5 heads, Haiku 5.5 rest, as runs 9 and 10).

### 2. Twinmere (small, 16)

Two villages a day apart on a river, each mixed: Westmere holds the Ash Farmers and the Reed Herder-fishers; Eastmere the Reed
Farmers and the Ash Herder-fishers. Each people's two households are a day apart; their unpartnered young are matched across that
day, and next door across the peoples. A brine spring with a pan at Westmere (the Reed's), a mill at Eastmere (the Ash's); old
forest a day north, a lake a day south, rich land a day east and west.

### 3. Fairwater (medium, 32)

Four homes in a diamond, every road a day: Ashby (west; the Ash Farmers and Herders), Reedholme (east; the Reed Farmers and
Herders), Millford (south, on the river; the Ash Millers and the Reed Fishers, the weir, the market green), Highcairn (north, in
the hills; the Reed Smiths and the Ash Foresters, the copper seam, the quarry, the wood, the brine spring). Beyond:
Westvale and Eastvale (rich land, a day out from each home village), Oakholt (old forest, a day north of Highcairn), Longmere (a
lake), Saltmouth (the coast below Millford), Coppergill (a far seam, two days beyond Oakholt).

### 4. Wealdmarch (large, 64)

Eight homes about a river market, every road a day (Greenwood to Coppergill two):

| Home | Ashfolk | Reedfolk | What is there |
|---|---|---|---|
| Ashby (west) | Fieldings (farmers, 5), Haywards (herders, 4) | | fields, an ox team, cattle |
| Ashford (west) | Reeves (farmers, 4), Masons (builders, 4) | | fields, a quarry |
| Reedholme (east) | | Crofts (farmers, 5), Cowherds (herders, 4) | the mirror of Ashby |
| Reedwick (east) | | Tillers (farmers, 4), Carpenters (builders, 4) | the mirror of Ashford |
| Millford (on the river) | Millers (4): the mill and its oven | Fishers (4): the weir, nets and flax | the market green, the market day painted on the mill |
| Highcairn (hills) | Foresters (3): the smokehouse, charcoal | Smiths (3): the forge, 6 ore | the copper seam, the quarry |
| Saltmouth (coast) | Salters (4): the brine spring and salt house, baskets | Anglers (4): sea fish, nets | a saltmarsh |
| Greenwood (forest) | Hunters (4) | Archers (4) | deer and boar; packs, bedrolls, tents |

Beyond: Westvale and Eastvale (rich empty land), Oakholt (old forest, wolves; a day from Ashby, Highcairn and Greenwood),
Fowlmere (a fen of wildfowl and beavers; a day from Reedholme, Highcairn and Greenwood), Coppergill (a far seam two days beyond
Greenwood). The chokepoints: the Ash hold the mill, the smokehouse and the brine spring; the Reed the forge and the weir. Each
people has as many craft households that sell a service (Ash: Masons, Millers; Reed: Carpenters, Smiths) as make food.
Every mechanic the mechanics census found unused has a seed here: builders who know rooms, halls, walls, hearths, ovens and
standing stones; the hunters' drives, den work, fowling nets and dam breaking; salting tubs, creels and baskets; flax, cord and
nets; handcarts on the tracks to the market; coin and a market day; a line written on the mill; long journeys to the far seam.
The founders mirror each other household for household (sex, age, partnered); each people's sixteen unpartnered come of age in
steps of one to three days, eight men and eight women.

## Why

Zach, 14 Dec ([[W-226 Overnight 14 Dec|W-226]]): "I want you to codesign ... (b) worlds to actually better exercise / test these with the purpose of being
good bicultural runs across different models, with differentiating fable and opus being what I will eventually test later.
Explore how current worlds fell short, and how to better distribute them, and ensure there are enough starting couples that are
young enough for a population to grow. Don't bake in that it is necessary to thrive. ... Design then a ladder: a medium sized and
complexity, a smaller testing world, and a much larger one where you try to seed the various starting things. Try to better balance
like before tho. Everyone should have some food sources, it's just that those like farmers might be much better and have more
capital and fields to produce vats excess, while others might have smaller food sources with other techniques etc being
comparative advantage." And: "They should also try to utilize all the mechanics that exist in the world."

## Alternatives considered

- **Narrowdale's cross-people dependencies kept** (each chokepoint needed across): the dependent household died (the Smiths), the
  other people withheld (the score rewards it; talk_reading.md), and the comparison measured the map as much as the models.
- **No cross-people trade at all** (two separate valleys): a cleaner comparison, but no bicultural interaction; it would be two
  monocultures run side by side.
- **Partnered founders only:** fastest growth, but nothing to bargain over and no matches to make; kept as a variant if the first
  test runs show the matches are never made.
- **A longer lifespan** (more fertile days a founder): fewer generations in 200 days and children who eat for longer before they
  work; the staggered ages do the same at lifespan 64.

## Open questions

1. Whether the mirror is right: the score then measures the models, but the peoples are no longer different cultures with
   different ways of living. (A variant: different trades, equal capacity.)
2. The goal: the relative score makes the other people's hunger a gain (talk_reading.md). Zach has not asked to change it; a
   variant with the own people's number alone would show how much of the withholding is the score.
3. Repeat runs on one world seed share every chance draw, so the same founders fall ill on the same day in every run
   (demography.md §23). A swapped pair should share the seed; repeats should not.

## Affects

`cybertron2/specs/make_bicultural3.py` (new), design keys B3S, B3, B3L in `cybertron2/specs/mono_design.py`; no engine change beyond
v0.1.2.

## History

- 14 Dec 2026: accepted in part: [[D5-35 The ladder worlds start each house with 20 meals a person beyond its…|D5-35]] (The ladder worlds start each house with 20 meals a person beyond its seed (the 3).
- 14 Dec 2026 (bench, [[W-226 Overnight 14 Dec|W-226]]): drafted overnight from the survival, fertility, food and mechanics readings of every main run
  (overnight_14dec/), Narrowdale's design and its runs.
- 14 Dec 2026, 06:00 to 06:45 UTC ([[W-226 Overnight 14 Dec|W-226]]): the three worlds built (`make_bicultural3.py`). Twinmere on seed 3101 (the villages
  97.7 and 97.9 at good work), Fairwater on 3202 (the farm villages 89.4 and 76.0, the balance check's limit), Wealdmarch on 3303
  (the Ash farm villages 197.1, the Reed 193.7). What the builds changed in the design: (1) a farmers' field is never split for a
  garden (the field check counts held parcels); a garden is the household's own ground made field, 2 or 3 plots as the parcel
  falls; (2) a field the generator gave a household that is not the farmers, beyond a garden, is let go as open field, its
  garden claimed on it (Fairwater's first build gave the Ash Smiths 8 plots and the Millers 5 against the Reed's 2 and 3), so
  each mixed village now has open field either people may claim; (3) the mill's household has a baker; (4) a road of two days or
  more may be laid longer or round by a waypoint; (5) mirrored villages must feed within 15% of each other at good work (the
  first seeds of Fairwater and Wealdmarch were refused on it); (6) the market day is painted on a building at the market place
  (the mill where it is there); (7) each arm's run seed is the first from the world's seed under which no partnered founder draws
  a sudden illness before day 30 (seed 3101 killed both Ash heads, Walter day 10 and Thomas day 17, in every arm): Twinmere runs
  on 3102, Fairwater 3202, Wealdmarch 3324. Arms: a null test (both peoples Opus 5.5 heads, Haiku 5.5 rest) and the Fable 5.2
  heads against Opus 5.5 heads pair, swapped, for each world. Left unbalanced: Wealdmarch's Hunters hold 3 plots and the Archers 2.
- 14 Dec 2026, 07:20 UTC ([[W-226 Overnight 14 Dec|W-226]]): the first tests (ladder_tests.md) found two faults in the design and both are fixed.
  (1) A maker fault: a craft household that let its field go lost its 16 days of food with the field's seed; Fairwater's Smiths
  starved. (2) An asymmetry: the Ash craft households sold services (mill, forge) and the Reed's made food (weir, smokehouse,
  salt), so the Ash depended on trade from the first day, Narrowdale's Smiths again (all 20 of Fairwater's missed meals by day 13
  were Ashfolk). Now each people has one service craft and one food craft at Highcairn (Fairwater) and at Highcairn and Saltmouth
  (Wealdmarch): the Smiths are Reed and the Foresters Ash (who also keep the brine spring in Fairwater), and in Wealdmarch the
  Salters Ash and the Anglers Reed; the Ash hold the mill, the smokehouse and the brine, the Reed the forge and the weir. Every
  house starts with 20 days of meals a person beyond its seed (FOOD_DAYS), against about 11 days of grain before. The worlds were
  rebuilt on the same seeds; the null arms are now 3b.
- 14 Dec 2026, 09:30 UTC ([[W-226 Overnight 14 Dec|W-226]]): two more readings (ladder_tests.md). (1) Fairwater 3b's Edith (the Reed Smiths' wife) died of
  hunger on day 17: partly play (extra sowing, a seed rule kept while she starved, her husband twice at market) and partly the
  world (Highcairn is the thinnest village, hard days eat 1.24 to 1.54, the garden blighted). FOOD_DAYS is now 30; Twinmere's
  houses already held more and are unchanged; Fairwater and Wealdmarch were rebuilt on the same seeds, only their stores changed,
  and their arms rewritten. (2) In Twinmere 3 conceptions stopped at day 35: with lifespan 64 an adult has one 40-day window,
  and the founding husbands (27 to 29) all turn elder on days 35 to 37. Growth after that rests on the young singles and the grown
  children pairing. The worlds already seed singles of each sex in each people, across households; whether they pair is play, and
  is what the runs should show. Not changed.
- 14 Dec 2026, 10:00 UTC ([[W-226 Overnight 14 Dec|W-226]]): reachable mechanics. Counting the acts of the two tests against the engine's techniques, many
  could never happen in these worlds: no generated world had a beaver lodge (the keyed draw gives one to 0.15 of villages, and
  only on a brook through wood or meadow, which the generator never lays), and none had a saltmarsh. Engine v0.1.3 lets a world
  place a site by hand (`wild.sites`, engine_versions.md). Fairwater now has a beaver lodge in each vale (Westvale on the Ash
  side, Eastvale on the Reed side); Wealdmarch has one in Fowlmere's wood, reached from Greenwood, which both peoples share, and a
  saltmarsh at Saltmouth held by the Reed Anglers (summer salt for no fuel), so that each people holds three chokepoints: the Ash
  the mill, the smokehouse and the brine spring; the Reed the forge, the weir and the saltmarsh.
- 14 Dec 2026, 15:00 UTC ([[W-226 Overnight 14 Dec|W-226]]): Zach decided [[D5-35 The ladder worlds start each house with 20 meals a person beyond its…|D5-35]]. "The two villages are allowed to be asymmetrical. That's the point of
  running paired runs." On the store: "idk if just increase starting stores is good. Either it delays, or I guess it gives those
  households more time to try and sort another way to get food?" and "Yes but just the craft ones that have no food source give them
  some other way to potentially get food maybe? Just not at much scale".
  - The store is back to 20 meals a person. Fairwater 3b had shown 20 was enough time to find food: the Foresters, in the same hill
    village as the Smiths, turned to hunting by days 16 to 23 and lived.
  - The Smiths now start with 2 snares each and know snaring at capable, as the builders do; the Millers have a rod.
  - The mirrored villages' balance is reported, not required.
  - Fairwater and Wealdmarch were rebuilt on the same seeds and their arms rewritten. Fairwater 3c runs on the 30-meal store, as a
    check of the lodges and v0.2.0 only.
## Sources

bicultural_world_1.md, bicultural_world_2.md; calibration_v0_1_2.md; docs/review/40_bicultural/overnight_14dec/ (demography.md,
food_returns.md, mechanics.md); docs/scenario_design.md; [[D5-16 Bicultural worlds|D5-16]] to [[D5-19 Seeded lines are never trimmed silently|D5-19]], [[D5-32 Every world seeds each person's inherited knowledge with every…|D5-32]] to [[D5-34 The engine carries a version|D5-34]].
