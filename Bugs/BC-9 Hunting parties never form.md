---
id: BC-9
kind: bug
state: open
updated: "2027-01-02"
---

# Hunting parties never form (BC-9)

*open · 37.4*

## Text
- **What happens:** people ask for company with `{"do": "hunt the wild", "with": ...}`; the party code knows only `"do": "gather"` and is handed the plans before act names are normalised, so everyone hunts alone and drives that need a crew are refused.
- **Evidence:** acts with `with` on a hunt in the decisions: 219 (run 10), 98 (11), 346 (12), 89 (13), 31 (14), more for stalking and drives; one "You set out ... with" line in all five runs. Run 10, Baldwin (Opus), day 21: the drives were refused "even though the others said they had joined". `docs/review/38_space_engine/81_bug_sweep/findings/opus_runs.md` §1.
- **Code:** `run.py:1062-1070` (`HP.resolve(w, plans)` on the raw acts); `parties.py:20-30` (`hunting`: `do == "gather"` only).
- **Why a fault:** every cooperative hunt in these runs was a solo hunt; [[D4-126 When an act fails or does not do what the person meant, what they are…|D4-126]] too (the `with` vanishes without a word).


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]


## Mentioned by
- [[WF-2 An act returns a result with a code and facts beside its words, and…|An act returns a result with a code and facts beside its words, and… (WF-2)]]
- [[B4-3 Company named for work or a walk is dropped without a word|Company named for work or a walk is dropped without a word (B4-3)]]
- [[Proposal an act returns a result, and the engine stops reading its…|Proposal: an act returns a result, and the engine stops reading its…]]
- [[82. The world list and the first journal rules what they found|82. The world list and the first journal rules: what they found]]
