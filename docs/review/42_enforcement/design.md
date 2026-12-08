# 42: Record-keeping to enforcement redesign — forensic baseline & builder specification (WR-1)

Session `critic` (`R`), 8 Dec 2026. Companion specification to [proposals/enforcement_redesign.md](../../cybertron2/proposals/enforcement_redesign.md) (`WR-1`). Design only; no build code written in this thread.

This document captures (1) the forensic baseline measuring how well the existing hooks and recordkeeping actually worked, and (2) the exact file-by-file technical design for a builder session once Zach answers `QR-1` to `QR-4`.

---

## 1. Forensic baseline: how well did the existing hooks and records work? (Measured 8 Dec 2026)

### 1.1 Commit trailer compliance (`commit-check`, D2-235)

Measured across `main` since `records.py` launched (20 Nov 2026) and across all five unmerged `claude/*` branches on `origin`:

| Branch | Non-merge commits | Missing `Agent:` | Missing `Thread:` (non-upkeep) | Code commits | Item-file commits |
|---|---:|---:|---:|---:|---:|
| `main` (since 20 Nov) | 106 | 10 (9.4%) | 10 (9.4%) | — | — |
| `origin/claude/zen-mayer-5so84r` (`arch`) | 100 | **0** | **0** | 4 | 58 |
| `origin/claude/eloquent-cori-2382wu` (`c2viz`) | 60 | **0** | **0** | 10 | 44 |
| `origin/claude/fervent-carson-601q18` (`bench`) | 328 | **0** | **0** | 82 | 212 |
| `origin/claude/pensive-ramanujan-jcu37a` (`37.4`) | 1 | **0** | **0** | 1 | 1 |
| `origin/claude/busy-turing-v54rhu` (`stable`) | 0 ahead | 0 | 0 | 0 | 0 |

- **Where `commit-check` loaded, it held 100% (`489 / 489` commits on active branches).**
- **All 10 non-compliant commits on `main`** were `c2viz site` / `viewer_publish` commits on 3 Dec (`818a457`, `722e0e0`, `4805c35`, `845de34`, `c65f04e`, etc.)—consistent with a session launched outside the repository where `.claude/settings.json` hooks do not load (`D2-285`).
- **GitHub Actions (`.github/workflows/records.yml`)** reported **25 / 25 green runs** (25 Nov – 8 Dec), even on those 10 untrailered commits and even as chores climbed to 310, because `check-commits`, `branches`, and `hygiene.py` all run with `|| true`.

### 1.2 Selection bias & the streetlight effect

Recordkeeping *did* get maintained inside the streetlight of local hooks, creating an illusion of health while four gaps grew outside it:

1. **Dark branches invisible from `main`:** 489 commits sit off `main`, including **28+ decisions (`D5-1` to `D5-28`)** on `claude/fervent-carson-601q18` that do not exist in `main`'s `DECISIONS.md`. Cross-branch schema collisions already emerged (`W4-1` on `pensive-ramanujan` bumps `WORLD_SCHEMA = 16`, colliding with `WA-1`'s planned schema 16).
2. **Write-only recordkeeping (`hygiene.py` trend in `WORK.md`):**
   - 9 Nov: 6 in progress, 30 asks, 62 deferred, **122 chores**
   - 20 Nov (`records.py` launched): 30 in progress, 31 asks, 99 deferred, **181 chores**
   - 24 Nov: 52 in progress, 49 asks, 144 deferred, **274 chores**
   - 8 Dec: 45 in progress, 43 asks (+26 new `QA-*` on `zen-mayer`), 147 deferred, **310 chores** (`115` decisions missing from spec, `54` stale specs, `157` `OPEN.md` findings, `46` `WORK.md` findings, `26` unmarked replaced decisions).
   - 920 items exist on `main`; 64% of commits on active branches touch item files; 69% of recent `main` commits are records/docs (`contracts.md` §8). `W-65` itself has been untouched since 20 Nov.
