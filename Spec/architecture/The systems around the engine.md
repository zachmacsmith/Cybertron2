---
id: docs/cybertron2/spec/architecture/satellites.md
kind: spec
updated: "2026-12-06"
---
# The systems around the engine

*spec · `docs/cybertron2/spec/architecture/satellites.md` · area [[architecture - satellites|architecture/satellites]]*

> The systems that make worlds, predict from them, play in them and read their runs sit outside the engine and depend on it, never the reverse. Only what Zach has decided is written here; the rest of the design is in `docs/review/41_architecture/target.md` §13.


## Summary

The systems that make worlds, predict from them, play in them and read their runs sit outside the engine and depend on it, never
the reverse. Only what Zach has decided is written here; the rest of the design is in `docs/review/41_architecture/target.md` §13.

## Decided

- [[DA-1 World generation is a pipeline of stages, each adding to one world…|DA-1]]: World generation is a pipeline of stages, each adding to one world file (land, ecology, settlement, society, livelihoods, the founders' lines, a maker's pins); a stage writes only the world file.
- [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]]: Analyses (the capacity model, the gate check) hold no physics of their own: they read the world file and the registries and call the engine's own functions; where the engine's behaviour is inline in a procedure, it is made a function both call.

## Mechanics

- **World generation** runs as a pipeline of stages, each adding to one world file ([[DA-1 World generation is a pipeline of stages, each adding to one world…|DA-1]]).
- **Analyses** (the capacity model, the gate check) hold no physics of their own ([[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]]).

*Current as of 6 Dec 2026: [[DA-1 World generation is a pipeline of stages, each adding to one world…|DA-1]], [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]].*
