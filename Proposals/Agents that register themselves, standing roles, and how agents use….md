---
id: docs/cybertron2/proposals/agents_registry.md
kind: proposal
updated: "2026-12-27"
---
# Agents that register themselves, standing roles, and how agents use the records

*proposal · discussion · `docs/cybertron2/proposals/agents_registry.md`*

> agents that register themselves on their first record, standing roles, subagents logged under their parent, short ways to read a thread, and the repository's main areas


**Status:** discussion (nothing built)
**Owner:** critic · **Thread:** [[WR-4 Agents that register themselves, standing roles, and how agents read…|WR-4]]
**Builds on:** the session registry flagged on 9 Dec ([[LR-2 The records tooling's session registry|LR-2]]), threads as history (`threads_as_history.md`), ids that carry their session ([[DV-1 Every new record id|DV-1]])

## Summary

An agent should never have to register. The first time it writes a record, the tool sees a session it does not know, gives it a
code, and lands that on `main`. From then on its records, commits and subagents are logged under it. A **role** (reviewer, bug
finder) is separate from the **agent** that holds it today. Agents read threads as folders of small files, and scripts read them as JSON lines.

## What happens today (measured 27 Dec)

- **Joining means editing code and rule files.** On 8 Dec the critic's code went in by editing `tools/records.py`, `CLAUDE.md` and
  the records skill, twice, from two branches; the builder's the same way, also twice. Zach, 9 Dec: "Why is a new session changing
  the records.py? Is there not a way to tool call register yourself?" It was flagged for later and not built.
- **The bench session never got a code,** on any branch. It is the second busiest committer since 7 Dec, and 79 of the 87 records
  it made in that time have plain numbers. So the clash [[DV-1 Every new record id|DV-1]] was meant to end is still possible for it.
- **Work goes unnamed:** 331 commits since 7 Dec carry no agent, and 33 say "review (no session code)".
- **Subagents leave no trace** in the records, unless the agent mentions them.
- **The hooks cannot be relied on.** The session brief and the stop check are hooks, and they do not run in a session opened with two
  repositories, such as the one that wrote this. Anything that must happen has to live in the tool or in git.

## 1. The registry

- **One small file per agent,** in `docs/cybertron2/agents/`: code, name, role, model, started, last seen, threads, state.
- **Automatic.** The tool knows its session from an environment variable (`CLAUDE_CODE_REMOTE_SESSION_ID`: present here, not in the
  public documentation, so a random token kept in the checkout is the fallback). No file for it: it makes one.
- **A clash cannot happen.** A code is taken only when its file lands on `main`, and git accepts only one of two pushes that race.
  The loser takes the next code and tries again. Codes grow past one letter.
- **The number series belongs to the agent, not the role.** Two reviewers at once then never share numbers.
- **The session's own id is stored only as a fingerprint:** the repository is public ([[D2-280 Commits carry no Claude-Session line|D2-280]]).
- **The list in `CLAUDE.md` and the skill goes;** `records agents` prints it.

## 2. What is logged without anyone writing it

| What | How |
|---|---|
| Records and commits | the agent's code, added by the tool; a check on the pull request names commits that lack one |
| Subagents | Claude Code already keeps a small file for each (task, type, model). `records commit` reads the new ones and logs them under their parent, as `R.1`, `R.2`, with the thread |
| Last seen, and what it is on | from its last record or commit |
| Runs it started | the experiments table ([[DE-2 Runs stay in one flat list on the Hub. An experiments table kept in…|DE-2]]) |

A subagent's full report is not copied, since the repository is public. Its task line is, so it must be written as if public.

## 3. Roles and starting or stopping agents

- **A role is one file:** its job, what it reads, what it may write, which model, when it runs, what it must leave behind. Kept in
  `.claude/agents/`, the same file also works as a subagent type.
- **Three ways to run one:** by hand; on a schedule (a cloud scheduled task: a new session each time, at most hourly); or on an event
  (a pull request opened, a run published).
- **First roles worth having:** the reviewer of pull requests; the bug finder, which reads new runs ([[LR-10 Bugs searched for in runs automatically and regularly, each noted…|LR-10]]); the record keeper, which
  matches returning ideas and writes outlines.
- **Limits a role needs:** a bug finder may file a suspected bug, never fix it ([[D5-11 A suspected engine fault found while reading runs is not sent to…|D5-11]]). Each has a usage cap, and says when it did not
  run: the weekly refresh of the Cybertron Desk page failed on 20 Dec at the usage limit, and no record says so.
- **Stopping:** the registry can say an agent should stop, and the tool refuses it further records. Only the session tools can actually
  stop a running one. A managing agent with those tools does both.
- **When an agent stops with work open,** its threads are listed as having no one on them.

## 4. How agents read and write threads

Different jobs need different ways in:

| The agent wants to | Way in |
|---|---|
| start work on something | one page: what it is, what is true now, the last few entries, asks, past ideas that bear on it |
| look around | folders of small files, with `ls`, `cat` and `grep` as for code |
| find something | one search over entries and items |
| analyse | the same data as JSON lines, with a short page of fields, for its own scripts |
| write | few verbs: note, new, link, set, commit. Append only, except a thread's state |

- **Size is the main fault today.** On the engine overhaul, `tree` prints 8,383 words, `surface` 6,070, `pack` 3,036. Every command should stay
  under about 400 words and end with how to see more.
- **Better tools than searching by word** are in `threads_as_history.md`, "Tools that use the layers"; folders are the floor under them.
- **Real folders rather than a `cd` of our own.** Agents already know the file commands. The folders are made from the records when needed
  and not committed, so they cannot go stale in git or conflict.

**Messages and alerts:** `thread_flags.md`.

## 5. The main areas of the repository

The 75 unfinished threads, sorted by hand, one area each. The top of the tree today is 100 threads with no parent, 33 of them unfinished.

| Area | Unfinished |
|---|---|
| Life in the world: food, water, crafts, livelihoods, what people sense | 19 |
| The engine: the overhaul, versions, time | 16 |
| Experiments and benchmarks | 16 |
| Making worlds: land, peoples, generation | 10 |
| Records and agents | 7 |
| Testing: checks, bugs, automatic worlds | 5 |
| The website and pictures | 2 |

- **Testing and the records are mixed today:** both sit under one thread ([[WR-1 Record-keeping to enforcement redesign|WR-1]]). They should be two.
- **Prompts and what agents are told has no area.** It set off the pause in fishing and the overhaul, and sits scattered.
- An area is a fixed shelf, not a thread: it never finishes. A thread has one home area and may link to others.

### The threads about the process of building

By "main metathreads" Zach meant these: "threads about the process of building itself, and not just the thing we are building".

| Process | Threads | Where it is |
|---|---|---|
| Records and history | [[WR-1 Record-keeping to enforcement redesign|WR-1]], [[W-65 The records system|W-65]], [[WR-3 Threads as running histories|WR-3]], [[WE-1 Records reach main by themselves|WE-1]] | two old parents out of date; [[WR-3 Threads as running histories|WR-3]] and [[WE-1 Records reach main by themselves|WE-1]] current |
| Managing agents | [[WR-4 Agents that register themselves, standing roles, and how agents read…|WR-4]], [[LR-2 The records tooling's session registry|LR-2]] | proposal only |
| Checking code: CI, nightly, replays | [[WB-1 Report-only CI for code|WB-1]], [[WB-2 The replay safety net|WB-2]], [[WB-4 Direct-proof checks from neon's invariant proposal|WB-4]], [[WA-6 Checks and CI for the overhaul|WA-6]] | running; pull request 138, which found four faults, open since 9 Dec |
| Finding bugs, automatic worlds | [[W4-4 The engine bug register|W4-4]], [[W4-5 How the engine's checks, their worlds, documents and results are…|W4-5]], [[LR-10 Bugs searched for in runs automatically and regularly, each noted…|LR-10]] | current; waits on Zach ([[Q4-4 Whether to adopt one structure for the engine's checks, their worlds…|Q4-4]]) |
| Engine versions and comparable runs | [[W-111 Priority thread a|W-111]], [[W-223 Engine versions and a running log of every engine change and why, on…|W-223]] (bench's branch only), `engine_lines.md` | in two places that do not know of each other |
| Experiments: planned, run, labelled, kept | [[DE-2 Runs stay in one flat list on the Hub. An experiments table kept in…|DE-2]], [[L-147 Live runs kept durably as soon as they finish|L-147]], [[LR-5 Experiments linked to threads|LR-5]], [[LR-11 Runs on Hugging Face labelled by what they are for|LR-11]] | decided in part; no thread of its own |
| How design is done: from idea to spec to build | [[W4-2 Every engine mechanic and every proposed extension audited against…|W4-2]], [[W-68 Writing 37.2's decisions into the spec (about 52 missing)|W-68]], [[W-63 The audit of work started and left, and the triage of open asks and…|W-63]], [[W-113 Consolidating 37.4's threads and the open asks|W-113]] | quiet; waits on Zach |

## Order

1. The registry, automatic codes and commit names. Small, and everything else leans on it.
2. Subagents logged at each commit.
3. The seven or eight areas, then folders and short pages.
4. Returning ideas as the first standing role, then the bug finder.

## Open questions

1. Are the areas right, and should prompts be one?
2. May agents be started by another agent, or only by Zach? Recommended: scheduled roles he has approved run by themselves; any other
   new session is his to start.
3. When a role changes hands, does the new agent keep the name (critic) and take a new code? Recommended: yes.

## Alternatives considered

- **Registering by a hook at session start:** fails in sessions with two repositories.
- **A database or outside service:** real-time, but another thing to run and out of git; pushes to `main` settle the races already.
- **Agent teams and the agents view in Claude Code:** kept on one machine, as documented, so no view of cloud sessions.

## Affects

`tools/records.py`, `CLAUDE.md`, the records skill, `.claude/agents/`, [[LR-2 The records tooling's session registry|LR-2]], [[LR-10 Bugs searched for in runs automatically and regularly, each noted…|LR-10]], [[WR-1 Record-keeping to enforcement redesign|WR-1]], [[WR-3 Threads as running histories|WR-3]], [[DV-1 Every new record id|DV-1]].

## History

- **27 Dec 2026:** written from Zach's note: "maybe an agent can register itself with a single commit, and so we have a registry of
  agents that are working on the repo (which automatically sorts out all the records id stuff etc) and then different agents can have
  designated roles, like the reviewer etc." (spelling corrected), and Zach's two questions, on managing agents and on interfaces.
- **27 Dec 2026:** the process threads listed apart from the areas of the thing being built.

## Sources

Zach's message of 27 Dec; [[LR-2 The records tooling's session registry|LR-2]]; commits 1afd64a0, 900d123f, d394b7f6, 0a1998fe (registrations by hand); Claude Code's pages on hooks,
subagents, cloud environments and scheduled tasks (read 27 Dec).
