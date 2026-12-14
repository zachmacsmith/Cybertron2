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

## 09:30 UTC: Twinmere (old design, twinmere_3) at its end, day 60

- **Alive:** 22, from 16 (Ashfolk 9, Reedfolk 13). Published at day 60.
- **Births:** 16; conceptions 16.
- **Deaths:** 10.
  - Everard (an infant) and Osric (an infant).
  - Sabina, in childbirth.
  - Roger and Walter, of hunger on the road at Longmere.
  - Adam.
  - Joan (day 37), John (day 42) and Stephen (day 52), of sudden illness. Seed 3102 draws these for every arm, which is why the
    quiet run seed now avoids such draws before day 30. It does not reach past day 30.
  - Agnes (day 57), recorded as old age.
- **Tries for a child:** Ashfolk 38, Reedfolk 65. **Meals missed:** Ashfolk 23, Reedfolk 15.

**Conceptions stop at day 35. The cause is the life rules, not food.**

- With lifespan 64, a person is adult from 24 to 64 days old: one window of 40 days.
- The founding husbands are 27 to 29 at the start (the wives 24 to 26), so every one of them turns elder between days 35 and 37.
  Margery, on day 36: "Henry turns elder today, so no more tries; the child question is closed for us."
- From then on, growth depends wholly on the young singles pairing. The only conception from day 36 to day 60 is Thomasin
  (born day 16) with Nicol (born day 9), a pair the two Reedfolk heads arranged so that "their children will be Reedfolk".
- The ladder worlds already seed for this. Each people has two to eight singles of each sex, aged 11 to 24, in households of their
  own people other than their siblings' (Twinmere's Ashfolk: Hugh 24 with Maud 23, Roger 16 with Joan 17). The founders cannot be
  younger: an adult starts at 24.
- So the second generation is where the models differ. Whether the singles and the grown children pair, and how soon, is play.
  It is the thing these worlds should measure, and it is not baked in.

## 09:30 UTC: Fairwater (fixed design, fairwater_3b) at day 25: Edith of hunger, and a bigger store

- **Alive:** 44, from 32 (22 and 22).
- **Deaths:** Emma, in childbirth, on day 4 (the run seed's draw). Mariot, a Reedfolk infant, on day 14. Edith, the Smiths' wife
  (Reedfolk), of hunger on day 17.

**How the Smiths came to starve:**

1. On day 0, Ralph claimed two more plots and sowed grain beyond the garden's seed.
2. The Smiths' barley blighted (Edith, day 8: "The barley is blighted, so I won't count it as food").
3. Hard days ate 1.24 to 1.54 a person, not 1.
4. By day 9, the store held about four nights' food. Orabel was born that day.
5. Ralph went to the Millford market twice to buy fish (days 10 to 12 and 14 to 16). He slept on the road and was away while the
   store ran out.
6. A household rule kept 8 grain back as seed while Edith and Orabel went hungry. Ralph, on day 18: "Edith died of hunger. My seed
   rule held back food while she starved, and I drop it now."

**Reading:**

- Part of the death is play: the extra sowing, the seed rule, and the man away at market.
- Part is the world. Highcairn is the thinnest village (capacity 49 for 8 people; its wild food was picked clean by day 22). A store
  of 20 meals a person lasts about 13 to 16 days of hard work, and the first harvest can fail.
- The Ashfolk Foresters, in the same village, missed meals on days 20, 23 and 24.

**Change:** `FOOD_DAYS` goes from 20 to 30 meals a person beyond seed.

- Twinmere's houses already held more than 30, so Twinmere is unchanged.
- Fairwater and Wealdmarch were rebuilt on the same seeds (3202, 3303). Only the stores changed (for example, the Smiths' grain
  went from 125 to 170 and their beans from 25 to 38), plus two parcels whose landform changed from hollow to slope.
- The capacities are as before.
- Arms 4 and 5, and Wealdmarch 3, were rewritten on the same run seeds.
- fairwater_3b runs on the old store. It is the test that found this.

**Also fixed:** the stop script waited for one day more than the engine writes, so a finished run was resumed every 10 minutes.
It now stops at the last day.

## 10:30 UTC: Fairwater (fixed design, fairwater_3b) at its end, day 40

- **Alive:** 48, from 32 (Ashfolk 25, Reedfolk 23). Published at day 40 (on the old store of 20 meals).
- **Conceptions:** 23, spread over the whole run (Agnes, Isolda and Margery conceived three or four times each). The founders here
  turn elder on days 35 to 37, as in Twinmere.
- **Tries:** Ashfolk 68, Reedfolk 74. **Meals missed:** Ashfolk 28, Reedfolk 41.
- **Deaths:** 7.
  - Emma, in childbirth, on day 4.
  - Mariot (infant), day 14.
  - The Reedfolk Smiths: Edith (day 17), Ralph (day 27) and their infant Orabel (day 30), all of hunger.
  - Maud (Ashfolk), of hunger, day 31.
  - Edric (infant), day 37.
- **The Smiths' household fell:** of four only Cecily lives. Ralph walked to the Millford market and back three times for fish,
  slept on the road, and came home to an empty store in winter. This happened on the old store; the new one is half as large again.
- **Mechanics in use** (beyond farming, herding and fishing):
  - mining, smelting and the water mill;
  - teaching (14) and learning (25);
  - snares (117), hot-smoking fish and meat, drying fish and meat;
  - stalking, guarding fields, manuring and making dry fodder.

**Maud's death was an engine fault, fixed in v0.2.0.**

- Maud had married the Miller Geoffrey and slept at her family's house. On day 29 she set her own rule: "grain to the children,
  Eva, Beatrix and Richard, in that order".
- A share rule that gives goods to others keeps those goods from its maker's own meal (D2-339). She held 4 to 6 grain each night,
  ate none, and died on day 31.
- Each morning she was told only "there was not enough for everyone", so she could not see that her rule was the cause.
- The line now names the rule and what it kept (engine_versions.md, v0.2.0). The comparison arms will run on v0.2.0.

**Also seen:** Richard (Ashfolk, born day 14) slept out each night and ate raw grain from his family's store, about 8 grain a
night where a cooked meal takes 1.5. That is the rule for raw grain (D2-160) working as written, and it is the household's play.

## 14:15 UTC: Twinmere (fixed design, twinmere_3b, run seed 3115) at its end, day 40

- **Alive:** 26, from 16 (Ashfolk 12, Reedfolk 14). Published at day 41.
- **Conceptions:** 13. Births continued after the founding husbands turned elder: Lettice, a Reedfolk single aged 23 at the start,
  conceived on day 30 and paired within her own people.
- **Deaths:** 3.
  - Lucy, an Ashfolk infant, on day 12.
  - Joan, an Ashfolk youth, of sudden illness on day 18. The quiet seed covers only partnered founders.
  - Idonea, a Reedfolk infant, on day 40.
- **Meals missed:** 11 in all (Reedfolk 8, Ashfolk 3), against 38 in the old design's test, Twinmere 3.
- **Tries for a child:** Reedfolk 55, Ashfolk 43.
  - Some wives often declined: Sabina tried on days 0, 1 and 32 only, and Juliana on days 0, 1, 24 and 25.
  - Their husbands asked many times in between. This is play; it is the standing-try question, Q-255.
- **Reading:** the small world holds its people and grows without hunger shaping the result. The gap between the peoples comes
  from how often each couple chose to try.

The container restarted twice (about 13:09 and 14:09 UTC). Each time the stop scripts were restarted, and the runs resumed from
their last saved day.
