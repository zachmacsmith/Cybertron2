---
id: docs/review/38_space_engine/80_capability_audit/D_proposed_extensions.md
kind: note
updated: "2026-12-21"
---
# D. Proposed extensions read against capability-driven design

*note · `docs/review/38_space_engine/80_capability_audit/D_proposed_extensions.md`*


Read-only, 21 Dec 2026, from `records.py status`/`show`, the proposals and their index, OPEN.md's deferred table, and
`capaudit/bench40/` and `bench/`. No ladder probe has been run for any proposed extension (all "not measured"), so that column is
dropped; "nearest use" is what the runs show for the existing mechanic each would build on.

## 1. Summary

I read 47 rows: 18 content extensions, 15 infrastructure items, 9 measurement or benchmark items, and 5 grouped rows of smaller
deferrals. The verdicts are **WAIT 27, CUT 6, REFRAME 6, ADMIT-LATER 2, ADMIT-NOW 6**. ADMIT-NOW is my addition: it covers
measurement work, which the "no new mechanics" rule does not hold back, because it adds no verb and no prompt load.

The five findings that matter most:

1. **A content freeze already exists, for stability** (`stable_engine_for_runs.md:30-32`; stage 5 and 5b's feature parts wait
   under it). The ideology makes it a capability rule. The benched threads (timber, coast, textiles, pottery, boats, stone, timed
   actions) were opened as realism ("the next proper economy", [[W-76 The timber economy|W-76]]); none names a capability or a gate.
2. **The upstream mechanics these extensions extend are unused.** Building above a small room: 0 in 39 runs. Weir work: 10 planned,
   0 built. Flax: 1 pull planned, dressing and spinning 0. Barrels and salting tubs: 0. Walls: 0, though 21 people know walling. Coin:
   0. Writing: 0. Hunting drives: 0 of 27 done. Every one of these comes from `bench40/mechanics.md:61-104,332`. Timber, textiles,
   stone, boats and the institutions thread would each stack a new rung on a rung nobody climbs.
3. **The benchmark's own framing works against the capability it most lacks, exchange across a dependence (C4).** The peoples aim is
   "its living numbers less the other peoples' together" (`proposals/peoples_benchmark.md:12-13`). Opus heads refuse partners and
   help across the line because it lowers their score (`narrowdale_talk_reading.md:60-73`). Dropping the two-peoples wording raised
   all-Haiku person-days by about 28% (findings_since_monoculture.txt). No new mechanic will create contact while the score punishes
   it.
4. **When agents failed a real food dependence, the worlds were redesigned to remove it.** In Fairwater the Smiths' head died at the
   market "offering copper that nobody would take for food" (`ladder_tests.md:55-62`). The Narrowdale Smiths died out in all 7 runs
   because the copper household grows no food (`demography.md:95-102`). The ladder worlds then gave "a small food source for every
   craft household, and every house starting with 20 days of meals" (findings). A test of exactly this, the **dependence ladder**
   (`proposals/dependence_ladder.md`: a copper village at 0.61, 1.79 and 1.79-with-oxen times what its land feeds, with a null
   arm), was designed and generated on 3 Nov and never run. It is the most direct exchange test the project owns, and it needs no new
   mechanic.
5. **Most proposed "supply chains" stay inside one household.** Seasoning, conversion, retting, dressing a kill and turf roofs are
   recipes. The chains that pass the supply-chain test are already named in the project's own notes but buried: the heavy plough
   "needs a team of oxen no household owns alone" (`economy_later.md:30`); irrigation needs "a crew to dig and keep ditches; an
   institution to share the water" (`:29`); tin and bronze come "from two distant places" (`:41`); timber's raising needs a crew of 6
   to 25 on one day, and its woodward rations a common (`02zzzi_timber/scouting.md:285-296`).

## 2. Table

Capability ids are from the brief: C1 planning, C2 exploration, C3 division of labour, C4 exchange, C5 collective action,
C6 commons restraint, C7 knowledge transmission, C8 growth, C9 shocks, C10 learning from feedback.

### A. Content extensions (new goods, crafts, chains)

