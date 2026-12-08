---
id: docs/review/37_growth/02zzzq_pipeline/design/08_critic_review.md
kind: note
updated: "2026-12-08"
---
# 08: Independent design critique of the generator redesign package (WV-6, WV-7)

*note · `docs/review/37_growth/02zzzq_pipeline/design/08_critic_review.md`*

> Independent critique of world_as_built.md and designs 01-07: [[W-112 Priority thread b|W-112]] package cut collision, 250-day waterfall and byte-identity tax, settle() stale downstream state bug, R1 ecology/holdings contradiction, unproven lake/capacity/living models, selector DSL over-engineering, and concrete de-risking steps.


Session `critic` (`R`), 8 Dec 2026, at Zach's request. Independent review of `docs/cybertron2/proposals/world_as_built.md` and `docs/review/37_growth/02zzzq_pipeline/design/00_frame.md` through `07_build_plan.md` (at commit `97b0f33`), cross-checked against `cybertron2/` on `main` and the engine architecture overhaul (`[[W-112 Priority thread b|W-112]]`, `origin/claude/zen-mayer-5so84r`). Design review only; no engine or generator code changed.

---

## 1. Overall assessment

**The conceptual foundation (`world_as_built.md`) is sound; the execution plan (`01`–`07`) is roughly 2× over-scoped and collides head-on with the engine overhaul (`[[W-112 Priority thread b|W-112]]`).**

### What is strong and should be kept
- **Two artefacts (`statement` + content-addressed `built world` directory) and "rebuild, not patch"** (`[[QV-12 The generator redesign's ten decisions|QV-12]]` decisions 1–2): solves the root cause of old water worlds losing trapping (`[[Q-100 Old water worlds|Q-100]]`) and Eelmouth non-reproducibility.
- **Separating `settings` (days, cast via `seats`, prompts, memory, kept-line treatments) from the world statement** (`02` §3.13): lets one built world run under weak/standard/strong casts and goal arms cleanly (`scenario_design.md`).
- **Creation record (`creation.jsonl`) + per-statement attempts log (`attempts/<parts_hash>.jsonl`)** (`world_as_built.md` §2.6): eliminates silent seed-loop survivorship bias (`02zzzp_overfit`, `[[DV-4 A failed check is evidence|DV-4]]`).
- **Engine-side cleanups in `06`:** moving read-only `World.land` out of `World.s` checkpoints (`06` §3.9), removing `waters.link` Python dict aliasing (`06` §3.11), replacing 46 KB whole-state `set_wild` blobs with typed primitives (`06` §3.10), fixing `write.py:82`'s hash-seed tie-break (`F-1`), and storing partition cell groupings as compact integer rasters (`places.npz`, `land/features.npz`, ~2 KB vs. ~1 MB JSON).
- **Keeping water-body access through shore parcels (Option A, `06` §3.11) for now:** Option B (fishing a lake from anywhere in the ring) turns unowned bodies into a commons by construction and removes shore-access leverage (`scenario_design.md`).

---

## 2. Critical issues to fix before building

### 2.1 Head-on package and boundary collision with the engine overhaul (`[[W-112 Priority thread b|W-112]]`, filed as `[[CR-1 Package cut and gate placement conflict between generator redesign|CR-1]]`)

`[[WV-7 The generator redesign's design package|WV-7]]` (`origin/claude/eloquent-cori-2382wu`) and `[[W-112 Priority thread b|W-112]]` (`origin/claude/zen-mayer-5so84r`) designed incompatible cuts of the same modules (`engine/data.py`, `packs.py`, `wild/`, `capacity/`, `landgen/gates.py`, `world.py`):

| Seam | `[[WV-7 The generator redesign's design package|WV-7]]` (`03_orchestrator.md`) | `[[W-112 Priority thread b|W-112]]` (`target.md` §13/§15, `contracts.md`) | Conflict |
|---|---|---|---|
| **Run gate (`gates.py`, `gate_check.py`)** | Moves **into `cybertron2/engine/admission/`**; punches an allow-list hole so `gen.stages.finish` imports `engine.admission` (`03` §3.14, §3.16) | Places `gates` and `capacity` in an **`analysis/` satellite strictly outside `engine/`** (`[[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]]`, `contracts.md` §2) | Opposite dependency direction and ownership |
| **Feature-package cut & `data.py`** | Splits `defs/tables/` against the **superseded 16 Nov `feature_packages.md`** 22-package folder layout (`03` §3.15) | Dropped fixed folder layouts in `target.md` §§15–16; uses plain registries, owned-record primitives, `society/` layer, `[[WA-1 Goods with identity|WA-1]]` identity pieces, `[[WA-2 Time within a day as a spine seam|WA-2]]` per-place calendar | Splitting `data.py` twice in incompatible shapes |
| **Import & schema tooling** | Custom AST `tests/test_import_layers.py` + `tests/import_allow.txt`; `format/keys.py` (`KEY_SCHEME = 2`) beside `World.rng`; `schema.MIGRATIONS` + `s["land"]` | `import-linter` + `tools/baselines.json` (`contracts.md` §7, folded into `[[WR-1 Record-keeping to enforcement redesign|WR-1]]`); `[[WA-1 Goods with identity|WA-1]]` + `[[W4-1 Node positions|W4-1]]` already colliding on `WORLD_SCHEMA = 16` | Two parallel enforcement stacks and uncoordinated schema bumps |

