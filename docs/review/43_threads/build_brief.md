# Brief: build pieces 4 to 9 of the records and agents tooling

**Thread:** WR-5, under WR-4. **From:** critic, 27 Dec 2026. **For:** a new session, in a chat of its own that Zach follows.

## What was asked

Zach, 27 Dec: "Can you fork yourself to build and test 4, 5, 6, 7, 8, 9 in the background reporting as it goes". The numbers are those in `offered.md`. Build and test is approved.
Merging to `main`, opening a pull request, and switching on any schedule are not yet: ask Zach when each is ready.

## Read first

1. `offered.md`, then the five proposals: `agents_registry.md`, `threads_as_history.md`, `thread_flags.md`, `precedents.md`, `regular_sweeps.md` (in `docs/cybertron2/proposals/`).
2. `README.md` here, and the trial's `thread.py`: working code for collecting a thread's entries.
3. The measurements: `model_tests/`, `outdated_threads.md`, `triage_27dec.md`, `ruling_age.md`.
4. `tools/records.py` (1,987 lines), `tools/records_hooks.py` and their tests; `CLAUDE.md`; the records skill.

## The pieces, in order, and when each is done

| | Piece | Done when |
|---|---|---|
| 4 | Registry | an unknown session's first record gives it a code with no hand edit; two sessions racing for one code get two (tested with two clones of a local bare repository); commits name their agent; subagents are logged from their `.meta.json` files; your own session is the first registered this way |
| 5 | Histories | entries exist for every thread; state is worked out from them and listed beside the typed one where they differ; `open`, `why`, `since`, `sql` answer in under about 400 words; rebuilding takes under a minute |
| 6 | Flags | attach, reply, settle, reject, group; shown on opening a thread and after any records command; replies show who owes the next word; no cap on numbers |
| 7 | Returning ideas | finds the eight known returns in `model_tests/`; writes only "maybe" and flags; remembers rejected pairs |
| 8 | Precedents | `precedent "question"` returns rulings with weight, reason, what changed them and which part, the closest newer ones; "changed" is never cut off |
| 9 | Sweep | runs by hand end to end, does nothing when nothing is new, writes a one-page report; not scheduled |

## Rules for this work

- **Branch `claude/records-build`,** one or more commits for each piece, pushed as you go. Records go to `main` by `records commit`.
- **Report in the chat after each piece:** what works, shown by one real example; what failed; what you chose. Short and plain. Also as a note on WR-5. Then go on to the next.
- **Zach is answering the open questions in another chat** (critic's) at the same time. Do not close, correct or answer any ask, thread or offer but your own.
- **Test against copies.** Never let a test write to the real items or push to the real `main`.
- **Do not rely on hooks:** they do not run in a session with two repositories.
- **The repository is public:** no session links or ids, no private words, in entries or logs. A subagent's task line is published, so check it first.
- **Models:** the middle one for judging; the small one was unreliable on rulings and causes. Keep calls few: the week's usage is already near its limit (it said so on
  27 Dec; it resets on 31 Dec). Build and test with no model calls where you can. If usage runs out, stop cleanly and say where.
- **Keep it small.** What a piece does not need for its "done when" is left out and noted.
- **Substitute, don't layer (DR-1):** when a new command replaces an old one, remove the old one.

## Defaults for what Zach has not answered

- Agents do not start other agents. A role that changes hands keeps its name; the new agent gets a new code.
- Prompts are a main area of their own.
- Folding an old thread under a new one is always asked, never done.
- Weights: rule, ruling, remark; everything starts at the lowest its words allow.

Take these, say so, and make each easy to change.

## Second part (27 Dec): from a base to histories that say why

Critic put this plan to Zach, ending "Should I send the build chat that plan: open the pull request now, then do steps 2 to 4?" Zach: "yes". Step 1 as put to Zach was "Merge this base, so new work
starts landing on threads properly".

Measured on the branch: 5,702 entries, of which 2,126 (37%) are on no thread; all 205 threads have entries; no link to a published run; no written outlines.

| | Step | Done when |
|---|---|---|
| 1 | Open the pull request (answers QC-1); merge when its checks pass, as DA-4 says | on `main`; the other sessions told on the board which commands went (`show`, `ls`, `log`, `pack`) and what replaces them |
| 2 | Place the loose entries | code first (files, dates, neighbours, branch), a model only for what is left; each placement marked a guess, with what made it, and undoable; a sample of 50 checked by hand and the share right reported; "belongs to no thread" is an allowed answer |
| 3 | Link runs to threads | each published run is an entry on the thread it served, with its date, world, engine version, models and purpose (benchmark, calibration, test) where the record says; unknown is written as unknown |
| 4 | Written outlines, and reasons | below |

**Step 4.** The middle model writes an outline for a thread: phases, turning points, why. It is labelled as a model's reading that may be wrong, stored apart from the entries, lists the entries it read,
and `open` shows how many are newer. Each reason points to the entry that gives it; where none does, it says "reason not recorded" and never supplies one. Pausing a thread or changing its direction asks the
agent for the reason. Missing reasons for past threads are listed for Zach, whose answers are kept as recalled later, not as records of the time. Start with five active threads and
show Zach one before doing more. The website thread's outline (in this folder) is the one Zach checked against memory: use it as the test.

**Limits:** the week's usage resets 31 Dec 04:00 UTC, so do steps 1 and 3 and the code half of 2 first, and leave the bulk of the model reading until then. The first part's rules still hold. Nothing is scheduled.
