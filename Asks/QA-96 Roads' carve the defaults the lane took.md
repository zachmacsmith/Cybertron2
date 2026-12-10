---
id: QA-96
kind: ask
state: open
updated: "2026-12-10"
---

# Roads' carve: the defaults the lane took (QA-96)

*open · arch*

## The question
**Roads' carve: the defaults the lane took**: default taken (roads' carve, lane 5, [[QA-94 Which engine modules are the remaining physical features, and their…|QA-94]]).
1. Three private helpers made public on the interface: _folk as folk, _old as age_words, _since as since.
2. The day reads the waves of road traffic from data.ROADS, not from roads' interface.
3. Tests that need roads' underscore names, its data or a monkeypatch import roads/roads.py, not the interface (3 private uses, ceiling in PRIVATE).
4. OWNERS['roads'] is the whole folder.
5. A road's terrain, where the parcel gives none, is 'farmland'.
6. between(a, b) returns the first road joining them in dict order.
7. Herding's 10 reads of road records were left in place (see the deferred item for roads' E.2). Hashes on the four worlds unchanged (each lane commit and the merge equal the reference). To decide: whether any of these is wrong
5. and
6. keep what the old code did.


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]


## Mentioned by
- [[QA-98 The six demonstration behaviour changes|The six demonstration behaviour changes (QA-98)]]
