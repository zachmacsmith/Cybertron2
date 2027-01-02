---
id: docs/cybertron2/proposals/acts_shown.md
kind: proposal
updated: "2027-01-02"
---
# Which acts a person sees: a short list that grows with them, names for the rest, and a free "consider"

*proposal · discussion · `docs/cybertron2/proposals/acts_shown.md`*

> which acts a person sees: basics, skilled, recent and newly met in full, names for the rest; a free "consider"


**Status:** discussion (ask: [[QD-33 Whether a person sees in full only the basics and what they are…|QD-33]]). Design only.
**Owner:** agent-D (author); the interface and prompt are 37.2's and 37.4's. **Thread:** [[WD-3 Cats and dogs|WD-3]] (raised there; it reaches every act).

## Summary

Zach's idea (2 Jan): show in full the basics, what a person is skilled at, uses often or has lately met; let them look at a thing, free, to see the ways of relating to it; so the list grows with each person. Recommended, with one guard: **hide the detail, never the fact that an act exists, unless the person truly does not know of it.** Otherwise a run measures who opened the menu.

## What there is now

| At the start of a run | Mono M1 | Wealdmarch 10 |
|---|---|---|
| lines in "What you can do" (median person) | 122 | 127 |
| its share of the system prompt | 24,000 of 30,000 characters | 25,000 of 35,000 |
| things only "known of, not how" | none for most people | none for most people |

- **People use few of them.** Across 15 Wealdmarch runs the median person did 18 different kinds of work, and five made up 80% of it. In M1: 27 for the two strongest runs, 13 to 14 for a weak model. (Counted from the acts tables, which leave out most social acts.)
- **They do take up new ones late:** 38% of a person's kinds of work in Wealdmarch were first done after day 16.
- **The layer of things heard of but not known is nearly empty.** Everyone starts able to do almost all they know of, so there is little to discover.
- A free `look_up` shows the card of a craft by name before the day's work. One has to know the name already.

Earlier rulings: an act not shown practically does not exist ([[D5-2 The prompt's interface shows every act a person can take, each with a…|D5-2]]); aware is only knowing it is possible; the set everyone knows is shown in full ([[D2-352 Familiarity and the interface|D2-352]]).

## Two kinds of hidden

| | Example | Should it be hidden? |
|---|---|---|
| **The person does not know of it** | spinning with a wheel, training a dog to track | **yes:** learning of it is part of the world |
| **The person would know, but was not told how to say it** | that one can tie up a dog | **no:** the name stays in sight; only the detail folds away |

## The proposal

**1. Shown in full**
- the basics: eat, sleep, move, give, take, speak, travel, tend, and work on the land one holds;
- what one is skilled at, always;
- what one did in the last 8 days or so, or does often;
- what one has just met: taught, watched, heard of, considered;
- what one chose to keep.

**2. Shown by name only:** everything else the person could do, a line for each shape: *"make, also: rope, baskets, tallow lights"*. Naming one in `consider`, or simply doing it, brings back its full line. Doing one from its name alone is allowed; a wrong try answers with the full line.

**3. Not shown:** what they do not know of.

**4. `consider`: a free look at the ways of relating to something.** Up to three things a day, answered before the day's work, when the plan can still change; it replaces `look_up`. It takes a thing, an animal, a person, a place or a craft.

| | `attend` | `consider` |
|---|---|---|
| asks | how is it? | what could I do with it? |
| answers with | its state, in detail | acts, as far as this person knows |
| when | next morning | before today's work |

> consider the grey cat: You could leave food for it, wait near where it feeds, or drive it off. It would not let itself be carried. *You have heard that Agnes keeps one that comes to her hand; you do not know how she did it.*

- It tells **only what this person knows or could plainly see.** It is no oracle: a secret craft stays secret, and it never says which act would pay.
- The last line, **what others are known to do with it,** points to whom to ask or watch. That is how niche things are found: through people.
- The more time one has spent with a thing, the more one has to go on. Whether that alone can give a person a new idea belongs to the learning of new things for the first time, to be designed.

## What could go wrong

- **Habit feeding itself.** A list made of what one did lately shows what one does already, and five kinds of work are 80% now. Names staying in sight, and things newly met coming to the top, work against it. To be measured.
- **Weak models may never consider anything.** So the list must keep itself: everything in 1 is worked out, and choosing what to keep is an extra. Otherwise a model's housekeeping is what we compare.
- **Becoming a menu of what to do today.** It is arranged by the person's own past, never by what is useful now.
- **Cost.** The system prompt is cheap while it stays the same. So the standing list changes only every 8 days, and newly met things go in the day's message. `consider` rides on the step `look_up` already uses.
- **Reading a run.** Every act shown, and how, is recorded, so "never knew of it" can be told from "chose not to".

## Checks

The same world with the full list and with this one, strong and weak models: different kinds of act used, new ones taken up after day 16, refusals, food at the end. Keep it only if range does not fall. Expected size: about 40 full lines in place of 125, a guess.

## Alternatives considered

- **Keep everything in full:** nothing missed; but each new system (animals, carts, boats) adds lines for everyone.
- **Hide all but the basics until found:** truest to discovery, and runs would mostly show who explored the interface.
- **The person curates the whole list:** more theirs, but weak models would be left with a bad one.

## Open questions

- Whether to do this ([[QD-33 Whether a person sees in full only the basics and what they are…|QD-33]]). Which acts are the basics, by stage of life.
- How much people should only have heard of at the start: waits for the learning of new things.

## Affects

`engine/iface.py` (`lines`, `familiar`), `core.py`, `run.py` (`look_up`), `knowledge.py`; would amend how [[D5-2 The prompt's interface shows every act a person can take, each with a…|D5-2]] and [[D2-352 Familiarity and the interface|D2-352]] are shown.

## History

- 2 Jan 2027: written from Zach's idea: "maybe the actions they always see is maybe more of a list they can expand and curate themselves alongside their skills levels (and they will always see the things they are highly skilled at)".

## Sources

`docs/review/42_transport/act_list_length.py`, `acts_used.py`; [[D2-350 Every act and every technique a person can take is registered with…|D2-350]] to [[D2-352 Familiarity and the interface|D2-352]], [[D5-2 The prompt's interface shows every act a person can take, each with a…|D5-2]], [[D5-12 A craft's description is one 'what it does' in a version for each…|D5-12]]; [acts_on_animals.md](acts_on_animals.md), [knowledge.md](knowledge.md), [agent_view.md](agent_view.md).
