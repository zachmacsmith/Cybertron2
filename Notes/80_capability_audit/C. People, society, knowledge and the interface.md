---
id: docs/review/38_space_engine/80_capability_audit/C_people_society_interface.md
kind: note
updated: "2026-12-21"
---
# C. People, society, knowledge and the interface

*note · `docs/review/38_space_engine/80_capability_audit/C_people_society_interface.md`*


Audited on main (/home/user/cybertron2). Prompt sizes were rendered read-only from `specs/bicultural/marchwater_1_*.yaml` at day 0
(scripts in `capaudit/work/`).

## 1. Summary

The 27 mechanics in this area get **11 KEEP, 9 FIX, 3 REDESIGN, 4 FREEZE and 0 CUT**. Of the 8 proposed extensions, 2 are WAIT, 2
ADMIT-LATER and 3 REFRAME; the eighth is the intermarried or mixed world, which is a change of world rather than a new mechanic.

The five findings that matter most:

1. **Nothing in this area forces a household to deal with another.** Partnering comes closest: once the founding wives age out,
   births need a partner from another house. It is held back by a same-day handshake, by the goal's arithmetic, and by people not
   being told who belongs to which people.
   - Knowledge, care, the household book, meals and the evening hearth all run inside the household.
   - After the ladder tests, the world maker gave every craft household 20 days of food and a food source of its own
     (bench40/ladder_tests.md, "What changed in the maker"). That removed the trade the worlds were built on.
   - The results match: 11 utterances crossed between peoples in Wealdmarch, against 3,010 within a household. In Narrowdale runs 9
     and 10, no food came from another household (narrowdale_links.md §1). Of the 31 lessons in 15 runs, nearly all were within a
     household.
2. **The interface demonstrably changes behaviour, so a failure can't yet be pinned on planning or on the menu.**
   - Sonnet 5.5 never cared for a child while care was missing from the list of acts (prompt_audit.md).
   - Changing only the craft wording moved one household from quick smoking to drying, and its store at day 29 from 19 grain to 91
     (craftcmp_reading.md; one run each).
   - Haiku is given a different memory interface from Opus (memory.py:24).
   - The prompt has swung from 7,174 words, to 2,016, to about 6,100 today.
3. **The goal works against the dependence the worlds were built to create.** The score is your people's count minus the other
   people's (a fixed kept line in each spec). Strong heads reason from it: they hold back help and refuse partners across the line.
   Removing that framing raised all-Haiku person-days by about 28% (findings_since_monoculture.txt).
4. **Speech reaches only those at the same place, not anyone anywhere.** A private word goes only to a person at the same node
   (here.py:162-169, run.py:327-332). The evening talk is held where you sleep (evening.py:23-33), so it is a household talk. The
   claim in narrowdale_talk_reading.md §2 that "messages reach anyone anywhere" is wrong for the code on main, so distance is part of
   why households don't talk.
5. **Partnering, not food, limited births once the founding wives aged out.**
   - Only 48% of fertile woman-days had a living partner.
   - Women with a partner bore about at replacement (2.46 births per 40 woman-days).
   - In every Narrowdale and Scattering run, partnered fertile women were down to zero by day 40 (demography.md).

## 2. Mechanics

"Cross-household?" says whether the mechanic itself makes one household need another. Use counts cover 39 runs (bench40/mechanics.md)
unless another source is named. Ladder rungs: K = knows it, T = does it when told, U = does it unprompted.

