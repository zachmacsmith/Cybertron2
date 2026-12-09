---
id: QA-59
kind: ask
state: open
updated: "2026-12-09"
---

# Whether the item and craft tables' row order becomes explicit before… (QA-59)

*open · arch*

## The question
Measured 8 Dec: ITEMS (96 rows) and TECHNIQUES (161) mix core, farming, water and wild rows in about 20 and 30 runs. Grouping them by feature on a scratch branch and running the behaviour check: five of the six worlds play differently from d0.evening (prompts changed 132 to 443 per world, the act tour's results changed in 2347 to 2642 acts), and every world's reply schemas changed (the item lists in them reorder); eelmouth alone plays the same. It also showed one write outside apply in w4 (a store's beans at d5.night), a leak today's order does not reach. Recommend (a): order then holds a meaning someone chose, and features can add rows anywhere; (c) keeps a central list that defeats the split.

**Recommended:** a

**Default:** default taken (9 Dec, on the overhaul branch): a rank on each row, equal to its present place, and one registry freezing each table in rank order; if that keeps every table's order, nothing changes in play


## Linked
- parent: [[WA-11 Building wave 1 of the overhaul's build plan|Building wave 1 of the overhaul's build plan (WA-11)]]


## Mentioned by
- [[WA-11 Building wave 1 of the overhaul's build plan|Building wave 1 of the overhaul's build plan (WA-11)]]
