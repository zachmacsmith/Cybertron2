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
next: push once WB-1's first CI run has finished; read the behaviour step's time on GitHub; then the weekly digest of prompt changes (default 5) and the checkpoint-plus-changes test (OA-1)
notes: "built 8 Dec: arch_checks.py behaviour (bots on this tree and the merge base: world state, outcomes, prompts; Behaviour-Change and Instrument-Change trailers), in ci.yml; no stored fixtures (builder_review.md §4); generic bots' starvation on valley_s5 is old (f728a3b7), not a regression"
relates_why: ["L-188: the bots' smoke coverage: the behaviour check reports any kind of act that stops happening"]
started: 8 Dec
table: in_progress
touched: 8 Dec
---
**The replay safety net (WR-1 second piece, defaults 2 and 5): bots that play the four test worlds without starving, stored bot replays with outcome rules, and prompt snapshots**
