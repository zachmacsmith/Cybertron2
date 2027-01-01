---
id: docs/cybertron2/proposals/bug_leads.md
kind: proposal
updated: "2027-01-01"
---
# Leads: what the checks find, sorted into the bug register by an agent, and the register's evidence built up over time

*proposal · discussion · `docs/cybertron2/proposals/bug_leads.md`*

> what the checks find, kept as leads, sorted into the bug register by one agent and looked into by another


**Status:** discussion (1 Jan 2027). Nothing built.
**Owner:** 37.4, the testing session (Zach, 1 Jan: "This looks like infra for the testing agent"); critic wrote it up.
**Thread:** [[WR-9 Leads from the checks, sorted into the bug register by an agent, and…|WR-9]], under the checks and their results ([[W4-5 How the engine's checks, their worlds, documents and results are…|W4-5]]), beside the bug register ([[W4-4 The engine bug register|W4-4]]). **Builds on:** `bug_register.md`, `test_infrastructure.md` (the run rules), `regular_sweeps.md`, [[LR-10 Bugs searched for in runs automatically and regularly, each noted…|LR-10]].

## In Zach's words (1 Jan; spelling corrected)

> Could part of the bug registry system be like a "possible leads" of different types / tiers that is automatically populated by things like the nightly full checks and the invariant checks on runs when they publish that I am exploring as well right now? Then I could have one agent that gets periodically woken up to check all these leads, and either put them under existing known bugs, open new potential bugs, or resolve as false positive which can itself be signal about if some of the checks aren't working? We could also have this agent (or a similar one) periodically wake up to check the bug registry and explore runs / code to find evidence for bugs, giving logged evidence for it or against / what seems to be causing it etc? Then this bug log is like a little information store for when building the next engine version that can draw upon them all

And on the worry that finding would outrun fixing:

> I just have building paused right now but when it continues it's fine if we find a lot of bugs. Finding too many bugs is inherently a better state than having not found them.

**What he asks for:**
1. Possible leads as part of the register, of different types or tiers.
2. Filled by themselves, from the nightly full checks and from the invariant checks on each run when it is published.
3. An agent woken from time to time that puts each lead under a known bug, opens a new possible bug, or settles it as a false positive.
4. False positives read as a sign that a check may not be working.
5. This agent, or one like it, woken from time to time to go through the register and look in runs and code for evidence for or against each bug, and its cause, and log it.
6. The whole as a store to draw on when the next engine version is built.
7. No holding back on finding: many bugs found is the better state.

Everything below is critic's design for these, to be questioned, not his decision.

## Summary

Three layers: **lead** (a check saw something; made by code, costs nothing) → **bug** (something is thought wrong; opened by an agent) → **evidence** (dated entries on the bug,
for, against, and on its cause).

## What the first rules showed (`82_journal_rules.md`, 1 Jan)

Ten rules over eleven runs made about **6,100 hits, from about a dozen causes.** One cause alone, a building's id shown to people, made 4,090. Nearly all were bugs already known. What was
left to judge was five groups: three new bugs, one false alarm, and two unexplained. So:

- **A lead is a group, never a hit:** one rule, one kind of break, one engine version, with a count, the runs, and three examples.
- **Code matches the known ones.** The agent reads only what matches nothing. That is what keeps it cheap.

## 1. Leads

One table kept by code, not a record each. A lead: the check that made it, kind, engine version, runs and counts, three examples (run, day, person, the lines), state, verdict.

| Kind | From | What it means | Goes to |
|---|---|---|---|
| **Impossible** | a rule from rows: the dead act, goods from nothing | the engine is wrong, or the rule is | the agent, first |
| **Unexplained** | asked for, not done, and not told why | often the interface | the agent |
| **Changed** | the bots' worlds differ before and after a change no one named | a fault or a change not written down | whoever made the change, at once |
| **Broken** | a test fails overnight | `main` is broken now | the builder at once: it does not wait for an agent's round |
| **Never happens** | code no world reaches, a setting no world uses, an act no one takes | unused, unreachable, or not understood | its own list, read when that feature is worked on |
| **Said** | a model asked about what seemed wrong to it ([[LR-10 Bugs searched for in runs automatically and regularly, each noted…|LR-10]]); an agent's reading | a hint | the agent, last |

A fault of the checks themselves or of the records (a branch's records not on `main`) is not a lead about the engine: it is a flag.

Kinds and not tiers: they say what the finding can prove, and who should see it. Order within a kind is by how many runs and people it touches.

**A known match is not silence.** A lead matched to a bug is raised again when it comes in a version said to be fixed, when its rate jumps, or when the break looks different from the bug's
own examples. Two bugs under one rule is what happened with the beds ([[BC-6 A member who chooses to sleep at home sleeps outdoors when the beds…|BC-6]] and [[B4-2 A guest who finds no bed sleeps outdoors and is not told why|B4-2]]).

## 2. The sorter

Woken when there is an unmatched lead, at most once a day; with none, no model is called. For each, one of:

- **a known bug:** a sighting on it, and the match taught to the code;
- **a new possible bug:** "suspected", after looking for one alike;
- **a false alarm:** only with the reason the check was wrong. It goes to the check's owner, and the check is mended in a commit of its own ([[DR-4 Two rules against tuning to pass checks|DR-4]]);
- **not known:** left open, with what would settle it. A right answer, not a failure: two of the first five were this.

**What the false alarms tell.** Each check keeps its score: leads, true, false, not known. Below about half true, it is mended or turned off. But a check that finds nothing may be perfect or dead, and false
alarms cannot show which: that needs planted faults (each rule already must have one).

**The danger is a real bug closed as a false alarm,** since nobody looks at it again. So one in ten is read again by another agent that does not see the first one's reason, and every false alarm on an "impossible".

## 3. The investigator

A different agent from the one that opened the bug, and a stronger model: the sorter decides what a thing is, this one finds out why. Once a week, two or three bugs, chosen in this order:
1. large, and could change a comparison between models on runs already published;
2. suspected, neither confirmed nor shut;
3. in a part the next version is about to rebuild.

It must look for what would show the bug is **not** real, or is not caused by what the entry says, and write that down even when it finds nothing.

**Evidence** is added to the bug by date and never rewritten:

| | |
|---|---|
| says | for, against, or about the cause |
| strength | made to happen in a tiny world; read in the code; seen in a run; a guess |
| where | run, day, person; or file, line and version |
| what | one or two sentences, and what was looked at without result |

**The best evidence is a tiny world in which the fault happens every time.** Line numbers die when the engine is rebuilt; a tiny world can be played on the new engine to see if the fault is still there, and becomes the test
that guards the fix (`bug_register.md` asks for one).

It never fixes, and it never sends a bug to be fixed ([[D5-11 A suspected engine fault found while reading runs is not sent to…|D5-11]]).

## 4. For the next version

Before a part is rebuilt, `bugs --part births` gives its bugs, the likely causes, the tiny worlds, and what was tried. Two things to add: bugs grouped by a **shared cause** ([[B4-1 An act planned after the day's units are used up is dropped without a…|B4-1]] to [[B4-3 Company named for work or a walk is dropped without a word|B4-3]] are all "asked for and dropped
in silence": one fix in one place, not three), and a list of what the new version must be played against.

## Order, with a stop after each

1. **Leads from the run rules,** grouped and matched, when a run is published. Needs the rules merged (pull request 202).
2. **One sorting by hand,** then by a middle model, on the eleven runs already read, with the answers hidden. Does it tell the three new bugs, the false alarm and the two unknown apart?
3. **The sorter on its own,** if it did.
4. **The investigator tried on three bugs:** one confirmed, one suspected, and one claim known to be false, mixed in.
5. The other kinds of lead.

## Open questions

1. One agent or two? Recommended: two roles. An agent that opened a bug looks for what agrees with it.
2. May the sorter open bugs without Zach? Recommended: yes, as "suspected".
3. Do old versions' runs get read? Recommended: yes for rules (seconds a run), and evidence only on versions whose results are still used.

## Alternatives considered

- **Each lead a record.** Thousands of files; the register would be unreadable.
- **An agent reads every hit.** Costly, and nearly all are known.
- **No leads: rules open bugs themselves.** The first results of a rule are often its own mistake (about 34 false alarms from two causes before the rules were mended), so the register would fill with false ones.

## Risks

- **A long register is not a fault** (Zach, above). The investigator's order is only about what its time goes on first; it is never a reason to look less or to leave a bug out.
- **Each rule sees only what someone thought to ask.** Interviews and plain reading stay needed for the rest.

## Affects

`bug_register.md` (the evidence entries), `test_infrastructure.md`, `regular_sweeps.md` (its bug sweep becomes this), the publishing step, [[LR-10 Bugs searched for in runs automatically and regularly, each noted…|LR-10]].

## History

- **1 Jan 2027:** written from Zach's message.
- **1 Jan 2027, later:** handed to the testing session with Zach's words and asks at the top; finding faster than fixing no longer counted as a risk, at his word.

## Sources

Zach's two messages of 1 Jan; `docs/review/38_space_engine/82_journal_rules.md`.
