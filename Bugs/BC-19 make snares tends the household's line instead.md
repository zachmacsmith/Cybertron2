---
id: BC-19
kind: bug
state: open
updated: "2026-12-27"
---

# "make snares" tends the household's line instead (BC-19)

*open · 37.4*

## Text
- **What happens:** snares are listed under both making and setting; a set technique named alone tends one's standing line (u2 §3), so a request to make snares takes the catch.
- **Evidence:** run 10, day 28: Ellen, asked to make snares, took 2 hares from Godfrey's line, and Godfrey found it empty. `docs/review/38_space_engine/81_bug_sweep/findings/opus_runs.md` §2.
- **Code:** `placed.py:393-402` (`named_alone`).


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]
