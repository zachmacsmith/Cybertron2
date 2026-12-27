---
id: BC-4
kind: bug
state: open
updated: "2026-12-27"
---

# "Here today" leaves out the people one is dealing with (BC-4)

*open · 37.4*

## Text
- **What happens:** the morning message names at most 10 of the people present (`PRESENT_MAX`), one's household first, then kin,
  then the rest in no chosen order, and counts the others ("and 4 others"). Someone one has live dealings with (sought for days,
  about to partner, with an open offer, who spoke to one) can be among the uncounted. Private words and acts with a person need
  them here, so a person reads the missing name as "not here".
- **Evidence:** Wealdmarch 10, day 83: Jory, a guest at Croft House, had searched Millford for Rohese for days (his `partner` and
  `try` with her refused on days 79 to 81: "there is nobody called 'Rohese' here"). On day 83 she was at Reedholme with him all
  day (weeding, fishing; they became partners that evening), but his "Here today" named ten others and "4 others". He wrote "I
  speak aloud because I cannot send her a private word", with 3 private messages and 2 used. A `tell` to her would have been
  delivered.
- **Code:** `cybertron2/engine/view.py` (`_present`, `PRESENT_MAX = 10`); the overhaul branch keeps it (`engine/view.py:22`).
- **Cost:** here one unit of work (he spoke aloud instead); in a 64-person village it hides most of who is present, worst for
  guests and travellers, who have few kin to be listed first.
- **Fix idea:** name everyone present (a name is a word or two), or put first those one has dealings with: open offers either
  way, who spoke to one or was spoken to, a partner sought, one's host.


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]
