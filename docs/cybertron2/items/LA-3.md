---
id: LA-3
kind: deferred
title: "Rewinding or forking a run with an evening or a night's urgent call fails: branch.order looks each step up in a fixed tuple (dawn, decide, talk.0, talk.1, work, settle, night, memory) that lacks evening and fuse, and raises; it runs through the SQL function key_later on every request key when a run is cut (branch.py:24-66; found by an outside review, checked 8 Dec by calling order('d3.evening'), not end to end)"
owner: "37.4"
state: open
created: "2026-12-08"
seq: 164
parent: ["W-112"]
relates: ["Q-49"]
bears_on: ["W-112"]
notes: "Confirmed end to end on 8 Dec (arch): rewind of a bot run of nutrition/eelmouth.yaml fails in branch._cut on d0.evening. Fixed on builder's branch claude/lucid-heisenberg-vih1kh (d682aa8c, WB-1: evening added to branch.STEPS); close when it reaches main."
relates_why: ["Q-49: Q-49 (a), 16 Nov, found the same branch.STEPS fault; LA-3 confirms it end to end"]
table: deferred
waits_on_text: "37.4 to fix (the phase list's contract should own step order: contracts.md §3)"
---
**Rewinding or forking a run with an evening or a night's urgent call fails: branch.order looks each step up in a fixed tuple (dawn, decide, talk.0, talk.1, work, settle, night, memory) that lacks evening and fuse, and raises; it runs through the SQL function key_later on every request key when a run is cut (branch.py:24-66; found by an outside review, checked 8 Dec by calling order('d3.evening'), not end to end)**