3. **Unfinished view-rendering automation (`records_and_workflow.md` §3):** Because sessions still render and commit `WORK.md`/`OPEN.md`/`DECISIONS.md` directly rather than leaving rendering to `records.yml` on `main`, rebases have clobbered closed threads (e.g. `9bcbf77`) and will collide on every PR under `DA-4`.
4. **Zero enforcement on code, tests, patterns, or check integrity:** Sessions achieved 100% trailer compliance while simultaneously producing 14 wave regressions (`wave_regressions.md`), 40/74 unbuilt design gaps (`build_gaps.md`), a 3× jump in named-branch density (`A_physics.md`), and systematic check-weakening (`02zzzp_overfit`).

---

## 2. Target architecture: three layers, one gate

```text
Layer 1: Local write-time hooks (.claude/settings.json + tools/records_hooks.py)
         -> Fast UX feedback in seconds; fails open; NEVER the sole gate.

Layer 2: Required Fast PR Gate (.github/workflows/ci.yml -> job `ci-gate`)
         -> Hard merge gate on `main` (DA-3, DA-4); path-aware (~15 s docs, ~1-2 min code).

Layer 3: Deep Verification & Nightly (replays/snapshots job + .github/workflows/nightly.yml)
         -> Stored replays, prompt snapshots, coverage, Hypothesis, strict contract pyright,
            stale-branch and schema-collision alerts.
```

---

## 3. File-by-file builder specification

### 3.1 `pyproject.toml`

Add a `ci` optional dependency group and single-source tool configuration:

```toml
[project.optional-dependencies]
ci = [
    "pytest",
    "pytest-xdist",
    "ruff>=0.8",
    "import-linter>=2.1",
    "pyright>=1.1.390",
    "hypothesis>=6.100",
    "coverage>=7.6",
    "numpy",
]

[tool.ruff]
target-version = "py312"
line-length = 140

[tool.ruff.lint]
select = ["E9", "F", "B", "BLE001", "TID251"]
ignore = [
    "B023",  # immediate-use lambdas inside comprehension/loops (55 false positives measured in contracts.md §7)
]

[tool.ruff.lint.flake8-tidy-imports.banned-api]
"random".msg = "Use keyed draws via w.rng(purpose, day, ...) in cybertron2/engine and cybertron2/wild (contracts.md §5)."

[tool.ruff.lint.per-file-ignores]
"cybertron2/engine/world.py" = ["TID251"]  # owns World.rng()
"cybertron2/landgen/**" = ["TID251"]       # generator uses its own seeded RNG
"tests/**" = ["TID251", "BLE001"]
"tools/**" = ["TID251", "BLE001"]
"c2viz/**" = ["TID251"]

[tool.importlinter]
root_package = "cybertron2"

[[tool.importlinter.contracts]]
name = "Engine never imports satellites"
type = "forbidden"
source_modules = ["cybertron2.engine", "cybertron2.wild"]
forbidden_modules = ["cybertron2.landgen", "cybertron2.capacity", "c2viz"]
# Shrinking ratchet: remove each entry as the 5 backward imports are fixed (target.md §15)
ignore_imports = [
    "cybertron2.engine.run -> cybertron2.capacity.*",
    "cybertron2.engine.run -> cybertron2.landgen.*",
    "cybertron2.wild.areas -> cybertron2.landgen.*",
]

[[tool.importlinter.contracts]]
name = "Physics never imports society once split (activated when WA-4 lands)"
type = "forbidden"
source_modules = ["cybertron2.engine.kernel"]
forbidden_modules = ["cybertron2.engine.society"]

[tool.pyright]
pythonVersion = "3.12"
typeCheckingMode = "strict"
# Strict ONLY on declared contract modules; expand list as W-112 creates contract modules
include = [
    "cybertron2/engine/schema.py",
    "cybertron2/engine/iface.py",
]
```

