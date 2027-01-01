---
id: BC-10
kind: bug
state: open
updated: "2027-01-01"
---

# Every household head is shown other households' rule breaches (BC-10)

*open · 37.4*

## Text
- **What happens:** a breach of a household's rule is recorded without the household, and the line is shown to any head.
- **Evidence:** run 10, days 8 to 16: heads read "Against the household's rule 1: Hugh's own rule takes the grain ..." about a Fielding; Richard (Reeve) saved it as "a strange note". `docs/review/38_space_engine/81_bug_sweep/findings/opus_runs.md` §3.
- **Code:** `book.py:1205` (`_against`: no household); `book.py:1541` (`if head or ...`; the missed lines just above do check the household).


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]


## Mentioned by
- [[82. The world list and the first journal rules what they found|82. The world list and the first journal rules: what they found]]
