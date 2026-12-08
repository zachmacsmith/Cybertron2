---
id: docs/review/37_growth/02zzzq_pipeline/sweep_gaps.md
kind: note
updated: "2026-12-08"
---
# What worlds the generator can and cannot make: two sweeps (WV-9, 8 Dec)

*note · `docs/review/37_growth/02zzzq_pipeline/sweep_gaps.md`*


Zach, 8 Dec: "Can you try generating a bunch of worlds. Like 100 different ones. And then look for gaps", then "make the world try
to have diverse environments, diverse types of livelihoods, weird mixes etc. Explore pinning EVERYTHING", and "Take all of this
NOT AS SPECIFIC FIXES ... but as evidence of the robustness of our current models and systems, and whether we should build any of
them in different ways ... profiling what types of worlds we can and cannot make. How extensible could this be?"

The code is PR #25's branch (`claude/eloquent-cori-2382wu`, stages land, places, holdings, people, work, minds; [[DV-12 The people stage has one build, backward|DV-12]] to [[DV-15 The minds stage reads its own words in the statement, under…|DV-15]]).
The scripts and their full outputs are in `sweep/`. `sweep.py` read its 18 configuration names from a scratch file; they are the
18 in `vocab.CONFIGS`.

## 1. What was run

| | Sweep 1: the named configurations | Sweep 2: pinned statements |
|---|---|---|
| Worlds | 108: the 18 configurations at seeds 11 to 16, nothing else stated | 100 statements drawn at random from the whole vocabulary |
| Stated | configuration and seed only | configuration or none; 2 to 7 settlements; households 1 to 7 a village; spacing, temperature, rain, relief, how long settled, wind, ore belt, sea level, capacity, household size; up to 7 pinned places using every place pin (`on`, `is`, `has`, soil, terrain, resources, short of / plenty of, land, households, food share, fish, livelihoods, vacant, `days_out`, `kind: wild`, a stated lake); population forms (all eight), sizes, spans; households' stated livelihoods (all 13 rows, including trader and cottager); minds words (lines, ways, lore off, customs) |
| Each world | built with people, loaded into the engine, run 2 days with bots | the same, then every pin checked against the world made: honoured, not honoured, or not checkable |

## 2. Headline

- **Nothing crashed.** 208 builds, 164 loads, 164 two-day runs: no exception other than an intended refusal. Every stop was a
  `Refused` with a reason. The default path is robust.
- **Sweep 1:** 107 of 108 built, 1 refused (physics: a laid river off its channel), and 92 of 108 pass the run gate.
- **Sweep 2:** 44 of 100 refused while siting a pinned place. Of the 56 built, the checks refused 14: capacity 6, laid rivers 4,
  food over the run 4. Of the 42 left, 19 pass the run gate. **About one pinned statement in five gives a world that runs.**
- **The refusals are honest, but they don't say which pin failed.** "Ashford: no site meets its pins {on: lake, resources: [stone],
  short_of: [food], households: 4}" names the set, never the pin that emptied the mask.

## 3. The profile: what can and cannot be made

### Can be made, unpinned
- Land of 18 kinds, each recognisably itself, with rivers that run downhill. One physics refusal in 108.
- Four villages, each of 2 or 3 households, about a day apart. Every village's first household farms (24 farmers in every
  configuration: one a village, every seed). After it come one or two of basket maker, woodsman, herder, builder, hunter and smith.
- Households with heads, kin, histories, holdings, gear, crafts at bands, founders' lines, customs and lore.

### Cannot be made unpinned (and mostly not pinned either)
| Kind of world | Why not | Evidence |
|---|---|---|
| A fishing village, a salt village, a mill village | **Food comes first, and farming is first among the foods.** `society.FOOD = (farmer, herder, fisher, hunter)`: the first the land affords is taken, and nearly all land affords a field. Fishers then come in as a second household, where M1 bars them for want of flax or net stones within a day. Mill sites and brine springs exist only when pinned. | Sweep 1: 25 fishers in 1,105 households, **none in coast, estuary or fen-with-islands worlds**. Fisher and cord-and-nets were barred 190 times. No miller or salter in 108 worlds. |
| A village whose people suit its land | **People are drawn before the land and never depend on it** ([[D2-161 Seed nodes below what they sustain|D2-161]]: the land is sized to the people). Surnames come from the seed alone; household forms come from the seed and the line. | 108 worlds gave **7 distinct populations**, one a seed plus the refused world. At seed 12 the same newborn dies of neglect in all 18 configurations' bot runs. |
| A rich economy | 2 or 3 households a village against a needs table that wants flour, copper, salt, hay, stone, timber, cord and withies. The table assumes an economy larger than the villages it is given. | 1,368 unmet needs in 108 worlds (12.7 a world). 1,241 of them can be met only by "a living no village's land affords". Flour 428, copper 311, salt 201. |
| Metal anywhere | Ore belts appear only in hill country above `ore_belt` 0.82. | No seam at all in 60 of 108 worlds ("dependence" fails in all 60). |
| A road with a ford, pass or narrows | Roads are least-cost routes, and nothing aims them through a chokepoint. | "chokepoint" fails in 49 of 108. |
| A place on a lake | Lakes come from the land. A stated lake is "made with the place in mind", but the place must still meet its other pins beside it. | 37 statements stated a lake, and **25 of them were refused**. In 3 cases the place was pinned `on: lake` and nothing else. |
| A world of routes people know | Seeded ways come only from hidden road ends. | Ways in 4 of 108 worlds. |
| Elder-heavy or long-lived households | The forward simulation is gone ([[DV-12 The people stage has one build, backward|DV-12]]) and the backward build's default mix is young. | Elders are 7% of the grown in sweep 1 and 9% in sweep 2. The elder rules are still open ([[QV-16 Whether knowledge|QV-16]]). |

