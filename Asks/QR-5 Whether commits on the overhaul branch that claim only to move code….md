---
id: QR-5
kind: ask
state: open
updated: "2026-12-09"
---

# Whether commits on the overhaul branch that claim only to move code… (QR-5)

*open · arch*

## The question
Review note §4.3, §5. The world's random draws are keyed by purpose (w.rng(*parts)), so pure moves keep the fingerprints; the suite alone is a weak reference because 69 of 90 test files read raw state and are rewritten with the code.

**Recommended:** yes: identical output for structural commits only; a step that turns out to change output is relabelled a behaviour change with its reason and goes on, not stopped to ask; redesigns also compare several seeds with the old code within a tolerance

**Default:** the branch's bar stays as recorded on [[WA-11 Building wave 1 of the overhaul's build plan|WA-11]] (suite, determinism, read output)

**Default applies on:** 2026-12-12


## Linked
- parent: [[WA-11 Building wave 1 of the overhaul's build plan|Building wave 1 of the overhaul's build plan (WA-11)]]


## Mentioned by
- [[WR-2 A review of the engine's overhaul against its design and build plan|A review of the engine's overhaul against its design and build plan (WR-2)]]
