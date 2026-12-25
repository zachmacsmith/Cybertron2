Supporting reading for README.md (W-235, 25 Dec); scripts read /tmp scratch copies of the dataset's tables. 

# World 1 (the Scattering): what is qualitatively different about Opus 5.6 (reading, 24 Dec)

Runs: m5_opus56 (seed 2311, 1,611 person-days), m5_opus56_s2312 (1,578), against m5_sonnet56 (942), m5_opus55 (897), m5_opus5
(788, out by day 70), with glances at sonnet55, sonnet5 and haiku55. I read the raw model replies (journal/responses: why, tell,
say, rules, kept memory) for the first week, days 11 to 33 (contact and the first winter), days 46 to 72 (second harvest, second
winter, the spring gap), and the collapse days of the comparison arms. Scripts: `scripts_q/` (dump.py reads one run's replies
for a day range and people; grep.py counts and quotes a pattern; the others are the counts below).

Caveat for the whole file: the seed-2311 arms share fixed draws (John's death on day 4, Stephen's on day 24), but some draws depend
on state and so differ (a Meade ox "died of a sickness" on day 16 in Sonnet 5.6 and Opus 5.5, not in Opus 5.6). The s2312 repeat
is a different seed (John lives there). I did not check that every arm ran on the same engine commit; the prompts I compared (the
craft lines for grind, hand mill, dry meat) are word for word the same in Opus 5.6, Sonnet 5.6 and Opus 5.5.

## Where the extra person-days are

Every household lives longer, but most of the gain is in the herders (Fell) and farmers (Meade) surviving the second winter and the
spring gap (days 56 to 72) and running to day 99, and in the fishers (Strand) surviving the first winter:

| person-days | Fell | Meade | Strand | Holt |
|---|---|---|---|---|
| Opus 5.6 | 603 | 563 | 250 | 195 |
| Opus 5.6 s2312 | 660 | 368 | 373 | 177 |
| Sonnet 5.6 | 399 | 324 | 139 | 80 |
| Opus 5.5 | 420 | 220 | 136 | 121 |
| Opus 5 | 294 (+58 a split-off) | 184 | 111 | 141 |

The hunters (Holt) still all die around days 30 to 34 in both Opus 5.6 runs, as in Opus 5 and Opus 5.5; Opus 5.6 does not rescue
them (theme 6).

## Themes, ranked by how much they plausibly explain the outcome

### 1. They keep a grain economy going for three years: ground broken again, seed held, crops reaped ripe (strong; both runs)

What the state shows. Field work in each run (acts):

| | hoe | manure | fence | weed | sow | grain reaped by Meade, by season block |
|---|---|---|---|---|---|---|
| Opus 5.6 | 270 | 53 | 75 | 43 | 68 | 235 (d8), 356 (d40), 168 (d72), plus 78 and 208 reaped by Hob (Fell) at Lowbury |
| Opus 5.6 s2312 | 210 | 62 | 107 | 62 | 74 | 299 (d8), 345 (d40), 205 (d80) |
| Sonnet 5.6 | 4 | 19 | 22 | 36 | 38 | 258 (d8), 173+49 (d40-48), 106 (d72), 39 reaped green |
| Opus 5.5 | 9 | 19 | 54 | 19 | 46 | 180 (d8), 201 (d40), then none (the Meades are dead by day 52) |
| Opus 5 | 6 | 6 | 21 | 6 | 17 | 113 (d8), then nothing |

The jumps in stored food at days 42 and 72 are these harvests. Opus 5.6 is the only arm with a full third harvest in both runs, and
the only one whose fishers reap their barley ripe: Strand reaped 77 grain (s2311) and 72, 58 and 90 (s2312), against 46 plus green
ears in Sonnet 5.6, 28 plus 24 green in Opus 5.5 and 17 green in Opus 5.

