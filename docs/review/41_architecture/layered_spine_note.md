---
title: "Spine note: layered world systems, physical propagation channels, airtight Here confinement, and timeline scheduling"
owner: critic
threads: ["W-112", "WA-8"]
summary: "One-page architecture note from Zach's 8 Dec discussion: shared spatial substrate with independent physical and sensory layers, channel-based signal propagation for cross-distance signs, airtight Here+Mind confinement (including bots on the Player port), and a time-ordered timeline runner supporting asynchronous actors and scaling."
---
# Spine note: layered world systems, confinement, and timeline scheduling

Session `critic` (`R`), 8 Dec 2026, from Zach's discussion of the target architecture (`W-112`, `WA-8`), complementing `docs/cybertron2/spec/architecture/{kernel,world_rules,minds,day}.md`. Exploration / design input only; nothing here is decided until Zach says so.

---

## 1. Shared spatial substrate + independent layered systems

Model the world like an organism: **one shared spatial substrate** (`World.land` cells, parcels, places, roads, directed rivers + physical entities on it) with **independent, coupled layers** running on top of it:

- **Physical layers** — each owns its own state slice (matching day-0 layer files in `world_format/`) and scheduled tick/event hooks:
  - *Existing:* weather/climate (temperature, rain, snow, wind, fog), hydrology/water (moisture, spate, river flow), ecology/wildlife, farming.
  - *Future (drop in without touching core/verbs/runner):* fire/wildfire (reads fuel + moisture + wind, damages cover/buildings, emits smoke/heat), blight, contagious disease (reads co-presence / rats / water, updates health).
- **Sensory layers** — each sense is its own small subsystem (`sight`, `sound`, `smell`, `traces`), decoupled from physical emitters.
- **Social / cultural layer** — sits strictly above agents (households, custom, standing rules, documents/tallies); propagates only through speech, observation, and physical pieces (`DA-5`, `WA-1`).

**Do not force all layers into one abstract `Propagator` base class.** Systems move on genuinely different graphs and timescales:

| Topology | Systems | Timescale |
|---|---|---|
| Regional field (space/grid) | Weather, wind, temperature, daylight, sky | Hours → seasons |
| Directed flow (`down` rivers) | Spate/flood, ash/runoff/debris, fish runs, waterborne disease | Hours → days |
| Parcel adjacency | Wildfire, crop blight, wildlife dispersal, sound, smell | Minutes → weeks |
| Co-presence / contact | Contagious disease, speech, witnessing, custom | Minutes → years |
| Line-of-sight (`L.h` horizon) | Smoke plumes, tall towers/spires, firelight/beacons, distant groups | Instant |

What all layers share are **three lightweight spine contracts**:
1. Each layer owns its state namespace and registers its tick/phase/event hooks (writing state only via `apply()`).
2. Layers interact **only through published physical facts and events**, never by importing another layer's private internals (`weather` publishes local `rain`/`wind`/`temp`/`fog`; `fire` or `senses` reads those facts).
3. Build only existing layers on this seam in Phase 2 (`climate`, `wild`, `farming`, `senses`); speculative layers (`fire`, `disease`) wait until a scenario asks for them.

---

## 2. Cross-distance signs without breaking `"here"` confinement

`spec/architecture/kernel.md` (`D4-35`) currently treats places as isolated except for travelers/messages/goods. Long-distance physical clues (distant smoke, burning fires, beacons, tall towers, bells/horns, upstream ash or floodwater) fit cleanly without global reads via **one `emit → propagate → local receive` seam**:

1. **Emit:** an act or standing state emits `{origin_place, channel, strength, height/facts}` (e.g., `channel="sight"`, `kind="smoke"`).
2. **Propagate:** the channel computes which places receive it, when (`t` now, or `t + delay` downstream), and how attenuated it arrives (distance, static elevation `L.h` line-of-sight, cover, daylight/night, fog/rain/wind).
3. **Receive locally:** `Here` reads **only the attenuated signals that reached this place** (never the distant place's state or hidden cause, matching `senses.md`).

Start simple in Phase 2 (same parcel, 1–2 parcel radius, `down` river link); richer terrain line-of-sight and wind plumes drop in behind the same channel interface later.

---

## 3. Airtight `Here` + `Mind` confinement & uniform Player port

- **Close the `here._w` backdoor:** enforce mechanically (lint/CI check) that nothing outside `here.py` accesses `here._w`. Prompts, players, and act handlers see only `Here` (local place + arrived signals) and `Mind` (dated beliefs/memory).
- **All players on one port (`answer(request) -> reply`):** LLMs, smaller models, humans, habits, and scripted bots (`bots_livelihood.py`) must all receive only `(here, mind, request)` — never raw `World` — so players are truly interchangeable on identical epistemic footing.

---

## 4. Time-ordered timeline runner (for asynchronous actors & scaling)

Rather than locking in today's global lockstep phase barrier (`dawn → decide → talk → work → evening → settle → night`) in Phase 2.5 and ripping it out for time-of-day (`DA-7`, `QA-20`) and mid-day wakes (`WA-3`):

- Design the runner around a **time-ordered event/tick timeline `(day, t)`**:
  - Every actor has a `next_decision_at` (when an act finishes or an anchor arrives) or wakes early when a wake-worthy **local signal** reaches their place.
  - At timestamp `t`, batch `Player.answer()` in parallel for **only** the actors needing a decision at `t` (sleeping, working, and traveling actors cost zero calls and block nobody).
  - Delayed cross-place propagations (river flow, travelers, spreading storms/fires) simply schedule future local events at `(target_place, t + delay)`.
- Because acts and perceptions are strictly local, **distant places remain causally independent until a traveler or propagated signal crosses between them**, giving clean scaling to many players across many settlements without changing any act handler or player implementation.
