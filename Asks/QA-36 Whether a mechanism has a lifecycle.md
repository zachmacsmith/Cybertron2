---
id: QA-36
kind: ask
state: open
updated: "2027-01-02"
---

# Whether a mechanism has a lifecycle (QA-36)

*open · arch*

## The question
**(Reopened 2 Jan: closed 27 Dec as already settled by [[DA-25 (Unconfirmed, 2 Jan|DA-25]] and [[DA-22 (Unconfirmed, 2 Jan|DA-22]], which agents wrote and Zach has not confirmed ([[QF-1 Which clauses of the six restructure rulings written by agents|QF-1]]). His words then, to the whole list: "If not mentioned, assume I agree. (27 Dec, on the numbered list of 19; spelling corrected)".)** **(Closed 27 Dec: settled by an earlier ruling (docs/review/43_threads/triage_27dec.md).)** **Whether a mechanism has a lifecycle: a new feature first uses a shared registry that fits; if none fits, it builds its own mechanism inside the feature, which nothing outside imports; when a second feature needs the same shape, the mechanism is promoted to a shared one both register into and the first copy goes; shared is not the kernel, which takes only what every world needs (proposals/architecture_world_rules.md)**: target.md §4 as revised by §15 item 6 (three plain registries first, the common form extracted after), §16 item 5 (the list of local mechanisms generated from manifests, not kept by hand) and §19 (many callers of one operation is not a reason to promote; two similar mechanisms are). Replaces the lifecycle half of [[QA-1 Whether the engine is split into six parts, each importing only the…|QA-1]]'s first wording.

**Recommended:** yes

**Default:** kept as a proposal; nothing is built or enforced on it until Zach answers


## Linked
- parent: [[W-112 Priority thread b|Priority thread b (W-112)]]
- relates: [[QF-1 Which clauses of the six restructure rulings written by agents|Which clauses of the six restructure rulings written by agents (QF-1)]]


## Mentioned by
- [[QA-47 Whether the world's spreading systems|Whether the world's spreading systems (QA-47)]]
- [[The world rules features, shared mechanisms, write ownership, and…|The world rules: features, shared mechanisms, write ownership, and…]]
- [[How the engine is built|How the engine is built]]
- [[The world rules|The world rules]]
- *and 2 index or audit notes*
