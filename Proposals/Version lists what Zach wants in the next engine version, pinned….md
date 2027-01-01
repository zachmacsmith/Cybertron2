---
id: docs/cybertron2/proposals/version_lists.md
kind: proposal
updated: "2027-01-01"
---
# Version lists: what Zach wants in the next engine version, pinned, and either built or moved on

*proposal · accepted: DR-10, DR-11 · `docs/cybertron2/proposals/version_lists.md`*

> what Zach wants in the next engine version, pinned to it, and either built, moved on or dropped


**Status:** accepted: [[DR-10 The next engine version is the overhaul, its bug fixes, and redesigns…|DR-10]], [[DR-11 What Zach wants in an engine version is pinned to it, as an existing…|DR-11]] (1 Jan 2027). Built in pull request 208, not merged.
**Owner:** critic · **Thread:** [[WR-3 Threads as running histories|WR-3]]. **Builds on:** `bug_register.md` (bugs and changes), the version registry ([[W-28 The Cybertron 2 website|W-28]]), `engine_lines.md`, `now_view.md`.

## In Zach's words (1 Jan; spelling corrected)

> Is there any place for like "I want to revisit / redesign this feature / mechanic for the next version" or instead "I want to implement this new feature in the next version". Kinda like the bug registry is things broken to fix for next version or later, while this is like "I know I want this change in the next version" and then I can have a collection of design things I know I want to implement, so I can design it [when] building is paused for some reason. Then, I can also mark moving something to the following version as an action. These things pinned for the next version can be something small or large. Or more it can be one small specific thing or like a cluster of things. Is this redesigning too much? Would this be the same as threads, distinct entities, or a different layer on top of the same material as threads which would then connect the threads with the building? This means I could have a good sequence of "by next version everything on the version lists can be either implemented or pushed back to the next version".

And later, asked whether 0.2 is only the overhaul, its bug fixes and redesigns of parts it already rebuilds:

> Yes and can you get it to shorten [the now page] how you see appropriate and then scope out the version pinning for it to build. Can we do somewhat dynamic versions like "the one after this?" Or anything like that if we want to add in a new version or just numbers and the agent can be the one to just push stuff back and [put] them on based on how I ask?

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

**Releasing** refuses while a pin is open: each is in, moved on, or dropped.

### Versions are an order, and get a number only at release

Zach says "the next one", "the one after", "later"; agents turn that into a version and say which one they took it to be. Numbers cannot do this job: a number depends on what the version turns out to change ([[DE-6 One numbering for benchmarks and engines. A benchmark is numbered 0.x…|DE-6]]: harder or easier worlds start a new 0.x), and putting a version in between would renumber everything after it.

- A planned version has a **short name** (`overhaul`) and a place in the order. Pins hold the name, so they never change when the order does.
- **next** is the first not released, **after** the second. Both are worked out when read, and stored as the name.
- **later** is a list with no version: wanted, not placed. It is always last.
- **A version added in between** is one act. Nothing already pinned moves by itself.
- **Expected numbers** may be shown ("0.2.0, expected") and mean nothing until the release.

