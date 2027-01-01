---
id: BC-20
kind: bug
state: open
updated: "2027-01-01"
---

# Raw building ids are printed to people (BC-20)

*open · 37.4*

## Text
- **What happens:** "As you last saw them" is built with an empty map of names, so it falls back to the id ("reed_house, 3 days ago: ...").
- **Evidence:** 2,741 messages across the five runs. `docs/review/38_space_engine/81_bug_sweep/findings/refusals.md` §5.
- **Code:** `view.py:218-221` (`PC.beliefs_lines(..., {})`).


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]


## Mentioned by
- [[82. The world list and the first journal rules what they found|82. The world list and the first journal rules: what they found]]
