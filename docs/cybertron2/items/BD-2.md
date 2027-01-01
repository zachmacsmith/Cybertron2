---
id: BD-2
kind: bug
title: Someone with a handcart who is over the limit on a cart track is told they can carry only the weight of a person on foot
owner: "37.4"
state: open
created: "2027-01-01"
seq: 59
parent: ["W4-4"]
relates: ["WD-1"]
checked: [{"version": "", "has": "yes", "where": "cybertron2/engine/prompt.py:717", "by": "agent-D", "on": "2027-01-01"}]
part: travel
relates_why: ["WD-1: found while measuring transport"]
seen: [{"run": "wealdmarch_10_ash-heads-opus55_reed-heads-opus56", "day": "14", "who": "Henry", "version": "0.1.1", "commit": "1c7681be53f5", "note": "lighten_prompt calls here.capacity() without the road's track; the daily line in view.py:95 does the same. In Wealdmarch 10 and 12 all 33 such prompts on a cart track gave the wrong limit.", "on": "2027-01-01"}]
size: some
sure: suspected
sure_by: agent-D
type: interface
---
