---
id: docs/cybertron2/proposals/enforcement_redesign.md
kind: proposal
updated: "2026-12-27"
---
# Record-keeping to enforcement redesign: from post-hoc auditability to in-the-moment gates

*proposal · discussion (8 Dec, thread WR-1). Design only; nothing built. · `docs/cybertron2/proposals/enforcement_redesign.md`*

> record-keeping to enforcement redesign: three-layer CI/hooks architecture (write-time ruff, required path-aware ci-gate PR workflow, deep bot replays/snapshots/nightly), mechanical anti-overfitting guard ([[DV-4 A failed check is evidence|DV-4]]), bot-rendered views on main, diff-only hygiene ratchet, and two-tier ask filter; folds [[W-65 The records system|W-65]], [[WA-6 Checks and CI for the overhaul|WA-6]], and [[WV-5 An audit for over-fitting|WV-5]]


**Status:** discussion (8 Dec 2026). Opened at Zach's ask. Design only; nothing built in this thread yet.
**Owner:** critic (designer and critic for Claude designs and builds). **Thread:** [[WR-1 Record-keeping to enforcement redesign|WR-1]].
**Folds under [[WR-1 Record-keeping to enforcement redesign|WR-1]]:**
- the records system ([[W-65 The records system|W-65]], 37.2, on `main`: folded as child of [[WR-1 Record-keeping to enforcement redesign|WR-1]]);
- checks and CI for the overhaul ([[WA-6 Checks and CI for the overhaul|WA-6]], arch, on `claude/zen-mayer-5so84r`: [[DA-3 The architecture's checks|DA-3]], [[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|DA-4]], [[OA-1 Build the migration's safety net now, as test code only|OA-1]], [[OA-3 Make DA-4 enforceable|OA-3]], [[QA-9 Whether a CI job on every push runs a small set of stored bot-played…|QA-9]], [[QA-13 Which dev tools to adopt, run in CI|QA-13]]; to be linked on merge);
- failures as evidence and anti-overfitting practices ([[WV-5 An audit for over-fitting|WV-5]], c2viz, on `claude/eloquent-cori-2382wu`: [[DV-4 A failed check is evidence|DV-4]], [[QV-11 After the over-fitting audit|QV-11]], `proposals/failures_as_evidence.md`; to be linked on merge).

Detailed builder specification and forensic baseline: [docs/review/42_enforcement/design.md](../../review/42_enforcement/design.md).

## Summary

Cybertron 2's existing process tooling (`tools/records.py`, `tools/hygiene.py`, `tools/records_hooks.py`, `.github/workflows/records.yml`) succeeded at **post-hoc auditability**—enabling detailed forensic audits (`02zzp`, `wave_regressions.md`, `02zzzm_patterns`, `02zzzp_overfit`)—but failed to stop **in-the-moment drift, silent drops, pattern decay, and agent over-fitting**.

A forensic audit on 8 Dec 2026 explains why: AI sessions optimize relentlessly for whatever produces a hard error inside their tool loop. Where hooks block (`Agent:`/`Thread:` commit trailers), compliance is 91% on `main` and 100% across 489 commits on active `claude/*` branches. Where nothing blocks (code quality, tests, layer boundaries, prompt coverage, check-weakening, stale chores, long-lived branches), regressions accumulate silently while `.github/workflows/records.yml` reports 25/25 green.

