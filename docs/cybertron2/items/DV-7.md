---
id: DV-7
kind: decision
owner: c2viz
state: live
by: zach
created: "2026-12-08"
seq: 499
parent: ["WV-8"]
decides: ["OV-14"]
date: 8 Dec
source: "conversation (8 Dec: \"I agree\")"
---
**The built world is split into one layer file per generator stage (land, places, society, people, livelihoods) in its directory, each stage reading only the layers before it, with a runner that starts from any stage given the earlier layers; built after the one capacity model (A4) and before the engine reads the built world (A5). Per-stage caching stays deferred (LV-1).**