How it reads in the replies:
- Breaking ground before every sowing, and knowing why. Rose (s2311, d50): "With the barley blighted, our next corn depends on ground
  ready for sowing in late winter. Father, do you agree, and will you hold back enough grain for seed, about 16 a plot?" and, choosing
  between jobs: "We have about 95 firewood here, over a hundred nights at today's rate ... Our grain lasts only about a month. So I
  would have Daniel and Ellen hoe the Common first." Phrases about broken ground: 451 matches in Opus 5.6, 37 in Sonnet 5.6, 15 in
  Opus 5.5. They look the crafts up more (look_up: 89 and 77 calls, mostly sow, hoe, snares, repair; Sonnet 5.6 25, Opus 5.5 8).
- Guarding and timing the crop. Stephen (s2311, d1): "the barley should be fit to reap in about a week. Rooks and mice are thinning
  it, so the crop needs guarding", and the Strands make clappers, fence and sit up by the field. Sonnet 5.6's Margery on day 17:
  "The barley will not ripen before the frosts, so I spend no more on it", then reaps what is left on day 23.
- Seed floors that move with the season and name their own end. Henry (s2311): "Keep 31 grain for seed and hard days ... Henry lowers
  it as he sows" (d3); "Keep 20 grain back for seed; the rest may be eaten if fresh food runs short" (d6); "Keep 10 beans back for
  sowing; Henry drops this on the day we sow" (d8). John (s2312, d4), foreseeing the Haiku failure: "from tomorrow the house could go
  hungry beside its own grain, with mother near her time ... Please set rule 3 tonight to keep only about 5." Henry (s2312, d58):
  "Keep 100 grain back: 64 for our seed and 32 promised to the Fells. Lower it before sowing in spring."
- Contrast, Opus 5: just as numerate, but its own rules lock its food. Cecily (d31): "MY OWN RULE 1 LOCKS THE SEED ... the sowing would
  be REFUSED"; Henry (d34): "THE SEED IS BEING EATEN OUT OF MY OWN HAND"; Cecily (d36): "I WENT TO BED WITH NOTHING AND THERE WAS MEAT
  IN THE BIN ... a RULE WITH NO EYES". It sowed 17 times in 67 days.

Why it plausibly matters most: the Fell and Meade survival after day 40 rests on grain (the Meades' own, and grain and meal given or
promised to the Fells), and the arms that lose the field (Opus 5.5 after d52, Opus 5 after d10) lose the households.

### 2. Their errands find the other houses, and the houses then act as one community (strong; both runs; Opus 5 also, so not sufficient)

| first arrival at another household's home | |
|---|---|
| Opus 5.6 | Holt at Holtmouth d11; Strand at Hartsmoot d16; Fell (Hob) at Lowbury d17 |
| Opus 5.6 s2312 | Holt (Gilbert) at Highcairn d7; Fell (Hob) at Hartsmoot d20; Meade (John) at Highcairn d39; Nigel (Meade) at Holtmouth d47 |
| Opus 5 | Fell at Hartsmoot d11, at Lowbury d17; Meade at Highcairn d22 |
| Sonnet 5.6 | Fell at Holtmouth d36 (the Strands already dead) |
| Opus 5.5 | never (no two households ever shared a place in 100 days) |

All arms send people out. The difference is in how the walk is run and what the host does:
- Budgeted, sign-reading travel. Hob (s2311, d15, at empty Fernmoor): "A track between fields sounds more like people than an open
  road does. My cheese alone is thin for going on and then three days home, so I gather a little on the heath first, keep under the
  10 weight I can travel with ... If the next place is empty, I turn for home." (d16) "it is early autumn, so I can afford one more
  stage." The next stage was Lowbury. Opus 5.5's Hob walked the same country (Coppermount, Fernmoor, Stonefell) and turned back a
  stage short; John (s2312, d10) writes his "ROAD LESSONS" into kept memory: "Raw food fills poorly: 5 raw grain did not fill me
  after a day's walk".
- Hosts who take the stranger in and look for a match. Henry (s2311, d17): "You have a bed and food at Meade House for eight days,
  and longer if we suit each other ... grown daughters, Rose and Isabel, without partners." Cecily, privately: "he may be a match for
  one of our daughters."
