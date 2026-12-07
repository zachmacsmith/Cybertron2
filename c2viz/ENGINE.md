# c2viz: what the engine is, and what may be drawn of it

The visuals are drawn from the engine, never fitted by eye (Zach, 24 Oct; CLAUDE.md "Visuals are drawn from the engine"). This
file is the model the renderer is built on: for each part of the world, what the state holds (keys, ranges), what changes it and
when, what a picture should convey, and what is only in the spec. Read against `wp/cybertron2` at aa52b92 (code) and the spec of
24 Oct. Where code and spec differ, the code is what a run did; the spec is the end state the renderer must also support (Zach:
"buildings are going to change ... your engine should support that end state").

**Rule for every picture:** show only what the state holds, at the resolution it has. Anything the engine does not decide (a
position inside a parcel, a building's outline) is a *presentation choice*: it is named as one below, made deterministically
from the state, and never read back as fact.

## 0. The engine's ontology (review 38.17, core/architecture.md)

1. **Everything has a place** (D4-35). A parcel, building, herd, offer or container is at a node; a person is at a node or on a
   road; hands are where their person is; every event is at a node or a road.
2. **Every physical change is a primitive** through `World.apply(primitive, place, **payload)` with a cause `{actor, verb, for,
   node, within?}`: `transfer`, `create`, `destroy`, `draw`, `wear`, `set`, `admit/leave/found`, `claim/end_claim`,
   `agree/settle`, `depart/arrive`, `transit`, `traces`, `harm/die`, `learn`, `raise`, `office`, `close_offer`. The journal
   records each one (`changes`), so every visible change has a cause that can be drawn.
3. **Agents see only `Here` and `Mind`.** Knowledge (`mind`, `know`) is written by perception, outside `apply`, and is in the
   checkpoints only.
4. **Data is tables** (`data.py`): COVERS, ITEMS, DECAY, FITTINGS, BLUEPRINTS, TECHNIQUES, THINGS, PHYSICS, HERDS, LAYOUT,
   ENV, WEATHER, NOTICING, TERRAIN, FUSE, ROADS. The renderer imports them (frozen per run in the journal's `data` table); it
   never keeps its own copy of a rule.

**Resolution.** Nothing inside a node has a position (layout.py:1-9; world/parcel_graph.md). The finest places are: a parcel
(its `size`, `adj`, `side`, `height`), a building (on a parcel), a thing (on a parcel, `in` a building, or at a building's
`door`), a road stretch. Distance inside a node is steps on the parcel graph.

## 1. The source: the run journal (spec/record/; journal.py, views.py)

- `run.db` (SQLite) holds: meta and provenance; frozen `data` tables; `steps` and `segments`; every request and response; a
  **checkpoint of the whole `World.s` at every committed step** (`d{d}.dawn`, `.decide`, `.talk.N`, `.work`, `.settle`,
  `.night`, `.memory`); every event with its cause; every change (`apply`) with primitive, place, args, cause, result.
- `views.py`: `state(run, step)`, `beliefs(run, agent, step)`, `context(run, key)` (the exact prompt an agent saw),
  `events`, `changes`; `frames(run)` is minimal (people at node points, events) and the spec's richer frames (people at their
  parcel, acts in order with changes highlighted) are not built.
- **A day's picture** is the state after its night: the `d{d}.memory` checkpoint. `fire` and `warm` on buildings describe the
  night just passed. Within a day, the `work` step's changes, in their journal order, are the day's acts as they happened.
- **Not in the journal:** perception facts (only in `perception.jsonl`, overwritten on resume) and the noticing chances (never
  stored).
- c2viz's `capture.py` was a stand-in from before the journal; c2viz reads the journal.

## 2. Land, space and the environment (world.py, layout.py, farm.py, forests.py, environment.py, roads.py)

### Places and parcels
- `nodes[nid] = {name, text, unexplored}`: a village or valley small enough to go out and back in a day; moving inside it costs
  nothing. `unexplored` is about who knows it, not what exists: the place is drawn as it is.
- `parcels[pid]`: `node, name, text, cover` (forest, field, pasture, meadow, water, built, scrub, rock), `size` (int ≥ 1),
  `adj` (two-way), `side` (centre, north, east, south, west), `height` (0 by the water, 1 valley floor, 2 slope, 3 hilltop),
  `res {key: {S, K, r, kind?}}`, `crop`, `fertility` (≈ 0.4-1.2: worn out < 0.55 < tired < 0.8 < good < 1.05 < rich),
  `broken` (plots dug, 0..size), `last_crop`, `last_kind`, `fallow_since`, `ground` (None, wet, hill), `works`, `fence`,
  `clearing`, `was` (the cover before).
- **A unit of size is the same area on every cover**, and the code relies on it: a field's unit is a plot (about 16 seed, an
  adult's season of tillage); clearing turns `size` units of meadow into `size` plots; forest stocks, grass (25 a unit) and lots
  are per unit; fences cost × √size (a perimeter). So parcel area is drawn in proportion to size, one scale for all covers.
- **No geometry.** `adj` is the only spatial fact; `side` and `height` are words (side is read by road ends and words; height
  only by words: flow downhill is spec only, OPEN L-23). `adj` need not agree with side; a parcel may have no neighbours. Worlds
  differ: region_s1 sets no side or height (all centre, 1) and has sparse `adj`; wide_s7 sets both everywhere.
- **Holding** is a record (`claims`), never a structure: shown as an overlay (a household's colour), not on the land. The only
  physical bounds are fences and walls.

### Resources (draw S/K, never S: magnitudes differ between worlds)
| stock | where | taken by (day) | at night | picture |
|---|---|---|---|---|
| plants | forest, meadow, pasture, scrub | forage | logistic regrowth, ×0.25 in winter | picked over or thick |
| game | forest | hunt (chance 0.35 S/K) | logistic, none below 0.15 K | not a beast: signs only |
| wood (trees) | forest (FORESTS kinds: old forest, managed wood, copse) | fell (+ brash to dead) | slow growth; gale throws trees | standing trees in proportion; stumps; S/K < 0.3 **felled** (open to sight); < 0.4 the cover becomes **scrub** (`was: forest`), back at ≥ 0.45 |
| young | forest, scrub | cut | regrows, not where a herd stands | coppice shoots |
| dead | forest, scrub | firewood | shed, rot, gale | fallen wood |
| seam | rock | mine | none (finite) | a green-stained seam, worked out at 0 |
| quarry | rock | quarry (draws nothing) | none | a face of stone |
| grass | pasture, meadow (25 a unit) | hay (summer), herds eat 1 a head | logistic | green or grazed bare |
| dung | where herds stand | gather dung | + head × 20 / year | dung lying thick |

Water has no state (no flow, level, fish or flood): a cover, a pull for thirsty herds, a water wheel's site. A river's course
across a place is a presentation choice (a chain of water parcels through their neighbours).

### Fields and crops (farm.py)
- `crop {kind, crop (grain, winter grain, legumes), sown, ripe_day, window (2), seed, area (plots sown ≤ size), area_left,
  broken, weeded, base, rot, left (what reaping now gives), failed, hardy, sower, shown_failed?, killed?, rotting?, reaped?,
  trampled?}`; CROPS: grain a quarter of the year, winter grain a third, legumes a sixth.
- **Stages, by the engine's own rules:** dug (`broken/size`, no crop); new sown (progress < 0.25); green; high (≥ 0.6 of its
  growing time: also halves sight); ripe (`d ≥ ripe_day`); rotting (`d ≥ ripe_day + window`); blighted (`failed` and
  `shown_failed`); frost-killed (`killed`); partly reaped (**the reaped share is `1 - area_left/area`**; `left` is yield, not
  area); stubble or fallow when the slot ends (`crop None`, `last_crop`, `fallow_since`).
- **Sown share** is `area/size`: the rest of the field is unsown ground, not crop.
- **Works:** `{ground wet|hill, done (plots, 0..size), units, kept, pending}`: ditches and banks on wet ground, stone terraces
  on hill ground; `done/size` made; unkept works lose a quarter a season.
- **Fence:** `{kind wood|stone, level 2 whole|1 gappy|0 down, built, gate open|shut, mend, pending}` round the whole parcel.
- **Clearing:** `clearing` units toward `CLEARING[cover] × size`; then cover becomes field.

### Time, weather, light
- No time is stored but the day: `calendar(day)` (season, day of season, year day; four equal seasons), `cold(day)` (winter or a
  listed cold day). A day has work units (summer 7 ... winter 5), no hours. Night is one state, not a gradation.
- Weather is computed, one for the whole world: pinned in the spec, else drawn by spell (`environment.weather`); rain on a cold
  day is snow; `snow_lying` after snow until 3 days without frost. WEATHER: clear, rain, heavy rain, fog, snow, gale. A gale
  throws trees and is loud; it does not damage roofs (words only).
- **Visibility** (computed per parcel and sense): cover base × felled × high crop × smoke × weather × masking. Smoke on a parcel
  today: charcoal, smelt, dry meat, smithing, a fire.

### Roads
- `roads[rid] = {a, b, days, track, way, terrain, stretches: [{terrain, landmarks: [{kind, state?}]}], ends: {node: {side,
  parcels, hidden, worn, used}}}`. A road leaves a place **from its end parcels, on its end's side**; length is in days, one
  stretch a day, each with its terrain (TERRAIN) and 0-2 landmarks (ford, bridge, pass, narrows, spring, meadow, fruit trees,
  hollow); challenges computed (ford high after heavy rain, pass snowed in winter, bridge down if seeded).
- A **hidden end** is known by those who found it, came by it or were told, and to all once worn to 0.8 (about 16 passages);
  `worn` regrows in forest and scrub. Drawn faint, firmer as it wears.
- **Traces** `traces[] = {road, pos, day, kind tracks|ruts|ashes, n, toward}`: tracks 3 days, ashes 10, ruts 60.
- A traveller is drawn at the middle of their stretch: `(position - 0.5) / days` from `a`.
## 3. Buildings (spec: economy/buildings.md, the end state; code: world.py, verbs.py, night.py)

### The end state (spec, D2-154, D2-155; to be built in Package E)
- **The space** (about 5 m², the floor a bed takes) is the one unit from land to fitting.
- **Ground:** built ground has 24 spaces a unit of parcel size, scrub 16; other covers none unless cleared (a field, pasture or
  meadow becomes built ground with work; a wood becomes scrub when felled, then built ground).
- **A building:** one structure (wattle, timber, stone; a camp) for all its rooms; **rooms** of 6 (small), 12 (medium), 30 (hall)
  spaces, wattle only small; adjoining rooms a quarter cheaper; **storeys** 2 and 3 only in stone, taking no ground; the
  **footprint** is its ground-floor rooms (plus a woodshed's 2 spaces of ground).
- **Fittings take floor:** bed 1 each, bins 1, hand mill 1, fire ring 1, hearth 1, oven 2, anvil and bellows 2, granary floor 3,
  dressed millstones 3, stalls 2 a beast, vault 4 (its own stone room, ground floor); water wheel 0 inside (on the water, needs
  millstones and a river site), cellar 0 (underground, one a building), woodshed 0 inside (a lean-to, 2 spaces of ground).
- **Stores:** free floor 30 weight a space; bins 60 food; granary 300 grain; cellar 40 food a space of footprint; woodshed 40
  timber; vault 30 weight a space and does not burn. Stores cannot take more than they hold.
- **Condition and upkeep:** sound, damaged, ruined; breaks a night (more in the cold); mended with 2 timber and 2 units;
  upgrading a structure counts as damaged while under way; stone walls stand in a fire (roof and contents can burn).
- **Rooms can be booked**; who may use a room is its access. Seeded buildings get floor enough for what the world file puts in
  them.

### The code now
- `buildings[bid]`: `node, parcel, name, structure (wattle|timber|stone|camp), size` (people: caps beds, spreads a hearth's
  warmth; **not** footprint), `fittings {name: count}` (beds a count), `condition` (2 sound, 1 damaged, 0 ruined), `door`
  (open|barred), `fire` (lit last night), `warm` (0..1, last night), `stock` (`stock:{bid}`), `unfinished`
  (`{blueprint, units_left}`), `built_day`, `lasts_until` (camps).
- **Lots** are a count, not area: COVERS lots built 6, scrub 4 a unit of size; enforced only in `verbs._build`; a camp skips
  it (not on water). No rooms, storeys, footprint, floor or storage capacity exist in code; stores hold any amount.
- **Holders** come from claims (`w.claims_on(("building", bid))`), never stored on the building. **Sleepers** come from the
  night log (`log[-1].hearth[bid] = {sleepers, lit, warm}`, `slept {name: building | out}`).
- Breaks: 0.02 a night, 0.08 when cold. Repair: `work {what: repair}` 2 units, 2 timber, +1 condition. Camps fall in at
  `lasts_until`. A building fire is only a scripted incident (85% of food stock, 50% of the rest, condition −1).
- Heat: a building with sleepers and a hearth or fire ring burns fuel from its own stock (firewood, timber, charcoal); `warm =
  min(1, (12 × hearths + 6 × rings) / size)`.
- Production by fitting (TECHNIQUES `at.fittings`): hand mill grind; millstones mill (with an ox); water wheel water mill;
  hearth bread and dry meat; oven bread in batches; anvil smelt, copper tools, coin; cellar cheese. Smoke: charcoal, smelt, dry
  meat, smithing. Loud: mill, water mill, grind, smithing. LAYOUT.seen names what a building is seen as (a mill, a smithy).

### What the renderer does (and what is a presentation choice)
- **The building model is the spec's.** A building is drawn from rooms (each a rectangle of its floor in spaces, storeys,
  structure), fittings placed in rooms, stores, a footprint taken from its parcel's ground. When the state has rooms, they are
  read. **Until then they are derived** by the spec's seeding rule: the floor its beds, fittings and stores need, split into the
  fewest rooms of 6, 12 and 30 the structure allows. Derived rooms are marked so in the data.
- **A parcel's ground** is drawn as used and free (24 or 16 spaces a unit of size), so a full village is visibly full.
- **Presentation choices:** where in its parcel a building stands (lots spread through the parcel, kept from the day it first
  stands); the layout of its rooms (a row or an L, by count); the pixels a space takes (the same everywhere).
- **Shown from the state:** structure (material), condition (sound, damaged: slipped thatch and a cracked wall; ruined), the
  frame of an unfinished one and its work left, new (green wattle, 3 days), the door (barred), fire and smoke (last night),
  warmth, crowding (sleepers above beds), activity (the day's `make` events at it: grinding, hammering, baking, the wheel
  turning), the woodpile (stock timber and firewood), a camp's lean-to and its nights left.

## 4. People and the body (world.py, night.py, life.py, things.py)

- `people[name]`: `at` (node id, `None` on a road), `transit` (`{road, from, to, left, arrive, choices, notices, last_pos,
  turned?, with?, carried_by?}`), `stage` (infant, child, youth, adult, elder; from `born` and `LIFE.shares` of `lifespan`),
  `sex`, `born`, `alive`, `died`, `cause`, `hunger` (0 fed, -1 hungry, -2 starving), `missed` (nights without a ration),
  `wounded` (bool; **never heals** in code or spec), `frailty`, `attack`, `defence`, `hands` (`hands:{name}`: the carried
  container, with gear: weapon, tent, bedroll, pack, handcart), `pregnant`, `partner`, `parents`, `arrived`, `ate_raw`,
  `home_seen` (the house as last seen on leaving), `cared` (infants and children).
- **No position below the node.** Where someone is on a parcel is *derived*, as the engine derives it (`things.spot_of`): the
  last parcel or building worked today (`today.worked[name]`, in act order), else their home's parcel here, else the built
  ground, else the first parcel. The renderer uses this rule and nothing else. Acts that work nowhere (build, move, talk, trade,
  care) leave a person at their home.
- **Home** is derived: `w.homes(name)` (buildings their household or they claim with access, finished), `w.dwellings` (with
  beds). **Where one slept** is the night log: `log[-1].slept = {name: building name | "out"}`.
- **On a road:** stretch `clamp(days - (arrive - d) + 1, 1, days)` from the road's `a` end (`roads.position`); parties are
  travellers with the same `(road, from, to, left, arrive)`; they sleep out (gear, camp, open fire) and eat from their hands.
- **The body over a night** (night.py): sleeping place (dwelling, else a free bed one may enter, else out) → fires (`warm`) →
  food needed (housed 1.0; damaged 1.2, cold 1.5; out 1.5, cold 2.0; gear and open fires lower it) → eating (hands, then
  stores one may withdraw from, then carers' hands; without a lit fire cookable food counts raw) → hunger ±1, `missed` →
  the cold's fall (0.3 to starving when unsheltered in the cold) → starvation from 3 missed nights (certain at 6).
- **Work capacity** (`units_for`): summer 7, autumn 6, winter 5, spring 6; youth ≤ 4, elder ≤ 5; hungry −1, starving ≤ 2,
  wounded −2, late pregnancy −1. Yield ×1, 0.75, 0.5 by hunger.
- **Life:** conception at night (partners, same bed, fed), pregnancy 5 days (scaled), birth where the mother is, infant and
  child deaths by care and hunger and cold, old age. Stages at lifespan 32: infant 2, child 4, youth 6, adult 20 days.
  Infants and children are not agents (seen, never asked).
- **Death** (`p_die`): a `remains` container at the spot of death (or `in` the house, or on a road stretch) holding what they
  carried (or the killer takes it). Body: fresh, days (≤ 10), bones; rotting from 2 days unburied; burial sets `buried` (a
  grave; a sunk mound after 7 days) or a `cairn`. Bodies are never removed.
- **Signs of a person** (signs.PERSON): well fed / drawn and hungry / gaunt and unsteady; moves stiffly (wounded); bereaved;
  pregnant and showing; a baby on the hip; leading an ox; just arrived, soaked; failing (old); carrying a weapon, gear, a load.

**Drawn:** a person on their derived spot, by stage (infant carried, child small, elder stooped), with hunger, wound,
pregnancy, a baby, what they carry (weapon, load, gear) and the tool of the day's act; at their dwelling's door if they did not
work; sleepers in their house at night; travellers on their stretch. Every mark has a key in the state behind it.

## 5. Herds and game (farm.py, herds.py)

- `herds[hid]`: `node` (a node, or a road id), `parcel`, `home` (where it walks back at dusk), `pos` (stretch on a road),
  `kind` (only `cattle` in code), roles `cows`, `oxen`, `bulls`, `young` (calves never grow up), `count` (their sum; 0 = gone,
  skip), `in_milk`, `milked {day, n}`, `hungry` (nights unfed), `watched` (day herded), `herders`, `ate` (a crop trampled),
  `lost`, `strayed_in`, `with`, `pack`. **Holders** come from claims on `("herd", hid)`.
- **Movement at night** (`herds.night`): stays if herded today or a fence holds (wood 0.3/0.6, stone 0.05/0.2 by level);
  else 0-1 steps on good grass, 1-8 when hungry or drawn by a ripe crop, along `layout.path`; 0.1 a step onto a road from a
  parcel a road leaves from; tramples a crop 1% a head; home at dusk (0.8 for cows in milk). Splits over capacity (6 unherded,
  30 a herder), rejoins on the same parcel.
- **Eating:** trampled crop, then `res.grass`, then hay and straw from holders' stores; hungry from < 90% of a ration; ribs
  showing at 2 nights, a beast dies a night from 4 (a carcass). Calves with a bull when fed; milk fades; dung into `res.dung`.
- **Carcass:** `{kind: carcass, node, parcel or stretch, beast, of, holders, cause, died, hidden?, goods {meat, hide}}`; meat
  turns rotten after a day, bones after 6, gone from view at 18.
- **Game is not an entity:** `res.game = {S, K, r}` on forest parcels; hunting draws it; it regrows logistically.

**Drawn:** each head by role (cow, ox, bull, calf), on its parcel; with its herder when watched; ribs when hungry; a herd
astray off its home; on a road at its stretch. Wild animals are not drawn as beasts (they are a stock), only as signs.

## 6. Acts and their effects (verbs.py, world.py apply, farm.py, settle.py, agreements.py)

- **The day's acts** are the work step's changes, interleaved (round i runs each agent's i-th act in a keyed shuffle); the
  journal's `changes.seq` is the order. Up to 10 acts each within the units budget; travel ends one's acts.
- **Act record** `acts[]`: `{day, actor, verb, tech, for, node, site?, ...}` written by techniques (site = parcel, building or
  remains), make (no site; the event's `about` is the building), build (no site; the event's `about`), thefts, gives (`to`,
  `item`, `qty`), accept, drive (site). Many verbs write none (move, travel, attack, guard, watch, teach, sleep, host, grant,
  claim, join, set, fire, try, rest): their intents are in `today` and the night log.
- **Primitives** (`World.apply`, journaled with cause): `transfer`, `create`, `destroy`, `draw`, `add_res`, `set_res`, `wear`,
  `set`, `raise`, `claim`, `end_claim`, `new_thing`, `set_thing`, `depart`, `arrive`, `transit`, `harm`, `die`, `admit`,
  `leave`, `found`, `office`, `partner`, `born`, `learn`, `offer`, `close_offer`, `agree`, `leg`, `close_agreement`, `traces`.
- **Technique → place → state → trace** (data.py TECHNIQUES, one handler `_technique`; every use appends the site to
  `today.worked`, wears the tool, emits a `work` event about the site):

  | Technique | Where | Changes | What is left to see |
  |---|---|---|---|
  | forage | forest, meadow, pasture, scrub | `res.plants` | picked over |
  | hunt | forest | `res.game` (chance) | weapon wear; tracks thinning |
  | fell | forest | `res.wood` → timber, `res.dead` += brash | stumps, brash; a wood no longer |
  | firewood, cut | forest, scrub | `res.dead`, `res.young` | |
  | mine | rock | `res.seam` → ore | the seam worked out |
  | quarry | rock | stone (no draw) | only the event |
  | hay, dung | pasture, meadow (field for dung) | `res.grass`, `res.dung` | mown, grazed bare |
  | clear | meadow, pasture, scrub | `parcel.clearing` → cover becomes field | the cover changes |
  | hoe, plough | field | `parcel.broken` (+ stone) | dug over |
  | sow | field | `crop {kind, sown, ripe_day, window, area, area_left, left, ...}` | sown share `area/size` |
  | weed, manure | field | `crop.weeded`, `fertility` | |
  | reap | field (ripe) | `draw crop`: `area_left` falls | reaped share `1 - area_left/area`; stubble when the crop ends |
  | ditch, terrace | field | `parcel.works {done, ...}` | half made, made |
  | fence, wall, gate | pasture, meadow, field, scrub | `parcel.fence {kind, level, built, gate}` | fence, gaps, gate open |
  | herd, milk, slaughter, drive | where the herd is | herd `watched`, `milked`, roles, `parcel` | herder by the herd |
  | repair | a building | `condition` +1 | fresh timber |
  | bury | a body's spot | `buried`, `cairn` | grave, cairn |
  | make | a fitting's building (or a forest: charcoal) | goods created and destroyed | grinding, smoke, hammering |
  | build | built ground or scrub (a camp anywhere dry) | `raise`, `unfinished.units_left`, fittings | a frame, then a building |

- **Talk:** `say` (to everyone at the node or a building's users; event `speech` without the words), `tell` (private, no event),
  `explain`; offers (`offers[]`, no event), accept (`agreements[]`, event `trade`), settlement of legs (cause verb `settle`).
- **Conflict, all settled at night:** attacks on a person (kill only when the aim is hurt; wound takes the food carried;
  repelled), raids on a building (stone ×2, barred ×1.5; half the food store), fuse calls (defend, flee, alarm, hand over),
  thefts seen or found missing at settle; outcomes in `log[-1].fights` and events `death`, `fight`, `raid`, `alarm`, `theft`,
  `loss`, `threat` (when squaring up, by day).
- **Events** `{id, day, place, kind, actor, target, about, text, salience, tags, sense, concerns, tech?, dawn?}`; cleared at
  dawn in the state, kept in the journal.

**Drawn:** within a day, the acts in journal order, each at its site with its tool, and its change on the land as it happens
(the reaped share grows strip by strip, a tree falls, goods move from a field to hands to a store); for the day as a whole, the
end state and a mark for each event at its extent (a parcel, a building, the whole place). Speech as a bubble from the speaker
to its hearers, never with words the event does not carry (the words are in the hearers' minds and the journal's responses).
## 7. Senses and perception (perceive.py, things.py, signs.py, environment.py; information/*.md)

### The day
dawn (incidents, arrivals, dawn notices) → decide (prompts) → talk waves (speech into `mind.today.heard`) → work (acts; each
appends its parcel or building to `today.worked[name]`) → settle → night (departures, roads, raid detection, `N.night`, then
**the evening's noticing** `PC.evening`, then `close_day`) → memory (stretch memories; `perception.jsonl` written).

### Facts
Every candidate fact at a node, built once per evening: `{id, about: [person:|building:|parcel:|herd:|thing:|sky], sense,
text, salience, tags, concerns, spot|at: {node, parcel, own, inside, everyone}, ...}`. Sources:
- **ambient** lines of each cover (COVERS.ambient): never noticed, only when one attends to "the place";
- **signs** regenerated each evening from the state (signs.py tables CROP, FIELD, PASTURE, HERD, TRAMPLED, ASTRAY, EMPTY, FENCE,
  WAY, CARCASS, SKY, WILD, BUILDING, PERSON, THING): a sign lasts exactly as long as its condition holds. Only **traces** on
  roads are stored objects (`w.s["traces"]`: tracks 3 days, ashes 10, ruts 60);
- **things** at a spot (piles, remains, carcasses);
- **events** at the node, by extent (EVENT_EXTENT): node-wide (death, fire, alarm, fight, raid, arrive, depart, ...: everyone),
  building (store, put, left, make, host, build, birth: those inside), else the parcel. Routine events (work, make, store,
  take, give, trade, teach, build) are never *noticed*, though they set presence and teach by sight.

### The noticing rule (things.py:171-252)
`p = salience × knack × min(1, own × visibility(node, parcel, sense) × presence(name, parcel, own) × attention × eye)`.

- **Presence** of an observer on a parcel, first match: worked there (by what the technique draws: game 1.0, plants 0.7, herd
  0.5, work 0.5); its spot today 0.5; a home parcel 0.3; passed through on the shortest way from where it slept (0.3); next
  door to where it worked (0.1, things of own ≥ 0.5); elsewhere at the node 0.05 (own ≥ 0.8).
- **Visibility** = cover base (sight: forest 0.35, built 0.7, scrub and rock 0.5, open 1.0; sound: forest 0.7, scrub and rock
  0.9, else 1.0) × the land's state (felled wood opens to ≥ 0.8; a high grain crop ×0.5; smoke ×0.7) × weather (WEATHER: fog
  sight 0.3; gale sound 0.5; ...) × loudness masking.
- **Attention** ×3 on the parcel attended, ×5 if also worked there. **Eye**: none, ordinary, keen (×0.5, 1, 3 on things).
- Selection: things concerning one are always seen; the rest are drawn with `rng("notice", day, name)`, ranked, top 5 kept
  (+2 when attending the place); attending a subject shows up to 9 facts about it without a draw.
- Speech is not noticed: `say` reaches everyone acting at the node (or with access, in a building); `tell` the one told.
- Travellers: road notices each night (signs ROAD, THING, TRACE, TRAVELLER) into `transit.notices`, shown on arrival.

### What one knows
`mind[name]`: `days`, `beliefs{subject: {day, lines}}`, `places{node: ...}`, `ways`, `landmarks`, `things{cid: {text, close,
day, how, node, parcel}}`, `beasts`, `land{"pid|what": {day, state, how}}`, `kin`, `today{dawn, notice, attended, concerned,
glimpse, felt, learned, heard}`, `log`. `know[name][tech] = {level: aware|rough|capable|known, skill, ...}`. While at a node an
agent is shown every parcel and building in full (the static layout is always known there); only signs and events go through
noticing.

### For the picture of "what X saw on day d"
- From the journal: the `d{d}.memory` checkpoint (`mind`, `today.worked`, events), `perception.jsonl` (fact ids noticed,
  attended, concerned; the facts themselves), `context(run, "d{d}.decide.X.1")` (the prompt).
- **Computed by the engine's own Python, never re-implemented in JS:** presence per parcel and why, visibility per parcel and
  sense, eye, attention; each fact's chance against whether it was noticed. c2viz's `perceived.py` rebuilds the `World` from the
  checkpoint and calls `things.presence`, `environment.visibility`, `layout.passed`, `layout.next_door` (the shortest-way tie
  break uses the engine's keyed Python rng, so only Python reproduces it).
- Drawn as: a presence wash over the parcels (worked / passed / next door / elsewhere), the facts placed on their spot
  (noticed bright, missed dim), speech heard as lines from the speaker.

## 8. The framework, from the general model up

Two halves, so that every rule stays in the engine:

1. **The model (Python: `touch.py` the only file that imports the engine, `source.py`, `extract.py`, `timeline.py`, `model.py`)** reads a run's journal, rebuilds the `World` from each day's `d{d}.memory` checkpoint
   (`World(spec)`, then `w.s = checkpoint`), and calls the engine's own functions for everything computed: `calendar`, `cold`,
   `environment.weather / snow_lying / felled / smoky / crop_high / visibility`, `things.spot_of / body_state / rotting /
   carcass_fresh / at_node`, `roads.position / challenge`, `layout.passed / next_door`, `farm.soil_word`, `w.homes`,
   `w.claims_on`. It writes `viz.json`: the engine's tables (COVERS, CROPS, FITTINGS, BLUEPRINTS, FENCES, WEATHER, LAYOUT.seen,
   THINGS, TERRAIN, LANDMARKS, and the spec's space table until the engine has one) and one record a day in the engine's terms.
   Every value is one of: **state** (read), **engine** (an engine function's result) or **spec** (the spec's end-state model,
   derived until built: rooms, footprints, ground in spaces). None is a guess.
2. **The renderer (JS, `c2viz/js/`, one module a concern; README "How it is built")** only draws that record, in layers, each depending on the ones before:
   1. **places**: the node graph (roads, days) and each node's ground plan from its parcels' size and `adj` (presentation:
      the plan's geometry, named in §9);
   2. **land**: each parcel by cover and its stocks (S/K), crops by stage and share, works, fences, clearing; the weather and
      snow over all;
   3. **structures**: buildings from rooms and fittings at the space scale, on the parcel's ground (used and free); things
      lying; road ends from their parcels and sides;
   4. **beings**: people at their spot, herds by role on their parcel, travellers on their stretch;
   5. **the day's acts and events**: tools in hand at the site; marks by extent; later, the acts in journal order;
   6. **senses** (later): one agent's presence, visibility and what it noticed.
   Each layer reads only the day's record and the tables, never invents a rule.

## 9. Presentation choices (named, deterministic, never read back as fact)

- **The ground plan:** a parcel's area is its size × 2,600 close-up pixels (one scale for all covers, as the engine's units
  are); neighbours (`adj`) share a border, non-neighbours are kept apart with wild ground between; `side` pulls a parcel that
  way; fields are squared off along their strips; lakes, woods, scrub, rock and grass have uneven outlines (lobes by angle,
  per parcel), never a circle. Each parcel's ground is fitted to its size in damped rounds (full steps made neighbours trade
  ground back and forth, so a small parcel could end with none: generated worlds lost their built ground); every parcel of twin
  bays and w1 is within 7% of its size. A chain of water parcels is drawn as one river through them to the map's
  edges. The wild country around a place is drawn by the place's character; it is not state.
- **The space** (spec: about 5 m²) is drawn as 54 px² close up: built ground at its 24 spaces a unit would then be half covered
  by building when full, leaving lanes and yards.
- **Where in a parcel** a building stands (its lot, spread through the parcel, kept from the day it first stands), a person
  stands (around the parcel the engine says they are on), a beast grazes.
- **Buildings' looks:** walls and roofing follow the structure (wattle: daub on hazel under thatch; timber: an oak frame on a stone
  footing under thatch or shingles; stone: coursed rubble under stone slates, sometimes thatch); rooms set the boxes; storeys
  only in stone; state from condition, unfinished, new, door; fittings as they show outside. The roof's form (gabled, hipped, a
  gable to the front) and the roofing where the structure allows a choice are presentation: each village leans to one, each
  house varies, by hash.
- **Villages:** a green with a well in the middle of the built ground, every road laid from it as §13 says; houses placed with
  their doors a few paces off a road, near the green, clear of roads and green; a house the built ground cannot hold stands on
  open ground beside it (and says so).
- **Terraces:** the region's landscape height is cut into levels (the site's terraces: a lit lip, a cliff face down to the south,
  dark side edges, each level its own green), with a slow undulation under everything so a world that says little still has a
  few levels; each place stands level on its own ground; woods are masses of a slow noise over the landscape's forest; roads
  ramp over cliff faces and are edged. A place close up stands in the same landscape, sampled from the region's.
- **Roads' ways:** inside a place, laid as §13 says; between places on a world made by hand, a curve through a few waypoints set
  off to either side of the straight line between the two places' exits (deterministic per road); on the region's map each day's
  stretch, its landmarks and any river at a ford or bridge sit on that way.
- **Height** (a word in the engine) as terraces and cliff faces: a parcel above its neighbours to the south shows a face.
- **The region's map is a schematic at a fixed scale, explored by panning:** each place's plan at half its close-up scale (its
  houses drawn half as large again so a village stands out), roads about 60 pixels a day of travel beyond the two places' land,
  places pulled together along their roads and pushed apart until their land clears. A larger world is a larger map, not a
  smaller drawing.
- **The landscape between places** is built from what the engine says, and only that: a place stands at its parcels' height
  (0 to 3, or 4) or, where a world sets no heights, at a height from its rock and scrub and its name (a crag, a tor, a pass, a
  fell: hills; a moor; a mere, a fen, a carr: wet); an upland place is ringed by peaks, clear of its roads; each day's stretch
  of road stands at its terrain's height and carries its terrain (TERRAIN: woodland grows forest, marsh is wet, a river valley
  is low, hills and mountain are high); a pass is a ridge of peaks with a saddle where the road goes over; narrows are rocks by
  the road; a hollow a dip; a ford or a bridge is a river crossing the road, running from a short way above it down towards the
  nearest water (a place's water, a marsh, the map's edge). Between these the land eases from one to the next with some noise;
  its kind follows from its height and wetness (low ground, slopes, hills, mountain with snow on the heights and in winter,
  marsh with pools and reeds), its colour is the places' characters blended by nearness, and it is shaded by its relief.
  Worlds that say little (region_s1: every road farmland, every height 1) get a landscape from little: mostly the names.
  **A generated world is not drawn this way:** its landscape is the generator's ground truth (§12).

