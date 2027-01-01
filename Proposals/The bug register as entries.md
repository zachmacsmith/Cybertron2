---
id: docs/cybertron2/proposals/bug_register.md
kind: proposal
updated: "2026-12-27"
---
# The bug register as entries

*proposal · partly accepted: DR-3, DR-5 · `docs/cybertron2/proposals/bug_register.md`*

> each bug one formatted entry, a new kind of record, so tools can search and link them; bugs.md made from them


**Status:** partly accepted: [[DR-3 The bug register is a set of formatted entries that tools can search…|DR-3]] (entries, not one file), [[DR-5 Every bug has an identifier and says which engine version it was…|DR-5]] (identifiers, version found in, fixes as entries); the rest is being built as scoped (Zach, 27 Dec: "Hand it over")
**Owner:** 37.4 (the register, [[W4-4 The engine bug register|W4-4]]); written by critic · **Thread:** [[W4-4 The engine bug register|W4-4]]
**Builds on:** `docs/cybertron2/bugs.md` ([[D4-125 A fault found in the engine or its interface is written into the bug…|D4-125]]), `wiki_versions.md` (site), `engine_lines.md`, `regular_sweeps.md`, [[LR-10 Bugs searched for in runs automatically and regularly, each noted…|LR-10]]

## Summary

Two kinds of entry. A **bug** says what is wrong and where it was seen. A **change** says what was done to the engine and names the bugs it fixes. Everything else,
whether a bug is fixed, which versions have it, a version's changelog, is worked out from these two and never typed.

## 1. A bug (`[[B4-12 Carrying on a half-built weir by the act that began it is refused…|B4-12]]`)

One file in `docs/cybertron2/items/`. The id carries its session, so two agents never clash.

| Field | | |
|---|---|---|
| title | what happens, in the world's words | needed |
| kind | engine, interface or report | needed |
| seen | one line a sighting: run, day, person, **engine version and commit**. The first is where it was found | needed; the version is read from the run's record, not typed |
| sure | suspected, confirmed, not a bug; and who said so | needed |
| part | fire, stores, births ... | needed |
| code | file and line, at which commit | when read |
| size | small, some, large: does it change results | when known |
| checked | versions whose code was read for it: yes or no, with the line | when done |
| breaks | the decision or data it contradicts | when known |
| only for | the models it affects, if not all | if so |
| for readers | plain title, what happens, what to be careful of | before it is shown in the wiki |
| same as | another bug, when two are one | if so |

"Fixed" is not here: a bug is fixed when a change says so.

## 2. A change (`E4-7`)

One file for each change to what the engine does or tells people. It goes in the same pull request as the code.

| Field | |
|---|---|
| line | frozen or next (`engine_lines.md`). A fix put in both is two changes, naming the same bug |
| kind | number (from, to), rule, message or fix |
| part, size | the engine part; headline or detail |
| what | one line in a reader's words |
| fixes | the bugs, by id: whole, or in part with what is left |
| guard | the test seen to fail before and pass after, or "none" and why |
| touches | the tables and functions altered (`engine/data.PHYSICS.farming.rot`), so a script can find a changed value that no entry names. Needed for a number; asked for by site |
| causes | bugs later traced to it |
| version | empty until a release fills it in |

### What counts as a change

Not every edit. **An entry is made only when a run could go differently or a person be told something different:** a number, a rule, an act, a message, a fix. Moving code
about needs none: the pull request says "no change to the rules", and the behaviour check shows it.

- **One entry for one thing a reader would notice,** however many commits made it. Commits point to the entry.
- **Each has a part** (fire, farming, births ...), the same list as bugs use, **and a size:** headline or detail.
- **A version's page has three depths:** a paragraph on what is different, by an agent; the headlines under each part; every detail, folded away.
- **A new 0.x also says what cannot be compared** with the version before.
- **A system replaced whole** is one headline, "how it works now", with a link to its wiki page. Its small differences are not listed one by one.

**The first big one is 0.2.0.** From 0.1.1 to the overhaul's branch is 274 commits to the engine, most of them moving code (27 Dec). Changes there were not written as entries, so
its list is made once, afterwards: the commits that say they change behaviour, the tables compared by script, the features new since, and an agent's reading of each part. **Can the
records alone give it? Tried on 0.1.1** (27 Dec), whose changelog was made by reading the code: all 5 rules, all 7 fixed faults and all 16 numbers are named (some as the setting behind them, not the effect a reader sees) in commit messages and decisions, with
the reason, and about eight more small changes that the changelog leaves out. Not a blind test (the answers were known), and 0.1.1 had 27 commits and a kept log; the overhaul has ten times as many and was
written up for its builders. So: the records for what and why, the code compared to catch what they miss, and where the two disagree the code is right. It says on its face
that it was put together afterwards and may miss things. From then on entries are made as work is done.

## 3. What is worked out

For each bug and each version:

| Shown | When |
|---|---|
| **has it** | seen in a run of that version, or its code was checked |
| **probably has it** | a later version on the same line, with no fix since |
| **fixed** | a change on that line that fixes it is in this version or an earlier one |
| **not checked** | anything else: an older version, or the other line |
| **came back** | seen in a version after its fix. Raised as a flag |

A version's changelog is its changes. Its known faults are the bugs it has. A bug's page shows every sighting, check and fix in date order.

