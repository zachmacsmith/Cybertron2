---
id: docs/review/37_growth/02zzzq_pipeline/design/03_orchestrator.md
kind: note
updated: "2026-12-08"
---
# 03: The orchestrator: the stage contract, keys, cache, repair routing, versions and the package cut

*note · `docs/review/37_growth/02zzzq_pipeline/design/03_orchestrator.md`*


8 Dec 2026, for the generator redesign's design package ([[WV-7 The generator redesign's design package|WV-7]], under [[WV-6 The generator redesign|WV-6]]). Work-item prefix **O**.

**Status:** design for review. Nothing here is decided. Working assumptions, each taken from `world_as_built.md` §11's
recommendation: decision 1 (a statement and a built world complete at day 0), 2 (rebuild, not patch), 5 (linear stages with repair
routing; §3.9 shows what changes under one history), 6 ([[D2-177 The generator's first stage writes today's world format plus the…|D2-177]] read as stage 1's scope), 10 (the generator as its own package). If
Zach decides 10 otherwise, §3.12 to §3.15 fall away and the rest stands with the stages living where the code is today. If he
decides 1 otherwise (the file stays a recipe), the contract, keys and versions stand, and the manifest describes a recipe.

## 1. Purpose and scope

This document is the authority on three things: **the stage interface**, **the package layout and its import rules**, and **the key
scheme**. It covers:

1. the stage contract (`make`, `check`, `repair`), declared reads and writes and the test on them, purity, variants, and how a pack
   declares its generation step;
2. the orchestrator: plan, run, checks, repair routing, overrides, cache, the report, the creation record and attempts log, compile;
3. keys and determinism, golden worlds and the generator release number;
4. versions: stage hashes, the release number, the definitions hash, the engine's `code_sha` narrowed;
5. the package cut (`format`, `defs`, `gen`, `engine`), every module's destination, and how the cut sits with feature packages;
6. the run gate as stage `finish`, and how the engine refuses an unchecked world without importing the generator.

It leaves to others: the fields of every layer, the manifest's and the creation record's exact fields, ids and canonical bytes (01);
the statement's keys, overrides' grammar and `base:` merges (02); each stage's algorithm, checks and levers (04, 05, 06); the engine's
load (06). Where this document shows a field of a layer, the manifest or the statement, it is an example and 01 or 02 wins.

## 2. What exists today

Every line below was read or run on `4e9dd9b4` (8 Dec) unless marked *inferred*. "Ran" means a script in the session's scratchpad,
read-only on the repository.

### 2.1 There is no stage contract and no orchestrator

- **One function is the pipeline.** `landgen/write.py:244` `generate` calls `_generate` (`:262`) once, or twice with people
  (`:250-259`): pass 1 provisional, pass 2 with the head counts pass 1 made, passed back in through two private keys written into a
  copy of the spec (`_people`, `_names`, `:256-258`). *Checked.*
- **Stages hand on by shared objects.** `_generate` keeps the land `L`, `settlements`, `world` (one dict every later step edits) and
  `report`, and returns the land itself inside the report (`report["_land"] = L`, `:500`). *Checked.*
- **Checks and refusal are inline.** The refusal set is computed at `:456` (`require ∪ {capacity, access gates} − warn_only`); a
  provisional pass refuses only on physics (`:458`). The people build is called from inside (`:462-463`), then beds and stock are
  overwritten (`:475-479`), then `economy.check` (`:482-487`). *Checked.*
- **Nothing is cached.** Every script regenerates. I timed `write.generate(spec, path, people=True)` on the four committed
  statements with a `generate:` block: 64 to 71 s each on this machine (ran; `twin_bays_gen`, `ladder_b00_gen`, `ladder_b13_gen`,
  `ladder_b13_ox_gen`). `ladder_b13_gen` and `ladder_b13_ox_gen` produce byte-identical cells (same hash) and build them twice each.
- **Seed loops stand in for repair** and keep no record (`world_as_built.md` §2.6; `specs/make_water_worlds.py:510-522`, not
  re-read here: *inferred* from survey §4).

### 2.2 Globals and engine Worlds inside generation

- `engine/packs.py:19` `CURRENT: tuple = ()`, set by `use(w)` (`:33-36`) and read as the default by `on(row, packs=None)` (`:39-48`),
  `items()` and `techniques()` (`:51-58`). Any code that names a technique without passing `packs` reads the last world built in
  the process. *Checked.*
- `engine/founders.py:389` `_NETS = {}`, a cache of river nets keyed by `id(land)` (`:394-398`). Two lands that reuse an address in
  one process would share a net; it holds the land alive. *Checked.*
- The generator builds engine `World`s to learn what its own output holds: `landgen/write.py:508` (`_predators`), `:574`
  (`_capacity_as_generated`), `:626` (the capacity check), `:43` (`load_spec`, `merge`), `landgen/economy.py:57, :326`,
  `landgen/gate_check.py:166` (the gate), `landgen/gates.py:24` (module level), `capacity/model.py:60-64` (`world_of`). *Checked
  (import sites by AST; the calls at `write.py:508` and `gate_check.py:166` read).*
- `engine/generate.py:217-222` `tree_forward` writes `d["place"]` into the caller's `base["lines"]`. *Checked.*

### 2.3 The import graph, exactly

Method (ran): an AST walk of every `.py` under `cybertron2/`, resolving absolute and relative imports, marking each as module level
(`top`) or inside a function (`fn`). `landgen` has 16 modules and `peoplegen` 13 (29 with `__init__` and `__main__`).

**Generator to engine: 9 of 29 modules** (the proposal's count holds):

| Module | Imports from `engine` (top = module level) |
|---|---|
| `landgen.settle` | `capacity`, `forests`, `data` (all top, `:15-16`) |
| `landgen.economy` | `capacity`, `farm`, `data` (top, `:38-39`); `world` (`:57`, `:326`), `life`, `data` (`:288-289`); also `capacity.cal` (`:118`) |
| `landgen.write` | `world` (`:43`, `:508`, `:574`, `:626`), `generate` (`:462`), `capacity` (`:573`, `:625`), `wild` (`:507`); also `wild.areas` (`:436`), `infra.llm` (`:205`) |
| `landgen.gate_check` | `livelihoods` (`:39`, `:123`), `data` (`:40`), `world` (`:41`, `:166`, `:229`), `knowledge` (`:152`), `run` (`:171`) |
| `landgen.gates` | `run`, `verbs` (top, `:21`), `data` (top `:22`), `here` (top `:23`), `world` (top `:24`); `packs`, `knowledge`, `livelihoods`, `gear`, `clocks`, `wild` in functions; also `wild.runs` (`:249`) |
| `peoplegen.world` | `generate` (top, `:27`) |
| `peoplegen.write` | `generate` (top, `:5`) |
| `peoplegen.examples` | `generate` (top, `:8`) |
| `peoplegen.calibration` | `generate` (`:48`), `livelihoods` (`:78`); also `landgen.write`, `landgen.economy`, `landgen.gate_check`, `specs.calibration.make_calibration_worlds` |

**Engine to generator: two sites.** `engine/run.py:847` (`start_gate` imports `landgen.gate_check`) and `engine/generate.py:206`
(`build` imports `peoplegen.world`). Both inside functions. *Checked.* So `engine.run → landgen.gate_check → landgen.gates →
engine.run` is a loop closed only by the function-level imports.

**Generation that lives in the engine.** `engine/generate.py` (503 lines: `simulate` `:93`, `build` `:201`, `tree_forward` `:212`,
`spec_from_tree` `:269`, a CLI `:481`); `engine/founders.py` (2,104 lines); `engine/livelihoods.py` (`fill` `:259`, 529 lines);
and the stocks made in `World.__init__` (`world_as_built.md` §1.2; *inferred* here, 06 reads it). But `engine/generate.py` also
holds run-time helpers (`to_days` `:40`, `born_day` `:53`, `stage` `:57`, `winters` `:61`, `Tree` `:67`, `kin` `:155`) that
`engine/world.py:993` imports, so the file splits and does not simply move. *Checked.*

**`wild/` is three things in one folder.** (a) Definitions the engine's data imports at module level: `engine/data.py:271`
(`wild.kinds`), `:273` (`wild.plants`), `:1399` (`wild.methods`); (b) pure models with no engine import (`wild.ecology`, `runs`,
`loads`, `diseases`, `switches` import only `wild.kinds`, `wild.plants`, numpy); (c) engine feature code that imports the engine
inside functions (`wild.river` 11 sites, `wild.water` 9, `wild.methods` 5, `wild.gear` 1). And `wild.areas` is generator code: it
imports `landgen.vocab` (top, `:20`) and `landgen.field` (`:140`). The engine imports `wild.*` at about 190 sites in 14 modules
(`engine/wild.py` alone about 95). *Checked.*

**`capacity/` is not a leaf.** 9 of its 15 modules import the engine: the tables (`engine.data`, top level in 8), and the engine's
rule functions and a `World`: `farm` (top in `model`, `rotation`, `sources`), `life` (top in `model`), `capacity` (top in `costs`,
`fuel`), `night`, `forests`, `renewal`, `yields`, `outcomes`, `waters`, `buildings`, `packs`, and `engine.world.World` built by
`model.world_of` (`:58-64`). It also imports `landgen.economy` (`model.py:309, :367`), which imports `capacity.cal` back. The
model reads a `World` through a small surface: `w.s[...]` for `parcels` (28 uses), `people` (16), `nodes` (12), `containers`,
`buildings`, `herds`, `institutions`, `roads`; `w.d`, `w.year_days`, `w.calendar`, `w.cold`, `w.season_len`, `w.p`, `w.living`,
`w.homes`, `w.claims_on` (ran: a grep over `capacity/*.py` and `landgen/economy.py`). So [[D4-102 Carrying capacity is measured, by level, from the engine's own rules|D4-102]]'s "nothing here is a constant of
its own" (`capacity/__init__.py:7-9`) is true, and is why the package cannot be shared as it stands: it is built on engine code.

**`engine/data.py` is not a plain table file.** It imports `engine.gear` (`:129`), `engine.process` (`:131`, `:1373`),
`engine.stores` (`:133`, `:1395`) and the three `wild` modules, and lets each add rows (`_GEAR.register_items(ITEMS)`,
`_PROC.register_techniques(TECHNIQUES)`, `RESOURCES.update(_WILD_KINDS.rows())`, `_WILD_METHODS.build(TECHNIQUES, RESOURCES)`).
`gear`, `process` and `stores` import nothing of the engine at module level (ran: only `math`), which is [[D2-244 The engine's reworking into feature packages|D2-244]]'s unit pattern
already in place. *Checked.*

**The old top-level files** (`cybertron2/world.py`, `run.py`, `act.py`, `perceive.py`, `prompt.py`, `combat.py`, `report.py`,
`world_checks.py`, `fuel_budget.py`, `__main__.py`) import only each other, `tests/test_cybertron2.py` and
`specs/make_water_worlds.py`; `engine/exchange.py:213` imports `cybertron2.publish_hf`. They are outside this cut. *Checked.*

### 2.4 Keys: the five schemes, and two more that are not keyed

Survey §0.6 says "keyed draws five schemes" without listing them. Found by grep for `random.Random`, `default_rng`, `hashlib`
across `cybertron2/` (ran):

| # | Where | Hash and join | Gives | Used by |
|---|---|---|---|---|
| 1 | `landgen/keyed.py:12-23` | sha256, parts joined by `"\|"`, first 8 bytes | a `random.Random` or numpy `Generator` **stream** | land, names, fords, households, lines, ways (`field.py:51, :64`, `names.py:34, :57`, `physical.py:149`, `roads.py:32`, `settle.py:570`, `write.py:363, :535, :562`) |
| 2 | `peoplegen/keyed.py:9-27` | blake2b (8 bytes), parts joined by `"\x1f"` | one uniform in (0, 1); `order` (a keyed weighted order, Efraimidis and Spirakis); `pick` | the backward people (`genealogy`, `solver`, `present`, `demog`, `forward`, `world`) |
| 3 | `engine/livelihoods.py:211-214` | sha256, `"\|"`, first 12 hex digits | one uniform in [0, 1) | `fill` (`:233`, `:350`) |
| 4 | `engine/generate.py:239, :246, :280` | `random.Random(f"{seed}\|tree\|{k}")`: Python seeds from the string (stable across processes) | a stream, **consumed in order** by `simulate` over a whole place | the forward people |
| 5 | `engine/world.py:397-399` `World.rng(*parts)` | `random.Random("\|".join([seed, salt?, parts]))` | a stream | everything drawn at load and in a run: frailty, attack, defence (`:318-320`, written inline, not through `rng`), messages (`:389`), `knowledge.py:153`, the wild layer's sites and history (`engine/wild.py:72-81, :726`); and `engine/climate.py:131` turns such a `Random` into a numpy generator |

Not keyed at all: `specs/make_runs_models.py:54` (`random.Random(17)`), and the try counters `k` and `j` in scheme 4, which make
the forward tree a rejection sample of up to 600 × 300 tries (`generate.py:238-266`).

Three properties differ, and matter more than the hash function:
- **Stream or single draw.** Schemes 1, 4 and 5 hand out a stream. A stream used for more than one decision is a shared sequence
  inside its key: `write.py:363` draws every line's trade from the one stream `("lines")`, so adding a household shifts every later
  household's draw. Scheme 2 is one draw per key, which is the only form that meets [[D2-70 Paired draws|D2-70]] strictly.
- **Separator safety.** `"|".join(str(p))` makes `("a|b", "c")` and `("a", "b|c")` the same key. Place names can hold neither
  `|` nor `\x1f` today (*inferred*), so no collision is known; the scheme should not depend on that.
- **Number formatting.** `str(8.0)` is `"8.0"` and `str(8)` is `"8"`: a setting written as `8` in one statement and `8.0` in
  another keys differently. `field.py:64` keys on `freq`, a float.

### 2.5 Determinism, measured

- The existing test (`tests/test_cybertron2_landgen.py:316-336`) builds one world without people in two processes
  (`PYTHONHASHSEED` 1 and 2) and compares `nodes`. *Checked.*
- **I rebuilt the proposal's measurement and widened it** (ran): each of the four generated statements, with people, in fresh
  processes, hashing the world (key-sorted and in written order), the cells and the report. Under hash seeds 1, 2 and 3 all four
  statements gave identical output. `ladder_b13_gen` under eleven hash seeds (0 to 10) gave **two worlds**: seeds 9 and 10 differ
  from the other nine in `nodes` only; cells and report are identical. So the fault is real, the proposal's cause stands
  (`landgen/write.py:82`: `max(set(positions), key=positions.count)`, a tie broken by set order), and **two or three hash seeds
  do not find it**: the existing test's design would have passed this world.
- The engine avoids the question instead of answering it: `engine/__main__.py:4-6` re-executes itself with `PYTHONHASHSEED=0`
  ("the order of sets must not differ between processes"). The landgen CLI does not. So a world made by `python -m
  cybertron2.landgen` and one made in a test process can differ, and a run is only stable because one hash seed is forced.
  *Checked.*
- `engine/journal.py:71-76` `frozen_tables` is not a stable hash input as it stands: 35 of its 91 tables (all `signs.*`) hold
  functions, which `dumps` writes as `<function ... at 0x...>`; the hash over all tables differed between two processes (ran). The
  56 tables from `data.py` hold none.

### 2.6 Versions today

- `engine/journal.py:57-68` `provenance()`: git head, an `engine-runs-*` tag, a dirty flag, a diff hash, a sha256 per `.py` under
  the whole of `cybertron2/` (`:64-65`), and `code_sha` over all of them (`:68`). On resume a changed `code_sha` prints "the code
  has changed since this run began ... resuming anyway" (`:126-128`). So a comment edited in `landgen/names.py` or in a `make_`
  script under `cybertron2/specs/` (23 Python files there) marks every run as changed. *Checked.*
- `engine/schema.py:17` `WORLD_SCHEMA = 15` with a fingerprint per version (`:41`), stored in the journal's meta
  (`journal.py:186`). It versions `World.s`, not the world file. *Checked.*
- The world file: `generated: {by, seed, configuration}` (`write.py:431`). No version, no code hash. *Checked.*

### 2.7 The run gate

- `engine/run.py:843-859` `start_gate(spec, ungated)`: imports `landgen.gate_check`, skips the check when no person acts by a paid
  model (`:848`), prints a line, raises `SystemExit` on a refusal unless `--ungated`. *Checked.*
- `landgen/gate_check.py:163-184` `check`: the people checks P1 to P21 on the spec (`:37-160`, reading `livelihoods.HOLDINGS` and
  `data.TECHNIQUES`), then **an engine `World` is built** (`:166-168`) for `gates.making_gates` and `gates.probe_making`, and with
  `probe=True` the dry probe. `at_start` (`:199-207`) applies the world's waivers (`gate: {waive: {P20: "why"}}`, each needing a
  reason, `:187-196`). *Checked.*
- So the gate is engine code by what it does (it runs the engine's verbs against a world), filed under the generator. That is why
  the engine imports the generator.
- The gate runs on every run start and its verdict is stored only in the run (`run.json`). A world file carries no verdict.
  `tests/conftest.py` replaces the gate in every test but its own (survey §6; *inferred*, not re-read).

### 2.8 Research faults in this area (from the README and research notes)

Checks hard-coded true (`write.py:617`, `:671`); `generate:` dropped (`:430`); the report's `pins` and `generated` never filled
(`:267` creates them empty; *checked*); fields written that nothing reads and reads of fields nothing writes (research 03 Opus A4;
*not re-checked field by field*: §3.3's test is how it gets checked for good); bases and variants drift (README §5a).

## 3. The design

### 3.1 The pieces, in one picture

```
statement.yaml ──► plan ──► for each stage in order:
                             key = hash(stage code, variant, statement part, upstream layer hashes, defs, seed, overrides, repairs)
                             cache hit?  ──yes──► layer
                                  │no
                                  ▼
                             make(ctx) ─► apply overrides ─► check(ctx, layer) ─► findings
                                                                   │
                                  ┌──────── repair request ◄───────┘  (names a stage and a lever)
                                  ▼
                             owner.repair(ctx, layer, request) ─► re-run everything downstream (cache decides what is rebuilt)
                           ──► finish (the engine's admission check) ──► compile world.yaml ──► write the built world, manifest,
                                                                                               report, creation.jsonl; append
                                                                                               one line to the attempts log
```

The orchestrator knows stages, layers by name, hashes, findings and requests. It never reads inside a layer.

### 3.2 The stage contract

All of this lives in `cybertron2/gen/contract.py`. Real Python; names provisional.

```python
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Callable, Literal, Mapping, Protocol, Sequence

Origin = Literal["stated", "drawn", "repaired", "by_hand", "override"]        # world_as_built.md §2.6
Level = Literal["refuse", "warn", "report"]
CheckKind = Literal["design", "run"]                                          # [[D2-180 The generator's checks in two kinds|D2-180]]


@dataclass(frozen=True)
class Pin:
    """Something the author fixed: a statement path and how hard it is held."""
    path: str                    # "places.Meresby.must.water" (02 owns the paths)
    strength: Literal["must", "aim", "lean", "by_hand", "override"]
    said: str                    # the author's words or value, for the refusal message


@dataclass(frozen=True)
class RepairRequest:
    stage: str                   # the stage that owns the fact
    lever: str                   # one of that stage's declared levers
    target: str                  # an id in that stage's layer, or "" for the layer
    args: Mapping[str, Any]      # what is asked: {"area_km2_min": 2.0, "within_km": 1.5, "of": "node:meresby"}
    why: str                     # one sentence, for the report
    pins: tuple[Pin, ...] = ()   # the pins that make the asker need this


@dataclass(frozen=True)
class Finding:
    check: str                   # a stable name: "features.lake_area", "people.P3"
    kind: CheckKind
    level: Level
    ok: bool
    value: Any = None            # what was measured
    bound: Any = None            # what it was held against
    about: str = ""              # an id
    text: str = ""
    pins: tuple[Pin, ...] = ()   # pins in conflict if this fails
    request: RepairRequest | None = None      # set when the check can say who could fix it
    waived: str | None = None    # the statement's reason, if the author waived it ([[D2-270 Household skills|D2-270]])


@dataclass(frozen=True)
class Lever:
    """One thing a stage can change about its own layer when asked."""
    name: str                    # "lake_level", "site", "household_land"
    args: Mapping[str, str]      # argument name -> what it means and its unit
    moves: tuple[str, ...]       # the layer fields it may change (a subset of the stage's writes)
    doc: str


@dataclass
class Made:
    layer: "Layer"               # format.Layer: named files with canonical bytes and a hash (01)
    events: list[dict]           # creation-record events (§3.7); the orchestrator stamps stage and order
    findings: list[Finding] = field(default_factory=list)   # what make itself found (a default drawn, a pin met exactly)


@dataclass(frozen=True)
class Ctx:
    """Everything a stage may read. There is nothing else: no globals, no files, no clock."""
    statement: "View"            # only the statement parts the stage declares
    up: Mapping[str, "View"]     # upstream layers by name, read-only, recording what is read (§3.3)
    defs: "Definitions"          # the tables and models for this world's packs (§3.13); replaces packs.CURRENT
    keys: "Keys"                 # §3.10, already bound to (seed, stage)
    overrides: tuple[dict, ...]  # this stage's overrides, in statement order (02 owns their shape)
    soft: "View | None" = None   # the previous build's layer of this stage, as soft pins (generation_redesign §4.5 item 4)
    budget: "Budget" = None      # wall time is never read; a stage counts its own steps against this


class Variant(Protocol):
    name: str                    # "generated" | "by_hand" | "loaded" | a named algorithm ("backward", "forward", "joint_fill")
    modules: tuple[str, ...]     # root modules of this variant's code, for the stage hash (§3.11)

    def make(self, ctx: Ctx) -> Made: ...
    def check(self, ctx: Ctx, layer: "View") -> list[Finding]: ...
    def repair(self, ctx: Ctx, layer: "View", request: RepairRequest) -> "Made | Cannot": ...


@dataclass(frozen=True)
class Cannot:
    """A repair the stage will not make, with the pins that stop it."""
    why: str
    pins: tuple[Pin, ...]


@dataclass(frozen=True)
class Stage:
    name: str                              # "land", "features", ... (00_frame.md)
    owns: tuple[str, ...]                  # layer names; one for a linear stage, several for a history stage (§3.9)
    reads: tuple[str, ...]                 # field paths of upstream layers and statement parts (§3.3)
    writes: tuple[str, ...]                # field paths of its own layers
    levers: tuple[Lever, ...]
    variants: Mapping[str, Variant]
    choose: Callable[["View"], str]        # statement -> variant name (a hand layer selects "by_hand")
    checks: tuple[str, ...]                # the check names it can emit, each with its kind: "features.lake_area:design"
    parts: tuple["GenPart", ...] = ()      # generation steps that packs add to this stage (§3.5)
```

Rules that the signatures imply, stated so they can be tested:

1. **`make` is a function of `ctx`.** Same `ctx`, same bytes, in any process, on any hash seed (§3.10).
2. **`check` never changes anything** and never raises for a world that is merely bad: it returns findings. It raises only for a
   bug. It is run on every variant's output, including `by_hand` and `loaded`: a hand-made layer goes through the same door.
3. **`check` is the same function whoever made the layer.** One check per stage, shared by its variants (a variant may add
   checks, never drop one). Otherwise "by hand" becomes the way round a check.
4. **A finding that fails with `level="refuse"` and no `request` is a refusal.** With a `request` it is routed (§3.6).
5. **`repair` may change only what its lever's `moves` name,** and never a fact whose origin is `stated`, `by_hand` or `override`:
   then it returns `Cannot` with those pins. Every fact it changes takes origin `repaired`.
6. **A stage never writes another stage's layer,** never reads a file, the clock, the environment or a module global that a
   `World` sets, and never constructs `engine.World`. (`finish` is the one stage that calls the engine, through one function:
   §3.16.)
7. **No constant in a check is set so a world passes** ([[DV-4 A failed check is evidence|DV-4]]). A bound is either a definition (in `defs`, with its decision) or
   stated by the author; a waiver is the author's, with a reason, and is recorded (`Finding.waived`).

#### Variants

| Variant | `make` does | Cache key includes |
|---|---|---|
| `generated` (or a named algorithm) | runs the algorithm | everything in §3.8 |
| `by_hand` | reads `statement.layers.<layer>`, validates it against the format (01), fills nothing; every fact's origin is `by_hand` | the hand layer's bytes |
| `loaded` | takes the layer from a built world named by hash (`statement.layers.land: {from: "<world hash>"}`); verifies the layer's hash against that world's manifest; origin tags are kept as they were | the source layer's hash |
| `absent` | writes a layer that says `{"absent": "<reason>"}` (a hand world with no land: decision 4) | the reason |

`absent` is a variant, not a missing file, so every reader meets it explicitly: a stage that declares it reads `land.cells.h`
must also declare what it does when `land` is absent (`Stage.reads` entries may be marked optional: `"land.cells.h?"`), and a
stage that cannot run without it refuses by name at plan time, before anything is built.

### 3.3 Declared reads and writes, and the test

**Grain.** A path names a field, not a value: `land.cells.h` (one array in the cells file), `features.water_bodies[].area_km2`,
`places.parcels[].cells`, `statement.places`, `statement.setting.seed`. `[]` stands for "each record"; a dict of records keyed by
id is written the same way. Paths are 01's field names; this document fixes only the syntax.

**How reads are caught.** `Ctx.up[...]` and `Ctx.statement` are `View`s: read-only wrappers (in `cybertron2/format/view.py`) that
record every path touched. A `View` over a JSON layer returns child views for dicts and lists and plain values at the leaves; over
the cells it returns arrays with `writeable = False` and records the array's name. Writing through a view raises. Recording is at
the field grain (the path with indices replaced by `[]`), so it costs one set insertion per access and can stay on in every build.

**Three tests** (`tests/test_gen_contract.py`):

1. **Per stage, declared = actual.** For every golden statement (§3.10) and every stage, the paths recorded during `make`,
   `check` and each exercised `repair` must be a subset of `Stage.reads`; a read outside it fails with the path. The other
   direction is a warning list in the report, failing only when a declared path was read in no golden statement at all
   (a stale declaration).
2. **Across stages, every read has a writer and every write a reader.** Statically, from the declarations alone: each path in
   any `Stage.reads` (and in the engine's declared reads, below) must be in the `writes` of a stage earlier in the plan, or be a
   statement path that 02's grammar defines; each path in any `writes` must be in some later `reads`, or in the engine's reads, or
   be marked in 01's field table as `for: report | viewer | record` with the reader named. An orphan either way fails. This is the
   test `world_as_built.md` §5 asks for.
3. **Writes are complete.** The fields present in a made layer are exactly `Stage.writes` (checked against 01's schema for the
   layer); a stage cannot smuggle an undeclared field into the world.

**The engine's reads.** The engine is the last reader. It declares the paths its load reads in `cybertron2/engine/reads.py`
(a tuple, like a stage's), and its loader reads the built world through the same `View`, so test 1 applies to it on the golden
worlds. Until 06's load exists, the compile to `world.yaml` (§3.7) is the reader of record and declares what it reads. This is the
mechanism that would have caught node rain and the five unread `land` fields, and `ground`, `river_class` and `lampreys` read and
never written (research 03 Opus A4).

### 3.4 Purity, and how it is tested

| Rule | Replaces today | Test |
|---|---|---|
| Packs come in through `ctx.defs`, which is built once per build from the statement's `packs` and never changed | `packs.CURRENT` (`engine/packs.py:19`) | each stage is run with `packs.CURRENT` set to a poison tuple before, asserted identical after, and with `packs.on(row)` called without `packs` raising inside `gen` (a context flag set by the orchestrator) |
| No cache keyed by `id()`; a stage that needs a derived structure (a river net) builds it from `ctx.up` and may memoise inside `make` only | `founders._NETS` (`founders.py:389`) | **order independence:** build statements A, B, A in one process and B, A in another; A's layers are byte-identical in all three |
| No engine `World` inside a stage | `write.py:508, :574, :626`, `economy.py:57`, `capacity/model.py:64` | the import test (§3.14) forbids `gen` importing `engine`; in the transition, `World.__init__` is patched to raise while a stage other than `finish` is running |
| No mutation of inputs | `generate.py:217-222` | `View` raises on write; the statement and upstream layers are hashed before and after each stage and must not move |
| No clock, environment, file or network in `make`, `check`, `repair` | `peoplegen/solver.py:80` reads `time.time()` (for its statistics; *inferred* that no deadline uses it) | a lint over `gen/` for `time.`, `os.environ`, `open(`, `random.` (module functions), `np.random.` (module functions); allow-listed lines carry a reason |

The model-written descriptions (`write.py:202-205`: text written once by a model and frozen, [[D2-179 Descriptions|D2-179]]) are the one impure thing a
world holds. They are a stage of their own (`describe`, optional, after `settlement`), whose `make` reads only a frozen store of
model answers keyed by the hash of what was asked (today's `Describer` cache key, `write.py:202`); a missing answer is a finding,
and filling the store is a separate command that calls the model. So `make` stays pure and a world never differs by when it was
built.

### 3.5 How a pack declares its generation step

A pack that holds world content adds a **part** to a stage (or a stage of its own). It is the generation half of
`feature_packages.md` §4.2's manifest (`seed=[Seed(...)]` there is the load-time version of the same thing: under this design the
drawing half of a pack's `seed` moves to a `GenPart`, and the engine's half becomes a read).

```python
@dataclass(frozen=True)
class GenPart:
    name: str                    # "wild.populations", "water.fish"
    requires: tuple[str, ...]    # packs that must be on (feature_packages.md P5); the owning pack is added
    unless: tuple[str, ...] = ()
    stage: str = "ecology"       # the stage it joins
    section: str = ""            # the part of that stage's layer it owns: "ecology.wild", "ecology.waters"
    after: tuple[str, ...] = ()  # other parts in the same stage it must follow (named, never positional: P6)
    reads: tuple[str, ...] = ()
    writes: tuple[str, ...] = () # all under its section
    levers: tuple[Lever, ...] = ()
    modules: tuple[str, ...] = ()
    make: Callable[[Ctx, "View"], Made] = None       # the second argument: the sections made so far in this stage
    check: Callable[[Ctx, "View"], list[Finding]] = None
    repair: Callable[[Ctx, "View", RepairRequest], "Made | Cannot"] = None
```

- **Where it is written.** Beside the pack's other code, in a module that imports only `format`, `defs` and `gen.contract`: today
  `cybertron2/wild/gen.py`; after the feature-package cut `cybertron2/packages/wild/gen.py`. It is listed by dotted name in the
  pack's entry in `defs` (`PACKS["wild"] = {"gen": ("cybertron2.wild.gen:PARTS",), ...}`), a string, so `defs` imports nothing.
- **Discovery.** `gen/plan.py` reads `ctx.defs.packs`, imports each named module, and attaches the parts whose `requires` are all
  on and none of whose `unless` is. A pack that is off contributes no part: the world without it differs only by that part's
  section (P7, the clean null arm, extended to generation).
- **Keys.** A part's draws are keyed under its own name (`key(seed, "ecology/wild.populations", entity, purpose)`), so switching
  one pack on moves no other part's draw.
- **A stage with parts** is made by one generic variant (`gen/stages/parted.py`): order the parts by `after`, call each, join the
  sections, run each part's check. The stage's hash is the hash of its parts' hashes; its cache is per part, so changing the
  water pack's fish does not rebuild the wild populations.
- **A pack with nothing to generate declares nothing.** Today's row-only packs need no part.

This is kept to [[D2-244 The engine's reworking into feature packages|D2-244]]'s seams: a feature's data, verbs, signs and processes are already listed together; its generation step is
one more listed thing, in its own module, so the later cut moves it whole.

### 3.6 Repair routing

**The rule.** A failed check that knows who could fix it carries a `RepairRequest` naming the owning stage and one of its levers.
The orchestrator does four things only: validates the request against the stage's declared levers; calls `repair`; rebuilds
downstream; counts rounds. It never chooses a lever: the check does. (Which check asks which stage for what is 04, 05 and 06's;
the table of levers each stage offers is theirs. This document fixes the protocol.)

**Algorithm.**

1. After a stage's `check`, split findings: passes and warnings to the report; failed `refuse` findings that are waived are
   recorded as waived; failed `refuse` findings without a request are **refusals**; those with a request are **pending**.
2. If any refusal: stop (step 7).
3. Take the pending requests in a fixed order (by owning stage in plan order, then lever name, then target id) and merge
   requests with the same `(stage, lever, target)`: the stage receives them together and may answer the tightest.
4. For the earliest owning stage with pending requests: check each request's lever is declared (else it is a bug: raise). Check
   the round budget (below). Call `repair(ctx, layer, request)` for each in order.
   - `Made`: the stage's layer is replaced; an event `repair` is recorded with the failed check, its value and bound, the request,
     the value after, and the round.
   - `Cannot`: the finding becomes a refusal carrying `Cannot.pins` joined to the request's pins.
5. Re-run the plan from the stage after the repaired one. Each downstream stage's cache key is recomputed from its inputs: a stage
   none of whose read layers changed hash is a cache hit and is not rebuilt (so a lake's level raised re-runs `climate` and
   `settlement` only if they read a field that moved: §3.8's key is by layer, 01 may make it finer). The repaired stage's own
   `check` runs again first.
6. Loop to step 1 with the stage where the re-run stopped.
7. **Refusal by name.** The build stops with `Refused(stage, check, value, bound, pins, tried)`: the check that failed, the pins
   in conflict (the union of the finding's pins, the request chain's pins and any `Cannot.pins`), and every repair tried for it
   with what it achieved. Message form: "features.lake_area: the lake at Meresby is 0.8 km² and the statement asks at least 2
   (features.mere.area_km2, must). Tried: features/lake_level twice (0.5 → 0.8 km²; the sill at 212 m is held by
   places.Meresby.must.site). In conflict: features.mere.area_km2 and places.Meresby.must.site." The attempts log gets the same
   as data.

**Bounds.**

- `rounds_total`: the number of repair calls in one build. `rounds_per_request`: calls for one `(stage, lever, target)`.
  Both are settings with defaults in `defs` (a budget, not a fit: raising them can only turn a refusal into a later refusal or a
  pass, never change a passing world, because a build that passes never reaches them). Working defaults 24 and 3, to be measured
  on the range report before they are decided (§6, question 4).
- **Cycle detection, which does not depend on a number:** the orchestrator keeps, per stage, the set of layer hashes it has
  held in this build. A repair that returns a layer hash already seen is a cycle: refusal, naming the two checks whose requests
  alternate and their pins. This is the real termination rule; the round counts are a backstop for slow divergence.
- **Monotone levers are preferred.** A lever whose repeated use can only move a quantity one way (raise a level, widen a
  search radius) cannot cycle with itself; stage authors should say in `Lever.doc` whether theirs is monotone.

**What repair is not.** Not a new seed: the keys do not change, so everything the repair did not touch keeps its draws. Not
silent: every repaired fact carries origin `repaired` and an event. Not free of selection (`world_as_built.md` §2.6): hence the
events.

**Soft pins.** When a statement is rebuilt after an edit, the previous built world's layers are offered to each stage as
`ctx.soft` (generation_redesign §4.5 item 4). A stage may try the previous choice first. This is opt-in per build
(`build(statement, like=<world hash>)`) and the source hash is in the cache key and the manifest, because it makes the result
depend on history. The default build has no `soft` and depends on the statement alone.

### 3.7 Overrides, the report, the creation record, the attempts log, compile

**Overrides.** The statement's `overrides` (02) each name a target id and a field. `gen/overrides.py` resolves each target's
owning layer from the format's id registry (the kind prefix of an id names its layer: 01), and so its stage. The orchestrator
passes a stage only its own overrides; the generic step `apply_overrides(layer, overrides) -> (layer, events)` runs **after
`make` and before `check`** (and again after every `repair` of that stage), sets each target's origin to `override`, and records
`{target, field, before, after, reason}`. A target that does not exist raises `OverrideTargetMissing` with the id and the ids
nearest to it, unless the override says `optional: true`; then it is recorded as skipped. An override's bytes are in its stage's
cache key only, so an override on a lake's fish rebuilds `ecology` and nothing upstream. An override cannot name a field outside
its stage's `writes`. A stage may refuse an override type it cannot honour consistently (changing a parcel's cells by override
is a settlement lever, not a field edit): 02 lists which fields are overridable.

**The report** (`report.json`; fields 01's). Written always, refused or not. Per stage: variant, cache hit or built, input and
output hashes, every finding (check, kind, level, ok, value, bound, about, waived), every pin with its outcome (`met`,
`met by repair`, `refused`, `waived`), counts of facts by origin, and the stage's measures (what describes the world: people, food
and heat margins, a lake's area). Overall: the verdict, the attempt number, the refusal if any.

**The creation record** (`creation.jsonl`; `world_as_built.md` §2.6). One JSON object a line, in order; the orchestrator adds
`n` (a counter), `stage`, `part` to each. Event kinds this document fixes (01 fixes their fields):

| Kind | Emitted by | Holds |
|---|---|---|
| `stage` | orchestrator | stage, variant, cache key, `hit` or `built`, input hashes, output hash, steps counted (never wall time in the hashed record; time goes to a side file `timing.json` outside the world's hash) |
| `origin` | stage (in `Made.events`) | id, field, origin; batched by layer where a whole layer shares one origin |
| `explored` | stage | the decision's id, how many candidates, the measure each scored (or its summary above a size), the rank of the chosen |
| `repair` | orchestrator | the finding, the request, before and after, round, or `cannot` with pins |
| `override` | orchestrator | target, field, before, after, reason, or `skipped` |
| `check` | orchestrator | the finding as in the report |
| `attempt` | orchestrator | this build's line in the attempts log |

The record is part of the built world and hashed with it; it must therefore be deterministic, which is why it carries counts and
not times.

**The attempts log.** `<store>/attempts/<statement hash>.jsonl`, append only, one line per call to `build`, kept or not:
`{n, statement, seed, key_scheme, release, stage_hashes, defs, reached, outcome, refusal?, filter?, measures, world?, when}`.
`outcome` is `kept`, `refused` or `set_aside`. `set_aside` is written by the caller when an **outcome filter** drops a world
that passed (`gen.build(..., keep_if=named_filter)`): the filter has a name and its source hash is logged, so
`make_water_worlds.py`'s silent `ok()` (`world_as_built.md` §2.6) becomes a logged, named selection. `when` is wall time and is
allowed here because the log is not hashed. A kept world's manifest holds its `n`. Because the statement hash keys the file,
two statements that differ only in seed have two logs; `gen.attempts(statement, across_seeds=True)` joins them on the statement
hash taken without `setting.seed`, which is the view the range report needs.

**Compile.** `gen/compile.py: compile_world(view of the built world) -> dict` writes today's `world.yaml` form from the layers.
It is a pure function, declares its reads (§3.3), and is the only code that knows both formats. `finish` runs after compile
while the engine still reads `world.yaml` (§3.16).

### 3.8 The cache

- **Key.** For a stage (or a part): sha256 of the canonical JSON of

  ```
  {format: <world format version>, key_scheme: <n>, stage: name, variant: name, code: <stage hash, §3.11>,
   defs: <hash of the definitions slice the stage reads, §3.13>, statement: <hash of the statement parts it declares>,
   seed: <setting.seed>, up: {layer: hash for each layer it declares reads of}, overrides: <hash>, repairs: [<request hashes applied
   to this stage, in order>], soft: <source layer hash or null>}
  ```

  A stage that does not declare `statement.setting.seed` does not get the seed (the `by_hand` and `loaded` variants do not), so a
  hand land is shared by every seed.
- **Value.** The layer's files, its events, its findings, in `<store>/cache/<stage>/<key>/`. Content-addressed by the key;
  written to a temporary name and renamed, so two builds racing write the same bytes.
- **Safety rule.** A key that is too wide only costs a rebuild; a key that is too narrow serves a stale layer. So every
  component errs wide: the code hash covers the whole import closure (§3.11), and a stage that reads any part of a layer keys on
  the whole layer's hash. Narrowing (per field) is an optimisation 01 may add later, never the default.
- **Verification.** `gen build --verify` rebuilds every stage ignoring the cache and compares hashes with what the cache holds.
  The golden test runs with the cache off. A cache hit is recorded as a hit in the creation record, so a world's record says
  which of its layers were built in this call.
- **What it gives.** The two-pass resize goes: pass 1 and pass 2 share the land by key (today the land is built twice per
  world, about 60 s of each 65 s build is land: *inferred* from the timing with and without people, not separately measured).
  `ladder_b13_gen` and `ladder_b13_ox_gen` share one land (measured identical today). Twenty people-seeds on one land build it
  once, provided the land's draws are keyed apart from the people's: today both read the one `seed` (§3.10 gives the statement
  `setting.seed` and an optional per-stage `seeds: {people: 7}`; 02 owns the key).
- **Not kept in git.** The cache is a local directory (`.c2cache/`, git-ignored) or the world store; it is always safe to delete.

### 3.9 The orchestrator's code

`cybertron2/gen/orchestrator.py`. This is close to the whole of it; `format` supplies `Layer`, `View`, `canonical`, `sha`,
`Store`; `gen/plan.py` supplies the stage registry. No import of `landgen`, `peoplegen`, `wild` or `engine`.

```python
from __future__ import annotations

from dataclasses import dataclass, field

from cybertron2.format import Layer, Store, View, canonical, sha, FORMAT_VERSION
from cybertron2.gen import compile as C, overrides as OV, versions as VS
from cybertron2.gen.contract import Cannot, Ctx, Finding, Made, RepairRequest, Stage
from cybertron2.gen.keys import KEY_SCHEME, Keys


class Refused(Exception):
    def __init__(self, stage, finding, tried, pins):
        self.stage, self.finding, self.tried, self.pins = stage, finding, tried, pins
        super().__init__(f"{finding.check}: {finding.text}")


@dataclass
class Step:
    stage: Stage
    variant: str
    key: str = ""
    layer: Layer | None = None
    findings: list[Finding] = field(default_factory=list)
    hit: bool = False
    repairs: list[str] = field(default_factory=list)        # hashes of the requests applied, in order
    seen: set[str] = field(default_factory=set)             # layer hashes held in this build (cycle detection)


def plan(statement: View, defs, stages: dict[str, Stage]) -> list[Step]:
    """The stages in an order that puts every writer before its readers, each with its variant. Raises at once, before anything
    is built, when a stage needs a layer whose variant is `absent` and has not declared the read optional."""
    live = [attach_parts(s, defs) for s in stages.values()]              # packs' parts joined to their stages (§3.5)
    order = toposort(live, edge=lambda a, b: any(layer_of(p) in a.owns for p in b.reads))   # ties by name; a cycle raises
    steps = [Step(s, s.choose(statement)) for s in order]
    absent = {l for st in steps if st.variant == "absent" for l in st.stage.owns}
    for st in steps:
        need = {layer_of(p) for p in st.stage.reads if not p.endswith("?")} & absent
        if need:
            raise Refused(st.stage.name, Finding(f"{st.stage.name}.needs", "design", "refuse", False,
                          text=f"{st.stage.name} needs {sorted(need)}, which this statement leaves out"), [], ())
    return steps


def build(statement_doc: dict, store: Store, *, cache=True, like: str | None = None, keep_if=None, rounds=None) -> "Built":
    """One attempt. Always writes a line to the attempts log; writes a built world only when it is kept."""
    defs = load_definitions(statement_doc)                               # the snapshot for this statement's packs (§3.13)
    statement = View(statement_doc)
    stages = registry()
    steps = plan(statement, defs, stages)
    rec = Record(statement_hash=sha(canonical(statement_doc)), defs=defs.hash, release=VS.RELEASE,
                 stage_hashes={s.stage.name: VS.stage_hash(s.stage, s.variant) for s in steps})
    budget = Rounds(rounds or defs.setting("gen.repair_rounds"))
    try:
        i = 0
        while i < len(steps):
            st = steps[i]
            run_step(st, steps[:i], statement, defs, store, rec, cache, like)
            back = settle(st, steps, i, statement, defs, store, rec, budget)   # -> index of a repaired stage, or None
            i = back + 1 if back is not None else i + 1                        # the repaired stage was re-checked inside settle
        world = assemble(steps, statement_doc, rec)                      # manifest, report, creation.jsonl, compiled world.yaml
        if keep_if is not None and not keep_if(View(world.report)):
            store.attempt(rec.line("set_aside", filter=name_and_hash(keep_if), measures=world.measures))
            return Built(kept=False, record=rec)
        h = store.put_world(world)                                       # content-addressed; a world already there is the same bytes
        store.attempt(rec.line("kept", world=h, measures=world.measures))
        return Built(kept=True, world=h, record=rec)
    except Refused as r:
        store.put_refusal_report(rec, steps, r)                          # the report is written, refused or not (fill and repair §8)
        store.attempt(rec.line("refused", reached=r.stage, refusal=refusal_data(r)))
        raise


def run_step(st: Step, before: list[Step], statement, defs, store, rec, cache, like) -> None:
    up = {l: s.layer for s in before for l in s.stage.owns}
    reads_up = sorted({layer_of(p) for p in st.stage.reads if not p.startswith("statement.")})
    ovs = OV.for_stage(statement, st.stage)                              # raises OverrideTargetMissing later, at apply
    st.key = sha(canonical({
        "format": FORMAT_VERSION, "key_scheme": KEY_SCHEME, "stage": st.stage.name, "variant": st.variant,
        "code": rec.stage_hashes[st.stage.name], "defs": defs.slice_hash(st.stage),
        "statement": sha(canonical(statement.only(st.stage.reads))), "up": {l: up[l].hash for l in reads_up if l in up},
        "overrides": sha(canonical(ovs)), "repairs": st.repairs, "soft": soft_hash(store, like, st.stage)}))
    got = store.cache_get(st.stage.name, st.key) if cache else None
    if got is not None:
        st.layer, st.findings, events, st.hit = got.layer, got.findings, got.events, True
    else:
        ctx = context(st, up, statement, defs, ovs, store, like)
        with pure(st.stage):                                             # §3.4's guards: no World, no packs.CURRENT, no clock
            made = st.stage.variants[st.variant].make(ctx)
            layer, ov_events = OV.apply(made.layer, ovs)
            findings = made.findings + st.stage.variants[st.variant].check(ctx, View(layer))
        check_declared(st.stage, ctx, layer)                             # reads ⊆ declared; layer's fields = declared writes (§3.3)
        st.layer, st.findings, events, st.hit = layer, findings, made.events + ov_events, False
        store.cache_put(st.stage.name, st.key, layer, findings, events)
    st.seen.add(st.layer.hash)
    rec.stage(st, events)


def settle(st: Step, steps, i, statement, defs, store, rec, budget) -> int | None:
    """Route this stage's failed checks. Returns the index of the stage that was repaired (the caller re-runs from the one
    after it), or None when the stage stands. Raises Refused."""
    fails = [f for f in st.findings if not f.ok and f.level == "refuse" and not f.waived]
    for f in fails:
        if f.request is None:
            raise Refused(st.stage.name, f, rec.tried(f.check), f.pins)
    if not fails:
        return None
    reqs = merge_requests(sorted((f for f in fails), key=lambda f: (index_of(steps, f.request.stage), f.request.lever,
                                                                    f.request.target, f.check)))
    f = reqs[0]                                                          # the earliest owning stage first
    j = index_of(steps, f.request.stage)
    owner = steps[j]
    if j > i:
        raise RuntimeError(f"{f.check} asks {owner.stage.name}, which runs after {st.stage.name}")   # a bug in the check
    if f.request.lever not in {l.name for l in owner.stage.levers}:
        raise RuntimeError(f"{f.check} asks for lever {f.request.lever}, which {owner.stage.name} does not declare")
    if not budget.take(f.request):
        raise Refused(st.stage.name, f, rec.tried(f.check), f.pins + f.request.pins)
    ctx = context(owner, {l: s.layer for s in steps[:j] for l in s.stage.owns}, statement, defs,
                  OV.for_stage(statement, owner.stage), store, None)
    with pure(owner.stage):
        out = owner.stage.variants[owner.variant].repair(ctx, View(owner.layer), f.request)
    if isinstance(out, Cannot):
        rec.repair(f, None, cannot=out)
        raise Refused(st.stage.name, f, rec.tried(f.check), f.pins + f.request.pins + out.pins)
    layer, ov_events = OV.apply(out.layer, OV.for_stage(statement, owner.stage))
    if layer.hash in owner.seen:
        raise Refused(st.stage.name, f, rec.tried(f.check) + [cycle_note(owner, layer)], f.pins + f.request.pins)
    check_moves(owner.stage, f.request.lever, owner.layer, layer)        # only the lever's declared fields changed
    rec.repair(f, out, before=owner.layer.hash, after=layer.hash)
    owner.layer = layer
    owner.repairs.append(sha(canonical(f.request)))
    owner.seen.add(layer.hash)
    owner.findings = out.findings + owner.stage.variants[owner.variant].check(ctx, View(layer))
    rec.stage(owner, out.events + ov_events, repaired=True)
    again = settle(owner, steps, j, statement, defs, store, rec, budget)  # the owner's own checks after its repair
    return again if again is not None else j
```

Left out for length and simple: `toposort`, `attach_parts`, `context` (builds a `Ctx` with recording views and `Keys(seed,
stage)`), `pure` (the guards), `check_declared`, `check_moves`, `merge_requests`, `Rounds`, `Record` (collects events and
renders `report.json`, `creation.jsonl` and the attempts line), `assemble` (calls `C.compile_world`, builds the manifest from
`Step.key`, hashes, variants and `VS`). Expected size: about 350 lines for this module, 150 for `plan.py`, 200 for `Record`.

Two behaviours worth naming:

- **A repair to stage `j` restarts the loop at `j + 1`.** Stages between `j + 1` and `i` are run again; each recomputes its key
  from its inputs and is a cache hit if nothing it reads changed. The orchestrator does not work out what is downstream: the
  keys do.
- **A repaired layer is not cached under the unrepaired key.** `repairs` is in the key, so "land with one control point added
  for Meresby's lake" has its own entry, and a second build of the same statement replays the same repairs as cache hits.

#### One history as one stage ([[Q-45 The generation redesign|Q-45]] decision 4)

Under one history, the stages `settlement`, `holdings`, `people`, `livelihoods` and `ecology` are replaced in the plan by one
stage, `history`, with `owns = ("places", "society", "people", "livelihoods", "ecology")`. Nothing above changes: `Stage.owns`
is already a tuple, `Made.layer` becomes a bundle of the five layers (`format.Layer` holds named files), `check` returns
findings across them, the cache key covers the bundle, and the manifest still lists five layers with five hashes, each naming
`history` as its stage.

Inside, the stage is generation_redesign §4.5's graph of keyed decisions. The contract gives it what that graph needs:

| §4.5 asks | The contract gives |
|---|---|
| each decision a node with inputs, keyed candidates, constraints | `gen/decide.py` (below), on `Keys.order`; the solver already exists for people (`peoplegen/solver.py`, `Var`, `Trail`) |
| backtrack to the nearest unpinned upstream decision | inside the stage this is the solver's backjumping; across stages it is a `RepairRequest` (to `land` or `features`, which stay their own stages because the land's fields are global) |
| idempotent | rule 1 of §3.2 |
| incremental: only the nodes whose inputs changed are remade | between stages, the cache; inside the stage, `ctx.soft` (the previous build's decisions tried first) and a per-decision memo the stage may keep in its own cache entry |
| stable under edits; the report lists what moved | `ctx.soft`, and `explored` and `origin` events; a build with `like=` records each decision that differs from the previous world's |
| refusal of a pin, with the pins it conflicts with | `Cannot.pins`, `Refused.pins` |

```python
# cybertron2/gen/decide.py: the shared form of a keyed decision, for any stage that searches
@dataclass
class Decision:
    id: str                                            # "site:meresby", "parents:person:ann-of-meresby"
    reads: tuple[str, ...]                             # ids of the decisions it depends on
    pins: tuple[Pin, ...]
    candidates: Callable[[Mapping[str, Any]], Sequence[tuple[Any, float]]]   # (value, weight), given the upstream choices
    fits: Callable[[Any, Mapping[str, Any]], "bool | Conflict"]              # a Conflict names the decisions to blame

def solve(decisions: Sequence[Decision], keys: Keys, soft: Mapping[str, Any] | None, budget) -> "Solved | Unsat":
    """First fitting candidate in keyed order (soft choice first when given); on a dead end, jump back to the nearest unpinned
    decision named in the conflict. Unsat carries the pins in conflict. Emits one `explored` event per decision."""
```

So the linear plan and the one-history plan are two registries of stages over the same contract, orchestrator, cache and
artefacts, and a statement could name which plan it wants (`setting.plan: linear | history`) while both exist. The one real cost
of the history stage is the cache: five layers are remade together, so an edit to one household rebuilds the whole stage unless
its internal memo works. That is the stage's problem, not the orchestrator's.

### 3.10 Keys and determinism

**One scheme, in `cybertron2/format/keys.py`** (shared, because the engine's run-time draws should come to it too; §4 step 6).
It is scheme 2's semantics (one draw per key, keyed orders) with scheme 1's hash and a safe encoding.

```python
KEY_SCHEME = 2            # 1 names today's mixed schemes, kept behind the flag below

def _digest(parts: tuple) -> bytes:
    """sha256 over a length-prefixed, typed encoding of the parts: no separator to collide on, and 8 != 8.0 != "8"."""
    h = hashlib.sha256()
    for p in parts:
        if isinstance(p, bool):    b = b"b" + (b"1" if p else b"0")
        elif isinstance(p, int):   b = b"i" + str(p).encode()
        elif isinstance(p, float): b = b"f" + p.hex().encode()          # exact; never repr-dependent
        elif isinstance(p, str):   b = b"s" + p.encode("utf-8")
        elif isinstance(p, tuple): b = b"t" + _digest(p)
        else: raise TypeError(f"a key part must be bool, int, float, str or tuple, not {type(p).__name__}")
        h.update(len(b).to_bytes(4, "big")); h.update(b)
    return h.digest()

def key(seed: int, stage: str, entity: str, purpose: str, *more) -> bytes:
    """The key of one decision: the world's seed, the stage (or stage/part), the entity's id, what the draw is for."""
    return _digest((KEY_SCHEME, seed, stage, entity, purpose, *more))

def u(k: bytes) -> float:                 # one uniform in (0, 1)
    return (int.from_bytes(k[:8], "big") + 0.5) / 2.0 ** 64
def integer(k: bytes, lo: int, hi: int) -> int: ...
def order(k: bytes, cands: Sequence[tuple[Any, float]], name=repr) -> list: ...   # Efraimidis-Spirakis; ties by name(c)
def pick(k: bytes, cands) -> Any: ...
def field(k: bytes) -> np.random.Generator:   # a numpy stream, for ONE array (a noise lattice): the array is the entity
    return np.random.Generator(np.random.PCG64(int.from_bytes(k[:16], "big")))

class Keys:
    """Bound to (seed, stage) by the orchestrator; a stage cannot draw under another stage's name."""
    def __init__(self, seed: int, stage: str): ...
    def u(self, entity: str, purpose: str, *more) -> float: ...
    def order(self, entity, purpose, cands, *more) -> list: ...
    def pick(self, entity, purpose, cands, *more): ...
    def integer(self, entity, purpose, lo, hi, *more) -> int: ...
    def field(self, entity, purpose, *more) -> np.random.Generator: ...
```

Rules:

1. **One decision, one key.** No `random.Random` stream is handed out. The only stream is `field`, for one array whose every
   element is the same kind of draw (a lattice of gradients); the array is its entity. `write.py:363`'s one stream for all lines
   becomes `keys.pick(household_id, "trade", ...)` per household.
2. **Entity ids are the world's ids** (01): stated names or `<kind>:<parent>:<key>`, never an index, never a name a later stage
   chooses ([[W-53 Floodplains in the generator|W-53]]).
3. **Retries are keyed as purposes,** not as counters that select a world: where a stage must try candidates it uses `order`
   (all candidates in keyed order, first fit) and records `explored`. `tree_forward`'s `k` and `j` (scheme 4) are the pattern
   this replaces; while the forward variant survives it keeps them and logs each try as an explored candidate.
4. **Seeds per stage.** `setting.seed` is the default for all; `setting.seeds: {people: 7}` overrides one stage's seed, which
   gives "same land, different people" by statement (research 05 A9) and keeps the land's cache key unmoved.
5. **numpy's generator is pinned by name** (`PCG64`), not `default_rng`, whose algorithm numpy may change. The manifest records
   numpy's and Python's versions; the golden test says which versions its hashes were taken on (§5).
6. **The scheme number is in every key,** in the manifest and in the cache key. A new scheme is a new number and a release bump.

**Reconciling the two `keyed.py` files.** `peoplegen/keyed.py`'s `u`, `order`, `pick` and `landgen/keyed.py`'s `rng`, `nprng`
both become thin modules over `format.keys`, each with two modes chosen by the key scheme in force:

- scheme 1 (legacy): exactly today's bytes (blake2b with `\x1f` for people; sha256 with `|` and a stream for land), so every
  world is byte-identical while stages are wrapped (§4 steps 1 to 3);
- scheme 2: the functions above; `landgen.keyed.rng` does not exist in scheme 2, so each of its 9 call sites is rewritten to
  per-decision draws when its stage moves.

`engine/livelihoods.keyed` (scheme 3) and `engine/generate.py`'s `Random(str)` (scheme 4) go the same way when `livelihoods`
and `people` become stages. `World.rng` (scheme 5) is the engine's and stays until 37.4 moves it (it changes replays: a decision
like feature_packages.md open question 4). The switch from scheme 1 to 2 changes every generated world: it is done once, per
stage as that stage is rebuilt anyway (features, places as cells, livelihoods), each time with a release bump and the golden
worlds re-recorded; never as a change of its own to a stage that is otherwise untouched.

**Determinism tests** (`tests/test_gen_determinism.py`). Three, because the measurement in §2.5 shows hash-seed sampling alone
is weak:

1. **A lint, not a sample.** An AST pass over `cybertron2/gen`, `landgen`, `peoplegen`, `wild/areas.py`, `format`, `defs`
   that fails on: iteration over a `set`, `frozenset` or set comprehension that is not directly inside `sorted(...)`, `len`,
   `any`, `all`, `sum` of numbers, `min`/`max` **without** `key=`, or a membership test; `max`/`min` with `key=` over anything
   that is not a list or tuple in a fixed order (this is `write.py:82`); `hash(`; `id(` used as a dict key; `dict` built from a
   set. Allow-listed lines carry a comment saying why the order cannot matter. It would have flagged `write.py:82`,
   `roads.py:39` (`return set(out)`), `settle.py:404`.
2. **Processes.** Every generated statement in the repository (4 today: `twin_bays_gen`, `ladder_b00_gen`, `ladder_b13_gen`,
   `ladder_b13_ox_gen`; later every statement under `statements/`) is built in fresh processes under **`PYTHONHASHSEED` 0 to 15**
   and the layer hashes compared: all layers, the report and the creation record, not `nodes` alone. Sixteen, because the one
   known fault showed in 2 of 11. With the cache off it is slow (about 65 s a build today), so: the land is built once per hash
   seed and statement; the test is marked slow and runs in the full suite and before any golden record; a fast form (hash seeds
   0, 1, 9; one statement) runs always.
3. **Order and reuse.** §3.4's order-independence test; and a cached build equals an uncached one (`--verify`).

`landgen/write.py:82` is fixed first, in its own commit, by counting in a fixed order (first occurrence on a tie, as the 16 Nov
fix did for terrain: the test's docstring at `test_cybertron2_landgen.py:317`). That changes `ladder_b13_gen`'s world under the
hash seeds where the tie fell the other way; since no committed output of it is byte-checked (*inferred*), nothing else moves.

**Golden worlds and the release number.**

- `tests/golden/worlds.json`: for each golden statement, `{statement: <path>, statement_hash, release, key_scheme, python,
  numpy, layers: {name: hash}, world: hash}`.
- `tests/test_gen_golden.py` builds each (cache off) and compares layer by layer. On a difference it fails with the layers that
  moved and the first differing field (`format.diff`), and says: "the generator's output changed; if intended, bump
  `gen/RELEASE` and record why".
- `cybertron2/gen/RELEASE`: one integer. `cybertron2/gen/RELEASES.md`: one line per number: date, what changed in the output,
  which golden layers moved, the decision or work item. `python -m cybertron2.gen golden --record` rewrites `worlds.json` and
  **refuses unless `RELEASE` is greater than the release recorded there and `RELEASES.md` has a line for it**. So the number
  moves exactly when some golden world's bytes move, and never silently (`world_as_built.md` §2.4).
- **Which worlds.** Golden worlds are a regression pin, not an acceptance set, so choosing them cannot fit anything. The set:
  the four generated statements above, then every statement a test or a published run depends on, as they are converted (02),
  and at least one for each variant of each stage (a hand world, a loaded land, the backward people, a world with the wild
  pack). A stage variant with no golden world fails a coverage test.
- **Platform.** Floating-point results can differ across numpy builds. The golden hashes are recorded on the CI image; the test
  compares exactly there and, on any other `(python, numpy)` pair, compares and reports without failing. Whether layers should
  be rounded at the boundary so that hashes are robust is 01's (§6, question 5).

### 3.11 Versions

Four numbers, kept apart (`world_as_built.md` §2.4), all computed in `cybertron2/gen/versions.py` and `cybertron2/format/code.py`.

**(a) Stage hash: the code that made a layer.** For a stage and variant:

1. Take the roots: `Variant.modules` and the modules of its parts.
2. Compute the **static import closure** inside `cybertron2`: parse each module with `ast`, collect every `import` and
   `from ... import` at any depth (function-level imports count: 162 of the engine's are, feature_packages.md's inventory),
   resolve relative imports, follow only `cybertron2.*`. (`format/code.py: closure(roots) -> list[str]`; the script used for
   §2.3 is this function.)
3. Hash, in sorted order, `(module name, sha256 of the file's bytes)` for each module in the closure, plus any data file the
   stage declares (`Variant.data_files`: a names list, a table in YAML), plus `KEY_SCHEME`.

   Raw bytes, not a normalised AST: a comment edit then changes the hash and costs a rebuild, which is the safe side (§3.8),
   and avoids a normaliser that could hide a real change.
4. **A test keeps the closure honest** (`tests/test_gen_versions.py`): each golden statement is built in a subprocess; the
   `cybertron2.*` modules in `sys.modules` afterwards, attributed to stages by an import hook that records which stage was
   running, must be a subset of that stage's static closure. A dynamic import (`importlib`, `__import__`) that escapes the
   closure fails here. The lint of §3.4 also bans `importlib` in `gen`.

While stages wrap today's code the closures are wide (`landgen.write` reaches the engine), so stage hashes move more often than
they should. That is correct, and it is a measure of the cut's progress: `gen versions --closure` prints each stage's closure
size, and the number falling is the package cut landing.

**(b) Generator release number.** §3.10. In the manifest with the stage hashes: the hashes say "exactly this code", the number
says "this many output-changing changes", which is what a person compares.

**(c) Definitions hash.** §3.13.

**(d) Engine `code_sha`, narrowed.** In `engine/journal.py:57-68`:

- keep `modules` and `code_sha` as they are (old runs and the resume check read them);
- add `engine_sha`: the hash, as in (a), over the closure of `cybertron2.engine.run` and `cybertron2.engine.__main__`; and
  `gen_sha` is not recorded by the run at all (the run records its world's manifest instead);
- the resume check (`journal.py:126-128`) compares `engine_sha` when the first segment has one, else `code_sha`; the `segments`
  table's `code_sha` column takes `engine_sha` for new runs (a column's meaning changing: recorded in the journal's `schema`
  number, `journal.py:185`).

Today that closure still contains `landgen.gate_check`, `landgen.gates`, `peoplegen.world` (through `engine.generate`),
`capacity.model` (through `run.day0_capacity`, `run.py:813`) and so most of the generator; after §3.16 and §3.12's moves it is
`engine` + `defs` + `format` + the engine halves of packs. Until then `engine_sha` is honest and wide.

**In the manifest** (01 owns the fields; this is what the orchestrator supplies):

```json
{"format": 1,
 "generator": {"release": 7, "key_scheme": 2, "git": "4e9dd9b4", "dirty": false, "python": "3.13.1", "numpy": "2.2.0",
               "stages": {"land":     {"variant": "generated", "code": "9f3a…", "key": "51c0…", "layers": {"land/cells.npz": "aa01…"}, "status": "done", "hit": true},
                          "features": {"variant": "generated", "code": "17be…", "key": "0d44…", "layers": {"land/features.json": "c2f9…"}, "status": "done", "repairs": 1},
                          "people":   {"variant": "backward",  "code": "6610…", "key": "e3a7…", "layers": {"people.json": "4b1d…"}, "status": "done"},
                          "finish":   {"variant": "gate", "code": "88d2…", "status": "done"}}},
 "definitions": {"hash": "d1e5…", "packs": ["farming", "wild", "water"], "tables": {"ITEMS": "…", "TECHNIQUES": "…"}},
 "statement": "7c21…", "attempt": {"log": "attempts/7c21….jsonl", "n": 4},
 "admission": {"verdict": "pass", "rules": "5ab9…", "definitions": "d1e5…", "waived": [{"check": "P20", "reason": "the graded goal line, [[D5-1 Monoculture benchmark runs seed the graded goal line, in the same…|D5-1]]"}]}}
```

### 3.12 The package cut

**Four packages and one direction.** Lower may never import higher.

```
0  cybertron2.format     the built world's shape: layers, views, ids, canonical bytes, hashes, keys, the store, code closures
1  cybertron2.defs       the definitions (tables), pack assembly, and rules: pure functions of definitions and plain records
2  cybertron2.capacity   the capacity model ([[D4-102 Carrying capacity is measured, by level, from the engine's own rules|D4-102]]), on defs' rules and a WorldView (§3.13); read by gen and by engine
3  cybertron2.gen        statement, orchestrator, stages      │  3  cybertron2.engine   load, state, verbs, processes, the run
   (with landgen, peoplegen as its libraries)                 │     (gen and engine are siblings: neither imports the other,
                                                              │      except gen.stages.finish → engine.admission, §3.16)
```

`infra` (model calls, privacy, publishing) is beside these and imported by `engine` and by the `describe` stage's store-filling
command only.

**Proposal says** capacity sits inside shared (`world_as_built.md` §2.5; the frame says `cybertron2/capacity/` "moves or is
re-exported" under `defs`). **This document recommends** it keeps its own package at a level of its own between `defs` and the
two users, because it is 2,400 lines with figures and a CLI, it depends on `defs.rules` and so cannot be below it, and making it
a level lets the import test say precisely what it may touch. The frame's intent (one model, shared, importing neither side) is
met.

**Every module, and where it goes.** "Stays" means the path does not change. A moved module leaves a one-line re-export at its
old path until every importer is changed (§4), so each move is a commit that changes no behaviour.

*`landgen/` (16)*

| Module | Goes to | Note |
|---|---|---|
| `keyed` | `format/keys.py` | the old module re-exports, with scheme 1 kept (§3.10) |
| `field`, `macro`, `physical`, `ecology`, `names`, `roads`, `picture`, `vocab` | stay, as `gen`'s land library | no engine import today; `vocab`'s tables that the engine or `wild.areas` also read (`PER_UNIT`, `GAME_PER_UNIT`, cover and texture codes) move to `defs` |
| `settle` | stays; its `engine.capacity`, `engine.forests`, `engine.data` imports (`:15-16`) become `defs` | its own `hearth_heat` (`:60`) and inverted capacity formula (`:306-321`) are replaced by `defs.rules` and `capacity` (05) |
| `write` | split: stage wrappers into `gen/stages/*.py`; `W.write` into `format`'s store; `checks` into the stages' `check`s; the people call into stage `people`; `_predators`, `_capacity_as_generated` into `ecology`'s and `holdings`' checks | the file ends empty and is removed |
| `economy` | `gen/checks/economy.py`, on `capacity` and `defs.rules` | its two `World` builds (`:57`, `:326`) go; `capacity.model`'s imports of it (`:309`, `:367`) are inverted (the shared part moves down into `capacity`) |
| `gate_check`, `gates` | `engine/admission/` (`people.py` for P1 to P21, `making.py`, `probe.py`) | they are engine code (§2.7, §3.16); `landgen.gate_check` stays as a CLI shim |
| `__init__`, `__main__` | `__main__` becomes a shim onto `python -m cybertron2.gen build` | |

*`peoplegen/` (13)*

| Module | Goes to | Note |
|---|---|---|
| `keyed` | `format/keys.py` (shim stays) | |
| `demog`, `genealogy`, `present`, `solver`, `stats`, `forward` | stay, as `gen`'s people library | no engine import; `solver` is the base of `gen/decide.py` |
| `world`, `write`, `examples` | stay; their `engine.generate` import becomes `gen/people/tree.py` + `defs` (below) | |
| `calibration`, `evaluate` | `gen/tools/` | scripts over the orchestrator; `calibration`'s copy of `write.py`'s people step goes |

*`engine/` modules that hold generation (the other engine modules stay)*

| Module | Goes to | Note |
|---|---|---|
| `generate.py` | split three ways: `Tree`, `simulate`, `tree_forward`, `build`, `spec_from_tree`, `main` → `gen/people/forward.py` (the `forward` variant); `to_days`, `born_day`, `stage`, `winters`, `kin` → `defs/rules/life.py` (the engine uses them at run time, `world.py:993`); `engine/generate.py` re-exports both until its importers move | removes the engine → `peoplegen` import (`:206`): the choice of forward or backward becomes `Stage.choose` |
| `founders.py` | `gen/livelihoods/founders.py` | imported only by `livelihoods.fill` (`:469`, `:486`); its `wild.*` imports become `defs` |
| `livelihoods.py` | split: `ROWS`, `HOLDINGS`, `CAST`, `SIZE_RULE`, the bands → `defs/livelihoods.py`; `fill`, `livelihood_line`, `keyed` → `gen/livelihoods/fill.py`; `holdings_of`, `_held_parcels`, `_ox_pairs` → `defs/rules/holdings.py` if the admission checks need them (they read `LV.HOLDINGS`, `gate_check.py:54`) | `CAST` is a run setting (`world_as_built.md` §2.1) and leaves the world |
| `capacity.py` | `defs/rules/keep.py` (`hearth_heat`, `wood_flow`, `node`, the constants) | the one heat rule; `settle.hearth_heat` is deleted |
| `data.py` | `defs/` (§3.13); `engine/data.py` re-exports | |
| `packs.py` | `defs/packs.py`; `CURRENT` stays behind in `engine/packs.py` as the engine's own state | |
| `gear.py`, `process.py`, `stores.py` | their `register_*` functions and row tables → `defs/units/{gear,process,stores}.py`; the run-time code stays | they are already written as units ([[D2-244 The engine's reworking into feature packages|D2-244]]) |
| `forests.py`, `renewal.py`, `yields.py`, `outcomes.py`, and the rule functions of `farm.py`, `night.py`, `life.py`, `waters.py`, `buildings.py` that `capacity` calls | the pure functions → `defs/rules/`; the engine modules import them back | only the functions `capacity` and `gen` call (listed in §2.3); the rest of each module stays |
| `world.py` | `load_spec`, `merge`, `renamed` → `format/legacy.py` (reading today's `world.yaml`); the drawing parts of `__init__` → stages (06); `World` stays | |
| `schema.py` | stays (it versions `World.s`) | |
| `wild.py`, `waters.py`, `climate.py` | stay; their day-0 seeding → stage `ecology`, `climate` (06, 04) | |

*`wild/` (14)*

| Module | Goes to |
|---|---|
| `kinds`, `plants`, `switches` | `defs/wild/` (tables; `data.py` already imports them at module level) |
| `methods` | split: `build(TECHNIQUES, RESOURCES)` and its tables → `defs/wild/methods.py`; `seed_by_land` → stage `livelihoods`; its run-time functions stay |
| `ecology`, `runs`, `loads`, `diseases` | `defs/rules/wild/` (pure models, numpy only): the same step function runs the engine's day and the `ecology` stage's spin-up, which is what makes spin-up without a `World` possible (06) |
| `areas` | `gen/settlement/areas.py` (it imports `landgen.vocab`, `landgen.field`) |
| `gear`, `river`, `water`, `willow` | stay with the engine (feature code; they import the engine) |

*`capacity/` (15)*: stays as a package; its imports of `engine.*` become `defs.*`; `world_of` (`model.py:58-64`) takes a
`WorldView` (§3.13); `figures`, `__main__`, `retro`, `ladder` (tools that read runs) may keep importing the engine and are
placed in `capacity/tools/`, outside the level-2 rule.

*New*: `cybertron2/format/{__init__,layers,view,ids,canonical,keys,store,code,legacy,diff}.py`;
`cybertron2/gen/{__init__,__main__,contract,plan,orchestrator,overrides,record,versions,compile,decide,golden}.py`,
`gen/stages/{resolve,land,features,climate,settlement,describe,holdings,people,livelihoods,ecology,finish,parted}.py`;
`cybertron2/engine/admission/`; `cybertron2/engine/reads.py`.

*Outside the cut*: the old top-level files (§2.3), `cybertron2/specs/*.py` (the 23 scripts: retired by 02), `publish_hf.py`,
`infra/`.

### 3.13 `defs`: what moves out of `engine/data.py`, and how the engine keeps working

**What `defs` holds.**

- `defs/tables/*.py`: the 56 data tables of `data.py` (§2.5), split by subject (items, crops, covers and resources, forests,
  fittings and rooms, techniques, physics, climate, herds, life, ...) so that sessions stop meeting in one 1,400-line file
  (it is in 75 of 208 engine commits: feature_packages.md §11).
- `defs/units/`, `defs/wild/`: the row sources that register into those tables.
- `defs/assemble.py`: builds the full tables once, in a fixed order, by calling each unit's `register_*`; this is
  `data.py:129-133, :271-275, :1373-1400` made explicit. It is the only place registration order lives.
- `defs/packs.py`: `on(row, packs)`, `of(spec)`, `DEFAULT_ON`, with `packs` always passed.
- `defs/rules/`: pure rule functions (soil, growth, renewal, yields, heat, keeping, life stages, the wild step). A rule takes
  the tables it needs and plain records; it never takes a `World`.
- `defs/units_of_measure.py`: the declared conversions from SI in the land to engine units (the frame's rule; [[W-96 Space unified everywhere|W-96]]).
- `defs/__init__.py`: `Definitions`, below.

```python
@dataclass(frozen=True)
class Definitions:
    packs: tuple[str, ...]
    tables: Mapping[str, Any]          # read-only views of the assembled tables, filtered to rows that are on
    hash: str                          # over every table, before filtering (so two worlds with different packs share it)
    table_hashes: Mapping[str, str]
    def on(self, row) -> bool: ...
    def slice_hash(self, stage) -> str:    # the hash of the tables a stage declares in its reads ("defs.TECHNIQUES")
        ...
    def setting(self, name): ...       # numbers that are definitions, e.g. "gen.repair_rounds"
```

**The definitions hash.** sha256 over the canonical JSON of every assembled table: keys as strings and sorted, sets sorted,
tuples as lists, floats by `repr`, and **a callable or any other object is an error**, not `str(x)`: a table with a function in
it cannot be bound to a world (§2.5 found 35 such, all sign tables, which are the engine's and stay out of `defs`). A test
asserts every `defs` table hashes, and that the hash is equal across two processes with different hash seeds. The world's
manifest holds the hash and the per-table hashes; the run holds the same; the engine at load compares them and, on a
difference, names the tables that differ. Whether a difference refuses the run or only warns is 06's and Zach's (§6, question 6).

**How the engine keeps working.** In order, each step a commit that changes no behaviour:

1. `defs` is created and `engine/data.py` becomes `from cybertron2.defs.assembled import *` plus the names it defined
   (`keep_nights`, `base_spoil`, `_arg`). Every `from cybertron2.engine.data import X` (hundreds of sites) keeps working. The
   test: `frozen_tables()`'s `data.py` part is equal, table by table, before and after (compared by the canonical JSON above).
2. The same for `engine/packs.py`, `engine/capacity.py`, and each rule function moved: the engine module keeps a name that
   points at `defs`.
3. New code imports from `defs`. Old imports are changed when a file is next edited (the strangler pattern feature_packages.md
   §10 recommends), and the import test's allow-list counts them down.
4. **Object identity is kept.** `engine.data.TECHNIQUES is defs.assembled.TECHNIQUES`. Code that mutates a table at import
   (the `register_*` calls) runs inside `defs.assemble` only; a test asserts no table changes after `defs` is imported
   (hash before any engine import = hash after importing every engine module).

**The capacity package as the shared model ([[D4-102 Carrying capacity is measured, by level, from the engine's own rules|D4-102]]).** One model per quantity means the allocator (`settle.py:306-321`), the
generator's checks (`write.py:570-583, :630-641`), `economy.check` and the run's day 0 (`run.day0_capacity`) all call
`capacity.analyse`. For that it must run on a built world without an engine `World`:

```python
# cybertron2/format/worldview.py
class WorldView(Protocol):
    """What the capacity model reads of a world (measured in §2.3). The engine's World satisfies it as it is."""
    s: Mapping[str, Any]            # parcels, people, nodes, containers, buildings, herds, institutions, roads
    p: Mapping[str, Any]            # the world's physics numbers
    d: int
    season_len: int
    def year_days(self) -> int: ...
    def calendar(self, day: int | None = None) -> dict: ...
    def cold(self, day: int) -> Any: ...
    def living(self) -> list: ...
    def homes(self, *a) -> Any: ...
    def claims_on(self, *a) -> Any: ...
```

`gen/worldview.py` provides `BuiltWorldView(layers, defs)`, which presents the built world's layers in that shape. The hard
part is that `s["parcels"]` there must hold what `World.__init__` computes today (resources by pack, forests, default grass).
Under decision 1 those are in the built world (the load is a read), so the view is a renaming. Until 06's work lands they are
not, and the view cannot be exact. So the honest order is: `capacity` moves to `defs` imports first (no behaviour change, an
engine `World` still passed in, the generator's World-building recorded on the allow-list); `BuiltWorldView` replaces the
`World` only when the stocks are made by stages. The weather that `capacity/cal.py` reads through `w.cold` and `w.calendar` is
the engine's driven climate (`engine/climate.py`): its pure core must be a `defs` rule for the view to answer; that is 04's
climate stage and 06's engine half ([[D2-220 The weather takes each place's climate from the generated land|D2-220]]).

### 3.14 The import rule, as a test

`tests/test_import_layers.py`, using `format.code`'s AST walk (function-level imports included):

```python
LEVEL = {"format": 0, "defs": 1, "capacity": 2, "gen": 3, "landgen": 3, "peoplegen": 3, "engine": 3, "infra": 3}
SIDE  = {"gen": "gen", "landgen": "gen", "peoplegen": "gen", "engine": "engine"}
ALLOWED_CROSS = {("cybertron2.gen.stages.finish", "cybertron2.engine.admission")}     # the one door (§3.16)

def violations() -> list[tuple[str, str, int]]:
    out = []
    for mod, target, line in edges():                       # every cybertron2 -> cybertron2 import, any depth
        a, b = package(mod), package(target)
        if LEVEL[b] > LEVEL[a]:                             out.append((mod, target, line))     # lower imports higher
        elif SIDE.get(a) and SIDE.get(b) and SIDE[a] != SIDE[b] and (mod, target) not in ALLOWED_CROSS:
                                                            out.append((mod, target, line))     # gen <-> engine
    return out

def test_no_new_violation():
    known = load("tests/import_allow.txt")                  # "module -> target" lines, each with the work item that removes it
    now = {f"{m} -> {t}" for m, t, _ in violations()}
    assert now <= known, sorted(now - known)                # nothing new
    assert known <= now, f"fixed, remove from the list: {sorted(known - now)}"   # the list only shrinks
```

- It is a **ratchet**: on the day it lands the allow-list is today's graph (§2.3: every generator → engine import, both engine →
  generator imports, `capacity` → engine, `engine`/`defs` → `wild` feature modules as they are placed), and it passes. Every
  work item that removes an edge removes its line. A new edge fails.
- `wild/` is classified per module (§3.12's table), since the folder holds three levels until it is split.
- A second assertion: no module-level import cycle within a package, and none at any depth between packages. This ends the
  `run → gate_check → gates → run` loop for good.
- Packs (when they exist as folders): `packages/<name>/gen.py` is side `gen`, `packages/<name>/defs.py` is level 1, everything
  else in the folder is side `engine`. The test reads the role from the file name.

### 3.15 Designed together with feature packages ([[D2-244 The engine's reworking into feature packages|D2-244]])

feature_packages.md cuts the engine **by feature** (a core and about 22 packages; P1: the core never imports a package). This
document cuts the repository **by phase** (making a world; running one). [[D2-244 The engine's reworking into feature packages|D2-244]] postponed the first and asks that every engine
change keep to its seams. The two are one grid:

| | `defs` (level 1) | `gen` side | `engine` side |
|---|---|---|---|
| **core** | `defs/tables`, `defs/rules`, `defs/packs.py`, the kind registry's schema fragments (feature_packages §2.1), `format` | `gen/` orchestrator and the stages every world has | `engine/core` (feature_packages §3) |
| **package X** | `packages/X/defs.py`: its rows, species, physics numbers, schema fragment, and the pure rules both sides call | `packages/X/gen.py`: its `GenPart`s (§3.5), their checks and levers | `packages/X/{kinds,prims,phases,yields,signs,prompt,...}.py`: everything in feature_packages §4.1 except `data.py` and the drawing half of `seed.py` |

What that means, point by point, against feature_packages.md:

- **§4.1's folder gains one file and splits one.** `data.py` becomes `defs.py` (same content, but importable by the generator
  without importing the engine); `seed.py` splits into `gen.py` (what is drawn or decided) and a load step that only reads.
  Under `world_as_built.md` principle 2, `Seed(...)` in the manifest should register a **reader** of the pack's section of the
  built world, and feature_packages §4.3's row "`seed`: 27 inline steps in `World.__init__`" becomes "27 steps, the drawing ones
  moved to `GenPart`s". This is the one change this design asks of feature_packages.md's manifest.
- **§4.2's manifest stays the engine's,** and lives on the engine side (it names verbs, phases, signs). A second, small
  manifest on the `defs` side lists what both phases need: `PACKS[name] = {requires, optional, standard, tables, schema, gen:
  "<dotted name>", capacity: "<dotted name>"}`. The engine's `Package(...)` reads its `requires` from there, so they cannot
  disagree. `capacity=CAPACITY` (the pack's declarations to the capacity model, §4.3's slot) belongs on the `defs` side, since
  the generator's checks call the capacity model too.
- **P5's `requires` and `unless`** apply to `GenPart`s exactly as to rows (§3.5). **P7** (a pack off is a clean null arm) then
  holds for the built world, not only the run: the layers differ by the pack's sections, and keyed draws elsewhere do not move.
- **P6 (nothing positional)** is the same rule as this package's ids and keys.
- **§2.6's grid choice** (cells as the base space) is `world_as_built.md` decision 3; the kind registry's `place` field then
  carries cell groupings, and `format`'s id registry and the kind registry should be one table (kind → layer → id prefix →
  place form). That is 01's and feature_packages phase 1's to agree; flagged in §6, question 8.
- **§8's "Import layers" test** and §3.14's are one test with two axes (level and side; core and package). Built once, here,
  with the package axis added when phase 1 lands.
- **§9's order.** feature_packages phase 1 (registries, no code moved) and this cut's first steps (`format`, `defs` with
  re-exports, the import ratchet) do not conflict: both add beside the old paths. They do meet in `engine/data.py`, which both
  split. Recommended: `defs/tables/` is split **by the package list of feature_packages §7 from the start** (a file per
  eventual package: `defs/tables/farming.py`, `animals.py`, `water.py`, ...), so the later move of a package is a `git mv` of
  one file to `packages/X/defs.py` and no row is sorted twice.
- **What must not happen meanwhile** ([[D2-244 The engine's reworking into feature packages|D2-244]]'s rule applied here): no generation step added to `World.__init__`; no new table
  in `engine/data.py` (it goes in `defs/tables/<package>.py`); a new feature's generation written as a `GenPart` in its own
  module, even while the feature's engine half still edits hub files.

### 3.16 The run gate as stage `finish`, and the engine's refusal without the generator

**Where the gate's code lives.** The gate asks "under this engine's rules, can these people do their work": it builds a `World`
and runs the engine's verbs (§2.7). It is engine code. It moves to `cybertron2/engine/admission/`:

```python
# cybertron2/engine/admission/__init__.py   (imports engine, defs, format; never gen)
RULES = "..."            # computed: format.code.closure_hash(["cybertron2.engine.admission"]), the admission rules' own hash

def admit(world, *, probe: bool = True, waive: Mapping[str, str] = ()) -> dict:
    """The people checks (P1 to P21), the making checks (M1 to M8) and, with probe, the dry probe, on a world as the engine
    would load it: a built world's View, or today's world.yaml dict. Returns {verdict, refuse, warn, report, waived, probe,
    rules: RULES, definitions: <hash>}. Deterministic; no model."""

def stamp_ok(manifest: Mapping, defs_hash: str) -> tuple[bool, str]:
    """Whether a built world's recorded admission still stands for this engine: the verdict is pass, and the rules hash and
    the definitions hash it was taken under are this engine's. Returns (ok, why not)."""
```

**Stage `finish`** (`gen/stages/finish.py`) is the one generator module allowed to import the engine, and only
`engine.admission` (§3.14). Its `make`:

1. compile `world.yaml` from the layers (§3.7);
2. call `admit(compiled, probe=True, waive=statement.checks.waive)`;
3. turn each result into a `Finding` (kind `design` for P and M checks; kind `run` for the probe's facts: [[D2-180 The generator's checks in two kinds|D2-180]]), attaching a
   `RepairRequest` where the check can name an owner: P3 (a household with no livelihood rows) → `livelihoods`; a making gate
   with no maker in reach → `livelihoods` or `holdings`; a holding's craft not known → `livelihoods` (05 owns the table);
4. write the `admission` block of the manifest (§3.11's example): verdict, `RULES`, the definitions hash, the waivers with
   their reasons, the probe summary.

So a refusal the gate would have given at run start is given at build, routed as a repair where one exists, and recorded. The
waivers move from the world file (`gate: {waive: ...}`) to the statement's `checks` part (02), and are copied into the manifest
verbatim.

**How the engine refuses an unchecked world, importing only itself.** `engine/run.py`'s `start_gate` becomes:

1. If the run has a built world: read its manifest. `stamp_ok(manifest, defs.hash)`.
   - ok: accept without re-running. Print "gate: pass (checked at build, rules 5ab9…)" and the waivers.
   - not ok because the rules or the definitions have changed since the world was built: **run `admit` now** (it is the
     engine's own code) and act on its verdict as today. Record in the run that the world was re-admitted under newer rules,
     and that its manifest's verdict was stale. (Under decision 2 the durable answer is to rebuild the world; the run does not
     wait for that.)
   - no `admission` block, or verdict `refuse`: refuse, unless `--ungated`, exactly as today (`run.py:854-857`).
2. If the run has only a legacy `world.yaml` (no manifest): run `admit` as today.
3. The "no paid model, not checked" exemption (`run.py:848`) stays a run-time matter: a built world is always admitted at
   build, so the exemption only ever applies to legacy files.

Neither path imports `gen`, `landgen` or `peoplegen`. `engine/run.py:847`'s import becomes `from cybertron2.engine import
admission`. `landgen/gate_check.py`'s CLI stays as a shim that calls `engine.admission`.

**Why a stamp is safe.** The manifest is inside the built world and the world is named by its content hash; a run names its
world by that hash (`world_as_built.md` §2.3). A hand-edited manifest is a different world with a different hash, and the engine
verifies layer hashes against the manifest at load (06). The stamp is trusted only together with the two hashes it names, so an
engine whose rules have moved never trusts an old verdict.

**What `finish` does not do.** It does not load the world into a full `World` for the run; it does not run a day. The dry
probe already builds a `World` inside `admit`; that is the "generator touches the engine only to check that a built world
loads" of `world_as_built.md` §2.5.

## 4. From today to the design

Each step is its own small series of commits on `main`. "Identical" means: for the four generated statements and every hand-made
world file a test loads, the compiled `world.yaml` (key-sorted canonical JSON), the cells and the report are byte-equal before
and after, in the 16-hash-seed test.

| # | Step | Worlds identical? | If not, what changes and how it is shown |
|---|---|---|---|
| 1 | Fix `write.py:82`; add the determinism lint and the 16-seed process test | No, for worlds with a tie in a parcel's position (known: `ladder_b13_gen`, under some hash seeds) | the test's before/after diff lists each parcel whose `land.position` settles; one line in the release notes (release 1) |
| 2 | `format/code.py` (closure), `tests/test_import_layers.py` with today's graph as the allow-list; `engine_sha` in `provenance()` | Yes | runs gain a field; the resume message changes only for new runs |
| 3 | `format` (layers, view, canonical, store) and the manifest, report fields, attempts log written by today's `write.generate` and by the three seed loops (world_as_built §10 step 1) | Yes for the world; new files beside it | |
| 4 | `defs` with `engine/data.py`, `packs.py`, `capacity.py` re-exporting; `defs.assemble`; the definitions hash | Yes | test: table-by-table equality of `frozen_tables()`'s data part |
| 5 | `gen/contract.py`, `plan.py`, `orchestrator.py`, `record.py`; stages as **wrappers** around today's functions (`land` = `P.build`, `settlement` = `ST.settle` + `R.build`, ... each returning a `Layer` cut from today's objects), key scheme 1, cache on; `python -m cybertron2.gen build`; `landgen.__main__` a shim | Yes | golden worlds recorded here (release 1). The two-pass resize is kept inside the wrapper at first, sharing the land by cache |
| 6 | `engine/admission/`; `start_gate` reads the stamp; stage `finish` | Yes | a run's first line names where the verdict came from |
| 7 | Split `engine/generate.py`, `livelihoods.py`, move `founders.py`; stage `people` chooses forward or backward; stage `livelihoods` calls `fill` | Yes for existing files; **generated worlds gain livelihood rows** (today they have none and the gate refuses them: survey §0.1) | release 2; the golden diff shows the new layer only |
| 8 | Declared reads and writes enforced (tests 1 to 3 of §3.3) | Yes | orphans found are findings ([[DV-4 A failed check is evidence|DV-4]]): each is fixed, or listed in OPEN with its owner |
| 9 | Purity: `ctx.defs` in place of `packs.CURRENT`; `_NETS` gone; the `World`-building checks moved to `capacity` on a `WorldView` as 06 allows | Yes where the model's inputs are unchanged; else a capacity number moves | a table of each check's value before and after on the golden worlds |
| 10 | Key scheme 2, stage by stage, each with that stage's redesign (04, 05, 06) | No, by design | release bump per stage; the range report (people, margins, lake areas across seeds) before and after, since a single world's change says nothing |
| 11 | Packs' `GenPart`s (wild populations, water's fish) as 06 builds `ecology` | No (06) | 06 |
| 12 | `defs/tables/` split by package; `wild/` split three ways; the allow-list near empty | Yes | |

Steps 1 to 6 need no decision beyond 1 and 10 and touch no world. Steps 2 and 4 are the ones feature_packages phase 1 can share.

## 5. Tests and acceptance

Written before the build. No threshold below is chosen so a particular world passes; where a number appears it is a count of
processes or a budget, not a bound on a world.

| Test | Passes when | On |
|---|---|---|
| `test_gen_determinism::lint` | no unordered-collection pattern outside the allow-list (§3.10) | the source |
| `::processes` | every layer, the report and the creation record are byte-equal across `PYTHONHASHSEED` 0 to 15 | every generated statement in the repository, **and five statements made for the test and not used to develop any stage**: a held-out set under `tests/statements/heldout/`, written by someone other than the stage's author, differing in configuration, size and packs |
| `::order` | A's layers equal whether built alone, after B, or before B, in one process | pairs from the golden and held-out sets |
| `::cache` | a build with the cache equals one without, layer by layer; a second build is all hits | golden and held-out |
| `test_gen_contract::reads_declared` | recorded reads ⊆ declared, for each stage and the compile | golden and held-out |
| `::orphans` | every read has an earlier writer; every write a later reader or a `for:` mark | the declarations |
| `::writes_complete` | a layer's fields = the stage's `writes` | golden and held-out |
| `::purity` | `packs.CURRENT` untouched; no `World` built outside `finish`; inputs' hashes unmoved | golden |
| `::repair_protocol` | with three stub stages: a request reaches the named lever; downstream is rebuilt and upstream is not; `Cannot` gives a refusal naming its pins; a repeated layer hash gives a cycle refusal; the budget gives a refusal that lists every try; an undeclared lever raises | stubs (no world) |
| `::overrides` | applied before the check; a missing target raises naming it; `optional` is skipped and recorded; an override on a late stage rebuilds nothing upstream (by cache hits) | stubs and one golden |
| `::attempts` | every `build` call appends exactly one line; a refusal's line holds stage, check and pins; a filtered world is `set_aside` with the filter's name | stubs |
| `test_gen_golden` | layer hashes equal `worlds.json`; `--record` refuses without a release bump and a notes line; every stage variant has a golden world | golden |
| `test_gen_versions::closure` | modules loaded while a stage runs ⊆ its static closure | golden |
| `::stage_hash` | editing a module outside a stage's closure leaves its hash; editing one inside moves it (done on a temporary copy of the tree) | the source |
| `::definitions_hash` | equal across two processes; raises on a callable; `engine.data.X is defs.X` for every table; no table changes after import | the source |
| `test_import_layers` | no new violation; the allow-list only shrinks; no cycle | the source |
| `test_admission` | `stamp_ok` accepts a matching stamp, rejects a changed rules hash, a changed definitions hash, a refusing verdict and a missing block; `engine.run` imports no `gen`, `landgen`, `peoplegen` (by the closure) | a golden world and edited copies |
| `test_one_history_fits` | a stub stage owning three layers plans, builds, caches, repairs and records as one stage, and the manifest lists three layers | stubs |

**Acceptance for the orchestrator as a whole** (step 5 of §4): the four generated statements build through `gen build` to
compiled worlds byte-identical to `write.generate`'s, under 16 hash seeds; a second build of each takes under a tenth of the
first (the cache; a ratio, measured and reported, not a tuned bound); `ladder_b13_gen` and `ladder_b13_ox_gen` share one land
entry; the held-out statements, never run before, build or refuse **by name**, and each refusal is recorded as a finding
(failures_as_evidence.md), not worked round.

**What a failure means.** A held-out statement that is refused is evidence about a stage's model and goes to that stage's
owner with its attempts line. A determinism failure blocks every golden record. A golden difference with no intended change is
a bug; with one, a release.

## 6. Open questions

| # | Question | Recommended default | Waits on |
|---|---|---|---|
| 1 | Does the key scheme change for all stages at once or stage by stage? | Stage by stage, each with that stage's redesign (§3.10), so no world changes twice for one reason | Zach (it changes every generated world once); [[QV-12 The generator redesign's ten decisions|QV-12]] |
| 2 | Is `capacity` its own level, or inside `defs`? | Its own level (§3.12) | the integrator; [[D4-102 Carrying capacity is measured, by level, from the engine's own rules|D4-102]]'s owner (37.4) |
| 3 | Is the engine's `World.rng` (scheme 5) brought to `format.keys`? | Yes, later, with feature_packages 1b's keyed notice draws, as one replay-breaking change | feature_packages.md open question 4; 37.4 |
| 4 | The repair budget's defaults (`rounds_total`, `rounds_per_request`) | 24 and 3 as working values; decided after the range report shows how many rounds real statements use | 04 and 05's levers existing; a range report |
| 5 | Are layers rounded at the boundary so hashes hold across numpy builds? | Yes for `float32` cells written with a fixed dtype and byte order; JSON floats rounded to a declared number of digits per field | 01 |
| 6 | A definitions mismatch between a world and the engine at load: refuse, or warn and re-admit? | Re-admit (run `admit`), warn, and record; refuse only if admission then refuses | Zach; 06; decision 2 |
| 7 | Soft pins (`like=`): on by default when a previous world of the same statement path exists? | Off by default; explicit | [[Q-45 The generation redesign|Q-45]]; generator_fill_repair.md |
| 8 | One id-and-kind registry shared by `format` and the feature packages' kind registry? | Yes, in `defs`, designed with feature_packages phase 1 | [[D2-244 The engine's reworking into feature packages|D2-244]] / [[L-133 The engine as feature packages postponed, kept in mind|L-133]]; 01 |
| 9 | Where the cache and attempts logs live when builds run on several machines | A local directory by default; the world store (decision 8) when one exists; the attempts log merged by appending | `world_as_built.md` decision 8 ([[W-25 Keeping each world's full 150 m land with it|W-25]]) |
| 10 | Do statements live under `cybertron2/specs/` or a new `statements/`? | A new top-level `statements/`, so `code_sha`-style hashes over `cybertron2/` stop seeing them | 02 |
| 11 | May a `GenPart` add a stage of its own, or only join one? | Only join one of the ten, until a pack needs otherwise | 06; feature_packages.md |
| 12 | Does `finish` always run the dry probe? | Yes at build (it is deterministic and model-free); the run never needs it | 05 (the gate's rules as constraints) |

## 7. Work items

Owner sessions as in the frame ([[D2-237 Code changes live under a thread|D2-237]]): **c2viz** the orchestrator, format seam and people seam; **37.2** land and generator
stages; **37.4** engine and ecology. Sizes: S under a day, M a few days, L a week or more.

| # | Goal | Files | Size | Owner | Depends on | Acceptance |
|---|---|---|---|---|---|---|
| O1 | Fix the set-order tie at `write.py:82`; add the determinism lint and the 16-seed process test | `landgen/write.py`, `tests/test_gen_determinism.py`, `tests/statements/heldout/` | S | 37.2 (fix), c2viz (tests) | none | `::lint` and `::processes` pass on the four generated statements; the before/after diff for `ladder_b13_gen` is written in the commit |
| O2 | The AST import closure and the import-layer ratchet with today's graph as its allow-list | `cybertron2/format/code.py`, `tests/test_import_layers.py`, `tests/import_allow.txt` | S | c2viz | none | the test passes today; adding an engine import to a `landgen` module fails it |
| O3 | `engine_sha` beside `code_sha`; the resume check uses it | `engine/journal.py`, `engine/branch.py`, its tests | S | 37.4 | O2 | editing `landgen/names.py` leaves `engine_sha`; editing `engine/farm.py` moves it; old runs resume as before |
| O4 | The one key scheme with legacy mode; both `keyed.py` files as shims | `cybertron2/format/keys.py`, `landgen/keyed.py`, `peoplegen/keyed.py`, tests | S | c2viz | none | scheme 1 gives today's bytes for every existing call (golden values taken first); scheme 2's encoding distinguishes `("a|b","c")` from `("a","b|c")` and `8` from `8.0` |
| O5 | `defs`: tables assembled outside the engine, re-exported; `Definitions`; the definitions hash | `cybertron2/defs/`, `engine/data.py`, `engine/packs.py`, `engine/capacity.py` | M | 37.4 with c2viz | O2; agree file split with [[L-133 The engine as feature packages postponed, kept in mind|L-133]]'s owner | `::definitions_hash`; every engine test unchanged; `frozen_tables()` data part equal |
| O6 | The contract, plan, orchestrator, record, overrides, with stub stages | `cybertron2/gen/{contract,plan,orchestrator,record,overrides,versions}.py`, `tests/test_gen_contract.py` | M | c2viz | F (layers, view, store, canonical from 01), O4 | `::repair_protocol`, `::overrides`, `::attempts`, `test_one_history_fits` on stubs |
| O7 | The cache | `cybertron2/format/store.py`, `gen/orchestrator.py` | S | c2viz | O6 | `::cache`; `--verify` |
| O8 | Stage hashes and the closure test | `gen/versions.py`, `tests/test_gen_versions.py` | S | c2viz | O2, O6 | `::closure`, `::stage_hash` |
| O9 | Today's pipeline wrapped as stages (scheme 1), compile to `world.yaml`, the `gen` CLI | `gen/stages/*.py`, `gen/compile.py`, `gen/__main__.py`, `landgen/__main__.py` | L | 37.2 with c2viz | O6, O7, 01's layers, 02's statement reader for `generate:` | §5's acceptance for the orchestrator as a whole |
| O10 | Golden worlds and the release number | `gen/RELEASE`, `gen/RELEASES.md`, `gen/golden.py`, `tests/golden/worlds.json`, `tests/test_gen_golden.py` | S | c2viz | O1, O9 | `test_gen_golden`; `--record` refuses without a bump |
| O11 | Declared reads and writes enforced, for stages, compile and the engine's reads | `format/view.py`, stage declarations, `engine/reads.py` | M | c2viz, each stage's owner | O9 | `::reads_declared`, `::orphans`, `::writes_complete`; each orphan found is fixed or in OPEN |
| O12 | `engine/admission/`; the stamp; `start_gate` without the generator; stage `finish` | `engine/admission/`, `engine/run.py`, `landgen/gate_check.py`, `landgen/gates.py`, `gen/stages/finish.py` | M | 37.4 (admission), c2viz (finish) | O5, O9 | `test_admission`; allow-list loses `engine.run -> landgen.gate_check` |
| O13 | Split `engine/generate.py` and `livelihoods.py`; move `founders.py`; `people` and `livelihoods` stages | `engine/generate.py`, `engine/livelihoods.py`, `engine/founders.py`, `gen/people/`, `gen/livelihoods/`, `defs/rules/life.py`, `defs/livelihoods.py` | M | c2viz (people), 37.2 (livelihoods) | O5, O9; 05 | allow-list loses `engine.generate -> peoplegen.world` and the four `peoplegen -> engine.generate`; a generated world passes admission with no script |
| O14 | Purity: `ctx.defs`, no `packs.CURRENT` in `gen`, `_NETS` removed, the purity guards | `gen/orchestrator.py`, `gen/livelihoods/founders.py`, `defs/packs.py` | M | c2viz | O9, O13 | `::purity`, `::order` |
| O15 | `capacity` on `defs.rules` and a `WorldView`; `economy` under `gen/checks`; the generator's `World` builds gone | `capacity/*.py`, `defs/rules/*.py`, `format/worldview.py`, `gen/worldview.py`, `landgen/economy.py`, `landgen/settle.py` | L | 37.4 with 37.2 | O5; 06 (stocks made by stages); 05 (one capacity check) | capacity's numbers on the golden worlds equal before and after for an engine `World`; `BuiltWorldView` equals the engine `World` on every field the model reads; allow-list loses every `capacity -> engine` and `landgen -> engine` line |
| O16 | `GenPart`, the parted stage, discovery from `defs.PACKS` | `gen/contract.py`, `gen/stages/parted.py`, `gen/plan.py`, `defs/packs.py` | S | c2viz | O6, O5 | with stub packs: a part off leaves other sections' bytes and keys unmoved; `after` cycles raise; per-part cache |
| O17 | `gen/decide.py`: the keyed decision and solver shared by stages, lifted from `peoplegen/solver.py` | `gen/decide.py`, `peoplegen/solver.py` | M | c2viz | O4; [[Q-45 The generation redesign|Q-45]] | the backward people give the same tree on scheme 1 through `decide.solve`; `Unsat` names its pins |
| O18 | The `describe` stage and its frozen answer store | `gen/stages/describe.py`, `landgen/write.py` (`Describer`) | S | 37.2 | O9 | a build with a full store calls no model; a missing answer is a finding |
| O19 | `defs/tables/` split by package; `wild/` split three ways; the allow-list emptied | `defs/tables/*.py`, `defs/wild/`, `defs/rules/wild/`, `gen/settlement/areas.py` | M | 37.4 with 37.2 | O5, O15; [[L-133 The engine as feature packages postponed, kept in mind|L-133]] | `test_import_layers` with an empty list except `finish -> admission` |
| O20 | Key scheme 2 per stage, with each stage's rebuild | each stage | (in 04, 05, 06's items) | stage owners | O4, O10 | a release line and a range report per stage |

## Note to the integrator

**The three weakest points.**

1. **The capacity model cannot be shared yet, and the design's "no engine `World` in a stage" depends on it.** `capacity` is
   built on engine rule functions and a `World` whose parcels are finished at load (§2.3, §3.13). O15 is large, crosses 37.4 and
   37.2, and is only exact once 06 moves the stocks into stages. Until then the generator's capacity checks still build a
   `World`, on the allow-list. If O15 slips, purity and the narrow `engine_sha` slip with it. The build plan should treat O15 as
   a critical-path item and not assume it falls out of the cut.
2. **Repair routing is a protocol with no real lever behind it.** The termination rule (a repeated layer hash) is sound, but I
   have not shown that any two real stages' levers converge, and the budget's defaults (24, 3) are placeholders. Merged
   requests are handled one at a time in a fixed order, which may be slow or may oscillate between two checks with different
   owners until the cycle rule fires and refuses a world a smarter order would repair. This needs 04's and 05's levers and a
   range report before it is trusted.
3. **Read declarations at the field grain may be too coarse to be worth it, or too fine to maintain.** Recording `View`s over
   numpy arrays record the array's name, not which cells; over JSON they wrap every access, which costs time in the hot loops of
   settlement and people (not measured). If the cost is real, recording is switched on only in the contract test and the
   cache key stays at the layer grain, which I already made the default. The orphan test (§3.3 test 2) depends on 01's field
   table having the `for:` marks.

**Every place I guessed.**

- That no committed output of `ladder_b13_gen` is byte-checked anywhere (so O1's fix moves nothing else): not searched.
- That `peoplegen/solver.py`'s `time.time()` only feeds statistics and no deadline: read at two lines only.
- That about 60 of a 65 s build is the land, built twice: inferred from totals, not profiled.
- That `tests/conftest.py` replaces the gate in tests, and the seed loops' line numbers: taken from the survey and the proposal.
- `World.__init__`'s drawing steps and what `s["parcels"]` holds only after load: taken from research 02 and the proposal; 06
  must confirm what `BuiltWorldView` has to supply.
- The `WorldView` surface is from a grep of attribute names in `capacity/` and `landgen/economy.py`; methods reached through
  the engine rule functions that `capacity` calls (`FM.*`, `LF.ration_factor(w, n)`) may read more of `w`.
- The split points inside `engine/farm.py`, `night.py`, `life.py`, `waters.py`, `buildings.py` (which functions are pure
  enough for `defs/rules`): I listed the functions `capacity` calls, and did not read each for hidden reads of `w`.
- Field names in every JSON example, the manifest's `admission` block, the path syntax and the `[]` and `?` marks: mine;
  01 and 02 own them.
- `statements/` as a new top-level folder, `.c2cache/`, `gen/RELEASE`, `tests/golden/`: names only.
- That place names cannot contain `|` or `\x1f` today.
- That the frame's "c2viz owns the orchestrator" extends to `format/keys.py` and `format/code.py`; if 01 places them elsewhere
  (keys in `gen`, say), the engine's later use of the scheme (question 3) needs them at level 0.
- The count "about 190 sites in 14 engine modules" importing `wild.*` is from one AST run, rounded.

**One disagreement with the proposal, stated:** proposal §2.5 puts the run gate in the generator ("the run gate as stage 9")
and capacity inside shared. This document keeps the gate's *stage* in the generator but moves its *code* to the engine
(`engine/admission`), because it is the engine's verbs run on a world, and that is what lets the engine refuse an unchecked
world alone; and it gives `capacity` its own level. Neither changes the proposal's intent.

**One measurement the other documents should know:** the `write.py:82` fault shows in 2 of 11 hash seeds on `ladder_b13_gen`
and in none of seeds 1 to 3. Any "byte-identical" claim in this package checked under two or three hash seeds is not yet a
claim.

*Current as of 8 Dec 2026.*
