---
id: QR-6
kind: ask
title: "Whether the overhaul builds record ownership (wave 2: one owner per record with named operations, its type and defaults declared once), piloted on the herds table, before a second feature package is moved; wild's package still imports 27 engine modules (186 imports)"
owner: arch
state: closed
by: zach
created: "2026-12-09"
seq: 188
parent: ["WA-11"]
answer: One owner per record, with named operations. Writes from outside the owner are banned now. Reads from outside are counted and may only fall. Each record's defaults are declared once, at load. Operations must mean something in the world (herd.lose, herd.calve), not a setter per field.
default: arch's order stands (packages next, wild first, then animals)
default_on: "2026-12-12"
recommend: "yes: herds as the pilot, then the body, goods, people, buildings and parcels; wild's single-use slots merged before a second package, and the second package's new slots counted"
table: asks
---
**(Closed 9 Dec: DA-20.)** **Whether the overhaul builds record ownership (wave 2: one owner per record with named operations, its type and defaults declared once), piloted on the herds table, before a second feature package is moved; wild's package still imports 27 engine modules (186 imports)**: Review note §2, §4.1, §4.2.
