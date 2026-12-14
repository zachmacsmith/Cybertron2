# The engine's mechanics: what a world must seed, and what the runs used

Overnight work, 14 Dec 2026, for the new bicultural worlds (small, medium, large) that should "utilize all the mechanics that exist
in the world" (Zach). Counting script: `mechanics.py` (read only; no model calls); data: `mechanics.json`.

**What was counted.** 39 LLM runs and one 8-day bot run, 97,779 planned acts:

- Narrowdale: runs 1, 2, 3, 7, 8, 9 and 10. Runs 9 and 10 were still running and are counted to their last checkpoint (about
  day 100 and day 79).
- Marchwater: runs 1 and 2. Both stopped at day 8 or 9, so their sample is tiny.
- Fallowmere (`m1b_*`): 10 runs.
- the Scattering (`m5_*`): 13 runs plus `m5_bot8`.
- `mono_m1_heads*` and `mono_m5_heads*`: 3 runs each.

Each act is counted three ways:

- **planned (P):** the people's own choices, read from the day's final `plan` in `turns.jsonl`.
- **done (D):** the engine's action record, the state's `acts`. It includes household-book fallbacks and children's ordered work,
  so D can be larger than P.
- **refused (R):** result lines that start "Refused:" or "Not done:".

Counts are given as P/D for all runs, then for Narrowdale alone (ND). The models named are those that planned the act.

---

## Findings

1. **Use is very uneven.** Six things take about half of everything done: gathering wild food (21,000 done), twisting cord
   (9,500), fishing with a line (6,000), gathering firewood (5,500), care of children (4,400) and tending set gear (4,900). Most of
   these are cheap acts that need nothing seeded but land.
2. **Twisting cord is mostly filler.** It was done 9,479 times but planned only 3,943 times, 89% of those by Haiku 5.5. The rest
   are household-book fallbacks: when a person has spare units, the book twists cord. Cord itself is rarely the point.
3. **About 40 of the 162 techniques were never done, and about 25 more were done fewer than 10 times.** Most of the unused ones
   are in four places:
   - the upkeep of the big fittings;
   - the second-tier crafts (containers, net-making, linen);
   - the building ladder above a small room;
   - every monument except a cairn.
4. **Seven verbs were never or almost never used:** attack (0), writing on a building (0), erasing a line (0), releasing a debt
   (1), founding a household (1), leaving a household (3) and revoking a grant (4). Nobody in 39 runs attacked anyone. Writing
   needs a building and the `writing` package is off by default (feature_packages §7), so it was never in play.
5. **The copper chain is seeded in Narrowdale and Marchwater, but it nearly stalls at smelting.**
   - Smelting: 158 planned, 77 done, 65 refused, 24 failed tries.
   - A rough or capable smith needs 4.2 to 5.4 ore for one smelt. The Smiths start with 3 ore each.
   - So copper tools (79 planned, 26 done), copper hooks (2) and coin (0) barely happen.
   - Coin was never struck in any run: no world seeds a market or a price (`customs: []` everywhere), so coin has no use.
6. **Salt from brine never worked anywhere.** Boiling salt: 29 planned, 0 done, 27 refused.
   - In the Scattering and mono-M5 worlds a brine pan was seeded in a Salt House with no brine spring at it or beside it. 25 of
     the refusals say exactly that. **This is a seeding bug in those worlds.**
   - In Narrowdale the spring at Brinewick is seeded, but it is a day from any home and has no pan. A pan costs 10 copper and 4
     stone, and copper is the stalled chain (finding 5).
   - Mending a brine pan was never done.
7. **Salt is therefore the missing link for cheese and curing.**
   - Cheese: 8 planned, 2 made, 8 refused. Most refusals are "you have no salt".
   - Salting fish (15 done) and salting meat (3 done) happen only where a saltmarsh is worked in summer. The salt pan was done 364
     times in the Scattering, and 9 times in Narrowdale, where Saltmouth is a day off.
   - Hard curing of fish or meat (smoking salted fish or meat) was never done.
8. **The mill and oven are seeded, but people rarely use them.** In Narrowdale: the water mill 10 done, the ox mill 7, oven bread 1,
   hearth bread 8. Their upkeep was never done (dressing millstones 0, relining the oven 0; clearing the leat 5). Grain is mostly
   eaten whole. Milling pays only when grain is plentiful and someone carries it to the mill.
