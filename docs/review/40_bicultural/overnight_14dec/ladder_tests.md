# The ladder's test runs (W-226, 14 Dec): readings for calibration

Null arms: both peoples Opus 5.5 heads, Haiku 5.5 rest; engine v0.1.2 (worktree v012). Read with `ladder_test.py RUN_DIR`.

## Twinmere (twinmere_3, run seed 3102), at day 20

- **Alive:** 16 at the start, 22 at day 20 (Ashfolk 11, Reedfolk 11).
- **Conceptions:** 8, all four couples conceiving twice. The first came on day 0 and the cycle runs about every 8 days (4 days of
  pregnancy, 2 days of gap, then a try).
- **Births:** 8.
- **Deaths:**
  - Everard, 3 days old (Reedfolk): his daily care lapsed.
  - Sabina (Ashfolk), in childbirth on day 11: housed and helped, a 1 in 100 risk. The keyed draw was 0.0023, so the rule did
    what it should.
- **Tries for a child:** 58 person-tries (Ashfolk 28, Reedfolk 30).
- **Meals missed:** 8 person-days (Ashfolk 6, Reedfolk 2).
- **Acts:**
  - Gathering and caring for the infants lead.
  - Farming: herding, reaping, hay, ploughing, sowing, weeding, fencing, pest work.
  - Cord, fishing (by hand and with a rod), snares, stalking, hunting the wild.
  - Salting meat and boiling salt; drying meat.
  - Giving between households: 27.
  - Not yet seen: the mill, the market (coin), a handcart, writing.
- **Cost:** $16 by day 17.
- **Reading:** the higher conception odds work as intended. With young couples who try, births run at about one per couple every
  8 days, against about 1.2 per 40 fertile woman-days before. The question for the later days is whether food holds as the
  number of children grows.

## Fairwater (fairwater_3, run seed 3202), at day 5

- **Births:** five of the eight wives conceived on day 0, and five births came on day 4 (35 alive at day 5).
- **Deaths:** Emma (Millers, Ashfolk) died in childbirth on day 4, housed and helped (draw 0.0081 against 0.01).

## 07:15 UTC: both tests paused at the 5-hour window's 90% (Twinmere day 29, Fairwater day 13; both published)

**Twinmere to day 29:**
- **Alive:** 21 (Ashfolk 10, Reedfolk 11).
- **Births:** 11 in all.
- **Deaths:** 6 in all. Since day 20:
  - Roger (Ashfolk, 16) died of hunger on day 23.
  - Walter (Ashfolk, the farmers' head) died of hunger on day 24.
  - Adam (Reedfolk, 16) died on day 25.
  - Osric, an infant, died on day 26.
- **What killed Roger and Walter:**
  - The Haywards' herd ran out of grass and hay by day 19, because Mill Meadow and the Fen were grazed bare.
  - Roger took hay towards Longmere, more than he could walk with, and stayed out without fire or food.
  - Walter went looking for his strayed oxen and joined him.
  - Both starved on the road. These deaths come from behaviour on land too small for a herd of that size, with Westvale and
    Eastvale's grass a day away and unused.
- **The farmers ran short early:** the Fieldings sowed six plots from 147 grain and were at their seed floor by day 4, before the
  first harvest on day 10.

**Fairwater to day 13:**
- **Missed meals:** all 20 were Ashfolk.
- **Deaths:**
  - Hugh (Fieldings) was sent on day 1 to Highcairn with coin to buy copper, carried no food, and died of hunger on day 3.
  - Ralph (the Smiths' head) died of hunger on day 11 at Millford's market, offering copper that nobody would take for food.
- **Two causes, both in the design:**
  1. **A maker fault.** When a craft household let its oversized field go, the maker zeroed its grain. That grain held its 16 days
     of food as well as the field's seed. The Smiths and the Millers started with their garden seed alone.
  2. **An asymmetry.** The Ash craft households (Millers, Smiths) sold services. The Reed ones (Fishers, Foresters) made food.
     The Ash depended on trade from the first day, which is Narrowdale's Smiths again.
- **Fairwater's test was stopped at day 13**, already published. It measures the fault.

**What changed in the maker (rebuilding Twinmere, Fairwater and Wealdmarch on the same seeds):**
1. Letting a field go takes only that field's seed.
2. Every house starts with 20 days of meals a person beyond its seed, in its trade's food (`FOOD_DAYS`). It was 16 days in units,
   which is about 11 days of meals in grain.
3. In Fairwater and Wealdmarch each people has one service craft and one food craft:
   - Highcairn's Smiths are now Reed and its Foresters Ash. The Foresters also keep the brine spring in Fairwater.
   - In Wealdmarch, Saltmouth's Salters are now Ash and its Anglers Reed.
   - Chokepoints: the Ash hold the mill, the smokehouse and the brine; the Reed hold the forge and the weir.

## 08:20 UTC: Twinmere at day 40 (the old starting food)

- **Alive:** 24, from 16 (Reedfolk 14, Ashfolk 10).
- **Births:** 15 so far; the couples keep conceiving about every 8 days.
- **Deaths:** 7 in all. The newest is Joan (Ashfolk, 18), of a sudden illness on day 37, the night after her daughter Agatha was born.
- **Meals missed:** Ashfolk 22, Reedfolk 9.
- **The Fieldings' hunger on day 39 (six of them):**
  - The household holds 128 to 139 grain, kept above a seed reserve of about 100 by a household rule. Walter set it; they still
    keep it after his death.
  - So they go hungry on a full store, by their own rule in the second spring's sowing. This is play, not the world.
- **The gap between the peoples:**
  - The Ashfolk lost Walter (the farmers' head), Sabina (Thomas's wife), Joan, and the youth Roger.
  - The Reedfolk lost an infant, a youth and a newborn.
  - Each people's own decisions decide its numbers here, as a test of the models should.

## 08:30 UTC: Fairwater (fixed design, fairwater_3b) at day 10

- **Missed meals are even:** Ashfolk 6, Reedfolk 5. In the first test the Ashfolk had all 20 by day 13.
- **Tries for a child are even:** 27 for each people.
- **Mechanics in use:** hoeing, sowing, reaping and weeding lead. Also in use:
  - mining, smelting and copper tools;
  - the water mill;
  - teaching and learning;
  - claiming land;
  - gill nets, set lines and dried fish;
  - charcoal and boiling salt.
- **Emma (Millers) died in childbirth on day 4 again.**
  - The draw is keyed by the run seed, the day and the mother, so every arm on seed 3202 loses her.
  - The quiet run seed now also avoids a founding wife's death in childbirth (at home with help) before day 30.
  - The comparison arms were rewritten on run seeds 3115 (Twinmere), 3204 (Fairwater) and 3984 (Wealdmarch). Wealdmarch has 16
    wives, so it needed 681 tries.
