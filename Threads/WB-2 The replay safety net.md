---
id: WB-2
kind: thread
state: active
updated: "2026-12-08"
---

# The replay safety net (WB-2)

*active · builder · touched 8 Dec (today)*

> **Next:** arch's reference runs (WA-8) are the one harness; when they reach main, confirm CI runs their check; offer of outcome counts and the schema check is on the board

## What it is
The replay safety net ([[WR-1 Record-keeping to enforcement redesign|WR-1]] second piece, defaults 2 and 5): bots that play the four test worlds without starving, stored bot replays with outcome rules, and prompt snapshots

## Done so far, and what is left
built 8 Dec, then removed the same day: a merge-base behaviour runner (arch_checks.py behaviour); replaced by arch's tests/reference_runs.py (builder_review.md §4); kept: the commit-time refusal of check changes; tests/reference/ protected


## Linked
- parent: [[WR-1 Record-keeping to enforcement redesign|Record-keeping to enforcement redesign (WR-1)]]
- relates: [[L-188 Smaller regressions from the wave|Smaller regressions from the wave (L-188)]]
