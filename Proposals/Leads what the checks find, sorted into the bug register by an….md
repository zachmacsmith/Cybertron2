---
id: docs/cybertron2/proposals/bug_leads.md
kind: proposal
updated: "2027-01-02"
---
# Leads: what the checks find, sorted into the bug register by an agent, and the register's evidence built up over time

*proposal · partly accepted: D4-130, D4-131 · `docs/cybertron2/proposals/bug_leads.md`*

> what the checks find, kept as leads, sorted into the bug register by one agent and looked into by another


**Status:** partly accepted: [[D4-130 What the checks find is kept as leads, built as 37.4's ten changes to…|D4-130]] (37.4's ten changes), [[D4-131 When a bug is marked as fixed, every check whose failures led to it…|D4-131]] (a fixed bug's checks are run again). Leads, verdicts and the recheck are built on the branch `claude/blind-rules`; the sorter was tried blind (11 of 11 and 10 of 11); the nightly job is written and not merged; the investigator is not built.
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

## What 37.4 would change (1 Jan, for Zach to decide; nothing built)

From writing twenty more rules and reading their hits by hand (`docs/review/38_space_engine/83_blind_rules.md`). The three layers, groups and not hits, two roles, and
the tiny world as best evidence all stand.

1. **A new rule makes no leads until its first hits are read by hand.** One rule's first count was about 28,700 and another's 9,000, all false; a third's 20 came down to 6. With 24,323 hits in
   36 groups, one bad new rule would bury the rest. So a rule is on `trial` until read, then `trusted`, and only trusted rules feed the table.
2. **Every lead carries how many cases were looked at,** and a rule that finds nothing is written down too, with that number. Without it "its rate jumps" cannot be told from a longer run, nor "fixed" from
   "never came up".
3. **The worst mistake is a wrong match to a known bug, more than a wrong false alarm.** A match is taught to the code, so it repeats in silence. Six people hungry beside a full store looked exactly like a
   known, fixed bug ([[BC-38 Hungry people are not told a household rule kept the food back|BC-38]]) and were a new one ([[B4-4 One member sleeping without a fire makes the whole household's food…|B4-4]]). So a match is to a kind of break, never to a whole rule; one matched group in ten is re-read too; and when one kind hides two causes, the rule is split.
4. **The sorter needs the run and the code, so it may not be a cheap model.** Telling [[B4-4 One member sleeping without a fire makes the whole household's food…|B4-4]] from [[BC-38 Hungry people are not told a household rule kept the food back|BC-38]] took the night's ledger and the function that shares food; three examples would not have done it. Try a
   middle and a strong model on the same leads before choosing. The two roles are kept apart because one should not judge what it opened, not because one is cheaper.
5. **Fewer kinds.** A test that fails overnight, and a change nobody named, go to whoever made the change, as the draft says; they become leads only if nobody has explained them a day later. "Never happens" goes to
   the trials' list (`mechanic_trials.md`). That leaves impossible, unexplained and said.
6. **The nightly job makes the leads, not the publishing step.** Publishing happens on many machines; each would write to one file on `main`, and a slow or failing rule would sit in the way of an upload. The nightly job reads
   what was published since, one writer, a day later at most. Not checked: that it can reach the data set.
7. **Leads and verdicts are two files.** Leads are rebuilt from the runs whenever a rule changes; verdicts are written once and kept. In one table, mending a rule would wipe or strand what was decided.
8. **Keyed by commit, not by version name.** Wealdmarch 10 to 14 say 0.2.2 in their own files and the register calls the same commit 0.1.1; four of the eleven runs carry no version.
9. **Rates before and after a version are evidence the code can write itself,** on every bug with a rule: no agent needed, and it is what says a fix worked.
10. **Step 2's test has to be blind in fact.** The answers are in the register and two notes, which an agent would find by searching. It needs a checkout from before them, and the six new bugs of 1 Jan are the better
    test, [[B4-4 One member sleeping without a fire makes the whole household's food…|B4-4]] above all.

**How much work there would be for the sorter:** eleven runs fed in one by one gave 36 groups; the last six runs brought 4, 2, 0, 1, 0 and 1 new ones. So it is woken by a new lead, not by the clock, and rarely.

**Order I would take:** read the twenty trial rules' hits until each is trusted or dropped; then the leads and verdicts files made by a command on the eleven runs; then the blind test of the sorter; then the nightly job.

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

- 1 Jan 2027: accepted in part: [[D4-135 The sorter of leads runs by itself, and the investigator that gathers…|D4-135]] (The sorter of leads runs by itself, and the investigator that gathers evidence o).
- 1 Jan 2027: accepted in part: [[D4-133 The run rules|D4-133]] (The run rules (pull request 202) and the leads branch are merged, and the leads').
- 1 Jan 2027: accepted in part: [[D4-131 When a bug is marked as fixed, every check whose failures led to it…|D4-131]] (When a bug is marked as fixed, every check whose failures led to it is found and).
- 1 Jan 2027: accepted in part: [[D4-130 What the checks find is kept as leads, built as 37.4's ten changes to…|D4-130]] (What the checks find is kept as leads, built as 37.4's ten changes to the design).
- **1 Jan 2027:** written from Zach's message.
- **1 Jan 2027, later:** handed to the testing session with Zach's words and asks at the top; finding faster than fixing no longer counted as a risk, at his word.
- **1 Jan 2027, later still:** taken on by 37.4, who adds ten changes for Zach to decide; the design above is left as critic wrote it.
- **1 Jan 2027, evening:** built on `claude/blind-rules` ([[D4-130 What the checks find is kept as leads, built as 37.4's ten changes to…|D4-130]], [[D4-131 When a bug is marked as fixed, every check whose failures led to it…|D4-131]]): `python3 -m checks leads`, with what the rules found in `docs/cybertron2/leads/runs/`, verdicts in `verdicts.yaml` and what waits in
  its `README.md`. `leads new` reads published runs not read yet; `leads bug ID RUN` runs a bug's checks again and says still there, gone, or cannot tell (too few cases to expect it).
- **1 Jan 2027, night:** the sorter tried blind on twelve leads (`docs/review/38_space_engine/84_sorter_trial/`): the strong model 11 of 11, the middle one 10 of 11. The rules read 26 published runs they had
  never seen; that turned up two mistakes in the reader and one rule, both mended.
- **1 Jan 2027, sorter and investigator built ([[D4-135 The sorter of leads runs by itself, and the investigator that gathers…|D4-135]]; pull request 206):** each is a brief in `.claude/skills/` and a few commands. The sorter is a scheduled task, daily at 07:21 UTC, after the
  nightly checks; the investigator weekly, Tuesdays at 09:27 UTC, two bugs at most. Both stop at once where there is nothing to do, though a session still starts to find that out. First live sort, on
  Sonnet: four leads that had grown commoner, three known bugs and one new ([[B4-17 A Haiku villager's memory of a stretch is cut at 150 words…|B4-17]]); 37.4 opened the lines of each and all four held. 131,000 tokens, five and a half minutes.
  A first test fire found the task had no repository; Zach added it to both on 2 Jan, and both now start with it ([[Q4-11 The sorter's and the investigator's scheduled tasks need the…|Q4-11]]). The sorter was moved to 13:21 UTC the same day: the nightly job, set for 03:17, really starts near 11:00.
- **1 Jan 2027, the investigator's first two bugs:** memory lost when a person's model changes ([[B4-5 A person whose model changes loses the memory they wrote, most often…|B4-5]]) is confirmed, with a small world that shows it. The morning that seemed to lose words ([[B4-16 When the disk is full a run plays on with rows missing from its…|B4-16]]) was
  wrongly written up by 37.4: the record lost rows, most likely on a full disk, and nobody lost a word. Looking first for what would show a bug is not real is what found it. 155,000 and 165,000 tokens, 14 and 18
  minutes. 37.4 ran both small worlds again.
- **2 Jan 2027, woken only by leads ([[D4-137 The sorter runs at most once a day, and only when a lead waits for it|D4-137]]):** Zach asked that it not run in times without work, and named commits or new leads as the sign. Leads were taken: commits alone make none, only newly published
  runs or changed rules do. The nightly job, which calls no model, starts the session when a lead waits (pull request 211). It needs two secrets from Zach ([[Q4-13 The sorter needs an API trigger, and its address and token saved as…|Q4-13]]); until then the daily clock stays.

## Sources

Zach's two messages of 1 Jan; `docs/review/38_space_engine/82_journal_rules.md`.
