---
id: QA-76
kind: ask
state: open
updated: "2026-12-09"
---

# How a feature answers the rest of the engine (QA-76)

*open · arch*

## The question
default taken: herding answers named queries (names_at, on_parcel, name_of, parcel_of, home_at, by_tag, counted_at, grazing_at, held_by, ...) that return answers, never a record; Here and NodeView forward to them (herd_names, herds_on, herd_lines, herd_parcel, herd_home); herd logic found in core files (remembering one's beasts, the herd readiness checks, finding a herd by a word) moves into herding. Inside the folder, modules still read records through Here.herds and state.at. Alternative not taken: a typed read-only view of a herd (a frozen record) handed out to readers, which would let them read every field. The same shape is meant for farming and building.


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]
