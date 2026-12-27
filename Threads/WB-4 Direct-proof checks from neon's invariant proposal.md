---
id: WB-4
kind: thread
state: queued
updated: "2026-12-27"
---

# Direct-proof checks from neon's invariant proposal (WB-4)

*queued · builder · touched 27 Dec (today)*

> **Next:** Zach, 27 Dec: pull request 138 to be landed. Bring it up to date with main (it conflicts), checks green, then his merge

## What it is
Direct-proof checks from neon's invariant proposal (builder's share): hash-seed determinism and two worlds interleaved, crash and resume at every step, prompt length in the behaviour report, an adversarial privacy-scan test, a nightly fault-injection self-check

## Done so far, and what is left
built 9 Dec: adversarial privacy test, run invariants (every-step resume, checkpoint, shared records, two worlds in turn), determinism and selfcheck nightly, prompt length in behaviour. Found and fixed: GitHub ghs_/ghu_/ghr_ tokens and Windows paths missed by the privacy gate; the generator's hash-order tie in landgen/write.py; the wild layer's shared trow and log-held hits. Not built (Zach's to decide): layer DAG, write-ownership and stage proxies, conservation, society-independence, per-sign RNG.


## Linked
- parent: [[WR-1 Record-keeping to enforcement redesign|Record-keeping to enforcement redesign (WR-1)]]


## Mentioned by
- [[WR-5 Building the records and agents tooling|Building the records and agents tooling (WR-5)]]
- [[OB-4 Build the builder's share of neon's invariant-testing proposal|Build the builder's share of neon's invariant-testing proposal (OB-4)]]
- [[Agents that register themselves, standing roles, and how agents use…|Agents that register themselves, standing roles, and how agents use…]]
- [[Test infrastructure how the checks, their worlds, documents and…|Test infrastructure: how the checks, their worlds, documents and…]]
