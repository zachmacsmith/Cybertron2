---
id: QA-86
kind: ask
state: open
updated: "2026-12-09"
---

# Every parcel has a farming record, whatever its cover and whether… (QA-86)

*open · arch*

## The question
**Every parcel has a farming record, whatever its cover and whether farming is on**: default taken (item 3, landing B of farming's state move). s["farming"]["crops"] holds a record for every parcel: its soil (fertility, broken, last crop and kind), its works and crop (None unless farming is on and the world file seeds them). This keeps what the parcel held before the move (every parcel had these fields), and the wild's plants read a wood's or a pasture's fertility from it. The alternative, a record only for fields (or only with farming on), would make the wild and the clearing to a field create or default the soil, and change where fertility lives for ground that is not a field. To decide: whether soil that is not a field's belongs to farming, or to the parcel (the land's own property, as base_fertility is).


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]


## Mentioned by
- [[WA-21 The locality queue|The locality queue (WA-21)]]
- [[The world record's shape and its version|The world record's shape and its version]]