## 10. Audit of the first renderer (before this model), fixed in the rebuild

- Reaped share was read from `crop.left` (yield): it is `1 - area_left/area`. A field was drawn wholly sown: the sown share is
  `area/size`. Stages were invented: the engine's are dug, new sown, green, high, ripe, rotting, blighted, killed, reaped,
  stubble.
- Woods thinned against day 0: they are S/K of `res.wood`, felled below 0.3, scrub below 0.4.
- Sheep, goats and pigs were drawn: the engine has cattle only, as cows, oxen, bulls and calves.
- Buildings were sized from `size` (beds): they are drawn from rooms (spec), with today's buildings' rooms derived.
- Lots were for built ground only: scrub has 4 a unit.
- People were placed by the act's `site` or the house: the engine's rule is `spot_of`; sleeping from the night log.
- Weather was not drawn; snow only by season: it is `environment.weather` and `snow_lying`.
- Roads left from the first parcel and toward a direction from layout.py: they leave from their ends' parcels on their sides,
  and hidden ends are faint by `worn`.

## 11. A day as it happened

- **What the engine has:** the journal's changes for the work step, in order, each with its cause (actor, verb, for); the act
  record (verb, technique, site); and since D4-62 each person's **route**, kept in the day's record (`today.route`): parcels in
  order from where they slept, through each parcel of their acts in turn (each leg a shortest way, ties by a keyed draw), to their
  bed or the road's end. Moving inside a place still takes no time (D2-114; movement inside a node is open "for later"), and
  there is no clock inside a day.
