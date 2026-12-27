# Where the spec and the engine disagree, found while writing the draft wiki

27 Dec 2026, engine at `5542d5a49`, read as the published runs set it (wild, water and farming on, 8-day seasons, lifespan 64). Five
agents wrote ten reader pages from the code and listed each place where the spec says something the code does not do. Nothing here is
decided: the owner of each area says whether the spec or the code is right. Not every line was checked a second time.

## Faults in the engine

- **Private answers that never arrive (checked in a published run).** An answer sent in the morning's round of talk is stored as heard, but
  its asker is not asked again that morning, and `prompt.py:401` leaves private words out of the next morning's message ("which you
  answered at the time") unless a new three-day stretch opens. In `m5_opus56`, 767 of 1,306 private answers (59%) were not in the asker's
  next morning message, and all 767 were on mornings with that line; all 496 were shown on the others. The evening's second round has the
  same path (`evening.py:136`).
- **A thief can be named (read, not reproduced).** `_take` logs a theft from a house as an ordinary draw, so `_short_note` can tell a
  householder short of that good the same day who took it (`verbs.py:754`).
- **Childhood memories reach few (read, not reproduced).** `life.py:190` saves them to `lasting`, which `prompt.py:673` leaves out for
  models that rewrite their own memory (all but Haiku).
- **Told odds differ from the odds used (read, not reproduced).** People are told making works about 1 in 2 and 3 in 4; the code uses 55%
  and 80% for most crafts, 35% and 65% for the hardest.
- **Rye cannot be milled or baked;** mills take only `grain`. The spec does not say this.
- **Children cannot be sent to gather food in wild worlds;** **wounds never heal;** **a household left with no adult never gets a head.**

## The spec says, the code does not

### Animals

- livestock.md: horses are a kind of livestock (riders, saddles). No horse, saddle or riding exists in the code.
- livestock.md: cattle roles change by training or growing up. Nothing turns a calf into a cow, ox or bull.
- livestock.md: wild herds live on grassland and can be caught and tamed. No wild herds or taming exist.
- livestock.md: a wood fence loses a level each season unmended. Code: a level a year.
- livestock.md: an ox with a harness pulls a cart. Code: an ox carries a pack (100) on a journey; the only cart is a handcart.
- livestock.md: cows in milk drift home at dusk. Code: 0.8 chance, less when well fed where they stand, none when hungry.
- livestock.md: people of the parcel shut an open gate they notice. Not automatic: 'shut the gate' is an act.
- wildlife.md: hounds and hawks are bred, trained and used. Neither can be got or trained; a 'dog' fitting is read by the wild layer but no such fitting is defined, so a dog cannot be built or acquired and the published worlds seed none.
- wildlife.md: seeded rights in wild kinds and poaching. No code for rights in wild kinds was found.
- wildlife.md plans swan, falcon, pine marten and wild bees in its waves (rabbits, hives, dovecotes later). None is a hunted kind in the code (beavers, herons and rooks exist only as sites).
- wildlife.md says the mechanism wild kinds live on is not yet decided and the rules wait for it. It is built and on in the published worlds.
- things_in_places.md: scavengers are later. They are built (fox, wolf, bear, boar at carcasses).
- things_in_places.md: starved carcass gives 0.25, otherwise 0.5. Code also has killed 0.3 and sick 0.6 (rows/things.py).

### Building

- buildings.md room table: small wattle room 8 timber, stone 30 stone, etc. Code uses far larger real-weight amounts (36 timber and 35 withies; 1,600 stone).
- buildings.md fitting costs: bed 1 timber and 2 straw, hearth 4 stone, oven 6 stone and 4 units, cellar 4 stone, granary floor 6 timber, water wheel 60 timber and 20 stone, vault 40 stone. Code: 1 and 1; 20; 60 stone and 12 units; 9 timber; 20 timber; 300 timber and 140 stone; 3,000 stone.
- buildings.md: oven has no structure limit. Code allows it only in a stone building.
- buildings.md storage: bins 60 food, granary 300 grain, cellar 40 food a space, woodshed 40 timber. Code: 300 kg; 400 kg a space (1,200); 30 kg a space; 9,600 kg.
- buildings.md: a camp takes 3 timber and lasts 10 nights. In these worlds a camp takes 1 timber and has no fixed life: it wears by chance and a gale can flatten it. The line told to the builder still says about 10 nights.
- buildings.md and D2-168: repair takes 1 timber and 1 unit for every 4 spaces, at least 2. In these worlds it is per 8 spaces, at least 1, and wattle needs no materials (the old rule applies only to a building with no recorded level).
- buildings.md: rooms can be booked on terms. No booking exists; access is by grant or hosting for a whole building.
- buildings.md: a building breaks by a flat chance a night. In these worlds the six-level wear by weather replaces it.

### Day

- core/round.md: up to several waves of answers in the talk step; the code has one wave, then the evening
- core/round.md and information/speech.md present the evening as an option (evening: true); the code always runs it
- environment/calendar.md: a day's stocks move 365/year-days real days via a second clock; not checked, left out

### Death

- Combat: a weapon may break in a fight by chance; none exists, only wear.
- Combat: wounds lower a fighter's strength; only hunger and the weapon do (settle._strength).
- Births table has only housed and out; code has a camp row (the spec notes it lower down).
- Inheritance and succession rules seeded per family line and changeable by the household: no act changes them, and these worlds seed none.

### Families

- Default lifespan 32 (infant 2, child 4, youth 6, adult 20): the published worlds set 64.
- Children may be set to forage, and to keep watch: in worlds with the wild pack 'forage' is switched off and the order is refused, though the act still lists it (engine/rows/life.py children_work); the watch is not built.
- Institutions as members of other institutions, and parent institutions: the code has only households.
- Prompts never state ages in days: worlds with ages: true (these) tell each person their age in days.
- If several carers pass on a sentence only the one giving most food has theirs kept: all are kept while there is room.

