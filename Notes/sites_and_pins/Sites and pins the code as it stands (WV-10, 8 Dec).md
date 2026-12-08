---
id: docs/review/37_growth/02zzzq_pipeline/sites_and_pins/code_map.md
kind: note
updated: "2026-12-08"
---
# Sites and pins: the code as it stands (WV-10, 8 Dec)

*note · `docs/review/37_growth/02zzzq_pipeline/sites_and_pins/code_map.md`*


The evidence behind `proposals/sites_and_pins.md`. Read at the code on PR #25's branch (`claude/eloquent-cori-2382wu`), after
[[DV-15 The minds stage reads its own words in the statement, under…|DV-15]]. Paths are under `cybertron2/` unless written in full. Nothing here is a decision.

## 1. How land is made, and where a pin could shape it

**The land stage** (`landgen/write.py:376-410`, `make_land`):
- the grid;
- the configuration's primitives (`macro.primitives`);
- three pin words add generic shapes (`:383-389`);
- each stated lake's position comes from its `near` place;
- then `physical.build` (`physical.py:258-377`), in this order:
  1. compose the primitives (warped window fractions);
  2. elevation; the sea; climate; rain;
  3. flow and channel cut (twice);
  4. natural lakes; hollows drained;
  5. floodplains;
  6. stated lakes (`lakes.make`);
  7. rivers, streams and springs, slope, wet, soil texture, depth and fertility;
  8. terrains, systems, the natural ecology;
  9. ore last (`:374-376`).

Every later array is a function of the height field. Any change to height ripples through all of them, so shaping must happen
before the flow is computed, inside the land stage. [[DV-5 The generator is rebuilt now, lean|DV-5]]'s forward rule forbids siting from asking the land stage to change
(`write.py:272-274`).

**Pin words that already add land** (`write.py:383-389`): `on: sea` / `by the sea` adds a coast; `terrain: hills` / `in the
hills` adds a massif at a fixed point (0.72, 0.62), not at the place; `on an island` adds a sea and a landmass. None of the three
`is` words (`by the sea`, `in the hills`, `on an island`) has a site mask (`settle._pin_mask`), so the place is not made to sit by
the shape added for it.

**An unused hook:** `physical.terrains(L, pins)` takes a per-terrain boost ("a pin tilting the choice", `:387-400`); it is never
called with pins.

**The stated lake, the one shaping that exists** (A1; `landgen/lakes.py`):
- It is made inside `physical.build`, before any site exists.
- With a positionless `near` place, its candidate sills are ordered by keyed noise (`lake-cand:{name}`, `lakes.py:138`). So the
  lake lands anywhere, and the place must then fit beside it.
- The place's other pins (terrain, resources, soil) are never consulted when the lake is placed.
- This is why 25 of 37 lake statements in the pinned sweep were refused (`sweep_gaps.md` §3).
- The cut only lowers ground (at most `lake_cut_max_m`, 6 m, calibrate), is checked by flooding, and is refused by name after
  three tries.

**Other places that make land fit a place:**
- laid rivers carve a channel that only falls and add drainage at their head (`physical.py:67-93, 268-271`);
- the soil fallback clamps a site's fertility into the pin's range (`write.py:480-494`), so the land is set to the pin;
- `ecology.settled` rewrites cover, ecology and band after siting (`ecology.py:127-181`, recorded in the places layer's
  `land_changed`).

**Siting** (`settle.py`):
- `site_score` (`:61-77`).
- `_pin_mask`, one mask per word (`:95-153`). `has: brine spring` has no mask. `has: mill site` is a river of class 2 or more
  with slope 0.6 or more within 6 steps. `has: ford` is a river of class 1 to 2 within 4 steps.
- `choose_sites` (`:156-224`): pinned places first, in statement order, then unpinned by score, then `days_out` and crossroads.
  `kind: wild` places are filtered out of both passes (`:172-173`); nothing reads them, the [[DV-5 The generator is rebuilt now, lean|DV-5]] breach of [[OV-22 Refuse by name the two place pins the generator accepts and never…|OV-22]].
- A refusal names the whole pin set ("no site meets its pins {...}", `:186`), never the pin that emptied the mask.

**Determinism:** every draw is keyed by `(seed, layer, element)` (`keyed.py`); noise lattices are keyed per primitive; sites take
the argmax in statement order. A shaping step must key its choices by the place's name and run in a fixed order before the flow.

**A hazard:** `make_land` writes `at_km` and `within_km` into the statement's own feature dicts (`write.py:393-406`; `conf` and
`primitives()` keep the same objects).

## 2. What a living needs from the land, and where that is written

### 2.1 Per row: the generator's `fits` against what the engine checks

