---
id: docs/cybertron2/spec/architecture/kernel.md
kind: spec
updated: "2026-12-08"
---
# The kernel

*spec · `docs/cybertron2/spec/architecture/kernel.md` · area [[architecture - kernel|architecture/kernel]]*

> The kernel holds the world's state by place, the one chokepoint every change passes, and the views that agent-facing code reads. Its decided rules are in spec/core/architecture.md (owner 37.4); this file points to them and lists what is open. These rules are grouped here by the proposed parts, which


## Summary

The kernel holds the world's state by place, the one chokepoint every change passes, and the views that agent-facing code reads.
Its decided rules are in spec/core/architecture.md (owner 37.4); this file points to them and lists what is open. These rules are
grouped here by the proposed parts, which are not decided ([[QA-1 Whether the engine is split into six parts, each importing only the…|QA-1]]).

## Decided

- [[D4-34 Rebuild the M1 engine on the designed general core|D4-34]] (written in spec/core/architecture.md): the engine is rebuilt on the designed general core.
- [[D4-35 Everything happens in a place|D4-35]] (written in spec/core/architecture.md): everything happens in a place.
- [[D2-74 Some signs carry between nodes|D2-74]] (written in spec/environment/scheduler.md and visibility.md): some signs carry between places, as the sign's kind and the
  way's terrain allow; it amends [[D4-35 Everything happens in a place|D4-35]]. [[D2-72 Fires spread with the node's conditions, and between nodes|D2-72]]: a large fire spreads between places where the way carries it.
- [[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]]: The body and a person's needs are part of the architecture overhaul, built by arch (mechanism and contents): the body separated from the person as the mind is, its conditions written only by its own processes and read through felt lines to oneself, signs to others and full state to analyses; needs as a registry the body's conditions and the capacity tool read; 37.2's body threads (health, fatigue and illness [[W-87 Health, fatigue and illness|W-87]]; disease [[L-9 Disease (mortality, the sick, immunity, nursing, a healer)|L-9]]; rest days [[L-157 Rest days, with health, fatigue and illness|L-157]]; strength [[L-168 Strength as an aptitude|L-168]]) move to arch under [[WA-10 A person's needs as a registry|WA-10]]

## Mechanics

- **State is held by place;** containers are records; every change passes one chokepoint of primitives with hooks and causes;
  agent-facing code sees only Here and Mind ([[D4-34 Rebuild the M1 engine on the designed general core|D4-34]]).
- **Every entity and every event is at a node or on a road.** Nothing at one node can be seen at another, except as people,
  messages or goods carry it ([[D4-35 Everything happens in a place|D4-35]]), or a sign whose kind carries along the way between them, as its terrain
  allows ([[D2-74 Some signs carry between nodes|D2-74]]). Built: not yet; today no sign crosses places.

## Open

- Whether the engine is split into six parts, each importing only the parts before it ([[QA-1 Whether the engine is split into six parts, each importing only the…|QA-1]]).
- Whether each feature declares the state keys it writes and reads ([[QA-7 Whether each feature declares the state keys it writes and reads…|QA-7]]).
- Whether the engine gets one diagnostics stream ([[QA-37 Whether the engine gets one diagnostics stream|QA-37]]).
- Goods with identity ([[WA-1 Goods with identity|WA-1]]): whether it is built as proposed ([[QA-40 Whether goods with identity is built as proposed|QA-40]]); an act naming no piece ([[QA-41 When an act names no piece of an identity good|QA-41]]); a gear item as an identity
  kind ([[QA-42 Whether a gear item may also be an identity kind|QA-42]]); every per-unit state as explicit pieces ([[QA-43 Whether every per-unit state becomes explicit pieces|QA-43]]).

*Current as of 8 Dec 2026: [[D4-34 Rebuild the M1 engine on the designed general core|D4-34]], [[D4-35 Everything happens in a place|D4-35]], [[D2-72 Fires spread with the node's conditions, and between nodes|D2-72]], [[D2-74 Some signs carry between nodes|D2-74]], [[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]].*
