---
id: docs/cybertron2/proposals/now_view.md
kind: proposal
updated: "2027-01-01"
---
# The "now" view: what is true of a thread, and of the project, at this moment

*proposal · discussion · `docs/cybertron2/proposals/now_view.md`*

> what is true of a thread, and of the whole project, at this moment: what is shown, what is missing


**Status:** discussion (1 Jan 2027). Nothing built.
**Owner:** critic · **Thread:** [[WR-3 Threads as running histories|WR-3]]. **Builds on:** `threads_as_history.md` ("Now is separate from then"), the written histories ([[WR-5 Building the records and agents tooling|WR-5]], [[OC-3 Make the histories cheap to keep up|OC-3]]).

## Summary

Zach, 1 Jan: "can we review the 'now' view. How does it work? Consider what would be needed as of now, what is provided, what gaps there are, if we are missing any design or systems".

A separate now view was designed on 27 Dec and was not built as one. What exists is the top of `open [[W-28 The Cybertron 2 website|W-28]]`, made by code each time, plus one typed line, "next". It is good at what happened lately and weak at what is true. The
history is getting a proper design; now is not. Proposed: one short **standing** written by the agent at work, everything else worked out, waiting made into links, and one page for the whole project.

## What it shows today

| Line | From | Good? |
|---|---|---|
| state (active, waiting, quiet ...) | worked out: an entry in the last few days, an open question, and so on | yes, but "active" means touched lately, not that someone is on it |
| what | the record's text | when there is any |
| next | typed by an agent, cut at 220 characters | the weak point: see below |
| open questions, offers, put off, threads under it | links | right where links exist; three shown, newest first |
| decided | links | the newest three, not the ones that bind |
| history, last entries | commits | yes |

## Measured (1 Jan, 100 live threads)

- **Next does too many jobs.** It holds where things stand, what is waited on, what comes next and some history, in one line. 21 threads have none; 13 are over 300 characters, so their end is cut off.
- **It goes stale quietly.** 17 name a question or thread that is already closed (some rightly, as history); 11 were last written two days or more before the thread's last entry.
- **Waiting on Zach is mostly prose.** 54 name Zach. 22 of those have no open question under the thread. `digest` lists 10 asks as his, of 146 open.
- **Work in flight is missing.** Six threads name a branch, and none shows its pull request. The checks thread ([[W4-5 How the engine's checks, their worlds, documents and results are…|W4-5]]) does not say that pull request 202 is open and waiting.
- **No view of the whole.** `status` is 197 lines and about 4,400 words, by owner.
- **Rules in force cannot be trusted.** 377 of 587 live decisions name no thread, and only ten name what they replace.

## Who asks, and for what

| | Needs | Today |
|---|---|---|
| **Zach**, coming back | what moved, what waits on me, what is running, what is stuck; the whole project in a minute | no such page |
| **An agent taking a thread over** | what exists and works, what is half done and where, the next step, what binds it, what not to touch | partly |
| **The same agent after its context is summarised** | what it was in the middle of | its summary, not the records |
| **An agent about to change something** | is anyone else in this area | no |

## The proposal

### 1. One thread's now

| Part | How | |
|---|---|---|
| **Stands** | written, two or three sentences: what exists and works today, and what does not yet. Not what was done | by the agent at work |
| **In hand** | worked out: branches and pull requests carrying the thread's name, whether checks passed, which agent and when last | code |
| **Waits** | links only: a question for Zach, another thread, a run, a usage limit, each with since when | typed as links |
| **Next** | written, one step, one sentence | by the agent at work |
| **Binds** | decisions, with the ones that limit the next step first | links, picked by the agent |
| **Open** | questions, offers, put off | code |

- **Written at the moments the history is:** when a step ends, when the agent stops, before its context is summarised. The same act writes both, so it is not one more chore.
- **It says how old it is:** "written 1 Jan; 4 entries since". Code marks it stale when something it names closes, its pull request merges, or a few entries pass.
- **Never both:** anything code can know is not typed, so the two cannot disagree. A sentence "waits on Zach" with no question behind it is refused at commit.
- **Small:** fits in about 200 words, never cut off mid-sentence.

**Example, [[W4-5 How the engine's checks, their worlds, documents and results are…|W4-5]]** (facts as of 1 Jan, evening):

> **Stands:** Ten rules can be read over any run's journal and find known faults again; a list gives every world one job. Neither is on `main`, and nothing runs them by itself.
> **In hand:** pull request 202, open; branch `claude/journal-rules`; the testing session, last today.
> **Waits:** on Zach, whether the rules go on ([[Q4-5 Whether the first journal rules earned going on|Q4-5]]), since 1 Jan. The bug leads ([[WR-9 Leads from the checks, sorted into the bug register by an agent, and…|WR-9]]) wait on this.
> **Next:** merge 202, then run the rules on each run as it is published.
> **Binds:** two steps, then stop and be judged ([[D4-128 The checks start with two steps, then stop to be judged|D4-128]]).

### 2. The project's now

One page, made by code from the standings, in this order: **waiting on you** (every one, oldest first, with what it holds up); **moving**; **stuck**, and on what; **changed since you last looked**. Threads not begun are a count, not a list.

### 3. What stays out

How it got here is the history's. The plan for later threads is not now. Nor is a model's guess at the standing: for a live thread the agent at work writes it. A quiet thread gets one only when someone opens it.

## What was missing from the design

1. **A now for the whole project.** Only the thread's was ever named.
2. **Waiting as a thing of its own,** with a who and a since. Today a wait is a word in a sentence.
3. **A link from a thread to its branch and pull request,** which code can make from commit trailers.
4. **Who is at work at this moment.** The agents list knows an agent's last commit, not whether it is running.
5. **Decisions that no longer hold.** Without it, "what binds this" stays a guess (also found by the build chat today).

## Order

1. In hand, from git and GitHub; waits as links; next no longer cut. Code only.
2. The project page, tried on Zach for a few days.
3. Stands and next written with the history step; three live threads first.
4. The test: a fresh agent given only the now view says what it would do next and what it must not do; the thread's own agent marks it.

## Open questions

1. Where does Zach read the project page: a file in the repository, the vault, or a page that opens on his phone?
2. Who is asked when a thread has no agent at work: no one until it is opened (recommended), or the sweep?

## Alternatives considered

- **Keep `next` and ask for it to be shorter.** Tried in effect since November; it drifts.
- **A model writes now from the entries.** It cannot know what the agent at work has in its head, and the trial's clearest failure was telling what is still true.
- **Take it from the history's last step.** The nearest: but that says what happened in the step, and grows; now must shrink.

## Affects

`tools/records_threads.py` (`open`), `status`, `digest`, the written histories, the records skill.

## History

- **1 Jan 2027:** written from Zach's question.

## Sources

Counts from the items and the thread database on 1 Jan; `threads_as_history.md`.