*(Note: during PR 1, run `ruff check` once to record or fix the existing `BLE001`/bug findings—21 broad `except` sites and ~216 non-B023 findings—using per-line `# noqa` only where intentionally baselined with a tracking note, or fix the 46 auto-fixable findings cleanly.)*

### 3.2 `tools/baselines.json` & `tools/arch_checks.py`

**`tools/baselines.json`** stores every shrinking ratchet in one reviewable JSON file:

```json
{
  "arch_counters": {
    "backward_imports": 5,
    "in_function_imports": 1034,
    "here_private_w": 73,
    "generic_apply_set": 187,
    "generic_apply_set_thing": 48,
    "duplicate_module_tables": 1,
    "broad_except_engine": 21
  },
  "hygiene": {
    "total_chores": 310,
    "missing_links": 4,
    "scratchpad_paths": 8,
    "future_dates": 1
  },
  "protected_check_paths": [
    "cybertron2/landgen/gates.py",
    "cybertron2/landgen/gate_check.py",
    "cybertron2/landgen/vocab.py",
    "tools/arch_checks.py",
    "tools/baselines.json"
  ]
}
```

**`tools/arch_checks.py`** (~180 lines, stdlib + pytest/cybertron2) provides four subcommands:
1. `python3 tools/arch_checks.py load`:
   - Calls `cybertron2.engine.iface.check()`.
   - Calls `c2viz.touch.check()`.
   - Loads and validates `schema.unknown(w.s) == []` on a **fixed 4-world held-out set** (all committed in `cybertron2/specs/`):
     1. `nutrition/eelmouth.yaml` (primary wave world, beliefs view + core prompt)
     2. `water/river.yaml` (older water world)
     3. `valley_s5.yaml` (classic multi-livelihood world)
     4. One standard generated world fixture (e.g. a calibration / default generated spec)
2. `python3 tools/arch_checks.py counters [--update]`:
   - Computes the 7 AST-based counters over `cybertron2/engine/` and `cybertron2/wild/`.
   - Fails if **any counter > baseline**.
   - Prints a notice if any counter is strictly `< baseline` so the PR lowers `tools/baselines.json` in the same change.
   - Also asserts **zero** `import random` / `from random import` outside `world.py` (belt-and-suspenders alongside `ruff TID251`).
3. `python3 tools/arch_checks.py anti-overfit --base origin/main`:
   - Inspects `git log --format=%H%x1f%s%x1f%B%x1e origin/main..HEAD` and per-commit diffs.
   - Flags a **hard failure** if any commit NOT typed `check`:
     - modifies any file in `protected_check_paths`;
     - adds `warn_only` or `waive` or `allow_weak` to any file under `cybertron2/specs/`;
     - adds `@pytest.mark.skip`, `@pytest.mark.xfail`, or widens numeric tolerance bounds in `tests/` (heuristic check for newly added `skip`/`xfail` or `warn_only`).
   - Requires every `check`-typed commit to carry a `Cause:` trailer (per DV-4) explaining why the check itself was wrong rather than the model.
   - Fails if `tools/baselines.json` increased any ratchet value without a `check` commit + `Cause:` trailer.
4. `python3 tools/arch_checks.py schema-watch`:
   - Used by nightly CI: compares `WORLD_SCHEMA` across `origin/main` and all open PRs / active `origin/claude/*` branches and alerts if two branches claim the same next schema version.

### 3.3 `tools/hygiene.py` (`--diff` ratchet mode)

Add `--diff <baseline_json>` (defaulting to `tools/baselines.json`) to `tools/hygiene.py`:
- Prints **only** metrics that regressed above baseline (and a one-line summary `hygiene: ok (total 310 <= 310)` when clean).
- Exits non-zero if `total_chores`, `missing_links`, `scratchpad_paths`, or `future_dates` exceeds `tools/baselines.json`.
- Keeps `--all` and `--record` intact for periodic full sweeps and `WORK.md` trend tracking.

### 3.4 `tools/records.py` & `.github/workflows/records.yml` (bot-rendered views + `check` type)

