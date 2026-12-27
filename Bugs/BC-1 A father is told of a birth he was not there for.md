---
id: BC-1
kind: bug
state: open
updated: "2026-12-27"
---

# A father is told of a birth he was not there for (BC-1)

*open · 37.4*

## Text
- **What happens:** the night's lines tell the child's father "In the night Hawise gave birth to your daughter, Ysolt" wherever he
  is. The mother's line is right (she was there); the father's has no test that he was at the place.
- **Evidence:** Wealdmarch 10 (`wealdmarch_10_ash-heads-opus55_reed-heads-opus56`, engine v0.2.2), day 8: Ranulf slept out on the
  road from Millford to Reedwick (journal: `d7.night depart`, `transit road:Millford-Reedwick`); Hawise gave birth at Reedwick
  (`d7.night birth`); Ranulf's night lines carried the birth.
- **Code:** `cybertron2/engine/run.py:705` (`night_lines`, the `elif n == child.get("father")` branch); overhaul branch
  `engine/day.py:695`, same.
- **Why a fault:** news no sense carried (the senses guide: never what the person was not present for). The comment cites [[D2-141 Pregnancy raises the mother's food need|D2-141]],
  which is about pregnancy and food, not about telling the father.
- **Cost:** small; it gives news a day early, and to someone who could be far away.
- **Fix idea:** tell the father only if he slept at the same place; otherwise he learns it as any other news, on arrival or by word.


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]