**Action required:** Reconcile `[[WV-7 The generator redesign's design package|WV-7]]` and `[[W-112 Priority thread b|W-112]]` into **one shared package map** and **one enforcement stack (`[[WR-1 Record-keeping to enforcement redesign|WR-1]]`)** before M2 / Phase 1 starts.

### 2.2 250-day waterfall and an unproven "byte-identical wrapper" tax (`07` M0–M3)

- `07_build_plan.md` scopes **108 items (~250 working days)**, with **~128 working days (M0–M3)** spent on wrapping and refactoring *before* any new generator capability (the stated lake, joint fill, real livelihoods, fish in kg, retiring the 18 scripts) arrives in M4–M5.
- Four `L`-sized critical-path items (`F-4` compile, `O9` stage wrappers, `E-6` ecology stage, `O15` `WorldView` capacity) rest on proving **byte-identical compiled `world.yaml`**, while `07` §7.1 candidly notes no wrapper has been built yet.
- Because `journal.dumps` and `01` §3.1 depend on exact Python dict insertion order, legacy positional IDs (`Northby_3`, `a7`, `lake:L1`), and float formatting, maintaining strict byte-identity across 10 wrapped stages + JSON round-trips + `compile_world` will consume weeks on throwaway compatibility code for a format M5 retires.

**Recommendation:** Keep strict 16-seed determinism (`F-1`) and golden-hash pinning *once a clean stage lands*, but drop the requirement that intermediate refactored stages compile back to byte-identical legacy `world.yaml`. Validate M2–M3 via **semantic equivalence + behavioral/range invariants** instead.

### 2.3 Concrete state bug in `settle()` (`03_orchestrator.md:660-698`) and unverified repair convergence

1. **Stale downstream state on upstream repair (bug in pseudocode):** When stage `i` triggers a repair on an earlier stage `j`, `build()` restarts at `j + 1` (`03:621`)—**without clearing `steps[k].repairs` or `steps[k].seen` for `k > j`**. Downstream stages retain repair hashes from *before* stage `j` changed, poisoning their cache keys (`st.key` includes `st.repairs` at `03:643`) and triggering false `layer.hash in owner.seen` cycle refusals.
2. **Greedy single-request repair oscillation:** `settle()` processes only `reqs[0]` (earliest owning stage) and rebuilds all stages `j+1..i`. Without a prototype pairing two real stages (e.g. `features` lake + `settlement` siting), non-monotone multi-stage interactions can drift across distinct hashes for all 24 rounds (burning 20+ minutes on land rebuilds before refusing).

**Recommendation:** Fix `steps[k].repairs` / `steps[k].seen` reset on upstream rollback, and run a **1–2 day vertical spike** of `features` + `settlement` repair routing across 20 held-out seeds *before* building the full 10-stage orchestrator.

### 2.4 Plan-order contradiction in `07` `R1` (`ecology` before `holdings`)

`07` §2 `R1` moves `ecology` ahead of `holdings` (`settlement → climate → ecology → holdings → people → livelihoods`) so `holdings` can call `capacity.sources` without an engine `World`. This introduces two contradictions:
1. **`05` §3.2 (`holdings.stores` lever, `05:416`):** explicitly specifies that `ecology` sends a `RepairRequest` to `holdings` when a river's first run is later than assumed. Under `R1`, `holdings` runs *after* `ecology`, so `settle()` raises `RuntimeError` (`03:674`: `if j > i`).
2. **Ecological coupling to holdings:** `world_as_built.md` §4 notes *"The wild populations need the settled land and the households' take"*, and `wild/ecology.py` interacts with cleared fields, crops, herds, and stores (raids, predators, vermin)—none of which exist yet if `ecology` runs before `holdings`.

**Recommendation:** Split ecology cleanly into two lightweight pieces instead of forcing an impossible linear ordering:
1. **Static baseline stocks / water-body carrying capacities** (from land, features, climate, and `settled` cover—pure, fast, available to `holdings` and `capacity`).
2. **Day-0 ecology spin-up** (running *after* `holdings` so it sees real fields, herds, and stores, and can still issue a `holdings.stores` repair if needed).

