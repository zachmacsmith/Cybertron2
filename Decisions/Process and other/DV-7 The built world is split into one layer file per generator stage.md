---
id: DV-7
kind: decision
state: live
updated: "2026-12-08"
---

# The built world is split into one layer file per generator stage (DV-7)

*live · 8 Dec*

## The rule
**The built world is split into one layer file per generator stage (land, places, society, people, livelihoods) in its directory, each stage reading only the layers before it, with a runner that starts from any stage given the earlier layers; built after the one capacity model (A4) and before the engine reads the built world (A5). Per-stage caching stays deferred ([[LV-1 Generator caching|LV-1]]).**

## Where it came from
conversation (8 Dec: "I agree")


## Linked
- parent: [[WV-8 The lean generator rebuild, built|The lean generator rebuild, built (WV-8)]]
- decides: [[OV-14 Split the built world into one layer file per stage|Split the built world into one layer file per stage (OV-14)]]


## Mentioned by
- [[OV-14 Split the built world into one layer file per stage|Split the built world into one layer file per stage (OV-14)]]
- [[07 The build plan (short)|07: The build plan (short)]]
