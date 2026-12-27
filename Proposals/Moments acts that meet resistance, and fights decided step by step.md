---
id: docs/cybertron2/proposals/moments.md
kind: proposal
updated: "2026-12-27"
---
# Moments: acts that meet resistance, and fights decided step by step

*proposal · discussion · `docs/cybertron2/proposals/moments.md`*

> acts that meet resistance, pressing on, and fights decided step by step; adds to within_day_wakes.md


**Status:** discussion (27 Dec 2026), for later. Nothing decided or built
**Owner:** arch (reacting within the day, [[WA-3 Reacting within the day|WA-3]]); written by critic from Zach's answers · **Thread:** [[WA-3 Reacting within the day|WA-3]]
**Builds on:** `within_day_wakes.md` (what wakes a person, and how), `claims_and_doors.md`, `attacks_and_walls.md`, [[D4-126 When an act fails or does not do what the person meant, what they are…|D4-126]], [[D4-127 A refusal that breaks the rest of a person's plan for the day, so…|D4-127]]

## Summary

`within_day_wakes.md` already designs waking a person inside the day: four sources, one gate, one form of decision. Zach's answers of 27 Dec add three things to it: **being stopped** as a
reason to wake, **pressing on** as a choice, and **a sequence of chances** with choices between them.

## What there is now

- A fight is one roll: killed, wounded or beaten off (`settle.py`, `duel`). Weapons and helpers count; nobody chooses anything once it starts.
- A dangerous beast wounds or kills by one rule ([[D2-193 Dangerous kinds can wound or kill the hunter|D2-193]]).
- Using another's store or cattle is refused or allowed by the claims the engine holds, not by anyone present.

## What is new

### 1. A fifth reason to wake: one's own act was stopped

| Case | What the person is asked |
|---|---|
| **Unclear:** "give the axe", holding three | which one, or leave it |
| **It spoils the plan** ([[D4-127 A refusal that breaks the rest of a person's plan for the day, so…|D4-127]]) | what to do instead |
| **Someone is in the way:** the owner, a guard, a shut door | stop, talk, or press on |

Cost: a wake is estimated at about $0.018 on Opus 5.5, 7% of a person's day (`within_day_wakes.md`; not measured). So one such wake a day for everyone adds about 7%, cheap singly
but not if every slip causes one. An unclear act can often be avoided: name the things in the act list, or let the plan say "any". Count refusals by kind in past runs first.

### 2. Pressing on

Zach: someone goes to use another's oxen or enter another's store; "they do it and then it wakes them up again if someone is watching it or guarding"; then perhaps "the option to decide to try to
get it anyway, or break into the door with an axe".

- **Unwatched, it simply happens,** and leaves what signs it leaves.
- **Watched, both are woken:** the one acting and the one watching. This is what makes a guard worth having once claims leave the engine (`claims_and_doors.md`).
- **A shut door is met with tools:** force it with an axe, at a cost in time and noise, and with a sign left.

### 3. A sequence of chances

For a fight, a bull, a boar at bay, a door being forced. Each step: chances from strength, tools, skill, wounds, helpers and the ground; a result both can sense; then, if it matters, a choice (press, hold,
give way, flee, call out).

- **The steps are the engine's; the choices are the person's.** Without a call, an answer set in advance or a default decides, so a sequence can run with no model at all.
- **One runner for all of them,** as the review of 8 Dec asked (`within_day_wakes.md`, History): a fight, a hunt and a door are rows in it, not three systems.
- **Risk:** two people choosing in turns costs two calls a step. Cap the steps; ask only where the choice could change the end.

### 4. A moment is data that a feature brings

Zach, 27 Dec: take "things like the single dice rolls of a fight" and let them "become data with potential sequences of steps that depend on other data"; a "feature could introduce types of events, with what triggers them" (spelling corrected).

**Half of this exists.** A kind of night event is a data row (sense, chance of noticing, time to respond, choices) plus registered functions (`fuse.py`), and packages add kinds (roads adds meetings).
Missing: the steps, odds that read other data, and use by day.

| A kind of moment says | For a bull that turns on someone |
|---|---|
| **trigger** | an act on a herd with a bull, by someone it does not know; chance from its temper |
| **who** | the person, the bull, anyone near who joins |
| **noticed by** | those within sight or hearing |
| **steps** | charge, then grapple, then down or clear |
| **odds of each step** | from strength, handling skill, what is in the hand, wounds, helpers, the ground |
| **choices at a step** | stand, dodge, run, call out; each changes the odds or the next step |
| **with no call** | run |
| **ends** | unhurt, wounded, killed, bull driven off: each an ordinary change to the world |
| **leaves** | signs, wear on the tool, practice in the skill |

- **A feature brings its own rows** in its folder, as it brings acts and signs. Herding brings the bull; building, the forced door.
- **Other features add to the odds** without being named: a helmet adds to "being struck" wherever it is asked.
- **The engine has one runner,** which knows nothing of bulls.

**Code inside is fine** (Zach, 27 Dec: these events "can still [have] some code within, it's just packaged in a better way"). This replaces the first draft's rule of four kinds of step.

| Declared, so the runner and other features can read it | Code, in the feature's folder |
|---|---|
| trigger, who, who notices, choices, default, ends, the numbers | what a step does, and any odd rule of its own |

Four rules make the packaging worth having:

1. **What has happened so far is kept as data,** not in a running function: a step may wait for a model's answer, and a run may stop and resume there.
2. **Odds are asked of one shared function** that others can add to, or a helmet has to be written into every fight.
3. **The world changes only through the engine's ordinary operations,** and chances come from its seeded draws, so a run repeats.
4. **A step never calls a model.** It offers a choice; the runner decides whether to ask, use an answer set in advance, or take the default.

**Is it better?** Only if several things use it. It does not make less code. It gives waking, defaults, bots, logging and resuming once, for all of them. For a fight alone it would not be worth it ([[DA-25 The second locality queue amends DA-24|DA-25]]: no
general mechanism until two need it); fights, beasts, raids and forced doors are four.

**The test before building it:** write three things the engine already does as rows: the fight (`duel`), a dangerous beast ([[D2-193 Dangerous kinds can wound or kill the hunter|D2-193]]) and the raid on a house ([[D4-101 An attack on a house with aim hurt sets on those inside|D4-101]]). If all three fit, it is general enough; run with one step each they should give the same
odds as today. If one does not fit, the form is wrong.

**The name.** "Event" already means something noticed or journaled in the engine (`w.event`), so these are called moments here. Zach may prefer another word.

## Open questions

1. Which refusals wake a person, and how often ([[Q4-3 Which refusals wake a person to change their plan|Q4-3]])?
2. Does a sequence of steps make better runs than one roll with better odds? Try it on fights first, with bots, and compare the ends.
3. How long is a step, when the day's grain is about two hours?
4. How does the one watching know it is theft, once the engine no longer says so?

## Affects

`within_day_wakes.md`, `claims_and_doors.md`, `settle.py`, the hunt, [[Q4-3 Which refusals wake a person to change their plan|Q4-3]], [[Q-218 Ploughing works anyone's oxen when one has none here|Q-218]], [[QA-22 Whether reacting within the day goes into the target as the third use…|QA-22]], [[QA-23 Whether reacting within the day is designed as the fuse registry made…|QA-23]]. Paused with [[WA-3 Reacting within the day|WA-3]] ([[DA-21 While the overhaul works on encapsulation, design work on goods with…|DA-21]]).

## History

- **27 Dec 2026:** written from Zach's answers on the questions being closed: "something that I think we should build out more generally for the future is a sort of event system, for things where people
  are making decisions within sub-hour timeframes", where "there is some sort of sequence of probabilities that might relate to their tools or skills or the environment, if they are fighting a bull or
  each other", "and maybe they get some options within this"; "something to consider and flesh out potentially more later in the future" (spelling corrected).
- **27 Dec 2026, later:** a moment as data that features bring, after Zach put it so.
- **27 Dec 2026, later:** code allowed inside a moment, at Zach's word; four rules for it in place of four kinds of step.

## Sources

Zach, 27 Dec; `within_day_wakes.md`; `cybertron2/engine/settle.py`.
