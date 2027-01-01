---
id: B4-17
kind: bug
state: open
updated: "2027-01-01"
---

# A Haiku villager's memory of a stretch is cut at 150 words… (B4-17)

*open · 37.4*

## Text
Villagers on Haiku add to their memory instead of rewriting it (memory.py APPEND_MODELS). own_memory keeps the first 150 words and drops the rest, in the middle of a sentence. They are asked for at most 150 words, but nothing says what was lost. Seen at 1c96643af30f, between two versions: narrowdale_10_ash-heads-opus55_reed-heads-fable52, Wat, day 3; 360 of the 400 cut memories in eight runs there. The other 40 are the cut on a rewrite ([[B4-6 A memory over its limit is cut off and the person is not told|B4-6]]), which allows 15% over and ends at a full sentence. Still on main (perceive.py:758). Found by the sorter's first run; 37.4 opened its lines.


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]


## Mentioned by
- [[Leads what the checks find, sorted into the bug register by an…|Leads: what the checks find, sorted into the bug register by an…]]
