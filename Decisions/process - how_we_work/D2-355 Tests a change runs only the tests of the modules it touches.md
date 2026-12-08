---
id: D2-355
kind: decision
state: live
updated: "2026-11-24"
---

# Tests: a change runs only the tests of the modules it touches (D2-355)

*live · 24 Nov · spec: [[process - how_we_work|process/how_we_work]]*

## The rule
**Tests: a change runs only the tests of the modules it touches (and a short bot smoke run where an interface changed); the full suite runs only when a whole stage merges or before a live run. Every brief says so.**

## Where it came from
conversation (24 Nov: "Yes write that up I've been asking you to stop running the full suite so often ... Only run relevant module tests.")


## Mentioned by
- [[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|Code (cybertron2/, c2viz/, tests/, tools/, pyproject.toml) lands on… (DA-4)]]
- [[Q-104 Merging this thread's fixes to main|Merging this thread's fixes to main (Q-104)]]
- [[QA-9 Whether a CI job on every push runs a small set of stored bot-played…|Whether a CI job on every push runs a small set of stored bot-played… (QA-9)]]
- [[Record-keeping to enforcement redesign from post-hoc auditability to…|Record-keeping to enforcement redesign: from post-hoc auditability to…]]
- [[Proposal the overhaul's build plan|Proposal: the overhaul's build plan]]
- [[A stable engine for comparative runs everything built so far tidied…|A stable engine for comparative runs: everything built so far tidied…]]
- [[How we work the process and its mechanisms|How we work: the process and its mechanisms]]
- [[Brief the interface from one registry (thread W-109)|Brief: the interface from one registry (thread W-109)]]
- [[W-109 the interface from one registry report (24 Nov 2026, session…|W-109: the interface from one registry: report (24 Nov 2026, session…]]
- *and 1 index or audit notes*
