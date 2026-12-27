---
id: docs/cybertron2/proposals/thread_flags.md
kind: proposal
updated: "2026-12-27"
---
# Flags: questions and alerts attached to threads, and one inbox for each agent

*proposal · discussion · `docs/cybertron2/proposals/thread_flags.md`*

> flags: questions and alerts attached to threads by agents or automated checks, an inbox made from them, and the check that asks what an older thread worried about


**Status:** discussion (nothing built)
**Owner:** critic · **Thread:** [[WR-4 Agents that register themselves, standing roles, and how agents read…|WR-4]]
**Builds on:** agents that register themselves (`agents_registry.md`), returning ideas (`threads_as_history.md`)

## Summary

One small new thing, a **flag**: a line attached to a thread, by an agent or an automated check, that whoever works on the thread must look
at and settle. An agent's inbox is not a second system: it is the flags on its threads and those sent to it. Kept in the repository;
Claude Code's own messages between sessions are used only to wake an agent that must act now.

## Why

- **The shared board cannot say what was read.** It is 1,816 lines and 28,600 words. Most posts name who they are for, and nothing shows whether
  they saw it. Its own rule is hand-offs only ([[D2-239 Zach's views and the hand-offs|D2-239]]).
- **Work is started without what an older thread already knew.** See the trial below.

## A flag

| Part | |
|---|---|
| On | a thread (usual), or an agent or a role |
| From | an agent, a person, or a named check |
| Kind | question, looks like (an older thing), concern, note |
| Line | under 30 words, written so it can be read out to Zach as it is |
| Evidence | the quoted words, and where they are |
| Group | optional: the pool of related flags it belongs to |
| Write-up | optional: a path to a longer file |
| State | open, asked of Zach, settled, rejected; with who and one line of why |

- **Different from an ask (Q-).** An ask needs Zach. A flag is for the agent; the agent settles most and raises with Zach only what is his.
  It then becomes an ask, linked.
- **Attached to the thread, not the agent, by default.** Agents stop and are replaced; the next one on the thread sees the same flags.

## When an agent sees them

1. Opening a thread: open flags come first.
2. Any records command or commit: one line, "2 new flags on [[WA-2 Time within a day as a spine seam|WA-2]]". This works in every session, unlike hooks.
3. Before a thread is marked built or done: every open question must be settled or rejected. The only place it blocks.
4. **Urgent only:** the sender also sends a Claude Code session message, holding just the flag's id. The repository cannot wake an idle agent.

GitHub's checks can post a flag, but not tell an agent about it: the agent meets it at its next command.

## The first automated check: older things

Runs when a thread or idea is opened, and again when its design is written. For each likely match it asks two questions:

- **Is it the same thing?** Suggest one of: fold the older one under this, keep apart and link, close the older one.
- **What did the older one worry about that this one never mentions?** At most two, each quoted, each searched for in the new work first.

A rejected pair is remembered and not raised again.

### Trial (27 Dec, one middle model, three pairs, 1 min 9 s)

It gave six forgotten questions; two it marked high confidence, and the quotes of those checked were exact.

| Newer thread | What it asked |
|---|---|
| Time within a day ([[WA-2 Time within a day as a spine seam|WA-2]]) | Does night work use up something for light (firewood, tallow), or is darkness only a penalty? |
| Claims leave the engine ([[LE-1 Claims leave the engine and become what people say, mark or write|LE-1]]) | Do bystanders see a deal broken, or only the two parties? |
| The engine overhaul ([[W-112 Priority thread b|W-112]]) | When a feature is switched off, what checks that its signs and prompt words go too? |

It also advised folding the packages thread ([[W-43 The engine as feature packages|W-43]]) under the overhaul, the times-of-day note ([[L-102 Acting at different times of the day, as one general system|L-102]]) under [[WA-2 Time within a day as a spine seam|WA-2]], and keeping [[L-106 MAJOR what the engine remembers and settles for agents, and…|L-106]] apart, since it also
covers memory. Whether the questions are worth asking is Zach's to judge. The cost: about 190,000 tokens for three pairs, because it read whole proposals.

## Keeping it from swamping the work

No fixed limits on flags (Zach, 27 Dec: "arbitrary limits isn't something we should set but more just about limiting the systems that raise them").
A cap hides a pile without mending its cause.

- **Limit the source.** A check runs at set moments (a thread opened, its design written, an old thread tidied), not all the time. Its cost and
  how many of its flags proved useful are shown, and Zach decides whether it goes on.
- **Pool what is related.** Flags about the same thing become one group with one line, linked to its members, and settled together. The
  group is itself a link between the threads it touches.
- **Never in the way.** Flags show as one line until opened. They stay out of Zach's questions unless an agent working on that thread raises one.
- **A quiet thread's flags stay quiet.** They wait with the thread and come up when someone returns to it.
- **Tidying old threads is its own job,** run now and then, not mixed into live work.

**If they pile up, ask which of three it is:**

| Cause (Zach's) | How it would show | What to do |
|---|---|---|
| Made faster than one person can answer | many at once, from few threads, while agents run alone | agents settle more themselves; ask in groups |
| Too many false alarms | most looked at are rejected | change or stop that check |
| Not grouped | many on one subject | pool them |

**The open questions today (Q-, 172) look like the first and third.** 132 of them were made in two weeks (45 from 23 to 29 Nov, 87 from 7 to 13 Dec, when
agents ran through the night). Eight threads hold 91; one paused thread holds 29. 58 sit on threads nobody is working on. How many were
never worth asking cannot be read from the records, since they do not mark it.

- **Not built:** channels, private messages, read receipts, threads of replies. A flag has one answer. Talk that needs more is a thread or a session message.
- **The board** stays for announcements to everyone, or goes once flags work.

## Why the repository and not only Claude Code's messages

| | Repository | Claude Code messages |
|---|---|---|
| Outlasts the session, and any agent sees it | yes | no |
| Linked to threads, searchable, counted | yes | no |
| Works for automated checks | yes | needs a session to send it |
| Wakes an idle agent | no | yes |
| Private | no: the repository is public | yes |

## Open questions

1. Do the three trial questions feel like ones worth being told?
2. May an agent fold an older thread by itself when the check is sure, or always ask? Recommended: ask, until the rejection rate is known.

## Alternatives considered

- **An inbox file for each agent:** lost when the agent is replaced; the same message copied to many.
- **GitHub issues or notifications:** outside the records, and agents do not read them unless told to.
- **Channels, as people in the engine's worlds talk:** nothing here has yet needed one.

## Affects

`tools/records.py`, the records skill, `docs/coord/BOARD.md`, [[WR-3 Threads as running histories|WR-3]], [[WR-4 Agents that register themselves, standing roles, and how agents read…|WR-4]].

## History

- **27 Dec 2026:** written from Zach's ideas: a question or alert attached to a thread by other agents or automated systems, "Hey this automated
  system said this looks similar to this previous thing we did, did we forget about X?", an inbox, and "I wouldn't want to overbuild". Zach
  leans to keeping it in the repository ("I would have control").
- **27 Dec 2026:** the caps and the 14-day lapse removed at Zach's word; sources limited, related flags pooled, three causes of a pile told apart.

## Sources

Zach's messages of 27 Dec; `docs/coord/BOARD.md`; [[L-102 Acting at different times of the day, as one general system|L-102]], [[L-106 MAJOR what the engine remembers and settles for agents, and…|L-106]], [[L-133 The engine as feature packages postponed, kept in mind|L-133]], [[W-43 The engine as feature packages|W-43]] and the proposals they name.
