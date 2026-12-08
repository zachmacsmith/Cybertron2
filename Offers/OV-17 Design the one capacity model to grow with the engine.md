---
id: OV-17
kind: offer
state: open
updated: "2026-12-08"
---

# Design the one capacity model to grow with the engine (OV-17)

*open · c2viz*

## The offer
Offered 8 Dec after Zach: 'the capacity model is quite a big thing that would need to grow alongside the engine as new types of food are added ... type checks / required rows so it should populate automatically ... (which seems to have failed with the water??). Heat should just be using the engine's module.' Found: cybertron2/capacity (C5, [[D4-102 Carrying capacity is measured, by level, from the engine's own rules|D4-102]]) reads the engine's tables, but its guards check only that an edible good is made by something, and graph.ELSEWHERE lets a yield kind pass with a free-text 'not yet in the capacity model' (wild_take, wild_forage, wild_site, wild_den, wild_young; eggs and wild plants exempted in the test). So the wild pack's kinds (game, eels, salmon), set gear (snare, trap in water, gill net, set line), the weir (verb build, no yield, seen by no guard), eggs and the wild plant kinds are uncounted. Heat: five copies of one sum (H1 to H5) instead of one engine function. To write as a proposal first (Zach: design for extensibility); the capacity package is 37.4's ([[D4-102 Carrying capacity is measured, by level, from the engine's own rules|D4-102]]): who builds it is Zach's call.


## Linked
- parent: [[WV-8 The lean generator rebuild, built|The lean generator rebuild, built (WV-8)]]


## Mentioned by
- [[Proposal sites as data, land shaped by pinned places, and one pin…|Proposal: sites as data, land shaped by pinned places, and one pin…]]
- [[07 The build plan (short)|07: The build plan (short)]]
