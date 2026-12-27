---
id: LB-3
kind: deferred
title: "The behaviour CI job takes 10 to 15 minutes since 9 Dec (3 on 8 Dec), on every branch; the engine is not slower locally (Eelmouth 4 days: 17.9 s at 813e7b16, 16.3 s now). Find the cause (runner, parallel runs oversubscribed, the base worktree) before it is made blocking"
owner: builder
state: open
created: "2026-12-09"
seq: 167
parent: ["WB-2"]
notes: "Cause found 9 Dec: arch's additions to the behaviour check (044e6ebd, 0784928d, WA-8) run the act tour and the checkpoint property inside every play, on both trees: Eelmouth run 15 s, tour 43 s, property 6 s; runs_models run 38 s, tour 116 s, property 11 s. The tour is about 70% of the job. The base side's property is computed and never read. Locally the whole check: 145 s at 813e7b16, 553 s now. Also: ci.yml runs on every pull request, records-only ones included."
table: deferred
waits: a few more runs to see whether it is GitHub's runners
---
**The behaviour CI job takes 10 to 15 minutes since 9 Dec (3 on 8 Dec), on every branch; the engine is not slower locally (Eelmouth 4 days: 17.9 s at 813e7b16, 16.3 s now). Find the cause (runner, parallel runs oversubscribed, the base worktree) before it is made blocking**
