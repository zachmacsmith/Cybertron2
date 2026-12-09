---
id: DV-10
kind: decision
state: live
updated: "2026-12-08"
---

# A4b (one layer file per stage, a runner that starts from any stage)… (DV-10)

*live · 8 Dec · spec: [[architecture - satellites|architecture/satellites]], [[world - generation|world/generation]]*

## The rule
**A4b (one layer file per stage, a runner that starts from any stage) is built before A4 (the capacity model); the capacity model is one encapsulated module with an interface the generator builds against now, its internals grown later; heat is one instance of a general system of needs, so a new need joins it**

## Where it came from
conversation (8 Dec: "Why can't we make one capacity module, but it should already be its own module encapsulated well enough and not entangled with things, so that we can properly build it out later and build against its interface rn for the generator. Also, heat should just be a specific instance of a more general system of needs for if we add more needs as we go? Can we do A4b first instead? I feel like that doesn't need A4?")


## Linked
- parent: [[WV-8 The lean generator rebuild, built|The lean generator rebuild, built (WV-8)]]


## Mentioned by
- [[The satellites builders, analyses, players and readers outside the…|The satellites: builders, analyses, players and readers outside the…]]
- [[Proposal a world as a built artefact what a world is, how it is…|Proposal: a world as a built artefact: what a world is, how it is…]]
- [[The systems around the engine|The systems around the engine]]
- [[Generating a landscape|Generating a landscape]]
- [[07 The build plan (short)|07: The build plan (short)]]
- [[The world format against Zach's decisions (9 Dec 2026)|The world format against Zach's decisions (9 Dec 2026)]]