To begin: `overhaul` (the engine's overhaul, its bug fixes, and redesigns only of parts it already rebuilds), then one not yet named, which takes the new features, then later.

**How it sits beside threads:** a thread is the work and its history, and may last over several versions. A pin says when its result is wanted. A thread may have one piece pinned for this version and another for the next.

## What to build

**Stored.** `docs/cybertron2/engine_versions/planned.yaml`: the planned versions in order, each with a name, one sentence on what it is for, and its expected number if any. On the pinned record, a list `pins`, added to and never rewritten: version (or `later`, or dropped), want (fix, redesign, new), Zach's words, date, and a reason when moved. The last is the one
that holds.

| Command | Does |
|---|---|
| `pin ID --for next\|after\|later\|NAME --want fix\|redesign\|new --said "his words"` | pins, or moves if pinned already (then `--why`). Several ids at once |
| `pin --new "title" --parent W-n --for ... ` | opens it as a thing put off, and pins it |
| `pin drop ID --said "..." --why "..."` | no longer wanted; the record itself stays open unless closed too |
| `pin suggest ID --for ... --want ... --why "..."` | an agent's suggestion: kept apart, never counted, until Zach says yes |
| `version new NAME --after NAME --about "..."` | adds one anywhere in the order |
| `version` | every planned version, one line each: what it is for, how many at each stage |
| `version NAME [--design]` | its list, by want then stage, each with a plain title, how often moved, and its cluster's count. `--design`: only what still needs designing |
| `version release NAME --number 0.2.0` | refuses while a pin is open and lists them; `--move-open-to after --said "..."` moves them all in one act. Then it fills the number on the line's changes, as `change release` does now, and the registry takes over |

- **Stage is worked out:** *in*, a change `fulfils` it (a new field on a change, beside `fixes`; for a bug, `fixes` is enough) · *building*, code in flight, by the now page's own reading · *designed*, its proposal is accepted or a decision is under it · *designing*, a proposal in discussion · *wish*. A pin whose record is closed with no change is shown as
  "closed, nothing changed": to be dropped or explained.
- **A cluster:** pinning a thread, or a thing put off with others under it, takes all that is open under it. One of them pinned elsewhere by itself goes by its own pin. It is *in* only when all of it is.
- **Agents act on his words, without asking back,** when he says what and where ("push pottery back"). They repeat in one line what was moved, and to which version. Where his words could mean two things, they ask. No words of his, no pin: only a suggestion.
- **Seen elsewhere:** the now page says "wanted in the overhaul, as a redesign"; `bugs` shows the version a bug is pinned to.

**Tests:** a version put between two moves no pin; "after" read before and after a release; a cluster with one piece pinned elsewhere; release refused, then passed after a bulk move; a suggestion never counted; a pin with no words of Zach's refused.

**Left out:** priorities, dates, sizes, and lists for the website and the tools.

**First use, after the build:** an agent suggests about twenty, from the large bugs, the benched threads, and the 52 offers that are no thread's next step. Zach keeps, moves or drops each.

## Is it too much?

The layer is small: one field, one view, three acts (pin, move, drop) and a check at release. It is too much if it gets its own kind of record, states typed by hand, or priorities and dates. Two dangers are in the use, not the building:
- **A list that takes everything never ships.** Hence the sentence on what the version is for, and Zach's word for each pin.
- **Moving is free.** After the second move it asks: still wanted?

## Open questions

1. What the version after the overhaul is called, and for. Until Zach says, it is `after-overhaul`.

## Alternatives considered

- **Threads for it.** A thread says where work is, not when its result is wanted; one pin for a small fix would need a thread.
- **A new kind of record, a "planned change".** Each would say again what a bug, a thread or a thing put off says already, and the two would drift.
- **Plain numbers.** A version put in between renumbers the rest, and the number is not known until the changes are.
- **GitHub milestones.** Outside the records; would need an issue for each thing.

## Affects

`tools/records_register.py`, `docs/cybertron2/engine_versions/`, `engine_lines.md`, the bug register, things put off.

## History

- **1 Jan 2027:** written from Zach's message.
- **1 Jan 2027, later:** accepted and scoped for building; versions made an order of names, numbered at release, at his question.
- **1 Jan 2027, night:** built ([[WR-5 Building the records and agents tooling|WR-5]], pull request 208), with these departures from the text above:
  - The order is kept in `docs/cybertron2/planned_versions.json`, not `engine_versions/planned.yaml`: that folder reaches `main` only by pull request and starts the release job, and the records run without PyYAML.
  - Only a change on the `next` line makes a pin *in*: a fix on the frozen line does not fix the engine the planned versions are made from. And not while newer code naming the record is still on a branch.
  - For a redesign, only what was decided since it was pinned counts as *designed*: the old design has its decisions too.
  - A proposal is a record's own only if its head names the record, or the record names the file.
  - `--design` leaves fixes out. Code with no commit for more than 14 days says so. Only the next version can be released, and what was suggested for it passes to the one after.

## Sources

Zach's message of 1 Jan; counts from the items the same day.
