---
id: BC-1
kind: bug
title: A father is told of a birth he was not there for
owner: "37.4"
state: open
created: "2026-12-27"
seq: 1
parent: ["W4-4"]
checked: [{"version": "0.1.0", "commit": "00c8cb9b6dba", "has": "yes", "where": "run.py:672", "by": "site", "on": "2026-12-27"}, {"version": "0.1.1", "commit": "1c7681be53f5", "has": "yes", "where": "run.py:700", "by": "site", "on": "2026-12-27"}]
note: "One named case: Ranulf, World 2, day 8."
part: births
reader_care: Very little. A travelling father may act on news a little early.
reader_title: Fathers hear of a birth even when far away
reader_what: The morning after a birth, the father is told of it wherever he is. He should learn of it only if he was there or when someone tells him.
seen: [{"run": "wealdmarch_10_ash-heads-opus55_reed-heads-opus56", "day": "8", "version": "0.1.1", "commit": "1c7681be53f5", "on": "2026-12-27"}]
size: small
sources: ["docs/review/44_wiki_check/v0.1.0/faults.json"]
sure: confirmed
sure_by: site, read in both engines 27 Dec
type: engine
---
- **What happens:** the night's lines tell the child's father "In the night Hawise gave birth to your daughter, Ysolt" wherever he
  is. The mother's line is right (she was there); the father's has no test that he was at the place.
- **Evidence:** Wealdmarch 10 (`wealdmarch_10_ash-heads-opus55_reed-heads-opus56`, engine v0.2.2), day 8: Ranulf slept out on the
  road from Millford to Reedwick (journal: `d7.night depart`, `transit road:Millford-Reedwick`); Hawise gave birth at Reedwick
  (`d7.night birth`); Ranulf's night lines carried the birth.
- **Code:** `cybertron2/engine/run.py:705` (`night_lines`, the `elif n == child.get("father")` branch); overhaul branch
  `engine/day.py:695`, same.
- **Why a fault:** news no sense carried (the senses guide: never what the person was not present for). The comment cites D2-141,
  which is about pregnancy and food, not about telling the father.
- **Cost:** small; it gives news a day early, and to someone who could be far away.
- **Fix idea:** tell the father only if he slept at the same place; otherwise he learns it as any other news, on arrival or by word.