| Row | `fits` (`engine/livelihoods.py`) | What the engine enforces (`engine/data.py` TECHNIQUES `at`/`draws`, FITTINGS, MONUMENTS) |
|---|---|---|
| fisher | covers water (`best` unused) | angle: water, draws fish; fish by hand: water or fen, shallows; set gear in water or fen; **the weir**: monument `site: river`, i.e. a water parcel with `land.river` not none (`wild.py:3031`); smoke racks in an `apart` building |
| salter | `spring: brine`, covers saltmarsh | boil salt and mend the pan at a `brine pan`, whose `spring: brine` is checked when fitted (`verbs.py:1798`) and when boiling (`knowledge.py:324-327`, `keeping.near_spring`); the salt pan draws `salt` on saltmarsh, **which the generator never writes** |
| farmer | field | the field crafts on field covers; the plough wants oxen, plough and harness |
| herder | pasture, meadow, fen | herd, milk and slaughter with a herd on a grazing parcel; hay from grass; cheese at a cellar |
| hunter | forest, scrub, heath | hunt, stalk, drive and snare on wild covers, drawing the wild populations |
| smith | covers rock | **mine**: rock, draws `seam` (refused without it, `knowledge.py:270`); smelt and the tools at an anvil by a hearth; charcoal from forest |
| miller | `mill_site: True` | the water mill at a `water wheel`, which needs `site: water`: a water cover at or beside the building's parcel (`verbs.py:1802`). **The engine checks no fall or slope.** The generator's `mill site` mask asks for slope. The mill's gap in the run needs a river parcel at or beside it (`wild.has_gap`) |
| builder | forest, rock | fell (wood), quarry (rock) |
| woodsman | forest | fell, cut, firewood, charcoal |
| basket maker | fen | cut withies (fen, meadow, pasture, forest, scrub: willow or young growth); the wicker crafts need no place |
| cord and nets | field, meadow | pull flax on a parcel with a flax crop; ret on water, fen, meadow or pasture |
| trader | `track: True` (unused) | none |
| cottager | none | gather, firewood |
| fowler, tanner | later | no crafts; no tan pits |

### 2.2 The copies of the same site knowledge

The same knowledge of where a living can work is written in a dozen places, and they disagree:
- `livelihoods.ROWS[*].fits`;
- `society.affords`' special cases (smith: a seam within a day; miller: a pinned mill site; salter: a spring);
- `society.CAPITAL[*].on` and `society._site` (forge and oven on built ground, mill on `mill site`, salt house on the spring,
  weir on the largest river water, smokehouse on waste);
- gate P3 (`gate_check.py:72-84`), which looks **anywhere in the world**, not at the village;
- the engine's TECHNIQUES `at`/`draws`, FITTINGS `spring`/`site`/`needs`, MONUMENTS `site`;
- `HOLDINGS[*].of`;
- `gates.GEAR_OF` and the M2 (flax seed) and M5 (water or fen for retting) hard-codes; M5 disagrees with `ret flax`'s own covers;
- `founders.TR4` (chokepoints: saltmarsh or brine, seam, quarry);
- `write._seed_ways.crafts_for` (rock: quarry and mine; forest: rangers);
- `settle`'s `has` masks and `statement.WORDS`;
- `write._state` (what each parcel's state holds) and the brine placement (`write.py:499-507`).

### 2.3 Faults this shows (evidence, not a fix list)

- **Two definitions of "within a day":** `society.within_a_day` uses `days <= 1`; `gates._within_a_day` uses `int(days) <= 1`.
  So a 1.5-day road is in reach for the gate's M checks and out of reach for the draw.
- **M1's make branch ignores the make's `at`:** `boil salt` counts as a source of salt from firewood alone, with no pan or spring
  (`gates.py:215-243`).
- **A salter can be drawn for saltmarsh** (`affords`), but no salt stock is written there and the salt house goes only on a
  spring. That salter has no working craft, and M1 does not see it.
- **A mill is built on a pinned village's built parcel** without the engine's own check (water at or beside it). Buildings are
  written directly; the fitting check never runs.
- **P3 passes the smith on any rock in the world,** not a seam in reach, and passes the miller always (no covers to test).

### 2.4 What a new living with a new site touches today

Take a potter digging clay: there is no clay resource, clay pit or potter row; "clay" is only a soil texture. The touch points:
- engine rows (`livelihoods.py`: ROWS, HOLDINGS `of`/`find`, `fill`'s gear);
- engine data (`data.py`: TECHNIQUES `at`/`draws`, FITTINGS, RESOURCES, ITEMS, MONUMENTS);
- if the site kind is new:
  - the verbs' fitting and monument checks (`verbs.py:1456, 1792-1804`);
  - `knowledge.ready` (`:240-280`);
  - the spring checks;
- founders' lines (`PREFIXES`, templates, `NB`, `_BUSY`, `TR4`, `craft_lines.json`);
- the generator:
  - `society.affords`, `FOOD`/`NOT_DRAWN`, `CAPITAL`, `_site` and `plan`'s dealing of ground;
  - `write._state`, the pinned features, the `mills` sets, `_seed_ways.crafts_for` and `checks`;
  - `settle`'s masks and pinned resources;
  - `statement.WORDS`;
  - `vocab` constants;
- the gates (P3, P10, P11, `GEAR_OF`, the M2 and M5 hard-codes);
- tests.

That is about ten files in two packages. The engine part (a resource, a technique, a fitting, the lines) is the content
itself. **Everything on the generator's side is a copy** of what the engine part already says.

*Current as of 8 Dec 2026.*
