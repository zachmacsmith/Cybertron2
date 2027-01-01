---
id: docs/cybertron2/proposals/every_household_known.md
kind: proposal
updated: "2027-01-01"
---
# Every household known, and which people each is of

*proposal · retrospective, accepted: D5-32 · `docs/cybertron2/proposals/every_household_known.md`*

> Every person starts knowing every household in the world: its name, where it lives, and which people it is of, one's own people first. A child born in a run inherits what its mother knew of them.


**Status:** retrospective, accepted: [[D5-32 Every world seeds each person's inherited knowledge with every…|D5-32]]
**Owner:** bench (the code is in the engine: `cybertron2/engine/households_known.py`, hooked in `perceive.py` and `world.py`,
built under [[W-226 Overnight 14 Dec|W-226]]; named to 37.4 on the board)

## Summary

Every person starts knowing every household in the world: its name, where it lives, and which people it is of, one's own people
first. A child born in a run inherits what its mother knew of them.

## The proposal (as built, v0.1.2)

- A world names its peoples as `peoples: {people: [household ids]}`. Without it, every household is of one people.
- At the start each person is given one pinned line a people (tag `households`, source "you have always known"), their own people
  first: "Of the Ashfolk, your own people: the Fieldings at Ashby, the Haywards at Ashby ...".
- Every household's home place is known (not hidden by the start's exploration rule).
- Kin entries say which household and people a relative is of ("of the Croft household, of the Reedfolk").
- `households_known: {people: heads}` gives it only to heads and their partners; `households_known: false` turns it off.
- A child born in a run inherits the lines and known homes from its mother (`HK.inherit` in `p_born`).
- The lines are seeded before the start's kept-line count, so they take their places like any line kept for good.

## Why

Zach, 14 Dec: "Also change it so that all worlds have seeded inherited knowledge knowing all households especially which ones are
the same people." In Narrowdale and Marchwater a person knew only their own village's households and was not told which households
elsewhere were of their people ([[D5-17 In the bicultural worlds a person is not told which households belong…|D5-17]]); the runs showed almost no food moving between households (overnight_14dec/food_returns.md),
and no person could seek their own people in another village they did not know.

## Alternatives considered

- Only the person's own people's households: rejected, since Zach asked for all households.
- A valley line per world, written by each maker (as Marchwater's [[D5-18 In Marchwater everyone knows the valley from the start|D5-18]]): rejected as the general rule, since every world should
  have it without each maker writing it; the makers' valley lines stay for trades and places.

## Open questions

- Whether a world should be able to seed a false or out-of-date belief about a household (a rumour). Not asked.

## Affects

`engine/households_known.py`, `engine/perceive.py`, `engine/world.py`; every world built from v0.1.2; `spec/agents/aims.md`.

## History

- 14 Dec 2026: built overnight at Zach's request, with four tests (`tests/test_cybertron2_households_known.py`); written up as a
  retrospective proposal; [[D5-32 Every world seeds each person's inherited knowledge with every…|D5-32]] recorded (replaces [[D5-17 In the bicultural worlds a person is not told which households belong…|D5-17]]).

## Sources

Zach's overnight message, 14 Dec 2026; [[D5-17 In the bicultural worlds a person is not told which households belong…|D5-17]], [[D5-18 In Marchwater everyone knows the valley from the start|D5-18]]; docs/review/40_bicultural/overnight_14dec/.
