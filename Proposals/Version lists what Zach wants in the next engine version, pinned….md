---
id: docs/cybertron2/proposals/version_lists.md
kind: proposal
updated: "2027-01-01"
---
# Version lists: what Zach wants in the next engine version, pinned, and either built or moved on

*proposal · discussion · `docs/cybertron2/proposals/version_lists.md`*

> what Zach wants in the next engine version, pinned to it, and either built, moved on or dropped


**Status:** discussion (1 Jan 2027). Nothing built.
**Owner:** critic · **Thread:** [[WR-3 Threads as running histories|WR-3]]. **Builds on:** `bug_register.md` (bugs and changes), the version registry ([[W-28 The Cybertron 2 website|W-28]]), `engine_lines.md`, `now_view.md`.

## In Zach's words (1 Jan; spelling corrected)

> Is there any place for like "I want to revisit / redesign this feature / mechanic for the next version" or instead "I want to implement this new feature in the next version". Kinda like the bug registry is things broken to fix for next version or later, while this is like "I know I want this change in the next version" and then I can have a collection of design things I know I want to implement, so I can design it [when] building is paused for some reason. Then, I can also mark moving something to the following version as an action. These things pinned for the next version can be something small or large. Or more it can be one small specific thing or like a cluster of things. Is this redesigning too much? Would this be the same as threads, distinct entities, or a different layer on top of the same material as threads which would then connect the threads with the building? This means I could have a good sequence of "by next version everything on the version lists can be either implemented or pushed back to the next version".

## Summary

A layer on top, not a new kind of thing. **A pin** puts any existing record on a version's list. The list is a view. When the version is released, every pin has become a change, or been moved, or been dropped.

## What there is now

- **Nothing says "I want this in the next version".** 216 things are put off and open. They mix features, engineering leftovers, parameters and website ideas, and nothing tells the wanted from the merely noted. 9 link what they wait on.
- **New features sit as benched threads** (pottery, textiles, boats, trade, laws, health and others): "not begun", with no when.
- **The other end exists.** A bug says what is broken, a change says what was done and in which version, and the registry has a file for each released version. What is missing is the same for a version not yet made.

## The proposal

| | |
|---|---|
| **What can be pinned** | a bug, a thing put off, a thread, an offer. A new wish with no record is opened as a thing put off, and pinned in the same act |
| **A cluster** | a pinned thread, or a thing put off with others under it: everything under it comes along. No new kind for it |
| **Kind of want** | fix, redesign, new |
| **Pinned by** | Zach's word only. An agent may suggest; suggestions are kept apart from the list |
| **Moved** | an event with a date and a reason. The list shows how often a thing has been moved |
| **The version** | a file in the registry before it is released: its number, and one sentence on what it is for |

**How far each is** is worked out, not typed (as for now): *wish* (no design) · *designing* (a proposal in discussion) · *designed* (accepted) · *building* (code on a branch) · *in* (a change names it). So with building paused, the list answers "what is there to design": everything at *wish* or *designing*.

**Releasing** refuses while a pin is open: each is in, moved on, or dropped. A change then names what it fulfils, as it names the bugs it fixes, so a version's changelog and its list are joined at both ends.

**How it sits beside threads:** a thread is the work and its history, and may last over several versions. A pin says when its result is wanted. A thread may have one piece pinned for this version and another for the next.

## Is it too much?

The layer is small: one field, one view, three acts (pin, move, drop) and a check at release. It is too much if it gets its own kind of record, states typed by hand, or priorities and dates. Two dangers are in the use, not the building:
- **A list that takes everything never ships.** Hence the sentence on what the version is for, and Zach's word for each pin.
- **Moving is free.** After the second move it asks: still wanted?

## Open questions

1. **What is the next version?** The engine's overhaul is itself 0.2, and is paused. Recommended: 0.2 is the overhaul, the bugs, and redesigns only of parts it is rebuilding anyway; new features go to the one after. A redesign done after its part is rebuilt is paid for twice, but each one added makes 0.2 later.
2. Are the lists for the engine only? Recommended: yes at first. The website and the tools have no versions.
3. Who fills the first list? Recommended: an agent suggests about twenty from the benched threads, the large bugs and the things put off that carry Zach's words; he keeps, moves or drops each.

## Alternatives considered

- **Threads for it.** A thread says where work is, not when its result is wanted; one pin for a small fix would need a thread.
- **A new kind of record, a "planned change".** Each would say again what a bug, a thread or a thing put off says already, and the two would drift.
- **GitHub milestones.** Outside the records; would need an issue for each thing.

## Affects

`tools/records_register.py`, `docs/cybertron2/engine_versions/`, `engine_lines.md`, the bug register, things put off.

## History

- **1 Jan 2027:** written from Zach's message.

## Sources

Zach's message of 1 Jan; counts from the items the same day.
