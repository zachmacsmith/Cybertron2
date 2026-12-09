---
id: QA-84
kind: ask
state: open
updated: "2026-12-09"
---

# The wild's layer.py split into named modules (QA-84)

*open · arch*

## The question
default taken (item 5, lane 2, [[WA-22 Locality queue item 5, a parallel lane|WA-22]]): wild_split_map.md's units as modules under these names (plants.py existed, so the foraging unit is foraging.py); its option D puts sites with the ecology and the acts at them with the hunt, made two modules rather than folding the acts into hunting.py. layer.py keeps the ecology's core loop (the map's ECO unit), 3,477 -> 311 lines. Merge 20439c6ab.


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]
