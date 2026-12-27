---
id: docs/cybertron2/proposals/bug_register.md
kind: proposal
updated: "2026-12-27"
---
# The bug register as entries

*proposal · partly accepted: DR-3 · `docs/cybertron2/proposals/bug_register.md`*

> each bug one formatted entry, a new kind of record, so tools can search and link them; bugs.md made from them


**Status:** partly accepted: [[DR-3 The bug register is a set of formatted entries that tools can search…|DR-3]] (entries, not one file); the form below is a proposal; building it put off by Zach, 27 Dec
**Owner:** 37.4 (the register, [[W4-4 The engine bug register|W4-4]]); written by critic · **Thread:** [[W4-4 The engine bug register|W4-4]]
**Builds on:** the register as it is (`docs/cybertron2/bugs.md`, [[D4-125 A fault found in the engine or its interface is written into the bug…|D4-125]]), regular sweeps (`regular_sweeps.md`), [[LR-10 Bugs searched for in runs automatically and regularly, each noted…|LR-10]]

## Summary

Each bug becomes one small formatted file, a new kind of record, so tools can search, count and link it. `bugs.md` stays as a page made from them.

## Why

- **What is there is good and stuck in prose.** The 24 entries give evidence, code line, cost and a fix idea, but nothing can ask "confirmed ones in
  fires on engine v0.2.2".
- **Bugs sit in several places.** The register itself lists others not yet moved: 33 suspected in the craft lines ([[Q-229 Which of the 33 suspected engine faults found while writing the craft…|Q-229]]), the package inventory's ([[Q-49 Engine bugs found by the package inventory|Q-49]]),
  fishing's ([[Q-79 Whether to fix the fishing bugs the live runs exposed|Q-79]]). The stable engine keeps its own table.
- **Numbers will clash.** "Entry 24" is numbered by hand; automated sweeps and several agents will add at once.

## An entry

One file in `docs/cybertron2/items/`, beside threads and decisions, with an id that carries its session (`B4-12`).

| Field | |
|---|---|
| title | what happens, in the world's words |
| kind | engine, interface or report |
| status | suspected, likely, confirmed, fixed, not a bug |
| confirmed by | an agent (read in the code and seen in a run), or Zach |
| part | the engine part: fire, stores, births ... |
| seen in | run, day, person, engine version; one line for each sighting |
| code | file and line, with the commit it was read at |
| cost | small, some, large: does it change results |
| found by | an agent, a sweep, a test world, an interview |
| breaks | the decision or data it contradicts |
| guard | the check that now catches it, or none |
| stands in | for each engine version with published runs: yes, no or not checked, with the line of code read |
| fixed in | commit and engine version |
| for readers | a plain title, what happens, and what to be careful of in results (the wiki shows this, not the engineers' text) |
| only for | the models it affects, if not all |
| links | same cause as, duplicate of, thread |

Below the fields, the text as now: what happens, why it is a fault, the fix idea.

## Why a kind of record rather than a directory of its own

Ids that cannot clash, links to threads and decisions, search, checks and landing on `main` all exist for records already. A separate directory would need
each of them again. Its cost: a change to `tools/records.py`, so a branch and pull request.

## What it allows

- **Before building:** the bugs known in this part.
- **Before trusting a run:** the bugs known on its engine version, and which change results.
- **A sweep adds a sighting to a known bug** instead of a new entry: it looks for one alike first. "Not a bug" entries stop a false alarm coming back.
- **When the overhaul lands:** a list by part, to fix and tick off.

## Order

1. The new kind and its page. 2. The 24 entries moved, text unchanged. 3. The other lists moved in as "suspected". 4. Sweeps write to it.

## Open questions

1. Does "confirmed" need Zach, or is an agent's reading of code and journal enough? [[D5-11 A suspected engine fault found while reading runs is not sent to…|D5-11]] has Zach confirm before a bug is sent to be fixed. Recommended: agents may
   mark it confirmed, with who did shown; Zach's word is needed before a fix.

## Alternatives considered

- **GitHub issues:** searchable, but outside the records, and agents would have to look in two places.
- **One table in a data file:** easy to filter, poor for the evidence, and two agents adding at once conflict.

## Affects

`tools/records.py`, `docs/cybertron2/bugs.md`, `test_infrastructure.md` §4 (guards), [[W4-4 The engine bug register|W4-4]], [[W4-5 How the engine's checks, their worlds, documents and results are…|W4-5]], [[LR-10 Bugs searched for in runs automatically and regularly, each noted…|LR-10]].

## History

- **27 Dec 2026:** written from Zach's note ([[DR-3 The bug register is a set of formatted entries that tools can search…|DR-3]]).
- **27 Dec 2026:** three fields added for the wiki made from this register (`wiki_versions.md` §2, site): stands in, for readers, only for. Its 40 checked faults can move in.

## Sources

`docs/cybertron2/bugs.md`; Zach's message of 27 Dec.