- **The model** (`model.timeline`): the world from the checkpoint just before the work step, then each act's changes replayed
  through `World.apply` (changes made inside another primitive are replayed with it), with the parcels, buildings, herds, things
  and hands each act changed; the route; the talk step's speech.
- **Playing the day** ("the day") goes on into the next day when one ends, and on to the last; in the site it waits for a day still being built.
- **Presentation choices:** an act starts where the actor's earlier acts' units end, against the units they had that day
  (`World.units_for`), and ends after its own units; the walk along the route to its site takes the first part of the act's time
  (at most 0.45 of it, 0.03 of the day a parcel); the way home after the last act 0.1 of the day; talk before work, dusk from 0.9,
  night after 1 (the night's outcomes: beds from the night log, deaths, what was eaten). Each act's change lands when it ends.
- **The work in two frames** (sprites.js POSES): a person at an act alternates two poses of its tool, about three a second at the
  preview's pace, each person on their own phase: the stroke drawn back, then landing with what it throws up (chips, cut stalks, a
  clod, sparks, flung seed, a ripple). Which tool is the engine's (the act's technique, vocab.js TECH_TOOL); the stroke is a
  presentation choice. The end of a day shows the first frame.
- **The hour by its light** (relief.js sunAt, dayLight, dayGrade; Zach, 7 Dec, O-9): a presentation choice, as the hour is. The
  light keeps its direction (north-west, so hills read as hills) and changes its character: the sun's height runs from dawn
  (t = −0.15) through noon to sunset (t = 1) as sin^1.6, its noon height by the season (summer 1, spring and autumn 0.65, winter
  0.35); a low sun strengthens the slope light on the bare ground (up to 1.7 × the map's) with warm lit sides and cool shade, a high
  sun flattens it (a summer noon at 0.6 ×) and whitens the whole picture a little; a low sun gilds everything (redder after noon).
  The weather counts: clear sun fully, gale 0.6, rain 0.3, snow 0.2, heavy rain 0.15, fog 0.1, a storm a third of that. Only on
  ground the land drew that nothing stands on (buildings, trees, roads and yards take only the colour); a hand-made world, with no
  slope light, only the colour. Dusk and night as before. Each frame works straight on the painter's buffer (about 15 ms).

## 12. A generated world's ground truth (cybertron2/landgen; c2viz/ground.py, js/ground.js)

A world made by the landscape generator (D2-173 to D2-188; docs/cybertron2/proposals/generator_stage1.md) is compressed from a
mesh of cells: the parcels and roads of the world file are pieces of it, and the cells are kept beside the world file
(`<world>.cells.npz`, with `<world>.report.json`). They are the land under the graph, so the region's map is drawn from them,
not derived from the graph's words as in §9.

**What is read (ground truth):** each cell's height, sea, lake, spring, river class, wetness, terrain (the generator's 16) and
natural cover, and which parcel it is; each place's site (the report). **What is recovered by the generator's own rule:** each
road's cells (landgen.roads: hours by cover and slope, fords, least-cost paths, from the end it was routed from), which the
generator does not save (engine_gaps G-32), checked against the parcels the world file says each road leaves by; rivers as lines
down each river cell's flow (its accumulated flow). **Where the cells come from:** `--land`, beside the run, or beside the world
file in cybertron2/specs by its name; cells holding fewer than half the run's parcels are refused. A run keeps its world's cells
from its start (`land.npz`, `land.report.json`: engine/run.py keep_land, D2-208; carried by the exchange when published), so the
land a run was played on is the land drawn. A world with no cells beside it has them remade by its generating script at the
commit that made it (`python -m c2viz.land remake`); a world edited after it was generated may not match them exactly (below).

