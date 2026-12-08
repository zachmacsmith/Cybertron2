---
id: docs/cybertron2/proposals/architecture_day.md
kind: proposal
updated: "2026-12-08"
---
# The day: one ordered list of phases, the act loop, and the player port

*proposal · discussion (8 Dec, OA-8); decided beneath it: DA-7. Open: QA-20 to QA-23, QA-25. · `docs/cybertron2/proposals/architecture_day.md`*

> the day as a part: the round's steps as rows, the timeline and wakes as its seams


**Status:** discussion (8 Dec 2026). Decided beneath it: [[DA-7 Within a day|DA-7]] (planning within a day) and 37.4's spec of the round
(spec/core/round.md) (spec/architecture/day.md). The timeline as a seam is open ([[QA-20 Whether time within a day goes into the target and its build order as…|QA-20]], [[QA-25 Whether the timeline is always on in one engine|QA-25]]).
**Owner:** arch ([[W-112 Priority thread b|W-112]]), for the boundary. The run's loop and the round are 37.4's; labour and effort are 37.2's.
**Thread:** [[W-112 Priority thread b|W-112]]. Part 5 of [architecture_overhaul.md](architecture_overhaul.md). The timeline is
[time_of_day.md](time_of_day.md) ([[WA-2 Time within a day as a spine seam|WA-2]]); reacting within the day is [within_day_wakes.md](within_day_wakes.md) ([[WA-3 Reacting within the day|WA-3]]).

## Summary

