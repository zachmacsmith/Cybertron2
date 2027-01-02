---
id: docs/cybertron2/spec/world/generation.md
kind: spec
updated: "2027-01-02"
---
# Generating a landscape

*spec · `docs/cybertron2/spec/world/generation.md` · area [[world - generation|world/generation]]*

> When a landscape is generated, it is generated physical-first: elevation, moisture, rivers by drainage, then kinds of land from the terrain, then settlement. Every layer can be set by hand instead.


## Summary

When a landscape is generated, it is generated physical-first: elevation, moisture, rivers by drainage, then kinds of land from the
terrain, then settlement. Every layer can be set by hand instead.

## Decided

- [[D4-22 The landscape is generated physical-first|D4-22]]: the landscape is generated physical-first (elevation, moisture, rivers by drainage, kinds from terrain), every layer
  overridable by hand.
- [[D2-208 The world keeps the land it runs on|D2-208]]: the world keeps the land it runs on: the generated land at its full grain (the cells and every field made of them)
  goes with the world, into each run's record and its publication; the engine loads it, keeps the run's changes to it on top, and
  a run is reproduced from what it kept, never by regenerating.
- [[DV-5 The generator is rebuilt now, lean|DV-5]]: The generator is rebuilt now, lean: the same statement gives the same world in any process; a generated world is kept as a directory (manifest with hashes and provenance, the statement, the land whole, the report, a creation record, and an attempts log of every seed tried and why it was kept or refused); the statement is validated and unknown keys refused; stages run forward. New worlds are judged by their checks, range reports across seeds and reading them, not by byte-identity with the old generator's worlds; old runs keep the worlds they ran on.
- [[DV-7 The built world is split into one layer file per generator stage|DV-7]], [[DV-10 A4b (one layer file per stage, a runner that starts from any stage)…|DV-10]]: A built world holds one layer a stage (land, places, holdings, people, work, minds; by [[DV-13 The society is made in two stages|DV-13]], [[DV-14 After work, a last stage, minds, writes what each person knows of the…|DV-14]]), each the stage's output as data; a stage reads only the layers before it; a build may start at any stage from those layers, an edited layer among them, and the stages after it run again. No cache.
- [[DV-11 A4 is the capacity interface only|DV-11]]: A4 is the capacity interface only: the generator asks capacity through one module (capacity/interface.py) and nothing else; what stands behind it stays as it is until capacity is built properly. The engine's needs, with heat as one need among them, are built by Zach with arch; capacity and the generator only read them. Which level the generator sizes against waits for that build.
- [[DV-12 The people stage has one build, backward|DV-12]]: The people stage has one build, backward: the present households drawn and their past built back (peoplegen). The forward simulation (engine/generate.tree_forward and its fit) is deleted from the generator.
- [[DV-13 The society is made in two stages|DV-13]]: The society is made in two stages: holdings (each household's living and its capital: ground held, buildings, herds, stores) and work (each person's knowledge of work, the keepers of the holdings and the gear each carries, solved together), then the run gate, whose refusal of a living goes back to holdings. Knowledge of work is written in the work stage only.
- [[DV-14 After work, a last stage, minds, writes what each person knows of the…|DV-14]]: After work, a last stage, minds, writes what each person knows of the world: the founders' seeded lines, the hidden ways and wild places known, and the run gate's verdict on the whole. Nothing before it reads what it writes.
- [[DV-15 The minds stage reads its own words in the statement, under…|DV-15]]: The minds stage reads its own words in the statement, under generate.minds: lines (the founders' seeded lines, on or off), lore (on, off, or a lore line off), customs (the lines a household or a place keeps), ways (the hidden ways known, on or off). It writes the lore and the customs into each person's kept lines, so the engine's load adds none. An experiment arm that varies them is built from the layers before minds, unchanged.
- [[DV-16 The generator may simulate an economy|DV-16]]: The generator may simulate an economy (the holdings stage building up a society from what is possible, thresholds and supply met in order) as long as the economy it simulates is read and built directly from the engine's content (its goods, fittings, techniques, needs and rates), never a second model of its own
- [[DD-17 Villages have room to grow|DD-17]]: Villages have room to grow: their land is not set tightly to the numbers they start with
- [[DD-18 A place's land is what people there can reach, use and be back from…|DD-18]]: A place's land is what people there can reach, use and be back from in a day, not what its starting families need; what they start with cleared and held is only their starting point

## Mechanics

The order: points on a hidden plane and their neighbours; elevation and moisture; rivers (each point drains to its lowest neighbour;
enough flow makes a river along edges and through nodes); kinds of land from elevation, moisture and rivers; resources from the
terrain; edges and their costs from the terrain; settlement ([[D4-22 The landscape is generated physical-first|D4-22]]). Any layer given in the world file is kept and the rest filled
in.

## Open

- The biome table, resource rules and checks before a world is used (38.04 §6): to decide.
- The first worlds are hand-made (38.04 §6).

## Sources

38.04 §5-§6.

## A designed world ([[D4-118 The land generator takes a designed world|D4-118]])

- **Places pinned:** each place by position (`at`, within `within` km, default 4), soil (`rich`, `fair`, `poor`: set on the place's
  land, in that range, where the site lacks it), resources (copper, stone) and water (`on`: river, sea, lake; `has`: mill site).
- **Vacant places** (`vacant: true`): land laid out by a `land` word (open, wood, waste, rock; or `mix`), as much as `room`
  households would work (`cells` sets it outright), each cell keeping the cover the land has, and a one-cell clearing to build on.
  Nothing is built, sown, held or kept there, and no one lives there.
- **Roads pinned** (`roads:` a list of pairs): only those roads are built; a long one still gets its stopping places.
- **`warn_only`** takes a check off the required list.

*Current as of 2 Jan 2027: [[D4-22 The landscape is generated physical-first|D4-22]], [[D2-208 The world keeps the land it runs on|D2-208]], [[D4-118 The land generator takes a designed world|D4-118]], [[DV-5 The generator is rebuilt now, lean|DV-5]], [[DV-7 The built world is split into one layer file per generator stage|DV-7]], [[DV-10 A4b (one layer file per stage, a runner that starts from any stage)…|DV-10]], [[DV-11 A4 is the capacity interface only|DV-11]], [[DV-12 The people stage has one build, backward|DV-12]], [[DV-13 The society is made in two stages|DV-13]], [[DD-17 Villages have room to grow|DD-17]], [[DD-18 A place's land is what people there can reach, use and be back from…|DD-18]].*
