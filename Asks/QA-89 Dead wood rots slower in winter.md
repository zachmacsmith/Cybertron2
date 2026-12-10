---
id: QA-89
kind: ask
state: open
updated: "2026-12-09"
---

# Dead wood rots slower in winter (QA-89)

*open · arch*

## The question
**Dead wood rots slower in winter**: default taken (rule E.4's demonstration for the woods, after the queue). A night's rot of dead wood ([[D2-156 A forest is three stocks|D2-156]]) is now slowed in winter by the same share that slows the trees' and young growth's regrowth (regrow_winter); before, it rotted at one rate all year. Decay slows in the cold. The change touches engine/features/woods/forests.py only. To decide: whether rot should follow the season (and by the growth's factor, or its own).


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]


## Mentioned by
- [[QA-98 The six demonstration behaviour changes|The six demonstration behaviour changes (QA-98)]]
