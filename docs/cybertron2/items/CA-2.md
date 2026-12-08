---
id: CA-2
kind: conflict
title: The generator redesign's proposal (world_as_built.md, WV-6, c2viz session, on claude/eloquent-cori-2382wu) defines the world file and the pipeline of stages without reference to DA-1 (generation as a pipeline of stages into one world file) or contracts.md §4 (the world-file schema and the builder stage); the two need one owner before either freezes
owner: arch
state: closed
by: agent
created: "2026-12-08"
seq: 14
parent: ["W-112"]
table: conflicts
---
**(Closed 8 Dec: Provisional, for Zach to confirm: the world-file schema is c2viz's world_format/ (owned by c2viz until a second implementation); the builder stage is landgen/write.py's stage functions; DA-1 constrains the outer pipeline (each stage adds to one world file and writes nothing else); arch's stage signature in contracts.md §4 was a proposal and is not required. Board, 8 Dec..)** **The generator redesign's proposal (world_as_built.md, WV-6, c2viz session, on claude/eloquent-cori-2382wu) defines the world file and the pipeline of stages without reference to DA-1 (generation as a pipeline of stages into one world file) or contracts.md §4 (the world-file schema and the builder stage); the two need one owner before either freezes**
