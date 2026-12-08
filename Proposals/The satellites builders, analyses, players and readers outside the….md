---
id: docs/cybertron2/proposals/architecture_satellites.md
kind: proposal
updated: "2026-12-08"
---
# The satellites: builders, analyses, players and readers outside the engine

*proposal · discussion (8 Dec, OA-8); decided beneath it: DA-2, DA-11. · `docs/cybertron2/proposals/architecture_satellites.md`*

> the systems around the engine: generation, analyses, players, readers, and how they meet it


**Status:** discussion, accepted in part: [[DA-11 World generation is a pipeline of stages|DA-11]] (builders: a pipeline of stages into one built world), [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]] (analyses hold no
physics) (spec/architecture/satellites.md). Players, readers and the runner are open ([[QA-8 Whether the players and readers keep two contracts|QA-8]]).
**Owner:** arch ([[W-112 Priority thread b|W-112]]), for the contracts. The generator is c2viz's ([[DV-6 All generator code|DV-6]]); the capacity model is one module the generator builds
against ([[DV-10 A4b (one layer file per stage, a runner that starts from any stage)…|DV-10]]); the gates are 37.4's; c2viz is c2viz's.
**Thread:** [[W-112 Priority thread b|W-112]]. Outside the six parts of [architecture_overhaul.md](architecture_overhaul.md).

## Summary

Zach (6 Dec): "aren't there some systems that are related to the engine but not actually part of it? Eg the world generator, the
population seeder, the visualiser etc?" They are satellites: they depend on the engine's registries and its exported read model;
the engine never imports one. Four contracts, one direction.

## The proposal

| Relation | Satellite | Contract | State |
|---|---|---|---|
| **before: builders** | the land generator, the society with a past, the livelihoods' fill with the founders' lines, the makers and variants | a pipeline of stages (land, ecology, settlement, society, livelihoods, the founders' lines, a maker's pins), each adding to one built world, which may be a folder with the stages' reports beside it; a stage writes only into it ([[DA-11 World generation is a pipeline of stages|DA-11]]). Each stage's draws are named by the seed and the stage; the engine reads only the built world | decided ([[DA-11 World generation is a pipeline of stages|DA-11]]). The built world's format is c2viz's `world_format/`, one layer file per stage ([[DV-5 The generator is rebuilt now, lean|DV-5]], [[DV-7 The built world is split into one layer file per generator stage|DV-7]]); [[CA-2 The generator redesign's proposal|CA-2]] resolved provisionally |
| **beside: analyses** | the capacity model; the gate check | read the built world and the registries and call the engine's own functions (its pure rules); where behaviour is inline in a procedure, it is made a function both call ([[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]]) | decided ([[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]]). The meal loop is the first such function (architecture_world_rules.md §3) |
| **during: players** | models through `infra/llm.py`; the livelihood bots; a person | the same view and the same parse for all, behind the day's player port; a bot that reads more declares itself privileged in the journal | open ([[QA-8 Whether the players and readers keep two contracts|QA-8]]) |
| **after: readers** | views, the chronicle, publishing; c2viz | read only a read model the engine exports (a checkpoint, the run's frozen tables, query functions), through one touch file each, which lists any name the engine no longer has | open ([[QA-8 Whether the players and readers keep two contracts|QA-8]]) |

- **A runner** outside the engine does the start checks (architecture_harness.md).
- **Features reach satellites through their rows,** not satellite code. The acceptance test: a new kind of water gear is one row,
  and it is placed by the generator, counted by the capacity model, drawn by the viewer and documented, with no satellite file
  edited. A feature holds a `for_<satellite>` registration only for what a row cannot say.
- **Every registry frozen at a run's start,** so a run is drawn and explained with the rows it ran under. Today the freeze takes the
  upper-case tables of `data.py` and `signs.py`; `VERB`, the wild kinds, the livelihoods and the founders' templates are not frozen,
  and c2viz reads live tables, so an old run is drawn with today's rows (target.md §13).
- **Where they live:** builders, analyses, players and readers leave `engine/` when next touched (generate, founders, the fill,
  bots, api, views, chronicle, variants: about 4,500 lines on 6 Dec). c2viz has agreed analyses go outside `engine/` (board, 8 Dec,
  [[CR-1 Package cut and gate placement conflict between generator redesign|CR-1]]).
- **The economy atlas** (offer [[OA-2 Build the economy atlas as a reader|OA-2]]): a reader generated from the registries, joined to the research web, coloured built, decided,
  deferred or beyond the border, with a run's actual flows. It needs flows as rows (uses as a field of the good's row).

## Why

- Three dependencies ran backwards on 6 Dec; four remain at d2a08834 (architecture_overhaul.md §2).
- The capacity model copied the night's eating, and drifted silently (target.md §13).
- The bots read `World.s` directly (31 sites on 6 Dec): fine for testing, a confound if a bot arm is read beside model arms.

## Alternatives considered

- **Readers read the journal only** (first written in §13): c2viz needs a `World` and `Here` to read a checkpoint, so the contract
  became an exported read model (§15 item 8).
- **Builders write one world file only** ([[DA-1 World generation is a pipeline of stages, each adding to one world…|DA-1]]): replaced by [[DA-11 World generation is a pipeline of stages|DA-11]] at Zach's word.

## Open questions

[[QA-8 Whether the players and readers keep two contracts|QA-8]] (players, readers and the runner); [[OA-2 Build the economy atlas as a reader|OA-2]] (the economy atlas); [[CR-1 Package cut and gate placement conflict between generator redesign|CR-1]] (c2viz's: the package cut and where gates sit) and [[CA-2 The generator redesign's proposal|CA-2]]
(provisional: who owns the built world's schema).

## Affects

spec/architecture/satellites.md; `landgen/`, `peoplegen/` (c2viz's); `capacity/`; `engine/bots_livelihood.py`, `api.py`, `views.py`,
`chronicle.py`, `exchange.py`; `c2viz/touch.py`.

## History

- **6 Dec 2026:** explored as target.md §13. [[DA-1 World generation is a pipeline of stages, each adding to one world…|DA-1]] and [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]] decided.
- **6 Dec 2026:** §15 item 8 corrected readers to an exported read model.
- **8 Dec 2026:** [[DA-11 World generation is a pipeline of stages|DA-11]] replaced [[DA-1 World generation is a pipeline of stages, each adding to one world…|DA-1]] (one artifact, which may be a folder with reports). The generator became c2viz's ([[DV-6 All generator code|DV-6]]) and
  was rebuilt lean ([[DV-5 The generator is rebuilt now, lean|DV-5]], [[DV-7 The built world is split into one layer file per generator stage|DV-7]], [[DV-10 A4b (one layer file per stage, a runner that starts from any stage)…|DV-10]]; pull request 25).
- **8 Dec 2026:** moved into this file from target.md §13 and §15, as part of the rewrite ([[OA-8 Write the architecture itself as spec records in specarchitecture|OA-8]]). [[QA-8 Whether the players and readers keep two contracts|QA-8]] rewritten to what is still
  open.

## Sources

target.md §13, §15, §17; contracts.md §2, §4; [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]], [[DA-11 World generation is a pipeline of stages|DA-11]]; [[DV-5 The generator is rebuilt now, lean|DV-5]], [[DV-6 All generator code|DV-6]], [[DV-7 The built world is split into one layer file per generator stage|DV-7]], [[DV-10 A4b (one layer file per stage, a runner that starts from any stage)…|DV-10]]; the board (8 Dec: c2viz to arch); the code at
d2a08834.
