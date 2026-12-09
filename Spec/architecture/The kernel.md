---
id: docs/cybertron2/spec/architecture/kernel.md
kind: spec
updated: "2026-12-09"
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
- [[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]] (written in world_rules.md): the body and a person's needs are the overhaul's, built by arch.
- [[DA-22 engineowners keeps only the owners of records the kernel holds for…|DA-22]]: the kernel's records are the ones it holds for everyone; a feature's records are owned inside that feature.
- [[DA-23 Every feature lives in one folder under the engine…|DA-23]]: every feature lives in one folder under the engine.
- [[DA-24 The restructure's goal is locality|DA-24]]: a feature is carved whole into its folder with one public interface module; code outside imports only that module, reads none of the feature's records, and reaches it only through the interface (the core may call it by name) or a slot. Its rows' and records' fields are declared once, typed, and checked at load. Only the wild and the woods must be removable; other features have no manifest and no unplug test. The parts every feature passes through (society, minds, the day, the body and needs) get one public interface each and hold no feature's code.

## Mechanics

- **State is held by place;** containers are records; every change passes one chokepoint of primitives with hooks and causes;
  agent-facing code sees only Here and Mind ([[D4-34 Rebuild the M1 engine on the designed general core|D4-34]]).
- **Every entity and every event is at a node or on a road.** Nothing at one node can be seen at another, except as people,
  messages or goods carry it ([[D4-35 Everything happens in a place|D4-35]]), or a sign whose kind carries along the way between them, as its terrain
  allows ([[D2-74 Some signs carry between nodes|D2-74]]). Built: not yet; today no sign crosses places.
- **The kernel owns only the records every world holds for everyone:** goods and containers, parcels, the person's core record,
  and the body as its own part. Their owners are in `engine/owners/` ([[DA-22 engineowners keeps only the owners of records the kernel holds for…|DA-22]]).
- **A feature's records are owned inside that feature,** as its state fragment and its named operations, beside its behaviour.
  The state module is a leaf that imports only the store ([[DA-22 engineowners keeps only the owners of records the kernel holds for…|DA-22]]).
- **A record is private to its feature where it can be.** A record that many features need is either an earlier design to untangle
  or a shared mechanism to promote ([[DA-22 engineowners keeps only the owners of records the kernel holds for…|DA-22]]).
- **Every feature lives in one folder, `engine/features/<name>/`.** The core stays in `engine/` ([[DA-23 Every feature lives in one folder under the engine…|DA-23]]).
- **Whether a feature can be switched off** is said by its manifest and checked by the unplug test, not by where it sits ([[DA-23 Every feature lives in one folder under the engine…|DA-23]]).
- **A feature's imports are counted out of its folder,** into the core and into other features ([[DA-23 Every feature lives in one folder under the engine…|DA-23]]).

## Open

- Whether the engine is split into six parts, each importing only the parts before it ([[QA-1 Whether the engine is split into six parts, each importing only the…|QA-1]]).
- Whether each feature declares the state keys it writes and reads ([[QA-7 Whether each feature declares the state keys it writes and reads…|QA-7]]).
- Whether the engine gets one diagnostics stream ([[QA-37 Whether the engine gets one diagnostics stream|QA-37]]).
- Goods with identity ([[WA-1 Goods with identity|WA-1]]): whether it is built as proposed ([[QA-40 Whether goods with identity is built as proposed|QA-40]]); an act naming no piece ([[QA-41 When an act names no piece of an identity good|QA-41]]); a gear item as an identity
  kind ([[QA-42 Whether a gear item may also be an identity kind|QA-42]]); every per-unit state as explicit pieces ([[QA-43 Whether every per-unit state becomes explicit pieces|QA-43]]).

*Current as of 9 Dec 2026: [[D4-34 Rebuild the M1 engine on the designed general core|D4-34]], [[D4-35 Everything happens in a place|D4-35]], [[D2-72 Fires spread with the node's conditions, and between nodes|D2-72]], [[D2-74 Some signs carry between nodes|D2-74]], [[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]], [[DA-22 engineowners keeps only the owners of records the kernel holds for…|DA-22]], [[DA-23 Every feature lives in one folder under the engine…|DA-23]], [[DA-24 The restructure's goal is locality|DA-24]].*
