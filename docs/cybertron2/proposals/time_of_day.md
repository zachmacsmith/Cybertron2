# Time within a day: a timeline as a spine seam

**Status:** discussion, exploration (8 Dec 2026). Nothing decided, nothing built.

**Owner:** arch (thread WA-2, beside the architecture overhaul W-112 and bearing on it: the overhaul's contracts leave room for it, listed in architecture_overhaul.md). The timed-action features that would build on it are 37.2's
with 37.4 (timed actions W-94, benched; one system for night and dawn acts L-102). The kernel and the work step are 37.4's, named
on any merge (DA-4).

**Thread:** WA-2. Moved here on 8 Dec from target.md §22 (docs/review/41_architecture/target.md), which keeps a pointer.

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
(L-102: "one system for every night or dawn act now handled one by one").

**What exists.**
- A unit of work is 2 real hours: 7 a day in summer, 6 in autumn, 5 in winter (D2-275).
- Days are real, and only the year and a life are compressed (D2-273). So a time of day is a real hour, and a season's daylight is
  real.
- The work loop already counts each person's units as it goes (`used[n]`, run.py, the work step). So each act's start and end can
  be derived now, with no new input.

**The nine one-off timings:**
1. a watch by day or by night (`guard`, `when`: night | day; D2-21, D2-320);
2. setting off in the morning, as the day's first act (`travel_morning`; D4-67);
3. arriving at midday with half the day's units (world.py; D4-67);
4. setting off at nightfall (D4-8);
5. evening acts, such as calling a meeting (`when`: evening; D4-65, D4-66);
6. children's standing order (`when`: children; D2-148);
7. the night's urgent calls (the fuse sub-step; D2-80 to D2-84);
8. pushing on past the day's units, and tiredness the next day (`overwork`; labour.py);
9. gear set for so many nights (D2-310).

**Where the day's order is wrong today.**
- The interleave is by act index, not hour: each person's first act, then each one's second, in a shuffled order. Contested stocks
  go by list position.
- A theft is seen by anyone at the node that day, at a chance by where they were (settle.py, `settle_thefts`), not by who was near
  when it happened.
- The day's sights arrive only in the evening (sign_timing.md gap 1; L-176). Something seen at mid-morning cannot change that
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

## Why

- **Contested draws and witnesses are wrong today:** a stock goes to whoever is earlier in a list, and a theft is seen by people
  who were elsewhere at the time.
- **Nothing seen during the day can change that day.**
- **Nine features each carry their own timing.** A tenth (herding for as long as it takes, a meeting at an hour, night work) would
  add another.
- **What it makes possible later** (the features, W-94 and L-102):
  - being somewhere at the same time;
  - first come at a scarce stock;
  - a meeting at an hour;
  - noticing within the day, with standing rules reacting at once;
  - night work;
  - herding for as long as it takes (L-166);
  - fatigue, sleep and rest (W-87, L-157);
  - contagion by who was near whom (L-9).
- **Reacting within the day** (proposals/within_day_wakes.md, WA-3) is built on it.

## Alternatives considered

- **Keep the day as the tick and add timings one by one.** This is what exists. It is cheaper now, but each new timing is another
  one-off, and the three faults above stay.
- **A clock in minutes for every act.** This is finer than any question needs, and it would ask the minds for times they have no
  reason to give. The named parts and the 2-hour unit are the resolution the state has.
- **A full event scheduler (a priority queue of timed events).** This is more general than the work step needs. The timeline is
  the work step's own unit count, ordered.

## Open questions

1. Whether the seam goes into the target and its build order, as a build proposal after the stored replays (OA-1), with the
   features left to their owners (QA-20).
2. Whether new code reads the season and daylight through a per-place query (QA-21).
3. Steps 3 and 4 change outcomes (contested draws, who sees what). Do old runs replay under them, or stop at a recorded commit
   (the replay policy, QA-3)?
4. How a part of the day is shown in prompts: only where a result quotes a time, or in the day's frame as well?

## Affects

Spec, if decided: core/round.md (the work step), world (the event record), the information area (when signs reach people), and the
timed acts of conflict/fuse_events.md and the road. Code: run.py's work step, the journal's event record, verbs' `when` fields.

## History

- **8 Dec 2026:** explored as target.md §22, from Zach's question: "should we switch to have times of a days and support doing
  things at certain times, with specificity only when wanted otherwise just higher level abstractions like morning, afternoon
  etc". Asks QA-20 and QA-21.
- **8 Dec 2026:** moved into this file, with its own sub-thread WA-2 under W-112, after Zach asked that the work be recorded as
  sub-threads with the proper tooling rather than as sections of one long note. Nothing in the substance changed.

- **8 Dec 2026:** moved beside the overhaul rather than under it, at Zach's view that it is "next to it, but kinda its own
  thing". The core mechanisms it depends on are listed in architecture_overhaul.md, "What the overhaul leaves room for".

## Sources

target.md §22 (docs/review/41_architecture/); run.py (the work step); settle.py (`settle_thefts`); clocks.py; climate.py;
sign_timing.md (docs/review/37_growth/02zzzh_hunt_fish/); D2-273, D2-275, D4-67, D4-8, L-102, L-176, W-94.
