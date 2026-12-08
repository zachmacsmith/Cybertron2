---
id: QA-3
kind: ask
title: "The replay policy: when a mechanism is promoted, may old runs stop replaying under the new code, provided each is recorded with the last commit that replays it (target.md §7, question 3)"
owner: arch
state: closed
by: agent
created: "2026-12-06"
seq: 125
parent: ["W-112"]
default: plan assumes old paths go at promotion, each run recorded with its last replaying commit
default_on: "2026-12-10"
recommend: yes, with that record
table: asks
---
**(Closed 8 Dec: answered by DR-1 (1): past runs reproduce at their recorded commit, not on HEAD; for Zach to confirm.)** **The replay policy: when a mechanism is promoted, may old runs stop replaying under the new code, provided each is recorded with the last commit that replays it (target.md §7, question 3)**
