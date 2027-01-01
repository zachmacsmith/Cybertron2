---
id: BC-15
kind: bug
state: open
updated: "2026-12-27"
---

# Moving goods out of a house store costs a unit, though the act list… (BC-15)

*open · 37.4*

## Text
- **What happens:** a move out of a store is charged as taking (deliberately, [[W-102 Fix the act shapes' interface faults found in live run 1's rebuilt arm|W-102]]), while the table that gives the acts' costs gives `move` 0.
- **Evidence:** about 450 such moves. `docs/review/38_space_engine/81_bug_sweep/findings/refusals.md` §4.
- **Code:** `verbs.py:30` (`"move": ... "cost": 0`); `verbs.py:324-326` (out of a store: `VERB["take"]["cost"]`). Whether the menu prints the 0 is not checked.


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]


## Mentioned by
- [[82. The world list and the first journal rules what they found|82. The world list and the first journal rules: what they found]]