### Farming

- production.md lists garden and hay as crops; code has only grain, winter grain (rye), legumes and flax. Hay is cut from pasture and meadow.
- production.md: a tender crop still growing when winter comes dies; code: it loses 30% of what stands each winter night.
- production.md: crops ripen a fixed number of days after sowing; code: growth depends on season.
- production.md: skill does not fade; code fades it (labour.fade). Its skill range x1.0 to x1.5 is x0.8 to x1.3 in these worlds (learning: record).
- production.md: wet ground x0.75 and hill x0.6 until ditched or terraced; the code supports it, but no such ground was found in the two published-style worlds checked, so the page omits it.
- production.md: scythe, reaping hook, felling axe, miner's pick, mason's chisels; no such tools in the code.
- production.md: grain ladder reads as covering all grain; code mills accept only grain (barley, oats, wheat), not rye.

### Food

- goods.md gives fresh meat 1.5 (raw 0.8) and wild food as one good; code has meat 0.6 (raw 0.32) and separate wild plants in these worlds.
- production.md/goods.md: grain loses 0.5% a day in a house, 0.25% bins, 0.1% cellar; code: base 0.13% in bins, doubled on a ground floor or in a cellar (cellar damp), and no store slows food below its base rate.
- production.md: bread keeps, about 2 to 5% a day; code about 26% a night in bins, 46% on the floor (KEEP_DAYS overrides the item row).
- goods.md fuel table: a hearth needs 1 heat normally and 4 on a cold night, timber 2, charcoal 6; code 0.5 and 1.5, timber 1.25, charcoal 2.
- goods.md says blades, traps, carts and salt-making are not built or have no source; code has traps, handcarts, and salt from saltmarsh pans or boiled brine.
- goods.md: dried or salted meat about 1% a day; code 0.69% (dried) and 0.85% (salted) at best, 2.1% and 1.3% loose on the floor.
- H-6: foraging gives 1 to 3 food for 1 to 2 actions; in these worlds old foraging and hunting are replaced by wild plant gathering and hunting by kind.

### Memory

- information/memory.md: long-term lines are at most 25 words, places open evenly over adult life, up to about 14. That is only the engine default; the published worlds use 80 words, one place every 3 days, up to 30.
- information/memory.md calls the section 'Kept for good'; people are shown 'Your long-term memories'.
- information/memory.md: the opening starts with what the person has always remembered (seeded history). The published founders' seeded lore is held as long-term lines instead.
- Code inconsistency, not spec: the person is told a rough idea works 'about half the time' and capable 'about 3 times in 4' with a third more materials (knowledge.py craft_parts, iface.py craft_line, from data.TRY), while making things uses the class odds (55%/80% for practised, 35%/65% for skilled; learning.py CLASSES). Building still uses data.TRY.
- Code, not spec: a youth's childhood memories are written to 'lasting' at coming of age (life.py), which the prompt shows only to append-mode (Haiku) people (prompt.py _memory_sections). People on other models never see them.
- learning.py's class table gives odds for trying at 'aware' level, but an aware person's try at making is refused (verbs.py _level); the odds are unreachable there.

### Senses

- information/perception.md (Thefts): the thief is named only to witnesses. Code leak: a theft from a house store is also logged in the day's draws (verbs.py _take calls _drawn before the theft branch), and _short_note tells a householder who later that day finds the good short that '<name> took N <good> from the store today'. Read in the code, not reproduced in a run.
- information/noticing.md: what one worked on is read with attention x3 (text) or x5 (table). The code uses x6 (rows/senses.py 'working').
- information/noticing.md: presence 1.0 for hunting, 0.7 for foraging. Those values are keyed to the old game and plants resources; with the wild pack on (as published) hunting and foraging draw 'wild' and 'wild plants', which fall to the general 0.5.
- information/noticing.md, perception.md: the eye for the land is raised by practice at hunting and foraging. The code counts only the techniques 'hunt' and 'forage' (rows/senses.py eye_practice), both switched off by the wild pack, so in the published worlds only finding things raises it.
- information/perception.md: no line ever says someone is gone. The morning message says 'Gone from here since: ...' and lists arrivals, with no noticing roll (view.py _changes); it also announces new buildings.
- information/noticing.md: every line about the outside world goes through the one noticing rule. People present, layout, holders, building works under way, a weir's condition, new buildings and one's own house and store do not (view.py, prompt.py _place_lines and building_line).
- information/signs.md: the sky by the day's values (killing frost, heat, wind, a storm coming) needs the weather scheduler, which the published worlds do not switch on (no 'climate' setting).
- information/signs.md: signs have a lag and a reliability. No sign row in signs.py carries either.
- Code, not spec: a death in the village marks the dead person as dead in the relatives there without a noticing roll (perceive.py _update_known), and the same step refreshes what they know of the whole village, herds included.

### Talk

- information/letters_and_documents.md: letters and documents on parchment, carried, stored, stolen; no act writes one and no parchment good exists in the engine
- information/speech.md: 2 waves of answers in a talk step; the code has 1
- economy/agreements.md: notice, remedies, bonds, breach and grace, ledgers, carriers as a payment path, presets, an arbiter or court; none in agreements.py (only arrears and release)
- economy/agreements.md: settlement at the end of the work step; the code settles after the evening
- economy/money_and_markets.md: a market place and day as seeded custom, and stall charges; no such mechanism in the engine (a market appears only as words in livelihood lines)
