---
id: BC-5
kind: bug
title: A refused act does not stop the acts that depended on it
owner: "37.4"
state: open
created: "2026-12-27"
seq: 5
parent: ["W4-4"]
checked: [{"version": "0.1.0", "commit": "00c8cb9b6dba", "has": "yes", "where": "run.py:1082", "by": "site", "on": "2026-12-27"}, {"version": "0.1.1", "commit": "1c7681be53f5", "has": "yes", "where": "run.py:1111", "by": "site", "on": "2026-12-27"}]
note: "Read in both trees: only a departure refused for too heavy a load gets a new prompt. The case that raised it has not been looked up in a run. Whether this is a fault or a design choice is partly open (Q4-3)."
part: work
reader_care: A pointless journey or task may come from an earlier refusal and not from poor thinking. Check the start of the day before judging the end of it.
reader_title: A refused task does not stop the plans that depended on it
reader_what: A day's plan is carried out step by step. If one step is refused, the later ones still go ahead. A person can set off on a journey without the goods they meant to collect.
size: some
sources: ["docs/review/44_wiki_check/v0.1.0/faults.json"]
sure: suspected
sure_by: site, read in both engines 27 Dec
sure_why: likely
type: interface
---
- **What happens:** the day's plan runs act by act, and a refused act is skipped while the rest go ahead (`run.py`, the work
  loop: a refusal is recorded and the next act is tried). A departure planned for the evening goes ahead though the take it was
  for was refused.
- **Evidence:** Zach, 27 Dec: Maud went to pick up a pile and then leave; the take was refused because there were several piles
  and the engine did not know which; she left anyway, without what she came for. The run and day are not yet looked up.
- **Why a fault:** D4-127. Only a refused departure under too heavy a load wakes the person again (D4-32, `lighten_prompt`).
- **Fix idea:** as Q4-3 settles; and for an ambiguous target, a refusal that names the choices ("there are two piles of timber
  here: Hugh's by the door and the common pile").
