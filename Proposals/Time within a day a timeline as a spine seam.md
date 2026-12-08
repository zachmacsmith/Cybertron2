---
id: docs/cybertron2/proposals/time_of_day.md
kind: proposal
updated: "2026-12-08"
---
# Time within a day: a timeline as a spine seam

*proposal · partly accepted: DA-7 · `docs/cybertron2/proposals/time_of_day.md`*

> the day as a timeline: named parts that move with daylight, acts carrying their spans, the work step ordered by start, events carrying their time, one optional `when` for nine one-off timings; a per-place season and daylight query


**Status:** partly accepted: [[DA-7 Within a day|DA-7]] (8 Dec 2026): plans as an order with anchors, sleep as a quantity, chosen durations, effort by
intensity class. [[DA-16 Time within the day runs on a more general scheduler with clear…|DA-16]] (8 Dec): time within the day on a general scheduler with clear borders, the day's existing steps moved into it. Whether every act and event carries a time is still in discussion ([[QA-20 Whether time within a day goes into the target and its build order as…|QA-20]], [[QA-25 Whether the timeline is always on in one engine|QA-25]]), and the per-place calendar too ([[QA-21 Whether new code reads the season and daylight through a per-place…|QA-21]]). Nothing built.

**Owner:** arch (thread [[WA-2 Time within a day as a spine seam|WA-2]], beside the architecture overhaul [[W-112 Priority thread b|W-112]] and bearing on it: the overhaul's contracts leave room for it, listed in architecture_overhaul.md). The timed-action features that would build on it are 37.2's
with 37.4 (timed actions [[W-94 Timed actions|W-94]], benched; one system for night and dawn acts [[L-102 Acting at different times of the day, as one general system|L-102]]). The kernel and the work step are 37.4's, named
on any merge ([[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|DA-4]]).

**Thread:** [[WA-2 Time within a day as a spine seam|WA-2]]. Moved here on 8 Dec from target.md §22 (docs/review/41_architecture/target.md), which keeps a pointer.

## Summary

A day is the engine's tick. Acts are ordered by their place in each plan, not by the hour, and events carry a day but no time.
This proposal makes the day a timeline:
- named parts of the day as rows that move with the season's daylight;
- every act carrying its span, derived from the units it spends;
- the work step ordering acts by their start;
- events carrying their time;
- one optional `when` on an act, replacing nine one-off timings.

It adds a cheap rule for space: new code reads the season and daylight from the place, not from the world's one calendar.

## The proposal

**The test for a seam now rather than later.** An aspect belongs in the spine now if it changes the shape of something every
feature touches: the tick, the event record, the act's contract, the location model, the identity of things. Anything else is a
feature, built when a research question needs it. Time within a day passes this test; it is a promotion of nine one-off timings
([[L-102 Acting at different times of the day, as one general system|L-102]]: "one system for every night or dawn act now handled one by one").

**What exists.**
- A unit of work is 2 real hours: 7 a day in summer, 6 in autumn, 5 in winter ([[D2-275 A unit of work is 2 hours|D2-275]]).
- Days are real, and only the year and a life are compressed ([[D2-273 Three clocks, each system on one|D2-273]]). So a time of day is a real hour, and a season's daylight is
  real.
- The work loop already counts each person's units as it goes (`used[n]`, run.py, the work step). So each act's start and end can
  be derived now, with no new input.

**The nine one-off timings:**
1. a watch by day or by night (`guard`, `when`: night | day; [[D2-21 The watch|D2-21]], [[D2-320 Crop protection stays as it is for now|D2-320]]);
2. setting off in the morning, as the day's first act (`travel_morning`; [[D4-67 Setting off in the morning or at nightfall|D4-67]]);
3. arriving at midday with half the day's units (world.py; [[D4-67 Setting off in the morning or at nightfall|D4-67]]);
4. setting off at nightfall ([[D4-8 Arrive, then decide|D4-8]]);
5. evening acts, such as calling a meeting (`when`: evening; [[D4-65 An evening at the hearth, and one wave of answers|D4-65]], [[D4-66 The evening settles the night|D4-66]]);
6. children's standing order (`when`: children; [[D2-148 A child's menial work is set by the household head's standing order|D2-148]]);
7. the night's urgent calls (the fuse sub-step; [[D2-80 Fuse events are rare|D2-80]] to [[D2-84 The urgent call continues the agent's own conversation|D2-84]]);
8. pushing on past the day's units, and tiredness the next day (`overwork`; labour.py);
9. gear set for so many nights ([[D2-310 Lives counted in nights|D2-310]]).

