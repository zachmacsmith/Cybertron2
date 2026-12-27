---
id: QA-60
kind: ask
state: closed
updated: "2026-12-27"
---

# Which engine features and standalone tools to delete, since the… (QA-60)

*closed, by agent (provisional) · arch*

## The question
The coverage run found only 48 truly dead statements in the engine. The rest of its ~37,500 lines is working features that the bot runs do not exercise. Standalone pieces with no importer in the package: chronicle.py (149 lines, no tests), variants.py (68, one test), fuel_budget.py (307), infra/privacy.py (335; the old dataset scan). Lightly used features: human play (api.py 189 and play.html 303), the branch arms (branch.py 177), the read views (view.py 228, views.py 231; c2viz reads them), barter (exchange.py 301), converse.py (77), and roads (roads.py 864; landmark stops, gathering on the way, the road network). Each cut removes its tests and any world-file keys that use it. Recommended: delete chronicle, variants and fuel_budget now; keep privacy only if runs still go to the public dataset; Zach to say for each of human play, branch arms, barter and roads whether it stays.

**Recommended:** delete chronicle.py now; keep variants.py (the package design's one-village filter, feature_packages.md §4.3 seed slot, uses it); delete privacy.py only after checking exchange.scan covers what it scans; Zach to say whether human play and branch arms stay

**Default:** nothing is deleted without Zach's word; the restructure goes on

**Default applies on:** 2026-12-12


## Linked
- parent: [[WA-11 Building wave 1 of the overhaul's build plan|Building wave 1 of the overhaul's build plan (WA-11)]]


## Mentioned by
- [[DA-21 While the overhaul works on encapsulation, design work on goods with…|While the overhaul works on encapsulation, design work on goods with… (DA-21)]]
- [[QR-7 Whether design work on goods with identity|Whether design work on goods with identity (QR-7)]]
- [[LR-23 Which unused or little-used engine features to delete|Which unused or little-used engine features to delete (LR-23)]]
- [[How we work the process and its mechanisms|How we work: the process and its mechanisms]]
