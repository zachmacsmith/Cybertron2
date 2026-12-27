---
id: QA-9
kind: ask
title: Whether a CI job on every push runs a small set of stored bot-played replays (Eelmouth, an old world, a generated one), the prompt snapshots, the four counters and the load check, while sessions still run only the touched modules' tests (D2-355) (target.md §16 item 1)
owner: arch
state: closed
by: zach
created: "2026-12-06"
seq: 131
parent: ["WA-6"]
answer: the rest look fine too. (27 Dec, on the list of questions to close; spelling corrected)
default: propose it in OA-1's build
default_on: "2026-12-10"
note: "7 Dec: CI decided (DA-3); open: the trigger. Proposed in contracts.md §8: pushes to main that touch code, two tiers, red main fixed first by its maker, on demand for branches, pull-request gating only if red main recurs"
recommend: "yes"
table: asks
---
**(Closed 27 Dec: closed as dead after the triage, with Zach's yes in conversation. .github/workflows/ci.yml on push: load check, bot runs and prompts against the merge base, all but slow tests (WB-1). DA-3 left only 'when CI runs them' to this ask.)** **Whether a CI job on every push runs a small set of stored bot-played replays (Eelmouth, an old world, a generated one), the prompt snapshots, the four counters and the load check, while sessions still run only the touched modules' tests (D2-355) (target.md §16 item 1)**