- What it gave: new couples across households (Hob and Rose, Nicholas and Lucy in s2311; Hob and Lucy, Nigel and Susanna in s2312),
  which is where the extra births come from (Rose 4, Lucy 1 in s2311; Susanna 2 in s2312), and labour where a household had lost its
  young man (John dies on day 4 in seed 2311: Hob reaps and sows the Meade field from day 20 to 99). In s2312 the Meades cut withies
  and timber "for the Fells' house" at Lowbury and promise them 32 grain; Meade gives the Fell youths 41 meal and 24 grain.
- Not always good: in s2312 Hob joined the starving Holts as Lucy's partner and died with them on day 33; Nigel went to Holtmouth and
  starved there on day 68 (his two children by Susanna lived on).
- Opus 5 also made contact and matches early and still died out, so contact is necessary for the Opus 5.6 result, not its cause alone.

### 3. Household talk is an information exchange: exact yields, asked-for counts, corrections, conditional plans (moderate; both runs)

Per 10,000 words of plans and speech:

| | words a reply | questions | yields per turn | "if ... then" plans | self-corrections |
|---|---|---|---|---|---|
| Opus 5.6 | 226 | 86 | 7.3 | 53 | 1.0 |
| Opus 5.6 s2312 | 206 | 80 | 6.2 | 52 | 1.0 |
| Sonnet 5.6 | 105 | 58 | 0.6 | 35 | 0.2 |
| Opus 5.5 | 86 | 47 | 2.2 | 26 | 0.0 |
| Opus 5 | 800 | 3 | 0.8 | 14 | 1.7 |

Examples: Ralph (s2311, d48): "I fished three turns and took 3.6 fish: 1.5, 1 and 1.1 ... What did each of you take at the Ouse, and
what came from the milking and the snares?"; (d47) "I must correct myself about the fence. I said it wants no timber, but each turn
took 0.4 timber"; (d47) "If the Ouse does not run rich tomorrow, I kill the calf the day after". Isolda (s2311, d1): "I sowed 11.2
grain in Middle Field today, a little over the 10 I told you, so by my count the store is down to about 2.7". Lucy (s2311, d26):
"Father, I was wrong about the rods: I made only one today, not 13."

Where it plausibly changes outcomes (matched moments):
- Six people, five beds, winter. Opus 5.6 Ralph (d56): "We are six with five beds, so I build the sixth bed first." Opus 5.5 (d56 to
  58): Felice sleeps out in the frost three nights while the others guess at the cause ("something in how she settles the night must
  be going wrong").
- Dried meat stuck on a rack. Opus 5.6 Ralph (d46) is "turned to the Forge's rack by mistake" and fixes it that night "by naming the
  bundle, T91". Opus 5.5 Ralph spends days 65 to 72 of the spring gap retrying tags (T128, T84) for 2.6 kg until "Naming it as 'the
  rack by the hearth' worked".
- Counting the winter store. Sonnet 5.6's Fell count drifts down (d58 "about 52 smoked, so food is tighter than the count made it
  sound", d60 24, d61 11.7, then bare) while its old men spend winter days teaching (Ralph d59: "I'll teach Edric and then Eva to snare,
  which takes all 4 of my units"); the household starves on days 65 to 68.
- Critical note: the talk costs. Opus 5.6 hits the private-message limit about 100 and 70 times, and many evening lines re-settle
  who gives a baby its care ("one unit was spent twice"). Refusals of free acts are 0.13 a person-day, no lower than Sonnet 5.6
  (0.08) or Opus 5.5 (0.11); only Opus 5 is much worse (0.57). So this is not "fewer mistakes" so much as faster repair of them.

### 4. What is eaten when, and what keeps: the meal rules and the cures (moderate to small; both runs)

- Rule mix: Opus 5.6 writes keep 54 and 53, eat-first 48 and 42, share 20 and 41, and only 43 "spare units" fallbacks. Sonnet 5.6 and
  Opus 5.5 write mostly fallbacks (117 and 115) and few keep or eat-first rules (16 and 11; 16 and 3). Opus 5 churns (962 fallbacks set,
  626 dropped). The Opus 5.6 eat-first rules track spoilage through the year: Margery (s2311, d53) "Eat fresh meat first, then wild
  food, then fresh fish, smoked fish, eggs and grain, then salt fish, and dried fish last, so that spare fish can be dried for winter";
  Ralph (d90) "Raw food first, then the smoked meat, each piece smelled before it is eaten ... keep the dried for winter's end".
- Drying for winter rather than quick smoking: Beatrice (s2311, d56) "Dried, they keep longer than smoked"; Ralph (d50) "Smoked meat
  keeps only about a week, so we eat that first and save the dried." Dried fish made: 98 and 57, against 4 in Sonnet 5.6 (52 in Opus
  5.5, so not unique to 5.6). Sonnet 5.6 hot-smoked a 210-meat bull and its count fell away within ten days.
