---
id: docs/review/38_space_engine/81_bug_sweep/findings/sonnet_runs.md
kind: note
updated: "2026-12-27"
---
# Sonnet-headed runs (11, 13): where belief, message and journal come apart

*note · `docs/review/38_space_engine/81_bug_sweep/findings/sonnet_runs.md`*


Engine paths are under /home/user/eng/wm/cybertron2/engine/. "Day N" is the day shown (= key dN-1). Counts are my own scripts
over persondays.jsonl, the message blobs and the journal; runs 10, 12, 14 given where checked. Cause classes follow the brief:
(1) interface, (2) world/rules, (3) honest in-world false information, (4) model.

## 1. Saying "sleep at home" when the beds are full puts a member out in the open (rules; code bug; high confidence)

**Noticed.** Run 11, Sibyl (Reeves), day 43 evening `d42.evening.Sibyl.1`: `{"do":"sleep","at":"Reeve House"}`. Next morning
(`d43.decide.Sibyl.1`): "You mean to sleep at Reeve House tonight, if a bed is free. ... You slept out, with no roof over you."
She had chosen it "as my plan said", and the house message says those without a bed sleep on the floor ("9 beds: too few, so 1
must sleep on the floor", `d44.decide.Richard.1`).

**Code.** `night.py:377-433` `sleeping_places`. First pass (384-397): members with no sleep act take a home bed, or go in
`homeless`. `if name in chosen: continue` (389) means anyone who *said* where to sleep is never put in `homeless`. Second pass
(399-413): chosen building, then others with a free bed; the floor fallback `if out[name] is None and name in homeless` can
never fire for them. So the silent member lies on the floor by the hearth; the one who said "sleep at home" is unsheltered.
`verbs.py:2726-2741` records a bare `{"do":"sleep"}` as choosing the home, so that counts too. Stage order then means the
youngest lose the beds first when all choose.

**Ruled out.** Away from home: in all 202 (run 11) and 198 (run 13) cases I checked, the morning message carries the home house's
lines. Barred door: the sleep act would have been refused.

**Spread.** Slept-out mornings where the same message says "You mean to sleep at <own home>": run 10 58 of 288 (17 people, 15
in winter), run 11 202 of 352 (39 people, 46 winter), run 12 150 of 265 (32, 37), run 13 198 of 365 (44, 45), run 14 80 of 144
(16, 22). More than half of all nights in the open in runs 11-13. The evening prompt invites it ("sleep" is first in the list of
acts that settle the night, `evening.py:~97`), while the system prompt says "you sleep at home unless you say otherwise".

**Cost.** Exposure (`night.py:88-96` "unsheltered"), cold nights in winter, more food needed. People are told only "You slept
out", not why. I did not trace how many deaths it contributed to (open).

## 2. Households mostly never learn a child has grown, and the care refusal does not say so (interface + rules; high)

**Noticed.** Carers keep spending their first unit on "care" for youths. Refused "there is no child called 'X' here": distinct
(carer, day, child) in the evening results: run 10 449, 11 417, 12 247, 13 413, 14 142. All but 10 of these 1,668 name a child
who had **already grown** (journal `grown` events). 47-157 carer-child pairs a run. Every model does it (mostly Haiku because
they are most people; Sonnet and Opus heads too).

**Why.** (a) `life.py:208` emits "X is grown now, a youth" at dawn without `dawn=True`, so it is not in "## This morning"
(`perceive.py:383` reads only dawn events) and reaches the household only through the chance-based "What concerned you"
(`perceive.py:435-443`, `chance_of` for something that did not happen to them). Household members ever shown the line: run 10
92 of 319, 11 99 of 425, 12 83 of 337, 13 129 of 475, 14 33 of 118. (b) `verbs.py:3145-3149` answers "there is no child called
'X' here; the children here: Y", even when X is in the room.

**Example, run 13, Geoffrey (Sonnet head of the Millers).** Day 16 told "Richolda ... grown in 1 day". Day 17 dawn Richolda
grows; neither `d16.decide` nor `d16.evening` mentions it. Evening: "With you: Alice, Emma, Richolda, Wat" and "Refused: work:
there is no child called 'Richolda' here; the children here: Everard". He concludes (`d16.evening.Geoffrey.1`) "Tomorrow I'll
care for Richolda by the right name", and his memory on day 19 still says "Alice ... cares for Richolda at home".

**Class.** Mainly interface. The "grown in N days" countdown was there, so part is model (not counting it down).

## 3. A parent in another household is never told at all: Simon's three weeks (interface, then model; high)

**Run 11, Simon (Sonnet, Reeves), children Oliver and Isolde with Beatrice (Masons).** Oliver grew at day 24 ("Oliver is grown
now, a youth"; concerns = the child's household only, `life.py:208`), Isolde later. From day 24 to 46 Simon plans care for them:
refused 18 times for Oliver, 13 for Isolde. What he believed, in order: Oliver "was not here" (`d23.evening`), then "Mason
House's door was barred" (`d43.evening.Simon.1`: the refusal listed other children here but not his two, and he inferred he
could not get in), "they may die without their unit" (`d44`, `d45`). He pushed this to the household (Richard tells Simon to see to them,
`d43.decide.Richard.1`; counts them as living Ashfolk babies in memory). Richard works it out only by seeing Oliver twisting
cord (`d45.evening.Richard.1`), and Simon then **rejects** it (`d45.evening.Simon.2`): "Oliver was born on summer day 4 and
Isolde on autumn day 8, so both are still babies ... I will not take his word for them".

**Why he held it.** His kept-for-good lines say "He is Ashfolk and a baby, so he needs one unit of care each day ... or he may
not live": a passing state written as a permanent line, repeated back verbatim in every message. Nothing tells a non-household
parent how long childhood lasts (the system prompt gives no durations; countdowns are only for one's own household's children).
**Class:** mixed. Interface (never told; unhelpful refusal) started it; stale own note and ignoring a correct report (model)
kept it going. Across runs, care refusals by carers outside the child's household: run 11 125, run 12 77, run 10 41, run 13 32.

## 4. A mended house still shows a fresh crack, beside "is sound"; the whole house queues to mend it (rules + interface; high)

**Noticed.** "work: <house> is sound" is the most common refusal in runs 11 and 13 (101 and 88 people). Run 11
`d4.decide.Bartholomew.1` (day 5): the same message says "Salter House is
sound" and "(you saw yesterday: a fresh crack down Salter House's wall, fallen daub at its foot)". Joanna had mended it the day
before (changes: level 4 at `d2.night`, 5 at `d3.work` by Joanna). Bartholomew plans the repair again. Felice, refused,
concludes: "I saw fresh timber in it and fresh daub at the foot of a new crack, so the gap is still open."

**Why.** (a) `verbs.py:2990-3024` `_repair` raises the level but never clears `building.broke`; `signs.py:516-525, 1994-1999`
keep showing "a fresh crack down X's wall" for age <= 2 days. (b) The morning diff speaks only when the coarse condition changes
(`view.py:162`), and worn, gappy and sound are all condition 2 (`buildings.py:303`), so nobody is told a house went worn or
was mended; "took damage in the night" (`run.py:724`) is said for a one-level wear that one unit fixes. (c) Every member gets
the same notice and plans the same mend; the refusal does not say who did it.

**Spread.** Of repair refusals (evening, distinct person-days): run 11 the morning showed the crack sign with no new damage in
144 of 589, run 13 95 of 500: those are the stale sign. 185 and 192 showed a real new break (a plain race between
housemates). The rest (about 250 and 207) showed neither; probably memory, notes and housemates' evening talk (open).
"Took damage" is in about 1,300 decision messages in run 11.

**Cost.** Wasted plan slots, long evening talk about a wall that is fine, false memory notes ("cracks keep reopening").
**Class:** stale sign is a rules/state bug; the rest interface.

## 5. Smaller, same family or lightly checked

- **Racks and dead beasts, shared by all, taken by the first.** "nothing done hangs in X to take down" (204 mentions, 8 people,
  run 13) and "looked over ... found no meat": the lot had really been taken by a housemate that day (checked Cowherds days
  19-20: Lettice took it). Legit, not a bug.
- **Result lines repeat:** "You mean to sleep at X tonight, if a bed is free." twice in one "You did" (every Sonnet example
  above): one per accepted sleep act across steps. Cosmetic.
- **"(weight 953.6 of the 10 you can travel with)":** hands hold without limit inside a village (up to 3.8 t in run 11, 6.2 t
  in run 13; 64-65 people over 100 kg at some point; about two thirds of morning messages over the limit). I did not judge
  whether unlimited home carrying is intended; physically odd and the wording reads as an error.
- **Near-zero goods printed as "0":** "0 straw", "You put 0 roots into Croft House (it holds 0)", "you carry only 0 meat". Cosmetic.

## Leads followed and dropped

- "you carry N weight; you can carry 25 on this road": correct road limit, clearly worded.
- "only those who manage X set its door" (hundreds of mentions): only about 11 distinct evening attempts a run; `set the door`
  is offered to everyone in the evening prompt, but small.
- "you have sent your N private messages": limit is shown each morning; over-sending inside one reply is the model's.
- The graded "YOUR GOAL" in kept memory, and a child's copy visible to carers: scenario design ([[D4-64 Lines kept for good, passed on through care, replacing customs|D4-64]]), not a bug.
- "the household has a head" / "children can do only herd, hay, firewood" / "you must both be grown adults": clear refusals.
- Dried meat "still on the rack" the morning after it was taken: it was a second lot hung the same day; correct.
- "Croft House is sound" where no one else mended: covered by 4.
