---
id: QA-78
kind: ask
state: open
updated: "2026-12-09"
---

# Where the generator's society builder and the land format live after… (QA-78)

*open · arch*

## The question
default taken (lane 3, item 6): engine/generate.py moved to peoplegen/generate.py (it builds people and already imported peoplegen), its name lists left in the engine as engine/names.py; the land format (soil codes, a cell's neighbours, components) moved into the engine as engine/land_grid.py, re-exported by landgen's field.py and vocab.py, rather than into a new shared package (no new structure, [[DA-24 The restructure's goal is locality|DA-24]]).

**Left:** old world-file header comments and docs under docs/review still name cybertron2.engine.generate.


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]


## Mentioned by
- [[WA-23 Locality queue item 6, a parallel lane|Locality queue item 6, a parallel lane (WA-23)]]
