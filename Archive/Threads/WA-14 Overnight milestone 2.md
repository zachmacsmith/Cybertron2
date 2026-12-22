---
id: WA-14
kind: thread
state: done
updated: "2026-12-09"
---

# Overnight milestone 2 (WA-14)

*done, by agent (provisional) · arch · touched 9 Dec (13 days ago)*

> **Next:** hoist imports

## What it is
Overnight milestone 2: cheap structural cleanups (imports that can move to the top without a cycle hoisted, repeats deleted; clashing module aliases fixed: PK is packs and packages)

## Done so far, and what is left
done 9 Dec: Done: aliases, one module each (24 renamed in code, 5 in tests and specs: packages is PKG, packs PK; commits f9e4755d5, e157b488c, ecad36944, check e75a7380a); imports hoisted to the top where the top-level graph stays acyclic (cd690541d, check 48f8a7829): imports inside functions 1135 -> 424, 19 repeats deleted; wild's imports into the engine 146 -> 137 statements (27 modules); largest cycle 44 unchanged (the edges existed). Behaviour check identical on all six worlds, act tours unchanged; suite 988 passed.

**Next:** milestone 3, the herds owner.


## Linked
- parent: [[WA-12 Overnight run of 9 to 10 Dec on the restructure|Overnight run of 9 to 10 Dec on the restructure (WA-12)]]
- waits on: [[WA-13 Overnight milestone 1|Overnight milestone 1 (WA-13)]]


## Mentioned by
- [[WA-15 Overnight milestone 3|Overnight milestone 3 (WA-15)]]