---

## 3. Domain & ergonomic risks

### 3.1 Unsolved models sitting behind clean plumbing
- **Stated lake (`04` §3.2):** The prototype passes only **59–70% of anchored cases** within a 6 m cut, was never tested end-to-end with village siting afterwards, has never been visually inspected (likely stringy/shallow shapes), and uses unsourced filter thresholds (`catch_ratio = 3`, `bank_low_max = 0.25`, `notch = 0.3 m`)—risking a repeat of `02zzzp_overfit`.
- **Capacity model disagreement & latency (`05` §2.5):** On Twin Bays, C2 reports 0.57–0.65× while C5 (`capacity.analyse`) reports **1.03× standing** vs. **5.52× worked** (`[[QV-13 The design package's five decisions beyond QV-12|QV-13]]` open), and `capacity.analyse` takes **10.6 seconds** on one 4-village world—far too slow to call inside siting or repair loops without a fast per-village path.
- **Living draw (`05` `P11`):** Unprototyped; the prior prototype (`[[WV-4 The land generator redesigned, scoped|WV-4]]`) optimized its own gate objective without the `water` pack (`02zzzp` §2.3). Validate `P11` on held-out seeds and inspect real dependence graphs (`scenario_design.md`) before wiring it into M4.

### 3.2 Statement grammar & selector DSL over-engineering (`02_statement.md`)
- `02_statement.md` specifies a 1,466-line constraint and query DSL (`must`/`aim`/`lean`/`not`, `Quantity`, `Region`, `Selector` with `where`/`pick`/`by`, 5 override ops, `base:` null-deletion) with zero parser code yet.
- As `02`'s own note warns, **2 of the 4 rewritten scripts already exceeded the closed selector list** (*"the youngest couple"*, `not`). Expanding YAML selectors to match every bespoke experiment probe recreates Python badly inside YAML.
- **Recommendation:** Keep declarative statements lean (the ~80% common world intent: setting, features, places, society mix, packs, checks, simple ID overrides), and allow small typed Python arm helpers that apply explicit, recorded overrides to a built world before `finish` checks for one-off probe manipulations.

### 3.3 Operational paper cuts to fix up front
1. **Definitions hash churn (`01` §3.3, `03` §3.13, `06` §3.8):** Hashing all assembled `defs` tables globally means editing one unrelated item or prose field (`doc`, `hint`, `does`) invalidates `manifest.definitions.sha` on every built world. Hash **non-prose mechanical fields per table/pack** actually used by the world (aligning with `[[W-112 Priority thread b|W-112]]` `target.md` §17's words-vs-mechanics split).
2. **Precision rounding for `cells.npz` (`01` §2.6, `03` §3.10):** `01` measured that `float32` alone only shrinks `cells.npz` to ~47–57% (~3.5–3.8 MB), whereas rounding floats to meaningful precision (`0.01 m`, `0.01°`, `0.001`) cuts it to **~1.7 MB** *and* eliminates cross-numpy golden-hash drift. Make precision rounding the default in M1.
3. **Recording `View` proxies (`03` §3.3):** Restrict read-recording proxies strictly to contract tests (`test_gen_contract`), never production builds, so hot loops in `settlement` and `people` pay zero overhead.

---

## 4. Recommended de-risked order of work

1. **Reconcile `[[WV-7 The generator redesign's design package|WV-7]]` ↔ `[[W-112 Priority thread b|W-112]]` ↔ `[[WR-1 Record-keeping to enforcement redesign|WR-1]]` package & gate boundaries (`[[CR-1 Package cut and gate placement conflict between generator redesign|CR-1]]`)** before starting M2.
2. **Land M0 + M1 immediately (cheap, high-ROI, zero waterfall risk):** `F-1` determinism fix + 16-seed test, `engine_sha`, `E-1` road-heading fix, manifest + attempts log + rounded `float32` full cells saved, plus `waters` un-aliasing (`E-10`) and `World.land` (`E-11`).
3. **Run two focused 1–2 day spikes before building the 10-stage orchestrator:**
   - `features` (lake) + `settlement` (siting + shore strip) with fixed `settle()` repair routing on 20 held-out seeds (visually inspected).
   - `ecology` baseline-vs-spin-up split + fast per-village capacity check (`O15` / `P11`) on held-out seeds.
4. **Trim `02`'s selector DSL** and drop byte-identity on legacy `world.yaml` for M2–M3 in favor of determinism + semantic/range checks.

*Current as of 8 Dec 2026 (session `critic`, `R`; attached to `[[WV-6 The generator redesign|WV-6]]` and `[[WV-7 The generator redesign's design package|WV-7]]`).*