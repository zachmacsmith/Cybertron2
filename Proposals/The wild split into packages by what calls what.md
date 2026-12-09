---
id: docs/cybertron2/proposals/wild_split.md
kind: proposal
updated: "2026-12-09"
---
# The wild split into packages by what calls what

*proposal · discussion · `docs/cybertron2/proposals/wild_split.md`*

> the wild split by what calls what: ecology, near, plants, taking, river (with the weir), willow out; four package capabilities first


**Status:** discussion
**Owner:** arch (the engine's architecture overhaul, [[WA-11 Building wave 1 of the overhaul's build plan|WA-11]])

## Summary

The wild (`cybertron2/wild/`, about 9,700 lines in 25 modules, `layer.py` alone 3,484) is several features in one package. A
measurement of what calls what inside it (571 top-level definitions, 1,015 edges; the full map in
[41_architecture/wild_split_map.md](../../review/41_architecture/wild_split_map.md)) gives six parts:

| package | lines | holds | requires |
|---|---:|---|---|
| `ecology` | 2,306 | the populations store, the food web, loads, diseases, areas, conditions, carrion, sites as places | core |
| `near` | 1,425 | groups near villages, raids, fences and gaps, vermin at stores, pests on crops | ecology (farming optional) |
| `plants` | 367 | the wild food plants, foraging | ecology |
| `taking` | 1,617 | the general methods ([[D2-204 People answer the wild by general methods, not a technique per kind|D2-204]]), hunts, hunting parties, placed gear, the acts at sites | ecology |
| `river` | 2,251 | runs, ice, shallows, the weir and the mill, river signs, the fishers' bot; with the `water` pack's fishing rows | ecology, taking |
| willow | 70 | out of the wild: the withies chain, beside the woods' young growth | none |

It cannot be cut well yet: `packages.py` must first let a package declare what it requires, be switched per world, own its hook
points, and give one registration a `requires` of its own.

## The proposal

1. **Build the four package capabilities first** (none moves code):
   - **`requires` between packages**, with the load order worked out from it, not from `INSTALLED`'s order;
   - **a per-world switch for a whole package** (its pack), so its slots are filtered by the world's packs and the wild's 15 pack
     gates and 9 state checks become one;
   - **a registration's own `requires`** (feature_packages.md P5): the river's shallows work with `water` alone, its runs need
     ecology;
   - **hook points and registries a package owns**, so ecology's step protocol, taking's `take.density` and `set.water` are
     declared in their packages, not added to the core's closed `HOOKS` table (which would make the core name wild concepts).
2. **Cut in this order, least coupled first:**
   1. willow (into the woods or a withies package);
   2. plants;
   3. river (with the weir and the `water` pack's fishing rows; salt stays in the core under `water`, or its own small package);
   4. taking;
   5. near.

   That leaves 14 calls from the remainder into a cut package, 12 of them needing a hook; any other order leaves 15 to 18.
3. **Stop after the river if the ecology step protocol proves awkward:** ecology, near and taking stay together as `wild` (5,348
   lines). `near` has 15 entries interleaved with the ecology step, the weakest case for a cut.

## Why

- **Locality.** A change to raids or plants today lands in a 9,700-line package. Under the split, the largest package is 29% of the
  wild.
- **The parts are real.** Their modularity is 0.53 counting every call, and 0.61 with the shared hubs left out. A community search finds 0.69 and 0.78 at best.
  - Plants and willow are clean leaves.
  - The river is 2,251 lines with only 11 calls coming into it.
- **Not by quarry (fishing, hunting).** The fish are in one food web with the otters and herons (`kinds.py:58-66`). The methods are
  general by decision ([[D2-204 People answer the wild by general methods, not a technique per kind|D2-204]]). `hunt` and the set nights take land and water quarry in one draw (`layer.py:2385-2633`,
  `991-1138`).
  - A quarry split's low count (6 calls back) comes only from putting the snares under "fishing".
  - With the snares under hunting it is 13 calls back, plus a 3,800-line "wildlife", and it has the lowest modularity of the splits measured.

## Alternatives considered

| split | calls back to cut | modularity (all / no hubs) | largest | verdict |
|---|---:|---|---|---|
| one package | 0 | – | 100% | no locality inside it |
| by layer (ecology, taking, river, weir) | 17 | 0.52 / 0.61 | 52% | the weir is the wrong way up: the river calls it 30 times, it calls the river 5 |
| by quarry, snares under fishing | 6 | 0.49 / 0.55 | 47% | snares are land gear |
| by quarry, snares under hunting | 13 | 0.51 / 0.58 | 47% | |
| **six parts (this)** | **12** | **0.53 / 0.61** | **29%** | 10 of the 12 are one relation: taking reads the river |
| six parts, placed gear in the river | 5 | 0.51 / 0.58 | 35% | puts snares in a water package |
| six parts, weir apart | 17 | 0.56 / 0.66 | 29% | 35 more calls across |

The history does not decide it. In 109 commits that changed the wild, no split kept changes inside one package more often than a
random split of the same sizes would.

## Open questions

- Willow: into the woods (young growth already stands in for it: `cut withies` draws `young` where no willow grows), or its own
  withies package?
- Salt: stays in the core under `water`, or a small `salt` package?
- **A water-only world** (`specs/fishing/water.yaml`) needs shallows and fishing by hand without the populations, and ice reads the
  ecology's weather. Is that a registration-level `requires`, or a small `water` package beneath the river?
- **The wild's kinds give `fish`,** a `water`-pack item, so a wild world without water (`specs/wild_probe6.json`) may name a good
  that is off (unverified).
- **The core already reads the wild directly** (21 names, 29 uses): founders' seeded lines, frozen under [[OA-14 Correct the build plan's seed steps|OA-14]]; the generator's land
  summary and gates; three field reads. Each split multiplies these unless they get slots first.

## Affects

`cybertron2/engine/packages.py`; `cybertron2/wild/`; the `water` pack's rows in `engine/data.py`; `docs/cybertron2/proposals/feature_packages.md`
§7 (its single `wild` row).

## History

- 9 Dec: proposed by arch, from a measured map of the wild's code (an agent's read-only analysis), asked for by Zach in
  conversation ("Maybe get an agent to look at the wild code split"; his question: "wild potentially seems like multiple connected
  features? Eg fishing and fishing wildlife should probably be a feature etc and maybe hunting"). The map tested a split by layer
  (arch's first sketch) and his by quarry; neither held as given.

## Sources

- [41_architecture/wild_split_map.md](../../review/41_architecture/wild_split_map.md): the full measurement (module table, `layer.py`
  by group, clusters, each split scored, core rows each package would bring, what resists any split).
- [feature_packages.md](feature_packages.md) §4, §7, §9.
