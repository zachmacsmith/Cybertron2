---
id: docs/cybertron2/proposals/regular_sweeps.md
kind: proposal
updated: "2026-12-27"
---
# Regular sweeps: tidying old threads, and the lists they fill

*proposal · discussion · `docs/cybertron2/proposals/regular_sweeps.md`*

> weekly sweeps over old threads and runs, what comes out of them, and the registers builders read


**Status:** discussion (nothing built)
**Owner:** critic · **Thread:** [[WR-4 Agents that register themselves, standing roles, and how agents read…|WR-4]]
**Builds on:** flags (`thread_flags.md`), precedents (`precedents.md`), where checks and bugs are kept (`test_infrastructure.md`, [[W4-5 How the engine's checks, their worlds, documents and results are…|W4-5]]), the engine bug
register ([[W4-4 The engine bug register|W4-4]]), automatic bug searches ([[LR-10 Bugs searched for in runs automatically and regularly, each noted…|LR-10]])

## Summary

Once or twice a week an agent goes over the records: old threads, open questions, forgotten context. A second sweep looks for bugs in runs. Neither
decides anything. What they find becomes a flag, a pooled question, a suggested correction, or a line in a register that builders read.

Zach, 27 Dec: "something that runs on some sort of regular schedule, just not THAT regular. Like maybe once or twice a week?"

## The sweeps

| Sweep | When | Reads |
|---|---|---|
| Records | weekly; and by hand after a very busy stretch | threads with a new entry since the last sweep, the open questions, and a few old quiet threads in turn |
| Bugs | weekly, and after a batch of runs | runs not yet searched, the test worlds, runs made to try a feature |

- **Nothing new, nothing run:** a sweep that finds no new entries stops at once and says so.
- **Only what changed is compared with everything old.** The cost then follows the work done, not the size of the history.
- **It runs when usage is low,** and reports when it could not run.

## What comes out

| Outcome | For whom | Example |
|---|---|---|
| Flag on a thread | the agent working there | "did we forget night light needs fuel?" |
| Pooled question | Zach | nine questions that are really one |
| Suggested correction | Zach or the owner, as one list to accept | "says queued, ran on 29 Nov" |
| Suggested link or fold | the owner | an old note taken up by a new thread |
| Clash between two rulings | Zach | two decisions that pull apart, both quoted |
| Suspected bug | the bug register | with the run, day, engine version and evidence |
| Nothing | the log | kept, so that a useless sweep is seen to be one |

A one-page report links them all. It says what was raised, and what became of the last sweep's flags.

## Registers: lists a builder looks at before building

A register is worth having only if some step reads it. So each names its reader.

| Register | Filled by | Read when |
|---|---|---|
| Suspected and known bugs (exists: [[W4-4 The engine bug register|W4-4]]; to become entries, `bug_register.md`) | bug sweeps, test worlds, feature runs, interviews with models | before fixing or changing that part; before trusting a run on that version |
| Tried and failed | closed and dropped threads | before designing in that area |
| Precedents | Zach's answers | when unsure |
| Clashing rulings | the triage | when a question touches either |
| Known gaps: what the engine cannot do yet | designs that had to work round something | before designing a world |
| Stand-ins: made simple for now, to replace later | builds | before building on top of one |

- **One home each, one shape:** what, where, evidence, version, state, link. All searchable by `before X`.
- **A bug stays "suspected" until Zach confirms it** ([[D5-11 A suspected engine fault found while reading runs is not sent to…|D5-11]]), and is not sent on to be fixed until then.
- **Start with the first and third.** The others can be drawn from the records when first wanted, to see whether anyone uses them.

## Triage, with clashes

The questions asked of each open question are in `precedents.md`. Zach added: do past rulings clash? A clash is not an error: it often shows
an uncertainty worth talking about.

## Open questions

1. Weekly, or twice a week? Recommended: weekly, with one by hand after a heavy stretch.
2. May the sweep apply plain corrections itself (a thread that says queued but has run)? Recommended: after two sweeps in which every suggestion was accepted.

## Affects

`thread_flags.md`, `precedents.md`, `test_infrastructure.md`, [[W4-4 The engine bug register|W4-4]], [[W4-5 How the engine's checks, their worlds, documents and results are…|W4-5]], [[LR-10 Bugs searched for in runs automatically and regularly, each noted…|LR-10]], [[WR-4 Agents that register themselves, standing roles, and how agents read…|WR-4]].

## History

- **27 Dec 2026:** written from Zach's message on a regular schedule, its outcomes and registers.

## Sources

Zach's messages of 27 Dec.