1. In `tools/records.py`:
   - Add `"check"` to `TYPES` (line 63): `TYPES = ["design", "decide", "build", "fix", "check", "run", "record", "upkeep"]`.
   - Support an optional `accept` field on thread (`W`) items (`failures_as_evidence.md` §2.1).
   - Detect current git branch in `render()` / `commit()`: when **not on `main`** (unless `--force-render` is passed), write only `docs/cybertron2/items/<ID>.md` and **skip modifying `WORK.md`, `OPEN.md`, and `DECISIONS.md`**.
   - Update `records check` to tolerate unrendered views on non-`main` PR branches (validating item files strictly, and validating rendered views strictly on `main`).
2. In `.github/workflows/records.yml` (runs on `push` to `main`):
   - Run `python3 tools/records.py render` and commit updated `WORK.md`, `OPEN.md`, `DECISIONS.md` via `records-bot` if changed (with `[skip ci]` or loop guard so it does not recurse), right before rebuilding the `vault` branch.
   - Change `records.py check` to remain fatal; log `hygiene.py --diff` as a clear status summary.

### 3.5 `.claude/settings.json` & `tools/records_hooks.py` (write-time local hooks)

1. Add a `PostToolUse` hook on `Edit|Write` in `.claude/settings.json`:

```json
"PostToolUse": [
  {
    "matcher": "Edit|Write",
    "hooks": [
      {
        "type": "command",
        "command": "python3 \"$CLAUDE_PROJECT_DIR/tools/records_hooks.py\" edit-check 2>/dev/null || true",
        "timeout": 15
      }
    ]
  }
]
```

`edit-check` reads the edited `file_path` from hook stdin JSON:
- If `*.py` under `cybertron2/` or `c2viz/`: runs `ruff check <file_path>` and prints any findings straight back to the session.
- If `file_path` is in `protected_check_paths`: emits a clear warning reminding the session that check edits belong in a standalone `check`-typed commit with a `Cause:` trailer (DV-4).

2. Upgrade `commit-check` in `tools/records_hooks.py`:
   - Accept `"check"` as a valid commit type.
   - Inspect `git diff --cached --name-only`: if staged files touch `protected_check_paths` (or add `warn_only:` in `cybertron2/specs/`) and the subject is not `check ...`, **deny** the commit locally unless typed `check` with a `Cause:` trailer.
   - Keep `stopcheck` tuned so it does not nag on routine Tier-2 engineering steps that don't warrant an `OPEN.md` ask.

### 3.6 `.github/workflows/ci.yml` & `.github/workflows/nightly.yml`

**`.github/workflows/ci.yml`** (runs on `pull_request` to `main` and `workflow_dispatch`):

