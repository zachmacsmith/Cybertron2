---
id: WV-6
kind: thread
title: "The generator redesign: what a world is and how it is stored, the generation pipeline as stages with variants and a thin orchestrator, and how the engine reads the world; folds the fill-and-repair design (WV-4), the generation redesign's frame (Q-45) and the land kept with each world (W-25's question) (Zach, 8 Dec: 'this should be the generator redesign thread')"
owner: c2viz
state: active
created: "2026-12-08"
seq: 129
relates: ["L-75", "L-101", "OV-6", "Q-45", "W-25", "WV-4"]
next: "research (five notes in docs/review/37_growth/02zzzq_pipeline/: the generator's stages, the engine's use of the world, failures from storage, intent and future threads, other generators), then the design proposal"
notes: "survey done 8 Dec (02zzzq_pipeline/survey.md). Research running 8 Dec: seven notes in research/ (Fable and Opus on failures and on intent; Fable alone on stages, engine use, other generators). 04 Fable in: checked: keep_land copies cells, engine never reads them (run.py:863-883); its claimed conflict D2-208 vs D2-222 is overstated (cells fixed source, run changes on parcels and areas): say so in the synthesis"
relates_why: ["Q-45: generation_redesign.md's four decisions frame any consolidation", "WV-4: the fill-and-repair design for the land and use stages", "L-101: compiling the generator into spec/world/generation.md", "W-25: how a world's land is stored and read is part of what a world is", "OV-6: fish seeded at a world's making: the ecology a world must carry", "L-75: the generator's lakes"]
started: 8 Dec
table: in_progress
touched: 8 Dec
where: cybertron2/landgen/, cybertron2/engine/generate.py, founders.py, livelihoods.py, cybertron2/peoplegen/, cybertron2/specs/make_*.py
---
**Consolidating and tidying the full forward generation pipeline, from a world's statement to a world ready to run (land, settlements, people, households and livelihoods, packs, the gate), now the backward people build is merged (Zach, 8 Dec: 'start a new thread of consolidating and tidying up the full forward generation pipeline')**
