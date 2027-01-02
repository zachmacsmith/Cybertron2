---
id: DR-1
kind: decision
state: live
updated: "2026-12-08"
---

# Substitute, don't layer (DR-1)

*live · 8 Dec · spec: [[process - how_we_work|process/how_we_work]]*

## The rule
**Substitute, don't layer; no default byte-identity with legacy code
1. Past runs reproduce at their recorded commit, not on HEAD (reaffirming run_record.md). Do not keep old code paths, shims, or legacy fallbacks alive just so old worlds replay unless Zach explicitly names an active comparison arm, with a stated removal condition.
2. When a new mechanism replaces an old one, remove the old path by default instead of bolting the new path beside it.
3. Byte-identity is only a temporary guard for pure structural refactors (moving code without changing behaviour), never a requirement for redesigns or world generation — redesigns and generators verify forward self-determinism plus semantic/domain invariants and bless new golden outputs rather than reproducing legacy quirks.**

## Where it came from
conversation (8 Dec: "It doesn't matter that much if the worlds are 'byte-identical' to the old code. Some of the old code is probably shit. If the worlds are generated well they are generated well... tying to a flawed past could probably be constantly tying us in knots.")


## Linked
- parent: [[W-112 Priority thread b|Priority thread b (W-112)]]


## Mentioned by
- [[DA-10 The peoples world w4 and the multi-model runs world move to the core…|The peoples world w4 and the multi-model runs world move to the core… (DA-10)]]
- [[QA-3 The replay policy|The replay policy (QA-3)]]
- [[QA-6 Whether worlds off the standard settings|Whether worlds off the standard settings (QA-6)]]
- [[QA-31 The old prompt and the old learning path|The old prompt and the old learning path (QA-31)]]
- [[WA-7 The overhaul's build plan|The overhaul's build plan (WA-7)]]
- [[LR-22 The older separate wear tracking replaced when goods become pieces|The older separate wear tracking replaced when goods become pieces (LR-22)]]
- [[OV-16 Cut the people stage to one build|Cut the people stage to one build (OV-16)]]
- [[OV-28 Before the world format's design is changed again|Before the world format's design is changed again (OV-28)]]
- [[Proposal an act returns a result, and the engine stops reading its…|Proposal: an act returns a result, and the engine stops reading its…]]
- [[The run harness, and the experiment as its own layer|The run harness, and the experiment as its own layer]]
- [[The world rules features, shared mechanisms, write ownership, and…|The world rules: features, shared mechanisms, write ownership, and…]]
- [[Claims as culture, and use limited by doors, keys and people|Claims as culture, and use limited by doors, keys and people]]
- [[Engine lines a frozen version for benchmark runs beside the one…|Engine lines: a frozen version for benchmark runs beside the one…]]
- [[Herds redesigned what killed them, what is a bug, and the scope of…|Herds redesigned: what killed them, what is a bug, and the scope of…]]
- [[Proposal the range tool what worlds a statement makes, read over…|Proposal: the range tool: what worlds a statement makes, read over…]]
- [[Every optional setting is answered by every world, never silently…|Every optional setting is answered by every world, never silently…]]
- [[Test infrastructure how the checks, their worlds, documents and…|Test infrastructure: how the checks, their worlds, documents and…]]
- [[Proposal the world format and its schema|Proposal: the world format and its schema]]
- [[The world's skeleton typed things, three levels of data, features…|The world's skeleton: typed things, three levels of data, features…]]
- [[The run harness|The run harness]]
- [[How the engine is built|How the engine is built]]
- [[07 The build plan (short)|07: The build plan (short)]]
- [[The two people builds, side by side (OV-20, for Q-45 and OV-16)|The two people builds, side by side (OV-20, for Q-45 and OV-16)]]
- [[The world format against Zach's decisions (9 Dec 2026)|The world format against Zach's decisions (9 Dec 2026)]]
- [[world_schema.md as it stood before the rewrite of 9 Dec (drafts 1 to…|world_schema.md as it stood before the rewrite of 9 Dec (drafts 1 to…]]
- [[Independent review of proposalsworld_schema.md (the world format's…|Independent review of `proposals/world_schema.md` (the world format's…]]
- *and 3 index or audit notes*
