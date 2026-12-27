---
id: LR-2
kind: deferred
title: "The records tooling's session registry: SESSIONS is written in tools/records.py, so every new session must change code (a pull request, DA-4) before it records anything; the builder's and critic's codes went in by a records commit. Move it to a records file with a records register <session> <code> command that refuses a code already taken"
owner: critic
state: closed
by: agent
created: "2026-12-09"
seq: 168
parent: ["WR-1"]
bears_on: ["WR-1"]
table: deferred
waits_on_text: Zach's go and a code pull request to tools/records.py (CLAUDE.md and the records skill list the codes)
---
**(Closed 27 Dec: done: agents register themselves, pull request 191.)** **The records tooling's session registry: SESSIONS is written in tools/records.py, so every new session must change code (a pull request, DA-4) before it records anything; the builder's and critic's codes went in by a records commit. Move it to a records file with a records register <session> <code> command that refuses a code already taken**: Zach, 9 Dec: 'Why is a new session changing the records.py? Is there not a way to tool call register yourself?' then 'flag the tooling fix and something for later'. Meanwhile this review records under the critic's code.