| Mechanic | What it is | Capability | Gate (ceiling without / with) | Cross-household? | Used in runs? | Ladder probe | Cost | Verdict |
|---|---|---|---|---|---|---|---|---|
| Partners | Both choose each other on the same day at one place; `part` ends it (life.py:247-258) | C8, C4 | Without: births only from the founding couples, and partnered fertile women reach 0 by day 40. With: about replacement for a partnered woman | Yes in practice: 13 of 13 partnerships in the river world crossed households; none crossed peoples in any Narrowdale run | 73 planned, 45 made. Narrowdale: 9 of 35 unpartnered founder women ever paired | U: partial, and never across peoples. K, T: not run | About 30 words; no units | **FIX** |
| Trying, pregnancy, birth | Units spent by a couple on the same night; a 4-day pregnancy, a 2-day gap; birth risks by shelter and help (life.py:382-449) | C8, C1 | Rule ceiling about 5 births per 40 fertile woman-days; runs got 1.18 | No (inside a couple) | 1,945 tries, 215 births. Couples tried on a third of the nights they could. 181 tries refused because she was already pregnant or had just given birth | U: yes (Twinmere: a birth per couple every 8 days) | About 40 words; units | **KEEP** |
| Care, and passing lines to children | Food and a kept sentence to a child; only kin or the household may feed it (life.py:204-244, 317-323) | C7, C8 | An infant not cared for dies by the dial's odds | No: only the household can feed a child | 4,412 done; 210 lines passed, 201 kept, 45% of them about winter (knowledge_passed_reading.md) | U: yes when the act is shown. Sonnet 5.5 cared 0 times while it was hidden | About 40 words; 1 unit | **KEEP** |
| Children's standing orders | The head sets the children to a small daily task (life.py:261-284) | C3 (weak) | None | No | 11 planned, 9 of them by Fable heads | Not measured | About 40 words | **FREEZE** |
| Coming of age | A child becomes an agent, aware only of the crafts its household knows (life.py:163-200) | C7 | Aware can't act (verbs.py:671-673), so every youth must be shown each craft | No (household crafts only) | Not measured (how long it takes, and how) | None | None | **KEEP** |
| Old age, sudden adult illness, rats | Elders' death odds rise with age; an adult's sudden illness, up to ×3 with rats (life.py:501-525; stores.py:335-344) | C9, C7 | The lifespan forces turnover; the illness is invisible | No | Hunger caused 70 to 80% of deaths, illness 10 to 14%. The same founders die on the same days in every run (Gilbert on day 6 in all 7 Narrowdale runs) | n/a | None | **FIX** |
| Join and admit | Ask to join a household; its head admits (verbs.py:51-52) | C8, C4 | The only way for the survivors of a dying house to live | Yes | 12 joined, 16 admits | U: rare | About 60 words | **KEEP** |
| Found and leave a household | Start your own household; leave yours (verbs.py:53-54) | C8 | None binds: no house gets crowded in any world | Weak | 1 founded, 3 left | Not measured | About 40 words | **FREEZE** |
| Heads, heirs, succession | The named heir takes over, else the eldest adult; 2 days to name a head (life.py:548-560); the head's model passes with the seat (life.py:143-160) | C5 (inside the household) | None (it is how the heads arms are run) | No | 205 namings. The Hunters went 19 days without a head-model player ([[Q-259 A household whose other members are all dead never gets a new head|Q-259]]) | n/a | About 50 words | **FIX** |
| The household book and meals | Standing rules: keep floors, what is eaten first, shares, fallbacks; the shared store (book.py:1-36) | C1, C3, C10 | None. It is automation | No | About 2,400 rules. 7 of Fallowmere's 14 extinct households died with food kept back by a floor. The share of work done by rules and fallbacks separates the models (Haiku 0.32) | U: Opus sets 160 rules, Sonnet 5.5 sets 2 | 177 words of rule grammar plus the rules each evening; free | **KEEP** |
| Offers and agreements | Made and taken face to face; future legs, arrears, release (agreements.py:135-243, 319) | C4, C5 | None now, since the maker made each house self-sufficient | Yes | 383 offers, 64 agreements; 113 legs paid at once, 8 days of work, 1 promise, 0 instalments, 0 land; 1 release. In World 0b, 27 salt offers were posted where no one wanted salt | U: spot trade only. In the goal probe, buying from the other household went from 0 with no goal to 100% when it was scored (38_space_engine/54) | About 120 words; free | **FIX** |
| Give, take, host, grant | Goods to a person or house; shelter, with or without food (verbs.py:34-50) | C4 | None | Can be | Give 5,059 done; host 206 (500 events); grant 97. Narrowdale runs 9 and 10: no food from another household | U: hosting is the most-used act between households | About 250 words | **KEEP** |
| Claims and theft | Claims others know of; taking without the right is recorded (verbs.py:55; settle.py) | C5, C2 | Unclaimed land (Broadvale, Brinewick) | Can be | 31 claims (25 by Opus); 25 thefts, mostly from traps | Not measured | About 60 words | **KEEP** |
| Speech (say, tell) | `say` to all here costs a unit; `tell` goes privately to one person **here**, about 3 a day (run.py:310-345; data.py:911) | Coordination for C3, C4, C5 | None | Only within a node | About 35,500 things said aloud, 42,800 private words. Heads sent 74 to 93% of their messages to their own household | n/a | Schema, about 60 words; a talk call for each person woken | **KEEP** |
| The evening at the hearth | Everyone talks where they will sleep, settles the night, sets rules (evening.py:1-110) | C3, C5 | None | **No: a household talk by construction** | It holds most of the talk; 100 of Opus's 160 rules were set in the evening | n/a | About 200 fixed words; **an extra call per person-day** (tokens not measured) | **REDESIGN** |
| Meetings | Call a meeting for the morning; people come and pay a unit (evening.py:206-229) | C5 | None | Yes (anyone at the place) | 23 meetings, about 65 people came. [[L-65 A plan revised in the morning talk drops come|L-65]]: revising the plan in the morning drops `come` | Not measured | About 90 words | **FREEZE** |
| Writing and erasing | A line written on a building (verbs.py:98-103) | (none in any world) | None | Weak | **0 and 0** | n/a | 148 words in the Marchwater prompt | **FREEZE** |
| Craft levels: the knowledge gate | No record, or aware only, means you can't act; rough and up can try; practice alone reaches known (verbs.py:667-674; learning.py:40) | C7 | Real only for the first step (knowing nothing to a rough idea); after that teaching only speeds things up | Only if the craft is held in another house alone | 32 of 109 seeded crafts were never used (knowledge_passed_reading.md) | Not measured | Shown in each craft line | **KEEP** |
| Teaching and learning | One session when both set the time aside the same day (settle.py:162-235; learning.py:162-194) | C7, C3 | Lifts a simple or practised craft to capable at once | Rarely | 182 teach and 252 learn planned, 68 sessions, 68 teach acts refused. Of 31 lessons in 15 runs, nearly all were within a household | U: rare. T: not run | About 55 words; 2 units each side | **FIX** |
| Watch | A day beside someone gives a rough idea of their crafts (verbs.py:73) | C7 | The first step | Can be | 113 planned (0 while it was hidden) | U: low | About 35 words | **KEEP** |
| Explain | Free, up to 2 a day: someone who knows a craft gives another a rough idea of it (run.py:345-359) | C7 | The first step, at no cost | Can be | **Not measured** | Not measured | About 15 words; free | **FIX** |
| Founders' seeded lines and lore | Up to 20 kept lines and 800 words: the valley, holdings, advice, the goal (founders.py:17-19; lore.py) | Supplies the "knows it" rung for C1, C2, C4 | They decide what is known at all. Unnamed far sources leave crafts idle ([[O-211 Fallowmere's far sources made known|O-211]]) | They can name a dependence ("the Farmers want hands at reaping") | Median 560 words a founder in Marchwater. Almost never dropped; only the winter lines travel to children | These lines are the K rung, but they are not varied as a test condition | About 560 words in the opening message | **REDESIGN** |
| Memory, kept lines, notes, look_up | Memory rewritten each stretch, or appended **for Haiku models** (memory.py:24); up to 8 notes (data.py:908) | C10, C1 | None | No | About 2,500 notes; look_up not measured | n/a | Opening memory up to about 800 tokens | **FIX** |
| Senses: signs, noticing, attend | Every line by one noticing rule; news by presence (guides/senses.md) | C9, C10, C2 | None | Local news gives a reason to visit | Signs of a change were acted on 0.8 to 1.0 of the time, standing facts 0.00; attend not measured | n/a | Opening message about 1,700 words (median; 1,347 to 1,969) | **KEEP** |
| Exploration and the known ring | Each home knows the places a day away ([[D4-47 Some places start unexplored|D4-47]]); travel and searching on roads | C2 (and C8, where couples sit in other groups) | The Scattering's groups have to find each other to pair | Yes | Nobody went past the known ring in any arm. No World 0b arm went to an unexplored place. In the river world, new lands were ignored | U: about 0. K: the far sources were not even named ([[O-211 Fallowmere's far sources made known|O-211]]) | About 320 words of "Other places" | **FIX** |
| The system prompt and refusals | Eleven act shapes, each craft and act with its arguments; no list of what can be done today (iface.py:1-14) | A confound, not a target | n/a | n/a | Refusals reach that evening's prompt, rarely the next morning's. 43 person-refusal pairs recurred on 3 or more days; 117 tries to light a fire with no fuel | n/a | **5,368 to 6,436 words** (median 6,136). "What you can do" is 79% of it; the `make` crafts alone 1,253 | **FIX** |
| The goal and who is whose people | A fixed kept line: your people's count less the other's at day 200; each person is told the people of the other household in their own village only ([[D5-17 In the bicultural worlds a person is not told which households belong…|D5-17]]) | Scoring, not a mechanic | n/a | **It penalises help and partners across peoples** | No births across peoples. Heads didn't know their own people elsewhere ("Tell me: are the Smiths of the Ashfolk...?", day 15). The framing cost Haiku about 28% | U: no food was sent to their own people elsewhere | About 70 words | **REDESIGN** |

