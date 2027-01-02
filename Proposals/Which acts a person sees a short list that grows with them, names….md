---
id: docs/cybertron2/proposals/acts_shown.md
kind: proposal
updated: "2027-01-02"
---
# Which acts a person sees: a short list that grows with them, names for the rest, and a free "consider"

*proposal · discussion · `docs/cybertron2/proposals/acts_shown.md`*

> which acts a person sees: basics, skilled, recent and newly met in full, names for the rest; a free "consider"


**Status:** discussion (ask: [[QD-33 Whether acts come to mind by one general rule|QD-33]]). Design only.
**Owner:** agent-D (author); the interface and prompt are 37.2's and 37.4's. **Thread:** [[WD-3 Cats and dogs|WD-3]] (raised there; it reaches every act).

## Summary

Zach's idea (2 Jan): show in full the basics, what a person is skilled at, uses often or has lately met; let acts come to mind naturally, or by thinking about a thing or an aim; keep them in view till memory is next rewritten, when some can be pinned. So the list grows with each person. Recommended, with one guard: **hide the detail, never the fact that an act exists, unless the person truly does not know of it.** Otherwise a run measures who opened the menu.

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

No mechanic has its own condition for when its acts are shown. **One rule for all: an act comes to mind when a person meets what it acts on, sees it done, hears of it, or thinks about it. It then stays in view until their memory is next rewritten.**

### How an act comes to mind by itself

Every act's row must already say what it acts on and what it is for ([[D2-350 Every act and every technique a person can take is registered with…|D2-350]], [[D5-14 A craft's description says why and when a person would reach for it|D5-14]]). Nothing more is needed:

| What happens | What comes to mind |
|---|---|
| they meet a thing: a stray dog, a full river, a broken cart | acts that take that kind of thing |
| they see someone do it, or are told or read of it | that act |
| they try something that does not work | the act they were reaching for |

- It uses the one noticing rule: what a person did not notice brings nothing to mind.
- **Only what is new, changed or looked at closely counts,** and at most about three acts a day, or a walk down the street would bring up everything.
- It goes in the day's message beside what caused it: *"A thin dog lies by the woodshed. (You could: feed, lead, drive off.)"*
- A new animal, cart or boat works the day it is added, with no condition to write or forget.
- **A need does not bring acts to mind by itself.** "You are hungry: you could slaughter the ox" is advice, and would steer everyone alike. Needs are for thinking on purpose.

### Thinking on purpose: `consider`

Free, up to three a day, answered before the day's work, while the plan can still change. It replaces `look_up`. It takes **a thing in the world one could act on anyway** (Zach, 2 Jan), with a thought in one's own words if wanted; how the words are matched, and how new ideas come, is [new_ideas.md](new_ideas.md).

> consider the grey cat: You could leave food for it, wait near where it feeds, or drive it off. *Agnes keeps one that comes to her hand; you do not know how she did it.*

> consider the herd, "keep wolves off": a fence; someone to guard it at night; a dog left with it. *You have heard of dogs raised for this; you do not know how.*

- `attend` asks how a thing **is**, and answers next morning. `consider` asks what one **could do**, and answers before work.
- It tells only what this person knows or has heard of, and never says which would pay.
- Acts with no thing to start from (meet, found a household) are kept in sight by their names.
- The free `look_up` there is now is in 0.1 to 0.3% of replies, so nothing essential may depend on considering.

### What is in view

A person's calls form one conversation of about three days; then they rewrite their memory and it starts afresh. What came to mind stays readable until then without any list being kept.

**At each rewriting** the standing list is made again:

| In full | In by |
|---|---|
| the basics | always |
| what they are highly skilled at | always |
| what they do most often | worked out |
| what they **pinned** | chosen while rewriting memory, from what came to mind in those days; about 8 places |

**By name only:** every other act they could do, a line for each shape (*"make, also: rope, baskets, tallow lights"*). Using a name brings back its full line. This is the safety net: if nothing triggered an act, its name is still there.

**Not shown:** what they do not know of.

## What could go wrong

- **Habit feeding itself.** A list made of what one did lately shows what one does already, and five kinds of work are 80% now. Names staying in sight, and things newly met coming to the top, work against it. To be measured.
- **Weak models may never consider anything.** So acts come to mind by themselves and the most used stay; considering and pinning are extras. Otherwise a model's housekeeping is what we compare.
- **Becoming a menu of what to do today.** Naming acts beside a thing nudges people toward that thing. Hence few, only when something is new, and never ranked. Compare runs with the triggers off.
- **Three days is short.** A thing met once and not pinned falls back to a name; met again, it comes back.
- **Cost.** The system prompt is cheap while it stays the same. It is already fixed for each three-day conversation, so a list made again at the rewriting costs nothing more; what comes to mind goes in the day's message. `consider` rides on the step `look_up` already uses.
- **Reading a run.** Every act shown, and how, is recorded, so "never knew of it" can be told from "chose not to".

## Checks

The same world with the full list and with this one, strong and weak models: different kinds of act used, new ones taken up after day 16, refusals, food at the end. Keep it only if range does not fall. Expected size: about 40 full lines in place of 125, a guess.

## Alternatives considered

- **A condition for each mechanic** (animal acts for those who know of animals), as first written in acts_on_animals.md: each must be thought of, and misses odd cases: someone who finds a stray but keeps no animals. Zach, 2 Jan, against it.
- **Keep everything in full:** nothing missed; but each new system (animals, carts, boats) adds lines for everyone.
- **Hide all but the basics until found:** truest to discovery, and runs would mostly show who explored the interface.
- **The person curates the whole list:** more theirs, but weak models would be left with a bad one.

## Open questions

- Whether to do this ([[QD-33 Whether acts come to mind by one general rule|QD-33]]). Which acts are the basics, by stage of life.
- How much people should only have heard of at the start: waits for the learning of new things.

## Affects

`engine/iface.py` (`lines`, `familiar`), `core.py`, `run.py` (`look_up`), `knowledge.py`; would amend how [[D5-2 The prompt's interface shows every act a person can take, each with a…|D5-2]] and [[D2-352 Familiarity and the interface|D2-352]] are shown.

## History

- 2 Jan 2027, later: one rule of exposure in place of conditions by mechanic; `consider` takes a thing, with a thought; kept until memory is rewritten, with pins then; after Zach: "things that trigger naturally the thought of actions, or could think purposefully about actions, plus they see all actions they've been exposed to since last memory reset and can pin some".
- 2 Jan 2027: written from Zach's idea: "maybe the actions they always see is maybe more of a list they can expand and curate themselves alongside their skills levels (and they will always see the things they are highly skilled at)".

## Sources

`docs/review/42_transport/act_list_length.py`, `acts_used.py`; [[D2-350 Every act and every technique a person can take is registered with…|D2-350]] to [[D2-352 Familiarity and the interface|D2-352]], [[D5-2 The prompt's interface shows every act a person can take, each with a…|D5-2]], [[D5-12 A craft's description is one 'what it does' in a version for each…|D5-12]]; [acts_on_animals.md](acts_on_animals.md), [knowledge.md](knowledge.md), [agent_view.md](agent_view.md).
