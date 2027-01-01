---
id: docs/cybertron2/spec/agents/aims.md
kind: spec
updated: "2027-01-01"
---
# Aims

*spec · `docs/cybertron2/spec/agents/aims.md` · area [[agents - aims|agents/aims]]*


## Decided

- [[D4-29 No aims for now|D4-29]]: agents are given no aims for now; cybertron 1's goals are to be ported later, edited.
- [[D5-1 Monoculture benchmark runs seed the graded goal line, in the same…|D5-1]], as [[D5-7 The monoculture worlds' graded goal line scores the whole world's…|D5-7]] leaves it: monoculture benchmark runs seed a graded goal line, kept whole for good by every founder; World 0b's arms carry the runs world's household wording (runs/water_runs_models_r1), the later monoculture worlds [[D5-7 The monoculture worlds' graded goal line scores the whole world's…|D5-7]]'s
- [[D5-3 A pinned, tagged kept line|D5-3]]: A pinned, tagged kept line (fixed: true, with a tag naming what it is, e.g. tag: goal) is put in on purpose and is exempt from the seeded-line checks on length (P6) and on naming a price, a score or a grade (P20); every other seeded line keeps both checks
- [[D5-4 The gate's all-Haiku check|D5-4]]: The gate's all-Haiku check (P17) is a warning flag, not a refusal: a world whose every acting person is on a Haiku model gates with a warning and runs; it matches any Haiku model, not only the weakest cast tier
- [[D5-5 Fallowmere (M1) starts with one weir section|D5-5]]: Fallowmere (M1) starts with one weir section: wattle, sound (level 5), on the village's river, held by the Colle household (builders and woodsmen), who know the weir roughly
- [[D5-6 The monoculture worlds start with gear for the hunters and fishers|D5-6]]: The monoculture worlds start with gear for the hunters and fishers: the Scattering's hunters (Holt) 4 snares each grown person; its fishers (Strand) a gill net each, the gill-net craft at capable, and a wattle smokehouse with smoke racks; Fallowmere's weir keeper (Colle) a gill net, known roughly
- [[D5-7 The monoculture worlds' graded goal line scores the whole world's…|D5-7]]: The monoculture worlds' graded goal line scores the whole world's people: 'YOUR GOAL, on which you will be graded: grow the people of this world, everyone in it whatever their household, to be as many as you can, and see them survive and spread over as many generations as you can. Your score is the number of people living anywhere in the world at the end of day 200, in every household and place together, not your household alone: the more, the better.' (World 0b's arms, already run, keep [[D5-1 Monoculture benchmark runs seed the graded goal line, in the same…|D5-1]]'s household wording) **(replaced by [[D5-7 The monoculture worlds' graded goal line scores the whole world's…|D5-7]]: rewrite this line)**
- [[D5-8 The monoculture worlds give an autumn fish run to every stretch of…|D5-8]]: The monoculture worlds give an autumn fish run to every stretch of river, however the generator cuts it into parcels; and Fallowmere seeds five people with crafts nobody there knew: Roger (Colle) trap in water and wicker trap at capable, gill nets rough; Geoffrey (Colle) millstones and water wheel at capable; Walter (Ashby) wooden plough and harness at capable, select seed rough; Simon (Reeve) quarry and stalk at capable; Alice (Reeve) oven, basket and sack at capable (the people and crafts chosen by bench at Zach's word)
- [[D5-9 Fallowmere's world has salt and copper within reach|D5-9]]: Fallowmere's world has salt and copper within reach: a brine spring at Greenhythe (2 days) and a copper seam at Stonebarrow (3 days, beside the quarry); and two people know how to work them roughly: Maud (Reeve) salt boiling and the brine pan, Simon (Reeve) mining and smelting (places and people chosen by bench)
- [[D5-10 Fallowmere's builders and woodsmen|D5-10]]: Fallowmere's builders and woodsmen (Colle) start at The Ford, a day downriver, as the river household (builders, woodsmen and fishers, with the weir), not a third household in the village; homes a day apart know each other; the population stays 12; and Simon (Reeve) knows the anvil and copper tools roughly, beside mining and smelting
- [[D5-22 A child born in a run is given its mother's goal line at birth, kept…|D5-22]]: A child born in a run is given its mother's goal line at birth, kept for good and first among its lines: its people, line or world are its mother's
- [[D5-23 In a world that sets child_model|D5-23]]: In a world that sets `child_model: mother` (the bicultural worlds), a child is played on coming of age by its mother's model, whatever household raised it; elsewhere by its household's
- [[D5-26 A world may set seat_models {head, rest}|D5-26]]: A world may set `seat_models` {head, rest}: each dawn, after the day's succession, a household's head is played by the head model and every other grown member by the rest model; the seat passes with the headship
- [[D5-32 Every world seeds each person's inherited knowledge with every…|D5-32]]: Every world seeds each person's inherited knowledge with every household in the world, where it lives and which people each
  is of (one pinned line a people, the person's own first), every household's home known as a place, and kin lines naming each
  household's people; a world sets which household is of which people as `peoples` {people: [households]}, and may narrow it to
  heads and partners (`households_known: {people: heads}`) or turn it off (`households_known: false`); a child born in a run
  inherits its mother's lines (replaces [[D5-17 In the bicultural worlds a person is not told which households belong…|D5-17]]'s limit to one's own village).

## Mechanics

No aim, goal or "what you want" line appears in any prompt. A world file may still carry aims as data (the generator writes them),
unshown.

*Current as of 14 Dec 2026: [[D5-32 Every world seeds each person's inherited knowledge with every…|D5-32]].*
