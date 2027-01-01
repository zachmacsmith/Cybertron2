---
id: B4-1
kind: bug
state: open
updated: "2027-01-01"
---

# An act planned after the day's units are used up is dropped without a… (B4-1)

*open · 37.4*

## Text
An act that costs more units than are left is reported ("Not done: ... it takes 2 units and you had 1 left") only while some units are left. When the day's units were used up exactly, the same act vanishes: no line in the evening or the next morning. Found by the journal rule "company asked" ([[W4-5 How the engine's checks, their worlds, documents and results are…|W4-5]]): in eleven runs, 32 acts of trying for a child vanished this way (run 13 day 26 Baldwin, run 11 day 28 Joan), against 34 reported as not done. Every other costed act is dropped the same way; those were not counted. Breaks [[D4-126 When an act fails or does not do what the person meant, what they are…|D4-126]].


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]


## Mentioned by
- [[Q4-5 Whether the first journal rules earned going on|Whether the first journal rules earned going on (Q4-5)]]
- [[W4-5 How the engine's checks, their worlds, documents and results are…|How the engine's checks, their worlds, documents and results are… (W4-5)]]
- [[Leads what the checks find, sorted into the bug register by an…|Leads: what the checks find, sorted into the bug register by an…]]
- [[Test infrastructure how the checks, their worlds, documents and…|Test infrastructure: how the checks, their worlds, documents and…]]
- [[82. The world list and the first journal rules what they found|82. The world list and the first journal rules: what they found]]