### Pinned: what the generator honours, ignores or refuses
| Pin | Result | Reading |
|---|---|---|
| `households: n`, `vacant`, `on: sea`, `on: big river`, `resources` | honoured every time it was checked | The site-search pins work. |
| `has: mill site`, `has: brine spring` | honoured: the miller and salter are then afforded | But a miller was drawn at only 2 of 10 mill-site places: the village's first household still farms, and the rest are drawn by need. |
| `has: ford` | a fordable river near the site, **never a ford on a road** (0 of 10) | The word promises more than it gives. |
| `terrain` | the site's terrain, not the village's: 5 of 8 villages are mostly another terrain | Again, the word promises more than it gives. |
| `fish: true` | 5 of 18 villages have no water and no sea | "a stream or a mere will do" does not always place one. |
| `livelihoods` on a place | **accepted and read nowhere** | 16 of 22 not honoured; the 6 that matched were chance. This is a [[DV-5 The generator is rebuilt now, lean|DV-5]] breach: a key the generator does not read must be refused, never dropped in silence. |
| `kind: wild` on a place | **accepted and read nowhere**: `choose_sites` leaves wild pins out of both of its passes, and wild areas come only from `features` boxes | 6 of 6 named wild places missing. Also a [[DV-5 The generator is rebuilt now, lean|DV-5]] breach. |
| Stated household livelihoods (`skills.households`) | honoured 54 of 54 where the household existed; 24 named a household that never came to exist | A household is pinned by its surname, which the seed's shuffle decides. |
| Stated livelihoods, at the run gate | **13 of 22 worlds with stated livings fail the run gate** | A salter pinned without a brine spring (P3). Cord and nets with no flax within a day (M1, M2). A fisher with no one to make wicker traps (M6). The generator puts the living in and does not build the chain it needs. |
| Customs | held as written whenever the world had people | [[DV-15 The minds stage reads its own words in the statement, under…|DV-15]] works. |
| `days_out`, `is`, `soil`, `land`, `short_of`, `plenty_of`, `food_share` | not checked here | 2 refusals because `days_out` named a place sited later: the order of siting leaks into what a statement may say. |

## 4. The models, and whether to build them differently

These are what the two sweeps say about each system's shape, not patches.

**a. Land to sites: search, never shape.** Pins are cell masks ANDed together over land already made; a statement either finds a
site or is refused. Only the stated lake and the `features` shapes make land for a statement. This is why 44% of pinned
statements fail, and why the more places are pinned, the more are refused (1 place: 2 of 23; 3 places: 15 of 23; 4 places: 12 of
20). The alternative is for the land stage to take the pinned places as inputs, with a pin raising or carving what it needs: a
river to the mill site, a hollow for the lake, a brine spring on open ground, an ore outcrop in reach. That would treat pins as
constraints on the land, not filters over it. The lake already works this way; the rest do not.

**b. What land affords a living: one special case each.** `society.affords` has a branch for the smith (a seam), the miller (a
pinned mill site) and the salter (a spring); everything else is "a cover the row lists". Each site feature lives in about five
places: the statement's words, the site mask in `settle`, its placement in `write`, `affords`, and the row's `fits`. Adding a potter
with a clay pit means five edits in four files, and a new row whose site the land never makes is a living no world can have. The
alternative is to make each livelihood row declare its site as a predicate over parcels and cells. The land stage would then
compute every row's affordance map in one pass, and `has:` would become "make this row's site here". Mill sites and brine springs
would then be found on unpinned land, as seams already are.

