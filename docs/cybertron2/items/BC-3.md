---
id: BC-3
kind: bug
title: A fire in the open does not warm someone with no tent or bedroll
owner: "37.4"
state: open
created: "2026-12-27"
seq: 3
parent: ["W4-4"]
checked: [{"version": "0.1.0", "commit": "00c8cb9b6dba", "has": "yes", "where": "needs.py:33", "by": "site", "on": "2026-12-27"}, {"version": "0.1.1", "commit": "1c7681be53f5", "has": "yes", "where": "needs.py:33", "by": "site", "on": "2026-12-27"}]
note: The register's evidence was one unlocated line. I found the same pairing (lit a fire in the open, then 'The night in the cold left you starving') in 5 messages of a stored World 2 run, e.g. Denise, day 93; I did not check each one's gear. Not seen in the v0.0 run scanned.
part: fire
reader_care: Cold nights outdoors were harsher than intended for the least equipped people. It adds to the harm from being put outdoors by the sleeping fault.
reader_title: A campfire does not warm someone without a tent or bedroll
reader_what: "A fire in the open should ease a cold night. For a person with neither a tent nor a bedroll it does nothing: they need as much food, and run the same risk of the cold weakening them, as with no fire at all."
size: some
sources: ["docs/review/44_wiki_check/v0.1.0/faults.json"]
sure: confirmed
sure_by: site, read in both engines 27 Dec
type: engine
---
- **What happens:** someone sleeping out in the cold with no gear lights a fire ("You lit a fire in the open ...; up to 4 slept by
  it") and is still fed and chilled as if there were none: a cold night's need of 2 rations (not 1.6), and the full chance (0.3)
  of the cold's fall of 2 hunger ("The night in the cold left you starving"), even after eating enough ("Ate 2.2 meals").
- **Code:** `cybertron2/engine/needs.py:33-39` (`food`): the open fire's warmth sits inside `if gear:`, and `night._gear` returns
  `None` for someone with neither tent nor bedroll (`night.py:366`), so the branch is skipped. The data has the case it never
  reaches: `camping_fire["out"]` = 1.6 (`data.py`). The overhaul branch keeps the same code (`engine/needs.py:39`).
- **Evidence:** a night line shown by Zach (27 Dec, a Wealdmarch run): "You slept out, with no roof over you. You lit a fire in
  the open ... The night in the cold left you starving. Ate 2.2 meals." The run and person are not yet looked up.
- **Why a fault:** D2-159 (a fire in the open warms) has no exception for the gearless, and the table's `out` entry shows it was
  meant to apply.
- **Cost:** falls on the poorest and least prepared, the ones a fire matters most for.
- **Fix idea:** take the gearless as gear `"out"` for the camping and fire tables.
