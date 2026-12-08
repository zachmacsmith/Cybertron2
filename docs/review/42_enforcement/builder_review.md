# 42: The builder's review of the enforcement redesign, and the defaults taken (WR-1, WB-1)

Session `builder` (`B`), 8 Dec 2026. A review of [proposals/enforcement_redesign.md](../../cybertron2/proposals/enforcement_redesign.md)
and [design.md](design.md) against the code, and the eleven recommendations Zach told the builder to go ahead with (8 Dec: "go
ahead with your recommendations, start the report-only piece"). They are defaults taken, not decisions: each can be overturned.

## 1. What was checked, and what the design gets wrong

| Claim in the design | Measured 8 Dec | Consequence |
|---|---|---|
| A fast gate of 1 to 2 minutes runs `pytest -m "not slow"` | Only one test is marked `slow`; the "fast" run is the whole suite: 963 passed and 18 skipped in 13 minutes on 4 cores (50 CPU-minutes) | The fast tier needs tests marked, or it is not fast (default 4) |
| `branch.STEPS` lacks `"evening"` | True: `run.py` opens `J.open_step(day, "evening")`; `STEPS.index("evening")` raises, so rewinding or forking an evening world fails | Fixed in WB-1 |
| The held-out set includes `water/river.yaml` | It exists (an earlier reading of this review said not: a listing cut short) | Used as written |
| Zero `import random` outside `world.py` | `climate.py`, `views.py` and `generate.py` import it (keyed `random.Random(seed string)`, deterministic) | The ban needs those three listed, or it fails on day one |
| Ratchets stored as numbers in `baselines.json` | `hygiene.py` counts spec files as old by date, so a stored total goes up with no change; every PR that lowers a counter edits one shared file | Compare each PR against its merge base, computed in CI; no stored totals |
| Stored bot replays as the safety net | A 5-day bot run of `valley_s5` takes 4.6 s and replays strictly in 3.4 s with no mismatch; but the generic bots missed meals from day 1 and 8 of 17 people died in 4 days (cause not checked) | Replays are cheap; the bots must exercise the world first (default 2) |
| Docs-only PRs pass in 15 s, and records go straight to `main` (DA-4) | GitHub protects a branch, not paths: both cannot hold once `main` is protected | Default 1 |
| (found while building) | The load check's first run: after a 3-day bot run Eelmouth holds `buildings.crew`, `gap` and `sections` (its weir), which the declared world shape does not list; the schema test never runs Eelmouth | Recorded as LB-1 for the schema's owner; listed as a known fault |
| Lint, import rules and counters as the first PR | Of the 14 regressions in `wave_regressions.md`, none would be caught by them; replays on old worlds, prompt snapshots and the check-edit guard catch about 6 (#1, #3, #7, #9, #12, #14) | Value is in the replays and the guard; built in that order |
| Byte-exact replays as the gate | Every legitimate engine change breaks them; regenerating by reflex is the over-fitting move the design means to stop | Default 2 |

`ruff` with the proposed rules (`E9,F,B,BLE001`, B023 ignored) finds 256 today: 94 unused loop variables (B007), 62 `zip` without
`strict` (B905), 41 unused imports, 20 unused variables, 17 blind `except`, 10 f-strings without placeholders, 12 others; 51 fix
automatically.

## 2. The defaults taken (8 Dec)

1. **How work reaches `main`:** everything through a pull request in the end, records-only ones auto-merging; `records commit`
   will open and auto-merge the pull request itself. Until that tooling exists, CI runs report-only and `main` stays unprotected.
2. **The stored replays:** both a byte-exact replay (a change detector) and rules about outcomes on bot runs (fishers can set
   traps on old fishing worlds, each livelihood's bots produce, no mass starvation in 5 days). Regenerating a fixture is a check
   change: a stated cause and a summary of what changed in the outcomes. The bots are made to work first. Fixture worlds:
   Eelmouth, `water/river`, `valley_s5`, a generated world with people (`ladder/ladder_b00`).
3. **Changing a check** (QV-11, after DV-4): the unit is the pull request. A pull request that changes a protected check carries
   only that change and states its cause. Protected: `landgen/gates.py`, `landgen/gate_check.py`, added `warn_only`/`waive`
   in specs, added `skip`/`xfail` in tests, replay fixtures and prompt snapshots, the CI and check configuration. Not all of
   `vocab.py`; not "widened tolerances". CI fails hard; a change to the gate that decides whether a run may start goes to Zach.
4. **What runs on each code PR:** the long tests marked `slow`; each PR runs the quick set, the load check, the replays and the
   guards in about 3 minutes; the full suite nightly.
5. **Prompt changes:** the builder explains each in an `Instrument-Change:` trailer; Zach gets a weekly digest of prompt and
   senses changes, not an ask for each.
6. **Merge method:** rebase-merge, which keeps each commit's type and trailers (`records check-commits` reads them).
7. **Dev tools** (QA-13): ruff with the rules above, its 51 automatic fixes made, failing only on findings a PR adds;
   import-linter with today's backward imports listed so they only shrink; strict pyright on `schema.py` and `iface.py` only.
   Counters only where a decided architecture rule stands behind them (backward imports, `here._w` outside `here.py`, `random`
   in the engine); not the in-function-import or generic-`set` counts.
8. **Hygiene:** CI fails a pull request only on problems it introduced (a broken link, a scratchpad path, a future date, a new
   decision with no spec), compared with its merge base; not on chores that come with time. The views rendered by the bot on
   `main` only (QR-3) follow default 1.
9. **Two tiers of asks:** Tier 1 (to Zach): domain or philosophy; changes to what agents are shown (through the digest of 5);
   replay cutoffs and breaking schema changes; loosening the run gate; paid runs and publishing. Tier 2 (no ask, behind green
   CI): the rest. Zach may edit the Tier 1 list.
10. **The independent verifier:** CI runs each thread's `accept` commands; a fresh-context model verifier runs only when Zach or
    the owner asks.
11. **Records:** QR-1 and QR-2 closed as defaults taken here; WR-1 stays the umbrella; W-65 stays where the critic put it
    (under WR-1) unless 37.2 objects; this session is `builder` (`B`).

## 3. Build order

1. **WB-1, report-only CI:** the evening fix; `tools/arch_checks.py` (load check on four worlds, check-edit guard, hygiene and
   ruff compared with the merge base); `.github/workflows/ci.yml` reporting only; its runtime measured.
2. Bots that play the fixture worlds; stored replays and outcome rules; prompt snapshots (defaults 2, 5).
3. Tests marked `slow`; ruff fixes; import-linter; pyright on two modules (defaults 4, 7).
4. `records commit` opening auto-merging pull requests; views rendered on `main` by the bot; then branch protection with Zach's
   go (defaults 1, 6, 8).

## 4. Revised while building WB-2 (8 Dec)

Default 2 is built differently from its wording, for three reasons found on measuring:
- **The starvation rule was wrong.** At the pre-wave commit (f728a3b7) the generic bots also starve `valley_s5` (7 dead by day 4,
  against 8 now): it is how scripted bots meet that world, not a regression, and H-3 keeps scripted bots to smoke tests. Making them
  feed a village is not their job.
- **Stored run fixtures are costly and fragile.** Four 3-day bot runs are about 10 MB of journal, added to git history at every
  legitimate change; and checkpoints written under Python 3.13 here need not match 3.12 in CI byte for byte.
- **Nothing needs storing.** Two bot runs of the same world on the same code hold the same world state byte for byte at every step
  (only the runner's bookkeeping differs, in key order, from parallel workers). So CI plays each held-out world with bots on the
  change and on its merge base, on the same machine, and compares.

What is built (`tools/arch_checks.py behaviour`): for each of the four worlds, 3 days with bots on both trees; the first step whose
world state differs; the outcome counts side by side (events by kind, acts refused, deaths); any kind of event that happened at
the base and no longer does; the prompts (each turn's and each system prompt) that changed, with the first diff. A change in
behaviour needs a `Behaviour-Change:` trailer saying why; a change in what agents are shown, an `Instrument-Change:` trailer
(default 5). Report-only, about 90 s. Tried: on this branch nothing changes; a planted change (the "## Now" heading renamed, the
bots kept from making) shows the world differing from d0.work, `event make` 9 to 0, 45 of 60 prompts changed with the diff, and
fails under `--strict` on all three counts.

**Replaced the same day by arch's harness, then restored as the one harness (8 Dec).** arch built reference bot runs with stored
hashes and prompt snapshots (`tests/reference_runs.py`, WA-8) at the same time; two harnesses for one job would drift (the critic,
relayed by Zach). This branch removed `behaviour` in favour of arch's; arch, crossing, withdrew its own in favour of this one (board
on `claude/overhaul-build-plan`, 8 Dec), so for a few hours neither ran. Settled: `behaviour` is the one harness, stores nothing,
and took arch's two additions: world state compared **by value** (keys sorted, so rows moved without a value changed are no
difference), and the **reply schema** (`prompt.schema_for(Here, Mind)` on the final state after `waters.link`) compared for five
people a world, since reordered enums change what models answer in with no prompt line changed. It plays the worlds Zach named for
it (8 Dec, through arch: "the ones used for monocultural runs or very big shared runs"): World 0b, m1, m5 (copied from bench's
branch as `tests/fixtures/mono_m1.yaml`, `mono_m5.yaml`), `peoples/w4`, `water/runs_models`, and Eelmouth with the runs bots; 6
days, in parallel, in its own CI job, about 2 minutes on 4 cores. The four held-out worlds stay with the load check. Prompts are
every request's text from the journal, not one a person a day. Tried: against main nothing differs; a planted heading rename shows
48 of 116 Eelmouth prompts changed with the diff, an enum reorder 5 of 5 reply schemas; both fail under `--strict` for want of an
`Instrument-Change:` trailer. Protected: the fixtures it plays. Commit `813e7b16`, in pull request 2.

Left of default 2 and OA-1: strict replays of stored *model* journals (live runs), whose answers cannot be played again; that
needs the replay cutoff (QA-3), Tier 1. The checkpoint-plus-changes property test (OA-1) is not built.

## 5. The test suite in CI (default 4, revised 8 Dec)

Measured on 4 cores (`--durations=0`): the whole suite is 13 minutes, about 50 CPU-minutes; tests over 3 s are 2,687 s of it. A
3-minute quick set would have moved 176 tests (2,334 s), mostly the wild, water and keeping tests, out of each change's CI: the areas
of the wave's regressions. Instead every test but seven runs on every change, in 4 parallel jobs balanced by measured seconds per
file (`tools/arch_checks.py shard`, `tests/durations.json`; Actions minutes are free on a public repository). The seven, each over
60 s (one 197 s, the floor of any split), are listed in `tests/slow_tests.txt`, marked slow by `tests/conftest.py` without touching
their files, and run in the nightly full suite (`.github/workflows/nightly.yml`). Locally a shard takes 2 min 48 s.

*Current as of 8 Dec 2026.*
