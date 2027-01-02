---
id: BC-9
kind: bug
title: "Hunting parties never form: companions on a hunt are silently dropped"
owner: "37.4"
state: open
created: "2026-12-27"
seq: 9
parent: ["W4-4"]
checked: [{"version": "0.1.0", "commit": "00c8cb9b6dba", "has": "yes", "where": "run.py:1041; parties.py:20", "by": "site", "on": "2026-12-27"}, {"version": "0.1.1", "commit": "1c7681be53f5", "has": "yes", "where": "run.py:1070; parties.py:20", "by": "site", "on": "2026-12-27"}]
note: The register's 'one You set out ... with line in all five runs' conflicts with opus_runs.md, which says none; I wrote none, and found none in the two runs I scanned. The v0.0 run scanned had 144 hunts with company asked for and no party. An act written in the older form ('gather' plus the method) would still work; none was seen.
part: hunting
pins: [{"version": "overhaul", "want": "fix", "said": "Ping the bug fixes. Redesign yes. Yeah move L-106 as well.", "on": "2027-01-02", "by": "critic"}]
reader_care: Every hunt in these runs was in effect a solo hunt. Do not read the lack of group hunting as a choice not to cooperate. Large game was harder to take than intended.
reader_seen: In the five World 2 runs where it was counted, 783 hunts asked for company and no party formed.
reader_title: Hunting parties never form
reader_what: People can ask to hunt with others. The request is dropped without a word, so everyone hunts alone. Hunting drives, which need a group, are refused even when others have agreed to join.
seen: [{"run": "wealdmarch_4_ash-heads-fable52_reed-heads-opus55", "day": "15", "who": "Herbert", "version": "0.1.1", "commit": "2a8e87795d27", "note": "journal rule: 28 in this run", "on": "2027-01-01"}, {"run": "m5_opus56_s2312", "day": "31", "who": "Piers", "version": "0.1.0", "commit": "3672813beec4", "note": "journal rule: 12 in this run", "on": "2027-01-01"}, {"run": "m1b_sonnet55", "day": "45", "who": "Ralf", "version": "0.1.0", "commit": "008566ebe3cb", "note": "journal rule: 1 in this run", "on": "2027-01-01"}]
size: large
sources: ["docs/review/44_wiki_check/v0.1.0/faults.json"]
sure: confirmed
sure_by: site, read in both engines 27 Dec
type: engine
---
- **What happens:** people ask for company with `{"do": "hunt the wild", "with": ...}`; the party code knows only `"do": "gather"` and is handed the plans before act names are normalised, so everyone hunts alone and drives that need a crew are refused.
- **Evidence:** acts with `with` on a hunt in the decisions: 219 (run 10), 98 (11), 346 (12), 89 (13), 31 (14), more for stalking and drives; one "You set out ... with" line in all five runs. Run 10, Baldwin (Opus), day 21: the drives were refused "even though the others said they had joined". `docs/review/38_space_engine/81_bug_sweep/findings/opus_runs.md` §1.
- **Code:** `run.py:1062-1070` (`HP.resolve(w, plans)` on the raw acts); `parties.py:20-30` (`hunting`: `do == "gather"` only).
- **Why a fault:** every cooperative hunt in these runs was a solo hunt; D4-126 too (the `with` vanishes without a word).
