---
id: BC-7
kind: bug
title: Households are not told reliably that a child has grown, and caring for the youth is refused with a wrong reason
owner: "37.4"
state: open
created: "2026-12-27"
seq: 7
parent: ["W4-4"]
checked: [{"version": "0.1.0", "commit": "00c8cb9b6dba", "has": "yes", "where": "life.py:172; verbs.py:3131", "by": "site", "on": "2026-12-27"}, {"version": "0.1.1", "commit": "1c7681be53f5", "has": "yes", "where": "life.py:208; verbs.py:3149", "by": "site", "on": "2026-12-27"}]
note: Seen in the v0.0 run scanned too, but only in 5 messages (all Opus 5.6), so it was much smaller there. I would call it medium for all-Opus worlds.
part: households
pins: [{"version": "overhaul", "want": "fix", "said": "Ping the bug fixes. Redesign yes. Yeah move L-106 as well.", "on": "2027-01-02", "by": "critic"}]
reader_care: Work was wasted on care that was no longer needed, and some people wrongly believed a child was lost or in danger. Most of the affected people in World 2 were played by Haiku 5.5, who also do most of the caring, so this is not a fair comparison between models.
reader_seen: In the five World 2 runs where it was counted, about 1,500 to 1,700 care acts were aimed at youths, one of them 78 days late. About 74% of the people concerned were not shown the news within the next two days.
reader_title: Households are often not told that a child has grown up
reader_what: Children become youths after about twelve days. The news reaches their carers only by chance. Carers who go on looking after a youth are told there is no child of that name here, which reads as if the child were missing.
size: large
sources: ["docs/review/44_wiki_check/v0.1.0/faults.json"]
sure: confirmed
sure_by: site, read in both engines 27 Dec
type: interface
---
- **What happens:** the "X is grown now, a youth" event reaches carers only if they happen to notice it; the child's lines simply leave the message. Carers go on caring for weeks, and are refused with "there is no child called X here", which reads as "not here".
- **Evidence:** three readers found it apart. About 1,500 to 1,700 care acts on youths across the five runs, the longest 78 days after; 368 of 516 carer and child pairs, and 74% of those concerned, never had the line. A parent in another household (run 11, Simon) cared for his grown children for three weeks, decided the other house was barred, and dismissed a true report. `docs/review/38_space_engine/81_bug_sweep/findings/refusals.md` §1, `haiku_players.md` §1, `sonnet_runs.md` §2-3.
- **Code:** `life.py:208` (the event: no dawn delivery, no `about`); `verbs.py:3145-3149` (the refusal's reason).
- **Why a fault:** D4-126: the reason is wrong (the person is here; they are no longer a child).
