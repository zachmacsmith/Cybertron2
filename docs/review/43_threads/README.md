# 43: threads as running histories, the trial (27 Dec 2026)

**Thread:** WR-3. **Proposal:** [threads_as_history.md](../../cybertron2/proposals/threads_as_history.md).

- Four threads rebuilt from git, generated: [the website](website/thread.md), [fishing and hunting](hunting/thread.md),
  [the engine's rework](overhaul/thread.md), [the population benchmark](benchmark/thread.md).
- `thread.py <name>`: builds and reads one (`ls`, `ls <group>`, `show <n>`, `find`, `type`). `threads.json`: what each gathers. In each
  folder, `groups.json`: the grouping and its summaries, by a model, so possibly wrong.
- [ideas_that_came_back.md](ideas_that_came_back.md): seven ideas that were noted, returned from other work, and became something.
- [model_tests/](model_tests/README.md): whether cheaper models can catch returning ideas and write the outlines.
- [build_brief.md](build_brief.md): the brief for building pieces 4 to 9.
- [offered.md](offered.md): everything offered on this work, in order, and where each stands.
- [triage_27dec.md](triage_27dec.md): the 173 open questions sorted, and the short list for Zach.
- [ruling_age.md](ruling_age.md): whether showing a ruling's age, and what came after it, stops it being leaned on too much.
- [outdated_threads.md](outdated_threads.md): which unfinished threads are out of date, and how.

## What the website's rebuild gave

237 commits and the thread's items became 158 entries in 15 groups: 107 entries placed by a `Thread:` trailer, 33 by the site
files they touched (all but one named no thread), 18 from items. Rebased copies of a commit are one entry.

## The handover test

Two new agents (the same cheaper model) got the same six questions about taking over the website. One could read only the rebuilt
thread and files it named, the other only today's records tool and files it named.

| Question | Rebuilt thread | Records tool |
|---|---|---|
| Why comparisons have three layers | found | partly |
| Why the compare page gave way to a mock | **found** | **not found** |
| What is for later, and what it waits on | found, after opening item files | found |
| What is in hand and waits on Zach | mostly; found offers with no answer | mostly |
| How it first worked without a server | **found, with the date** | how, but not when or why |
| Where the mock's source is | found that it was only in a session's temporary folder | only the page's address |

One run of each, so this shows what each source holds, not a measured difference. The group summaries helped the first agent.

Both agents also reported the model page's offer as open though a commit had closed it: the checkout they read was a few minutes
behind, not the records.

**Where the rebuilt thread failed:** what is true now. Offers awaiting an answer sit inside "talk" entries with no mark when answered;
one question appears two or three times (its commit, its item, its later rewording); older entries read as current.

## Gaps nothing can rebuild

- The mock's earlier versions, and its source unless it still exists outside the repository: no branch holds it.
- Why the November changes were made: those commits say what changed, seldom why.

## Three messier threads (27 Dec, at Zach's ask)

| Thread | Entries | Commits | Dates | Where it stands |
|---|---|---|---|---|
| Fishing and hunting (W-69, W-73) | 512 | 336 | 10 to 28 Nov | frozen at build stage 5, behind the stable engine (W-111) |
| The engine's rework (W-43, W-112, WA) | 954 | 981 | 16 Nov to 11 Dec | stopped at Zach's word; 557 commits on `claude/arch-overhaul`, not on main |
| The population benchmark (L-104, W-201) | 913 | 861 | 10 Nov to 27 Dec | going on; its repeat runs held by the weekly limit |

**What they add to the website's trial:**

1. **They are one story** (Zach confirmed it, 27 Dec). The fishing build broke the prompt the benchmark was using (24 Nov); that opened both the stable engine and
   the overhaul the same morning. No thread shows this alone: each needs to show where it touched another.
2. **Two engines, and one side does not mention the other.** Zach, 27 Dec: this is on purpose (engine_lines.md). The benchmark changed the engine on its own branch (versions v0.1 to v0.2.3, 24 engine files) while
   the overhaul moved 288. Sixteen files are changed by both, and neither is on main. The benchmark's side says its changes are to be
   reapplied (W-223); nothing found on the overhaul's side mentions them.
3. **Ids that clashed put commits in the wrong thread.** On 23 Nov two sessions both used W-103 and W-105 to W-107. They were told apart
   here by words in their subjects, by hand (`not` in `threads.json`), so a few may still be misplaced.
4. **One level of groups is too few.** The overhaul's last group holds 486 entries. Groups have to nest.
5. **A plan left is as important as a plan followed,** and only shows when an entry is compared with the plan before it. The overhaul left
   its build plan within a day (review_9dec_encapsulation.md).
