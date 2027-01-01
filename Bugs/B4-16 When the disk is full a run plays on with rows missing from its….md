---
id: B4-16
kind: bug
state: open
updated: "2027-01-01"
---

# When the disk is full a run plays on with rows missing from its… (B4-16)

*open · 37.4*

## Text
A write to the run's record that fails is printed and passed over, and the day goes on. Questions, replies and commits of that time are missing, the morning stays open, and when the run is next carried on it is marked aborted and the count of failures is set back to 0, so nothing in the run says its record has holes. Play itself is not touched: what people did and were told is as it should be.

Seen in two of the 193 published runs whose tables could be read: Wealdmarch 6, day 19, and Wealdmarch 6b, day 20. Counts of talk and of private words on those two days are too low, and any check that reads them finds words that seem never to have arrived. A plain resume of such a run can also leave one day committed twice, which readers would count double (made in the small world by the investigator, not repeated).

Corrected 1 Jan: this entry first said that private words were lost and people skipped. They were not. The part is given as players for want of one for the record.


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]


## Mentioned by
- [[L4-1 Teach the run rules to say when a run's record has holes, and not to…|Teach the run rules to say when a run's record has holes, and not to… (L4-1)]]
- [[Leads what the checks find, sorted into the bug register by an…|Leads: what the checks find, sorted into the bug register by an…]]