The day is the part that runs everything above it in order. It holds one hand-ordered list of phases (dawn, decide, talk, work,
evening, settle, night, memory, and the night's own named parts), which the run and branching both read; the act loop; a day
context; the player port; and the wiring of society's answers into the physical ports. [[DA-7 Within a day|DA-7]] has decided how a plan sits within a day.
Whether the day becomes a timeline that every act and event carries is still open.

## The proposal

1. **One phase list.** Each phase is registered by its feature (`phase(day)`, declaring the tables it writes) and placed by hand in
   one list; there is no sort by dependency, since the order of effects is the stimulus. The run opens steps from it and branching
   orders steps by it. Today the run opens its steps inline (`run.py`) and branching keeps its own tuple (`branch.STEPS`); the evening
   was added to that tuple on 8 Dec ([[WB-1 Report-only CI for code|WB-1]]), which was the rewind fault of [[LA-3 Rewinding or forking a run with an evening or a night's urgent call…|LA-3]]. One list removes the second copy.
2. **The night as named phases.** The night's parts (the urgent calls, fights, where each sleeps, eating, the cold, deaths,
   spoilage, departures) are about 25 inline steps in `night.py` today; they become rows of the same list.
3. **Seed steps as a list.** The installs inline in `World.__init__` (agreements, knowledge, things, buildings, the book, waters,
   the wild, shallows, willow) become named seed steps, each declaring the world-file section it reads and the tables it writes.
4. **The act loop and act results.** An act handler returns `{ok, code, text, data}` with a code from a registered list of refusal
   codes, not a sentence the work loop reads with `startswith`. The result also carries the units spent and the act's intensity
   class, which [[DA-7 Within a day|DA-7]]'s night needs (effort by class, sleep drawn by dawn, evening and night work), and the pieces moved if goods with
   identity is built ([[QA-40 Whether goods with identity is built as proposed|QA-40]]). Built once, in that final shape (offer [[OA-7 Revise the overhaul's build plan|OA-7]]).
5. **The player port.** One call, `answer(request) -> reply`, where a request is the prompt, the reply schema and the kind of call;
   four implementations (a model, a bot, a person, a replay); the journaling done once, in the port. Today `run.decide` branches on
   `model == "bot"` and `"human"` and journals in each branch, and the bot is handed the world, not the view a person gets
   (`bots_livelihood.plan(w, name, ...)`). A bot that reads more declares itself privileged in the journal ([[QA-8 Whether the players and readers keep two contracts|QA-8]]).
6. **[[DA-7 Within a day|DA-7]] within the day** (decided): a plan is an order of acts with optional anchors (a part of the day or a unit); sleep is a
   quantity that dawn, evening and night work draw on, its shortfall paid as tiredness; open-ended acts take a chosen duration;
   effort is set per act by intensity class. The spec text for it is asked of 37.4 (core/round.md) and 37.2 (labour) on the board.
7. **The timeline** ([[QA-20 Whether time within a day goes into the target and its build order as…|QA-20]], [[QA-25 Whether the timeline is always on in one engine|QA-25]], [[QA-21 Whether new code reads the season and daylight through a per-place…|QA-21]]; time_of_day.md): the day's working units ordered by start rather than by plan index;
   events carrying their time; parts of the day as rows that move with daylight; always on in one engine. It is the seam that
   reacting within the day ([[QA-22 Whether reacting within the day goes into the target as the third use…|QA-22]], [[QA-23 Whether reacting within the day is designed as the fuse registry made…|QA-23]]) and noticing within the day ([[L-176 Noticing in parts of the day, so what is seen at mid-morning can…|L-176]]) use.
8. **One episode runner** (within_day_wakes.md, History, from the review's second part): the talk step, the meeting, the evening
   and the night's urgent calls are four loops of one shape (participants, what each knows, the choices allowed, a cap, a journaled
   transcript, a bot mode for dry runs). Wakes, forays and councils would add more. Written as that runner's first user when wakes
   are built, not as a fifth loop.

## Why

- A procedure ordered by hand that names every feature (`night()`, `World.__init__`) makes every feature an insertion in the right
  place, and the null arm of an experiment unclean (target.md §1.2).
- Two copies of the step order already produced one fault ([[LA-3 Rewinding or forking a run with an evening or a night's urgent call…|LA-3]]).
- Acts read by `startswith` on their own sentences is how refusals went uncounted ([[L-189 Interface and resolver faults from World 0b's refusals|L-189]]).

## Alternatives considered

- **Phases sorted by declared dependencies:** rejected; the order is the stimulus and must be stated, not derived.
- **An event bus:** rejected for the same reason (architecture_overhaul.md §6).
- **The timeline as a world option:** keeps two orderings alive in the engine (time_of_day.md).

## Open questions

[[QA-1 Whether the engine is split into six parts, each importing only the…|QA-1]] (the day as a part); [[QA-8 Whether the players and readers keep two contracts|QA-8]] (the player port and privileged bots); [[QA-20 Whether time within a day goes into the target and its build order as…|QA-20]], [[QA-25 Whether the timeline is always on in one engine|QA-25]], [[QA-21 Whether new code reads the season and daylight through a per-place…|QA-21]] (the timeline); [[QA-22 Whether reacting within the day goes into the target as the third use…|QA-22]], [[QA-23 Whether reacting within the day is designed as the fuse registry made…|QA-23]] (wakes);
the refusal codes' names and whether an act's result reaches the person as today's sentence or as text built from its code (build
plan wave 3, to be asked when that wave is reached); the timeline runner against the phase lists ([[QA-53 Whether time runs as the critic's timeline runner|QA-53]]).

## Affects

spec/core/round.md (37.4's); `run.py`, `night.py`, `branch.py`, `world.py` (`__init__`), `verbs.py`, `evening.py`, `fuse.py`,
`settle.py`, `bots_livelihood.py`.

## History

- **8 Dec 2026 (later):** Zach: "api cost is usually more of the bottleneck than a run's wait time." So a timeline or wakes are
  judged first by the model calls they add per person-day, not by the waiting they save; nobody is woken for a call that changes
  nothing ([[QA-22 Whether reacting within the day goes into the target as the third use…|QA-22]], [[QA-23 Whether reacting within the day is designed as the fuse registry made…|QA-23]]).
- **8 Dec 2026:** written from target.md §1.2, §13 (contract 3), §15 (part 4), §19 (the player port), §22 and §23, contracts.md §3,
  [[DA-7 Within a day|DA-7]] and within_day_wakes.md, as part of the rewrite ([[OA-8 Write the architecture itself as spec records in specarchitecture|OA-8]]). The rewind fault's fix ([[WB-1 Report-only CI for code|WB-1]]) checked on main at d2a08834.

## Sources

target.md §1.2, §13, §15, §19, §22, §23; contracts.md §3, §4; time_of_day.md; within_day_wakes.md; review_8dec.md; [[LA-3 Rewinding or forking a run with an evening or a night's urgent call…|LA-3]]; the code
at d2a08834 (`run.py`, `branch.py`, `night.py`).
