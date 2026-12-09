---
id: D4-100
kind: decision
state: live
updated: "2026-11-20"
---

# The world record's shape is declared and versioned (D4-100)

*live · 4 Nov · spec: [[core - world_schema|core/world_schema]]*

## The rule
**The world record's shape is declared and versioned:** `world_schema` in every world and checkpoint and in the journal's meta; schema.py declares the fields of every table, the top-level keys and the day's record; every change bumps the number and is written in spec/core/world_schema.md; a test fails on an undeclared field or a shape changed without its version

## Where it came from
conversation ("Go ahead with the world schema number and changelog and write a proposal for the rest"); proposals/run_data_interface.md (part 1, retrospective)

## What it replaced
none (the world's shape was unversioned; only the journal's tables had a schema)


## Mentioned by
- [[Q-48 The engine as feature packages|The engine as feature packages (Q-48)]]
- [[QA-87 A feature's own records declared in the world's shape|A feature's own records declared in the world's shape (QA-87)]]
- [[QV-30 Whether the world format is frozen while arch restructures the engine|Whether the world format is frozen while arch restructures the engine (QV-30)]]
- [[OV-19 Propose to 37.4 and arch|Propose to 37.4 and arch (OV-19)]]
- [[OV-28 Before the world format's design is changed again|Before the world format's design is changed again (OV-28)]]
- [[The engine as a small core and feature packages design specification|The engine as a small core and feature packages: design specification]]
- [[A fixed data interface for runs versioned shapes, one read layer…|A fixed data interface for runs: versioned shapes, one read layer…]]
- [[Proposal the wild layer, one general system for ecosystems and…|Proposal: the wild layer, one general system for ecosystems and…]]
- [[Proposal a world as a built artefact what a world is, how it is…|Proposal: a world as a built artefact: what a world is, how it is…]]
- [[Proposal the world format and its schema|Proposal: the world format and its schema]]
- [[The world record's shape and its version|The world record's shape and its version]]
- [[01 The world format the built world on disk, field by field|01: The world format: the built world on disk, field by field]]
- [[06 The ecology stage at day 0, and the engine's side load as a…|06: The ecology stage at day 0, and the engine's side: load as a…]]
- [[03 (Opus) failures that trace, or may trace, to how a world is…|03 (Opus): failures that trace, or may trace, to how a world is…]]
- [[The world format against Zach's decisions (9 Dec 2026)|The world format against Zach's decisions (9 Dec 2026)]]
- [[world_schema.md as it stood before the rewrite of 9 Dec (drafts 1 to…|world_schema.md as it stood before the rewrite of 9 Dec (drafts 1 to…]]
- [[Independent review of proposalsworld_schema.md (the world format's…|Independent review of `proposals/world_schema.md` (the world format's…]]
- [[Second review of the world format's schema §6, the target shape|Second review of the world format's schema: §6, the target shape]]
- *and 2 index or audit notes*
