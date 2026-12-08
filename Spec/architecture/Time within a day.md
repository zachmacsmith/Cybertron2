---
id: docs/cybertron2/spec/architecture/day.md
kind: spec
updated: "2026-12-08"
---
# Time within a day

*spec · `docs/cybertron2/spec/architecture/day.md` · area [[architecture - day|architecture/day]]*

> A day's plan is an order of acts with optional anchors. Sleep is a quantity; open-ended acts take a chosen duration; effort is set per act by intensity class. How the day is laid out as a timeline is open. The round itself is in spec/core/round.md (owner 37.4). These rules are grouped here by the pr


## Summary

A day's plan is an order of acts with optional anchors. Sleep is a quantity; open-ended acts take a chosen duration; effort is set
per act by intensity class. How the day is laid out as a timeline is open. The round itself is in spec/core/round.md (owner 37.4).
These rules are grouped here by the proposed parts, which are not decided ([[QA-1 Whether the engine is split into six parts, each importing only the…|QA-1]]).

## Decided

- [[DA-7 Within a day|DA-7]]: within a day, a plan is an order of acts with optional anchors; sleep is a quantity; open-ended acts take a chosen
  duration; effort is set per act by intensity class.
- [[DA-16 Time within the day runs on a more general scheduler with clear…|DA-16]]: Time within the day runs on a more general scheduler with clear borders, so it can be switched if needed: acts and events are placed at times within the day, and the day's existing steps (waking in the morning, the night's parts) move into it as scheduled events

## Mechanics

- **A plan is an order of acts with optional anchors** (a part of the day or a unit), not hours for every act ([[DA-7 Within a day|DA-7]]).
- **Sleep is a quantity** that dawn, evening and night work draws on. Its shortfall is paid as tiredness ([[DA-7 Within a day|DA-7]]).
- **Open-ended acts take a chosen duration:** guard, watch, wait, herd, tend, meet, forage ([[DA-7 Within a day|DA-7]]).
- **Effort is set per act by intensity class** (rest, light, moderate, heavy), not per unit, so food and tiredness follow effort
  ([[DA-7 Within a day|DA-7]]).
- **Time within the day runs on a scheduler** that places acts and events at times within the day. The day's existing steps
  (waking in the morning, the night's parts) are scheduled events in it. Its borders are clear, so it can be replaced ([[DA-16 Time within the day runs on a more general scheduler with clear…|DA-16]]).
- **The day's steps keep their present order on it** (dawn, the morning's decisions, talk, work, the evening, settling, night,
  memory), each a recurring event at a time within the day; the times are `calibrate` ([[QA-57 What time within the day each of the day's steps stands at on the…|QA-57]]) ([[DA-16 Time within the day runs on a more general scheduler with clear…|DA-16]]).

## Open

- Whether every act and event carries its time within the day ([[QA-20 Whether time within a day goes into the target and its build order as…|QA-20]]); the scheduler itself is decided ([[DA-16 Time within the day runs on a more general scheduler with clear…|DA-16]]).
- Whether the timeline is always on in one engine ([[QA-25 Whether the timeline is always on in one engine|QA-25]]).
- Whether new code reads the season and daylight through a per-place query ([[QA-21 Whether new code reads the season and daylight through a per-place…|QA-21]]).
- Whether reacting within the day is the third use of the time seam ([[QA-22 Whether reacting within the day goes into the target as the third use…|QA-22]]), designed as the fuse registry made general ([[QA-23 Whether reacting within the day is designed as the fuse registry made…|QA-23]]).

*Current as of 8 Dec 2026: [[DA-7 Within a day|DA-7]], [[DA-16 Time within the day runs on a more general scheduler with clear…|DA-16]].*