**Each parcel is its own cells.** The cells' `place` layer names each cell's parcel. A world file edited after generation (a
parcel resized, added, or its cover changed) can differ from its cells, so the parcels are fitted to the world file's sizes
(ground.fit): a parcel with more cells than its size keeps those nearest its middle; one with fewer takes free cells beside its
own and its neighbours', water parcels only on wet or river cells, dry ones only on dry; a parcel with no cells starts beside its
neighbours. Each fitted parcel is listed (`land.fit`, and `c2viz.land check` prints them), never hidden. A cover changed after
generation is not seen by the fit: the parcel is drawn with the world file's cover on cells the generator gave another.

**Presentation choices:**
- **Scale:** 4 px per cell. A cell is 150 m, so a 50 km window is a 1336 px map, and a larger window is a larger map.
- **North is up.** The generator's y is northing.
- **Heights** become the renderer's terraces at 700 m per unit of height, a step about every 105 m.
- **Colour leans on the generator's own picture** (landgen/picture.py, ecology.ECOSYSTEMS; carried in `land.colours`, read
  through touch.land_colours), halfway: each cell's colour is halfway between c2viz's own (palette.js ECO_TINT, TERRAIN_TINT) and
  the generator's, so ecosystems stay distinct in c2viz's greens; deeper in a wood darker (×0.85 interior, ×0.7 core). Parcels close
  up take 40% of their cell's colour.
