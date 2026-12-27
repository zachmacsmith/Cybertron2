---
id: BC-16
kind: bug
state: open
updated: "2026-12-27"
---

# A refused move to store explains it falsely (BC-16)

*open · 37.4*

## Text
- **What happens:** the parenthesis is added to any refused move to store when some store holds the good; work goes to the worker's hands unless `for` names the household.
- **Evidence:** run 10, Isolde (Opus), day 56: learned it as true and added `"for": "my household"` to every hunt, which then seemed to confirm it. `docs/review/38_space_engine/81_bug_sweep/findings/opus_runs.md` §4.
- **Code:** `verbs.py:2225-2231`.


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]
