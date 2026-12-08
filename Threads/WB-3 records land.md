---
id: WB-3
kind: thread
state: queued
updated: "2026-12-08"
---

# records land (WB-3)

*queued · builder · touched 8 Dec (today)*

> **Next:** pull request 12 (records land) waits for CI and Zach's go to merge; then a check pull request switching records-automerge.yml to records scope read from main's copy (kept in the builder's scratchpad); then land tried for real on a branch's records

## What it is
records land: record commits on a code branch reach main by a records-only pull request that merges itself (default 1, [[DR-2 Shared records and decisions live on main, never stranded on feature…|DR-2]] (2)); records commit --land

## Done so far, and what is left
built 8 Dec: tools/records.py land and scope, tests/test_records_land.py (3 tests on a scratch clone), skill and CLAUDE.md; commit 51533910


## Linked
- parent: [[WR-1 Record-keeping to enforcement redesign|Record-keeping to enforcement redesign (WR-1)]]


## Mentioned by
- [[OB-3 Build records commit opening and auto-merging records-only pull…|Build records commit opening and auto-merging records-only pull… (OB-3)]]
