---
id: docs/review/37_growth/02zzzo_landfill/spec_and_checks.md
kind: note
updated: "2026-12-08"
---
# The generator's specification language and its checks, as built (7 Dec 2026)

*note · `docs/review/37_growth/02zzzo_landfill/spec_and_checks.md`*


For [[WV-4 The land generator redesigned, scoped|WV-4]]. Read-only inventory by a subagent of the c2viz session, line numbers as of `b0b64df2`. "R" = raises `settle.Refused`
(exit 2); "check" = in `report["checks"]`; "silent" = nothing records it.

## A. What a world file can say

**Under `generate:`.** `_conf` (write.py:34-37) passes on only `vocab.DEFAULTS` keys plus `features`, `configuration_params`,
`roads`; any other key is dropped silently (the designed `region:` and `targets:` among them). DEFAULTS (vocab.py:7-60) are land
physics (about 40 keys) and sizes: `settlements`, `spacing_km`, `capacity` [0.6, 0.7], `households` [2, 3], `household_size` 5,
`parcels` [6, 15], `field_km` 2.5, `road_day_hours` 8, the wild-node keys, `settled`. Read straight from `gen`: `seed`, `places`,
`coast_side`, `require`, `warn_only`, `allow`, `bounds` and `sim` (generate.py's tree), `_people` and `_names` (second pass).
`configuration` is one of 18 CONFIGS (vocab.py:137-213), checked against PROMISES (vocab.py:222). `features` are primitives.
`roads` lists the only roads built (roads.py:263-271).

**Primitives** (macro.py:101-237, window fractions): sea; coast; inlet; landmass; ridge and ring (with gaps, passes, gates); massif;
plateau (climbs); scarp; basin, lake, fen; geology; ore; wild; system; river (through, flow, meander). Words that add primitives
(write.py:277-283): `on: sea` adds a coast; `terrain: hills` a massif; `is: [on an island]` a sea and a landmass.

**Siting pins** (settle.py `_pin_mask` 102-159, `choose_sites` 162-230): `at` (anchor or km, `within` 4 km; unknown anchor R);
`terrain` (unknown R); `on` river, big river, sea, lake (other values silent); `resources` (`copper` reads the ore; **any other word
is treated as stone ground**, :131); `soil` rich or poor (else silent; dropped from siting and clamped on the land instead if no site
meets it, :187-190, write.py:319-332); `wet`, `dry`, `sheltered`, `exposed`; `has` ford, mill site, brine spring (brine has no effect
on siting; others silent); `days_out` (a straight-line band, not a road length); `at a crossroads`; `remote` (a 36 km radius);
`kind: wild` (**the place is dropped silently**, :178-179). No cell meeting a place's pins: R.

**Size and land pins** (settle.py 260-399, 562-600): `households`; `vacant` with `room`, `land`, `mix`, `cells`, `fish`; `land`
(land-pressed, land-rich); `short_of` and `plenty_of` (only `wood` and `food`, fixed values; other words silent); `food_share` and
`heat_share`. A `resources` pin with no ground within `field_km` is R. **Land the allocator wants and cannot find is silent**
(`take()` returns a short count into `s.facts`). `has: brine spring` with no open ground is R; `has: mill site` adds a miller and
mill; `soil` clamps fertility. `physical.terrains` takes terrain boosts, but `build` never passes any.

## B. Designed and not built

generator.md §2b pins at every layer by word ("a range to the north", "a pass between Hollins and Wenmoor", "a river from the hills
through Barleyfield", "a ford at Millford" on its road, "a fen south of the village", "old forest two days out", negative pins,
hazards, climate words); §2c place kinds (market town, forest hamlet); §3 road lengths in days, "each settlement depends on at least
two others"; §5 people pins (households, persons, ties, trades, models, customs: only the household count is built); stage1 §1's
example file (`region:`, `{range: north}`, `{river: [places]}`, `{pass: [A, B]}`, `plots`, `wood: plenty`, `targets:`) and "any word
it can't meet is refused" (many are silent); §11c words (short_of stone, grazing, water by quartile; wet and dry as changes to the
land; "a hill village"; "n days out" by road); §7 and §11i checks (food's share of work; supply chains apart; a junction worth
holding; chokepoint as a cut lengthening a route by a day; dependence as a lack another place within two roads has in surplus);
§11e herds by what pasture and hay carry, claims in plot shares, stores and buildings with pins, trades by pin; [[D2-188 Macro features are compositions of primitives|D2-188]] primitives
(strait, valley, gorge, saddle, delta, wind belt); history pins. **Livelihoods:** `livelihoods.fill` is never called by landgen, so a
generated world reaches the run gate with no livelihood rows (gate check P3). scenario_design §1 and §4 (restricted access, holdable
chokepoints, conversion chains, enforcement, a capable agent on each side; capacity at least 1.25 x demand; subsistence at most 30% of
acts; material chains): none is a generator pin or check.

## C. The checks

- **Physics** (write.py:607-618, refuse on both passes): rivers run downhill; laid rivers run where laid; "every pin met" is a stub.
- **Design** (write.py:620-714; refuse only if in `require` + {capacity, access gates} - `warn_only`, final pass only): settlements
  placed; **capacity**, share = people / min(food people, heat people) by **the engine's `capacity.node`** (engine/capacity.py:38-50),
  within want - max(0.15, 0.1 want) to want + max(0.05, 0.1 want), lower bound skipped at 10 people or fewer; dependence (a non-vacant
  place lacks rock and a seam exists); reachable; chokepoint (any ford, pass or narrows); roads about a day; parcels per node;
  **access gates: a stub, always ok, required by default**; landscape promises, stray lakes, wood share.
- **Four models of one quantity:** the allocator's constants (settle.py:309-326; heat from a seeded managed wood, hearth heat from
  PHYSICS, wild food from planned wood units only), `capacity.node` (counts every forest and scrub parcel, so waste that became scrub
  adds food and heat the allocator never planned), economy.py's `run_balance` (92-130) with the climate's cold nights, and the
  capacity package (`cybertron2/capacity/`, [[D4-102 Carrying capacity is measured, by level, from the engine's own rules|D4-102]]), which the generator does not read.
- **"Capacity, people as generated"** (write.py:570-583) is added after `refused` is computed: it never refuses.
- **Economy** (economy.py 133-317): refuses on food or heat over the run (need above have); warns on region food and heat, burden,
  runway, fuel, room to grow, succession. Waivable by `allow`.
- **The real access-gate check** (`gate_check.py`, P1-P21, M1-M8, the dry probe) **is never called by the generator.** It runs at a
  run's start (engine/run.py:839-856) when anyone acts by a model, and refuses there unless waived or `--ungated`.
- **The tree:** generate.py raises RuntimeError("no tree fits") after 600 tries (generate.py:215-249), not caught by `__main__`.

## D. Call order

`generate` (write.py:244): pass 1 provisional `_generate`, then pass 2 with the head counts and names of pass 1. Inside `_generate`:
conf and seed; grid; primitives and word primitives; `P.build` (compose, elevation, sea, climate, flow and valleys, lakes, rivers,
soils, terrains, systems, ecology, ore); `ST.settle` (sites, `ecology.settled` clears woods to the wood share, then per place
households, targets, allocate, parcels); `R.build` (wild nodes, road tree, stops, hidden ways); names and descriptions; nodes and
parcels; lines, houses, forges, mills, byres, herds, holders, crops; world dict, wild areas, water bodies; checks; if people and
nothing failed: `generate.build`, ways, capacity as generated, houses and stores resized, economy check; predators (final pass);
cells, picture.
