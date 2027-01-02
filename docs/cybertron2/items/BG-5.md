---
id: BG-5
kind: bug
title: A crop's standing area is changed at night outside the step that should record it, so replaying the steps from the run's record gives a different field
owner: "37.4"
state: open
created: "2027-01-02"
seq: 79
parent: ["W4-4"]
checked: [{"version": "", "has": "yes", "where": "cybertron2/engine/features/herding/herds.py:233", "by": "bodymind", "on": "2027-01-02"}]
part: farming
size: small
sure: suspected
sure_by: bodymind
type: engine
---
The behaviour check's checkpoint property, bots, water/runs_models.yaml, first at d0.night: /farming/crops/Middleham_1/crop/area_left is written outside apply. The other five worlds hold. The same on the overhaul branch at e39bac321 without the body and mind work, run side by side. Which line writes it was not traced; the line named is one place in the night that handles the field.
