---
id: BC-17
kind: bug
state: open
updated: "2027-01-01"
---

# Resending the plan at talk time adds the household's rules a second… (BC-17)

*open · 37.4*

## Text
- **What happens:** the talk prompt says the whole plan given again replaces the one before; acts are replaced, rules are appended with new numbers.
- **Evidence:** 17 identical same-day rule sets in run 12, 9 in run 10; run 12, Osbert, day 1: "Rule 1: at least 6 hen ..." and "Rule 2" alike. `docs/review/38_space_engine/81_bug_sweep/findings/opus_runs.md` §6.
- **Code:** `prompt.py:988-990` (the promise); `book.py` near 896 (the append; not read by me).


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]


## Mentioned by
- [[82. The world list and the first journal rules what they found|82. The world list and the first journal rules: what they found]]
