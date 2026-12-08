---
id: WB-3
kind: thread
state: queued
updated: "2026-12-08"
---

# records land (WB-3)

*queued · builder · touched 8 Dec (today)*

> **Next:** pull request 12 green (CI 6.5 min, behaviour unchanged); Zach merges it on GitHub (rebase), the merge from this session was refused by its permission check; then the workflow check pull request (records scope read from main's copy), then land tried for real

## What it is
records land: record commits on a code branch reach main by a records-only pull request that merges itself (default 1, [[DR-2 Shared records and decisions live on main, never stranded on feature…|DR-2]] (2)); records commit --land

## Done so far, and what is left
built 8 Dec: tools/records.py land and scope, tests/test_records_land.py (3 tests on a scratch clone), skill and CLAUDE.md; commit 51533910


## Linked
- parent: [[WR-1 Record-keeping to enforcement redesign|Record-keeping to enforcement redesign (WR-1)]]


## Mentioned by
- [[OB-3 Build records commit opening and auto-merging records-only pull…|Build records commit opening and auto-merging records-only pull… (OB-3)]]
