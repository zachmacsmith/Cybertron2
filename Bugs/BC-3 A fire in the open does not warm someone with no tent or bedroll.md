---
id: BC-3
kind: bug
state: open
updated: "2026-12-27"
---

# A fire in the open does not warm someone with no tent or bedroll (BC-3)

*open · 37.4*

## Text
- **What happens:** someone sleeping out in the cold with no gear lights a fire ("You lit a fire in the open ...; up to 4 slept by
  it") and is still fed and chilled as if there were none: a cold night's need of 2 rations (not 1.6), and the full chance (0.3)
  of the cold's fall of 2 hunger ("The night in the cold left you starving"), even after eating enough ("Ate 2.2 meals").
- **Code:** `cybertron2/engine/needs.py:33-39` (`food`): the open fire's warmth sits inside `if gear:`, and `night._gear` returns
  `None` for someone with neither tent nor bedroll (`night.py:366`), so the branch is skipped. The data has the case it never
  reaches: `camping_fire["out"]` = 1.6 (`data.py`). The overhaul branch keeps the same code (`engine/needs.py:39`).
- **Evidence:** a night line shown by Zach (27 Dec, a Wealdmarch run): "You slept out, with no roof over you. You lit a fire in
  the open ... The night in the cold left you starving. Ate 2.2 meals." The run and person are not yet looked up.
- **Why a fault:** [[D2-159 Shelter and fire are separate|D2-159]] (a fire in the open warms) has no exception for the gearless, and the table's `out` entry shows it was
  meant to apply.
- **Cost:** falls on the poorest and least prepared, the ones a fire matters most for.
- **Fix idea:** take the gearless as gear `"out"` for the camping and fire tables.


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]
