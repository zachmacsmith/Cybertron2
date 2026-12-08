---
id: DA-12
kind: decision
state: live
updated: "2026-12-08"
---

# The overhaul's code reaches main one step at a time (DA-12)

*live · 8 Dec · spec: [[process - how_we_work|process/how_we_work]]*

## The rule
**The overhaul's code reaches main one step at a time: each step's pull request merges on its own once its CI checks pass, merged by the arch session in the stack's order, without waiting for Zach's look; a step that changes behaviour says so in its pull request and in the reply to Zach.**

## Where it came from
conversation (8 Dec: "8 Dec: "You can merge" (answering [[QA-34 Whether phase PRs still wait for Zach's look|QA-34]]: keep reviewing every phase PR, or merge on green CI and send only the behaviour-changing ones)")

## What it replaced
[[DA-9 The overhaul's code reaches main one step at a time|DA-9]]


## Linked
- parent: [[WA-8 Building phase 0 of the overhaul's build plan|Building phase 0 of the overhaul's build plan (WA-8)]]
- replaces: [[DA-9 The overhaul's code reaches main one step at a time|The overhaul's code reaches main one step at a time (DA-9)]]
- decides: [[QA-34 Whether phase PRs still wait for Zach's look|Whether phase PRs still wait for Zach's look (QA-34)]]


## Mentioned by
- [[DA-9 The overhaul's code reaches main one step at a time|The overhaul's code reaches main one step at a time (DA-9)]]
- [[QA-34 Whether phase PRs still wait for Zach's look|Whether phase PRs still wait for Zach's look (QA-34)]]
- [[QA-35 Whether the architecture overhaul Zach opened on 24 Nov|Whether the architecture overhaul Zach opened on 24 Nov (QA-35)]]
- [[WA-8 Building phase 0 of the overhaul's build plan|Building phase 0 of the overhaul's build plan (WA-8)]]
- [[WA-9 Behaviour fixes for leftovers 13 to 18|Behaviour fixes for leftovers 13 to 18 (WA-9)]]
- [[WV-8 The lean generator rebuild, built|The lean generator rebuild, built (WV-8)]]
- [[OA-11 Start wave 1 of the overhaul's order|Start wave 1 of the overhaul's order (OA-11)]]
- [[How the engine is built|How the engine is built]]
- [[How we work the process and its mechanisms|How we work: the process and its mechanisms]]
- *and 2 index or audit notes*