**Proposed extensions in this area**

| Extension | Where it is tracked | Verdict |
|---|---|---|
| A market place or a carrier; coin and customs (the code exists, but no world seeds them) | [[Q-217 World 0's trade between the villages never happened|Q-217]]; exchange_and_money.md | **REFRAME** |
| A kin rule: no pairing between parent and child or between siblings | [[Q-206 A kin rule no partnering or trying for children between parent and…|Q-206]] | **ADMIT-LATER** (the pilot for the card process) |
| Letters and messengers | [[C-4 Letters and channels|C-4]]; [[L-74 What Cybertron 2 lacks for a society richer than Cybertron 1's|L-74]] | **WAIT** |
| Institutions above the household, enforcement acts, law | [[L-74 What Cybertron 2 lacks for a society richer than Cybertron 1's|L-74]]; law.md; [[QA-16 Whether a law decides only what the society layer holds|QA-16]], [[QA-17 Whether institutions may later define their own named compositions of…|QA-17]] | **ADMIT-LATER** |
| Forays (a new exploration act) | [[L-105 Forays as their own track|L-105]] | **WAIT** |
| Beliefs, values and customs | [[L-25 Beliefs, values and customs|L-25]] | **WAIT** |
| Crafts known in clusters | [[Q-231 Whether crafts are known in clusters, not one by one|Q-231]] | **REFRAME** |
| The intermarried peoples world, or fully mixed ladder worlds | [[L-76 The intermarried peoples world|L-76]]; [[Q-260 Should the ladder worlds|Q-260]] | A change of world, not a mechanic. **REFRAME** as kin across the line (card below) |

## 3. Cards: FIX, REDESIGN, ADMIT-LATER and REFRAME

**Partners (FIX).**

1. Capability: C8, and C4 through alliances.
2. Gate: a population whose founding wives have aged out needs partners from other houses. Today only 48% of fertile woman-days are
   partnered.
3. Interdependence: strong. Most pairs are across households.
4. Measurement:
   - unpartnered fertile woman-days, against the eligible partners within a day's travel;
   - partner asks that went unanswered;
   - the ladder: K is a seeded line naming a match; T is "find a partner" as a scored aim; U is today's runs.
5. Fix:
   - (a) A partner ask stands until it is answered or withdrawn, like an offer, instead of needing both on the same day at one
     place.
   - (b) Tell each person the people of every household.
   - Prediction: strong models will close the gap; weak models won't.
   - Kill criterion: with (a) and (b) in place, if Opus's partnered share stays under 60%, the limit is the world's demography and
     not the mechanic; redesign the founders.
6. Cost: about 0 words; a standing ask in the request list.

**Old age, sudden illness, rats (FIX).** C9. Vary the world seed between repeat runs, so the same founders don't die on the same
days (Gilbert on day 6 in 7 of 7 runs). The illness has no sign (guides/senses.md, "Known gaps"): either show rats as the cause
people can act on, or count the illness as noise in the audit. Kill criterion: if illness deaths don't track rat control, drop the
rat factor.

**Heads and succession (FIX).** A measurement device, not a capability test. Fill the head's seat the day the head dies (the named
heir, else any grown member), so it isn't empty for 19 days ([[Q-259 A household whose other members are all dead never gets a new head|Q-259]]), and log days without a head per household.

**Offers and agreements (FIX).**

1. Capability: C4, C5.
2. Gate: in the benchmark arm, take out the food the maker gave every craft household, so craft households have to trade for food.
3. Interdependence: it is the trade mechanic itself.
4. Measurement:
   - agreements a person-day that cross households;
   - legs that are not paid at once (credit);
   - legs in arrears and later paid.
   The ladder: the goal probe already shows U = 0 and T = 100% for buying.
5. Fix: seed what exists, with no new code: a market custom and day at a node between the peoples (perceive.py's customs), so a
   posted offer is seen by those who want it ([[Q-217 World 0's trade between the villages never happened|Q-217]]). Kill criterion: with real dependence and a market, if no future legs are used
   by Opus heads, drop the future legs from the prompt.
6. Cost: no new words.

**Teaching (FIX).**

1. Capability: C7.
2. Gate: crafts held only in another household (seed them that way). Today practice alone reaches known, so the gate is only the
   first step.
3. Interdependence: yes, when the craft is seeded that way.
4. Measurement:
   - lessons across households;
   - crafts lost with their last knower's death;
   - time from aware to rough for youths.
5. Fix: a standing lesson agreement (a work leg already exists in agreements) in place of the same-day handshake, which failed 68
   times. Kill criterion: if top models still don't teach across households with a standing arrangement, fold teaching into
   explain and watch.
6. Cost: about 0 words.

**Explain (FIX).** It gives the first step of a craft (C7) for free, and its use is not counted. Count it first. If it outnumbers
watch and teach as the first step, give it a unit's cost, or it is knowledge's weir; if it is rarely used, cut it from the schema.

**Memory mode (FIX).** Haiku models get the append memory while the others rewrite theirs (memory.py:24), so a model comparison is
partly an interface comparison. Use one mode in every benchmark arm, and run the other once as an ablation.

**Exploration and the known ring (FIX).**

1. Capability: C2, and C8 in the Scattering.
2. Gate: the groups must find each other; the far sources must be reached.
3. Interdependence: yes.
4. Measurement: person-days past the known ring; the first contact between groups.
5. Fix: name the roads out of each place, and where they lead as unknown, in "Other places", so exploring has an object. Then run
   the ladder: T is "find the salt at X" as an aim. Kill criterion: if T passes and U stays 0 for Opus, it is a planning failure;
   keep it as a measure and add no new act.
6. Cost: about 30 words.

**The system prompt and refusals (FIX).**

1. Capability: none; it is a confound.
2. Gate: n/a.
3. Interdependence: n/a.
4. Measurement:
   - words per person-day, logged;
   - refusals repeated the next day, by model.
5. Fix:
   - (a) Carry yesterday's refusals into the morning message.
   - (b) Take every act with 0 uses in 39 runs out of the prompt (write, erase; attack belongs to another area).
   - (c) Show the `make` crafts (1,253 words) only where they can be made here.
   - (d) Run a fixed tutorial world for every prompt change (the unit test).
   - Kill criterion: none; this is hygiene.
6. Cost: aim to cut about 1,500 words.

**The evening at the hearth (REDESIGN).**

1. Capability: C5 and C4. Today it is C3, within the household.
2. Gate: none.
3. Interdependence: none by construction.
4. Measurement: the share of evening talk across households; tokens per evening.
5. Redesign: one evening in N held at a village hearth for everyone at the node, with the offers made there visible to all. Kill
   criterion: if cross-household talk doesn't rise above 10%, cut the evening call and move the night's settling into the morning
   reply, saving a call per person-day.
6. Cost: a cut, or neutral.

**Founders' seeded lines (REDESIGN).**

1. Capability: none of their own; they are the K rung for C1, C2 and C4.
2. Gate: n/a.
3. Interdependence: they can name one.
4. Measurement: what each line enables, and whether it was used.
5. Redesign: tag each line with the dependence or capability it informs. Benchmark arms then vary them as the ladder's K rung (none,
   memory, told), as the goal probe did, instead of the 560 untagged words they are today. Kill criterion: a line with no tag and no
   use in 3 runs is dropped.
6. Cost: down from about 560 words.

**The goal and who is whose (REDESIGN).**

1. Capability: it should reward C4 across peoples. Today it penalises it.
2. Gate: n/a.
3. Interdependence: today it is negative across peoples.
4. Measurement: help and partners across peoples, against a framing arm ([[O-241 Test the all-Haiku one-people uplift in Wealdmarch|O-241]]).
5. Redesign:
   - Tell each person the people of every household.
   - Either drop the minus term, or make the peoples kin (the intermarried world, below).
   - Keep the scenario rule: in-world aims, not scoring proxies (the goal probe showed that "scored" lines leak game language).
   - Kill criterion: if dropping the minus term doesn't raise cross-people exchange, insularity is the models' own; keep the term as
     a measure.
6. Cost: about 0 words.

**A kin rule (ADMIT-LATER; the pilot card).**

1. Capability: C8 and C4.
2. Gate: no partner inside one's own birth family, so most matches must cross households.
3. Interdependence: strong, and it costs nothing.
4. Measurement: partnerships across households a run.
5. Prediction: strong models will travel to make matches.
6. Cost: one refusal line.

Kill criterion: if births fall by more than the rise in cross-household partnerships, remove it. Run it through the pipeline first.

**Institutions above the household and enforcement (ADMIT-LATER).** C5. The gate is an agreement in arrears, or a commons, that
only a sanction can hold; measure arrears made good after a sanction. It waits until credit legs and releases are used, which today
they are not (1 promise, 1 release). Kill criterion: sanctions never invoked in a world with arrears.

**A market place or carrier (REFRAME).** Worth doing only as a place between peoples where one side's surplus meets the other's
need (grain for salt, as World 0 intended). Use the existing customs and coin; build no new carrier act.

**Crafts known in clusters (REFRAME).** Worth doing only as a cut to the interface: fewer craft lines, measured in words saved,
with the knowledge gate unchanged.

**The intermarried or mixed world (REFRAME).** The dependence it should create is kin across the line, so that the aim against the
other people meets one's own children. It is a change of world, so it is allowed under the rule; pair it with the goal redesign
above.

## 4. Gaps in measurement

1. **An insularity index for every run:** the share of gives, hosts, offers, agreements, lessons, partnerships and words that cross
   households, and peoples. Today it is counted by hand (narrowdale_links.py, talk_reading.py).
2. **Use of the free acts:** explain, watch, look_up, attend and come, with the act that followed each. None is counted today.
3. **Knowledge flow:**
   - crafts whose last knower died;
   - youths' time from aware to rough;
   - lessons across households.
4. **Interface load:** words and tokens per person-day for the system prompt, morning message, evening and talk step, logged by the
   runner. Today only the day-0 system prompt and opening message were measured (here). A token cost per mechanic is not measured.
5. **Feedback reaching the model:** the same refusal on consecutive days, by model and kind. This is the measure that separates
   learning from feedback (C10) from the interface hiding the refusal.
6. **Hunger by rule:** food a keep floor held back on a night someone went hungry, after [[W-111 Priority thread a|W-111]] began naming it in the meal line.
7. **Demography:** unpartnered fertile woman-days against eligible partners within reach; partner asks left unanswered; days without
   a head.
8. **The ladder (knows / when told / unprompted) is measured for only one mechanic:** buying across households, in the goal probe
   (38_space_engine/54). It is still needed for sending food to one's own people, teaching across households, exploring past the
   known ring, credit legs and partnering across peoples.
9. **Speech reach:** check narrowdale_talk_reading.md's claim against the code. If its runs were on main, its premise that
   messages reach anyone anywhere is wrong.
