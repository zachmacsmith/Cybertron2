---
id: LV-1
kind: deferred
state: open
updated: "2026-12-08"
---

# Generator caching (LV-1)

*open · c2viz*

## Later
From review text Zach pasted on 8 Dec (another model's suggestion, not a decision of his): keep idempotency and atomic writes (done), add --resume (built), and hold per-stage caching until the stage layers stop moving. Measured 8 Dec: a world with people takes 45 to 85 s, most of it the run gate's World builds and the fill, not the land, so the land cache is not built now.

**Waits on:** the stage layer files stable on disk (after [[OV-13 Rebuild the society half of the generator from the ground up|OV-13]]'s society rebuild, A4's capacity model and A5's built-world read); the land cache only if sweeps are slow, and then fresh builds must read back the same serialized float32 arrays so cached and fresh runs match exactly


## Linked
- parent: [[WV-8 The lean generator rebuild, built|The lean generator rebuild, built (WV-8)]]


## Mentioned by
- [[DV-7 The built world is split into one layer file per generator stage|The built world is split into one layer file per generator stage (DV-7)]]
- [[OV-14 Split the built world into one layer file per stage|Split the built world into one layer file per stage (OV-14)]]
- [[07 The build plan (short)|07: The build plan (short)]]