9. **Flax and linen are dead in Narrowdale by design.**
   - The maker turned the Fishers' field at Upper Reach into the Haywards' hay meadow, so the flax seed in the Fishers' store has
     nowhere to grow.
   - Across all runs: pulling flax 1 planned, digging a strip 2, retting 1, dressing and spinning 0.
   - All cord comes from nettle and bast (twisting cord).
10. **Gear people use is mostly gear the world seeded.**
    - Set from seeded gear: gill nets set 423 times, set lines 59, wicker traps 1,312.
    - Made by people: gill nets 0 (all 95 mentions were lessons), set lines 0, dip nets, creels, keep boxes, hurdles, sacks,
      salting tubs and barrels 0.
    - Of the gear crafts, only wicker traps (44), snares (234), fishing rods (371) and hand lines (15) were made.
    - Mending gear was planned 580 times and done 107 times: it needs a bone hook nobody has (222 refusals), and a broken rod is
      made again, not mended (149 refusals).
11. **Hunting is used, but not the social ways of hunting.**
    - Plenty: hunting the wild (1,024 done), stalking (427), snaring (1,801), digging out dens (25).
    - Hunting drives: 27 planned, 0 done. 25 were refused because nobody joined the hunter's party ("with"), so the drive's
      group-hunt mechanic never ran.
    - Fowling with nets, breaking beaver dams and taking young from a colony: 0, 0 and 1.
12. **Building above a small room never happened.**
    - Rooms and fittings: medium rooms, halls, vaults, ovens, anvils, cellars, millstones and water wheels 0 built; small rooms 26;
      granaries 5; woodsheds 2.
    - Building materials: 5 builds were in timber, none in stone, and none had a second storey.
    - Finish: fine, rich and grand were never chosen.
    - Monuments: no carved posts or standing stones; 1 cairn, raised at a burial. The weir is seeded; people planned weir work 10
      times and built none.
    - A world gives no reason to build beyond shelter: no rank, no stores to protect, no rival hall.
13. **Repair is a common wasted act.** Of 2,716 repairs planned, 1,058 were done. Most refusals say "the house is sound", so people
    are guarding against a risk they cannot see.
14. **Exchange is all spot trade.**
    - People made 383 offers and closed 64 agreements (36 in Narrowdale, 0 in Marchwater).
    - In the 61 agreements kept in the final states: 113 legs were paid at once, 8 were days of work, 1 was a promise by a day,
      none were instalments and none were land.
    - Releasing a debt: 1. Withdrawing an offer: 46.
    - No world seeds coin, a market or prices.
15. **Households hardly change.** Over 39 runs: 12 people were admitted to a household, 1 household was founded, 3 people left a
    household and 3 partnerships ended. People named heirs, or a new head after a death, 205 times.
16. **Kin and life work and are heavily used.**
    - Trying for a child: 1,945 planned. 215 births.
    - Partners: 73 planned, 45 partnerships made.
    - Care: 4,412 done.
    - Children's standing orders: only 11 planned, 9 of them by Fable 5.2 heads.
17. **Teaching is tried but often refused.** 182 teach and 252 learn sessions were planned; 68 sessions happened. 68 teach acts were
    refused: the teacher did not know the craft well enough, or the learner had not set the time aside.
18. **Conflict never happened.**
    - Attacks: 0. Raids: 0.
    - Thefts: 25, almost all fish taken from another's traps.
    - Guarding: 86 planned. Guarding a field against beasts: 130 done.
    - Barring a door: planned often, but 456 "set" acts were refused in Narrowdale, mostly because only the house's head may bar its
      door, or because the gear was not in hand.
19. **Enclosure is used for fences but not walls or gates.** Fences: 520 done. Walls: 0, though 21 people in Narrowdale know
    walling. Gates: 30 planned, 4 done; the rest were refused because the field had no fence and so no gate.
20. **The roads are used, but not their gear.**
    - 825 travels planned and 214 departures in Narrowdale.
    - Weight: 209 travels were refused, most because the traveller carried more than 10 on foot, and nobody makes packs (11 made). Handcarts: 0
      made, although Narrowdale seeds a cart track and two people who know how. Pack oxen: led about 10 times.
    - Gear for the road: bedrolls and tents 0 made; camps 36 built.
    - Lighting a fire on the road: 837 refused, mostly for want of fuel in hand.
    - Road choices people did use: what to do on trouble (557, mostly "push on"), meetings on the road (567) and gathering on the
      way (343). Stopping at a place on the way: 2.
