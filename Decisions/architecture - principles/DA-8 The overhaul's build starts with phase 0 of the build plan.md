---
id: DA-8
kind: decision
state: live
updated: "2026-12-08"
---

# The overhaul's build starts with phase 0 of the build plan (DA-8)

*live · 8 Dec · spec: [[architecture - principles|architecture/principles]]*

## The rule
**The overhaul's build starts with phase 0 of the build plan (the safety net: reference bot runs, an act tour, prompt snapshots, the checkpoint property test, CI, counters as a report). Cutting code is a stated aim, not a line-count target: each phase states what it deletes and reports the lines removed; after the standard worlds are chosen, coverage over them with the act tour lists the unreached code for Zach to choose what goes; a counter of unreached lines may only fall.**

## Where it came from
conversation (8 Dec: "conversation (8 Dec: "yes do this. Please start the build"), answering [[OA-5 Add cutting code to the build plan as a stated aim, not a line-count…|OA-5]] and whether to start phase 0")


## Linked
- parent: [[WA-7 The overhaul's build plan|The overhaul's build plan (WA-7)]]
- decides: [[OA-5 Add cutting code to the build plan as a stated aim, not a line-count…|Add cutting code to the build plan as a stated aim, not a line-count… (OA-5)]]
- decides: [[OA-1 Build the migration's safety net now, as test code only|Build the migration's safety net now, as test code only (OA-1)]]
- decides: [[OA-3 Make DA-4 enforceable|Make DA-4 enforceable (OA-3)]]


## Mentioned by
- [[QA-35 Whether the architecture overhaul Zach opened on 24 Nov|Whether the architecture overhaul Zach opened on 24 Nov (QA-35)]]
- [[QA-55 Whether code comparing a row's own name to a literal is caught by a…|Whether code comparing a row's own name to a literal is caught by a… (QA-55)]]
- [[OA-1 Build the migration's safety net now, as test code only|Build the migration's safety net now, as test code only (OA-1)]]
- [[OA-3 Make DA-4 enforceable|Make DA-4 enforceable (OA-3)]]
- [[OA-5 Add cutting code to the build plan as a stated aim, not a line-count…|Add cutting code to the build plan as a stated aim, not a line-count… (OA-5)]]
- [[OA-6 Trimming the codebase further|Trimming the codebase further (OA-6)]]
- [[How the engine is built|How the engine is built]]
- *and 2 index or audit notes*
