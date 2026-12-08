---
id: docs/cybertron2/spec/architecture/satellites.md
kind: spec
updated: "2026-12-08"
---
# The systems around the engine

*spec · `docs/cybertron2/spec/architecture/satellites.md` · area [[architecture - satellites|architecture/satellites]]*

> The systems that make worlds, predict from them, play in them and read their runs sit outside the engine and depend on it, never the reverse. Only what Zach has decided is written here; the rest of the design is in `docs/review/41_architecture/target.md` §13.


## Summary

The systems that make worlds, predict from them, play in them and read their runs sit outside the engine and depend on it, never
the reverse. Only what Zach has decided is written here; the rest of the design is in `docs/review/41_architecture/target.md` §13.

## Decided

- [[DA-11 World generation is a pipeline of stages|DA-11]] (replaces [[DA-1 World generation is a pipeline of stages, each adding to one world…|DA-1]]): World generation is a pipeline of stages (land, ecology, settlement, society, livelihoods, the founders' lines, a maker's pins), each adding to one built world: one artifact, which may be a folder of files and may carry the reports of how each stage went beside the world itself. A stage writes only into that artifact.
- [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]]: Analyses (the capacity model, the gate check) hold no physics of their own: they read the world file and the registries and call the engine's own functions; where the engine's behaviour is inline in a procedure, it is made a function both call.
- [[DA-11 World generation is a pipeline of stages|DA-11]]: World generation is a pipeline of stages (land, ecology, settlement, society, livelihoods, the founders' lines, a maker's pins), each adding to one built world: one artifact, which may be a folder of files and may carry the reports of how each stage went alongside the world itself. A stage writes only into that artifact.

## Mechanics

- **World generation** runs as a pipeline of stages, each adding to one built world, which may be a folder of files with the stages' reports beside it ([[DA-11 World generation is a pipeline of stages|DA-11]]).
- **Analyses** (the capacity model, the gate check) hold no physics of their own ([[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]]).

*Current as of 8 Dec 2026: [[DA-11 World generation is a pipeline of stages|DA-11]], [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]].*
