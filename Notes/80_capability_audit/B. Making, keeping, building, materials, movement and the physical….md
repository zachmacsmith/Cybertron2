---
id: docs/review/38_space_engine/80_capability_audit/B_making_keeping_building.md
kind: note
updated: "2026-12-21"
---
# B. Making, keeping, building, materials, movement and the physical world

*note · `docs/review/38_space_engine/80_capability_audit/B_making_keeping_building.md`*


Audited on main (`/home/user/cybertron2`, a7665763), read only. Usage numbers come from the bench40 counts (39 runs, 97,779 planned
acts; "P/D" means planned/done) and food_returns (36 runs, 23,007 person-nights) unless another source is named. Every benchmark
world has 8-night seasons (`season_days: 8`), so winter is 8 nights. The keeping figures below are in nights from
`data.keep_nights` (`data.py:163-196`).

## 1. Summary

38 existing mechanics: **17 KEEP, 5 FIX, 3 REDESIGN, 12 FREEZE, 1 CUT**; 11 extensions: **6 WAIT, 1 ADMIT-LATER, 4 REFRAME**.
(1) **The interface hides this area's gates.** With `craft_lines` off (Narrowdale, Marchwater, the ladder worlds), 57 of the 99
crafts here have no `does` and show as bare names ("dry fish; hot smoke fish; salt fish; smelt; copper tool", `prompt_osric_new.txt:48`),
against Zach's [[D2-350 Every act and every technique a person can take is registered with…|D2-350]] ([[L-204 D5-2's 'every technique with what it does' not met|L-204]]); keeping times are withheld by rule (`process.py:121`). In the one paired test (craftcmp, The Ford)
saying how long food keeps moved hot smoking from 40 acts to 15 and drying from under 6 to 33. (2) **The keeping gate is right on
paper but its cross-household half is unproven:** a hearth dries 8 kg a night (about one small household's winter), so the
smokehouse and salt only matter for a glut; the only glut is the too-strong weir; the ladder worlds split weir and smokehouse
across households, yet food passed between households is 0.00 to 0.07 meals a person-night. (3) **Material chains are within-household
recipes, dead or filler:** copper stalls at smelting and yields a +50% multiplier on work that does not bind; flax, gill nets and set
lines are never made; cord is fallback filler (9,479 done); **no act in the engine gives bone** (`founders._built_bone()` is False), so
bone hooks and line mending are impossible (222 refusals). (4) **About a third of the area has neither use nor gate** (large
buildings, big fittings and their upkeep, containers, carts, sleeping gear): freezing it removes about 45 acts and 550 craft-line
words. (5) **Weather presses only through winter:** the weather scheduler is off in every benchmark world, and spate and flood losses
are unmeasured.

## 2. The mechanics

Abbreviations: "xh" is cross-household; "kn / told / unpr." are the three ladder rungs (knows it / does it when told / does it
unprompted).

| Mechanic | What it is | Cap. | Gate (without / with) | xh? | Used in runs | Ladder | Cost | Verdict |
|---|---|---|---|---|---|---|---|---|
| Keeping curves and spoilage | Each good keeps for a number of nights: fresh fish 1.5, hot-smoked 2.4, smoked 9.7, salt fish 33.8, dried 41.3, grain 221 (`data.py:163-196`) | C1, C10 | Fresh catch is gone within 2 nights, so only kept food reaches winter | no | 41% of food made was lost (13,232 meals). The share spoilt is the best single sub-measure for telling models apart (Opus 0.12 to Haiku 4.5 0.84) | kn: the figures are hidden. told: craftcmp. unpr.: spoilt share | engine only | **KEEP** |
| Drying on a hearth or fire ring | Up to 8 kg a lot; dry after a night; half the weight; keeps 41 nights (`process.py:46`, `:160-161`) | C1 | Without it, little reaches winter. With it, one hearth over an 8-night autumn holds about 30 meals, about three people's winter | no | Fish 645 P / 441 D; meat 328 / 104 | told: craftcmp drying rose from under 6 to 33 | 2 acts; 54 words | **KEEP** |
| Hot smoking | Done in one act; keeps 2.4 nights, half lost by then (`process.py:93`) | C1 (as a decoy) | None. It extends keeping by about one night | no | The most-used keeping act: fish 1,981 / 1,437, meat 1,620 / 792. Hot-smoked food is 34% of all spoilt meals | told: 40 fell to 15 when the lines said "keeps hardly longer" | 2 acts; 38 words | **FIX** |
| Smokehouse (keeping smoke, racks, fire risk) | 250 kg a set; fuel 0.15 bundles a kg; keeps 9.7 nights; a wattle smokehouse can catch fire (`process.py:40`, `:157`) | C1, C4 | A glut beyond the hearth's 8 kg can still be kept for about a season | designed: the Ash hold it, the Reed the weir (ladder worlds) | Fish 252 / 135; Opus at The Ford hung 1,217 kg (in one household, where both weir and smokehouse were held) | unpr.: Opus only | 3 acts; 158 words | **KEEP** |
| Tending the smoke | A separate act to keep the smokehouse fire | none | None: hanging a lot already lights and tends that night's fire, and a keeping smoke takes one night | no | 86 / **1** ("already tended") | — | 1 act; 11 words | **CUT** |
| Hard cure | Salted goods smoked 3 nights; keeps 25.5 nights, light to carry | C4 (carrying far) | None: it keeps *less* long than salt fish (33.8 nights) | no | 0 / 0 | — | 2 acts; 72 words | **FREEZE** |
| Salting | 40 kg a unit, 10 kg of salt for fish (`data.py:697`) | C1, C4 | Gluts above the hearth's capacity are kept for a year | designed: Salters (Ash) and Anglers (Reed) in Wealdmarch | Fish 18 / 15, meat 8 / 3 (51 meals). River world, high arm: 448 kg salted once salt was to hand | told: salt to hand led to use | 2 acts; 30 words | **KEEP** |
| Salt from the saltmarsh | 1 kg a unit in summer, 0 in winter (`data.py:682`) | C1, C4, C2 | Salt is the input to salting | by place | 353 / 453 (the Scattering 364; Narrowdale 9, a day away) | unpr.: where the marsh is near | 1 act; 6 words | **KEEP** |
| Boiling brine, the brine pan, mending the pan | 4 salt a unit from 4 firewood; the pan needs 10 copper (`data.py:322`, `:687`) | C4, C1 | Inland salt | should be (copper, brine, fish) | **29 / 0**, 27 refused. A seeding bug in the Scattering (pan with no brine beside it); the copper chain stalls before a pan in Narrowdale. Mending 0 | — | 3 acts; 55 words | **FIX** |
| Milling and baking (hand mill, ox mill, water mill, bread, oven bread) | Grain 0.7 meals a kg becomes flour 1.0 (+43%) and bread 1.3 | C4, C3 | Each kg of grain gives 43% more food | yes: the Millers' mill | Water mill 29 / 11, ox mill 14 / 7, oven bread 3 / 1. The river run's mill went unused | kn: no `does` for any of them | 6 acts; 43 words | **FIX** |
| Upkeep of fittings (dressing millstones, relining the oven, clearing the leat) | A worn fitting gives half (`wear.py`) | C9 | Wear never arrives in a run (millstones after 2,000 kg ground) | — | 0 / 0, 0 / 0, 6 / 5 | — | 3 acts; 31 known words | **FREEZE** |
| Seeded stores (bins, cellar) and vermin | Spaces that take away damp, warmth and frost (`stores.py:37`) | C1 | Cured food on a bare floor keeps a third as long (damp ×3) | no | Vermin ate 712 meals in store. 77 "a cat has taken up" | — | engine; 1 store line | **KEEP** |
| Building more stores (granary, woodshed, vault, smoke loft) | Floors and rooms for a surplus | C1 | None while stores fall 70% and no surplus exists | no | Granary 17 / 5, woodshed 15 / 2, vault 0 | — | 4 acts; about 40 words | **FREEZE** |
| Containers (sack, basket, chest, salting tub, barrel) | Halve the floor-damp penalty; keep vermin out (`stores.py:57`) | C1 | Grain keeps 221 nights even at ×2 damp | no | Chest 1; all others 0 | — | 5 acts; 90 known words | **FREEZE** |
| Crude tools; tool multipliers and wear | Bare hands give 0.25 to 0.6 of the work; a crude tool 1.0 (`data.py:473-525`) | C1 | Felling is 4× slower bare-handed, clearing 2.5× | stone for tools, by place | Made 27 / 23, plus seeded tools | not measured | 1 act; 5 words | **KEEP** |
| The copper chain (mining, charcoal, smelting, copper tools, copper hooks, coin, anvil) | Ore, charcoal and smelting at an anvil give copper; copper tool 1.5× (felling 2×) | C3, C4 | A copper tool gives +50% on work that does not bind. Its threshold uses (brine pan 10 copper, plough 1) are seeded or never reached | no: the Smiths mine, smelt and smith themselves | Smelting 158 / 77 (65 refused, 24 failed); copper tools 79 / 26; coin 0 | — | 7 acts; 128 known words | **REDESIGN** |
| Cheap gear made again as it wears (rods, wicker traps, snares) | Rods last 14 acts; traps 20 nights set (`gear.py:97`) | C1 | Set gear returns 1.10 meals a unit, the best without a weir | no | Rods 407 / 371, traps 46 / 44, snares 238 / 234 | told: craftcmp rod line quoted | 3 acts; 17 words | **KEEP** |
| Nets, lines and hooks (gill net, set line, hand line, bone and copper hooks) | A gill net needs 1 kg cord and a building; set lines need 30 hooks | C3, C4 | Seeded nets rot in about 16 nights in the water; no one can replace them | designed ("the fishers get their nets from them", `founders.py:1837`) | Making: gill nets 0 (95 lessons), set lines 0, bone hooks 0. Seeded gear was set 423 and 59 times | kn: taught, never done | 4 acts; 25 words | **REDESIGN** |
| Mending gear (and bone made nowhere) | Half the gear's uses back, for a tenth of its materials | C1, C10 | Lines can't be mended without hooks, and no act gives bone | — | 580 / 107: 222 refused for no bone hook, 149 rods (made again, not mended) | — | 1 act; 42 words | **FIX** |
| Other gear (creel, keep box, dip net, hurdle) | Carrying and holding gear | — | none | no | 0 | — | 4 acts; 52 known words | **FREEZE** |
| Withies | 1.5 bundles a unit, best in winter (`data.py:493`) | C1 | Input to traps, rods, wattle houses, racks and the weir | no | 1,769 / 1,893 | — | 1 act | **KEEP** |
| Twisting cord | 0.04 kg a unit from nettle and bast (`data.py:498`) | (C3) | Input to snares and nets; snares need 0.005 kg each | designed (cord and nets) | 3,943 / **9,479**, mostly fallbacks, 89% of plans by Haiku. At most about 380 kg made; under 2 kg went into snares | — | 1 act | **FIX** |
| Flax and linen (pulling, digging a strip, retting, dressing and spinning) | Flax for strong cord (`strips.py`, `process.py:49`) | (C3) | none (nettle cord does the same work) | no | 1, 2, 1, 0 planned; dead in Narrowdale by design | — | 4 acts; 55 words; strips.py | **FREEZE** |
| Stone and quarrying | 8 stone a unit at rock; fieldstone from hoeing | C2 | Crude tools and hearths need stone; households that don't farm have none within a day (gate M4) | by place | Quarrying 10 / 11 (Marchwater only) | — | 1 act | **KEEP** |
| Woods and fuel (felling, coppice, firewood, forest stocks, the hearth's fuel a night) | 0.5 heat a normal night, 1.5 a cold one (`data.py:867`); forest falls to scrub below 40% of its trees | C1, C6 | No fire costs 1.3× in the cold; cut woods hold 5 to 15× the need | no | Firewood 2,962 / 5,475. The fallback names firewood on 62% of mornings even with over 80 nights' fuel in store (02zzzj) | unpr.: horizon wording raised stocking for cold (7 → 10–11 of 12) | 3 acts; 13 words | **KEEP** |
| Houses (small rooms, beds, shelter levels, wear, repair) | Levels from sound to ruined; unsheltered 1.5× food, 2× in the cold (`data.py:864`, `:884`) | C8, C9, C10 | Room and beds for births; weather wears houses | no | Small rooms 108 / 26, beds 30 / 16. Repair 2,716 / 1,058, mostly refused because the house was already "sound" (the level is shown) | unpr.: repairing sound houses is a C10 failure | 5 acts; 38 words | **KEEP** |
| Large buildings, finish tiers, monuments | Medium rooms, halls, storeys, fine/rich/grand, carved posts, standing stones | none | No rank or rival hall to gain | no | 0 (one cairn, at a burial) | — | 7 acts; 79 words | **FREEZE** |
| People building the big fittings (hearth, oven, anvil, cellar, millstones, water wheel, vault) | Water wheel 250 units; oven 12 | C5 (in principle) | All of them come seeded | no | 0 built | — | 6 acts; 119 known words | **FREEZE** |
| The weir as a built work | A crew of 2 builds it; sections; a gap; floods wear it (`data.py:394`, `:432`) | C5, C6, C9 | One weir feeds a village: 17 meals a take | building needs a crew; the catch goes to one household | 2 weirs, both seeded; 0 sections built (10 planned); 14% of all food; Colle 1.65 of 2.79 meals a person-night | — | 1 act + gap; 15 words | **REDESIGN** |
| Clearing for building; lots and ground (`layout.py`) | Ground on a parcel caps how much can be built there | C8 | Binds only when a green is full | no | 28 / 13 (the Scattering) | — | 1 act | **KEEP** |
| Roads of whole days; food a night out; camps | Every road is whole days long; a night out costs 1.5×, 2× in the cold (`data.py:917`) | C2, C4, C1 | Any trip between villages costs ≥2 days and food | by place | 825 travels planned. Deaths of hunger on the road: Hugh (day 3, sent with no food), Roger and Walter, Ralph at market. Camps 40 / 36. A fire on the road refused 837 times, mostly for no fuel in hand | unpr.: deaths of hunger on the road | engine; route lines | **KEEP** |
| Road options (on trouble, meetings, gathering on the way, stop at, searching) | Choices made at departure | none | none | no | "Push on" (listed first) is 80% of choices; stop at 2 | — | 5 modifiers; 31 words | **FREEZE** |
| The carry limit and the pack basket | 10 kg on foot, +15 with a pack (`data.py:913`, `world.py:390`) | C4, C2 | Only light, valuable goods are worth carrying | by place | 209 travels refused for weight; packs 12 / 11 | — | 1 act; 12 words | **KEEP** |
| Handcart, pack ox (leading it with a harness) | +115 kg on a track; an ox carries more again | C4 | Bulk carrying, but no world needs any | — | Handcart 1 / 0; pack ox led about 10 times; harness 3 / 1 | — | 3 acts; 37 known words | **FREEZE** |
| Bedroll and tent | Lower the food and cold of nights out | C1 | Long journeys, which no world has | no | 0 / 0 | — | 2 acts; 24 known words | **FREEZE** |
| Seasons and winter | Units 7 in summer, 5 in winter; ice closes fishing; wild food in winter is 10% of its year; frost loss on crops | C1, C9 | The binding test of planning | — | Food held before winter tracks survival (+0.34). Fallowmere: Opus 21.3 a head, Sonnet 7.8. World 0b reached winter by day 13 and died | unpr. | engine | **KEEP** |
| Floods and spate | A trap is wrecked at 0.5 (spate) and 0.85 (flood); weirs wear; retting is washed away (`data.py:447`, `wild.py:3461`) | C9 | Shocks to set gear | — | **not measured** | — | engine | **KEEP** (measure it) |
| The weather scheduler (eras, years, shocks; `climate.py`) | Weather that varies by place and year; the dark year | C9 | none in the benchmark | — | Off in every benchmark world (on only in the water, nutrition and plenty worlds) | — | 388 lines; 0 prompt | **FREEZE** |

Proposed extensions:

| Extension | What it is | Cap. | xh? | Verdict |
|---|---|---|---|---|
| Tanning and leather ([[L-171 Tanning and leather|L-171]]; [[D2-327 Tanning and leather are deferred from this wave until the rest is…|D2-327]] deferred) | Bark, lime and pits give leather for harness, packs and bellows | C3, C4 | can be | **REFRAME** |
| Lime kiln ([[L-172 Limestone and lime|L-172]]) | Lime for mortar, tanning and fields | — | — | **WAIT** |
| Pottery and clay ([[W-91 Pottery and clay crocks, ovens, daub, bricks|W-91]]) | Crocks, ovens, daub | — | — | **WAIT** |
| Boats, barrels, the cooper; fen and boats ([[W-92 Boats, barrels and the cooper|W-92]], [[L-125 Brief 5's fen and boats half (pack K4's rest)|L-125]]) | Seines, coracles, brine in barrels | C2 | — | **WAIT** |
| Environment systems ([[W-49 Environment systems|W-49]]; [[D2-221 The land in three speeds|D2-221]] to [[D2-228 Calibrate across a distribution of worlds|D2-228]] accepted, not built) | Floods, drought, ice, fire and silt from the land's stocks | C9 | through commons | **ADMIT-LATER** |
| House fire and wildfire; building risks ([[L-21 Fire house fire and wildfire in the scheduler, spreading along the…|L-21]], [[L-46 Levels of fire|L-46]] to [[L-48 What can happen to buildings and fittings, by weather and use|L-48]]) | Fire spreading along the parcel graph | C9 | — | **WAIT** |
| Bridges, ferries, huts and tolls ([[L-5 Building on landmarks|L-5]]) | Works built on road landmarks | C5, C4 | yes | **REFRAME** |
| Transport and traders, ox cart ([[L-53 Transport and traders, built out|L-53]]) | Carts, wagons, a merchant | C4 | — | **WAIT** |
| The economy web: about fifteen chains (`economy_web.md`) | Chains of different shapes that cross | C3, C4 | some | **REFRAME** |
| The woods and the wild next (`woods_and_wild_next.md`) | Bows, dogs, warrens, forest law | C5, C6 | forest law | **REFRAME** (forest law only; the rest WAIT) |
| Economy options kept for later ([[L-13 Economy options kept out of the first worlds|L-13]]) | Iron, armour, seed drill, slash and burn | — | — | **WAIT** |

## 3. Cards

Fields: 1 capability, 2 gate, 3 interdependence, 4 measurement and ladder, 5 fix and kill criterion, 6 cost.

**Hot smoking (FIX).** 1 C1, C10 (a decoy a careful planner avoids). 2 None of its own: legitimate only as a recognisably wrong
option. 3 None. 4 Preserved fish by method; spoilage of hot-smoked food; "when told" already shown by craftcmp. 5 Give every keeping
act its keeping time in nights in its `does`, overriding `process.py:121` (an amendment to [[D2-350 Every act and every technique a person can take is registered with…|D2-350]] for Zach). Strong models should
stop hot smoking for storage; kill (cut it) if its share stays equal across models once times are shown. 6 About 10 words an act.

**Boiling brine and the pan (FIX).** 1 C4, C1. 2 Inland salt. 3 Brine with the Salters, copper from the Smiths, fish with the
Fishers. 4 Salt made, and salt carried to another household. 5 A build check that every seeded fitting works (brine beside the pan);
seed the pan in benchmark worlds rather than hang it on copper. Kill: no salt leaves the Salters by day 60. 6 None.

**Milling (FIX).** 1 C4, C3. 2 +43% food from grain (25% of the diet). 3 The Millers' mill. 4 Grain milled for another household;
never probed. 5 A `does` that names the gain; one test with the mill at the farmers' village to separate the 10 kg carry from
knowledge. Kill: told and in reach, under 10% of grain milled. 6 About 15 words.

**Mending and bone (FIX).** 1 C1, C10. 2 Lines die without hooks. 3 Bone could come from herders and hunters, but slaughter and kills
give meat, hide and tallow only (`data.py:624`, `wild/kinds.py` TAKEN). 4 Mends done over refused. 5 Add bone to slaughter and
kills, or drop bone hooks and leave hooks to the smith. Kill: "no bone hook" refusals do not fall. 6 None.

**Twisting cord (FIX).** 1 (C3), feeding nets. 2 Small: snares need almost none. 3 Designed (cord to nets to fishers), unrealised.
4 Cord made against used; the fallback share. 5 Show unused cord in the morning store line; read the fallback share as a C10/C1
measure (Haiku's weakest), not as economy. Kill: nets still 0 after the nets redesign, then freeze cord. 6 None.

**The copper chain (REDESIGN).** 1 C3, C4. 2 Today a +50% multiplier on unbinding work; make copper the only way to thresholds (the
brine pan, the plough, set-line hooks). 3 Split the stages: ore at a miners' place, charcoal with the woodsmen, the forge with the
smiths. 4 Copper crossing households; ploughs and pans made; a tutorial world where a smelt must be traded for. 5 Strong heads broker
ore and charcoal, weak ones stall; kill if no copper crosses a household by day 60 in 3 seeds. 6 No new acts; seed ore of at least
5.4 a smelt.

**Nets, lines and hooks (REDESIGN).** 1 C3, C4. 2 Nets and set lines wear out inside a run (`gear.py:97`), so fishing beyond the hand
needs a supply. 3 Only the net-making household knows nets. 4 Nets made for another household; unit-test net-making in a tutorial
world first (95 lessons, 0 nets: an interface or recipe fault is suspected). 5 Kill: the unit test passes and no net crosses a
household in 3 seeds; then freeze. 6 A `does` line each.

**The weir (REDESIGN; as a work, its catch is the fishing section's).** 1 C5, C6 (a shut gap takes from upstream), C9. 2 Lifts a
village's ceiling, but one household takes it (Colle 1.65 of 2.79 meals a person-night). 3 Make taking, not only building, need the
declared crew, with shares; cut `hold` to 40 or `share` to 0.15. 4 Sections built and mended by crews; catch shared; a world with an
unbuilt site. 5 Kill: no crew forms in 3 seeds, or one household still takes over 60%. 6 None.

**Environment systems (ADMIT-LATER).** 1 C9. 2 Floods and drought that need stores or help. 3 Through commons and gifts. 4 Stores at
the shock against deaths after. 5 Only after the winter gate saturates (top models keep everyone through two winters), and turn the
existing `climate.py` on before building anything; kill if shocks hurt strong and weak models alike. 6 Engine only.

**Tanning (REFRAME):** only as hides (herders, hunters) plus bark (woodsmen) to a tanner and on to harness and pack makers; kill if no
leather crosses a household. **Bridges and tolls (REFRAME):** only as a chokepoint whose toll needs people to keep (C5). **The economy
web (REFRAME):** keep only chains crossing households or places (metal, salt, leather, the coppice as a commons); ask of each "which
dependence does it create?". **Forest law (REFRAME):** a forester and reserved game are a C5/C6 gate needing enforcers; bows, dogs
and warrens wait.

## 4. Gaps in measurement

- **Units per act** are not recorded (food_returns caveat). Without them there is no return on any processing or building act.
- **Goods passing between households, by kind** (salt, cured fish, flour, copper, tools, nets): only food passed is measured. Every
  cross-household verdict above needs this, run automatically.
- **Spoilage by keeping method and by household,** automated from the ledger. bench40 did it once by hand.
- **The tool factor at each act** (bare, crude or copper) is not logged, so whether tools or copper change anything can't be told.
- **Gear lives:** nets and traps worn out, mended or lost to spate ("torn from their stakes"). No counter exists.
- **House level over time,** and the food and cold cost of poor shelter.
- **Fuel-nights in store** and cold hearths at the start of winter.
- **Travel refusals by cause** (weight, fuel, food), and loads carried by packs.
- **A chain-closure check at build time:** every input of every seeded technique is given by some act or seeded in reach (catches
  bone, brine beside the pan, ore below a smelt's need). `founders._built_bone` is the one ad hoc example.
- **No ladder probe exists for any mechanic here.** The only "when told" contrasts are craftcmp (one run an arm, confounded in
  Fallowmere) and the river world's salt.
- **Units in the cost column are approximate:** word counts are old `does`/label/hint words or craft-line known words, counted
  with read-only Python. Tokens per run are not measured.
