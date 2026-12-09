---
id: QA-83
kind: ask
state: open
updated: "2026-12-09"
---

# The woods ask herding which parcels are grazed (QA-83)

*open · arch*

## The question
default taken (item 1, rule E.2): the woods' young growth (forests.night) read every herd record to find grazed parcels; it now asks herding's grazing_at (its place made optional). The dependency was there already, unseen by the measure: herding's importing features 2 -> 3 and the woods' imports out of their folder 6 -> 7, both raised with that cause. The woods are a package that can be switched off; herding is a feature every world has (rule D), so the woods may call it by name. Commit 487e23370.


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]
