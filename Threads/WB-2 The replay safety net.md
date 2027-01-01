---
id: WB-2
kind: thread
state: active
updated: "2026-12-08"
---

# The replay safety net (WB-2)

*active · builder · touched 8 Dec (24 days ago)*

> **Next:** Zach's call (Tier 1) whether the behaviour check may fail a pull request; it ran green on pull request 2 in CI, 3 min, all six worlds unchanged

## What it is
The replay safety net ([[WR-1 Record-keeping to enforcement redesign|WR-1]] second piece, defaults 2 and 5): bots that play the four test worlds without starving, stored bot replays with outcome rules, and prompt snapshots

## Done so far, and what is left
built 8 Dec (tools/arch_checks.py behaviour), removed the same day for arch's stored references ([[WA-8 Building phase 0 of the overhaul's build plan|WA-8]]), restored the same day when arch withdrew those for it: the one harness. Plays the six worlds Zach named (World 0b, m1, m5, w4, runs_models, Eelmouth with the runs bots) for 6 days here and on the merge base; compares world by value, outcome counts, every request's text, and five reply schemas a world (arch's addition). Commit 813e7b16 on claude/lucid-heisenberg-vih1kh, in pull request 2. About 2 minutes on 4 cores; catches a planted heading rename (48 of 116 prompts) and an enum reorder (5 of 5 schemas).


## Linked
- parent: [[WR-1 Record-keeping to enforcement redesign|Record-keeping to enforcement redesign (WR-1)]]
- relates: [[L-188 Smaller regressions from the wave|Smaller regressions from the wave (L-188)]]
- under it: [[LB-3 The behaviour CI job takes 10 to 15 minutes since 9 Dec|The behaviour CI job takes 10 to 15 minutes since 9 Dec (LB-3)]] (open)
- under it: [[LR-4 The behaviour check compares against the merge base of --base and…|The behaviour check compares against the merge base of --base and… (LR-4)]] (open)
- under it: [[OB-4 Build the builder's share of neon's invariant-testing proposal|Build the builder's share of neon's invariant-testing proposal (OB-4)]] (closed)
- under it: [[OB-5 Cut the behaviour job back to about 3 minutes|Cut the behaviour job back to about 3 minutes (OB-5)]] (open)


## Mentioned by
- [[LB-3 The behaviour CI job takes 10 to 15 minutes since 9 Dec|The behaviour CI job takes 10 to 15 minutes since 9 Dec (LB-3)]]
- [[LR-4 The behaviour check compares against the merge base of --base and…|The behaviour check compares against the merge base of --base and… (LR-4)]]
- [[OB-4 Build the builder's share of neon's invariant-testing proposal|Build the builder's share of neon's invariant-testing proposal (OB-4)]]
- [[OB-5 Cut the behaviour job back to about 3 minutes|Cut the behaviour job back to about 3 minutes (OB-5)]]
- [[Agents that register themselves, standing roles, and how agents use…|Agents that register themselves, standing roles, and how agents use…]]
- [[The run harness, and the experiment as its own layer|The run harness, and the experiment as its own layer]]
- *and 1 index or audit notes*
