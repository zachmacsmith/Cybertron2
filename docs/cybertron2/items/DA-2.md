---
id: DA-2
kind: decision
owner: arch
state: live
by: zach
created: "2026-12-06"
seq: 497
parent: ["W-112"]
area: architecture/satellites
date: 6 Dec
source: "conversation (6 Dec: \"Zach, 6 Dec: \"I agree that the generation should be a pipeline of stages. And that analyses don't hold their own physics.\"\")"
---
**Analyses (the capacity model, the gate check) hold no physics of their own: they read the world file and the registries and call the engine's own functions; where the engine's behaviour is inline in a procedure, it is made a function both call.**
