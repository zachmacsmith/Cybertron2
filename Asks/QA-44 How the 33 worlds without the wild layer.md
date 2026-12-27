---
id: QA-44
kind: ask
state: open
updated: "2026-12-08"
---

# How the 33 worlds without the wild layer (QA-44)

*open · arch*

## The question
[[OA-9 Two further cuts for Zach's yes|OA-9]] (Zach's go to trim) named the wild food fallback. It is not a trim: removing it changes what 33 world files can do, among them heavily tested ones (combe, fishing/water). Road gathering (roads.py, landmark stops and gathering on the way) also makes 'wild food' in every world, wild or not; under the wild layer it would need a rule for which plants grow along a road, which is design, not a trim. Recommended: give the non-wild worlds the wild pack where they are kept, delete those no test or run needs, and design road gathering from the wild layer's plants as a separate piece.

**Recommended:** give the kept worlds the wild pack; road gathering designed separately

**Default:** the fallback stays until Zach answers; trimming goes on elsewhere

**Default applies on:** 2026-12-12


## Linked
- parent: [[WA-8 Building phase 0 of the overhaul's build plan|Building phase 0 of the overhaul's build plan (WA-8)]]


## Mentioned by
- [[WA-8 Building phase 0 of the overhaul's build plan|Building phase 0 of the overhaul's build plan (WA-8)]]
- *and 1 index or audit notes*
