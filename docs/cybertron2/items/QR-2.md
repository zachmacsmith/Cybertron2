---
id: QR-2
kind: ask
title: "Whether to enforce anti-overfitting mechanically in commit-check and CI: blocking build/fix commits that modify protected gate, checker, promise, warn_only, or test-tolerance paths unless separated into a standalone check-typed commit with a Cause trailer (DV-4), plus a fixed held-out multi-world CI set and a fresh-context verifier on the real run path for non-trivial builds (proposals/enforcement_redesign.md)"
owner: critic
state: closed
by: default
created: "2026-12-08"
seq: 125
parent: ["WR-1"]
default: wait for Zach's approval
recommend: "yes: enforce protected-check separation in both commit-check and CI, run the 4-world held-out set in CI, and require a fresh-context verifier on non-trivial builds"
table: asks
---
**(Closed 8 Dec: default taken 8 Dec (Zach: "go ahead with your recommendations"): the builder's recommendations in docs/review/42_enforcement/builder_review.md §2 replace this ask's terms.)** **Whether to enforce anti-overfitting mechanically in commit-check and CI: blocking build/fix commits that modify protected gate, checker, promise, warn_only, or test-tolerance paths unless separated into a standalone check-typed commit with a Cause trailer (DV-4), plus a fixed held-out multi-world CI set and a fresh-context verifier on the real run path for non-trivial builds (proposals/enforcement_redesign.md)**
