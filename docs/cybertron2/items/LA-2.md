---
id: LA-2
kind: deferred
title: "Gear's wear is lost at death: p_die copies a dead person's goods to the remains, or adds them to the killer's hands, without the gear's pieces or the older tools' wear map, so a worn gill net (20 of 25 uses left) reads as new (25) on both paths, and the stale piece stays in the dead person's emptied hands (checked on Eelmouth, 8 Dec; world.py p_die, gear.pieces padding)"
owner: 37.2 (gear unit), 37.4 (world.py p_die)
state: open
created: "2026-12-08"
seq: 163
parent: ["WA-1"]
bears_on: ["W-99", "WA-1"]
table: deferred
waits_on_text: the gear unit's owner; or step 2 of proposals/goods_with_identity.md, which moves death onto the primitives; a behaviour change, so behind the stored replays
---
**Gear's wear is lost at death: p_die copies a dead person's goods to the remains, or adds them to the killer's hands, without the gear's pieces or the older tools' wear map, so a worn gill net (20 of 25 uses left) reads as new (25) on both paths, and the stale piece stays in the dead person's emptied hands (checked on Eelmouth, 8 Dec; world.py p_die, gear.pieces padding)**
