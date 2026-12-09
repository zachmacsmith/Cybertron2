---
id: WA-18
kind: thread
state: done
updated: "2026-12-09"
---

# Overnight milestone 6 (WA-18)

*done, by agent (provisional) · arch · touched 9 Dec (today)*

> **Next:** Done: the renewal rules as one record (574b00145), the contract and read-site ratchet (519529752). In checks: the weir as one monument record (5 slots to 1). Scripted: the work hook (6 to 1), then day, signs, building and place hooks with tools ../ovs/hookify.py; then close [[WA-18 Overnight milestone 6|WA-18]] with counts and open milestone 7

## What it is
Zach's order, point 6: merge the package slots (wild/package.py, 44 slot kinds) into general hooks before a second package; the events that change several owners at once ([[LA-6 Death and birth|LA-6]], [[LA-7 A weir's crew, gap and sections|LA-7]], [[LA-10 Plots changing hands|LA-10]], [[LA-11 A building raised in play|LA-11]]) answered through those hooks.

## Done so far, and what is left
done 9 Dec: Done: the wild's 44 slots are 5 hooks (25 declared points), 2 keyed records (8 parts) and 12 declared registries, all 45 extension points checked at load from source against their declared arguments; the core's read sites of the packages 46 -> 45; buildings writes from outside 4 -> 3 ([[LA-7 A weir's crew, gap and sections|LA-7]], the wild's building fields through building.made); imports inside functions 414 -> 400; cycle 39. Not built: declared combinators and a parties group ([[QA-67 The shape of the packages' general hooks (milestone 6)|QA-67]] amended); death and birth, plots, a raise re-deferred to a core events design ([[LA-13 Events several core owners answer|LA-13]]). Report: docs/review/41_architecture/overnight_9dec.md, milestone 6.


## Linked
- parent: [[WA-12 Overnight run of 9 to 10 Dec on the restructure|Overnight run of 9 to 10 Dec on the restructure (WA-12)]]
- waits on: [[WA-17 Overnight milestone 5|Overnight milestone 5 (WA-17)]]
- under it: [[LA-7 A weir's crew, gap and sections|A weir's crew, gap and sections (LA-7)]] (closed)
- under it: [[QA-67 The shape of the packages' general hooks (milestone 6)|The shape of the packages' general hooks (milestone 6) (QA-67)]] (closed)


## Mentioned by
- [[QA-67 The shape of the packages' general hooks (milestone 6)|The shape of the packages' general hooks (milestone 6) (QA-67)]]
- [[WA-12 Overnight run of 9 to 10 Dec on the restructure|Overnight run of 9 to 10 Dec on the restructure (WA-12)]]
- [[WA-19 Overnight milestone 7|Overnight milestone 7 (WA-19)]]
- [[LA-7 A weir's crew, gap and sections|A weir's crew, gap and sections (LA-7)]]
