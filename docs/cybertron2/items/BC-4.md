---
id: BC-4
kind: bug
title: "\"Here today\" leaves out the people one is dealing with"
owner: "37.4"
state: open
created: "2026-12-27"
seq: 4
parent: ["W4-4"]
checked: [{"version": "0.1.0", "commit": "00c8cb9b6dba", "has": "yes", "where": "view.py:17", "by": "site", "on": "2026-12-27"}, {"version": "0.1.1", "commit": "1c7681be53f5", "has": "yes", "where": "view.py:17", "by": "site", "on": "2026-12-27"}]
note: In the v0.0 run scanned no message was ever cut short (0 of 5,849), so there it may never bite. In one World 2 run 1,962 of 27,998 messages were cut. Seen by name with Jory, World 2, day 83.
part: talk
reader_care: People may wrongly think a person is away, and not speak to them. It matters mostly in World 2, where villages are larger, and for visitors with few relatives nearby.
reader_title: The list of who is present stops at ten names
reader_what: Each morning a person is told who is in their village, but only ten are named and the rest are counted. Household and kin come first. Someone they are looking for can be among the unnamed.
seen: [{"run": "wealdmarch_10_ash-heads-opus55_reed-heads-opus56", "day": "83", "version": "0.1.1", "commit": "1c7681be53f5", "on": "2026-12-27"}]
size: some
sources: ["docs/review/44_wiki_check/v0.1.0/faults.json"]
sure: confirmed
sure_by: site, read in both engines 27 Dec
type: interface
---
- **What happens:** the morning message names at most 10 of the people present (`PRESENT_MAX`), one's household first, then kin,
  then the rest in no chosen order, and counts the others ("and 4 others"). Someone one has live dealings with (sought for days,
  about to partner, with an open offer, who spoke to one) can be among the uncounted. Private words and acts with a person need
  them here, so a person reads the missing name as "not here".
- **Evidence:** Wealdmarch 10, day 83: Jory, a guest at Croft House, had searched Millford for Rohese for days (his `partner` and
  `try` with her refused on days 79 to 81: "there is nobody called 'Rohese' here"). On day 83 she was at Reedholme with him all
  day (weeding, fishing; they became partners that evening), but his "Here today" named ten others and "4 others". He wrote "I
  speak aloud because I cannot send her a private word", with 3 private messages and 2 used. A `tell` to her would have been
  delivered.
- **Code:** `cybertron2/engine/view.py` (`_present`, `PRESENT_MAX = 10`); the overhaul branch keeps it (`engine/view.py:22`).
- **Cost:** here one unit of work (he spoke aloud instead); in a 64-person village it hides most of who is present, worst for
  guests and travellers, who have few kin to be listed first.
- **Fix idea:** name everyone present (a name is a word or two), or put first those one has dealings with: open offers either
  way, who spoke to one or was spoken to, a partner sought, one's host.
