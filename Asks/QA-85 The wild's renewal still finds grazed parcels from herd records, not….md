---
id: QA-85
kind: ask
state: open
updated: "2026-12-09"
---

# The wild's renewal still finds grazed parcels from herd records, not… (QA-85)

*open · arch*

## The question
default taken (item 5, lane 2): renewal's test for a grazed parcel reads the herd records (now through herding's interface), not par['grazed'] (item 2, [[QA-79 Grazed stubble once a night per field, not once per herd|QA-79]]). Switching would change behaviour: grazed is the head that grazed today, set at the night's feed, while renewal asks where a herd stands; left as is. To decide: whether the wild's young growth should read what was grazed (the quantity) rather than where herds are.


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]


## Mentioned by
- [[LA-19 Herding's last outside reads|Herding's last outside reads (LA-19)]]