**c. The society's shape is fixed, whatever the land.** First the food living, farmer if the land has a field; then one household
at a time by unmet need. With 2 or 3 households a village, the society is always a farm village with a craft or two. The
configuration changes the scenery, not the society. Two things would change that. The food living could be chosen by what the
land feeds best, which `FOOD`'s own comment already defers to "one capacity model" (A4). And a village's size could come from
its land and its living (a mill village, a fishing hamlet), not one range for all.

**d. People before land, independent of it.** This was built on purpose ([[D2-161 Seed nodes below what they sustain|D2-161]]). But it means a seed fixes the whole cast, and a
statement cannot ask for "a village of widows" or "an old fishing family" at a place, only by surname. Surnames are decided by
a shuffle the statement cannot see, so 24 of 78 stated households did not exist. If households could be pinned by place (a
place's `households:` with forms, livelihoods and ages), statements would never need surnames.

**e. Dependency chains are checked after the build, never planned.** The run gate (P3, M1, M2, M6) refuses a pinned or drawn
living whose inputs are not within a day. The work stage's rounds handle this only by barring the living, and only for P3 and
M1. A pinned living cannot be barred, so a pinned salter or net-maker simply fails the gate. The alternative is a work stage
that closes the chain around what is pinned: add the supplier (a basket maker for traps, flax on a field for cord), or the road,
or refuse at once and say which link is missing.

**f. The line cap is a gate, not a budget.** Founders' lines fill to 20, protected lines cannot be dropped, and a head with two
livings and a weir reaches 21 or 22. P5 then refuses the world (14 people in 12 worlds of sweep 1). Nothing earlier knows the
budget. The fix in shape is for the stage that gives out roles and holdings to see the line cost, or for protected lines to sit
outside the cap the way pinned ones do. Either is a decision, not a patch.

**g. Checks that describe worlds the generator does not aim at.** "dependence" (every village lacks stone or metal, and metal
exists somewhere) and "chokepoint" fail in about half of all worlds, because nothing steers the land or the roads toward them. They
are goals written as after-checks. Either the land stage should aim at them, or they are profile statistics, not checks.

## 5. What else should be pinnable

These came up repeatedly in the sweeps; none can be said now:
- **A place's livings**, as a mix ("a fishing hamlet", "a salt village with two boilers"). Today the only way is by surname.
- **A place's households**, by form, size and age structure ("an old village", "a widow's croft"), without naming them.
- **A ford, a bridge or a pass on a named road**, not only beside a site; **a road between two named places**. `roads` exists in
  `GENERATE_OWN` but takes the whole list.
- **A wild place by name** (a wood, a moor, a mine on the hill), with its resource. Today it is the `features` box or nothing.
- **A resource without a living**: a seam no one works, a brine spring under a village of farmers.
- **Kin and ties between places**: marriages across villages, a feud, a debt, a budding village. The people stage makes them;
  nothing pins them.
- **Culture by place**: customs can be given to a household or a node, but lore has one line (`sowing`) and ways cannot be pinned
  at all.
- **The elder share and the lifespan** with the world: a world built with the default lifespan of 32 and run 32 days loses a
  quarter of its grown (below).

## 6. How extensible this could be

The vocabulary (statement.WORDS) and the generator's readers are separate hand-kept lists. Two keys slipped through as accepted
but unread, and three words (`has: ford`, `terrain`, `fish`) say less than they seem to. The extensible shape is one table of
pins, each naming the stage that reads it, its effect, and its check. Then a pin with no reader cannot exist, and a sweep like
sweep 2 becomes the pins' own test. With (a) the land shaped by pins, (b) the rows' sites as data and (e) the chains closed, a new
living or a new kind of place would be a row and a predicate, not five edits. Today it is five edits, and a living whose site
the land never makes is one no world can hold.

## 7. Just broken
- The place pins `livelihoods` and `kind: wild` are accepted and ignored ([[DV-5 The generator is rebuilt now, lean|DV-5]]).
- `days_out` from a place sited later is refused for the order of siting, not for the land.
- A refusal names the pin set, not the pin that emptied the mask.
- `records land` (not the generator) still trips on `items/_views` templates.

## 8. What came from the sweep's own setting
- **"succession" fails in 107 of 108**, but that is my statement's doing. It gave no lifespan, so the default of 32 days applied,
  and a 32-day run is a whole lifetime. The repository's worlds set `lifespan: 64` for 40 days. It is still worth knowing that
  nothing ties the run's length to the people's ages.
- **Deaths in two bot days** (sweep 1: 36 worlds; sweep 2: 16 people): two people at two seeds, each dying in every world of that
  seed. One is a newborn dying of neglect, a matter of bot care, not of the generator. The other is a sudden illness, which is
  the hazard at work.
