---
id: BC-12
kind: bug
state: open
updated: "2027-01-02"
---

# Deaths by beasts, poison, childbirth and the road make no death event (BC-12)

*open · 37.4*

## Text
- **What happens:** starvation and the night's deaths write a `death` event that those present notice; the deaths in `wild.py`, `life.py` (childbirth) and `roads.py` apply `die` and nothing else, so nobody present is told.
- **Evidence:** run 11: 17 such deaths. `docs/review/38_space_engine/81_bug_sweep/findings/physics.md` §3.
- **Code:** `world.py:925` (`p_die` writes no event); without one: `wild.py:675, 1738, 2549`, `life.py:453, 456`, `roads.py:294`; with one: `night.py:182-186`, `life.py:490-493, 530-533`.
- **Why a fault:** the same thing (a death) is told by some paths and not others; one event from the primitive would make them agree.


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]


## Mentioned by
- [[QG-3 Whether every death is announced to those there and to the household…|Whether every death is announced to those there and to the household… (QG-3)]]
- [[BG-2 The list of one's people marks kin dead for everyone in the village…|The list of one's people marks kin dead for everyone in the village… (BG-2)]]
- [[Proposal the body and the mind closed behind declared interfaces, as…|Proposal: the body and the mind closed behind declared interfaces, as…]]
- [[82. The world list and the first journal rules what they found|82. The world list and the first journal rules: what they found]]
