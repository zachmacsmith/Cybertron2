---
id: BG-5
kind: bug
state: open
updated: "2027-01-02"
---

# A crop's standing area is changed at night outside the step that… (BG-5)

*open · 37.4*

## Text
The behaviour check's checkpoint property, bots, water/runs_models.yaml, first at d0.night: /farming/crops/Middleham_1/crop/area_left is written outside apply. The other five worlds hold. The same on the overhaul branch at e39bac321 without the body and mind work, run side by side. Which line writes it was not traced; the line named is one place in the night that handles the field.


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]
