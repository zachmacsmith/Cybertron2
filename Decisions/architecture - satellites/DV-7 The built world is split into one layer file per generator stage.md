---
id: DV-7
kind: decision
state: live
updated: "2026-12-08"
---

# The built world is split into one layer file per generator stage (DV-7)

*live · 8 Dec · spec: [[architecture - satellites|architecture/satellites]], [[world - generation|world/generation]]*

## The rule
**The built world is split into one layer file per generator stage (land, places, society, people, livelihoods) in its directory, each stage reading only the layers before it, with a runner that starts from any stage given the earlier layers; built after the one capacity model (A4) and before the engine reads the built world (A5). Per-stage caching stays deferred ([[LV-1 Generator caching|LV-1]]).**

## Where it came from
conversation (8 Dec: "I agree")


## Linked
- parent: [[WV-8 The lean generator rebuild, built|The lean generator rebuild, built (WV-8)]]
- decides: [[OV-14 Split the built world into one layer file per stage|Split the built world into one layer file per stage (OV-14)]]


## Mentioned by
- [[QV-29 Where Zach's decisions on the world format disagree with each other|Where Zach's decisions on the world format disagree with each other (QV-29)]]
- [[QV-30 Whether the world format is frozen while arch restructures the engine|Whether the world format is frozen while arch restructures the engine (QV-30)]]
- [[OV-14 Split the built world into one layer file per stage|Split the built world into one layer file per stage (OV-14)]]
- [[OV-28 Before the world format's design is changed again|Before the world format's design is changed again (OV-28)]]
- [[The satellites builders, analyses, players and readers outside the…|The satellites: builders, analyses, players and readers outside the…]]
- [[Proposal the range tool what worlds a statement makes, read over…|Proposal: the range tool: what worlds a statement makes, read over…]]
- [[Proposal sites as data, land shaped by pinned places, and one pin…|Proposal: sites as data, land shaped by pinned places, and one pin…]]
- [[Proposal a world as a built artefact what a world is, how it is…|Proposal: a world as a built artefact: what a world is, how it is…]]
- [[Proposal the world format and its schema|Proposal: the world format and its schema]]
- [[The systems around the engine|The systems around the engine]]
- [[Generating a landscape|Generating a landscape]]
- [[07 The build plan (short)|07: The build plan (short)]]
- [[The world format against Zach's decisions (9 Dec 2026)|The world format against Zach's decisions (9 Dec 2026)]]
- [[world_schema.md as it stood before the rewrite of 9 Dec (drafts 1 to…|world_schema.md as it stood before the rewrite of 9 Dec (drafts 1 to…]]
- [[Independent review of proposalsworld_schema.md (the world format's…|Independent review of `proposals/world_schema.md` (the world format's…]]