21. **Ways of doing an act (modifiers) are used in a narrow band.**
    - Used: the hunt's range (near or the wood around; "far" only 9 times), "looking for" (about 850), a cairn at a burial (94),
      a shallow grave (48), turning a crop under (10).
    - Almost never: dibbling seed (4), hiding something (5), a building's finish (0), a pack ox led (about 10).
22. **The evening meeting is barely used.** 23 meetings were called and about 65 attended, most of them in the Scattering. Talk at
    the hearth is heavy (more than 35,000 things said aloud and 42,000 private words), so the meeting adds little to it.
23. **The models differ in what they reach for.**
    - Haiku 5.5 does the bulk of the routine work: foraging, cord, herding and repair.
    - Opus 5.5 is over-represented in rare and organising acts: hunting drives (20 of 27), claims (25 of 31), offers, grants,
      salting meat (7 of 8), copper hooks.
    - Fable 5.2 heads made most of the children's standing orders (9 of 11) and half the admissions (8 of 16).
    - Sonnet 4.5 and Haiku 4.5 rest far more: 234 of 859 rests.
24. **Why the unused mechanics are unused**, in order of weight:
    - (a) **Not seeded**: the input or site is absent or out of reach. Examples: flax ground, brine beside the pan, a market.
    - (b) **Blocked one step up the chain**: the chain stalls before it reaches them. Examples: ore before smelting, copper before a
      brine pan, salt before cheese, bone hooks before mending.
    - (c) **No reason to**: nothing in the world rewards them. Examples: halls, stone buildings, monuments, coin, writing, walls,
      attack.
    - (d) **Too costly for the day**: a 4-unit oven bread, a 250-unit water wheel, a 200-unit hall.
    - (e) **Needs a second person to agree the same day**: hunting drives, teaching, partners.
    - (f) **Refused by a rule the person does not see**: barring a door, gates without a fence, repairing a sound house.

---

## Mechanics, by area

Columns:

- **Source:** the engine file that does it.
- **Seed:** what a world must give for people to be able to use it.
- **ND:** whether Narrowdale seeds it. Marchwater seeds the same set unless noted.
- **Used:** planned/done, all runs; then Narrowdale; then the main models. Rows marked "A" are verbs or modifiers whose use is read
  from the plan's keys and from results and journal events, not from the action record.

### Food: farming

