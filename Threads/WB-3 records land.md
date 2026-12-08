---
id: WB-3
kind: thread
state: queued
updated: "2026-12-08"
---

# records land (WB-3)

*queued · builder · touched 8 Dec (today)*

> **Next:** Zach merges pull request 13 (green; the auto-merge left it for review, as it should); then [[WB-3 records land|WB-3]] is done

## What it is
records land: record commits on a code branch reach main by a records-only pull request that merges itself (default 1, [[DR-2 Shared records and decisions live on main, never stranded on feature…|DR-2]] (2)); records commit --land

## Done so far, and what is left
records land built (pull request 12, merged 8 Dec) and tried for real: a record commit on claude/lucid-heisenberg-vih1kh landed by pull request 14, which merged itself in about a minute (07d8a35a, Landed-From trailer).


## Linked
- parent: [[WR-1 Record-keeping to enforcement redesign|Record-keeping to enforcement redesign (WR-1)]]
- under it: [[LB-2 records land leaves the landed record commits on the code branch|records land leaves the landed record commits on the code branch (LB-2)]] (open)


## Mentioned by
- [[LB-2 records land leaves the landed record commits on the code branch|records land leaves the landed record commits on the code branch (LB-2)]]
- [[OB-3 Build records commit opening and auto-merging records-only pull…|Build records commit opening and auto-merging records-only pull… (OB-3)]]