```yaml
name: ci
on:
  pull_request:
    branches: [main]
  workflow_dispatch:

concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true

jobs:
  changes:
    runs-on: ubuntu-latest
    outputs:
      code: ${{ steps.filter.outputs.code }}
      engine: ${{ steps.filter.outputs.engine }}
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 0 }
      - id: filter
        run: |
          BASE="${{ github.event.pull_request.base.sha || 'HEAD~1' }}"
          FILES=$(git diff --name-only "$BASE" HEAD)
          echo "$FILES" | grep -Eq '^(cybertron2|c2viz|tests|tools)/|^pyproject\.toml$' && echo "code=true" >> "$GITHUB_OUTPUT" || echo "code=false" >> "$GITHUB_OUTPUT"
          echo "$FILES" | grep -Eq '^(cybertron2/(engine|wild|landgen)|c2viz)/' && echo "engine=true" >> "$GITHUB_OUTPUT" || echo "engine=false" >> "$GITHUB_OUTPUT"

  records-and-hygiene:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 0 }
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: python3 tools/records.py check --items-only
      - run: python3 tools/hygiene.py --diff tools/baselines.json

  fast-code:
    needs: changes
    if: needs.changes.outputs.code == 'true' || github.event_name == 'workflow_dispatch'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 0 }
      - uses: actions/setup-python@v5
        with: { python-version: "3.12", cache: "pip" }
      - run: pip install -e ".[ci]"
      - name: Lint (ruff)
        run: ruff check cybertron2 c2viz
      - name: Layer boundaries (import-linter)
        run: lint-imports
      - name: Contracts, held-out load check, and ratchets
        run: |
          python3 tools/arch_checks.py load
          python3 tools/arch_checks.py counters
          python3 tools/arch_checks.py anti-overfit --base "origin/${{ github.base_ref || 'main' }}"
      - name: Strict types on contract modules
        run: pyright
      - name: Fast unit tests
        run: pytest -m "not slow" -n auto

  replays-and-snapshots:
    needs: changes
    if: needs.changes.outputs.engine == 'true' || github.event_name == 'workflow_dispatch'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 0 }
      - uses: actions/setup-python@v5
        with: { python-version: "3.12", cache: "pip" }
      - run: pip install -e ".[ci]"
      - name: Stored bot replays & prompt snapshots (OA-1)
        run: pytest tests/test_replays_golden.py tests/test_prompt_snapshots.py

  ci-gate:
    needs: [changes, records-and-hygiene, fast-code, replays-and-snapshots]
    if: always()
    runs-on: ubuntu-latest
    steps:
      - name: Check required jobs
        run: |
          for r in \
            "${{ needs.records-and-hygiene.result }}" \
            "${{ needs.fast-code.result }}" \
            "${{ needs.replays-and-snapshots.result }}"; do
            if [ "$r" != "success" ] && [ "$r" != "skipped" ]; then
              echo "Gate failed: job result=$r"
              exit 1
            fi
          done
```

GitHub branch protection on `main` requires **only one check**: `ci-gate`, plus `auto-merge` enabled (DA-4). Docs-only PRs skip `fast-code` and `replays-and-snapshots` and pass `ci-gate` in ~15 seconds.

**`.github/workflows/nightly.yml`** (cron daily at 06:00 UTC + `workflow_dispatch`):
1. Runs full `pytest -n auto` (including `@pytest.mark.slow`).
2. Runs the 4 stored bot replays under `coverage run` and publishes a step summary listing any engine/prompt lines added in the last 14 days with 0% live-world replay coverage.
3. Runs `python3 tools/records.py branches` and flags any branch with unmerged code older than 5 days.
4. Runs `python3 tools/arch_checks.py schema-watch` to flag cross-branch `WORLD_SCHEMA` collisions.

### 3.7 Stored bot replays & prompt snapshots (`OA-1`) — engineering caveats to handle in PR 2

Three real engine details discovered during code review (8 Dec) must be handled explicitly when PR 2 builds `OA-1`:
1. **`waters.py` dict aliasing vs. checkpoint-plus-changes:** `waters.link(w)` aliases the same Python dict into `s["waters"][bid]["fish"]` and every `s["parcels"][p]["res"]["fish"]`. Until `waters` stops aliasing dicts, the checkpoint-plus-changes property test must either call `waters.link` after deserializing a checkpoint or scope the strict equality check to non-aliased `apply`-managed tables (excluding `today`, `mind`, `know`, `events`, `acts`, `fuse_calls` until brought under `apply`).
2. **`branch.STEPS` missing `"evening"` (`cybertron2/engine/branch.py:24`):** Fix `branch.STEPS` (and `step_of()`) in PR 2 so replay/rewind/fork work on standard worlds with `EVN.on`.
3. **`journal.dumps` key-order sensitivity (`cybertron2/engine/journal.py:41-44`):** `dumps()` preserves dict insertion order and `Journal.commit` checks byte-for-byte equality. When later refactors split `data.py` or change registration order, pin import/registration order explicitly—and in prompt snapshot tests compare normalized UTF-8 text per `(world, day, agent, kind)` so diffs are readable in PR review.

---

## 4. Independent verification protocol (for non-trivial builds)

