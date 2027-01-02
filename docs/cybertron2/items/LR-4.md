---
id: LR-4
kind: deferred
title: "The behaviour check compares against the merge base of --base and HEAD, not --base itself: after a branch is rebased, an older commit given as --base is no longer an ancestor and the check silently compares against the branch's first fork point (found 9 Dec: the overhaul branch rebased at 06:18; base 13e40c60 compared as c26110de, so the night's commits appeared to change four worlds when each was identical against its parent)"
owner: builder
state: open
created: "2026-12-09"
seq: 180
parent: ["WB-2"]
bears_on: ["WB-2", "WA-11"]
table: deferred
waits_on_text: "the builder: warn or refuse when --base is not an ancestor of HEAD, or compare the given commit itself"
---
**The behaviour check compares against the merge base of --base and HEAD, not --base itself: after a branch is rebased, an older commit given as --base is no longer an ancestor and the check silently compares against the branch's first fork point (found 9 Dec: the overhaul branch rebased at 06:18; base 13e40c60 compared as c26110de, so the night's commits appeared to change four worlds when each was identical against its parent)**
