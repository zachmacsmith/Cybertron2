---
id: WR-5
kind: thread
state: active
updated: "2026-12-27"
---

# Building the records and agents tooling (WR-5)

*active · critic · touched 27 Dec (today)*

> **Next:** Piece 7, the check for returning ideas

## What it is
Zach, 27 Dec: 'Can you fork yourself to build and test 4, 5, 6, 7, 8, 9 in the background reporting as it goes', in a chat of its own so Zach can follow and step in

## Done so far, and what is left
27 Dec: pieces 4 to 6 built on claude/records-build, not merged. 6: flags kept as events, one append-only file per agent, so two agents never conflict; raise, reply, settle, reject, group; first on opening a thread, one line after any command; a thread cannot be closed over an open flag. Left out: channels of their own, waking an idle agent, moving the board

## Where
- `docs/review/43_threads/build_brief.md`
- `branch claude/records-build`


## Linked
- parent: [[WR-4 Agents that register themselves, standing roles, and how agents read…|Agents that register themselves, standing roles, and how agents read… (WR-4)]]


## Mentioned by
- [[WR-4 Agents that register themselves, standing roles, and how agents read…|Agents that register themselves, standing roles, and how agents read… (WR-4)]]