| Extension | What it would add | Cap. | Gate it would create | Cross-household? | Nearest use in runs | Cost | Prerequisites | Verdict |
|---|---|---|---|---|---|---|---|---|
| The timber economy ([[W-76 The timber economy|W-76]]; units T1 to T5) | timber by weight and its carriage; poles, cordwood and bark; cleave, hew and saw to boards; seasoning; builders as a trade with soundness and a crew raising; botes and a woodward | C5, C6, C4; T3 none | without it, none: building is not binding (medium rooms, halls 0 built) | T1, T4 and T5 yes (carter, carpenter, crew, holder); T3 no | building above a small room 0; 5 timber builds; weir 0 built | 4+ goods, 3 to 4 acts, a seasoning process; about 13 words per craft line known (`craft_lines.json` mean 12.4, 161 crafts) | kilograms ([[D2-264 The fishing, hunting and materials network|D2-264]]), the building clock ([[D2-276 Making durable things runs on the year clock|D2-276]]), offices | **REFRAME** |
| The coast and the sea ([[W-88 The coast and the sea|W-88]]) | fish oil, gulls, shore salt pans, sea fishing | none: realism | none | no | salt from brine 29 planned, 0 done (a seeding bug, `mechanics.md` finding 6) | new kinds, goods, a world type | coastal worlds | **WAIT** |
| Trade between villages and markets ([[W-89 Trade between villages markets, carriage, what flows where|W-89]]) | markets, carriage, what flows where | C4, C3 | a village whose land feeds fewer than it holds | yes | 383 offers, 64 agreements, all spot; coin 0; no world seeds the existing market custom (`customs: []`) | 0 new acts if the existing market custom and coin are seeded; new acts if carriers and merchants are built | the dependence ladder run first | **REFRAME** |
| Textiles and clothing ([[W-90 Textiles and clothing|W-90]]) | flax beyond cord, wool, spinning, weaving, shoes | none now (clothing meets no need, [[D2-10 Clothing is parked|D2-10]]) | none | could be (grower, spinner, weaver) | flax pulled 1, dressed and spun 0; all cord from nettle | about 4 crafts, 3 goods; a clothing need | a cold need clothing would meet | **WAIT** |
| Pottery and clay ([[W-91 Pottery and clay crocks, ovens, daub, bricks|W-91]]) | crocks, ovens, daub, bricks | none: realism | none ("pottery jars never win", `economy_later.md:39`) | no | n/a | crafts and goods | none | **CUT** |
| Boats, barrels and the cooper ([[W-92 Boats, barrels and the cooper|W-92]]) | seine, coracle, brine in barrels | C2 (water travel), C1 (keeping) | none shown | the cooper as a trade, maybe | barrels and salting tubs 0 made; hard curing 0 | a vessel class, new acts | seasoned boards (timber T3) | **WAIT** |
| Stone and quarrying ([[W-95 Stone and quarrying|W-95]]; [[L-172 Limestone and lime|L-172]] lime) | field stone, quarries, dressing, masons | none (Zach: "isn't super thought out") | none | possible (quarry as a fixed site) | stone buildings 0; walls 0 though 21 know walling | a chain plus a kiln | none | **CUT** the thread; the quarry already exists as a fixed-site chokepoint in the bicultural designs |
| The wildlife economy and husbandry ([[W-67 Extending the wildlife economy|W-67]]; packs K3 and K5 to K8, [[L-117 Wildlife pack K3 forays, methods and knowing|L-117]] to [[L-121 Wildlife pack K8 crafts and wild goods|L-121]]) | forays, nets, bows, keeping (dogs, warrens, dovecotes, apiary), land works, leather, horn, glue | C1 (husbandry), mostly none | none | rights in wild things (pannage, piscary) could be | active hunting 0.08 meals a unit; drives and nets never used; fowling 0 | very large: dozens of kinds and crafts | the wild layer core ([[L-126 The wildlife's core mechanisms not built|L-126]]) | **WAIT** |
| Wildlife packs K9 coast, K10 illness, K11 lodgers ([[L-122 Wildlife pack K9 coast and cliff|L-122]] to [[L-124 Wildlife pack K11 lodgers of buildings|L-124]]) | seabird cliffs, rabies and ague, deathwatch beetle | none: realism | none | no | n/a | large | n/a | **CUT** |
| Stage 5 of the wave, works ([[W-106 Stage 5 of the wave, works|W-106]]) | the building clock's hold released, border fences in sections, site materials, turf and brush roofs, clearing a plot at a time | none: realism | none | no | fences 520 done; gates 4; repair 1,058 of 2,716 done (mostly "the house is sound") | several acts and rules | the stable engine ([[W-111 Priority thread a|W-111]]) | **WAIT** |
| Stage 5b part 1, making ([[W-107 Stage 5b of the wave, the gaps closed|W-107]]) | dressing a kill (hide, bone, tallow), the withy bed, retting pit, flax end to end, granary on staddles, gear as pieces | mostly none; bone unblocks mending (C1) | none, except gear mending | no | mending 107 of 580 done; 222 refused for want of a bone hook | about 10 rows, 1 act | [[W-111 Priority thread a|W-111]] | **WAIT** (bone from slaughter belongs as a fix to the existing chain, in the making area) |
| Stage 5b part 4, the water's year ([[W-107 Stage 5b of the wave, the gaps closed|W-107]]; [[D2-347 A water-only village should be able to last the year|D2-347]], [[D2-348 A water-only village is made able to last the year by|D2-348]]) | spring lamprey run, coarse fish spawning, resident fish sized to a quarter of the village | C1 (the spring gap) | a water-only village lasting the year | no | water is already the strongest source: weir 17 meals a take, sets 1.10, line 0.75 a unit (`food_returns.md`) | data rows, signs | [[W-111 Priority thread a|W-111]] | **WAIT** (more food on the strongest source widens the imbalance) |
| Forays ([[W-12 Forays trips out into the land and back, with what is found and told|W-12]], [[L-105 Forays as their own track|L-105]]) | trips told in one's own words, turned into a route by a small model call; places named in memory | C2 | settling new land | no | travel 825 planned; "new lands ignored" (river run findings) | 1 model call per foray a day, a route grammar, a memory store | timeline, place memory | **WAIT** |
| Environment systems: floods, drought, fire ([[W-49 Environment systems|W-49]]) | eight land stocks; floods, droughts, freezes, wildfire as thresholds | C9 | a shock to recover from | no (unless relief crosses households) | 21 of 25 deaths in the river run were hunger, not hazard | eight stocks, new signs | climate from the land ([[Q-56 How the weather should follow each place's climate from the generated…|Q-56]]) | **WAIT** (use shock forks on existing weather first) |
| Health, fatigue and illness ([[W-87 Health, fatigue and illness|W-87]]; [[L-9 Disease (mortality, the sick, immunity, nursing, a healer)|L-9]], [[L-155 Vermin fleshed out properly, with disease and sanitation|L-155]], [[L-157 Rest days, with health, fatigue and illness|L-157]], [[L-193 Overexertion costs|L-193]]) | rest days, illness, vermin and sanitation, nursing, a healer | C9; healer C3 | sickness as a shock | nursing, a healer could be | deaths mostly hunger; rest 859 acts, 234 by two weak models | a need, an act, signs | needs registry ([[WA-10 A person's needs as a registry|WA-10]]) | **WAIT** |
| Signs of the river: truthful feedback ([[W-72 Signs of the river|W-72]]) | a failed hand-fishing in a run says the river teems but hands are not enough; fishers seeded with the runs | C10, C1 | none new; makes an existing gate legible | no | low and medium runs worlds barely fished and starved the first winter ([[W-69 Nutrition worlds|W-69]] notes) | signs rows; no new act | none | **ADMIT-LATER** (the failure-truth part only) |
| Economy options kept for later (`economy_later.md`): heavy plough, irrigation, tin and bronze | a plough team no household owns alone; a ditch dug and kept by a crew, with water shared; two metals from two distant places | C5, C6, C4 | heavy clay or dry fields that no household can work alone | **yes**, by construction | ploughing done; pack oxen led about 10 times; a drive's party never formed | 1 tool, a shared-work act already present (`with`) | the party option shown in the prompt | **REFRAME** |
| Economy options kept for later: armour, seed drill, the press, gunpowder, lenses, pigeons, coal, metal-jawed traps | era goods | none | none | no | attacks 0 in 39 runs | n/a | n/a | **CUT** |

### B. Infrastructure (time, needs, identity, the society part, generation)

| Item | What it would add | Cap. | Needed to gate or measure? | Cross-household? | Nearest use | Cost | Prerequisites | Verdict |
|---|---|---|---|---|---|---|---|---|
| Time within a day ([[WA-2 Time within a day as a spine seam|WA-2]]; [[DA-7 Within a day|DA-7]], [[DA-16 Time within the day runs on a more general scheduler with clear…|DA-16]] partly accepted) | acts with spans; parts of the day; `when` | none directly | no. Drives failed because the party option is not shown (`bench/prompt_audit.md` §2), not for want of a timeline | no | drives 0 of 27 | the day loop rewritten | overhaul waves | **WAIT** |
| Reacting within the day ([[WA-3 Reacting within the day|WA-3]]) | wakes from events, appointments and watches | C9, C5 | no | could be (appointments) | evening meetings 23 in 39 runs | more model calls a day (to be measured by a dry run) | the timeline | **WAIT** |
| Timed actions ([[W-94 Timed actions|W-94]]; [[L-102 Acting at different times of the day, as one general system|L-102]], [[L-176 Noticing in parts of the day, so what is seen at mid-morning can…|L-176]]) | working through the night, getting up at dawn, fatigue | none | no | no | n/a | the timeline plus fatigue | [[WA-2 Time within a day as a spine seam|WA-2]] | **CUT** as its own thread (fold into [[WA-2 Time within a day as a spine seam|WA-2]]) |
| Goods with identity ([[WA-1 Goods with identity|WA-1]]; [[L-156 The locked chest and its key|L-156]] the chest) | letters, keys, tallies, seals as pieces | C4 (credit by tally), C5 (seals) | not now | yes, once credit is used | promises 1, instalments 0, writing 0, coin 0 | kernel change; acts name pieces | stored replays ([[OA-1 Build the migration's safety net now, as test code only|OA-1]]) | **WAIT** |
| A person's needs as a registry ([[WA-10 A person's needs as a registry|WA-10]]) | ration, heat and shelter as one mechanism; only food built | none (a refactor) | only if it emits shortfall by need and source for the economy audit | no | n/a | refactor | overhaul | **WAIT** |
| Levels of abstraction ([[WA-5 Levels of abstraction|WA-5]]) | compression (bots, counts) apart from granting | none | lowers cost | no | heads-only arms already give most of a strong model's effect at about a third of the cost (findings) | design | [[DA-6 No abstracted societies run elsewhere in a world, for now|DA-6]] | **WAIT** |
| The society layer ([[WA-4 The society layer and what the engine may know about a society|WA-4]]) | society as its own part; people enforce ([[DA-5 People enforce|DA-5]]) | C5 | no | yes | attacks 0; thefts 25; debts released 1 | about 90 calls in 18 modules moved | [[QA-18 Where the line is for what the engine may know about a society|QA-18]] | **WAIT** |
| Households into institutions and laws ([[W-86 Households generalised into institutions and laws|W-86]]; [[L-173 Rules as the grammar of norms|L-173]], [[L-74 What Cybertron 2 lacks for a society richer than Cybertron 1's|L-74]], [[L-151 A household as a shared book of standing rules people subscribe to|L-151]]) | lordship, rights, courts, by-laws in the book's grammar | C5, C6 | only once a commons or shared work binds | yes | households founded 1, left 3; meetings 23 | grammar, offices, enforcement acts | a binding commons | **WAIT** |
| Removing the engine's telling of thefts ([[L-174 Remove the engine's automatic detection and telling of breaches and…|L-174]]) | people learn of a taking only by what they sense | C5 | yes, for a clean enforcement measure | yes | thefts 25 | signs change | none | **WAIT** (until theft or enforcement is common enough to measure) |
| Space unified ([[W-96 Space unified everywhere|W-96]]) | one scale of area everywhere | none | only if the audit's return per land is inconsistent | no | n/a | calibration across data | none | **WAIT** |
| The waters made general ([[W-108 The waters calibrated across many generated environments|W-108]]) | resident fish, shallows and runs general over generated worlds | C2 (varied worlds) | no | no | water the largest food share | data and generator | none | **WAIT** |
| The generator redesign ([[WV-6 The generator redesign|WV-6]], [[WV-8 The lean generator rebuild, built|WV-8]]; A1 to A4e built) | deterministic built worlds, stages, layer files; A5 the engine reads the built world | measurement | yes for **seed variation** (`demography.md:115-125`: "vary the world seed", or the same founders die on the same days) and the **gate at build** | n/a | B1 determinism built | the A5 read path | 37.4 on merge | **ADMIT-NOW** for the gate and seed variation only; A5 WAIT |
| The signs design (02zzzk) | attending finds its target (60% of attends found nothing); a new `look` act; second-order rows (keeping time, a trap's nights left) | C10, C1 | the attend fix is a fault (already [[D2-346 The signs design|D2-346]]); `look` is new | no | 128 of 213 attends found nothing | 1 act, rows | none | **WAIT** for `look`; the attend fix is a FIX in the signs area |
| Trying and learning (`trying_and_learning.md`) | difficulty classes (built, `learning.py:30-36`); every failure tells a true cause or the next lesson (not built, `learning.py:22`); aptitudes; transfer between skills | C10, C7 | yes: refusals and failures are the feedback channel | no (teaching is) | teaching 68 sessions of 182 and 252 planned; 68 teach acts refused | failure lines per craft; no new act | none | **ADMIT-LATER** (failure lessons first; aptitudes and transfer WAIT) |
| Knowledge in their own words (`knowledge_in_their_own_words.md`) | a short core (built as [[D2-314 The eleven act shapes are the verb list|D2-314]]: 2,016 against 7,174 words); knowledge by person (built); a growing memory; attention as learning | C7 | partly built | no | lines passed to children 210, 201 kept (`bench/knowledge_passed_reading.md`) | memory words a person | none | **WAIT** for the rest; its measurement part is in C |

### C. Measurement and benchmark work

| Item | What it is | Cap. | Gate | Cross-household? | Evidence | Cost | Verdict |
|---|---|---|---|---|---|---|---|
| The dependence ladder ([[L-50 Calibrate the carrying burden|L-50]], `dependence_ladder.md`) | a copper village at 0.61, 1.79 and 1.79-with-oxen times what its land feeds; null arm; casts identical | **C4**, C3 | food must cross households and villages | **yes** | never run; the Fairwater and Narrowdale Smiths died at exactly this gate | 3 worlds; heads-only arms about $40 for 60 days (Narrowdale runs 7 and 8) | **ADMIT-NOW** |
| Subsistence worlds ([[W-69 Nutrition worlds|W-69]], `subsistence_worlds.md`) | each livelihood alone on a grid of skill and capital, bots against models | C1, C3 | the per-livelihood surplus that makes specialising pay | no (stage 3 yes) | bots fed 9.1 a fisher on the high runs arm; low and medium starve | bots free; a few live runs | **ADMIT-NOW** (the pipeline's isolation test) |
| Supply-chain and gate checks at build ([[L-49 Automated supply-chain and dependence checks for generated worlds|L-49]]; stage 5b part 3 G70, G71; [[L-183 The gate check checks only building holdings|L-183]]) | every designed dependence verified to bind, every gate checked at world build | all | yes | yes | the gate check covers only building holdings ([[L-183 The gate check checks only building holdings|L-183]]); seeding bugs found by hand (brine pan with no brine) | code only | **ADMIT-NOW** |
| Monoculture worlds ([[W-201 Monocultural benchmark worlds|W-201]] to [[W-204 200-day monoculture runs on Fallowmere and the Scattering, the five…|W-204]]) | small founders, large land, long runs; graded goal line ([[D5-1 Monoculture benchmark runs seed the graded goal line, in the same…|D5-1]]) | C1, C8, C9 | the first winter, the spring gap | within a people | the Scattering: about 90% of variance from the model; Sonnet above every Haiku run (p = 0.012) | Haiku runs a few dollars | **ADMIT-NOW** as the regression worlds |
| The peoples benchmark aim ([[D4-115 The peoples benchmark's worlds|D4-115]] to [[D4-118 The land generator takes a designed world|D4-118]]) | "own numbers less the others'" | C4 | punishes contact | yes, negatively | cross-people partners refused for score; framing lift about 28% | wording only | **REFRAME** |
| Bicultural worlds (Marchwater, Narrowdale; ladder worlds Twinmere, Fairwater, Wealdmarch) | two peoples with interlocking chokepoints | C4, C3 | designed; softened by a food source for every craft household | yes, on paper | 11 of 3,010 utterances heard across peoples; "from another household" 0 in Narrowdale runs 9 and 10 (`narrowdale_links.md` §1) | world rebuilds | **REFRAME** (with [[Q-260 Should the ladder worlds|Q-260]], mixed worlds) |
| Demography and growth ([[W-93 Demography and growth|W-93]]; [[L-27 Replacement and fertility rates over lifespans against how often…|L-27]], [[L-160 Kept lines over a life|L-160]]) | births, household formation, the level population | C8, C4 | partners are the limit, not food or odds | yes, if partners come from another household | 48% of fertile woman-days partnered; 35 unpartnered Narrowdale women bore 10; 1 household founded in 39 runs | world design and measures; no new act | **REFRAME** |
| The descendants benchmark ([[L-104 MAJOR the descendants benchmark|L-104]]) | scored by living descendants on a ladder of worlds | C8 | carrying capacity | by variant | subsumed by the monoculture goal line ([[D5-1 Monoculture benchmark runs seed the graded goal line, in the same…|D5-1]]) | expensive (every person an agent) | **WAIT** |
| Knowledge passed, measured each run (`knowledge_in_their_own_words.md` §5) | what reaches a child of a parent's craft and lore, what is lost | C7 | the founders' craft dying with them | yes (teaching across households) | 31 lessons in 15 runs; 210 lines passed | a script | **ADMIT-NOW** |

### D. Smaller deferrals, grouped

| Rows | Verdict |
|---|---|
| Raiders arriving with goals ([[L-22 Raiders and other outside agents arriving with goals|L-22]]), waiting on roads for ambushes ([[L-7 Waiting on a road for camps, tolls, patrols and ambushes|L-7]]), attacks and walls beyond what is built | **WAIT**: attacks 0 in 39 runs; no contested scarcity yet (`mechanics.md` finding 18) |
| Livestock kinds and moving herds with the seasons ([[L-36 Livestock kinds beyond cattle and herds moved with the seasons|L-36]]), travel by water ([[L-38 Travel by water|L-38]]), transport and traders built out ([[L-53 Transport and traders, built out|L-53]]), growth to towns ([[L-33 Growth to towns fixed nodes, faster edges, reach by place|L-33]]) | **WAIT**: handcarts 0 made, pack oxen about 10, packs 11 made |
| Beliefs, values and customs ([[L-25 Beliefs, values and customs|L-25]]), media for a growing society ([[LA-1 The media a growing society needs, as world and information features…|LA-1]]), places held in one's own memory ([[L-205 What a person knows of places held in their own memory, not the…|L-205]]), crafting and discovering new things ([[L-103 Crafting and discovering new things|L-103]]) | **WAIT**: no gate yet. [[L-205 What a person knows of places held in their own memory, not the…|L-205]] may later matter for exploration (C2) measurement |
| Fish oil ([[L-143 Fish oil (eel and fish livers), with the coast|L-143]]), offal as bait ([[L-145 Offal's uses bait for set lines and traps, dog food|L-145]]), peat ([[L-146 Peat as fuel where there is bog|L-146]]), fowling ([[L-170 Fowling the methods|L-170]]), tanning and leather ([[L-171 Tanning and leather|L-171]]), craftsmanship ([[L-164 Builders' craftsmanship|L-164]]), daily herding and the dead hedge ([[L-158 Daily herding as cheaper crop protection|L-158]], [[L-166 Herding for as long as it takes|L-166]], [[L-167 The dead hedge and cheaper crop protection, thought through|L-167]]), fishing through ice ([[L-163 Fishing through ice|L-163]]) | **WAIT** |
| Eel skin and fish glue ([[L-144 Eel skin and fish glue|L-144]]: Zach, "TOO niche"), gulls ([[L-149 Gulls and other coastal birds, with the coast|L-149]]), strength as an aptitude ([[L-168 Strength as an aptitude|L-168]]), cairns and monuments beyond the burial cairn | **CUT** |

## 3. Cards (REFRAME, ADMIT-LATER, ADMIT-NOW)

**The dependence ladder, run on the current engine (ADMIT-NOW)**
1. Target: exchange across a dependence (C4), with division of labour (C3).
2. Gate: Minehead's land feeds 0.61 of its people in the null arm and 1.79 in the test arms. Without trade its ceiling is about
   0.56 of its people (1/1.79); with trade, the village's full number.
3. Interdependence: both ways. The farmers need copper and stone, Minehead needs food, and Wheatley is the only junction.
4. Measurement: food crossing households per person-night, by direction; Minehead's person-days against the null arm. Ladder probe:
   (a) knows: asked "where will your food come from?"; (b) when told: a seeded line naming Barrow's surplus; (c) unprompted: the
   b13 arm as built.
5. Prediction: strong heads set up standing trade (promises, work legs) within 10 days; Haiku starves in Minehead the way the
   Smiths did. Kill: if no arm, the null included, shows any food crossing villages, the interface hides it. Then fix offers or
   carriage before reading C4.
6. Cost: 0 new acts, 0 prompt words; regenerate 3 worlds (they date from 3 Nov); about $40 an arm for 60 days with heads.

**The peoples aim and the bicultural worlds (REFRAME)**
1. Target: C4 and C8 between peoples.
2. Gate: each people's chokepoints (copper, salt, the mill, the bull) bind only if the other people holds them. Today every craft
   household is given its own food, so they don't bind.
3. Dependence: a craft household depends on the other people's food, and the other people depend on its service. Take out the small
   food source the ladder worlds added.
4. Measurement: speech heard across peoples (11 of 3,010 now), goods across peoples per person-day, partners formed across peoples.
5. Prediction: with a non-zero-sum aim (own people's numbers, or the region's), strong heads trade and marry across. Kill: if
   contact stays under 1% of utterances with the aim changed and the dependence restored, the worlds are too far apart. Rebuild them
   mixed ([[Q-260 Should the ladder worlds|Q-260]]).
6. Cost: wording only, plus world rebuilds; no acts.

**Demography as exogamy (REFRAME of [[W-93 Demography and growth|W-93]])**
1. Target: C8 through C4.
2. Gate: births per 40 fertile woman-days 1.18 against about 2.4 for replacement, and 2.46 when partnered. The limit is partners.
3. Dependence: a household's growth depends on a partner from another household. Seed matches across households, not inside them,
   and none ready-made.
4. Measurement: unpartnered fertile adults with a reachable match, partnerships across households, households founded (1 in 39 runs
   now). Probe: a seeded line naming a match next door, against none.
5. Prediction: strong heads arrange matches and found households; weak ones age out unpartnered. Kill: if matches are seeded and
   partnering stays under 50% of fertile woman-days for every model, the partner act is hidden (`agree` only, `prompt_audit.md` §1).
   Fix the interface first.
6. Cost: no acts; world design and three measures.

**Trade between villages (REFRAME of [[W-89 Trade between villages markets, carriage, what flows where|W-89]])**
C4. The gate and dependence are the dependence ladder's, between villages: a village without salt or ore depends on one with the
spring or the seam, and on whoever carries. Measure goods moved along roads per person-day and coin spent. First step: seed the
existing market custom and coin (0 new acts). Kill: if coin use stays at 0, build no merchants or carriage.

**Shared capital no household holds alone: the heavy plough team and irrigation (REFRAME of `economy_later.md`)**
1. Target: collective action (C5), commons restraint (C6) for water.
2. Gate: heavy clay plots or a dry valley that yield about nothing without the team or the ditch. Ceiling without it: the light land
   only.
3. Dependence: the team needs oxen from at least two households; the ditch needs a crew and a rule for sharing water.
4. Measurement: shared-work acts done with `with` from two or more households; water taken against the rule. Probe: the party option
   shown (it is not now) and told.
5. Prediction: strong heads pool oxen in the first season; weak ones never do, as the drives never formed (0 of 27). Kill: if pooling
   stays at 0 once the party option is shown and seeded, cut it.
6. Cost: 1 tool row and a land class; 0 new acts (`with` exists).

**Timber, only its cross-household units (REFRAME of [[W-76 The timber economy|W-76]])**
Keep T4 (a framed building needs a carpenter and a crew raising on one day: C5) and T5 (a woodward allots a common's cut: C6). Drop
T3 seasoning and boards, which are within-household recipes. The gate needs a building need above shelter first, because medium
rooms and halls were never built. Kill: if no raising draws two or more households, cut T4. Cost: 1 act (raise), an office, a
stock rule.

**Failure lessons (ADMIT-LATER, first in the queue)**
1. C10. 2. Gate: none new. It makes existing refusals teach. 3. No. 4. The share of refusals followed by a changed act within 3 days;
   repeated identical refusals (966 refused acts at doors, `mechanics.md` institutions table). 5. Strong models change after one lesson, weak ones repeat. Kill: if
   repeats do not fall, the lines are not read. 6. About 20 words per failed try; no acts.

**Truthful river signs (ADMIT-LATER)**: the same card, on fishing. Kill: no shift from hand-fishing in a run toward the trap or weir.

**Subsistence worlds, gates at build, monoculture regression worlds, knowledge passed (ADMIT-NOW)**
Each is measurement on existing mechanics. Subsistence worlds are the isolation test for each food livelihood. The gate check at
build turns "every gate verified in a dry run" into code ([[L-183 The gate check checks only building holdings|L-183]]: today it checks only buildings). The Scattering and Fallowmere,
Haiku-only on fixed seeds, are the regression suite, since they already rank models with about 90% of variance explained. Knowledge
passed is a per-run script for C7. Kill (all four): if a measure does not separate the null arm from a strong-model arm across 3
seeds, drop it.

## 4. Gaps in measurement

- **No automatic cross-household measures.** Food and goods across households and peoples per person-day (counted by hand in
  `narrowdale_links.md`), speech heard across them (11 of 3,010 was a one-off), and food concentration (the Fieldings held 1,204 of
  the Ashfolk's 1,643) are not computed each run.
- **No partner-availability measure.** No count of fertile adults with a reachable match, by household and people.
- **No refusal reason "needs a second person".** Drives, teaching and partners all fail for want of a second person the same day
  (`mechanics.md` finding 24e); refusals are not tagged that way.
- **No ladder-probe harness.** No proposal or mechanic has a knows / when told / unprompted test. The ladder worlds ([[D5-35 The ladder worlds start each house with 20 meals a person beyond its…|D5-35]]) are
  calibration runs, not probes.
- **No gate verification for dependences.** Designed dependences are not checked to bind ([[L-49 Automated supply-chain and dependence checks for generated worlds|L-49]]); the ladder worlds' food sources
  silently removed one.
- **No card fields in the records.** Proposals and threads carry no capability, gate, kill criterion or cost, so `records status`
  cannot list extensions waiting on saturation. A `cap:` and `kill:` field on thread and proposal records would make this audit
  automatic.
- **No prompt cost per feature.** Words a mechanic adds to a person's prompt are not tallied by feature; only whole prompts were
  measured (2,016 against 7,174 words). The mean craft line is about 13 words.
- **No shock forks.** No same-seed, same-day pairs with and without a flood or a failed run, which shocks (C9) need before any new
  hazard system.
