---
id: Q-245
kind: ask
state: closed
updated: "2026-12-08"
---

# Whether to fix take's matching (Q-245)

*closed, by zach · bench*

## The question
things.find: '(c.get("of") or "").lower() not in low' is never true for '' (the empty string is in every string), so any known set holding the item at the place matches whatever 'from' names, before the building is tried. Narrowdale arm 1, days 19 and 20: Benet (Opus Reed) took 5.2 and 3.4 fish 'from Fisher House' and got Lettice's traps both times; he saw it: 'Whenever I take from the store, it pulls them from Lettice's traps.' Fix offered: skip the owner test when there is no owner. Not changed.

**Zach's answer:** definitely fix the engine fault ... Fix the owner test


## Linked
- parent: [[W-213 Narrowdale's first arm|Narrowdale's first arm (W-213)]]


## Mentioned by
- [[D5-25 A thing with no owner's name is never matched by a word|A thing with no owner's name is never matched by a word (D5-25)]]