- **Light is each pixel's own slope** (js/relief.js): the cells' heights joined smoothly (Catmull-Rom, not blended flat between
  cells), plus a roughness drawn from gradient noise in five wavelengths (600 m to 8 m, each as (λ/600)^1.3 of the ground's amount),
  the amount by ecosystem or terrain (rock 9 m, hill pasture 6 m, heath 3.5 m, moor 2.5 m, grassland 2.5 m, floodplain 0.8 m, fen
  0.5 m, water none); no wavelength finer than 2.5 pixels, so the region's map (37.5 m a pixel) shows only the broader ones and the
  close-up (about 3 m a pixel) all. Each pixel is lit from the north-west by 6 × its slope (the generator's picture uses 12 a cell),
  within ±0.22, close up at 0.65 of that; the dark side at three quarters of the light side so it reads as slopes, not shadows.
  Parcels are lit too; trees keep their own leaves and take 40% of the light. The roughness is the drawing's: the cells hold nothing
  finer than 150 m.
- **The wild ground's own detail** (land.js groundDetail, by relief.js DETAIL_OF): hill pasture has bracken in soft-edged patches
  of fronds (green in summer, rust in autumn) and stones with a shadow below; rock, scree; heath, gorse clumps (in flower in spring
  and summer) and bare sand; moor, peat hags and a few stones; scrub, bushes; wet grassland and floodplain, rush clumps; grassland,
  tussocks, with chalk scars on chalk and flowers in a hay meadow in spring and summer; broad swards over all. On the region's map
  only what shows at 37.5 m a pixel (bracken, gorse and scrub as patches, stones). All a presentation choice, deterministic by noise.
  (Compared on eight generated worlds, 6 Dec, W-113: a full match to the generator's picture read as pale and shadowed; a middle
  ground as flat colour with blurred light; this is the third.)
- **The wild land's look** comes from its terrain: rock is mountain, with mountain also above about 440 m; hills and upland
  pasture are hill; fen and saltmarsh are wet; sandy heath and moor are heath. Its colour comes from the terrain too
  (palette.js TERRAIN_TINT), and woods stand where the cover is forest.
- **Shores** are open water's share between cells, broken by noise, at both scales.
- **Places are drawn on their own cells, at the land's true scale.** Close up, a cell is 51 px (one size unit is 2600 px², so a
  cell holds its size); each pixel belongs to the nearest cell point, the points jittered by the generator's own `jx`, `jy` and
  broken by noise, so a parcel's edge follows its cells without their squares. On the region's map the place is drawn at the same
  cells (4 px a cell), so the two scales are one land. Each pixel's ground (terrain, colour, wetness, wood) is its own cell's,
  heights and wetness blended between cells. A place's rivers are the region's river lines through its cells, not drawn again.
  Such a river claims its own ground (geom.js cellPlan, O-10): its line runs through its cells' points but clips the corners of the
  parcels beside it, whose cells are not the river's (the world file gives none of them a river). Those pixels, under the water
  and 1.5 px of bank, go to the river, and a piece of such a parcel the line cuts off from the rest goes to the open ground beside
  it, so a field ends at the bank and never reaches across (Zach, 7 Dec: "the fields weirdly overlapping the river and it just
  disappearing under it"). A parcel that owns river cells (a fen with its brook) keeps its ground and the river runs through it.
  On a hand-made plan a river keeps out of fields, built ground and rock it does not cross (land.js). No building stands on
  water or within 2 px of a river's line, in its parcel or beside it (village.js).
- **The land's scale close up** (geom.js LAND_ZOOM; Zach, 7 Dec, Q-115: "I'd do 1.5x"): a generated world's cell is 76 px close up
  (1.5 × the 51 px a unit of size has in a derived plan; about 2 m a pixel). The sprites keep their own size (a house still
  about 120 m long, a person 20 m tall: they read, they are not to scale), so the ground the engine gives a village holds its
  buildings: at 1 × (3 m a pixel) 2 or 3 of every 4 or 5 stood beside their built parcel, at 1.5 × none on the moor world or
  Eelmouth. Rivers keep their width in metres and the parcels' edges their wander; the wild ground's marks (stones, tussocks,
  bracken, gorse) keep their size on screen, as symbols sized to read (land.js, LZ). Cost on the moor world: a page's load 12.6 s
  to 16 s, a place 1.3 s to 3.3 s, a frame of the day 30 ms to 69 ms. The page's `landzoom` (1 to 3) overrides it, for comparing.
  A world with no cells (made by hand) is drawn as in §9, at the region's one scale.
- **Roads** are a curve through their cells, from each end's exit of the place's drawing. Each day's stretch is marked where
  the generator's hours divide it.
- **Close up, a place stands in the same ground**, sampled from the region's: its sea and lakes, terrain and colour, and its
  shores broken at that scale.

- **Ecosystems** (newer cells, D2-191): each cell's ecosystem sets its colour (the generator's, above; palette.js ECO_TINT only for cells packed before it), its look (vocab.js ECO_KIND:
  heath and moor, bog, fen, reedbed and saltmarsh wet, bare rock, hill pasture) and its wood's trees (ECO_TREE: oak-ash, beech,
  alder carr as willow, birch and pine, upland oak); a wood's depth thins its edge and darkens its core. Older cells fall back to
  the terrain.
