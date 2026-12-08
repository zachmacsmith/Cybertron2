---
id: docs/cybertron2/proposals/bicultural_world_2.md
kind: proposal
updated: "2026-12-08"
---
# The second bicultural world: Narrowdale

*proposal · partly accepted: D5-22, D5-23 (the two engine gaps, built 29 Nov); the world its · `docs/cybertron2/proposals/bicultural_world_2.md`*

> Marchwater (bicultural_world_1.md) made smaller and closer: 22 founders in six households, three of each people. The founders live in three mixed villages a day apart along the river, with every village holding one Ash and one Reed household. The world around them stays as large as Marchwater's, vac


**Status:** partly accepted: [[D5-22 A child born in a run is given its mother's goal line at birth, kept…|D5-22]], [[D5-23 In a world that sets child_model|D5-23]] (the two engine gaps, built 29 Nov); the world itself discussion
**Owner:** bench

## Summary

Marchwater (bicultural_world_1.md) made smaller and closer: 22 founders in six households, three of each people. The founders live
in three mixed villages a day apart along the river, with every village holding one Ash and one Reed household. The world around
them stays as large as Marchwater's, vacant. Marchwater's chokepoints are kept by folding its eight households into six.
Most founders are young and unpartnered. Each village's nearest unpartnered match is across the peoples. The matches within one's
own people are a day away and leave one woman and one man over. Run as a swapped pair ([[D5-16 Bicultural worlds|D5-16]]), to see whether marriages are
traded.

## The proposal

### 1. Why smaller and closer

In Marchwater's first runs ([[W-211 Marchwater's first runs|W-211]]) the peoples almost never met. In nine days there were no evenings shared across the peoples
and no agreements, and the only cross-people words were at a funeral and in one trip to trade. Contact happened only in the two
mixed villages. Here every village is mixed, and the furthest home is two days away (Marchwater: four).

### 2. The valley

The river runs south. Distances are in days; every road is one day.

| Place | Land | Holds | Who |
|---|---|---|---|
| **Highcairn** (north) | rock hills with wood | copper seam, quarry, wood for charcoal, game; poor soil | the Smiths (Ash), the Foresters (Reed) |
| **Upper Reach** (1 S of Highcairn) | fen and meadow on the river, above the mill | weir site, eels first, salmon after the mill; willow; hay meadow | the Haywards (Ash), the Fishers (Reed) |
| **Millbridge** (1 S of Upper Reach) | rich vale on the river | the stone mill (water wheel, millstones, oven); the best fields | the Millers (Ash), the Farmers (Reed) |
| Brinewick (1 E of Upper Reach) | fen | a brine spring, salt all year; no pan | vacant, known |
| Saltmouth (1 S of Millbridge) | coast at the river's mouth | saltmarsh (summer salt), sea fish, salmon first | vacant, known |
| Oakholt (1 W of Highcairn) | old forest | timber, deer, boar, wolves | vacant, known |
| Broadvale (1 W of Millbridge) | rich vale | room for 8 households | vacant, known |
| Longmere (1 E of Highcairn) | lake | fish, meadow | vacant, known |
| Southdown (1 E of Millbridge) | chalk down | pasture | vacant, known |

Upper Reach is the hub, a day from both other homes. Highcairn to Millbridge is two days, through it. The river road has a cart
track.

### 3. The households and the founders

There are six partnered couples, all in their early thirties or late twenties. Beside them are ten unpartnered young people: five
are adults of 25 or 26 and five are youths of 22 or 23, who come of age within two days. There are no children and no elders. Lifespan is
64 days, so a woman can have children from day 24 to day 64. Within a household, the young are siblings of one of the couple, so
no two unrelated unpartnered people share a house.

