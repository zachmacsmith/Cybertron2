---
id: WA-19
kind: thread
state: done
updated: "2026-12-27"
---

# Overnight milestone 7 (WA-19)

*done, by agent (provisional) · arch · touched 9 Dec (23 days ago)*

> **Next:** Vet the woods: classify every outside forests call; landgen and capacity imports; a run with it uninstalled; then move the fire's fuel to the core and the woods to cybertron2/woods/

## What it is
Zach's point 5: after the slots are merged, move a second package and report how many new slots it needed and how many edits outside its own folder. Candidate by default: the woods (engine/forests.py: forest stocks seeded, the three growth steps, dead wood shed, the woods' night), with the fire's fuel (heat_of, fuel_words, fuel_order, burn) moved to the core first, since fire uses it and is core. Vetted against: every outside call classified (existing hook, new slot, stays core); landgen and capacity's imports; a world run with it uninstalled.

## Done so far, and what is left
done 9 Dec: Done: the woods moved to cybertron2/woods/ (code: seeding, growth, renewal rules, night); 0 new slot kinds, 2 additions to existing slots (place.stocks, the renewal record's nightly flag), 4 core files and 2 beyond the core edited outside its folder, 4 test files; the fire's fuel moved to the core first (engine/fuel.py, 6 files). Its tables, rows and world-file state stay core, so it cannot be uninstalled yet ([[LA-14 The woods cannot be uninstalled yet|LA-14]]). Behaviour identical. Report: docs/review/41_architecture/overnight_9dec.md, milestone 7.


## Linked
- parent: [[WA-12 Overnight run of 9 to 10 Dec on the restructure|Overnight run of 9 to 10 Dec on the restructure (WA-12)]]
- waits on: [[WA-18 Overnight milestone 6|Overnight milestone 6 (WA-18)]]
- relates: [[L-133 The engine as feature packages postponed, kept in mind|The engine as feature packages: postponed, kept in mind (L-133)]]
- under it: [[QA-68 Which feature is the second package, and how much of it moves|Which feature is the second package, and how much of it moves (QA-68)]] (closed)


## Mentioned by
- [[QA-68 Which feature is the second package, and how much of it moves|Which feature is the second package, and how much of it moves (QA-68)]]
- [[WA-20 Overnight milestone 8|Overnight milestone 8 (WA-20)]]
