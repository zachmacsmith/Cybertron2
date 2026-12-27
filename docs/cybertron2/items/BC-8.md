---
id: BC-8
kind: bug
title: A mended house still shows "a fresh crack" beside "is sound"
owner: "37.4"
state: open
created: "2026-12-27"
seq: 8
parent: ["W4-4"]
checked: [{"version": "0.1.0", "commit": "00c8cb9b6dba", "has": "yes", "where": "verbs.py:2972; signs.py:524", "by": "site", "on": "2026-12-27"}, {"version": "0.1.1", "commit": "1c7681be53f5", "has": "yes", "where": "verbs.py:2990; signs.py:524", "by": "site", "on": "2026-12-27"}]
note: "Also in the v0.0 run scanned: 104 messages."
part: building
reader_care: Expect many refused repairs, and some timber fetched for nothing. Refused repairs are not a clean sign of poor planning, though many come from several people choosing the same job on the same morning.
reader_seen: 2,449 morning messages in the five World 2 runs where it was counted said both things. Haiku 5.5 planned the needless repair in 17% of them, and Sonnet and Opus in 8%.
reader_title: A mended house still shows a fresh crack
reader_what: After a damaged house is repaired, the sign of the crack stays for up to two days. The same message then says the house is sound and that its wall has a fresh crack. Nobody is told it was mended, so others in the house try to mend it again.
size: some
sources: ["docs/review/44_wiki_check/v0.1.0/faults.json"]
sure: confirmed
sure_by: site, read in both engines 27 Dec
type: interface
---
- **What happens:** repairing does not clear the record of the break, and the crack sign reads that record, not the building's level, so for up to two days after the mending one message says both. The daily line of what changed does not report a change between the upper levels, so no one is told it was mended, and housemates queue to mend it again.
- **Evidence:** 2,449 morning messages across the five runs carry both; Haiku planned the refused repair in 17% of them, Sonnet and Opus in 8%. `docs/review/38_space_engine/81_bug_sweep/findings/sonnet_runs.md` §4, `haiku_players.md` §3, `refusals.md` §2.
- **Code:** `verbs.py:2990-3024` (`_repair`); `signs.py:518-525` (`BROKE`, lingering `age <= 2`).