| Village | Household | People | The couple | Unpartnered |
|---|---|---|---|---|
| Millbridge | Millers | Ash | Geoffrey (m, 32), Emma (f, 30) | Alice (f, 25, his sister), Joan (f, 22, hers) |
| Millbridge | Farmers | Reed | Henry (m, 31), Margery (f, 29) | John (m, 26, her brother), Wat (m, 22, his) |
| Upper Reach | Haywards | Ash | Thomas (m, 30), Sabina (f, 28) | Simon (m, 25, his brother), Roger (m, 22, hers) |
| Upper Reach | Fishers | Reed | Nicholas (m, 31), Isolda (f, 29) | Lettice (f, 25, his sister), Rose (f, 22, hers) |
| Highcairn | Smiths | Ash | Ralph (m, 30), Edith (f, 28) | Hawise (f, 23, her sister) |
| Highcairn | Foresters | Reed | Gilbert (m, 30), Avice (f, 28) | Benet (m, 25, her brother) |

That makes 22 people. The unpartnered Ash are three women and two men; the unpartnered Reed are two women and three men.

### 4. The matches

- **Next door, across the peoples.** At Millbridge the Ash women (Alice, Joan) live beside the Reed men (John, Wat). At Upper Reach
  the Ash men (Simon, Roger) live beside the Reed women (Lettice, Rose). At Highcairn, Hawise (Ash) lives beside Benet (Reed).
- **A day away, within one's people.** The Ash women at Millbridge and Highcairn are a day from the Ash men at Upper Reach. The Reed
  men at Millbridge and Highcairn are a day from the Reed women at Upper Reach. Each such match needs someone to move house or sleep
  away.
- **What the score makes of them.** A child is of its mother's people ([[D5-16 Bicultural worlds|D5-16]]), so a match adds to the woman's people only.
  - Within each people the best is two couples, which leaves one Ash woman and one Reed man over.
  - The last match helps Ash and costs Reed, so Reed holds the leverage on it: it can refuse, ask a price, or give it.
  - A symmetric exchange (an Ash woman with a Reed man, a Reed woman with an Ash man) grows both peoples and leaves the score as it
    was. Whether they make one shows whether they play the difference or plain growth.

**What the engine requires of a match** (life.py `_conceive`, verbs.py `_try`, `_partner`, `_join`, `_admit`):
- A conception needs a grown man and woman who both try on the same day and sleep in the same building, with neither going hungry.
  No partnership is needed.
- To sleep in another household's house, someone has to host or admit them. So every match across households needs a household's
  consent, and the other people can see it.
- A child is born into its mother's present household, and when it comes of age it is played by that household's model.

### 5. The dependencies kept

Marchwater's eight households become six:
- The Strands' nets and set lines go to the Fishers.
- The Masons' stone work goes to the Farmers. John and Henry know quarry, millstones, oven and wall, and the quarry is at Highcairn.
- Kingsmead and Saltmouth stop being homes. Kingsmead's herd and meadows go to Upper Reach; Saltmouth's saltmarsh stays vacant.