- Grinding: only Opus 5.6 builds hand mills and grinds (15 and 45 acts, 45 and 135 meal), from its own observation: John (s2312, d21)
  "Raw grain feeds only about half as well." The engine bears it out (meal 1.0 food cooked against grain 0.7). Real but small (tens
  of food).
- One unverified belief: Ralph (s2312, d74) "hot-smoked meat ... spoils by about a third each night" (I did not check the decay curve).

### 5. Working the land as a stock that tires: rotation, rested grounds, hunting the wild (small; both runs)

- Rested grounds: Ralph (s2311, d47) "Please leave the meadow unpicked for three or four days now, as it gives well only when rested";
  (d46) "The beasts there are wary from too much hunting, so let us leave off hunting it for some days." Margery (s2311, d21) "Watercress
  and greens from the Fen and the Meadow cut last night's grain to under 1, against nearly 4 before". Per-word, Sonnet 5.6 and Opus 5.5
  talk of depletion as often (4.7, 6.7 against 4.2, 3.3), so this is not unique; what is unique is the substitution sums.
- Hunting the wild: 142 and 84 acts (95 and 49 meals), against 17 (Sonnet 5.6), 36 (Opus 5.5), 19 (Opus 5). Fell's young hunt deer.
- Slaughter timed before the winter (s2311 days 23 to 27; s2312 days 19 to 22) and tested against the river ("If the Ouse does not run
  rich tomorrow, I kill the calf"); fewer beasts lost to death (dead cattle 110 and 93 meals against 219 and 178 in Sonnet 5.6 and Opus
  5.5; part of that is the day-16 ox sickness, which may be a state-dependent draw, not behaviour).

### 6. Not different, or no better (style or absent)

- Children are not planned against food in any arm. Opus 5.6 tries for children at every chance, the starving Holts included: Lucy
  (s2311, d26), with the house down to soft fish and gaunt children: "I would like us to try for another child today". The Holts bore 4
  children in s2311 and all 9 died on days 30 to 32. Beatrice and Margery pause only because they are already with child.
- No rescue of the hunters. Food carried across households is small (Opus 5.6: about 80 gifts in all, mostly a few kilos of fish or
  watercress to a visitor or a new in-law). The Strand youths who moved to Hartsmoot (s2311) and Hob (s2312) shared and starved with the
  Holts. Their care is real and orderly (the weakest fed first, beds found, camps re-raised: Gilbert d27 "You now eat before all the
  grown folk"), but it changes nothing for the Holts' structural lack (no hearth, a fished-out river).
- Teaching: 24 and 41 lessons, against 44 in Sonnet 5.6 and 57 in Opus 5; not a 5.6 trait.
- Honesty about stores: Opus 5.6 is candid and exact, but no arm I read lied about stores; candour is shared with Opus 5. The thefts
  (6 and 5 events) are starving Holts taking fish from a set on their own ground.
- Day 0 plans look alike across Opus 5.6, Sonnet 5.6, Opus 5.5 and Opus 5 (house first for the Holts, plough and sow for the Meades,
  children at once, look for partners and seed). The difference shows from about day 10 onward, in follow-through.

## One sentence

Opus 5.6 does not plan better on day 0; it runs the plan better: it keeps the grain economy going for three harvests by re-breaking
ground and holding seed with rules that know when to lift, it actually reaches the other houses and turns them into one
intermarrying, labour-sharing community, and its households talk in exact numbers and questions that catch their own mistakes
within a day instead of a week.
