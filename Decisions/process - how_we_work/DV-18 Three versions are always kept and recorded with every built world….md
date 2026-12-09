---
id: DV-18
kind: decision
state: live
updated: "2026-12-09"
---

# Three versions are always kept and recorded with every built world… (DV-18)

*live · 9 Dec · spec: [[process - how_we_work|process/how_we_work]]*

## The rule
**Three versions are always kept and recorded with every built world and every run: the world format (one number for what the engine reads, carried in the world itself, hand-made world files included, and refused at validation when unknown), the generator (a hash of its own modules only, and a release number bumped with a reason whenever a reference world's hash changes), and the engine (a hash of the engine's own modules only, so a generator change does not read as an engine change); resume compares the engine's hash, the world's id and its format**

## Where it came from
conversation (9 Dec: "Zach, 9 Dec, asked 'Isn't that one of the core things that we are always versioning, alongside engine and generator?' and, on whether to make the three versions a standing rule: 'Yes definitely.'")


## Linked
- parent: [[WV-8 The lean generator rebuild, built|The lean generator rebuild, built (WV-8)]]
- decides: [[QV-26 Whether three versions are a standing rule, each recorded with every…|Whether three versions are a standing rule, each recorded with every… (QV-26)]]


## Mentioned by
- [[QV-26 Whether three versions are a standing rule, each recorded with every…|Whether three versions are a standing rule, each recorded with every… (QV-26)]]
- [[QV-29 Where Zach's decisions on the world format disagree with each other|Where Zach's decisions on the world format disagree with each other (QV-29)]]
- [[QV-30 Whether the world format is frozen while arch restructures the engine|Whether the world format is frozen while arch restructures the engine (QV-30)]]
- [[OV-28 Before the world format's design is changed again|Before the world format's design is changed again (OV-28)]]
- [[Proposal a world as a built artefact what a world is, how it is…|Proposal: a world as a built artefact: what a world is, how it is…]]
- [[Proposal the world format and its schema|Proposal: the world format and its schema]]
- [[How we work the process and its mechanisms|How we work: the process and its mechanisms]]
- [[The world format against Zach's decisions (9 Dec 2026)|The world format against Zach's decisions (9 Dec 2026)]]
- [[world_schema.md as it stood before the rewrite of 9 Dec (drafts 1 to…|world_schema.md as it stood before the rewrite of 9 Dec (drafts 1 to…]]
- [[Second review of the world format's schema §6, the target shape|Second review of the world format's schema: §6, the target shape]]
