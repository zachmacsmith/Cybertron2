---
id: BC-11
kind: bug
state: open
updated: "2026-12-27"
---

# A herded herd stops trampling but the sign still says it is trampling (BC-11)

*open · 37.4*

## Text
- **What happens:** herding a herd skips its whole wandering step, trampling included; the "are in the barley, trampling the young barley" sign does not ask whether it is held.
- **Evidence:** run 14: the Fieldings herded and fenced for days against damage that had stopped after the first night. `docs/review/38_space_engine/81_bug_sweep/findings/haiku_players.md` §2.
- **Code:** `herds.py:152-156` (`wander` returns when `held`; `trample` is called from it, line 189); `signs.py:248-252` (`ASTRAY`).


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]
