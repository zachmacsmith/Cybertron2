# What has been offered on the records and agents work, and where each stands (27 Dec 2026)

**Threads:** WR-3, WR-4. Kept as one list because the offers had been made one at a time and left behind.

## Tidying: no code, all undoable

| | Offer | State |
|---|---|---|
| 1 | Close the 24 dead questions and the 21 settled by past rulings (`triage_27dec.md`) | waits on Zach |
| 2 | Correct the 23 outdated threads (`outdated_threads.md`) | waits on Zach |
| 3 | Add the 22 missing links between old ideas and later work, as "maybe" (`model_tests/`) | waits on Zach |

## Building: code, on a branch, in this order

| | Piece | Why there | State |
|---|---|---|---|
| 4 | Agents register themselves; every record and commit names its agent; subagents logged (`agents_registry.md`) | the rest need to know who did what | waits on Zach |
| 5 | Threads as histories: entries for every thread, state worked out from them; `open`, `why`, `since`, `sql` (`threads_as_history.md`) | the base the checks read | waits on Zach |
| 6 | Flags on threads, with replies and channels (`thread_flags.md`) | gives the checks somewhere to put what they find | waits on Zach |
| 7 | The check for returning ideas and forgotten questions | needs 6 to report | waits on Zach |
| 8 | Precedents, with what changed each shown (`precedents.md`) | useful alone; better after 5 | waits on Zach |
| 9 | The weekly sweep (`regular_sweeps.md`) | runs 7 and the triage | waits on Zach |
| 10 | The bug register as entries (`bug_register.md`) | | put off by Zach, 27 Dec |
| 11 | Engine versions: a frozen line and a next line, runs labelled by purpose (`engine_lines.md`) | separate from the rest | waits on Zach |

## Only Zach can answer

- The 12 grouped questions in `triage_27dec.md`.
- May agents start other agents? (default: only scheduled roles Zach has approved)
- Is "what agents are told" (prompts) a main area of its own? (default: yes)