**Where the day's order is wrong today.**
- The interleave is by act index, not hour: each person's first act, then each one's second, in a shuffled order. Contested stocks
  go by list position.
- A theft is seen by anyone at the node that day, at a chance by where they were (settle.py, `settle_thefts`), not by who was near
  when it happened.
- The day's sights arrive only in the evening (sign_timing.md gap 1; [[L-176 Noticing in parts of the day, so what is seen at mid-morning can…|L-176]]). Something seen at mid-morning cannot change that
  day's acts.

**The seam:**
1. **The day is a timeline:** dawn, the working units (2 hours each, as many as the season gives), dusk, evening, night. The named
   parts (dawn, morning, midday, afternoon, dusk, evening, night) are rows: ranges over the timeline that move with daylight.
2. **Every act carries its span** on the person's timeline, derived from the units spent. No new input is asked of anyone.
3. **The work step orders acts by their start,** with ties broken by the day's shuffled order, not by index.
4. **Every event carries its time in the day** as well as its day.
5. **An act may name a part of the day or an order** ("at midday", "after the meal", "at dusk"). An act naming none is placed in
   order, as now. A specific hour is given only where an act needs one. The nine one-off timings become rows of this one `when`.

**Space: one cheap rule.** The graph of places scales, but three assumptions are global: one calendar for the whole world
(`World.calendar`, read 47 times in 17 files), weather fields drawn on a plane (climate.py), and one regional weather machinery
per world. New code asks a place for its season and daylight, and the timeline's daylight row takes the place. The 47 existing
reads move when their modules are touched. Nothing is built.

### How time and acts fit together, and time's levels (8 Dec)

Zach: "So how will time now work and how will actions relate to this? Does time work at different levels of potential
abstraction?"

**Time already has levels: three clocks** ([[D2-273 Three clocks, each system on one|D2-273]]; clocks.py, where every rate names its clock and a test fails on one that does
not):
- **the day**, real: work in hours, food eaten a night, walking and travel;
- **the year**, compressed: 32 days, seasons of 8, real durations at about 1/11. It covers growth, harvests, the wild's production,
  how long goods keep, and processes of real days or weeks;
- **a life**, compressed to the world's lifespan: ageing, learning and practice.

The timeline adds one level below the day, and gives names to levels that already work in practice.

| Level | Its grain | What runs at it | Who decides at it |
|---|---|---|---|
| a moment | an act inside a fuse, counted, not timed | a raid's defence, a hunt's encounter | the woken person ([[WA-3 Reacting within the day|WA-3]]) |
| the unit | 2 real hours; 5 to 7 a day by season ([[D2-275 A unit of work is 2 hours|D2-275]]) | work: acts take whole units | the day's plan |
| the part of the day | named ranges of units that move with daylight | `when`: a meeting at midday, a watch at night, setting off at dawn | the day's plan, by naming one |
| the day | the tick | meals, the night's processes, decisions, delivery | the morning call; the evening |
| the stretch | several days (3 by default) | a person's conversation and memory ([[D4-27 Conversation memory|D4-27]]); a journey, a stretch of road a day | memory |
| the year | 32 days, compressed | land, crops, the wild, keeping | standing rules (the book) |
| a life | the lifespan, compressed | ageing, learning | |

- **Each level is used only where the state has that resolution.** A crop grows by its share of the year whatever the hour, and an
  act within a unit has no minute. This is Zach's "specificity only when wanted": an act names a finer level only when it needs one.
