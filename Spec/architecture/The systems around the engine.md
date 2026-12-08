---
id: docs/cybertron2/spec/architecture/satellites.md
kind: spec
updated: "2026-12-08"
---
# The systems around the engine

*spec · `docs/cybertron2/spec/architecture/satellites.md` · area [[architecture - satellites|architecture/satellites]]*

> The systems that make worlds, predict from them, play in them and read their runs sit outside the engine and depend on it, never the reverse. Only what Zach has decided is written here; the rest of the design is in `proposals/architecture_satellites.md`.


## Summary

The systems that make worlds, predict from them, play in them and read their runs sit outside the engine and depend on it, never
the reverse. Only what Zach has decided is written here; the rest of the design is in `proposals/architecture_satellites.md`.

## Decided

- [[DA-11 World generation is a pipeline of stages|DA-11]] (replaces [[DA-1 World generation is a pipeline of stages, each adding to one world…|DA-1]]): World generation is a pipeline of stages (land, ecology, settlement, society, livelihoods, the founders' lines, a maker's pins), each adding to one built world: one artifact, which may be a folder of files and may carry the reports of how each stage went beside the world itself. A stage writes only into that artifact.
- [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]]: Analyses (the capacity model, the gate check) hold no physics of their own: they read the world file and the registries and call the engine's own functions; where the engine's behaviour is inline in a procedure, it is made a function both call.
- The generator's own rules are c2viz's: [[DV-5 The generator is rebuilt now, lean|DV-5]], [[DV-7 The built world is split into one layer file per generator stage|DV-7]] and [[DV-10 A4b (one layer file per stage, a runner that starts from any stage)…|DV-10]] in spec/world/generation.md, [[DV-6 All generator code|DV-6]] in spec/process/how_we_work.md.

## Mechanics

- **World generation** runs as a pipeline of stages, each adding to one built world, which may be a folder of files with the stages' reports beside it ([[DA-11 World generation is a pipeline of stages|DA-11]]).
- **Analyses** (the capacity model, the gate check) hold no physics of their own ([[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]]).

*Current as of 8 Dec 2026: [[DA-11 World generation is a pipeline of stages|DA-11]], [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]]; [[DV-5 The generator is rebuilt now, lean|DV-5]], [[DV-6 All generator code|DV-6]], [[DV-7 The built world is split into one layer file per generator stage|DV-7]], [[DV-10 A4b (one layer file per stage, a runner that starts from any stage)…|DV-10]] by reference.*