- **Snow** on the wild land by the generator's year's mean temperature and the season: below 6 °C in winter, below 2 °C in spring
  and autumn, never in summer short of permanent snow. Heather is purple only in flower (late summer, early autumn).
- **A place's ground** is levelled and cleared only under its drawing and a few pixels round it, not in a circle.
- **Rivers:** a river parcel lies on the generator's own river through its cells: the parcel is pulled onto that river in the
  plan, runs along it, and its course is that river in the plan's pixels. So the parcel, its course and the region's river are
  one line, and it reaches the region's river with no gap. A place is moved off open water by an estimate of its land's size,
  made before its plan is laid, so the plan and the region agree on where it stands.

A world made by hand has no cells and is drawn as in §9, but a place's own river goes on beyond its drawing on the region's
map: from where it leaves the plan, on its heading, bending towards the nearest water ahead (another place's water, a marsh, a
river already traced) or to the map's edge.

**What is the generator's, not the drawing's:**
- **Deep forest's edge is a circle:** woodland farther than `deep_forest_km` (12 km) from every settlement; its edge on twin
  bays lies 12.28 ± 0.65 km from the nearest village.
- **Hills, basins, lakes and fens are radial bumps** (`macro._bump`), bent by a warp of 3.5% of the window. So hills are
  near-round domes, the pasture on them traces a circle, and lakes filling them are round.

