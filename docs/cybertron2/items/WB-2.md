---
id: WB-2
kind: thread
title: "The replay safety net (WR-1 second piece, defaults 2 and 5): bots that play the four test worlds without starving, stored bot replays with outcome rules, and prompt snapshots"
owner: builder
state: active
created: "2026-12-08"
seq: 131
parent: ["WR-1"]
relates: ["L-188"]
next: Zach's call (Tier 1) whether the behaviour check may fail a pull request; it ran green on pull request 2 in CI, 3 min, all six worlds unchanged
notes: "built 8 Dec (tools/arch_checks.py behaviour), removed the same day for arch's stored references (WA-8), restored the same day when arch withdrew those for it: the one harness. Plays the six worlds Zach named (World 0b, m1, m5, w4, runs_models, Eelmouth with the runs bots) for 6 days here and on the merge base; compares world by value, outcome counts, every request's text, and five reply schemas a world (arch's addition). Commit 813e7b16 on claude/lucid-heisenberg-vih1kh, in pull request 2. About 2 minutes on 4 cores; catches a planted heading rename (48 of 116 prompts) and an enum reorder (5 of 5 schemas)."
relates_why: ["L-188: the bots' smoke coverage: the behaviour check reports any kind of act that stops happening"]
started: 8 Dec
table: in_progress
touched: 8 Dec
---
**The replay safety net (WR-1 second piece, defaults 2 and 5): bots that play the four test worlds without starving, stored bot replays with outcome rules, and prompt snapshots**
