---
id: QC-2
kind: ask
title: How a failed check should stop a merge, since a rule on GitHub would also stop records going straight to main
owner: Zach
state: open
created: "2026-12-27"
seq: 247
parent: ["WB-1"]
default: "none: waits for Zach"
recommend: B now, C tried next; and the rule against force pushes and deletion of main at once
table: asks
---
**How a failed check should stop a merge, since a rule on GitHub would also stop records going straight to main**: docs/review/42_enforcement/required_checks.md: A, the rule for everyone, records by pull requests; B, one command that merges and refuses unless the checks passed; C, the rule with a key only the records tool uses
