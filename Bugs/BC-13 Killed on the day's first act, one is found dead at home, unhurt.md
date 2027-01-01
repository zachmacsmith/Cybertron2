---
id: BC-13
kind: bug
state: open
updated: "2026-12-27"
---

# Killed on the day's first act, one is found dead at home, unhurt (BC-13)

*open · 37.4*

## Text
- **What happens:** a bear lying up by its kill can kill a person as the act begins, which returns before the day's work is recorded; the body is then laid in the person's house as a death abed. Bodies are open to beasts whether indoors or not, so a brown bear fed on a body in Hayward House and lay up there.
- **Evidence:** 6 of 13 bear and mushroom deaths whose place shows were laid at home; run 11, days 29 to 34, a bear cached a body in Hayward House, 27 "At Hayward House, a brown bear rose ..." lines to 11 people, and 7 deaths to bears on days 32 to 34 (the link of each death to this cache is inferred). `docs/review/38_space_engine/81_bug_sweep/findings/physics.md` §1-2.
- **Code:** `verbs.py:896-901` (`cache_meet` returns before `worked` is set); `things.py:38-44` (`house_at_death` reads `worked`); `wild._dead_at`, `things.open_dead` (no indoor check; not read by me).


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]


## Mentioned by
- [[82. The world list and the first journal rules what they found|82. The world list and the first journal rules: what they found]]
