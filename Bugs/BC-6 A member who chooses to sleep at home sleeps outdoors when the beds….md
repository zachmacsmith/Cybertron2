---
id: BC-6
kind: bug
state: open
updated: "2027-01-01"
---

# A member who chooses to sleep at home sleeps outdoors when the beds… (BC-6)

*open · 37.4*

## Text
- **What happens:** the fallback onto the home's floor when its beds are taken covers only members who named no sleeping place. One who names their own house and finds no free bed is left outdoors, with no line saying why; a housemate who said nothing gets the floor.
- **Evidence:** all five runs: of the mornings reading "You slept out", those where the person had chosen their own home: 58 of 288 (run 10), 202 of 352 (11), 150 of 265 (12), 198 of 365 (13), 80 of 144 (14). `docs/review/38_space_engine/81_bug_sweep/findings/sonnet_runs.md` §1.
- **Code:** `night.py:375-433` (`sleeping_places`): a chosen sleeper skips the first loop, so never enters `homeless`, and the floor fallback reads `homeless` only.
- **Why a fault:** [[D2-165 Household members need beds too|D2-165]] puts members with no bed on their home's floor; choosing that home should not take it away. Breaks [[D4-126 When an act fails or does not do what the person meant, what they are…|D4-126]] too (no reason given). A large share of the cold nights, and the hunger after them, come from this.


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]


## Mentioned by
- [[B4-2 A guest who finds no bed sleeps outdoors and is not told why|A guest who finds no bed sleeps outdoors and is not told why (B4-2)]]
- [[Leads what the checks find, sorted into the bug register by an…|Leads: what the checks find, sorted into the bug register by an…]]
- [[82. The world list and the first journal rules what they found|82. The world list and the first journal rules: what they found]]
