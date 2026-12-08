---
id: docs/cybertron2/proposals/within_day_wakes.md
kind: proposal
updated: "2026-12-08"
---
# Reacting within the day: what wakes a person, and how a sudden moment is decided

*proposal · discussion (exploration) · `docs/cybertron2/proposals/within_day_wakes.md`*

> reacting within the day: the fuse registry made general (world events, appointments, own watches, stages inside long acts), one gate, one decision form with the day so far, a resumable act; call costs measured


**Status:** discussion, exploration (8 Dec 2026). Nothing decided, nothing built.

**Owner:** arch (thread [[WA-3 Reacting within the day|WA-3]], beside the architecture overhaul [[W-112 Priority thread b|W-112]] and bearing on it: the overhaul's contracts leave room for it, listed in architecture_overhaul.md). Fuse events are 37.4's (conflict/fuse_events.md). Hunts,
herding and timed acts are 37.2's ([[W-94 Timed actions|W-94]], [[L-158 Daily herding as cheaper crop protection|L-158]], [[L-166 Herding for as long as it takes|L-166]]). This proposal gives the seam and leaves those features to their owners.

**Thread:** [[WA-3 Reacting within the day|WA-3]]. It waits on the timeline (proposals/time_of_day.md, [[WA-2 Time within a day as a spine seam|WA-2]]). Moved here on 8 Dec from target.md §23 and §23b,
which keep pointers.

## Summary

Today a person decides once a day. Only the talk waves, the evening, and the night's rare urgent call ask them again.

This proposal lets people react within the day by making the fuse registry general. Each source of a reaction is a situation,
with four kinds of source:
- world events;
- appointments;
- the person's own capped watches;
- stages inside long acts, such as a hunt's encounters.

One gate decides whether a situation calls the model. The call is a continuation of the person's own conversation, in the one
schema. It tells them:
- what they sensed;
- what they have done so far that day;
- how long they have to respond;
- what the situation affords.

It is built after the timeline, and a dry run counts the wakes the gate would give before any wake calls a model.

## The proposal

**What exists: the fuse registry** (fuse.py). Each kind of event is a data row and three registered functions:
- the row gives its sense, who can detect it and with what chance, the fuse (how many acts the woken get), the choices, and what
  happens with no call;
- `SOURCES` says which events happen, `DETECT` who notices, `CHOICES` what each answer does.

Answers set in advance settle most cases without a call:
- travel's `on trouble` and `meeting` (stop or pass by);
- `guard`;
- the standing fallback;
- the book's `do` rules. These act only with units left over, and `seen` reads four fixed signs, so they do not interrupt a plan
  today.

Travel decides itself most of the time, with a call only above thresholds ([[D2-105 Travel decides itself most of the time|D2-105]]; data.py `call`: death, loss, minor).

Its limits: it runs only at night and on the road; its kinds come only from the engine; and it allows one call a night ([[D2-80 Fuse events are rare|D2-80]]).

**1. What may wake someone: four sources and one gate.**
- **The world:** events of the engine's kinds: a raid, fire, a beast in the fold, a stranger arriving, a meeting on the road.
- **Appointments the person made:** a meeting at an hour, being at the ford at midday. These are scheduled turns for whoever is
  there, not interruptions.
- **Watches the person set:** "if the trader comes", "if the cows break out".
  - A watch may name only a sign the person could sense where they will be (the senses guide's vocabulary).
  - It is capped at a few.
  - It costs something: a lookout by day spends units (`guard`, [[D2-320 Crop protection stays as it is for now|D2-320]]), and a watch kept while working detects at a lower chance.
- **Stages inside long acts:** a hunt's encounters already fall at times inside its search (wild.py, `hunt`), and a road has its
  stretches.
- **The gate:** a call comes only if the sign is detected, and either the stakes pass the floor (death or loss, as [[D2-105 Travel decides itself most of the time|D2-105]]) or it
  matches the person's own watch, and no answer set in advance covers it. Otherwise that answer, or the default, acts, and the
  person hears of it in the evening.
- **Who decides:** both, in layers. The engine sets the floor; the person sets everything above it. Choosing what to attend to is a
  real choice.

**2. How a sudden moment is decided: the same way, in a different situation.**
- **The same decision:** the same mind, the same conversation and the same schema ([[D2-84 The urgent call continues the agent's own conversation|D2-84]]). A new schema would restart the
  conversation at the price of a start.
- **The situation differs in three things,** all data on the event's row:
  - **what is sensed:** signs, not the truth ("a crash at the fold", not "wolves");
  - **the time to respond:** the acts that fit before it settles (the fuse; by day, in units or parts of one);
  - **what is afforded:** the event's choices, and the ordinary verbs that fit the place and the time left.
- **The day so far** (Zach, 8 Dec: "They should also be told what they have already done that day so they know the context for
  what is happening right now"):
  - **Why it is needed:** the conversation holds the morning's plan, but the results of the day's acts reach a person only in the
    evening ([[L-176 Noticing in parts of the day, so what is seen at mid-morning can…|L-176]]), so a wake at midday would not know what happened that morning.
  - **What it carries:** the acts done so far with their results; what was refused; the units spent and left; what they hold now;
    where they are and who is near; the signs seen so far.
  - **What it avoids:** the evening message then gives only what came after the wake, so nothing is told twice.
  - **A test case:** the same block is what noticing within the day ([[L-176 Noticing in parts of the day, so what is seen at mid-morning can…|L-176]]) needs, so it serves both.
- **Afterwards,** the rest of the day continues as planned, or is replanned from the units left.
- **Interruption.** By night the day's work is done; by day a wake lands inside a plan. The grain is the unit (2 hours), which acts
  already count:
  - the act in progress finishes its unit, or stops with the units spent kept;
  - whether its product divides pro rata is a question per verb.
- **Talk inside a wake** happens only if the time allows. The `alarm` choice is itself an event that others detect.
- **Two people woken by one event share one wave** ([[D2-82 Overlapping events, a simple rule for now|D2-82]]), a rule flagged as provisional ([[Q-19 Overlapping fuse events in more depth|Q-19]], [[L-6 Overlapping fuse events in depth|L-6]]).

**3. Four cases.**

| | Attacked by day | A meeting | Looking out for something | On a hunt |
|---|---|---|---|---|
| Source | the world: a raid | an appointment (`meet` with a time and a place; today a meeting is called for the start of tomorrow) | the person's watch, or a lookout | the hunt's encounters, each at its time in the search |
| Who notices | those near at that hour, by sight or sound; a watcher more surely | those who come | the watcher; a lookout more surely than someone working | the hunters still out at that time |
| Time to respond | short: the fuse, set by the building or the open | the meeting's length (talk waves; the road's meeting has 3) | depends on what is seen | the encounter |
| Answered without a call by | `guard`; a household rule ("defend the fold") | none: a meeting is a call by nature, but only for those there | a `do` rule with `seen` ("when the run is seen, fish") | choices made at the start: what to look for, how far, and (new) "follow a wounded beast", "turn back at dusk" |
| A call when | detected, and the stakes pass the floor | always, for those there | the watch matches and no rule covers it | a dangerous beast ([[D2-193 Dangerous kinds can wound or kill the hunter|D2-193]]) or another party |
| The menu | defend, flee, hand over, alarm; move, take | tell, say, offers; then back to the plan | the plan's verbs, and what the sign makes possible | press on, give way, share, call others |

**4. The pieces:**
1. **One registry of situations:** the fuse registry made general, with the four sources above.
2. **Events on the timeline** ([[WA-2 Time within a day as a spine seam|WA-2]]), so detection reads who was near at the time.
3. **One gate.**
4. **One decision form:** a continuation in the one schema, with the menu, the situation and the day so far in the message. An
   event's choice names join the schema's list for everyone, as fuse choices do now (prompt.py, the actions' `do` list).
5. **A resumable act:** an act can stop at a unit boundary or an encounter, wait for a call, and then resume or end.

Pieces 1 to 4 generalise code that exists. Piece 5 is new and the hardest. The hunt shows it: its encounters are settled by rule
inside one function, and a decision there needs the hunt to keep its state across a call.

**5. Order:**
1. the timeline ([[WA-2 Time within a day as a spine seam|WA-2]]);
2. events at times, with detection by who was near;
3. the gate, with answers set in advance and no wakes yet;
4. a dry run that counts the wakes the gate would have given, with no model call;
5. then wakes, as an arm against the null.

## Why

Something seen at mid-morning cannot change that day ([[L-176 Noticing in parts of the day, so what is seen at mid-morning can…|L-176]]), and the night's call is the only reaction allowed. A raid by day, a
meeting at an hour, a lookout and a choice on a hunt all need the same thing: a situation, a gate and a decision.

**What a call costs** (measured from water_runs_models_r1's journal at list prices; script docs/review/41_architecture/wake_cost.py):

| Opus 5.5, median per call | read from cache | written | output | cost |
|---|---|---|---|---|
| a conversation's first call | 0 to 8k | 27k | 830 | $0.25 |
| a talk call, continued (the nearest thing to a wake) | 33k | 1.1k | 540 | $0.027 |
| the evening's meeting call | | | | $0.096 (30 calls) |

- **An agent-day** costs $0.26 at 3.8 calls. Conversation starts are two thirds of the cost.
- **With restarts counted,** talk calls average $0.05.
- **Re-reading the conversation from the cache is the cheap part:** $0.0067 for 33k tokens. The rest is writing the new message
  at the 1-hour rate and the reply with its thinking.
- **A lean wake** (a 5-minute cache, a short menu) is estimated at about $0.018: about 7% of an agent-day. This is not measured.
- **What sets the bill** is how often people are woken. Run D woke everyone who heard anything and doubled its calls ([[D4-31 Private messages are rationed as in cybertron 1|D4-31]]).
- **The other limits:**
  - a wake step is a barrier: a talk step takes 98 seconds at the median, against about 8 minutes for a whole day;
  - the one schema;
  - Zach's rule that urgent calls are rare ([[D2-80 Fuse events are rare|D2-80]]: "They shouldn't be that common"), which frequent wakes reopen.

## Alternatives considered

- **No wakes; answers set in advance only.** This is the cheapest option, and the first tier here, but a situation nobody foresaw
  gets only a default.
- **Wake on every change sensed.** This is run D's fault: cost multiplies, and minds are asked about trivia.
- **A different decision procedure for crises** (a short separate prompt). [[D2-84 The urgent call continues the agent's own conversation|D2-84]] rejected this: "otherwise it's not really the same
  agent".
- **Engine-chosen interest** (the engine guesses what a person would want to know). This puts choices in the person's mouth; the
  senses guide rules it out.

## Open questions

1. Whether reacting within the day goes into the target as a use of the time seam, with wakes gated and capped. This reopens
   [[D2-80 Fuse events are rare|D2-80]] ([[QA-22 Whether reacting within the day goes into the target as the third use…|QA-22]]).
2. Whether it is designed this way: the general registry, the gate, the decision form, the dry run first ([[QA-23 Whether reacting within the day is designed as the fuse registry made…|QA-23]]).
3. Whether people set their own watches. No published run has the rules grammar (built 23 Nov; the latest export is 20 Nov), so it
   is not known whether models write conditions. In water_runs_models_r1 the road's answers in advance were set in 15 of about
   2,100 day replies, and note-writing proved a model trait (38_memory_use.md). Measure before relying on watches.
4. The cap per person-day, and the stakes floor by day.
5. Which acts divide when interrupted, and how their product is counted.
6. Overlapping wakes beyond [[D2-82 Overlapping events, a simple rule for now|D2-82]]'s simple rule ([[Q-19 Overlapping fuse events in more depth|Q-19]], [[L-6 Overlapping fuse events in depth|L-6]]).
7. Whether the per-message effort setting (a beta on Opus 5.5) is reachable on the CLI path, to cut a wake's thinking.
8. Gatherings, whose events need to carry who was present (target.md §21). Carried here by the overhaul's §14 (8 Dec comparison).
   Wakes run on the scheduler ([[DA-16 Time within the day runs on a more general scheduler with clear…|DA-16]]).

## Affects

Spec, if decided: conflict/fuse_events.md (37.4's: the registry beyond night and road), information/prompts.md (the wake's
message and the day so far), core/round.md (wake steps), and the hunt and timed acts (37.2's).

## History

- **8 Dec 2026:** explored as target.md §23. Zach asked: "if everything is cached, and is adding on to cached texts between the
  rewrites, shouldn't it be possible for a new model call to be pretty cheap if each is smaller?" Costs were measured from a
  recorded run, and the three tiers proposed. Ask [[QA-22 Whether reacting within the day goes into the target as the third use…|QA-22]].
- **8 Dec 2026:** corrected after Zach: "it is rereading the conversation from the cache, which shouldn't be too expensive?" The
  re-read is the cheap part. The lean wake was estimated.
- **8 Dec 2026:** extended as target.md §23b. Zach asked who sets the triggers, whether a sudden moment is decided differently, and
  how an attack, a meeting, a lookout and a hunt would work. Also corrected: book rules do not interrupt a plan today. Ask [[QA-23 Whether reacting within the day is designed as the fuse registry made…|QA-23]].
- **8 Dec 2026:** moved into this file, with its own sub-thread [[WA-3 Reacting within the day|WA-3]], after Zach asked that the work be recorded as sub-threads
  with the proper tooling. Added the day so far, at his point that the woken should be told what they have already done that day.

- **8 Dec 2026:** moved beside the overhaul rather than under it, at Zach's view that it is "next to it, but kinda its own
  thing". The core mechanisms it depends on are listed in architecture_overhaul.md, "What the overhaul leaves room for".
- **8 Dec 2026 (an outside review, checked: docs/review/41_architecture/review_8dec.md):**
  - **A schema change restarts the conversation, now measured:** in water_runs_models_r1, of about 3,200 calls after the day's
    first, the schema changed on 149 (5%), and 146 of those started a new conversation. All 4 urgent calls with a changed schema
    started cold.
  - **So the schema must be held fixed for the day.** The schema varies with place and with the people known (`verb_here`,
    `_known`), not only with the act. Fuse choices are already in every schema.
  - **Wakes in one unit share a barrier,** so a day has at most as many barriers as units with a wake. That is still a cost.
  - **The resumable act** enters no contract until a first one is built.
- **8 Dec 2026 (the review's second part, review_8dec.md part 2):**
  - **One episode runner, proposed by the review.** The engine already runs mid-day calls four ways: `talk`, `meeting_step`,
    `evening_step` and `fuse_calls` (run.py:288, :510, :600, :727). Wakes, forays ([[W-12 Forays trips out into the land and back, with what is found and told|W-12]]) and councils or trials ([[W-86 Households generalised into institutions and laws|W-86]]) would add
    more. All share one shape: participants, what each knows (the day so far), the choices allowed, a cap on calls and barriers, a
    journaled transcript, and a bot mode for dry runs. The decision form here should be written as that runner's first user, not a
    fifth loop. Nothing is built before the stored replays ([[OA-1 Build the migration's safety net now, as test code only|OA-1]]).
  - **Restarts, measured by cause (restart_cause.py).** Changes in what one person knows restart 9 to 12% of the cost. Stopped
    and resumed runs restart 18 to 29%, often under new code. A schema held for a whole stretch is ask [[QA-28 Whether the reply schema is held fixed for a whole stretch|QA-28]].

## Sources

target.md §23, §23b; wake_cost.py; restart_cause.py; fuse.py; data.py (FUSE, ROADS `call`); prompt.py (the urgent call, the actions' `do` list);
wild.py (`hunt`); book.py; roads.py; 14_cybertron1_comparison.md; 38_memory_use.md; 78_runs_models_days0_7.md; [[D2-80 Fuse events are rare|D2-80]] to [[D2-84 The urgent call continues the agent's own conversation|D2-84]],
[[D2-105 Travel decides itself most of the time|D2-105]], [[D2-193 Dangerous kinds can wound or kill the hunter|D2-193]], [[D2-320 Crop protection stays as it is for now|D2-320]], [[D4-31 Private messages are rationed as in cybertron 1|D4-31]], [[L-176 Noticing in parts of the day, so what is seen at mid-morning can…|L-176]], [[Q-19 Overlapping fuse events in more depth|Q-19]], [[W-94 Timed actions|W-94]].
