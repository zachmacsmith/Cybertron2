---
id: QA-91
kind: ask
state: open
updated: "2026-12-09"
---

# Building's carve (QA-91)

*open · arch*

## The question
default taken (lane 4's smaller choices).
1. world._goods became owners/goods.listed.
2. The night's _wear_night is public as building's wear, because the calibration tests call it.
3. House fires stay in night.py with the fuel and the heat, not in building.
4. building_line takes the holders' words from the prompt as an argument rather than importing the prompt.
5. A world file's building size (in 299 of 363 entries) and keeper are never read by the engine; the new load check accepts them rather than refusing them. To decide: whether house fires belong to building, and whether unread world-file fields should be refused.


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]


## Mentioned by
- [[WA-24 Locality queue item 4, a parallel lane|Locality queue item 4, a parallel lane (WA-24)]]
