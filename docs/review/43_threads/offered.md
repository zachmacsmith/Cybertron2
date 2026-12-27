# What has been offered on the records and agents work, and where each stands (27 Dec 2026)

**Threads:** WR-3, WR-4. Each is an offer on its thread (OR-) with its own state; this page only gives the order. The records decide if
the two disagree.

## Tidying: no code, all undoable

| | Offer | State |
|---|---|---|
| 1 (OR-1) | Close the 24 dead questions and the 21 settled by past rulings (`triage_27dec.md`) | the dead ones closed 27 Dec (23; the world file one left open); of the 21 settled, 17 closed, 1 moved to later, 3 kept open |
| 2 (OR-2) | Correct the 23 outdated threads (`outdated_threads.md`) | waits on Zach |
| 3 (OR-3) | Add the 22 missing links between old ideas and later work, as "maybe" (`model_tests/`) | waits on Zach |

## Building: code, on a branch, in this order

| | Piece | Why there | State |
|---|---|---|---|
| 4 (OR-4) | Agents register themselves; every record and commit names its agent; subagents logged (`agents_registry.md`) | the rest need to know who did what | built and tested, not merged (WR-5, QC-1) |
| 5 (OR-5) | Threads as histories: entries for every thread, state worked out from them; `open`, `why`, `since`, `sql` (`threads_as_history.md`) | the base the checks read | built and tested, not merged (WR-5, QC-1) |
| 6 (OR-6) | Flags on threads, with replies and channels (`thread_flags.md`) | gives the checks somewhere to put what they find | built and tested, not merged (WR-5, QC-1) |
| 7 (OR-7) | The check for returning ideas and forgotten questions | needs 6 to report | built and tested, not merged (WR-5, QC-1) |
| 8 (OR-8) | Precedents, with what changed each shown (`precedents.md`) | useful alone; better after 5 | built and tested, not merged (WR-5, QC-1) |
| 9 (OR-9) | The weekly sweep (`regular_sweeps.md`) | runs 7 and the triage | built and tested, not merged (WR-5, QC-1) |
| 10 (LR-12) | The bug register as entries (`bug_register.md`) | | taken up 27 Dec: WR-5 and W-28 |
| 11 (OR-10) | Engine versions: a frozen line and a next line, runs labelled by purpose (`engine_lines.md`) | separate from the rest | waits on Zach |

## Only Zach can answer

- The 12 grouped questions in `triage_27dec.md`.
- May agents start other agents? (default: only scheduled roles Zach has approved)
- Is "what agents are told" (prompts) a main area of its own? (default: yes)
