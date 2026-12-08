---
id: docs/cybertron2/proposals/c2viz_land_and_water.md
kind: proposal
updated: "2026-12-08"
---
# The map drawn on the land a world was made from, and caught up to water, gear and making

*proposal · retrospective (built 6 Dec at Zach's request, WV-3); not recorded as a decision. · `docs/cybertron2/proposals/c2viz_land_and_water.md`*

> Zach (6 Dec): "There is a Separate visualiser for the underlying land, but it seems like this isn't utilising the actual underlying land data? Should that not be going into the visualiser? Some of the generated places in this viewer look a little bit tacky and bad. Do this as well as all the catchin


**Status:** retrospective (built 6 Dec at Zach's request, [[WV-3 The c2viz map caught up to the engine|WV-3]]); not recorded as a decision. The run keeping its cells is a first,
minimal step of [[D2-208 The world keeps the land it runs on|D2-208]] (land_kept.md), whose full form stays with 37.2 and 37.4.
**Owner:** c2viz ([[WV-3 The c2viz map caught up to the engine|WV-3]]). The engine changes (`engine/run.py` keep_land, `engine/exchange.py` LAND_FILES) are 37.4's files,
named on the merge ([[D2-237 Code changes live under a thread|D2-237]]).

**Affects:**
- `c2viz/ground.py` (find, fit, pack), `c2viz/land.py` (new), `c2viz/js/geom.js` (cellPlan), `js/ground.js`, `js/region.js`, `js/world.js`;
- `cybertron2/engine/run.py` (keep_land, `run.json` "land"), `cybertron2/engine/exchange.py` (land files exported, imported, fetched),
  `c2viz/site/server.py`;
- `c2viz/touch.py`, `extract.py`, `spec_rooms.py`, `schema.py` (version 4), `js/water.js` (new), `js/plan.js`, `js/node.js`,
  `js/buildings.js`, `js/village.js`, `js/land.js`, `js/vocab.js`;
- `c2viz/ENGINE.md` §12 and §16, `SCHEMA.md`, `CATALOGUE.md` §0 and §6, `README.md`.

## Summary

Zach (6 Dec): "There is a Separate visualiser for the underlying land, but it seems like this isn't utilising the actual underlying
land data? Should that not be going into the visualiser? Some of the generated places in this viewer look a little bit tacky and
bad. Do this as well as all the catching up off fishing stuff etc".

Two things were built:
1. **The land.** A generated world's places are drawn on their own cells from the generator, at the land's true scale, close up and
   on the region's map, instead of an invented plan drawn at half scale over the real site. A run keeps the cells it started with,
   publishing carries them, and a tool remakes a world's cells where none were kept.
2. **The catch-up.** The weir (drawn as a house until now), the fen, saltmarsh, heath and moor covers, gear set in the land and
   water, the waters' fish and the river's runs, ice, buildings' level, lots in making and stores, people's livelihood and
   tiredness: read from the engine and drawn.

## The proposal (what was built)

**The land:**
- `engine/run.py` `keep_land`: at a run's start, a world file with `generated.cells` (or `<world>.cells.npz` beside it) has its cells
  copied into the run as `land.npz`, with the generator's report as `land.report.json`, their sha256 in `run.json` "land". A run
  whose world has no cells beside it says so ("land: not kept") and runs as before. A hand-made world has no entry.
- `engine/exchange.py`: the two files are exported with their hashes in the manifest, checked on import, and fetched.
- `c2viz/ground.py`: the cells are found in the run first, then beside the world file. Each parcel is **fitted** to the world file's
  size (a world edited after generation differs from its cells): extra cells dropped farthest from its middle, missing ones added
  beside it and its neighbours, water on wet cells and land on dry. Every fitted parcel is listed (`land.fit`) and printed.
- `c2viz/js/geom.js` `cellPlan`: a place close up is its cells at 51 px a cell (one size unit is 2600 px², so a cell is one unit);
  each pixel belongs to the nearest jittered cell point, so edges follow the cells without squares. Its ground, colour, wetness and
  woods are its cells'; rivers are the region's lines through them. The region's map puts the place at the same cells.
- `python -m c2viz.land check | remake`: checks a world's cells, or runs its generating script at the commit that last wrote the
  world file, in a scratch worktree, and copies the cells beside it.

**The catch-up:** described in `c2viz/ENGINE.md` §16 with each presentation choice named (where a weir stands on its parcel, gear
along the water, rising rings by S/K, the covers' looks), and the contract in `c2viz/SCHEMA.md` version 4.

## Why

- The places drawn before were invented shapes laid over the true site at half scale: the "tacky" look Zach named, and a picture
  the state did not hold (CLAUDE.md: "a picture may only show what the state holds, at the resolution the state has").
- The cells were saved beside world files but never part of a run, so a run could not be drawn on its own land once the generator
  moved on (land_kept.md's Summary). Copying them into the run is the least that makes the picture the run's own.
- The renderer had last caught up on 9 Nov; the weir drew as a house because an empty `rooms` list read as "none".

## Alternatives considered

- **Draw from cells regenerated on the fly from the seed.** Rejected: the generator has changed since most worlds were made;
  regenerating Eelmouth even at its own commit gives cells that differ (three parcels fitted, one cover different).
- **Wait for land_kept.md's full form** (the generator writing `land.npz` always, the engine loading it). Not waited for: the
  visuals need only the file kept, and the copy does not preclude the full form; 37.2 and 37.4 are told on the board.
- **Keep the invented plans and only scale them down.** Rejected: still not the land.

## Open questions

- **Where cells are kept for worlds** (about 7 MB each, not committed): Zach's open question on [[W-25 Keeping each world's full 150 m land with it|W-25]]. Until it is settled, cells
  exist only where someone generated or remade them, and runs keep them only when they are there at the start.
- **Runs published before 6 Dec carry no land.** c2viz draws them on remade cells only where the world's cells were remade locally.
- **A cover changed after generation** (Eelmouth's alder carr, a fen in the world file, is forest in the regenerated cells) is not
  caught by the fit: the parcel is drawn with the world file's cover on cells the generator gave another.
- Not drawn yet (CATALOGUE.md §6): lots on their racks, fish carried, a rod by the door, a tired person's slump.

## History

- **6 Dec 2026:** built at Zach's request and written up ([[WV-3 The c2viz map caught up to the engine|WV-3]]). Verified on a 14-day Eelmouth run with scripted fishing:
  the weir across the Isel with its traps below, eels and salmon running, the fen, the smokehouses' lots.
- **6 Dec 2026 (later):** Zach: "Did you compare to the land visualiser? Why does it still look so different? That has a lot more
  texture?" It had not been compared. Eight generated worlds (one per configuration) drawn by both showed c2viz with almost no
  relief (its light came from height differences between pixels, about a tenth of the generator's per-cell shading) and its own
  lime greens over the ecosystems. Now the region's map takes the generator's own colours and slope light (c2viz/ENGINE.md §12);
  close up, the light is softened and the wild ground has a drawn grain. Also fixed: an unrun world (`c2viz.model --world`)
  failed on the engine's day ledger.
- **6 Dec 2026 (later):** Zach found the full match pale, its woods flattened and its light like shadows ("Idk if I like the new
  one... all of one colour looks kinda weird"); a middle ground (colours halfway, light at under half) was tried. Then Zach: "Do the
  proper fix" ([[OV-3 c2viz give the wild ground close up and the hill pasture round the…|OV-3]]): light from each pixel's own slope on smoothly joined heights with a drawn roughness by ecosystem, and the wild
  ground's own detail by ecosystem (bracken, stones, gorse, rushes, tussocks), at both scales (c2viz/js/relief.js; ENGINE.md §12).
- **7 Dec 2026:** Zach asked whether the light changes through the day (it did not: the north-west light is fixed, and the engine
  holds no hour within a day). Lighting from the sun's true quarter would turn hills to hollows on a north-up picture, so the offer
  was the light's character instead ([[OV-4 c2viz show the hour in the day view by the light's character|OV-4]]); Zach: "Do the time-of-day light in the day view". Built: low warm sun strong on slopes
  at either end of the day, flat and white at noon, by season and weather (ENGINE.md §11; js/relief.js, day.js, node.js, core.js).
- **7 Dec 2026 (later):** Zach: "why are the roads still routing weirdly, they just make long straight lines. Can you make their
  paths depend somewhat on elevation" (and "some zigzagging would also make sense"). The generator's roads keep to 150 m cells
  and its cost is by a cell's slope, not the grade along the way, so they run straight; the village's roads had no height at
  all. Now both climb dearly by their grade on relief.js's heights: close up from the green to the exit, on the region's map
  within three cells of the generator's route (ENGINE.md §12 steps 3 and 5). Also Zach: "the fields weirdly overlapping the
  river and it just disappearing under it": a generated world's river line clipped field corners and the hand-made plans' rule
  stopped the water there; it now runs on and the fields end at its banks.
- **7 Dec 2026 (later):** Zach asked whether overlaps were general. An audit of the eight worlds' villages found three causes: sprites
  far larger than the land close up ([[QV-4 The close-up's scale|QV-4]]), river lines clipping the parcels beside them, and the generator's parcels in pieces
  ([[QV-5 Whether the generator should keep each parcel in one piece|QV-5]]). Zach: "Implement [[OV-5 c2viz a generated world's river claims its own ground close up|OV-5]], and explore [[QV-4 The close-up's scale|QV-4]]": the river claims its own ground (a field ends at its bank, a piece cut off
  goes to the open ground), no building stands on water; the land's scale close up is a page setting (`landzoom`) for comparing
  (ENGINE.md §12).
- **7 Dec 2026 (later):** Zach on [[QV-4 The close-up's scale|QV-4]], having seen 2 × ("a lot of the textures seem quite small now"): "I'd do 1.5x I think".
  Built: a generated world's land close up at 1.5 × (every building fits on the moor world and Eelmouth), the ground's marks kept
  at their size on screen (ENGINE.md §12).

## Sources

- Zach, 6 Dec, in conversation (quoted above).
- `docs/cybertron2/proposals/land_kept.md` ([[D2-208 The world keeps the land it runs on|D2-208]]), `c2viz/ENGINE.md` §12, §16, `c2viz/CATALOGUE.md`.
