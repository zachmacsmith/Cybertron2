---
id: QR-5
kind: ask
title: Whether commits on the overhaul branch that claim only to move code must leave the behaviour check identical (the world's state fingerprinted after every step, every prompt, the reply schemas, the act tour), while commits labelled behaviour changes state what should change and show the differing fields; the branch's bar today is the suite, determinism and read output (WA-11, 9 Dec)
owner: arch
state: closed
by: zach
created: "2026-12-09"
seq: 187
parent: ["WA-11"]
answer: Commits that only move code leave the behaviour check identical. Commits that change behaviour say so first, then show the fields that differ. If a move changes output, find the cause before anything else ... Never relabel without a stated cause.
default: the branch's bar stays as recorded on WA-11 (suite, determinism, read output)
default_on: "2026-12-12"
recommend: "yes: identical output for structural commits only; a step that turns out to change output is relabelled a behaviour change with its reason and goes on, not stopped to ask; redesigns also compare several seeds with the old code within a tolerance"
table: asks
---
**(Closed 9 Dec: DA-19.)** **Whether commits on the overhaul branch that claim only to move code must leave the behaviour check identical (the world's state fingerprinted after every step, every prompt, the reply schemas, the act tour), while commits labelled behaviour changes state what should change and show the differing fields; the branch's bar today is the suite, determinism and read output (WA-11, 9 Dec)**: Review note §4.3, §5. The world's random draws are keyed by purpose (w.rng(*parts)), so pure moves keep the fingerprints; the suite alone is a weak reference because 69 of 90 test files read raw state and are rewritten with the code.
