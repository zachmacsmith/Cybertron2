---
id: QA-8
kind: ask
state: open
updated: "2026-12-08"
---

# Whether the players and readers keep two contracts (QA-8)

*open · arch*

## The question
Rewritten 8 Dec ([[OA-8 Write the architecture itself as spec records in specarchitecture|OA-8]]) to the current design, which supersedes target.md. Builders and analyses are decided ([[DA-11 World generation is a pipeline of stages|DA-11]], [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]]). target.md §15 item 8 replaced 'readers read the journal only'; the named-branch guard is a report now (§15 item 7), and the guard's reach is [[WR-1 Record-keeping to enforcement redesign|WR-1]]'s. First asked as: "Whether the systems around the engine (generator, capacity model, gate, bots, viewer) follow four contracts: builders write a world file, analyses call the engine's own functions, players share one view and parse, readers read the journal only; the start checks move to a runner and the named-branch guard covers all of cybertron2 (target.md §13)".

**Recommended:** yes

**Default:** kept as a proposal; nothing built

**Default applies on:** 2026-12-11


## Linked
- parent: [[W-112 Priority thread b|Priority thread b (W-112)]]


## Mentioned by
- [[W-112 Priority thread b|Priority thread b (W-112)]]
- [[The day one ordered list of phases, the act loop, and the player port|The day: one ordered list of phases, the act loop, and the player port]]
- [[The run harness, and the experiment as its own layer|The run harness, and the experiment as its own layer]]
- [[Levels of abstraction behaviour and recipes at levels behind one…|Levels of abstraction: behaviour and recipes at levels behind one…]]
- [[The minds the experiment's instrument (signs, memory, the prompt…|The minds: the experiment's instrument (signs, memory, the prompt…]]
- [[The satellites builders, analyses, players and readers outside the…|The satellites: builders, analyses, players and readers outside the…]]
- [[The run harness|The run harness]]
- [[Minds what a person sees and how they reply|Minds: what a person sees and how they reply]]
- *and 1 index or audit notes*
