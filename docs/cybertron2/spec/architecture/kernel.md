# The kernel

## Summary

The kernel holds the world's state by place, the one chokepoint every change passes, and the views that agent-facing code reads.
Its decided rules are in spec/core/architecture.md (owner 37.4); this file points to them and lists what is open. These rules are
grouped here by the proposed parts, which are not decided (QA-1).

## Decided

- D4-34 (written in spec/core/architecture.md): the engine is rebuilt on the designed general core.
- D4-35 (written in spec/core/architecture.md): everything happens in a place.
- D2-74 (written in spec/environment/scheduler.md and visibility.md): some signs carry between places, as the sign's kind and the
  way's terrain allow; it amends D4-35. D2-72: a large fire spreads between places where the way carries it.
- DA-14 (written in world_rules.md): the body and a person's needs are the overhaul's, built by arch.
- DA-22: the kernel's records are the ones it holds for everyone; a feature's records are owned inside that feature.
- DA-23: every feature lives in one folder under the engine.
- DA-24: The restructure's goal is locality: an agent changing one feature reads that feature's folder and a few small interfaces, nothing else; being able to switch a feature off matters less. The work follows the locality queue (herding carved; farming and herding uncoupled through physical quantities at the parcel; farming carved with its fields moved to s['farming'] keyed by parcel; building carved; the wild behind a public interface and its layer split; the engine's imports of its tools removed), then the remaining physical features carved one at a time (smallest import count first), then interfaces on the parts that are not features (society, minds, the day, the body and needs). Every feature carved keeps rules A to E: one public interface module (enforced by a syntax-tree ratchet), carved whole (its acts, sign rows, night steps, prompt lines, seed steps, forwarders and tests in its folder), typed fields declared once and checked at load, no new slot for a feature every world has (the core may call its interface by name; only the wild and the woods need be removable), and done when outside code imports only its interface, reads none of its records, reaches it only through the interface or a slot, and one small real change touches only its folder. These features are not packages: no manifest, no unplug test. No new general structure beyond the pair's physical quantities. This queue replaces DA-20's order where they differ; DA-19 and DA-21 still hold. **(replaced by DA-24: rewrite this line)**

## Mechanics

- **State is held by place;** containers are records; every change passes one chokepoint of primitives with hooks and causes;
  agent-facing code sees only Here and Mind (D4-34).
- **Every entity and every event is at a node or on a road.** Nothing at one node can be seen at another, except as people,
  messages or goods carry it (D4-35), or a sign whose kind carries along the way between them, as its terrain
  allows (D2-74). Built: not yet; today no sign crosses places.
- **The kernel owns only the records every world holds for everyone:** goods and containers, parcels, the person's core record,
  and the body as its own part. Their owners are in `engine/owners/` (DA-22).
- **A feature's records are owned inside that feature,** as its state fragment and its named operations, beside its behaviour.
  The state module is a leaf that imports only the store (DA-22).
- **A record is private to its feature where it can be.** A record that many features need is either an earlier design to untangle
  or a shared mechanism to promote (DA-22).
- **Every feature lives in one folder, `engine/features/<name>/`.** The core stays in `engine/` (DA-23).
- **Whether a feature can be switched off** is said by its manifest and checked by the unplug test, not by where it sits (DA-23).
- **A feature's imports are counted out of its folder,** into the core and into other features (DA-23).

## Open

- Whether the engine is split into six parts, each importing only the parts before it (QA-1).
- Whether each feature declares the state keys it writes and reads (QA-7).
- Whether the engine gets one diagnostics stream (QA-37).
- Goods with identity (WA-1): whether it is built as proposed (QA-40); an act naming no piece (QA-41); a gear item as an identity
  kind (QA-42); every per-unit state as explicit pieces (QA-43).

*Current as of 9 Dec 2026: D4-34, D4-35, D2-72, D2-74, DA-14, DA-22, DA-23.*