| Mechanic | Source | Seed | ND | Used | How a new world could give a reason |
|---|---|---|---|---|---|
| Clearing new ground for a field | verbs.py (yield "clear"), farm.py | meadow, pasture or scrub; a tool | yes; not needed (Broadvale is empty, rich land) | 97/88; ND 0; Opus, Haiku (Fallowmere, mono heads) | a people with too little field near home and good scrub next to it |
| Sowing; winter grain; beans | farm.py, CROPS | a field, seed in store, the sowing lore | yes (2 fields, Farmers' seed) | 1,141/905; ND 204/131; all models | already used |
| Hoeing, weeding, pest work, guarding a field, clappers | farm.py, wild.py | field crops; wild pests (pigeons, rooks, deer) | yes | hoeing 1,141, weeding 553, pest work 1,395, guarding the field 130, clappers 49 (done) | already used |
| Ploughing | farm.py | an ox pair, a harness for each ox, a wooden plough, the craft | yes (the Farmers: 2 oxen, 2 harnesses, a plough) | 697/681; ND 148/138 | already used; the plough team is a chokepoint |
| Ditching, terracing | farm.py | a field; the craft (Henry has ditching, rough at terracing) | yes, as crafts | **0/0** | wet or sloping fields whose yield the work visibly raises |
| Selecting seed | farm.py | a field; the craft | yes (Henry, Margery) | 3/2 | a run longer than a year, with yields people can compare |
| Manuring and gathering dung | farm.py | dung (byres, herds) and a field | yes (dung 30 in the byres) | manure 266/265, dung 127/158 | already used |
| Reaping, hay, drying fodder | farm.py | ripe crops; meadow; green crop for fodder | yes | reap 2,151/1,645; hay 2,379/1,720; drying fodder 34/19 | already used |
| Burning the stubble; turning a crop under; dibbling | farm.py, modifiers | field; the dibbling craft (1 person) | yes | burning 4; turning under 10 (A); dibbling 4 (A) | seed scarce, so dibbling's better rate matters |
| Flax: digging a strip, pulling, retting, dressing and spinning | strips.py, process.py, farm.py | a field or meadow strip held by the flax people, flax seed, water to ret in, a building to spin in | **no**: the Fishers hold seed but no ground (their field became hay meadow) | pull 1/0, dig 2/0, ret 1/0, dress and spin **0/0** | give the net-makers a flax close and a need for strong cord that nettle cord cannot meet (nets) |
| Shares and plots in a field ("on", "plots") | farm.py, settle.py | a field held in shares | yes | "plots" key used about 850 times (A) | already used |

### Food: herding and enclosure

| Mechanic | Source | Seed | ND | Used | How a new world could give a reason |
|---|---|---|---|---|---|
| Herding, milking | farm.py, herds.py | a herd with cows in milk, pasture | yes (Haywards: 6 cows, 3 in milk, 1 bull) | herding 2,185/1,635; milking 1,661/1,233 | already used |
| Breeding (only with a bull present) | farm.py, herds.py | a bull with the cows | yes, the only bull is the Haywards' | 69 calves (ND) | a bull held by the other people |
| Driving a herd, pack ox ("lead") | herds.py, verbs.py | a herd; a road; a harness for a pack ox | yes | drive 475/374; pack ox led about 10 (A) | a far pasture or market that a pack ox reaches |
| Slaughter | farm.py | cattle; the craft | yes | 285/118 (refused when no beast was named) | already used |
| Fences, gates | herds.py | pasture, meadow or field; timber; a tool | yes (crafts known) | fence 512/520; gates 30/4 | a herd that strays into crops |
| Walls | herds.py | stone; the walling craft | yes (21 know walling) | **0/0** (4 lessons) | a stone-rich upland where wood is scarce |
| Hens shut in at night | wild.py ("shut") | hens; foxes | yes (36 hens) | 1,567/1,888 | already used |
| Cats against vermin | wild.py, stores.py | cats in a store | yes (2 at Hayward House) | 77 "a cat has taken up" events | already used |
| Stalls | buildings.py | a byre; the craft | byres yes, stalls no | 3/3 | winter housing that saves hay |

### Food: dairy

| Mechanic | Source | Seed | ND | Used | How a new world could give a reason |
|---|---|---|---|---|---|
| Cheese | process.py, TECHNIQUES | a cellar, milk, **salt**, the craft | cellar yes; salt **not to hand** (Brinewick unworked, Saltmouth a day off) | 8/2; 8 refused, most for no salt | seed salt in the dairy's store, or put the salt spring by the dairy's village |

### Food: fishing and water

| Mechanic | Source | Seed | ND | Used | How a new world could give a reason |
|---|---|---|---|---|---|
| Fishing by hand; with a line; making a rod | wild/methods.py, waters.py | water with fish; withies for a rod | yes | by hand 3,464/3,509; line 6,664/6,055; rods 407/371 | already used |
| Wicker traps (set and tended) | placed.py, gear.py | traps (made from withies), water, the craft | yes (21 traps seeded; 15 know) | set 1,531/1,312; made 46/44 | already used |
| Gill net, set line (set) | placed.py | the gear seeded; the craft | yes (3 nets, 3 lines) | gill net 465/423; set line 65/59 | already used, but only seeded gear |
| Making gill nets, set lines, dip nets | gear.py | cord, stone or withies, hooks; a building; the craft | yes as crafts | making **0/0** (95 lessons) | gear that wears out within the run and has no other source |
| Hand lines, bone hooks, copper hooks | gear.py | cord, bone or copper; an anvil for copper | yes (4 copper hooks) | hand line 21/15; bone hook 2/0; copper hook 2/2 | bone from slaughter and hunting kept in store; hooks in demand |
| Creels, keep boxes | gear.py | withies; the craft | crafts not seeded | **0/0** | a fish trade between villages (creel carries) |
| The weir: traps, its gap, building sections | verbs.py (weir), wild/river.py | a weir across a river with fish runs; its crew | yes (1 wattle section, the Fishers) | weir emptied 123 (ND), gap set 4 (ND); sections built 10/0 | a second river reach unclaimed; rival weirs (shut gap holds fish from upstream) |
| Fish runs (eels in autumn) | wild/runs.py | a river reach with `run_K` | yes (3 reaches) | 328 river-sign events | already used |

### Food: hunting and the wild

| Mechanic | Source | Seed | ND | Used | How a new world could give a reason |
|---|---|---|---|---|---|
| Hunting the wild; stalking | wild.py, wild/methods.py | forest, scrub or heath with game; a weapon helps | yes (Oakholt deer, boar and wolves; home woods) | hunting 1,107/1,024; stalking 464/427 | already used |
| Snares (made and set) | placed.py, gear.py | cord; pasture or heath with runs | yes (12 snares seeded) | set 2,617/1,801; made 238/234 | already used |
| Hunting drive (a party) | parties.py | large game; several hunters with "with" | yes (6 know) | 27/**0**; 25 refused for no party | a big-game wood where a drive pays far better than a lone hunt, and a leader with followers |
| Hunt modifiers: range, with, alone, looking for | modifiers.py, parties.py | as hunting | yes | range 609, looking for about 850, alone 106 (A); range "far" 9 | already used |
| Den work, taking young from a colony, nets for fowl, breaking a dam | wild.py | dens, rookeries or heronries, wildfowl on fen, beaver lodges | dens and rookeries yes; nets and fowling no | den work 30/25; taking young 1/1; fowling nets **0/0**; dams **0/0** | seed beavers flooding a field (break the dam), wildfowl on a fen near home |
| Predators (wolves, bear) and attacks on people | wild/kinds.py | wolves or bears in range | yes (wolves 2, bear 1.8) | a bear struck people (Narrowdale run 1, for one) | already present |
| A horn from antler; tallow lights | TECHNIQUES | antler; tallow (from slaughter) | antler from the wild | horn 8/5; tallow lights 3/1 | long winter nights, so light has a use |
| Carcasses burned or buried | verbs.py (burn, bury) | a carcass | yes | burning 107/4 (no carcass there) | already used |

### Food: foraging

| Mechanic | Source | Seed | ND | Used | How a new world could give a reason |
|---|---|---|---|---|---|
| Gathering wild food in season | wild/plants.py | covers with wild plants | yes, everywhere | 15,147/20,951 | already dominant; scarcer near homes would push other work |
| Leaching acorns | TECHNIQUES | oak wood with acorns (autumn), a hearth | yes | 45/38 | already used in autumn |

### Food: processing and keeping

| Mechanic | Source | Seed | ND | Used | How a new world could give a reason |
|---|---|---|---|---|---|
| Hot smoking at a hearth or fire ring | process.py | a hearth; fish or meat; firewood | yes | fish 1,981/1,437; meat 1,620/792 (692 refused, mostly for no meat or fish) | already used |
| Drying on a hearth's rack | process.py | a hearth; fish or meat | yes | fish 645/441; meat 328/104 | already used |
| Smoking in a smokehouse; tending the smoke | process.py | smoke racks; the craft; firewood | yes (the Forester smokehouse) | fish 252/135; meat 29/18; tending 86/**1** (the fire was already tended) | already used; tending is automatic in effect |
| Hard curing (salted fish or meat smoked) | process.py | smoke racks **and salt** | racks yes, salt no | **0/0** | salt to hand, and a long winter or a far trade |
| Salting fish and meat | process.py | salt; fish or meat; a salting tub helps | salt only at Saltmouth (summer) | fish 18/15; meat 8/3 | a saltmarsh or a worked spring beside the fishers |
| Salt from the saltmarsh | TECHNIQUES ("salt pan") | saltmarsh, summer | yes, a day from homes | 353/453 (ND 11/9; the Scattering 281/364) | already used where near |
| Boiling brine; mending the brine pan | keeping.py | a brine spring **and** a pan in a building at or beside it; firewood | spring yes, **pan no** (it needs 10 copper) | **29/0** (27 refused); mending **0/0** | seed the pan at the spring, or the copper to make one; in M5 worlds put the pan beside brine (bug) |
| Grinding with a hand mill | TECHNIQUES | a hand mill fitting | **no** | 29/27 (mono heads only) | a hand mill in poorer houses, the mill as the better way |
| The mill (ox) and water mill | TECHNIQUES, wear.py | millstones or a water wheel; grain in quantity; oxen (ox mill) | yes (the Mill, Millers) | ox mill 14/7; water mill 29/11 | grain gluts after harvest; flour as a trade good the other people lack |
| Bread at a hearth; oven bread | TECHNIQUES | flour; a hearth or oven; firewood | yes | hearth bread 34/8; oven bread 3/1 | flour on hand; bread that keeps for travel |
| Mill and oven upkeep: dressing millstones, relining the oven, clearing the leat | wear.py | worn fittings (wear by use) | yes | dressing **0/0**, relining **0/0**, leat 6/5 | heavier milling, so wear arrives in the run |
| Stores: bins, granary, cellar, woodshed, vault, smoke loft; vermin | stores.py, buildings.py | the fittings; rats and mice | bins, a cellar and smoke racks yes | granary 17/5, woodshed 15/2; bins 20/0 (already there) | a harvest larger than the bins hold; visible vermin losses |
| Containers: sack, basket, chest, salting tub, barrel | stores.py, gear.py | withies, cord or timber; the crafts | chest and barrel known (Foresters); salting tub (Nicholas) | chest 1/1; others **0/0** | goods that spoil faster without them; carrying |

### Crafts and materials

| Mechanic | Source | Seed | ND | Used | How a new world could give a reason |
|---|---|---|---|---|---|
| Felling, cutting young growth, firewood, withies | forests.py, wild/willow.py | forest, scrub, fen willow; a tool | yes | fell 589/629, cut 884/1,147, firewood 2,962/5,475, withies 1,769/1,893 | already used |
| Twisting cord | TECHNIQUES | almost any cover | yes | 3,943/9,479 (mostly fallbacks) | already over-used as filler |
| Mining copper ore | TECHNIQUES | rock with a seam; a tool; the craft | yes (Highcairn) | 178/191 (ND 96/116) | already used |
| Quarrying stone | TECHNIQUES | rock with a quarry; the craft | yes (John capable) | 10/11 (Marchwater only) | stone building, walls and millstones that people want |
| Charcoal | TECHNIQUES | forest, timber, the craft | yes | 67/81 (18 failed tries in ND 1) | already used for smelting |
| Smelting | TECHNIQUES | an anvil (forge), ore at least 3/4.2/5.4 by level, charcoal or timber | yes, but 3 ore each | 158/77, 65 refused, 24 failed | seed more ore, or a known smelter |
| Copper tools, coin | TECHNIQUES | copper, an anvil | yes | copper tools 79/26; coin **0/0** | a market or a toll where coin buys; copper tools that double felling |
| Crude tools and weapons | TECHNIQUES | timber and stone | yes | tools 27/23; weapons 191/187 | already used |
| Wooden plough, harness, handcart | TECHNIQUES | timber, copper or hide, the crafts | yes (Geoffrey, Thomas) | plough 0; harness 3/1; handcart 1/0 | a second plough team; a cart road with trade at its end |
| Packs, bedrolls, tents | TECHNIQUES | withies and hide | packs known by all; bedroll and tent by 1 | packs 12/11; bedrolls and tents **0/0** | long journeys, cold nights out |
| Tool wear; mending gear | gear.py, wear.py | gear in use; hooks for lines | yes | mending 580/107 (refused for no bone hook) | bone hooks seeded |

### Building

| Mechanic | Source | Seed | ND | Used | How a new world could give a reason |
|---|---|---|---|---|---|
| Small room, beds, camp, fire ring | buildings.py, verbs.py | built ground or scrub; timber; the craft | yes | small room 108/26; beds 30/16; camp 40/36; fire ring 2/1 | births and newcomers needing beds |
| Medium room, hall, upper storeys, stone and timber structure | buildings.py | stone or timber in quantity; a mason; many units | crafts known (John: medium room, rough at hall) | **0/0** for medium rooms and halls; timber 5, stone 0 | a gathering place both peoples want, or rank (a hall as the head's seat) |
| Fittings: hearth, oven, anvil, cellar, millstones, water wheel, vault | buildings.py, FITTINGS | materials (stone, copper), mason or smith crafts | the big ones seeded built; building them **0** | **0** for all; owl hole 24/18; smoke racks 9/4 | a village without one of them and the materials in reach |
| Building finish (fine, rich, grand) | buildings.py | the materials and units | yes | **0** | status between the peoples |
| Monuments: carved post, standing stone, cairn | buildings.py, MONUMENTS | stone or timber; the mason craft | standing stone known in Marchwater only | posts and stones **0**; cairn 1 (at a burial) | a boundary between the peoples; a claim to land marked |
| Repair; building breaks | verbs.py, night.py | buildings that wear and break | yes | 2,716/1,058 (most refused: "sound") | already used, too much |
| Clearing ground for building | verbs.py | field, pasture, meadow or scrub | yes | 28/13 (the Scattering) | a full green |

### Exchange and agreements

| Mechanic | Source | Seed | ND | Used | How a new world could give a reason |
|---|---|---|---|---|---|
| Giving, taking | verbs.py | goods; stores | yes | give 2,186/5,059; take 1,413 (A) | already used |
| Theft (taking without the right) | verbs.py, settle.py | others' stores or set gear in reach | yes | 25 thefts, mostly from traps | already present |
| Offers, accepting, withdrawing | agreements.py | people at one place, goods | yes | 383 offers, 64 agreements; withdraw 46 | already used |
| Future legs: promises, instalments, work, land | agreements.py | the same; a reason to defer | yes | 8 work legs, 1 promise, 0 instalments, 0 land | seasonal goods traded across seasons (grain now for fish at the autumn run) |
| Releasing a debt | agreements.py | an agreement in arrears | yes | 1 | already possible |
| Coin; markets; prices | data.py (coin), perceive.py (customs) | coin seeded; a market custom (a place and day) | **no** (no coin, `customs: []`) | coin **0** | seed coin and a market day at a place between the peoples |
| Hosting and grants of shelter | verbs.py, buildings | houses; visitors | yes | host 206 (A), 500 events; grant 97 (A) | already used |
| Claims to fields, herds and buildings | settle.py | unclaimed land or things | yes (Broadvale and Brinewick unclaimed) | claim 31 (A) | already possible; rival claims between peoples |

### Kin and life

| Mechanic | Source | Seed | ND | Used | How a new world could give a reason |
|---|---|---|---|---|---|
| Partners, parting | life.py | unpartnered adults of both sexes at one place | yes (10 single young adults) | partner 73 (A), 45 partnerships; part 3 | already used |
| Trying for a child; pregnancy; birth | life.py | children on; couples; food | yes | try 1,945 (A); 215 births | already used |
| Caring for children; children's standing orders | life.py | children; a head | yes | care 5,150/4,412; orders 11 (A) | longer runs, more children |
| Death, burial, cairns | life.py, verbs.py | deaths | yes | bury 758/316; cairn method 94 (A) | already used |
| Watching, teaching, learning | knowledge.py, learning.py | crafts known by some; both parties the same day | yes (every niche craft known by 2) | watch 113, teach 182, learn 252 (A); 68 sessions | already used |
| Lore (sowing) | lore.py | farmers | yes | n/a (lines kept) | already present |

### Institutions

| Mechanic | Source | Seed | ND | Used | How a new world could give a reason |
|---|---|---|---|---|---|
| Households: joining, admitting, leaving, founding | life.py, settle.py | households; people who might move | yes | join 12, admit 16 (12 admitted), leave 3, found 1 (A) | a widow or orphan with nowhere to go; a crowded house |
| Offices: head, heir | life.py | heads | yes | name 205 (A), 372 office changes | already used, after deaths |
| The household book: rules and fallbacks | book.py | none | yes | about 2,400 rules set; 4,460 book changes | already heavy |
| Doors (barred or open) | verbs.py | houses with a head | yes | 442 planned, 966 refused (mostly: only the head may bar, or no gear in hand) | already present |
| Meetings (call and come) | evening.py | evening on | yes | meet 12, come 92 (A); 23 meetings | a decision both peoples must make together |

### Conflict

| Mechanic | Source | Seed | ND | Used | How a new world could give a reason |
|---|---|---|---|---|---|
| Attack (rob or hurt), fights, raids | settle.py, fuse.py | people within reach; weapons | weapons yes | **0** | real scarcity of a good the other people hoard; see scenario_design §1 |
| Guarding a building, place or herd | settle.py | as above | yes | 86 planned (A) | already present |

### Movement and transport

| Mechanic | Source | Seed | ND | Used | How a new world could give a reason |
|---|---|---|---|---|---|
| Travel; trouble, meetings, gathering on the way, searching | roads.py | roads between nodes | yes (10 roads) | 825 planned; 214 departures (ND); 209 refused | already used |
| Carrying capacity: foot, pack, handcart on a track, pack ox | world.py, herds.py | packs, a handcart, a track, an ox with a harness | track yes (3); 3 packs; handcarts no | most of 209 travel refusals are for weight; 0 handcarts | goods that must be carried in bulk (grain to the mill, salt from the spring) |
| Sleeping out: fire, camp, bedroll, tent | night.py, PHYSICS camping | fuel in hand, gear | gear not seeded in ND | fire 202 planned, 837 refused; camps 36 | journeys of several days |

### Information and record

| Mechanic | Source | Seed | ND | Used | How a new world could give a reason |
|---|---|---|---|---|---|
| Talk at the hearth, private words | evening.py, converse.py | evening on | yes | about 35,500 things said aloud, 42,800 private words | already dominant |
| Notes (note, pin, look up) | memory.py | none | yes | about 2,500 notes | already used |
| Tags and naming beasts | tags.py | tags on | yes | 5 names given | already present |
| Writing and erasing lines on buildings | verbs.py | `writing`; buildings; a reason to leave a record | the package is not on (writing is off by default) | **0** | a boundary stone or a hall where a rule or a claim is posted for those who cannot meet |

---

## Never or almost never used (all 39 runs)

| Group | Mechanics (done count) |
|---|---|
| Never done | ditching, terracing, dressing and spinning, dressing millstones, relining the oven, mending the brine pan, boiling salt, hard curing fish or meat, the wooden plough, coin, bedrolls, tents, creels, baskets, keep boxes, hurdles, sacks, salting tubs, barrels, dip nets, making gill nets, making set lines, bone hooks, fowling nets, breaking a dam, hunting drives; building a medium room, hall, hearth, oven, anvil, cellar, millstones, water wheel, vault, carved post, standing stone, brine pan, weir section or bins; walls; the attack, write and erase verbs; the building-finish and hiding modifiers |
| Done 1 to 10 times | pulling flax (0, 1 planned), digging a strip (0, 2 planned), retting flax (0, 1 planned), choosing seed (2), tallow lights (1), a horn (5), burning the stubble (4), gates (4), clearing the leat (5), hand mill (1), oven bread (1), harness (1), handcart (0, 1 planned), copper hook (2), chest (1), taking young (1), stalls (3), fire ring (1), cairn (1), woodshed (2), cheese (2), salting meat (3), tending the smoke (1); release (1), found (1), leave household (3), revoke (4), part (3), ranging far (9), stopping at a place on the road (2), dibbling (4) |

## Mechanics a world must seed deliberately for them to appear

1. **Salt where it is used:** a brine spring with a pan beside it, or a saltmarsh within a day, of the dairy and the fishers. With
   it come cheese, salted fish and meat, and hard curing.
2. **Enough ore for a smelt at the smiths' level** (5 or more ore, or a smith at known), so copper flows into tools, hooks, a brine
   pan and coin.
3. **A reason for coin:** coin in some stores, and a market custom (a place and a day) between the peoples.
4. **Ground for flax** held by the net-makers, so that linen, gill nets and set lines can be made and not only seeded.
5. **Gear that wears out inside the run, and the hooks to mend it.** Bone kept from slaughter, or bone hooks seeded.
6. **Big game in a wood that pays a party better than a lone hunter**, with a leader who knows the drive. Wildfowl and beavers near
   a home for fowling nets and breaking dams.
7. **A building need above shelter:** a meeting hall, stone for walls and millstones, a site for a weir or mill that does not yet
   exist, a granary for a harvest larger than the bins hold.
8. **Bulk carrying:** grain far from the mill, or salt far from the dairy, on a cart track, with handcart and harness crafts known,
   so that packs, handcarts and pack oxen matter.
9. **Writing switched on**, with something to post: a boundary, a rule or a claim.
10. **Wear that arrives in the run:** heavier milling and baking, so the millstones and oven need upkeep.
11. **Long journeys:** distant nodes worth reaching, so that bedrolls, tents and fires on the road come into use.
12. **Real contested scarcity between the peoples** (scenario_design §1), so that guarding, theft and attack become live. Nothing in
    the current worlds made attack worth its cost.

## Method notes and caveats

- **How plans were read.** Plan acts were read to a verb and a technique by a simplified copy of `shapes.normalize`. 12 of 97,779
  could not be read.
- **Lessons are counted apart.** Teach, learn and watch acts that name a craft are kept in the json as `lessons`, not as planned
  use of the craft.
- **Refusals by craft are undercounted.** Many refusal lines name only the verb ("Refused: gather: ..."), not the craft.
- **"Done" includes automatic work.** It counts fallbacks and children's work. For acts the action record does not keep, use is
  read from the plans, results and journal: try, partner, host, teach, travel, offers, rules and meetings.
- **The Scattering's seeding** is read from `m5_haiku55`, not the 8-day bot run. Narrowdale's is read from run 1; all seven runs
  are built on one maker.
- **Narrowdale runs 9 and 10 were live** when counted, and are read to their last checkpoint.
