---
id: LA-8
kind: deferred
title: Seven of the buildings' owner's operations set one field whose shape the caller still builds (works, fitting_work, fittings, unfinished, mending, door; the wild's sections_now)
owner: arch
state: open
created: "2026-12-09"
seq: 173
parent: ["WA-17"]
waits_on: ["WA-12"]
table: deferred
---
**Seven of the buildings' owner's operations set one field whose shape the caller still builds (works, fitting_work, fittings, unfinished, mending, door; the wild's sections_now)**: Routing is done (writes from outside 82 -> 1), encapsulation is partial: verbs.py and wild/weir.py still build the works record (kind, units left, tech, by), a fitting's work, a build's unfinished record and a mending's record before handing them over. Next: operations named by what happens (a room begun, a rebuilding begun, worked on, done; a mending begun and worked) that build the shape themselves, so a change to that shape touches the owner alone.
