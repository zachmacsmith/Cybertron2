---
id: LV-1
kind: deferred
title: "Generator caching: per-stage layer caching (hash a stage's inputs and code, load its layer file if present), and a land-and-lakes cache keyed by (land statement hash, seed, land code sha) if 20+ seed sweeps get slow"
owner: c2viz
state: open
created: "2026-12-08"
seq: 162
parent: ["WV-8"]
table: deferred
waits_on_text: the stage layer files stable on disk (after OV-13's society rebuild, A4's capacity model and A5's built-world read); the land cache only if sweeps are slow, and then fresh builds must read back the same serialized float32 arrays so cached and fresh runs match exactly
---
**Generator caching: per-stage layer caching (hash a stage's inputs and code, load its layer file if present), and a land-and-lakes cache keyed by (land statement hash, seed, land code sha) if 20+ seed sweeps get slow**: Zach, 8 Dec: keep idempotency and atomic writes (done) and --resume (built), and hold general per-stage caching until the stage schemas stop moving. Measured 8 Dec: a world with people takes 45 to 85 s, most of it the run gate's World builds and the fill, not the land, so the land cache is not built now.