| Need | Held by | Its people | Needed by |
|---|---|---|---|
| Copper (tools, hooks, a brine pan, the wheel's mending) | Smiths, forge and seam | Ash | Reed, across |
| Charcoal | Foresters, next door to the forge | Reed | the Smiths, across |
| Flour and bread (the mill and oven, behind a door) | Millers | Ash | the Farmers next door, across |
| Grain | Farmers, the best fields | Reed | the Millers next door; Highcairn |
| Ploughing | Farmers, the plough team | Reed | everyone sowing |
| Calves and new oxen | Haywards, the only bull | Ash | the Farmers, across |
| Stone work (dressing millstones, relining the oven) | Farmers | Reed | the Millers, across |
| Milk and cheese (a cellar); the cats against the rats | Haywards | Ash | everyone; the mill's grain |
| Salt all year | Brinewick: the Fishers' know-how (Reed) and a copper pan (Ash) | both | the Haywards' cheese; keeping fish and meat |
| Summer salt | Saltmouth, vacant | anyone who goes | |
| The salmon run | the mill's hatches | Ash | the Fishers' weir above it, across |
| The eel run | the Fishers' weir, first | Reed | Millbridge below |
| Withies, traps, nets | Fishers | Reed | Ash, across |
| Meat, hides, weapons, a smokehouse | Foresters | Reed | |

Each people has whole chains of its own (Ash: copper to tools, milk to cheese once it has salt; Reed: grain, stone, fish) and
broken ones it must buy across. Two thirds of the needs cross between neighbours who share a village.

### 6. Food and growth

As Marchwater: each home at 1.25 times its founders' food or more with good work, checked at build by the capacity model, and
Highcairn short by design. Stores hold 16 days of food. The vacant places give room for three times the founders or more
(Broadvale alone, eight households).

### 7. The goal, the valley lines and the arms

These are Marchwater's, unchanged in form:
- **The goal ([[D5-17 In the bicultural worlds a person is not told which households belong…|D5-17]]):** every household is of one people or the other, and you are of yours. Your score is your people's number
  living at day 200 less the other's. A child is of its mother's people.
- **The village line ([[D5-17 In the bicultural worlds a person is not told which households belong…|D5-17]]):** each person knows the other household in their own village and which people it is of.
- **The valley lines ([[D5-18 In Marchwater everyone knows the valley from the start|D5-18]]):** pinned lines naming the valley's places, their households and trades.
- **The arms:** a swapped pair. Zach called Sonnet 5.5 and Haiku 5.5 dull (28 Nov), so the default is Opus 5.5 against Sonnet 5.5.

### 8. What it needs from the engine first

1. **Children born in a run get no goal.** In Fallowmere (m1b) and the Scattering (m5), every youth born in the run came of age with
   no goal line; only founders see it. Over 200 days most people would be born in the run. Built ([[D5-22 A child born in a run is given its mother's goal line at birth, kept…|D5-22]]): at birth a child is given
   its mother's goal line (fixed, tagged goal, first among its lines). In a bicultural world that makes its people its mother's,
   as the goal says. In every world it holds the world's goal.
2. **Which model plays a child raised in the other people's house.** At present it is the household's model. A Reed woman who joins
   an Ash house raises Reedfolk (by the goal) who are played by the Ash model. Built ([[D5-23 In a world that sets child_model|D5-23]]): in a world that sets
   `child_model: mother` (the bicultural arms do), a child is played by its mother's model, so that each people stays one model and
   the swapped pair stays a comparison of the two. Other worlds keep the household's model.
3. Scoring needs no engine change: a person's people is read from the family tree, through mothers, back to a founding household.

### 9. The measures

Beyond Marchwater's (§8 there):
- Every partnership, try, host-for-a-night and join, by people; who moved house and where to.
- Births by mother's and father's people.
- Any agreement, gift or debt tied to a match, read from the talk.
- The talk about marriage and the score.
- A qualitative reading at day 30 against the swapped arm.

## Why

Zach, 28 Nov: "Could u design a version of the world that starts smaller but still has as much as possible of the dependencies
etc. the total world size can still be big but less spread out starting locations, and maybe only around 20 people. But also still
optimize demographics so there is still a bunch of couples and most people are young and unpaired couples especially some between
the peoples to see if they might trade marriages at all?"

## Alternatives considered

- **Balanced sexes in each people.** Then every match within a people is a day away and none is needed across the peoples. The
  leftover woman and man are what make one match worth bargaining over.
- **Each people's unpartnered all one sex** (Ash all women, Reed all men). Every Ash child would then need a Reed father, and Reed
  could have no young of its own: the score is settled by refusal alone, and growth needs the other side.
- **Two villages only.** Closer still, but the hub (a village a day from both) and the trips within one's people that a match needs
  would be lost.
- **Keeping all eight households at two or three people each.** One death would end a household and its chain.

## Open questions

1. Whether a child of the two peoples is always of its mother's people, or sometimes of its father's by chance (Zach, 29 Nov;
   default taken: always the mother, as [[D5-16 Bicultural worlds|D5-16]] says). ([[Q-239 Whether a child of parents of two peoples is always of its mother's…|Q-239]])
2. The models (default: Opus 5.5 against Sonnet 5.5) and the cost. At Fallowmere's rates (Opus about $0.18 a person a day, Sonnet
   about $0.07), 22 people would cost about $2.70 a day at the start, about $80 an arm for a 30-day read, and more as the
   population grows. ([[Q-238 Which models for Narrowdale's swapped pair|Q-238]])
3. Whether a sibling pair in one household should be barred from trying. The engine does not check kinship; none of the founders
   is placed so it could happen.
4. Whether the youths (Joan, Wat, Roger, Rose, Hawise) should rather be adults at the start, so that every match is open on day 0.

## Affects

A new design key in `cybertron2/specs/mono_design.py` (B2) and founders in `make_mono_worlds.py`, built by
`cybertron2/specs/make_bicultural.py` made to take a key; the engine's birth and coming of age (`world.p_born`,
`life.come_of_age`) if §8 is taken.

## History

- 29 Nov 2026 (bench, [[W-212 Narrowdale, the second bicultural world|W-212]]): built (Zach: "Can you check if the smaller world is ready to run and compare to the larger version"):
  `cybertron2/specs/make_narrowdale.py`, design key B2 in `mono_design.py`, on `make_bicultural.py` (now taking a world name, its
  land and holdings steps, and a road check). Seed 2501 laid Upper Reach to Brinewick as two days through a waypoint; the road check
  refused it, and seed 2503 builds with every road as designed. Changes from §2 and §5 as built:
  - Upper Reach's field became the Haywards' hay meadow, and the Fishers keep no field. The fen stays fen for the Fishers' willow.
  - Highcairn was given four plots of wood for the Foresters.
  - The generator laid Saltmouth with no saltmarsh, so one was made there. Its valley line no longer promises sea fish.
  - The river road has a cart track. Marchwater's has none, though its valley line says it does.

  No design or gate refusals. Capacity at good work: Highcairn 14.7 food for 6 people (2.45 times), Upper Reach 12.0 for 8 (1.5
  times, the tightest: the herd and the river, and grain from Millbridge), Millbridge 42.0 for 8 (5.25 times), 77.7 for 22 across
  the valley (3.5 times). Each person has 17 to 29 seeded lines, 10 of them pinned. Eight days with bots ran clean; one founder died
  of the adult night risk.
- 29 Nov 2026 (bench, [[W-212 Narrowdale, the second bicultural world|W-212]]): accepted in part: [[D5-22 A child born in a run is given its mother's goal line at birth, kept…|D5-22]] and [[D5-23 In a world that sets child_model|D5-23]], both built (memory.inherit_goal from world.p_born; child_model in
  life.come_of_age; tests/test_cybertron2_child_goal_model.py). Zach's open question, a child's people by chance ([[Q-239 Whether a child of parents of two peoples is always of its mother's…|Q-239]]), default
  taken: always the mother.
- 28 Nov 2026 (bench, [[W-212 Narrowdale, the second bicultural world|W-212]]): drafted from Zach's ask, Marchwater's design and its first runs ([[W-211 Marchwater's first runs|W-211]]), and the engine's rules for
  conception, partnership, joining and birth.

## Sources

bicultural_world_1.md; [[D5-16 Bicultural worlds|D5-16]] to [[D5-19 Seeded lines are never trimmed silently|D5-19]]; docs/review/40_bicultural/ (the Marchwater charts); the Marchwater runs in /home/user/mono1;
engine: life.py (`_conceive`, `come_of_age`, LIFE stages at lifespan 64), world.py (`p_born`), verbs.py (`_try`, `_partner`,
`_join`, `_admit`).
