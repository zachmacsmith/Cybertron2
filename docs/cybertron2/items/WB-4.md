---
id: WB-4
kind: thread
title: "Direct-proof checks from neon's invariant proposal (builder's share): hash-seed determinism and two worlds interleaved, crash and resume at every step, prompt length in the behaviour report, an adversarial privacy-scan test, a nightly fault-injection self-check"
owner: builder
state: queued
created: "2026-12-09"
seq: 152
parent: ["WR-1"]
next: pull request 138 waits for CI and Zach's merge; then watch the first nightly with determinism and selfcheck
notes: "built 9 Dec: adversarial privacy test, run invariants (every-step resume, checkpoint, shared records, two worlds in turn), determinism and selfcheck nightly, prompt length in behaviour. Found and fixed: GitHub ghs_/ghu_/ghr_ tokens and Windows paths missed by the privacy gate; the generator's hash-order tie in landgen/write.py; the wild layer's shared trow and log-held hits. Not built (Zach's to decide): layer DAG, write-ownership and stage proxies, conservation, society-independence, per-sign RNG."
started: 9 Dec
table: in_progress
touched: 9 Dec
---
**Direct-proof checks from neon's invariant proposal (builder's share): hash-seed determinism and two worlds interleaved, crash and resume at every step, prompt length in the behaviour report, an adversarial privacy-scan test, a nightly fault-injection self-check**
