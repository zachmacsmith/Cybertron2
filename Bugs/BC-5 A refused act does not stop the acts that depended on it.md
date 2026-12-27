---
id: BC-5
kind: bug
state: open
updated: "2026-12-27"
---

# A refused act does not stop the acts that depended on it (BC-5)

*open · 37.4*

## Text
- **What happens:** the day's plan runs act by act, and a refused act is skipped while the rest go ahead (`run.py`, the work
  loop: a refusal is recorded and the next act is tried). A departure planned for the evening goes ahead though the take it was
  for was refused.
- **Evidence:** Zach, 27 Dec: Maud went to pick up a pile and then leave; the take was refused because there were several piles
  and the engine did not know which; she left anyway, without what she came for. The run and day are not yet looked up.
- **Why a fault:** [[D4-127 A refusal that breaks the rest of a person's plan for the day, so…|D4-127]]. Only a refused departure under too heavy a load wakes the person again ([[D4-32 Too heavy to set off|D4-32]], `lighten_prompt`).
- **Fix idea:** as [[Q4-3 Which refusals wake a person to change their plan|Q4-3]] settles; and for an ambiguous target, a refusal that names the choices ("there are two piles of timber
  here: Hugh's by the door and the common pile").


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]
