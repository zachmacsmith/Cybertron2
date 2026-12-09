---
id: D2-208
kind: decision
state: live
updated: "2026-11-20"
---

# The world keeps the land it runs on (D2-208)

*live · 10 Nov · spec: [[world - generation|world/generation]]*

## The rule
(proposals/land_kept.md): the generated land at its full grain (the 150 m cells and every field the generator made of them) is part of the world, not thrown away after the summaries are drawn; it goes with the world file, into every run's directory and its published record, is loaded by the engine at build, and the run's changes to the land are kept on top of it; a run is reproducible from what it kept, not by regenerating. Zach: "let's actually store and build upon the world we are running in. Even just for reproducibility purposes WTF would we throw it away?"

## Where it came from
world/generation.md


## Mentioned by
- [[Q-50 One grid or several|One grid or several (Q-50)]]
- [[Q-56 How the weather should follow each place's climate from the generated…|How the weather should follow each place's climate from the generated… (Q-56)]]
- [[W-25 Keeping each world's full 150 m land with it|Keeping each world's full 150 m land with it (W-25)]]
- [[WV-6 The generator redesign|The generator redesign (WV-6)]]
- [[L-105 Forays as their own track|Forays as their own track (L-105)]]
- [[The map drawn on the land a world was made from, and caught up to…|The map drawn on the land a world was made from, and caught up to…]]
- [[Climate from the land|Climate from the land]]
- [[Environment systems the land at three speeds, on the places the…|Environment systems: the land at three speeds, on the places the…]]
- [[The engine as a small core and feature packages design specification|The engine as a small core and feature packages: design specification]]
- [[Forays going out from the village and coming back|Forays: going out from the village and coming back]]
- [[The hunt over time, and what briefs 1 to 3 left build brief 4|The hunt over time, and what briefs 1 to 3 left: build brief 4]]
- [[The world keeps the land it runs on|The world keeps the land it runs on]]
- [[River and water the runs, the weir, the mill, salt and what lives by…|River and water: the runs, the weir, the mill, salt and what lives by…]]
- [[Proposal a world as a built artefact what a world is, how it is…|Proposal: a world as a built artefact: what a world is, how it is…]]
- [[Generating a landscape|Generating a landscape]]
- [[02zze a wild region with dependence four villages, one rich…|02zze: a wild region with dependence: four villages, one rich…]]
- [[02zzl the environment as the engine runs it, and as the generator…|02zzl: the environment as the engine runs it, and as the generator…]]
- [[02zzo the weather across conditions, and what the engine leaves…|02zzo: the weather across conditions, and what the engine leaves…]]
- [[Audit of 37.2's replies, 9 to 19 Nov 2026 commitments and switches|Audit of 37.2's replies, 9 to 19 Nov 2026: commitments and switches]]
- [[02zzq the records and the workflow as they are, and how Zach works…|02zzq: the records and the workflow as they are, and how Zach works…]]
- [[06 The ecology stage at day 0, and the engine's side load as a…|06: The ecology stage at day 0, and the engine's side: load as a…]]
- [[The generator's stages as data what each computes, in what form, and…|The generator's stages as data: what each computes, in what form, and…]]
- [[02 how the engine reads, holds, changes and saves a world (Fable)|02: how the engine reads, holds, changes and saves a world (Fable)]]
- [[03 failures that trace, or may trace, to how a world is stored…|03: failures that trace, or may trace, to how a world is stored…]]
- [[03 (Opus) failures that trace, or may trace, to how a world is…|03 (Opus): failures that trace, or may trace, to how a world is…]]
- [[The world format against Zach's decisions (9 Dec 2026)|The world format against Zach's decisions (9 Dec 2026)]]
- *and 4 index or audit notes*
