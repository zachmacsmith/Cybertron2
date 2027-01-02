---
id: QA-47
kind: ask
state: open
updated: "2026-12-08"
---

# Whether the world's spreading systems (QA-47)

*open · arch*

## The question
Zach's question (8 Dec): like a body's systems on one anatomy, interacting layers on top of the world. Much of it is already in the target: features own their state and declare what they read and write ([[QA-7 Whether each feature declares the state keys it writes and reads…|QA-7]], target.md §19 write ownership), and the wild layer already has disease spreading along the land's links (wild/diseases.py) and runs on the river network. New: the spreading shapes named as shared mechanisms. Recommended: yes as the frame for the world-rules part, but each shape is built only when a second system needs it (the lifecycle, [[QA-36 Whether a mechanism has a lifecycle|QA-36]]), not up front.

**Zach (8 Dec, later):** "the reason I suggested signs as different layers is just because they have different rules for travelling. That doesn't necessarily mean heavy weight layers, but what is a layer if not the definition of the topology, its links to other layers (at what abstraction levels it links? parcels? nodes? etc.) and traversal steps? E.g sight would be blocked by mountains, smell would follow wind direction etc."

Read so: a layer is light
1. its topology (parcels and their neighbours within a place; places and the ways between them; the river's downstream links; contact between bodies)
2. the level it works at and links to others at (parcel, place, way)
3. its traversal step (what one step costs or lets through, read from the land and the weather it does not own: sight stopped by a ridge or fog, smell carried downwind, water downstream with a delay). [[D2-74 Some signs carry between nodes|D2-74]] already has this shape for signs between places (the sign's kind, the way's terrain). Two kinds share the shape: spreading signs (information only, no state changed) and spreading state (fire, disease). Still open: whether both kinds are one mechanism or two, and whether a delayed step waits on the timeline ([[QA-20 Whether time within a day goes into the target and its build order as…|QA-20]]).

**Recommended:** yes as the frame; each spreading shape shared at its second user

**Default:** nothing built until Zach answers

**Default applies on:** 2026-12-12


## Linked
- parent: [[WA-7 The overhaul's build plan|The overhaul's build plan (WA-7)]]


## Mentioned by
- [[WA-7 The overhaul's build plan|The overhaul's build plan (WA-7)]]
- [[OA-12 Consolidate the architecture into one current text and one build plan|Consolidate the architecture into one current text and one build plan (OA-12)]]
- [[Proposal mind and body, two systems with a narrow door between them|Proposal: mind and body, two systems with a narrow door between them]]
- *and 2 index or audit notes*
