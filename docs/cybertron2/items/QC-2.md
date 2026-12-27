---
id: QC-2
kind: ask
title: How a failed check should stop a merge, since a rule on GitHub would also stop records going straight to main
owner: Zach
state: closed
by: zach
created: "2026-12-27"
seq: 247
parent: ["WB-1"]
answer: "1, 2, 3 sure. (27 Dec, to: the single merge command that refuses unless the checks passed; pausing W-73 and W-85 and marking W-43 done; adding the 22 missing links as 'maybe'; spelling corrected)"
default: "none: waits for Zach"
recommend: B now, C tried next; and the rule against force pushes and deletion of main at once
table: asks
---
**(Closed 27 Dec: DR-9.)** **How a failed check should stop a merge, since a rule on GitHub would also stop records going straight to main**: docs/review/42_enforcement/required_checks.md: A, the rule for everyone, records by pull requests; B, one command that merges and refuses unless the checks passed; C, the rule with a key only the records tool uses
