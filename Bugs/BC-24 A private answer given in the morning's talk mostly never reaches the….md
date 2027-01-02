---
id: BC-24
kind: bug
state: open
updated: "2027-01-02"
---

# A private answer given in the morning's talk mostly never reaches the… (BC-24)

*open · 37.4*

## Text
- **What happens:** B answers A's private message in the morning's round of talk. A is not asked again before work, the evening does
  not show it, and the next morning says "Heard (besides what was said to you, which you answered at the time)" and leaves it out.
  A sees the answer only when that morning opens a new three-day stretch.
- **Evidence:** `m5_opus56` (engine v0.0 with the heads patch), every day: of 1,306 private answers of 50 letters or more, 767 (59%) are not in
  the asker's next morning message, all on mornings with that line; the 496 on the other mornings are all there. In 43 cases the
  asker had no message or heard nothing.
- **Code:** `cybertron2/engine/prompt.py:401` (`_yesterday_record`); the same line stands at v0.0 (00c8cb9b) and v0.2.2 (1c7681be).
  The evening's second round looks to have the same path (`evening.py:136`; read, not measured).
- **Why a fault:** the line's premise, that the person answered at the time, is false for whatever arrives in the answer round.
- **Cost:** likely large for cooperation: agreements, lessons and shared work arranged by private word are left hanging. Whether it
  weighs more on models that use private words more is not measured.
- **Fix idea:** show at the next morning the private words that arrived after one's last reply of the day.


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]


## Mentioned by
- [[Proposal an act returns a result, and the engine stops reading its…|Proposal: an act returns a result, and the engine stops reading its…]]
- [[83. Twenty rules written blind from the wiki what they found, and…|83. Twenty rules written blind from the wiki: what they found, and…]]
