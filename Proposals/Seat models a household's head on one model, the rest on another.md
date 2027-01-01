---
id: docs/cybertron2/proposals/seat_models.md
kind: proposal
updated: "2027-01-01"
---
# Seat models: a household's head on one model, the rest on another

*proposal · retrospective, accepted: D5-26, D5-30, D5-31 · `docs/cybertron2/proposals/seat_models.md`*

> A world may set `seat_models: {head: <model>, rest: <model>}`. Each dawn, after the day's succession, every grown person is played by the head model if they head a household and by the rest model otherwise; children are unplayed, bots and human players left. The seat passes with the headship: by a d


**Status:** retrospective, accepted: [[D5-26 A world may set seat_models {head, rest}|D5-26]], [[D5-30 A world's seat_models may name households|D5-30]], [[D5-31 seat_models may be a list of blocks {head, rest, households}|D5-31]]
**Owner:** bench

## Summary

A world may set `seat_models: {head: <model>, rest: <model>}`. Each dawn, after the day's succession, every grown person is played
by the head model if they head a household and by the rest model otherwise; children are unplayed, bots and human players left.
The seat passes with the headship: by a death, a household's naming, a head leaving, a household founded.

## The proposal

`life.seat_models`, called at the end of `life.dawn`; the run's settings line lists `seat_models`. Worlds that do not set it are
unchanged. Built 29 Nov; tests in `tests/test_cybertron2_seat_models.py`.

## Why

Zach, 29 Nov: Fallowmere and the Scattering again "where each household head is opus 5.5 but everyone else is haiku 5.5", and on
how a head's death should go: "The seat could pass with the headship. and let's do both. First make the engine support this."
Before it, a model was set per person at the start, per household (`household_models`) or at coming of age (an heir to a seat
took its model, [[D4-20 One agent, one model, for life|D4-20]]); a grown heir who became head kept their own model, so the head's model was lost at the first death.

## Alternatives considered

- The model stays with the founding heads only: the households turn all-Haiku as heads die (the old founders of Fallowmere turn
  elder within the first fortnight).
- A hook on each place a head changes (death, naming, leaving, founding): four places to keep in step; the dawn reconcile covers
  them all, one day late at most for a head named in the day.

## Open questions

- A head named during the day acts on the rest model until the next dawn.

## Affects

`life.dawn`, the run's settings line; worlds that set `seat_models`.

## History

- 29 Nov 2026: accepted in part: [[D5-26 A world may set seat_models {head, rest}|D5-26]] (A world may set seat_models {head, rest}: each dawn, after the day's succession,).
- 29 Nov 2026 (bench, [[W-216 Opus heads, Haiku households|W-216]]): built at Zach's word and written up after (step 3a); [[D5-26 A world may set seat_models {head, rest}|D5-26]].
- 13 Dec 2026 (bench, [[W-224 Narrowdale Fable heads against Opus heads, a bicultural swap pair…|W-224]]): extended at Zach's word ("kick off a pair of fable heads against opus heads for 100 days on the current engine with no calibration changes"): `seat_models` may be a list of blocks {head, rest, households}; each person takes the first block naming their household, else the first naming none; [[D5-31 seat_models may be a list of blocks {head, rest, households}|D5-31]]. Carried onto the runs 7/8 engine in /home/user/mono1/code/nd7 for Narrowdale runs 9 and 10 only (no other change). Test: `test_a_block_a_people`.
- 12 Dec 2026 (bench, [[W-222 Narrowdale's Opus-heads arm|W-222]]): extended at Zach's word ("And the other swap for the opus head v haiku as well?"): `households: [ids]` limits the seat models to those households, the others keep their own models, so one people of a bicultural world can have Opus heads while the other is all Haiku (Narrowdale arms 7 and 8); [[D5-30 A world's seat_models may name households|D5-30]]. Carried onto Narrowdale's code in /home/user/mono1/code/nd6 for those arms only.

## Sources

[[D4-20 One agent, one model, for life|D4-20]], `life.come_of_age`, `life.on_death`, `world.p_found`, `world.p_leave`.
