---
id: QA-90
kind: ask
state: open
updated: "2026-12-09"
---

# A painted line on wattle fades when the building loses a level (QA-90)

*open · arch*

## The question
default taken (building's rule E.4, lane 4). With shelter in levels (the wild pack), a building losing a level now counts as a break for its painted lines, so a line on wattle fades with it, as it does with each break where shelter has no levels; before, paint never faded in wild-pack worlds. Base rates are close: wattle loses a level at 0.03 a night before weather, against 0.03 for a break without levels. The rule (building_lines.md) is still marked proposed. The change touches engine/features/building only. To decide: whether a lost level should fade paint, and by the same rate as a break.


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]


## Mentioned by
- [[QA-98 The six demonstration behaviour changes|The six demonstration behaviour changes (QA-98)]]
- [[WA-24 Locality queue item 4, a parallel lane|Locality queue item 4, a parallel lane (WA-24)]]
