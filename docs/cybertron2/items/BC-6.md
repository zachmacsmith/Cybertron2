---
id: BC-6
kind: bug
title: A member who chooses to sleep at home sleeps outdoors when the beds are full
owner: "37.4"
state: open
created: "2026-12-27"
seq: 6
parent: ["W4-4"]
checked: [{"version": "0.1.0", "commit": "00c8cb9b6dba", "has": "yes", "where": "night.py:391", "by": "site", "on": "2026-12-27"}, {"version": "0.1.1", "commit": "1c7681be53f5", "has": "yes", "where": "night.py:391", "by": "site", "on": "2026-12-27"}]
note: "Sums are mine from the register's per-run counts: 58/288, 202/352, 150/265, 198/365, 80/144. The stored all-Opus 5.6 v0.0 run I had to hand showed it too, but rarely (at least 1 of 70 such mornings, day 44), so it is confirmed there and small in that run."
part: building
pins: [{"version": "overhaul", "want": "fix", "said": "Ping the bug fixes. Redesign yes. Yeah move L-106 as well.", "on": "2027-01-02", "by": "critic"}]
reader_care: Some nights in the open, and some of the cold and extra hunger that followed, came from this and not from a bad decision. It matters most in crowded houses in winter. How many deaths it added to has not been counted.
reader_seen: In the five World 2 runs where it was counted, 688 of 1,414 mornings after a night outdoors followed a choice to sleep at home. The share ran from 20% to 57% by run.
reader_title: Choosing to sleep at home can leave a person outdoors
reader_what: When a house has too few beds, members who say nothing sleep on its floor. A member who says they will sleep at home, and finds no free bed, is put outdoors instead. They are not told why.
seen: [{"run": "wealdmarch_4_ash-heads-fable52_reed-heads-opus55", "day": "16", "who": "Wat", "version": "0.1.1", "commit": "2a8e87795d27", "note": "journal rule: 104 in this run", "on": "2027-01-01"}, {"run": "m5_opus56_s2312", "day": "9", "who": "Hob", "version": "0.1.0", "commit": "3672813beec4", "note": "journal rule: 6 in this run", "on": "2027-01-01"}]
size: large
sources: ["docs/review/44_wiki_check/v0.1.0/faults.json"]
sure: confirmed
sure_by: site, read in both engines 27 Dec
type: engine
---
- **What happens:** the fallback onto the home's floor when its beds are taken covers only members who named no sleeping place. One who names their own house and finds no free bed is left outdoors, with no line saying why; a housemate who said nothing gets the floor.
- **Evidence:** all five runs: of the mornings reading "You slept out", those where the person had chosen their own home: 58 of 288 (run 10), 202 of 352 (11), 150 of 265 (12), 198 of 365 (13), 80 of 144 (14). `docs/review/38_space_engine/81_bug_sweep/findings/sonnet_runs.md` §1.
- **Code:** `night.py:375-433` (`sleeping_places`): a chosen sleeper skips the first loop, so never enters `homeless`, and the floor fallback reads `homeless` only.
- **Why a fault:** D2-165 puts members with no bed on their home's floor; choosing that home should not take it away. Breaks D4-126 too (no reason given). A large share of the cold nights, and the hunger after them, come from this.