- **Decisions have the same levels.** A standing rule holds until it is changed; a conversation holds for a stretch; a plan for a
  day; a wake for a moment. Each level of decision answers at its own grain, and a finer one is called only when a coarser one did
  not cover what happened ([[WA-3 Reacting within the day|WA-3]]'s gate).

**How acts relate to the timeline:**
1. **An act takes whole units, as now.** Its span is from the units the person has spent before it to that plus its own units.
   Nothing new is asked of the mind.
2. **The work step walks the timeline unit by unit.** Every act that starts in unit k runs, in the day's shuffled order, before any
   act that starts in k+1. An act of several units starts in its first unit; what it does inside (a hunt's encounters, which already
   fall at times in its search) maps onto its span.
3. **An act may name a part of the day** (`when`: "at midday", "at dusk") or an order ("after the meal"). Acts naming nothing fill
   in order from dawn, as now. An act whose part has passed, or that does not fit before it, is refused with a reason.
4. **Events carry the unit they happened in,** so "who was near" is "whose span at that place covered that unit".
5. **Travel stays a day a stretch.** A traveller's day on the road takes its units, and setting off or arriving part-way through a
   day ([[D4-67 Setting off in the morning or at nightfall|D4-67]]) becomes a start or an end on the timeline instead of a special case.
6. **Processes keep their clocks.** Hours-long ones, such as a fire's burning or baking, could finish within the day at their
   unit. Processes of days or weeks stay on the year clock.
7. **The night is the timeline's last part.** Night work, watches by night and the night's urgent calls fall in it, rather than in
   separate phases.

**What compression does not touch.** Days and hours are real, so the timeline needs no conversion. The known distortion is between
levels, and it already exists: a field is reaped in real hours, but the crop grew in compressed time. [[D2-273 Three clocks, each system on one|D2-273]] accepted this. The
timeline adds nothing to it.

**One engine, not a timeline per world.** In a world that never names a time, the timeline only orders acts by start. That still
changes contested draws and who sees what, which is why steps 3 and 4 wait for the stored replays. Resolution is chosen by the act,
not the world. The alternative, the timeline as a world option, would keep two orderings alive in the engine, the parallel-system
fault the overhaul exists to remove.

**Open within this:**
- Two acts starting in the same unit still go by the shuffled order: an arbitrary tie, kept on purpose, since finer than 2 hours
  is a resolution nothing holds.
- Whether contested stocks are drawn at an act's start or across its span.
- How a part of the day is shown in prompts.

### Planning hours, waking hours and sleep, durations, and effort apart from time (8 Dec)

Zach: "And so now each act they should be able to plan exactly which hours to do which things, or just the order and when to do
fills things, and then also allowed to do things specifically at dawn or night from this which would take sleep. Anything that is
about guarding etc then can always say how long they spend time at a place. I guess maybe time and effort should be decoupled?
Right now they are the same thing?"

**What exists** (labour.py, PHYSICS["labour"]):
- **Every unit worked adds the same food to the night's need** (`work_food` 0.04), whatever the act: reaping, felling, or a day
  on guard.
- **Pushing on past the day's units** (`overwork`, up to 2) costs double food, and takes a unit off tomorrow for each.
- **A night on watch** costs 0.3 food and takes 2 units off tomorrow: its sleep given up ([[D2-21 The watch|D2-21]]).
- **The walk** costs a tenth of a unit a leg past the first two.
- **Rest** costs nothing, and units a plan leaves are rest.

So a unit is both a time and a fixed effort. Sleep exists only as these two special cases.

**1. Planning: the order by default, with anchors, not every hour.**
- **A plan stays an ordered list of acts.** An act may anchor itself to a part of the day or a unit ("at dawn", "at midday",
  "from dusk"), and the rest fill around the anchors in order.
- **Hours for every act are not asked for.** Writing a time on six acts adds prompt and reply for nothing the world holds, and
  invites contradictions the engine must then refuse.
- **The schedule the engine computed is shown back:** in the day so far, if woken ([[WA-3 Reacting within the day|WA-3]]), and in the evening. The person sees when
  each thing happened.

**2. Waking hours, with sleep as a quantity.** The day's units become the hours one is awake:
- the daylight units (5 to 7 by season) are the default;
- dawn, evening and night units can be used too, but each is taken from the night's sleep;
- sleep short of the night's need leaves a debt, paid in tiredness: fewer or weaker units tomorrow.
- This one rule replaces three: overwork, the watcher's lost night, and setting off at nightfall.
- **Light becomes an affordance of the act's row.** Reaping or building needs light, or is slower or refused by night. Watching,
  travelling ([[D4-8 Arrive, then decide|D4-8]]), talking, and fishing an eel run, which comes on dark nights ([[D2-204 People answer the wild by general methods, not a technique per kind|D2-204]]), do not.

**3. Time at a place: a chosen duration.** Each act has either a duration of its own or a chosen one:
- **Its own:** from its row (a technique's units, a batch's process).
- **Chosen, for open-ended acts:** guarding, watching, waiting, herding ([[L-166 Herding for as long as it takes|L-166]]), tending, meeting, foraging. These take "for N
  units" or "until" a part of the day ("until dusk", "through the night").
- **Chosen durations are bounded** by the waking hours and the sleep they would cost.
- `guard`'s `units` by day ([[D2-320 Crop protection stays as it is for now|D2-320]]) is the first case of this, and becomes the general one.

**4. Time and effort apart.** Time is what fits in a day; effort is what it costs the body.
- **Each act's row declares an intensity:** rest, light (watching, waiting, talking), moderate (herding, tending, walking) or heavy
  (reaping, felling, ploughing, carrying).
- **The night's food need** is the sum of intensity times units, not units alone.
- **Tiredness** comes from heavy effort and from lost sleep.
- **Calibration stays the same on average:** the classes are scaled so a typical day costs what `work_food` costs now, so the food
  balance holds.
- **This is where fatigue, rest and health start** ([[W-87 Health, fatigue and illness|W-87]], [[L-157 Rest days, with health, fatigue and illness|L-157]]), and it is 37.2's with the economy's calibration (37.4 engine,
  37.2 economy).
- **Attention is not made a third dimension now.** A watch kept while working is a lower detection chance ([[WA-3 Reacting within the day|WA-3]]), not a resource.

**Costs and risks.**
- About 160 technique rows (and the verbs) need an intensity. Doing it by class through tags, with exceptions only where they matter, keeps that
  small.
- Food balance in existing worlds moves wherever the class mix of a day differs from the mean. This is a calibration change, read
  against a run.
- Sleep as a quantity adds a state per person, a debt that carries over. It is small, but it is new state.

## Why

- **Contested draws and witnesses are wrong today:** a stock goes to whoever is earlier in a list, and a theft is seen by people
  who were elsewhere at the time.
- **Nothing seen during the day can change that day.**
- **Nine features each carry their own timing.** A tenth (herding for as long as it takes, a meeting at an hour, night work) would
  add another.
- **What it makes possible later** (the features, [[W-94 Timed actions|W-94]] and [[L-102 Acting at different times of the day, as one general system|L-102]]):
  - being somewhere at the same time;
  - first come at a scarce stock;
  - a meeting at an hour;
  - noticing within the day, with standing rules reacting at once;
  - night work;
  - herding for as long as it takes ([[L-166 Herding for as long as it takes|L-166]]);
  - fatigue, sleep and rest ([[W-87 Health, fatigue and illness|W-87]], [[L-157 Rest days, with health, fatigue and illness|L-157]]);
  - contagion by who was near whom ([[L-9 Disease (mortality, the sick, immunity, nursing, a healer)|L-9]]).
- **Reacting within the day** (proposals/within_day_wakes.md, [[WA-3 Reacting within the day|WA-3]]) is built on it.

## Alternatives considered

- **Keep the day as the tick and add timings one by one.** This is what exists. It is cheaper now, but each new timing is another
  one-off, and the three faults above stay.
- **A clock in minutes for every act.** This is finer than any question needs, and it would ask the minds for times they have no
  reason to give. The named parts and the 2-hour unit are the resolution the state has.
- **A full event scheduler (a priority queue of timed events).** Rejected here at first as more general than the work step needs;
  adopted by [[DA-16 Time within the day runs on a more general scheduler with clear…|DA-16]] (8 Dec): a scheduler with clear borders, the day's existing steps moved into it as events.

## Open questions

1. Whether the seam goes into the target and its build order, as a build proposal after the stored replays ([[OA-1 Build the migration's safety net now, as test code only|OA-1]]), with the
   features left to their owners ([[QA-20 Whether time within a day goes into the target and its build order as…|QA-20]]).
2. Whether new code reads the season and daylight through a per-place query ([[QA-21 Whether new code reads the season and daylight through a per-place…|QA-21]]).
3. Steps 3 and 4 change outcomes (contested draws, who sees what). Do old runs replay under them, or stop at a recorded commit
   (the replay policy, [[QA-3 The replay policy|QA-3]])?
4. How a part of the day is shown in prompts: only where a result quotes a time, or in the day's frame as well?

## Affects

Spec, if decided: core/round.md (the work step), world (the event record), the information area (when signs reach people), and the
timed acts of conflict/fuse_events.md and the road. Code: run.py's work step, the journal's event record, verbs' `when` fields.

## History

- 8 Dec 2026: accepted in part: [[DA-16 Time within the day runs on a more general scheduler with clear…|DA-16]] (Time within the day runs on a more general scheduler with clear borders, so it c).
- 8 Dec 2026: accepted in part: [[DA-7 Within a day|DA-7]] (Within a day: a plan is an order of acts with optional anchors (a part of the da).
- **8 Dec 2026:** explored as target.md §22, from Zach's question: "should we switch to have times of a days and support doing
  things at certain times, with specificity only when wanted otherwise just higher level abstractions like morning, afternoon
  etc". Asks [[QA-20 Whether time within a day goes into the target and its build order as…|QA-20]] and [[QA-21 Whether new code reads the season and daylight through a per-place…|QA-21]].
- **8 Dec 2026:** moved into this file, with its own sub-thread [[WA-2 Time within a day as a spine seam|WA-2]] under [[W-112 Priority thread b|W-112]], after Zach asked that the work be recorded as
  sub-threads with the proper tooling rather than as sections of one long note. Nothing in the substance changed.

- **8 Dec 2026:** moved beside the overhaul rather than under it, at Zach's view that it is "next to it, but kinda its own
  thing". The core mechanisms it depends on are listed in architecture_overhaul.md, "What the overhaul leaves room for".
- **8 Dec 2026:** added how acts fit the timeline, and time's levels, at Zach's question "how will actions relate to this? Does
  time work at different levels of potential abstraction?": seven levels, from a moment to a life, each used only where the state
  has that resolution; decisions at the same levels; one engine with the timeline always on. Ask [[QA-25 Whether the timeline is always on in one engine|QA-25]].
- **8 Dec 2026:** added planning by order with anchors, waking hours with sleep as a quantity, chosen durations, and effort
  apart from time, at Zach's question whether acts plan exact hours, whether dawn and night take sleep, and whether time and
  effort should be decoupled ("Right now they are the same thing?"). They are: each unit costs the same food. Ask [[QA-26 Whether acts are planned as an order with optional anchors|QA-26]].
- **8 Dec 2026:** partly accepted. Zach answered "Yes" to [[QA-26 Whether acts are planned as an order with optional anchors|QA-26]], decided as [[DA-7 Within a day|DA-7]]: plans as an order with optional anchors; sleep
  as a quantity that dawn, evening and night work draws on; chosen durations for open-ended acts; effort per act by intensity
  class, not per unit. The spec is 37.4's (core/round.md) and 37.2's (labour), asked on the board. Still open: the timeline as a
  seam in the target ([[QA-20 Whether time within a day goes into the target and its build order as…|QA-20]]), always on ([[QA-25 Whether the timeline is always on in one engine|QA-25]]), and the per-place calendar ([[QA-21 Whether new code reads the season and daylight through a per-place…|QA-21]]).
- **8 Dec 2026 (an outside review, checked: docs/review/41_architecture/review_8dec.md):** three questions [[DA-7 Within a day|DA-7]] left open, added
  here:
  - **an act that collides with an anchor** (a 3-unit reap before a midday meeting in a 5-unit day): moved after the anchor and
    told, split, or refused. Strict refusals have caused refusal loops before (w0b_failures.md), and silent moves confuse;
  - **the order of calls and processes:** where the evening call, the night's processes (meals, spoiling, regrowth) and a dawn act
    sit, once work can run at dawn, evening and night;
  - **food by role:** effort by class keeps the average, not each person's need. A harvester doing only heavy work needs more,
    and a watcher less. Recalibration runs are budgeted.

## Sources

target.md §22 (docs/review/41_architecture/); run.py (the work step); settle.py (`settle_thefts`); clocks.py; climate.py;
sign_timing.md (docs/review/37_growth/02zzzh_hunt_fish/); [[D2-273 Three clocks, each system on one|D2-273]], [[D2-275 A unit of work is 2 hours|D2-275]], [[D4-67 Setting off in the morning or at nightfall|D4-67]], [[D4-8 Arrive, then decide|D4-8]], [[L-102 Acting at different times of the day, as one general system|L-102]], [[L-176 Noticing in parts of the day, so what is seen at mid-morning can…|L-176]], [[W-94 Timed actions|W-94]].
