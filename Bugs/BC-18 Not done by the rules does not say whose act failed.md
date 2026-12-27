---
id: BC-18
kind: bug
state: open
updated: "2026-12-27"
---

# "Not done by the rules" does not say whose act failed (BC-18)

*open · 37.4*

## Text
- **What happens:** a household rule run for a member who is away fails where they are, and the head reads the reason with no name: "there is no place called 'South Wood' here", while standing where South Wood is.
- **Evidence:** run 10, Henry dropped a working firewood rule because it "keeps being refused". `docs/review/38_space_engine/81_bug_sweep/findings/opus_runs.md` §5, `refusals.md` §8.
- **Code:** `book.py:1536-1539`.


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]
