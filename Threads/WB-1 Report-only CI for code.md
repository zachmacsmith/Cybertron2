---
id: WB-1
kind: thread
state: active
updated: "2026-12-08"
---

# Report-only CI for code (WB-1)

*active · builder · touched 8 Dec (today)*

> **Next:** pull request zachmacsmith/Cybertron2#2 (code: CI, nightly, records-automerge, arch_checks, evening fix, jsonschema, check-commit refusal): merge by rebase when its CI is green; then default 1's next step: records commit opening records-only PRs, then branch protection with Zach's go

## What it is
Report-only CI for code: the evening step fix, a ci.yml that runs the tests, the load check on four worlds, the check-edit guard and the hygiene and lint comparisons against the PR's starting commit, with its runtime measured ([[WR-1 Record-keeping to enforcement redesign|WR-1]], first piece)

## Done so far, and what is left
records landed on main 8 Dec under [[DR-2 Shared records and decisions live on main, never stranded on feature…|DR-2]] (Zach: "add onto main"); code on claude/lucid-heisenberg-vih1kh through a pull request ([[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|DA-4]]). Built: evening step fix; report-only CI (load check, guard, hygiene and ruff against the merge base, tests in 4 balanced shards with 7 slow tests nightly); records-automerge.yml ([[DR-2 Shared records and decisions live on main, never stranded on feature…|DR-2]] (2)); nightly stranded-records list ([[DR-2 Shared records and decisions live on main, never stranded on feature…|DR-2]] (3)); jsonschema declared; commit-time refusal of check changes

## Where
- `tools/arch_checks.py`
- `.github/workflows/ci.yml`
- `cybertron2/engine/branch.py`
- `docs/review/42_enforcement/builder_review.md`


## Linked
- parent: [[WR-1 Record-keeping to enforcement redesign|Record-keeping to enforcement redesign (WR-1)]]
- under it: [[LB-1 Eelmouth's weir writes three building fields the declared world shape…|Eelmouth's weir writes three building fields the declared world shape… (LB-1)]] (open)
- under it: [[OB-1 Open two pull requests to main once WB-1's CI run is green|Open two pull requests to main once WB-1's CI run is green (OB-1)]] (closed)
- under it: [[OB-2 Split pull request 2|Split pull request 2 (OB-2)]] (open)


## Mentioned by
- [[LA-3 Rewinding or forking a run with an evening or a night's urgent call…|Rewinding or forking a run with an evening or a night's urgent call… (LA-3)]]
- [[LB-1 Eelmouth's weir writes three building fields the declared world shape…|Eelmouth's weir writes three building fields the declared world shape… (LB-1)]]
- [[OB-1 Open two pull requests to main once WB-1's CI run is green|Open two pull requests to main once WB-1's CI run is green (OB-1)]]
- [[OB-2 Split pull request 2|Split pull request 2 (OB-2)]]