These are drawn as they are (engine_gaps G-34).

## 13. Roads, laid in steps so both scales agree (region.js roadOut, village.js)

The engine says which places a road joins, how many days it is, and the parcel it leaves each place by (`roads.ends`); a generated
world also has its cells. Everything else is presentation, laid in this order so the region's map and the close up are one drawing:

1. **Where each place stands** on the region's map (region.js `regionPos`: a generated world's sites; else laid out by its roads).
2. **Where each road leaves a place** (`roadOut`), one answer for both scales:
   - its heading is where its own cells cross the edge of the place's drawing (a generated world), else towards the other place;
   - its exit is where that heading meets the edge of the place's plan.
3. **Its way inside the place** (village.js) is the cheapest way over the plan:
   - it runs from the green (a place with no green: its open ground; a hidden way: its own parcel), through the parcel it leaves
     by (by water: along that water's shore), to its exit;
   - going is cheap on the green, on built ground and open grass, and along parcels' edges (hedges, field margins, the edges of
     woods); it is dear across a crop, through a wood, over rock; a river is crossed where it is narrowest; open water (a lake,
     a mere, the sea) is gone round;
   - roads are laid one after another (open ways before hidden ones, tracks first, shorter first), and each makes its own
     ground cheap for the next, so later roads join earlier ones at junctions instead of running beside or across them;
   - on a generated world each step also costs its climb: the square of its grade over 1.5% (most ground by a village is gentler
     than 4%), on heights from relief.js down to knolls of 24 m, so a way keeps along a hillside, bends round a rise and winds
     up a steep one, instead of running straight over them (Zach, 7 Dec: "make their paths depend somewhat on elevation").
4. **The way smoothed** (every third point, corners cut three times), and drawn only where it does not share another road's ground.
5. **On the region's map**, the place's roads are those same lines at the region's scale. The road between places goes on from
   the same exit, along its cells (a generated world) or its curve (a world made by hand). On a generated world its line is
   found again within three cells of its cells (ground.js contourWay): the generator's route is kept (its cells, 150 m apart,
   give straight runs and corners), and the line within them climbs dearly (the square of its grade over 2%, on heights down to
   rises of 200 m), keeps near the cells, and crosses water where they do, drawn as a curve through every fourth pixel.

Checked on every place of twin bays and w1:
- every exit is the same point at both scales;
- no road crosses open water, except a few points where Wealdmere's two roads skirt the mere they leave by;
- a few points cut a field's corner where a road must leave by that field.

## 14. Weather by place (D4-109, D4-110, D4-111; climate.py)

**What is read:**
- **Each place's own weather, every day** (D4-111): its label, cold, wet and lying snow.
- **With the weather scheduler,** each place also has its values (`climate.env`): temperature, the night's low, rain in mm, wind in
  m/s, fog, how near a storm passed, and frost. Also whether a storm reaches it tomorrow (`storm_coming`).
