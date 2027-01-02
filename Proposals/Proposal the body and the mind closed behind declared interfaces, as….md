---
id: docs/cybertron2/proposals/mind_body_split.md
kind: proposal
updated: "2027-01-02"
---
# Proposal: the body and the mind closed behind declared interfaces, as the overhaul's next step

*proposal · partly accepted: DF-3 (2 Jan) · `docs/cybertron2/proposals/mind_body_split.md`*

> the body and the mind closed behind declared interfaces, as the overhaul's first step: what crosses today, the calls, five pull requests


**Status:** partly accepted: that it is the overhaul's first step ([[DF-3 Closing the body and the mind behind declared interfaces is the…|DF-3]]). The interfaces below are a draft, to be redrawn from the map of every crossing ([[WF-1 The body and the mind closed behind declared interfaces|WF-1]]).
**Owner:** the session on [[WF-1 The body and the mind closed behind declared interfaces|WF-1]], a thread under the overhaul ([[W-112 Priority thread b|W-112]]); review passes it the work.
**Carries out:** [[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]] (the body apart, three reads), [[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]] (the mind behind one interface; physics never reads it), [[DF-2 A body's conditions affect each other through a few shared amounts|DF-2]]. It finishes steps 2.2
and 2.3 of [overhaul_build_plan.md](overhaul_build_plan.md). The design behind it: [mind_and_body.md](mind_and_body.md).

## Summary

Zach, 2 Jan: "can you scope out specifically declaring the interface for body / mind with the world and splitting that out? That seems like its
own distinct step for the overhaul that we could do before others?"

Yes, it can come before the others. It moves code and changes nothing in play. Writes already go through one place; what is left is mostly reads: 46
of the body's hidden state from 12 files, and about 15 of skill. Five pull requests. It waits only on the overhaul branch reaching main, since the
owners it builds on are there.

## What crosses today (the overhaul branch, 115e6968d)

| What | Crossings | Where |
|---|---|---|
| the body's hidden state read outside its owner | 46 in 12 files: hunger 16, pregnancy 9, wounds 5, the rest 16 | `life.py` 13, `signs.py` 8, `night.py` 6, `state.py` 4, then one to three each |
| the rule for how hunger moves | written 3 times | `night.py` (meals, cold), `features/wild/foraging.py` (poison), `settle.py` (a wound) |
| how much a person can do | asked well already, by `units` and `yield_mult`, but worked out in `state.py`, `life.py` and `labour.py` | |
| strength in a fight | read by field name | `settle._strength` |
| skill (`s["know"]`) read or written directly | 21 in 14 files, 6 of them in its own modules | `knowledge.py` 4 and `learning.py` 2 (its own); the wild 6, `here.py`, `life.py` and `settle.py` 2 each, three others |
| a mind's store written by features and the core | `world.py` (birth), `roads`, `herds`, `life`, `things`, `layout`, `tags`, `verbs`, `foraging`, `hunting` | |
| physics asking a mind | whether a landmark or way is known, practice at finding, familiarity with a kind | `roads`, `layout`, `things`, `hunting` |
| the world read round the gateway | 73 | the wild 37, `book.py` 8, `perceive.py` 6, `signs.py` 5, others |

Counts are by syntax tree and text search, not exact to the last one.

**Not hidden, so not closed:** whether one is alive, one's stage of life, sex and birth day. They are public facts, read about a hundred times (stage), and
closing them would add calls and protect nothing.

## What that count missed (2 Jan)

Zach asked how talk fits. The count above searched for one of the two ways the code reaches a mind, so it missed these. Found by a second search of the
same code, for writes, prompts and deaths; figures are approximate and the spike counts again.

| Into the mind | Today |
|---|---|
| **talk** | `day.talk`, `evening.apply` and the meeting write into the listener's record; naming a craft or place also teaches it (`day._mentions`) |
| **facts put straight in the prompt** | a household's stores, its family's hunger and its book's lines are read from the world at writing time; never sensed, never in the mind |
| **results of one's own acts** | about 60 places add finished sentences to a list beside the mind, what the body felt among them (soaked at a ford) |
| **written text** | reading on a building has its own route (`buildings.read`) |
| **news** | an event can carry the list of who is told (a death: `life.death_told`) |
| **birth and growing up** | a baby is given its mother's known places; a child's memories and skills are written as it grows (`world.p_born`, `life.come_of_age`) |

About 37 places in 13 files write to a mind from outside.

| Into the body | Today |
|---|---|
| **deaths** | 11 places kill a person directly: hunting, a carcass, poison, the cold on a pass, a fight, childbirth, a fever, old age, hunger, a scripted one |
| **facts kept elsewhere** | soaked, the day's work, night watches, a fight and care received sit in the day's temporary notes |

**A second way out of the mind:** a household's standing rules act with nobody deciding that day: an earlier intention still being carried out.

**Talk is sensed.** The speaker intends to speak; the body can or cannot; it carries to those in earshot; each listener hears it (`sensed`, kind told or heard),
word for word. Understanding it is the mind's. Nothing of the speaker's side writes to the listener.

Step 4 is then the largest, and is likely two: talk and writing, then the rest.

## The body's interface

In, each a thing that happened:

| Call | Says | Called by |
|---|---|---|
| `night(who, need, ate, sheltered, cold, soaked)` | how the night went | the night |
| `worked(who, units, over, walked, watched)` | the day's effort | the day's close |
| `hurt(who, how, how_badly)` | a wound | fights, hunts, a carcass's owner |
| `exposed(who, to, how_much)` | poison now; illness later | foraging |
| `grew`, `conceived`, `delivered`, `lost_child`, `cared` | as now | life |

Out, each a question:

| Call | Answers | Asked by |
|---|---|---|
| `need(who, conditions)` | the food tonight, and the cold's pull | the night, capacity |
| `can(who)` | units today, a multiplier on work, strength in a fight | the day, acts, fights |
| `feels(who)` | a list: what, how strongly | the person's mind only |
| `shows(who)` | a list: what another could sense, by which sense | signs, the place view |
| `fate(who)` | whether this body dies tonight, and of what | the night |
| `whole(who)` | everything | the viewer, capacity, analyses; refused in play |

- **Lists, not fields.** `feels` and `shows` return entries, so a new condition adds an entry and no caller changes. This is the part that lets the
  body grow. The words stay with the minds part; the sign rows for a body's state move into the body's folder.
- **The world keeps the eating.** Which store, in what order and by whose rule stays in the night. The body hears only what was eaten.
- **Every call takes a body, not a name from `people`,** so beasts can join later. Only people are moved here. On paper a herd fits if `fate` may answer with a
  count and `can` covers milk and draught.

## The mind's interface

| Way | Call | Notes |
|---|---|---|
| in | `sensed(who, entry)`: kind (seen, heard, told, read, felt, came of one's act), about what, when, words | the one way in; features register their kinds, as `minds.KEYS` does now |
| out | `intends(who)`: the acts chosen, in order, how hard to push | `day.decide`'s answer, as now |
| its own | `recall(who, kind)` | only the person's own prompt and decider |
| analyses | `whole(who)` | as the body's |

**Skill is its own record beside it** ([[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]]): `how_well(who, craft)`, `practised(who, craft, worked, units)`, `taught`, `faded`. Familiarity with a beast, and
practice at a crossing or at finding, go here too, since physics uses them.

**Exceptions kept, each named in the interface:** a carer sees what a child keeps ([[D4-64 Lines kept for good, passed on through care, replacing customs|D4-64]]); a household's standing rule may ask if a member is starving, answered from `shows`.

## The steps

| # | Pull request | Done when |
|---|---|---|
| 1 | **The body's questions:** `can`, `feels`, `shows`, `need`, `fate`, `whole`; the 46 reads moved; the body's sign rows into its folder | no read of a hidden field outside the body; a check fails a new one |
| 2 | **The body's events:** `night`, `worked`, `hurt`, `exposed`; the three hunger rules made one place, the results as now | `harm` is called only from the body |
| 3 | **Skill:** one module, its calls; the 15 direct uses outside it moved | `s["know"]` named in one module |
| 4 | **The mind:** `sensed` and `recall`; features' direct writes and the birth's moved; the eight fields on the person's record moved into the store | `s["mind"]` and those fields named only in the minds part |
| 5 | **The gateway check** ([[LF-6 People know only what they sense, held by a check|LF-6]]): each of the 73 sorted into allowed (building the view), moved, or listed with a reason | the list may only shrink |

1 to 3 can run side by side; 4 after 3; 5 last.

**Checks for all:** the six worlds, prompts and the act tour unchanged. A changed number or word means the step is wrong, not the check.

**The real test, after 2, and kept:** the random deaths by fever replaced by a real one ([fever.md](fever.md); Zach put it in the overhaul, [[DF-4 The random death by fever is replaced by a real fever, built in the…|DF-4]]). It must be
felt, seen, slow work and raise the food needed with no edit outside the body but what exposes a person to it and the acts that answer it. If it needs
another, the interface is wrong and is fixed before 3 to 5. It changes play, so it is its own pull request with its own checks.

## Not in this step

New conditions; the shared amounts ([[DF-2 A body's conditions affect each other through a few shared amounts|DF-2]]) and conditions as rows; animals on the body; clear-headedness; noticing by sign ([[LF-7 Noticing drawn for each sign on its own, so a new sign does not…|LF-7]]); time. All change play, and
come after on these interfaces. Known and left as it is: a wound never heals (already on the bugs list); this step keeps that.

## Why before the others

- It rests on nothing undecided: [[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]] and [[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]] are answered.
- Types of living thing ([[LF-1 Types of thing that enforce what they need|LF-1]]), act results ([[LF-4 An act returns a result|LF-4]]) and needs ([[WA-10 A person's needs as a registry|WA-10]]) all call the body. Doing them first means rewriting their calls.
- It costs no model runs.

**The risk:** an interface drawn from people alone may not fit beasts or a type system not yet designed. Held by the herd checked on paper before step 1, and by lists instead
of fields. **Against:** it adds little a player would see, and life's 13 reads may only move from one file to another if pregnancy belongs in the body (question 1).

## Open questions

1. Whether pregnancy moves into the body now. Recommended: its state yes, its rules (who conceives, birth) stay in life.
2. Whether bots lose their wider reads in step 5 ([[QA-45 Whether confinement to Here and Mind is enforced by a check rather…|QA-45]]). Recommended: no, later, since it changes the check's own instrument.

## Affects

`owners/body.py`, `owners/people.py`, `needs.py`, `minds.py`, `knowledge.py`, `learning.py`, `labour.py`, `state.py`, `night.py`, `settle.py`, `signs.py`, `here.py`, `view.py`, `prompt.py`,
`perceive.py`, `book.py`, `features/life`, `features/wild`, `features/roads`. 37.4's memory and senses, told on the merge.

## History

- 2 Jan 2027: accepted in part: [[DF-3 Closing the body and the mind behind declared interfaces is the…|DF-3]] (Closing the body and the mind behind declared interfaces is the overhaul's first).
- **2 Jan 2027:** written at Zach's request, from a count of every crossing.
- **2 Jan 2027, later:** Zach agreed it is the overhaul's first step, and made the fever a real part of it, not a throwaway test. His question on talk showed the count
  was short; the missed routes added. He asked that a session of its own do the work, starting by mapping every way in and out and exploring how best to bring
  them into one interface ([[WF-1 The body and the mind closed behind declared interfaces|WF-1]]).

## Sources

The code at 115e6968d; [[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]], [[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]], [[QA-45 Whether confinement to Here and Mind is enforced by a check rather…|QA-45]], [[DF-2 A body's conditions affect each other through a few shared amounts|DF-2]]; architecture_overhaul.md section 6; the build plan.
