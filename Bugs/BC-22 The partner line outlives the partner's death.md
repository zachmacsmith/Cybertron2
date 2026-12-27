---
id: BC-22
kind: bug
state: open
updated: "2026-12-27"
---

# The partner line outlives the partner's death (BC-22)

*open · 37.4*

## Text
- **What happens:** "Your partner: X." is cleared only by a perceived death event; finding or burying the body does not clear it (and see 12: many deaths make no event).
- **Evidence:** `docs/review/38_space_engine/81_bug_sweep/findings/physics.md` §4.
- **Code:** `perceive.py:655-659`.


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]