- **For the region:** the day's weather type, the era, any shock, and the storms still crossing it, with their place on the
  scheduler's own plane of the places (km, from road distances; `climate_layout`).

**Presentation choices:**
- **A place close up** draws its own weather:
  - rain as dense as its mm (12 mm a heavy day), slanted by its wind;
  - snow drifting, gale streaks, fog;
  - rime on a frost morning;
  - the sky darkened by how near a storm passed.
- **The region's map** draws one field, each place's values weighted by nearness to it. This is a soft edge, as the scheduler's own
  fields are alike between near places. Each weight is taken against the nearest place, so far ground keeps its nearest's and
  nothing jumps.
  - Rain's darkening follows the mm, storm darkening and rime ramp with their share, and lying snow follows its share with a ragged
    edge, so no threshold draws a straight line between two places.
  - A streak is rain or snow by the places' weighted vote.
- **Storms still crossing** are dark masses on the region's map. The scheduler's plane is laid onto the map by the similarity
  (scale, rotation, maybe a mirror) that best fits its places to where the map has them. Most storms cross a region within a day,
  so they show as the places they darkened, not as a mass.
- **Clouds as a streaming field** (land.js `skyOver`): layered noise, warped and stretched along the wind. Each point's share of
  sky that is cloud comes from its values, never a label:
  - a few wisps on a clear day;
  - more with more rain;
  - a little more in a strong wind;
  - more where a storm passes, with dense cores and now and then lightning.

  The noise is turned to ranks, so a cover of 0.2 is a fifth of the sky. Cover is kept low (at most 0.3), and even the thickest
  cloud lets the land show through, so what goes on under a storm stays visible (Zach, 8 Nov). Cloud is white where thin, grey as
  the place is wetter, dark in a storm, lit on its upwind edge, and casts its shadow to the south-east. Fog lies in soft banks,
  thicker in the low ground. The even tint under it all is light.
- **A place a storm reaches tomorrow** has a dark cloud by its name.
- **On hover,** each place's weather in words and values. The day's type and era are on the page.

## 15. The wild layer (D2-199; 37.2's `ecology` branch, the `wild` pack)

**What the engine holds** (`s["wild"]`, only with the pack):
- **The land summary:** the generator's areas, a home area for each village, a ring around it and coarse wild areas beyond, each
  with its place (km), size and cover.
- **Each kind's density in each area:** the kinds are RESOURCES rows with renewal "population": red and roe deer, wild boar,
  hare, woodpigeon, rats, wildfowl, eel, voles and mice, owls, fox, wolf, raven, brown bear.
- **Groups near people:** whole-counted kinds (red deer, boar) condensed at a village. A group goes from its home in the wood,
  to the edge of the field it means to raid, to the raid, and may be turned back.
- **Traces** on parcels, kept three days: rooting at the edge, a raid, a turn back.
- **Watches** kept over fields, and the night's take of crops and stores.

**What is read:** each day's head count per kind and area (density × km², in the engine's area order), the groups, traces,
watches and the night's raids and takes (extract `wild_day`); the areas (`wild_areas`); each kind's registry row (tables `wild`).
Without the pack, or on an engine before it, nothing is read and nothing is drawn.

**Presentation choices:**
- **The region's map:**
  - each ring and wild area's kinds, as many sprites as their count (a head a sprite for a dozen deer, eight boar, two wolves, one
    bear; a flock for hundreds of pigeons; capped per area);
  - placed on the ground nearest the area's own point where that ground suits the kind's habitat row: wood, shrub, open, heath,
    wet, water for fowl;
  - the larger beasts drawn whole, the small ones as marks.
- **Close up:**
  - the village's own area's kinds (hares, pigeons on the corn, rats at the houses, roe, a fox), as many as each parcel's share of
    the area's ground, on parcels that suit them;
  - a group on its way stands in the wood at the field's edge (the engine's own edge rule);
  - traces on the ground, fading over their three days; a watch fire.
- **The day as it happened:** the group is in the corn by night when it raided, or at the edge when it was turned back.
- **Not drawn:** eels and voles (too small or under water). Each beast has two frames, head up and head down (grazing).


## 16. Water, gear and making (D2-229 waters; wild.river; buildings.LEVELS; process.py lots; W-113)

**What the engine holds:**
- **Water bodies** (`s["waters"]`): a reach, lake or pond, its parcels and one resident fish stock (S/K) for the body.
- **The river's year at each place** (`s["wild"]["river"][node]`): its flow (and the flow before), ice, and for each run (eel,
  salmon) what passed, its band (thin to thick), what each gear took, and what a weir turned.
- **Ice by parcel** (wild/water.py `ice`): open, at the edges, or over; and each water parcel's type (big river, stream, lake, pond).
- **Buildings' level** (5 sound to 0 ruined, buildings.LEVELS) with its word; **monuments** (weir, cairn, standing stone, carved
  post) with their tier; a **weir** in sections, each of its material, with or without a stone footing, at its own level, its gap
  open or shut, and its crew.
- **Gear set** in the land or the water (containers of kind `set`): snare, trap in water, gill net, set line; who set it, the crew,
  the day, what it holds, and the weir it is set at.
- **Lots** in making (process.py): what hangs or waits in a building (smoking, salting, drying), its process, item, weight, nights
  and whether it is done; a store's goods by item.
- **People's livelihood** (their own words for their work) and the day's tiredness (units).

**What is read:** all of the above, a day at a time (extract `waters_day`, `building_day`, `thing_day`, `person_day`, `parcel_day`;
SCHEMA.md version 4). Without waters, nothing is drawn of them.

**Presentation choices:**
- **Where a weir stands:** across the river where it runs through the weir's parcel, nearest the parcel's middle (the engine holds
  the parcel, not the spot); with no river in the parcel, across its middle, east to west. Its length is the river's width and a
  few pixels into each bank.
- **A weir's look:** two courses of hurdles across the water, section by section in its material (timber, wattle, stone), a stone
  footing grey on the downstream side, a stake through every third length; lengths gone by its level (a third at gappy, half at
  failing, every other at ruined); its gap a break in the middle when open; white water below it. On the region's map, a hatch.
- **Gear at a weir** stands along it on its downstream side, seven a row; other gear in the water is spread evenly along its
  parcel's river, on the banks in turn, or over its water where there is no river. Each method has its own mark (a wicker trap with
  a stake, a red-floated net between two stakes, a staked line, a snare); a trap that holds something shows a pale fish.
- **The water's life:** rings of fish rising, as many as the body's stock (S/K × 5), more while a run passes; dark backs moving
  upstream along the course while a run passes, more in a thick band; ice as a pale rim (edges) or a sheet (over); a spate's
  brown tint when the flow is in flood.
- **The wet and rough covers** (data.COVERS): a fen green with pools by its shallows, reeds between and willow by its willow stock;
  a brine spring on a fen with brine; a saltmarsh's creeks and, by its salt, white crusts in summer; heath and moor in heather,
  purple only in flower.
- **Monuments** have their own small shapes (a cairn's stones, an upright stone, a carved post); a monument has no yard and is not
  a house.
- **Labels** say a weir's sections, gap and crew; a building's level word, lots, goods and vermin; a person's livelihood and
  tiredness; a water parcel's body, fish and the river's year.

**Not drawn:** the fish themselves under the surface (only rising and runs), a set line's hooks, the order of lots on a rack.
