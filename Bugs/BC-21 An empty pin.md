---
id: BC-21
kind: bug
state: open
updated: "2026-12-27"
---

# An empty pin (BC-21)

*open · 37.4*

## Text
- **What happens:** the empty case catches none, null and empty quotes, not an empty list, so it is refused "you have no note called '[]'".
- **Evidence:** 1,088 Haiku replies, none from Sonnet or Opus. `docs/review/38_space_engine/81_bug_sweep/findings/haiku_players.md` §5.
- **Code:** `perceive.py:835-851`.


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]
