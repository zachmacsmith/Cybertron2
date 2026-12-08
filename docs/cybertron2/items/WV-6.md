---
id: WV-6
kind: thread
title: "The generator redesign: what a world is and how it is stored, the generation pipeline as stages with variants and a thin orchestrator, and how the engine reads the world; folds the fill-and-repair design (WV-4), the generation redesign's frame (Q-45) and the land kept with each world (W-25's question) (Zach, 8 Dec: 'this should be the generator redesign thread')"
owner: c2viz
state: active
created: "2026-12-08"
seq: 129
relates: ["L-75", "L-101", "OV-6", "Q-45", "W-25", "WV-4"]
next: Zach reads proposals/world_as_built.md (now with §12, what must be designed before building) and decides QV-12; the determinism fix offered (see its offer); nothing is built before that
notes: "Research done 8 Dec: survey plus seven notes in docs/review/37_growth/02zzzq_pipeline/, synthesis in its README (with §5a, details the summaries drop). Design proposal written 8 Dec: proposals/world_as_built.md (discussion). Checked in code: keep_land copies the cells and the engine never reads them (run.py:863-883); write.py drops generate: (430) and hard-codes two checks true (617, 671); schema.version() has no callers. Fable 04's D2-208 vs D2-222 conflict is overstated: cells are the fixed source, run changes sit on places. A bug found in passing (road headings empty since 17 Nov: node xy never stored) offered to Zach as its own task. Not reconciled: which runs Zach meant by land not used; 31/36 vs 2/54 capacity refusals."
relates_why: ["Q-45: generation_redesign.md's four decisions frame any consolidation", "WV-4: the fill-and-repair design for the land and use stages", "L-101: compiling the generator into spec/world/generation.md", "W-25: how a world's land is stored and read is part of what a world is", "OV-6: fish seeded at a world's making: the ecology a world must carry", "L-75: the generator's lakes"]
started: 8 Dec
table: in_progress
touched: 8 Dec
where: cybertron2/landgen/, cybertron2/engine/generate.py, founders.py, livelihoods.py, cybertron2/peoplegen/, cybertron2/specs/make_*.py
---
**Consolidating and tidying the full forward generation pipeline, from a world's statement to a world ready to run (land, settlements, people, households and livelihoods, packs, the gate), now the backward people build is merged (Zach, 8 Dec: 'start a new thread of consolidating and tidying up the full forward generation pipeline')**
