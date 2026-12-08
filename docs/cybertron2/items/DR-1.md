---
id: DR-1
kind: decision
owner: critic
state: live
by: zach
created: "2026-12-08"
seq: 497
parent: ["W-112"]
area: process/how_we_work
date: 8 Dec
source: "conversation (8 Dec: \"It doesn't matter that much if the worlds are 'byte-identical' to the old code. Some of the old code is probably shit. If the worlds are generated well they are generated well... tying to a flawed past could probably be constantly tying us in knots.\")"
---
**Substitute, don't layer; no default byte-identity with legacy code: (1) Past runs reproduce at their recorded commit, not on HEAD (reaffirming run_record.md). Do not keep old code paths, shims, or legacy fallbacks alive just so old worlds replay unless Zach explicitly names an active comparison arm, with a stated removal condition. (2) When a new mechanism replaces an old one, remove the old path by default instead of bolting the new path beside it. (3) Byte-identity is only a temporary guard for pure structural refactors (moving code without changing behaviour), never a requirement for redesigns or world generation — redesigns and generators verify forward self-determinism plus semantic/domain invariants and bless new golden outputs rather than reproducing legacy quirks.**
