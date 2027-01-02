---
id: WR-5
kind: thread
state: active
updated: "2027-01-02"
---

# Building the records and agents tooling (WR-5)

*active · critic · touched 2 Jan (365 days ago)*

> **Next:** Merge pull request 209, the version registry reading the records, on Zach's word ([[QC-6 Whether to merge pull request 209|QC-6]]); then the sweep as he chooses ([[QC-4 Whether the sweep of the records runs weekly by itself, or when the…|QC-4]]), and the critic's suggested pins for the overhaul ([[DR-10 The next engine version is the overhaul, its bug fixes, and redesigns…|DR-10]]), each waiting for Zach's yes. After that: a fresh agent given only the now page says what it would do next and must not do (docs/cybertron2/proposals/now_view.md)

## What it is
Zach, 27 Dec: 'Can you fork yourself to build and test 4, 5, 6, 7, 8, 9 in the background reporting as it goes', in a chat of its own so Zach can follow and step in

## Done so far, and what is left
27 Dec: pieces 4 to 9 built and tested on claude/records-build, not merged. 7, returning ideas: over four readings by a middle model, seven of eight known returns found; three of the seven were found only under the task's earlier wording and not tried again; the eighth ([[Q-82 Trying and learning|Q-82]], trying and learning, against [[L-103 Crafting and discovering new things|L-103]]) missed each time it was read, three times. 8, precedents: the known ruling is among the eight shown for 14 of 20 questions, in the top three for 13. 9, sweep: end to end on a copy, stopped at once when nothing was new; its triage was cautious (0 of 10 called dead or ruled, though the 27 Dec triage called [[Q-24a Q-24 settled in part by Zach|Q-24a]] dead and [[Q-29 scheduler.md and the weather scheduler (D4-109)|Q-29]] ruled). Left out: role files, stopping an agent, a pull-request check on commit names, model-written phases, looking-back notes, channels, the bug sweep, other registers

## Where
- `docs/review/43_threads/build_brief.md`
- `branch claude/records-build`


## Linked
- parent: [[WR-4 Agents that register themselves, standing roles, and how agents read…|Agents that register themselves, standing roles, and how agents read… (WR-4)]]
- under it: [[OC-1 Test the returning-ideas check on returns it was not tuned on, named…|Test the returning-ideas check on returns it was not tuned on, named… (OC-1)]] (open)
- under it: [[OC-2 Fix what is wrong with the website's written history and write it…|Fix what is wrong with the website's written history and write it… (OC-2)]] (closed)
- under it: [[OC-3 Make the histories cheap to keep up|Make the histories cheap to keep up (OC-3)]] (closed)
- under it: [[OC-4 Steps become chapters|Steps become chapters (OC-4)]] (closed)
- under it: [[QC-1 Whether to open a pull request for the records and agents tooling|Whether to open a pull request for the records and agents tooling (QC-1)]] (closed)
- under it: [[QC-3 Whether to merge the records tooling on clauderecords-build|Whether to merge the records tooling on claude/records-build (QC-3)]] (accepted)
- under it: [[QC-4 Whether the sweep of the records runs weekly by itself, or when the…|Whether the sweep of the records runs weekly by itself, or when the… (QC-4)]] (open)
- under it: [[QC-5 Whether to merge pull request 208|Whether to merge pull request 208 (QC-5)]] (accepted)
- under it: [[QC-6 Whether to merge pull request 209|Whether to merge pull request 209 (QC-6)]] (accepted)


## Mentioned by
- [[QC-1 Whether to open a pull request for the records and agents tooling|Whether to open a pull request for the records and agents tooling (QC-1)]]
- [[QC-3 Whether to merge the records tooling on clauderecords-build|Whether to merge the records tooling on claude/records-build (QC-3)]]
- [[QC-4 Whether the sweep of the records runs weekly by itself, or when the…|Whether the sweep of the records runs weekly by itself, or when the… (QC-4)]]
- [[QC-5 Whether to merge pull request 208|Whether to merge pull request 208 (QC-5)]]
- [[QC-6 Whether to merge pull request 209|Whether to merge pull request 209 (QC-6)]]
- [[W-65 The records system|The records system (W-65)]]
- [[WR-4 Agents that register themselves, standing roles, and how agents read…|Agents that register themselves, standing roles, and how agents read… (WR-4)]]
- [[LR-12 Build the bug register as entries, a new kind of record|Build the bug register as entries, a new kind of record (LR-12)]]
- [[OC-1 Test the returning-ideas check on returns it was not tuned on, named…|Test the returning-ideas check on returns it was not tuned on, named… (OC-1)]]
- [[OC-2 Fix what is wrong with the website's written history and write it…|Fix what is wrong with the website's written history and write it… (OC-2)]]
- [[OC-3 Make the histories cheap to keep up|Make the histories cheap to keep up (OC-3)]]
- [[OC-4 Steps become chapters|Steps become chapters (OC-4)]]
- [[OR-4 Build agents registering themselves, with every record and commit…|Build agents registering themselves, with every record and commit… (OR-4)]]
- [[OR-5 Build threads as histories|Build threads as histories (OR-5)]]
- [[OR-6 Build flags on threads, with replies and channels|Build flags on threads, with replies and channels (OR-6)]]
- [[OR-7 Build the check for returning ideas and forgotten questions|Build the check for returning ideas and forgotten questions (OR-7)]]
- [[OR-8 Build precedents|Build precedents (OR-8)]]
- [[OR-9 Build the weekly sweep over old threads and runs|Build the weekly sweep over old threads and runs (OR-9)]]
- [[OR-11 Second part of the records tooling|Second part of the records tooling (OR-11)]]
- [[OR-13 Rebuild the now view as a view only|Rebuild the now view as a view only (OR-13)]]
- [[OR-15 The engine version registry reads changes from the records, so a…|The engine version registry reads changes from the records, so a… (OR-15)]]
- [[The bug register as entries|The bug register as entries]]
- [[The now view what is true of a thread, and of the project, at this…|The "now" view: what is true of a thread, and of the project, at this…]]
- [[Every optional setting is answered by every world, never silently…|Every optional setting is answered by every world, never silently…]]
- [[Version lists what Zach wants in the next engine version, pinned…|Version lists: what Zach wants in the next engine version, pinned…]]
