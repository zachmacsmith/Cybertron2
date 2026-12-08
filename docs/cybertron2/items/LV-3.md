---
id: LV-3
kind: deferred
title: "Make generation fast: profile where a world's build time goes (50 to 65 s a world in the 8 Dec sweep), then parallelise seeds or cut the slow stages (Zach, 8 Dec: 'Ideally later we should also do an optimisation dig so we can either parallelize or just make each generation much faster')"
owner: c2viz
state: open
created: "2026-12-08"
seq: 166
parent: ["WV-11"]
bears_on: ["WV-11", "WV-8"]
table: deferred
waits_on_text: "Zach's go on the range tool's step 0 (QV-22): a profile of three builds (02zzzq_pipeline/ranges/profile.md) found 79 to 86% of a build is the engine World constructed 8 to 10 times, each re-running the wild layer's history; after that, roads' shortest paths and the climate's reseeded Random"
---
**Make generation fast: profile where a world's build time goes (50 to 65 s a world in the 8 Dec sweep), then parallelise seeds or cut the slow stages (Zach, 8 Dec: 'Ideally later we should also do an optimisation dig so we can either parallelize or just make each generation much faster')**
