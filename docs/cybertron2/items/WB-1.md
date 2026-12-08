---
id: WB-1
kind: thread
title: "Report-only CI for code: the evening step fix, a ci.yml that runs the tests, the load check on four worlds, the check-edit guard and the hygiene and lint comparisons against the PR's starting commit, with its runtime measured (WR-1, first piece)"
owner: builder
state: active
created: "2026-12-08"
seq: 130
parent: ["WR-1"]
next: hold pushes until CI run 47995003996 finishes (a push cancels it); read its 25 slowest tests; mark the long ones slow so each PR runs the quick set (default 4), and run the full suite nightly
notes: "built 8 Dec: evening step fix (d682aa8c); report-only CI and the check type (e690af3a); LB-1 recorded; pushed to claude/lucid-heisenberg-vih1kh, not merged (code reaches main through a pull request, DA-4: Zach's go needed)"
started: 8 Dec
table: in_progress
touched: 8 Dec
where: tools/arch_checks.py; .github/workflows/ci.yml; cybertron2/engine/branch.py; docs/review/42_enforcement/builder_review.md
---
**Report-only CI for code: the evening step fix, a ci.yml that runs the tests, the load check on four worlds, the check-edit guard and the hygiene and lint comparisons against the PR's starting commit, with its runtime measured (WR-1, first piece)**
