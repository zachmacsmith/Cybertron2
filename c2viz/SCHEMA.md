# viz.json: the contract between the model and the renderer

`c2viz/model.py` (Python, the engine's side) writes it; `c2viz/js` (the renderer) reads only it. When the engine changes, the model
changes to keep this contract; if the contract itself must change, `c2viz/schema.py` `SCHEMA_VERSION` goes up and this file says
what changed. `schema.validate` checks a viz.json (the build prints any problem; the tests require none).

Schema version: **4** (2 added `land`, optional; 3 gave each day its weather by place, `places`, and dropped the top-level `words`:
D4-111, 37.4; 4 added each day's `waters`, `land.parcels` and `land.fit`, buildings' level, monuments and lots, set gear and lots on
things, and people's livelihood and tiredness: W-113).

| Part | Holds | Built by |
|---|---|---|
| `meta` | `name`, `days`, `seed`, `source`, `people {name: {household, model}}`, `season_days`, `schema` | model.build |
| `tables` | the engine's tables the renderer may read (covers, crops, fittings, blueprints, fences, weather, seen, height, things, terrain, landmarks, event_extent) and `spec` (the space model: spaces, ground, rooms) | touch.tables, spec_rooms |
| `static` | `nodes {id: {name, text, unexplored}}`, `parcels {id: {node, name, cover, size, side, height, adj, text, ground}}`, `roads {id: {a, b, days, track, way, terrain, stretches, ends {node: {side, parcels, hidden}}}}`, `layout {world, nodes}` (presentation positions, layout.py), `buildings_ever` (each building's first day and its record then
and at its last), `climate_layout {node: [x, y] km}` (where the weather scheduler lays the places, with one) | model.static |
| `days[]` | one record a day, the state after its night (below) | extract.day_record |
| `days[].timeline` | the day as it happened (below), when built with timelines | timeline.timeline |
| `land` | a generated world's ground truth, when it has one (below) | ground.pack |

## A day

`day`, `calendar {season, day, left, year_day}`, `places {node: {cold, weather, words, wet, snow}}` (each place's own, D4-111; with the weather scheduler also `temp`, `low`,
`rain` mm, `wind` m/s, `fog`, `storm` 0-1, `frost`, `coming`: D4-109, D4-110), `sky {type, season, era, shock, storms [{id, at
(km), radius, wind}]}` with the scheduler, and for
the region's map `weather` (the commonest over the places, a presentation choice), `cold`, `wet`, `snow` (true if any place has them), and:

| Key | Each record |
|---|---|
| `parcels {id}` | `cover`, `was`, `fertility`, `water_type`, `ice` (open, edges, over), `body` (water, fen and saltmarsh), `soil`, `res {stock: S/K}`, `dung`, `felled`, `smoky`, `high`, `sight`, `broken` (share), `last_crop`, `last_kind`, `fallow_since`, `holders`; `crop {kind, family, stage, progress, sown, reaped, weeds, trampled}`; `works {ground, done, begun, unkept}`; `fence {kind, level, built, gate}`; `clearing` (share); `ground_spaces` |
| `buildings {id}` | `node`, `parcel`, `name`, `structure`, `condition`, `door`, `fire`, `warm`, `fittings`, `new`, `crowded`, `worked_on`, `made [techniques]`, `sleepers`, `holders`, `stock {food, timber, firewood, weight}`, `seen_as`, `rooms [{kind, floor, storey}]`, `derived`, `floor`, `used`, `footprint`; `unfinished {blueprint, done}`; `nights_left`; `level` (5 sound to 0 ruined, buildings.LEVELS), `level_word`, `vermin`; `stock.goods {item: kg}`; `lots [{process, item, wait, into, kg, nights, had, done, out, door}]` (what hangs or waits in it, process.py); a monument: `monument` (weir, cairn, standing stone, carved post), `tier`, and for a weir `gap` (open, shut), `crew`, `sections [{m, foot, level}]` |
| `herds {id}` | `node`, `parcel`, `home`, `name`, `kind`, `cows`, `oxen`, `bulls`, `young`, `in_milk`, `hungry`, `watched`, `holders`, `with`, `pack`; `road`, `pos` when on a road |
| `things {id}` | `kind` (pile, remains, carcass), `node`, `parcel`, `in`, `door`, `of`, `beast`, `goods`, `weight`, `heap`, `hidden`, `buried`, `cairn`, `body` (fresh, days, bones), `rotting`, `died`; `fresh`, `bones` (carcasses); `stretch` (on a road); set gear: `set {method (snare, trap in water, gill net, set line), weir, by, crew, day, holds, line}`; `lot` (a lot in making), `pieces` |
| `people {name}` | `at`, `alive`, `died`, `cause`, `stage`, `sex`, `hunger`, `missed`, `wounded`, `household`, `homes`, `slept`, `worked`, `spot`, `carried`, `gear`, `arrived`, `pregnant`, `livelihood` (the person's own words for their work), `tired` (units, the day's), `walked`; `transit {road, from, to, pos, days}` |
| `roads {id}` | `ends {node: {worn, used}}`, `challenges {"stretch:landmark": challenge}` |
| `traces`, `fights`, `acts` | as the engine keeps them |
| `waters` (only where the world has waters) | `bodies {id: {kind (reach, lake, pond), parcels, fish (S/K)}}`; `river {node: {flow, flow_was, ice, passed {kind: n}, band {kind: thin..thick}, taken {gear: {kind: n}}, turned {gear: n}, held}}` (wild.river) |
| `events []` | `id`, `place`, `kind`, `actor`, `target`, `about`, `text`, `salience`, `tech`, `dawn`, `extent` (node, building, parcel) |

## The day as it happened (`timeline`)

`from` (the step replayed from), `morning {parcels, buildings, herds, things, people}` (records as above, before the work), `acts []`
(`actor`, `verb`, `for`, `tech`, `site`, `node`, `units`, `t0`, `t1` (presentation: units against the day's), `delta {parcels,
buildings, herds, things, carried}`: the records an act changed, after it), `routes {name: [parcel]}` (the engine's, D4-62; `routes_derived` when the run predates the engine keeping them and the engine's rule was applied afterwards),
`budget {name: units}`, `talk [{actor, place, kind, text}]`, `unreplayed` (changes that did not replay: 0 when all is well).

## The ground truth (`land`)

Only for a world made by the landscape generator (cybertron2/landgen), from its cells (`land.npz` in the run, or `<world>.cells.npz`):

- `source`, `by`, `seed`, `north` ("up": rows are flipped from the generator's northing);
- `grid {nx, ny, km}`;
- `layers`: little-endian base64 arrays of nx × ny, row by row:
  - `h`: int16 decimetres;
  - `cover`: u8, an index into `covers`;
  - `terrain`: u8, an index into `terrains`;
  - `river`: u8, class 0 to 3;
  - `water`: u8 bits, 1 sea, 2 lake, 4 spring;
  - `wet`: u8, 0 to 255;
  - `place`: u16, an index into `places`, the parcel ids, 0 none;
  - `jx`, `jy`: i1, each cell's point off its grid place in hundredths of a cell;
- `sites {node: [col, row]}`;
- `kinds {node: village|wild|stop}`;
- `rivers [{cells [[row, col]], class []}]`: downstream along the flow;
- `roads {road id: {cells, stretches (cell index where each day's stretch begins, and the end), matches_ends}}`: by the
  generator's road rule;
- `roads_check {roads, match, unmatched}`.
- `parcels {pid: [cell index]}`: each parcel's own cells (north-up, row by row), fitted to the world's sizes (ground.fit: a parcel
  with too many keeps those nearest its middle, one with too few takes free cells beside it and its neighbours, water on wet cells,
  land on dry);
- `colours {eco, terrain, shade {per_m, lo, hi}, band}`: the generator's own picture's colours and light (landgen/picture.py);
- `fit {pid: {cells, size, added, dropped}}`: only the parcels the fit changed, so a world edited after it was generated shows it.

Where the cells are found: the run's own `land.npz` (engine/run.py keep_land, D2-208), `--land`, or beside the world file under
cybertron2/specs by its name (`c2viz.land remake` makes them for a world that has none).

## Words the renderer knows

The renderer reads the engine's own words for covers, structures, crop families and stages, fittings, techniques, herd roles,
terrains and event kinds. Those it draws differently are listed in `js/vocab.js` (and the colours of covers and roofs in
`js/palette.js`, `js/buildings.js`); a word it does not know is drawn plainly, never an error.