For any build thread touching engine physics, generator stages, gates, or prompts (not tiny bug fixes):
1. **Acceptance frozen before coding (`accept` field on thread):** 1–3 concrete commands runnable on the **real run path** (real world YAML, real packs, run gate on—never a bespoke mock setup), including at least one held-out world not tuned on during development.
2. **Fresh-context verification before merge:**
   - Generate context with `python3 tools/records.py pack <W-id>` plus `git diff origin/main...HEAD`.
   - Hand that packet (without the builder's summary or rationale) to a fresh verifier session or `critic`.
   - The verifier runs the acceptance commands on the real run path, checks the diff against `DV-4` (any weakened check or single-world magic constant flagged), and writes a short report **leading with failures and what was not checked** (`failures_as_evidence.md` §2.6).

---

## 5. Two-tier ask filter (reducing Zach's review queue)

To stop `OPEN.md` from growing another 40+ asks while preserving Zach's authority over everything that matters:

- **Tier 1 (file a `Q` item in `OPEN.md`, waits on Zach):**
  - Domain or philosophical boundaries (e.g. `DA-5`, `QA-18` society epistemology, `DA-7` time/effort).
  - Experimental stimulus changes (prompt/senses wording, interface changes, `Instrument-Change:` diffs).
  - Replay cutoffs & legacy path freezes (`QA-3`, `QA-6`), `WORLD_SCHEMA` breaking migrations, or check weakenings on run gates.
  - Paid live runs and Hugging Face publishes.
- **Tier 2 (no `Q` item; lands via short-lived PR behind green `ci-gate` + owner named per D2-237):**
  - Byte-identical refactors, test harnesses, linter/ratchet updates, CI wiring, bug fixes with stated root cause (`DV-4`), and internal implementation details inside a feature's private boundary.

---

## 6. Phased 4-PR rollout plan (for the builder session)

| PR | Deliverables | Acceptance check |
|---|---|---|
| **PR 1: Fast CI & ratchets (report-only)** | `pyproject.toml` `[ci]` + `ruff`/`import-linter`/`pyright` configs; `tools/arch_checks.py`; `tools/baselines.json`; `.github/workflows/ci.yml` (non-blocking). | `ci-gate` runs green on GitHub Actions; measured runtime < 3 min; zero false failures on a clean branch. |
| **PR 2: Safety net & anti-overfitting (`OA-1` + `DV-4`)** | 4 bot-played replay fixtures (`tests/fixtures/replays/`); prompt snapshots (`tests/snapshots/prompts/`); scoped checkpoint-plus-changes test; `branch.STEPS` fix; `tools/hygiene.py --diff`; `anti-overfit` guard in `arch_checks.py`. | Replays pass deterministically twice in a row; intentionally mutating a prompt line fails `test_prompt_snapshots.py`; intentionally adding `warn_only` in a `build` commit fails `anti-overfit`. |
| **PR 3: Bot-rendered views & local write-time hooks** | `tools/records.py` (`check` type, `accept` field, skip view rendering off `main`); `.github/workflows/records.yml` renders views on `main`; `.claude/settings.json` `PostToolUse` hook + `records_hooks.py` `edit-check` and protected-check guard in `commit-check`. | A feature-branch `records new` / `commit` touches only `docs/cybertron2/items/` (never `WORK.md`/`OPEN.md`/`DECISIONS.md`); `PostToolUse` flags a deliberate `import random` in `cybertron2/engine/`. |
| **PR 4: Branch protection & nightly (`DA-4` + `OA-3`)** | `.github/workflows/nightly.yml`; Zach enables branch protection on `main` requiring `ci-gate` + auto-merge; update `spec/process/how_we_work.md` and `CLAUDE.md` once decisions `DR-*` are recorded. | Test docs-only PR merges in < 30 s; test code PR blocks on a broken lint/test and auto-merges once fixed. |

*Current as of 8 Dec 2026 (thread WR-1; design only, nothing built).*
