---
id: LA-20
kind: deferred
state: open
updated: "2026-12-09"
---

# Building's last outside reads (LA-20)

*open · arch*

## Later
Waits on: each owner moving its fields to its own record, as farming's moved off the parcel. Building's rule E.2 is not met: 283 reads of building records remain outside its folder. Other features keep 17 fields on a building (smoke, fire_hit: process.py; worn: wear.py; raided, theft: settle.py; vermin: the wild's vermin.py; weir_work, gap, gap_set: weir.py; sections, crew: mills.py; meeting: verbs.py; spoilt, boiled, fire, warm, fire_out set through building's setters). Then named queries for day.py, knowledge.py, view.py, signs.py and the wild; the declared field defaults used where records are built and a raised building checked (rule C at a raise); craft_lines.json's citations of verbs._new_building.


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]


## Mentioned by
- [[QA-94 Which engine modules are the remaining physical features, and their…|Which engine modules are the remaining physical features, and their… (QA-94)]]
- [[WA-21 The locality queue|The locality queue (WA-21)]]
- [[WA-24 Locality queue item 4, a parallel lane|Locality queue item 4, a parallel lane (WA-24)]]