This proposal unifies the three parallel process tracks (`[[W-65 The records system|W-65]]`, `[[WA-6 Checks and CI for the overhaul|WA-6]]`, `[[WV-5 An audit for over-fitting|WV-5]]`) into one coherent **three-layer enforcement architecture**:
1. **Fast local write-time feedback** (`PostToolUse` `ruff` hook + upgraded `commit-check` guarding protected check files), treated explicitly as UX speed rather than the gate.
2. **A single required, path-aware PR gate on GitHub Actions (`ci-gate`)** enforcing lint (`BLE001`, `TID251` banning `random`), import layers (`import-linter`), objective architectural ratchets (`tools/arch_checks.py` + `tools/baselines.json`), held-out multi-world load checks, anti-overfitting check-separation (`check` commit type + `Cause:` trailer per [[DV-4 A failed check is evidence|DV-4]]), `hygiene.py --diff`, and unit tests (`pytest -m "not slow"`).
3. **Deep verification & nightly guards** covering stored bot-played replays and prompt snapshots ([[OA-1 Build the migration's safety net now, as test code only|OA-1]]), live-world replay coverage (catching dead code/prompt paths), Hypothesis property tests, strict Pyright on contract modules only, and stale-branch / `WORLD_SCHEMA` collision alerts—paired with an independent fresh-context verifier on the real run path for non-trivial builds.

At the same time, it **slims down recordkeeping friction** by finishing bot-rendered views (`WORK.md`, `OPEN.md`, `DECISIONS.md` rendered only by `records.yml` on `main`, never committed on code PRs), converting `hygiene.py` from a 310-chore wallpaper report into a diff-only ratchet, and introducing a two-tier ask filter so Zach's `OPEN.md` queue holds only Tier-1 decisions.

## The proposal

### 1. Three layers of feedback (and one true gate)

| Layer | Trigger | Purpose | Fails build? |
|---|---|---|---|
| **1. Local write-time hooks** (`.claude/settings.json`, `tools/records_hooks.py`) | `Edit`/`Write` (`PostToolUse`), `git commit` (`PreToolUse`), turn end (`Stop`) | Catch lint bugs (`ruff`), missing trailers, and accidental edits to protected checker files *while the line is still in context*. | Advisory / local UX only (hooks fail open and do not load outside the repo, [[D2-285 The records brief is run by hand after each compaction for now, since…|D2-285]]). |
| **2. Required Fast PR Gate** (`.github/workflows/ci.yml` → `ci-gate`) | Every `pull_request` to `main` (path-aware: docs-only PRs finish in ~15 s; code PRs in ~1–2 min) | The **only real enforcement boundary** ([[DA-3 The architecture's checks|DA-3]], [[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|DA-4]]): lint, layer imports, load checks on a 4-world held-out set, objective ratchets, anti-overfitting diff guard, `hygiene.py --diff`, fast unit tests. | **Yes — required check for merge / auto-merge on `main`.** |
| **3. Deep Verification & Nightly** (`.github/workflows/ci.yml` engine job + `.github/workflows/nightly.yml`) | PRs touching `cybertron2/engine/`, `cybertron2/wild/`, `cybertron2/landgen/`, `c2viz/`; plus nightly on `main` | Stored bot-played replays and prompt snapshots ([[OA-1 Build the migration's safety net now, as test code only|OA-1]]), live-world replay `coverage`, Hypothesis property tests, strict `pyright` on contract modules, stale-branch (>5 days) and cross-PR `WORLD_SCHEMA` collision alerts. | **Yes** on engine/world/mind PRs (replays + snapshots); nightly reports on `main`. |

### 2. Mechanical code & architectural checks (off-the-shelf first)

All tool settings live in `pyproject.toml` (`[project.optional-dependencies] ci`):
- **`ruff`** (`E9`, `F`, `B`, `BLE001` broad `except`, `TID251` banning `import random` in `cybertron2/engine/` and `cybertron2/wild/`): enforces no silent exception swallowing and keyed `w.rng` draws.
- **`import-linter`**: enforces the six one-way engine layers (`kernel → world rules → society → minds → day → harness`), forbids the engine importing `landgen`, `capacity`, or `c2viz`, and restricts satellites to their `touch.py`. Existing 5 backward imports sit in `ignore_imports` as a shrinking ratchet.
- **`tools/arch_checks.py` + `tools/baselines.json`**:
  - Runs `iface.check()`, `c2viz/touch.py check()`, `test_cybertron2_schema.py`, and loads a **fixed 4-world held-out set** (Eelmouth, an old water world `water/river`, a generated world, and `valley_s5`).
  - Tracks six objective ratchets that may only fall: backward imports, in-function imports (1,034), `here._w` outside `here.py` (73), generic `set`/`set_thing` calls (187 / 48), duplicate module tables, and broad `except` sites (21).
- **Stored bot replays & prompt snapshots ([[OA-1 Build the migration's safety net now, as test code only|OA-1]])**: 4 bot-played journals replayed strictly in CI, plus rendered system/turn prompt snapshots (`view.py` + `iface.py`). Any stimulus diff requires an explicit snapshot update and an `Instrument-Change:` commit trailer. The checkpoint-plus-changes property check scopes to `apply`-managed tables first (explicitly noting `waters.link` dict aliasing and `mind`/`today` until migrated, and fixing `branch.STEPS` missing `"evening"`).
- **Live-world replay coverage + strict Pyright on contract modules only**: surfaces new engine/prompt code never executed by any live world (`wave_regressions.md` #2), without typing noise on 40k untyped legacy lines.

### 3. Mechanical anti-overfitting enforcement (operationalising [[DV-4 A failed check is evidence|DV-4]] / [[WV-5 An audit for over-fitting|WV-5]])

To stop agents from patching the check instead of the model (`02zzzp_overfit`):
1. **Protected check paths:** `cybertron2/landgen/gates.py`, `cybertron2/landgen/gate_check.py`, `cybertron2/landgen/vocab.py` promises, `warn_only` additions in `cybertron2/specs/`, and assertion-loosening or skip-marker additions in `tests/`.
2. **Separated `check` commits:** Both `records_hooks.py commit-check` and CI's `anti-overfit-guard` block any commit typed `build` or `fix` that modifies protected check paths. Check changes must land in a standalone commit typed `check` (added to `records.py` `TYPES`) carrying a `Cause:` trailer stating why the check itself is wrong ([[DV-4 A failed check is evidence|DV-4]]), naming the check owner or Zach.
3. **Held-out multi-world CI set:** Every engine/generator PR is graded against the fixed 4-world set so single-world tuning (e.g. Eelmouth-only fixes) fails immediately on the other worlds.
4. **Independent fresh-context verification on the real run path:** Non-trivial builds record an executable `accept` command on their thread before coding (`failures_as_evidence.md` §2.1) and are verified before merge by a fresh agent/subagent given only the decision, acceptance criterion, and git diff (not the builder's narrative), running with real packs and run gates and reporting failures and unchecked gaps first.

### 4. Slimming down recordkeeping friction (fixing [[W-65 The records system|W-65]]'s unfinished pieces)

1. **Bot-rendered views on `main` (completing `records_and_workflow.md` §3):**
   - On feature branches/PRs, `tools/records.py` writes only per-item files (`docs/cybertron2/items/<ID>.md`, already conflict-free via [[DV-1 Every new record id|DV-1]] session codes) and skips rendering `WORK.md`, `OPEN.md`, and `DECISIONS.md` (`--no-render` default off `main`).
   - On push/merge to `main`, `.github/workflows/records.yml` renders those three views and commits them alongside the Obsidian `vault` rebuild.
   - Eliminates view-clobbering rebases (`9bcbf77`) and constant PR merge conflicts while waiting on auto-merge ([[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|DA-4]]).
2. **`hygiene.py --diff` ratchet:** Baseline the existing 310 chores once (`tools/baselines.json`) and fail CI *only* on newly introduced hygiene regressions (broken links, scratchpad paths, undated items, or chore count rising above baseline).
3. **Two-tier ask filter & WIP limits:**
   - **Tier 1 (`OPEN.md` asks, goes to Zach's digest):** domain/philosophical boundaries, experimental stimulus changes, replay cutoffs, paid live runs, irreversible cross-session contracts.
   - **Tier 2 (stays in PRs/tests/code, no `Q` item):** internal refactors, test harnesses, linter baselines, bug fixes with stated root causes.
   - Nightly CI flags code branches >5 days unmerged and warns when two open branches bump `WORLD_SCHEMA` to the same version.

### 5. Phased rollout (4 short PRs, built by a builder session once approved)

| PR | Scope | Blocking? |
|---|---|---|
| **PR 1** | `pyproject.toml` tool configs + `tools/arch_checks.py` + `tools/baselines.json` + `.github/workflows/ci.yml` (report-only; measure real Actions runtime). | Report-only |
| **PR 2** | 4 stored bot-played replay fixtures + prompt snapshots ([[OA-1 Build the migration's safety net now, as test code only|OA-1]]) + `hygiene.py --diff` + anti-overfitting diff guard + `branch.STEPS` fix. | Report-only → green |
| **PR 3** | Bot-rendered views in `records.yml` + non-`main` `--no-render` in `records.py` + `check` commit type + `PostToolUse` hook in `.claude/settings.json`. | Local + `records.yml` |
| **PR 4 / Settings** | Enable GitHub branch protection on `main` requiring `ci-gate` + auto-merge ([[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|DA-4]], [[OA-3 Make DA-4 enforceable|OA-3]]) + `.github/workflows/nightly.yml`. | **Enforced** |

Full file-by-file configs, scripts, and rollout details are in [docs/review/42_enforcement/design.md](../../review/42_enforcement/design.md).

## Why

Forensic measurements taken on 8 Dec 2026 across `main` and all five active `claude/*` branches (detailed in `docs/review/42_enforcement/design.md` §1):
- **Hooks work where they block:** `commit-check` achieved **100% `Agent:`/`Thread:` trailer compliance across 489 unmerged commits** on active `claude/*` branches and **90.6% (96/106)** on `main` since 20 Nov. All 10 non-compliant `main` commits came from one `c2viz site` session on 3 Dec likely launched outside the repository ([[D2-285 The records brief is run by hand after each compaction for now, since…|D2-285]]), and `records.yml` still passed green (`25/25` runs) because `check-commits` and `hygiene.py` run with `|| true`.
- **Streetlight / write-only bias:** While `records.py` succeeded at *opening* items (920 items; 64% of active branch commits touch item files; 69% of recent `main` commits are records/docs), *closing, updating, and enforcing code/checks* degraded:
  - `hygiene.py` chores grew monotonically from **122 (9 Nov) → 181 (20 Nov) → 274 (24 Nov) → 310 (8 Dec)** (`115` decisions missing from spec, `54` stale spec files, `157` `OPEN.md` findings, `46` `WORK.md` findings).
  - Long-lived branches hid work from `main` entirely: `claude/fervent-carson-601q18` holds **328 unmerged commits including 28+ decisions (`[[D5-1 Monoculture benchmark runs seed the graded goal line, in the same…|D5-1]]` to `[[D5-28 The lines a person keeps word for word|D5-28]]`)** invisible in `main`'s `DECISIONS.md`; `claude/zen-mayer-5so84r` holds 100; `claude/eloquent-cori-2382wu` holds 60.
  - Active cross-branch collision already occurred (`[[W4-1 Node positions|W4-1]]` on `pensive-ramanujan` bumps `WORLD_SCHEMA = 16`, colliding with `[[WA-1 Goods with identity|WA-1]]`'s planned schema 16).
  - During the same week `records.py` launched, the engine suffered 14 regressions (`wave_regressions.md`), 40/74 unbuilt design gaps (`build_gaps.md`), a 3× jump in named-branch density (`A_physics.md`), and systematic check-weakening (`02zzzp_overfit`).

Moving enforcement from post-hoc prose and bookkeeping to **in-the-moment mechanical gates** fixes the actual incentive loop AI sessions optimize against.

## Alternatives considered

- **Add more rules to `CLAUDE.md` and `how_we_work.md`:** History (`target.md` §16, `A_physics.md` §7.4, `02zzzp_overfit`) shows prose rules hold only until the next hand-over or compaction. Rejected.
- **Rely solely on local Claude Code hooks:** Hooks fail open, do not load when a session starts outside the repository (`[[D2-285 The records brief is run by hand after each compaction for now, since…|D2-285]]`), and can be bypassed. Kept for fast in-turn feedback, never as the sole gate.
- **Keep `[[W-65 The records system|W-65]]`, `[[WA-6 Checks and CI for the overhaul|WA-6]]`, and `[[WV-5 An audit for over-fitting|WV-5]]` as separate process tracks:** Produces conflicting rules (e.g. `[[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|DA-4]]` PR auto-merge colliding with `records.py` committing rendered views; `[[WA-6 Checks and CI for the overhaul|WA-6]]` code CI omitting `[[WV-5 An audit for over-fitting|WV-5]]` check protection). Unified here under [[WR-1 Record-keeping to enforcement redesign|WR-1]].
- **Run full slow pytest suite + type-check the whole 40k-line repo on every PR:** Too slow and noisy (319 basic pyright errors from untyped row dicts), pushing agents to bypass CI. Rejected in favor of fast path-aware `ci-gate` + strict pyright on contract modules only + nightly deep checks.
- **Keep hand-committing `WORK.md`/`OPEN.md`/`DECISIONS.md` on feature branches:** Already caused rebase clobbers (`9bcbf77`) and breaks `[[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|DA-4]]` auto-merge. Rejected.

## Open questions (for Zach)

1. **Unified three-layer enforcement architecture and folding ([[QR-1 Whether to adopt the unified three-layer enforcement architecture|QR-1]]):** Adopt the three-layer design (local `PostToolUse`/`PreToolUse` hooks + required path-aware `ci-gate` PR workflow + deep replays/snapshots/nightly) and fold `[[W-65 The records system|W-65]]`, `[[WA-6 Checks and CI for the overhaul|WA-6]]`, and `[[WV-5 An audit for over-fitting|WV-5]]`'s process tracks under [[WR-1 Record-keeping to enforcement redesign|WR-1]]?
2. **Mechanical anti-overfitting gate ([[QR-2 Whether to enforce anti-overfitting mechanically in commit-check and…|QR-2]]):** Block `build`/`fix` commits touching protected check/gate/promise/`warn_only`/test-tolerance paths in `commit-check` and CI unless separated into a `check`-typed commit with a `Cause:` trailer ([[DV-4 A failed check is evidence|DV-4]]), plus enforce the 4-world held-out CI set and fresh-context verification on the real run path?
3. **Bot-rendered views on `main` ([[QR-3 Whether to finish the bot-rendered views rule|QR-3]]):** Stop rendering `WORK.md`, `OPEN.md`, and `DECISIONS.md` on feature branches/PRs and let `records.yml` render and commit them on `main` after merge (finishing `records_and_workflow.md` §3 and unblocking `[[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|DA-4]]` auto-merge)?
4. **Diff-only hygiene ratchet and two-tier ask filter ([[QR-4 Whether to convert hygiene.py into a diff-only CI ratchet|QR-4]]):** Convert `hygiene.py` to fail CI only on new regressions above the baseline, and reserve `OPEN.md` asks for Tier-1 choices while Tier-2 engineering work proceeds behind green CI?

## Affects

- `docs/cybertron2/spec/process/how_we_work.md` (unifies [[D2-232 The records as items|D2-232]]..[[D2-239 Zach's views and the hand-offs|D2-239]], [[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]]..[[D2-355 Tests a change runs only the tests of the modules it touches|D2-355]], [[DA-3 The architecture's checks|DA-3]], [[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|DA-4]], [[DV-4 A failed check is evidence|DV-4]])
- `docs/cybertron2/spec/architecture/checks.md` (when merged from `arch`)
- `pyproject.toml`, `.github/workflows/ci.yml`, `.github/workflows/nightly.yml`, `.github/workflows/records.yml`
- `.claude/settings.json`, `tools/records.py`, `tools/records_hooks.py`, `tools/hygiene.py`, `tools/arch_checks.py`, `tools/baselines.json`
- `tests/fixtures/replays/`, `tests/snapshots/prompts/`, `cybertron2/engine/branch.py`

## History

- 27 Dec 2026: accepted in part: [[DR-9 A pull request is merged by one command, which refuses unless every…|DR-9]] (A pull request is merged by one command, which refuses unless every check passed).
- **8 Dec 2026:** Proposed by `critic` (`R`) at Zach's ask to open the record-keeping → enforcement redesign as umbrella thread `[[WR-1 Record-keeping to enforcement redesign|WR-1]]`, folding `[[W-65 The records system|W-65]]` (on `main`) and coordinating the folding of `[[WA-6 Checks and CI for the overhaul|WA-6]]` (`arch`) and `[[WV-5 An audit for over-fitting|WV-5]]` (`c2viz`). Forensic audit of hooks, GitHub Actions, `WORK.md` chore trends, and active `claude/*` branches recorded in `docs/review/42_enforcement/design.md`. Asks `[[QR-1 Whether to adopt the unified three-layer enforcement architecture|QR-1]]` to `[[QR-4 Whether to convert hygiene.py into a diff-only CI ratchet|QR-4]]` opened. Nothing built.

## Sources

- `tools/records.py`, `tools/records_hooks.py`, `tools/hygiene.py`, `.claude/settings.json`, `.github/workflows/records.yml`
- `docs/cybertron2/WORK.md`, `docs/cybertron2/spec/process/how_we_work.md`, `docs/cybertron2/proposals/records_and_workflow.md`
- `docs/review/41_architecture/contracts.md` and `target.md` §§15–16 (`origin/claude/zen-mayer-5so84r`, `[[W-112 Priority thread b|W-112]]`, `[[WA-6 Checks and CI for the overhaul|WA-6]]`, `[[DA-3 The architecture's checks|DA-3]]`, `[[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|DA-4]]`, `[[OA-1 Build the migration's safety net now, as test code only|OA-1]]`, `[[OA-3 Make DA-4 enforceable|OA-3]]`)
- `docs/cybertron2/proposals/failures_as_evidence.md` and `docs/review/37_growth/02zzzp_overfit/README.md` (`origin/claude/eloquent-cori-2382wu`, `[[WV-5 An audit for over-fitting|WV-5]]`, `[[DV-4 A failed check is evidence|DV-4]]`)
- `docs/review/37_growth/02zzzh_hunt_fish/wave_regressions.md`, `docs/review/37_growth/02zzzm_patterns/A_physics.md` §7, `D_senses.md` §7
- `cybertron2/engine/waters.py`, `cybertron2/engine/journal.py`, `cybertron2/engine/branch.py`, `cybertron2/engine/world.py`
