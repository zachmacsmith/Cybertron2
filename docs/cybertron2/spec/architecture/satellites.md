# The systems around the engine

## Summary

The systems that make worlds, predict from them, play in them and read their runs sit outside the engine and depend on it, never
the reverse. Only what Zach has decided is written here; the rest of the design is in `proposals/architecture_satellites.md`.

## Decided

- DA-11 (replaces DA-1): World generation is a pipeline of stages (land, ecology, settlement, society, livelihoods, the founders' lines, a maker's pins), each adding to one built world: one artifact, which may be a folder of files and may carry the reports of how each stage went beside the world itself. A stage writes only into that artifact.
- DA-2: Analyses (the capacity model, the gate check) hold no physics of their own: they read the world file and the registries and call the engine's own functions; where the engine's behaviour is inline in a procedure, it is made a function both call.
- DV-5, DV-6, DV-7 (c2viz's; DV-5 and DV-7 written in spec/world/generation.md, DV-6 in spec/process/how_we_work.md): the generator is rebuilt lean and owned by
  the c2viz session; the built world is one layer file per stage.

## Mechanics

- **World generation** runs as a pipeline of stages, each adding to one built world, which may be a folder of files with the stages' reports beside it (DA-11).
- **Analyses** (the capacity model, the gate check) hold no physics of their own (DA-2).
- **The generator's code is owned by the c2viz session,** not by the engine's owners (DV-6). The built world is a directory with one
  layer file per stage, each stage reading only the layers before it (DV-7). The same statement gives the same world (DV-5).

*Current as of 8 Dec 2026: DA-11, DA-2, DV-5, DV-6, DV-7.*
