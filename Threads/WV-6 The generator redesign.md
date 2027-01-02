---
id: WV-6
kind: thread
state: active
updated: "2026-12-08"
---

# The generator redesign (WV-6)

*active · c2viz · touched 8 Dec (25 days ago)*

> **Next:** Zach reads design/07_build_plan.md (the package's summary) and decides the go for M0, [[QV-12 The generator redesign's ten decisions|QV-12]] and [[QV-13 The design package's five decisions beyond QV-12|QV-13]]

## What it is
**Consolidating and tidying the full forward generation pipeline, from a world's statement to a world ready to run (land, settlements, people, households and livelihoods, packs, the gate), now the backward people build is merged (Zach, 8 Dec: 'start a new thread of consolidating and tidying up the full forward generation pipeline')**

## Done so far, and what is left
Research done 8 Dec: survey plus seven notes in docs/review/37_growth/02zzzq_pipeline/, synthesis in its README (with §5a, details the summaries drop). Design proposal written 8 Dec: proposals/world_as_built.md (discussion). Checked in code: keep_land copies the cells and the engine never reads them (run.py:863-883); write.py drops generate: (430) and hard-codes two checks true (617, 671); schema.version() has no callers. Fable 04's [[D2-208 The world keeps the land it runs on|D2-208]] vs [[D2-222 The environment's places|D2-222]] conflict is overstated: cells are the fixed source, run changes sit on places. A bug found in passing (road headings empty since 17 Nov: node xy never stored) offered to Zach as its own task. Not reconciled: which runs Zach meant by land not used; 31/36 vs 2/54 capacity refusals.

## Where
- `cybertron2/landgen/, cybertron2/engine/generate.py, founders.py, livelihoods.py, cybertron2/peoplegen/, cybertron2/specs/make_*.py`


## Linked
- relates: [[L-75 The generator's lakes and heat target|The generator's lakes and heat target (L-75)]]
- relates: [[L-101 Compile the generator into specworldgeneration.md|Compile the generator into spec/world/generation.md (L-101)]]
- relates: [[OV-6 Seed each water body's resident fish at a world's making in the wild…|Seed each water body's resident fish at a world's making in the wild… (OV-6)]]
- relates: [[Q-45 The generation redesign|The generation redesign (Q-45)]]
- relates: [[W-25 Keeping each world's full 150 m land with it|Keeping each world's full 150 m land with it (W-25)]]
- relates: [[WV-4 The land generator redesigned, scoped|The land generator redesigned, scoped (WV-4)]]
- under it: [[CR-1 Package cut and gate placement conflict between generator redesign|Package cut and gate placement conflict between generator redesign (CR-1)]] (open)
- under it: [[OV-10 Fix the generator's cross-process nondeterminism found 8 Dec|Fix the generator's cross-process nondeterminism found 8 Dec (OV-10)]] (open)
- under it: [[QV-12 The generator redesign's ten decisions|The generator redesign's ten decisions (QV-12)]] (open)
- under it: [[QV-13 The design package's five decisions beyond QV-12|The design package's five decisions beyond QV-12 (QV-13)]] (open)
- under it: [[WV-4 The land generator redesigned, scoped|The land generator redesigned, scoped (WV-4)]] (paused)
- under it: [[WV-7 The generator redesign's design package|The generator redesign's design package (WV-7)]] (done)
- under it: [[WV-8 The lean generator rebuild, built|The lean generator rebuild, built (WV-8)]] (active)


## Mentioned by
- [[QV-12 The generator redesign's ten decisions|The generator redesign's ten decisions (QV-12)]]
- [[QV-13 The design package's five decisions beyond QV-12|The design package's five decisions beyond QV-12 (QV-13)]]
- [[WV-4 The land generator redesigned, scoped|The land generator redesigned, scoped (WV-4)]]
- [[WV-7 The generator redesign's design package|The generator redesign's design package (WV-7)]]
- [[WV-8 The lean generator rebuild, built|The lean generator rebuild, built (WV-8)]]
- [[LD-14 The open country round a village can be grazed, mown and cleared, so…|The open country round a village can be grazed, mown and cleared, so… (LD-14)]]
- [[OV-10 Fix the generator's cross-process nondeterminism found 8 Dec|Fix the generator's cross-process nondeterminism found 8 Dec (OV-10)]]
- [[CA-2 The generator redesign's proposal|The generator redesign's proposal (CA-2)]]
- [[CR-1 Package cut and gate placement conflict between generator redesign|Package cut and gate placement conflict between generator redesign (CR-1)]]
- [[BD-15 A village's land is cut to what its starting families need, not what…|A village's land is cut to what its starting families need, not what… (BD-15)]]
- [[The open country round a village|The open country round a village]]
- [[Proposal a world as a built artefact what a world is, how it is…|Proposal: a world as a built artefact: what a world is, how it is…]]
- [[00 The frame for the design package (shared conventions)|00: The frame for the design package (shared conventions)]]
- [[01 The world format the built world on disk, field by field|01: The world format: the built world on disk, field by field]]
- [[02 The statement the one file an author writes to ask for a world|02: The statement: the one file an author writes to ask for a world]]
- [[03 The orchestrator the stage contract, keys, cache, repair…|03: The orchestrator: the stage contract, keys, cache, repair…]]
- [[04 Land, features, climate and settlement (the land and place layers)|04: Land, features, climate and settlement (the land and place layers)]]
- [[05 The society the stages holdings, people, and livelihoods with…|05: The society: the stages holdings, people, and livelihoods with…]]
- [[06 The ecology stage at day 0, and the engine's side load as a…|06: The ecology stage at day 0, and the engine's side: load as a…]]
- [[07 The build plan (short)|07: The build plan (short)]]
- [[07 The build plan (the integration of 01 to 06)|07: The build plan (the integration of 01 to 06)]]
- [[08 Independent design critique of the generator redesign package…|08: Independent design critique of the generator redesign package…]]
- [[The generator's stages as data what each computes, in what form, and…|The generator's stages as data: what each computes, in what form, and…]]
- [[03 failures that trace, or may trace, to how a world is stored…|03: failures that trace, or may trace, to how a world is stored…]]
- [[03 (Opus) failures that trace, or may trace, to how a world is…|03 (Opus): failures that trace, or may trace, to how a world is…]]
- [[05 how other generators make, store and extend worlds (Fable)|05: how other generators make, store and extend worlds (Fable)]]
- [[02zzzq the forward generation pipeline as it stands (8 Dec 2026)|02zzzq: the forward generation pipeline as it stands (8 Dec 2026)]]
- *and 3 index or audit notes*
