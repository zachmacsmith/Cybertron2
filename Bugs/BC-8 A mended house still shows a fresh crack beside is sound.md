---
id: BC-8
kind: bug
state: open
updated: "2026-12-27"
---

# A mended house still shows "a fresh crack" beside "is sound" (BC-8)

*open · 37.4*

## Text
- **What happens:** repairing does not clear the record of the break, and the crack sign reads that record, not the building's level, so for up to two days after the mending one message says both. The daily line of what changed does not report a change between the upper levels, so no one is told it was mended, and housemates queue to mend it again.
- **Evidence:** 2,449 morning messages across the five runs carry both; Haiku planned the refused repair in 17% of them, Sonnet and Opus in 8%. `docs/review/38_space_engine/81_bug_sweep/findings/sonnet_runs.md` §4, `haiku_players.md` §3, `refusals.md` §2.
- **Code:** `verbs.py:2990-3024` (`_repair`); `signs.py:518-525` (`BROKE`, lingering `age <= 2`).


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]
