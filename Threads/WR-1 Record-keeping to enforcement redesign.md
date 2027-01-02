---
id: WR-1
kind: thread
state: active
updated: "2026-12-27"
---

# Record-keeping to enforcement redesign (WR-1)

*active · critic · touched 27 Dec (6 days ago)*

> **Next:** Its four questions are answered. What was planned and is not in place, in order of worth: docs/review/42_enforcement/gaps_27dec.md; first pull request 138 (the privacy gate)

## What it is
Opened by critic at Zach's ask (8 Dec 2026) as the umbrella thread for the shift from post-hoc recordkeeping to in-the-moment mechanical enforcement. Folds the records system ([[W-65 The records system|W-65]]) on main, and coordinates folding Checks and CI ([[WA-6 Checks and CI for the overhaul|WA-6]] on arch's branch) and the anti-overfitting practices ([[WV-5 An audit for over-fitting|WV-5]] / proposals/failures_as_evidence.md on c2viz's branch) once those branches land. Design only in this session; no build code written here.

## Done so far, and what is left
design drafted 8 Dec 2026 (proposal + full builder specification in docs/review/42_enforcement/design.md) from a forensic audit of hooks, GitHub Actions, hygiene trends, and active branches; [[W-65 The records system|W-65]] folded under [[WR-1 Record-keeping to enforcement redesign|WR-1]]; [[WA-6 Checks and CI for the overhaul|WA-6]] and [[WV-5 An audit for over-fitting|WV-5]] named for folding on merge

## Where
- `docs/cybertron2/proposals/enforcement_redesign.md`
- `docs/review/42_enforcement/design.md`


## Linked
- under it: [[LR-2 The records tooling's session registry|The records tooling's session registry (LR-2)]] (closed)
- under it: [[LR-3 A thread has no log of reports|A thread has no log of reports (LR-3)]] (open)
- under it: [[LR-24 A change to the rules checked by a fresh agent that does not see the…|A change to the rules checked by a fresh agent that does not see the… (LR-24)]] (open)
- under it: [[OR-16 The instructions every new agent reads brought up to date with the…|The instructions every new agent reads brought up to date with the… (OR-16)]] (closed)
- under it: [[OR-17 When a decision is recorded, the tool lists the spec lines about the…|When a decision is recorded, the tool lists the spec lines about the… (OR-17)]] (open)
- under it: [[QR-1 Whether to adopt the unified three-layer enforcement architecture|Whether to adopt the unified three-layer enforcement architecture (QR-1)]] (closed)
- under it: [[QR-2 Whether to enforce anti-overfitting mechanically in commit-check and…|Whether to enforce anti-overfitting mechanically in commit-check and… (QR-2)]] (closed)
- under it: [[QR-3 Whether to finish the bot-rendered views rule|Whether to finish the bot-rendered views rule (QR-3)]] (closed)
- under it: [[QR-4 Whether to convert hygiene.py into a diff-only CI ratchet|Whether to convert hygiene.py into a diff-only CI ratchet (QR-4)]] (closed)
- under it: [[W-65 The records system|The records system (W-65)]] (active)
- under it: [[W4-5 How the engine's checks, their worlds, documents and results are…|How the engine's checks, their worlds, documents and results are… (W4-5)]] (active)
- under it: [[WB-1 Report-only CI for code|Report-only CI for code (WB-1)]] (active)
- under it: [[WB-2 The replay safety net|The replay safety net (WB-2)]] (active)
- under it: [[WB-3 records land|records land (WB-3)]] (done)
- under it: [[WB-4 Direct-proof checks from neon's invariant proposal|Direct-proof checks from neon's invariant proposal (WB-4)]] (done)
- under it: [[WR-3 Threads as running histories|Threads as running histories (WR-3)]] (active)
- under it: [[WR-4 Agents that register themselves, standing roles, and how agents read…|Agents that register themselves, standing roles, and how agents read… (WR-4)]] (active)
- under it: [[WR-6 Every optional setting answered by every world, and counted|Every optional setting answered by every world, and counted (WR-6)]] (active)
- under it: [[WR-7 Code that no world ever runs, listed every night|Code that no world ever runs, listed every night (WR-7)]] (waiting)
- under it: [[WR-8 Record commits can only go to main, and no check run is cancelled by…|Record commits can only go to main, and no check run is cancelled by… (WR-8)]] (done)


## Mentioned by
- [[QA-51 Who builds the missing safety net for acts, before any act code moves|Who builds the missing safety net for acts, before any act code moves (QA-51)]]
- [[QR-1 Whether to adopt the unified three-layer enforcement architecture|Whether to adopt the unified three-layer enforcement architecture (QR-1)]]
- [[QR-2 Whether to enforce anti-overfitting mechanically in commit-check and…|Whether to enforce anti-overfitting mechanically in commit-check and… (QR-2)]]
- [[QR-3 Whether to finish the bot-rendered views rule|Whether to finish the bot-rendered views rule (QR-3)]]
- [[QR-4 Whether to convert hygiene.py into a diff-only CI ratchet|Whether to convert hygiene.py into a diff-only CI ratchet (QR-4)]]
- [[W-65 The records system|The records system (W-65)]]
- [[W4-5 How the engine's checks, their worlds, documents and results are…|How the engine's checks, their worlds, documents and results are… (W4-5)]]
- [[WA-6 Checks and CI for the overhaul|Checks and CI for the overhaul (WA-6)]]
- [[WB-1 Report-only CI for code|Report-only CI for code (WB-1)]]
- [[WB-2 The replay safety net|The replay safety net (WB-2)]]
- [[WB-3 records land|records land (WB-3)]]
- [[WB-4 Direct-proof checks from neon's invariant proposal|Direct-proof checks from neon's invariant proposal (WB-4)]]
- [[WR-2 A review of the engine's overhaul against its design and build plan|A review of the engine's overhaul against its design and build plan (WR-2)]]
- [[WR-3 Threads as running histories|Threads as running histories (WR-3)]]
- [[WR-4 Agents that register themselves, standing roles, and how agents read…|Agents that register themselves, standing roles, and how agents read… (WR-4)]]
- [[WR-6 Every optional setting answered by every world, and counted|Every optional setting answered by every world, and counted (WR-6)]]
- [[WR-7 Code that no world ever runs, listed every night|Code that no world ever runs, listed every night (WR-7)]]
- [[WR-8 Record commits can only go to main, and no check run is cancelled by…|Record commits can only go to main, and no check run is cancelled by… (WR-8)]]
- [[LR-2 The records tooling's session registry|The records tooling's session registry (LR-2)]]
- [[LR-3 A thread has no log of reports|A thread has no log of reports (LR-3)]]
- [[LR-24 A change to the rules checked by a fresh agent that does not see the…|A change to the rules checked by a fresh agent that does not see the… (LR-24)]]
- [[OR-16 The instructions every new agent reads brought up to date with the…|The instructions every new agent reads brought up to date with the… (OR-16)]]
- [[OR-17 When a decision is recorded, the tool lists the spec lines about the…|When a decision is recorded, the tool lists the spec lines about the… (OR-17)]]
- [[CR-1 Package cut and gate placement conflict between generator redesign|Package cut and gate placement conflict between generator redesign (CR-1)]]
- [[Agents that register themselves, standing roles, and how agents use…|Agents that register themselves, standing roles, and how agents use…]]
- [[The run harness, and the experiment as its own layer|The run harness, and the experiment as its own layer]]
- [[The kernel state, the chokepoint, goods, draws and the journal…|The kernel: state, the chokepoint, goods, draws and the journal…]]
- [[The minds the experiment's instrument (signs, memory, the prompt…|The minds: the experiment's instrument (signs, memory, the prompt…]]
- [[Record-keeping to enforcement redesign from post-hoc auditability to…|Record-keeping to enforcement redesign: from post-hoc auditability to…]]
- [[Test infrastructure how the checks, their worlds, documents and…|Test infrastructure: how the checks, their worlds, documents and…]]
- [[Threads as running histories, kept up by themselves|Threads as running histories, kept up by themselves]]
- [[08 Independent design critique of the generator redesign package…|08: Independent design critique of the generator redesign package…]]
- *and 2 index or audit notes*
