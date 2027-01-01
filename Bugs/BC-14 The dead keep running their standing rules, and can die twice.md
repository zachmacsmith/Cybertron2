---
id: BC-14
kind: bug
state: open
updated: "2026-12-27"
---

# The dead keep running their standing rules, and can die twice (BC-14)

*open · 37.4*

## Text
- **What happens:** household and own rules run for a person who died earlier that day; two people died a second time, leaving two bodies.
- **Evidence:** run 11 Agnes, run 13 Joan. `docs/review/38_space_engine/81_bug_sweep/findings/physics.md` §6.
- **Code:** `book.py:1424-1440` (`_run` checks units, place and the rule, not `alive`).


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]


## Mentioned by
- [[82. The world list and the first journal rules what they found|82. The world list and the first journal rules: what they found]]
