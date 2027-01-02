---
id: QA-76
kind: ask
state: open
updated: "2027-01-02"
---

# How a feature answers the rest of the engine (QA-76)

*open · arch*

## The question
**(Reopened 2 Jan: closed 27 Dec as already settled by [[DA-25 (Unconfirmed, 2 Jan|DA-25]] and [[DA-24 (Unconfirmed, 2 Jan|DA-24]], which agents wrote and Zach has not confirmed ([[QF-1 Which clauses of the six restructure rulings written by agents|QF-1]]). His words then, to the whole list: "the rest look fine too. (27 Dec, on the list of questions to close; spelling corrected)".)** **(Closed 27 Dec: closed as dead after the triage, with Zach's yes in conversation. [[DA-25 (Unconfirmed, 2 Jan|DA-25]] R1: "ids in, answers out (a public function takes an id... never a record the caller fetched)"; [[DA-24 (Unconfirmed, 2 Jan|DA-24]]: outside code "reads none of its records". Ruled after the ask.)** **How a feature answers the rest of the engine: named queries returning ids, names and places, not its records**: default taken: herding answers named queries (names_at, on_parcel, name_of, parcel_of, home_at, by_tag, counted_at, grazing_at, held_by, ...) that return answers, never a record; Here and NodeView forward to them (herd_names, herds_on, herd_lines, herd_parcel, herd_home); herd logic found in core files (remembering one's beasts, the herd readiness checks, finding a herd by a word) moves into herding. Inside the folder, modules still read records through Here.herds and state.at. Alternative not taken: a typed read-only view of a herd (a frozen record) handed out to readers, which would let them read every field. The same shape is meant for farming and building.


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]
- relates: [[QF-1 Which clauses of the six restructure rulings written by agents|Which clauses of the six restructure rulings written by agents (QF-1)]]
