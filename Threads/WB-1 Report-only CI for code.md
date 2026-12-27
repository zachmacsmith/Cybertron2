---
id: WB-1
kind: thread
state: active
updated: "2026-12-27"
---

# Report-only CI for code (WB-1)

*active · builder · touched 27 Dec (today)*

> **Next:** Zach, 27 Dec: a failed check should stop a merge. Order: pull request 138, then the checks green for a while, then protect main (needs Zach's settings on GitHub)

## What it is
Report-only CI for code: the evening step fix, a ci.yml that runs the tests, the load check on four worlds, the check-edit guard and the hygiene and lint comparisons against the PR's starting commit, with its runtime measured ([[WR-1 Record-keeping to enforcement redesign|WR-1]], first piece)

## Done so far, and what is left
pull request 2 merged 8 Dec with a merge commit (3e5a9173) at Zach's word; CI on it green (about 5.5 min: checks 1 min, behaviour 3 min, shards 3 to 5.5 min)

## Where
- `tools/arch_checks.py`
- `.github/workflows/ci.yml`
- `cybertron2/engine/branch.py`
- `docs/review/42_enforcement/builder_review.md`


## Linked
- parent: [[WR-1 Record-keeping to enforcement redesign|Record-keeping to enforcement redesign (WR-1)]]
- under it: [[DR-9 A pull request is merged by one command, which refuses unless every…|A pull request is merged by one command, which refuses unless every… (DR-9)]] (live)
- under it: [[LB-1 Eelmouth's weir writes three building fields the declared world shape…|Eelmouth's weir writes three building fields the declared world shape… (LB-1)]] (open)
- under it: [[LB-2 records land leaves the landed record commits on the code branch|records land leaves the landed record commits on the code branch (LB-2)]] (open)
- under it: [[OB-1 Open two pull requests to main once WB-1's CI run is green|Open two pull requests to main once WB-1's CI run is green (OB-1)]] (closed)
- under it: [[OB-2 Split pull request 2|Split pull request 2 (OB-2)]] (closed)
- under it: [[OB-3 Build records commit opening and auto-merging records-only pull…|Build records commit opening and auto-merging records-only pull… (OB-3)]] (closed)
- under it: [[QC-2 How a failed check should stop a merge, since a rule on GitHub would…|How a failed check should stop a merge, since a rule on GitHub would… (QC-2)]] (closed)


## Mentioned by
- [[DR-9 A pull request is merged by one command, which refuses unless every…|A pull request is merged by one command, which refuses unless every… (DR-9)]]
- [[QA-9 Whether a CI job on every push runs a small set of stored bot-played…|Whether a CI job on every push runs a small set of stored bot-played… (QA-9)]]
- [[QC-2 How a failed check should stop a merge, since a rule on GitHub would…|How a failed check should stop a merge, since a rule on GitHub would… (QC-2)]]
- [[WB-3 records land|records land (WB-3)]]
- [[WR-5 Building the records and agents tooling|Building the records and agents tooling (WR-5)]]
- [[LA-3 Rewinding or forking a run with an evening or a night's urgent call…|Rewinding or forking a run with an evening or a night's urgent call… (LA-3)]]
- [[LB-1 Eelmouth's weir writes three building fields the declared world shape…|Eelmouth's weir writes three building fields the declared world shape… (LB-1)]]
- [[LB-2 records land leaves the landed record commits on the code branch|records land leaves the landed record commits on the code branch (LB-2)]]
- [[OB-1 Open two pull requests to main once WB-1's CI run is green|Open two pull requests to main once WB-1's CI run is green (OB-1)]]
- [[OB-2 Split pull request 2|Split pull request 2 (OB-2)]]
- [[OB-3 Build records commit opening and auto-merging records-only pull…|Build records commit opening and auto-merging records-only pull… (OB-3)]]
- [[Agents that register themselves, standing roles, and how agents use…|Agents that register themselves, standing roles, and how agents use…]]
- [[The day one ordered list of phases, the act loop, and the player port|The day: one ordered list of phases, the act loop, and the player port]]
- [[The run harness, and the experiment as its own layer|The run harness, and the experiment as its own layer]]
- *and 1 index or audit notes*
