---
id: QA-98
kind: ask
state: closed
updated: "2027-01-02"
---

# The six demonstration behaviour changes (QA-98)

*closed, by zach · arch*

## The question
**The six demonstration behaviour changes: accept or revert each**: Zach asked ([[DA-25 (Unconfirmed, 2 Jan|DA-25]]) for the six behaviour changes made as rule E.4 demonstrations to be listed in one place, with their commits and asks, so he can accept or revert each; no more are made until he has. The list: docs/review/41_architecture/demonstrations.md.
1. beasts housed in stalls in winter graze nothing where they stand (herding, 94fcd8a3b; this ask stands for it, none was made at the time)
2. grazing eats down a dead standing crop (farming, d2b6a5d30, [[QA-88 Beasts grazing a field eat down a dead crop standing|QA-88]])
3. dead wood rots slower in winter (woods, fb3b3017b, [[QA-89 Dead wood rots slower in winter|QA-89]])
4. a painted line on wattle fades with a lost level (building, 78ca04172, [[QA-90 A painted line on wattle fades when the building loses a level|QA-90]])
5. a water body's fish rate weighted by its parcels (waters, a91af4c38, [[QA-95 A water body's fish grow at its parcels' rates weighted by their size|QA-95]])
6. tracks on a marsh stretch sunk in mud (roads, 511519302, [[QA-96 Roads' carve the defaults the lane took|QA-96]]). Each is one build commit touching one file in its folder, with one test commit; none changes the four check worlds. Default until answered: all six stay in.

**Zach's answer:** But otherwise, yes, let's do this


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]


## Mentioned by
- [[DF-6 The overhaul branch is prepared for merging into main with its six…|The overhaul branch is prepared for merging into main with its six… (DF-6)]]