## 4. Its life

1. **Found,** by an agent, a sweep, a test world or an interview. The tool looks for one alike first: if there is one, this is a sighting on it.
2. **Confirmed,** when the code is read and a run shows it. An agent may do this, named.
3. **Sent to be fixed,** on Zach's word ([[D5-11 A suspected engine fault found while reading runs is not sent to…|D5-11]]), and after the overhaul ([[D4-125 A fault found in the engine or its interface is written into the bug…|D4-125]]).
4. **Fixed,** by a change. Not until the code is merged; not in a version until released.
5. **Came back,** or shut as "not a bug" or "same as". Never deleted.

## 5. What agents type

- `bug new "title" --run R --day 8 --part births`: version and commit filled in from the run.
- `bug seen [[B4-12 Carrying on a half-built weir by the act that began it is refused…|B4-12]] --run R2 --day 3` · `bug check [[B4-12 Carrying on a half-built weir by the act that began it is refused…|B4-12]] --version 0.1.0 --yes run.py:705`
- `bugs [--version 0.1.1] [--part fire] [--open]` · `open [[B4-12 Carrying on a half-built weir by the act that began it is refused…|B4-12]]`
- `change new "what" --fixes [[B4-12 Carrying on a half-built weir by the act that began it is refused…|B4-12]] --line next --guard tests/...`
- **A pull request that touches the engine's files needs a change entry, or the line "no change to the rules"** with the behaviour check agreeing.

## 6. What moves in

- **40 bugs, ready.** The site's check read each in both benchmark engines (0.1.0, 0.1.1): the 24 in `bugs.md`, 9 of its smaller ones, and 7 already fixed in 0.1.1. Today `bugs.md` names an engine version
  only a few times in all; this check supplies it.
- **7 changes,** for the seven fixed, and the rest of 0.1.1's changelog (16 numbers, 5 rules).
- **Later, as "suspected":** the 33 from the craft lines ([[Q-229 Which of the 33 suspected engine faults found while writing the craft…|Q-229]]), the inventory's ([[Q-49 Engine bugs found by the package inventory|Q-49]]), fishing's ([[Q-79 Whether to fix the fishing bugs the live runs exposed|Q-79]]). Each must first be checked against the 40.
- `bugs.md` becomes a page made from the entries.

## 7. Who builds what

| | Who | When |
|---|---|---|
| Both kinds of entry (bug, change) in the records tool: ids, commands, checks, what is worked out, the pull-request check; the 40 bugs moved in; `bugs.md` made from them | the records build ([[WR-5 Building the records and agents tooling|WR-5]]) | next, before placing loose entries |
| The version registry (one file a version: number, commit, file hashes, old names); the release script; the comparison of tables; the wiki script; 0.1.1's changes written as entries | site ([[W-28 The Cybertron 2 website|W-28]]) | registry and scripts now; the entries once the kinds exist |

One session edits `tools/records.py`, so the two do not collide. They meet at a change's `version` and `fixes`. Neither puts anything on Hugging Face without Zach's go-ahead.
0.2.0's list is not made until that version is nearly ready.

## Open questions

The recommended answers are taken as defaults while it is built.

1. May an agent confirm a bug? Recommended: yes, named; Zach's word is needed only before a fix.
2. Must every fix have a guard? Recommended: yes, or a reason why not.

## Alternatives considered

- **"Fixed in" typed on the bug:** simple, but it falls out of step with the changelog, and cannot say "fixed on one line, not the other".
- **A fix as a note on the bug:** then a change that mends three bugs is written three times.
- **GitHub issues:** searchable, but outside the records. **One table:** two agents adding at once conflict. **A directory apart:** ids, links, search and checks built twice.

## Affects

`tools/records.py`, `docs/cybertron2/bugs.md`, `wiki_versions.md` §1 and §2, `engine_lines.md`, `test_infrastructure.md` §4 (guards), [[W4-4 The engine bug register|W4-4]], [[W4-5 How the engine's checks, their worlds, documents and results are…|W4-5]], [[W-28 The Cybertron 2 website|W-28]], [[LR-10 Bugs searched for in runs automatically and regularly, each noted…|LR-10]], [[LR-12 Build the bug register as entries, a new kind of record|LR-12]].

## History

- **27 Dec 2026:** written from Zach's note ([[DR-3 The bug register is a set of formatted entries that tools can search…|DR-3]]).
- **27 Dec 2026:** three fields added for the wiki made from this register (`wiki_versions.md` §2, site): stands in, for readers, only for. Its 40 checked faults can move in.
- **27 Dec 2026:** scoped in full at Zach's asking ([[DR-5 Every bug has an identifier and says which engine version it was…|DR-5]]): fixes are entries of their own, and whether a bug is fixed is worked out from them. Replaces the typed "fixed", "fixed in" and "stands in".
- **27 Dec 2026, later:** what counts as a change, after Zach asked if every change can realistically be listed, and suggested grouping by area for big versions.
- **27 Dec 2026, later:** at Zach's question, the records tried as the source for a past changelog, on 0.1.1.
- **27 Dec 2026, later:** Zach: "Hand it over". Both kinds of entry go to one builder.

## Sources

`docs/cybertron2/bugs.md`; Zach's message of 27 Dec.
