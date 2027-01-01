---
id: docs/review/38_space_engine/80_capability_audit/E_admission_pipeline.md
kind: note
updated: "2026-12-21"
---
# E. The admission pipeline: what exists, what is missing, the smallest build

*note · `docs/review/38_space_engine/80_capability_audit/E_admission_pipeline.md`*

> Most of the parts exist in some form, but in scattered pieces, and none of them is joined to a mechanic. Three are strong. First, a report-only CI that plays six named worlds with bots on each change and compares them with the merge base. Second, a journal detailed enough to audit any run's economy 


Audit of cybertron2's testing and measurement against Zach's proposed pipeline (21 Dec). Read-only: main (a7665763), `origin/claude/arch-overhaul`, and
the benchmark branch `origin/claude/fervent-carson-601q18`.

## Summary

Most of the parts exist in some form, but in scattered pieces, and none of them is joined to a mechanic. Three are strong. First, a
report-only CI that plays six named worlds with bots on each change and compares them with the merge base. Second, a journal
detailed enough to audit any run's economy after the fact. Third, the benchmark session's hand-run audit scripts, which already
compute food by source, return per unit of work, the seed-loss breakdown and use of each mechanic. Five things are missing
entirely:

1. **A card.** The records have no item kind for it, and no field anywhere holds a target capability, a gate, a prediction or a
   kill criterion.
2. **A tutorial or instruction test of one mechanic.** The goal probes have the machinery, but nobody points it at a mechanic.
3. **An economy audit that runs on any run by itself.** The scripts hard-code their run lists and map each food source by hand
   from the reason text, so a new source would be silently lumped in with processing.
4. **A comparison of live-run metrics across engine versions.** Engine versioning exists only on the unmerged benchmark branch.
5. **Any way to keep agents from editing the tests that judge them.** The check guard is report-only, there is no file assigning
   owners to paths, and main is not protected.

The cheapest high-value builds cost no model calls:
- merge engine versioning to main;
- turn the audit scripts into one tool;
- run that audit on the CI bot runs, which would have flagged the weir's 17 meals a take, because bots show what a source yields
  even though they show nothing about behaviour ([[D2-298 Bot runs test interfaces and basic functioning only|D2-298]]).

After those come a card item kind, backfilled from [[W4-2 Every engine mechanic and every proposed extension audited against…|W4-2]]'s audit, and a three-rung probe tool reusing the goal probe's kept line:
it asks whether a model knows a mechanic, uses it when told, and uses it unprompted. A Haiku regression suite of 2 worlds × 3 seeds
costs about $10–15 a version.

---

## 1. A card for every mechanic, before code, in the records graph

**Exists**
- The records have seven kinds: thread, ask, deferred, offer, conflict, decision and history (`tools/records.py:57`,
  `KINDS = {"W","Q","L","O","C","D","H"}`). Documents count as nodes too (proposals, spec, notes). There is no card or mechanic
  kind, and no item anywhere carries capability, gate, measurement or kill fields.
- **The proposal template** (CLAUDE.md, `proposals/README.md`): Status, Owner, Summary, The proposal, Why, Alternatives, Open
  questions, Affects, History, Sources. It asks nothing about what a mechanic is for, or how anyone would know it works.
- **The feature manifest on the overhaul branch:** `cybertron2/engine/packages.py:48` (`class Package`: name, rows, night, signs,
  verbs, seed, bot_policies, `required` …), one per feature folder (`features/*/package.py`), each with a `ceilings.toml`. This is
  the natural place to point a card at the code it covers. It lists what a feature *adds*, never what it is *for*.
- **Predictions written down before any data:** `cybertron2/specs/calibration/expectations.yaml` ("the ranges ... written before
  calibrating") is the pattern a card's prediction should copy. It covers weather and land only.
- **"Acceptance frozen before coding":** `docs/review/42_enforcement/design.md` §4 proposes an `accept` field on a thread with 1–3
  commands on the real run path. It was never built: there is no `accept` field in `records.py` or in any item.
- **A free source for the Gate field:** `cybertron2/capacity/ladder.py` already computes people fed with and without each switch
  (`SWITCHES`: fields, broken ground, manure, seed selection, master farmers, winter crop, hunting; `DIALS`: cooking, storage,
  weeding, tools, rotation, herds). `bench/m1_m5_food_check.md` reads it per home ("standing" against "worked"). It covers food
  only: nothing for exchange, collective works or knowledge.
- **A hook for blocking:** the commit check (`tools/records_hooks.py`, PreToolUse on `git commit`) already refuses commits with
  missing trailers, and `TYPES` includes `build`.

**Missing:** the item kind, its required fields, links from the card to its code and tests, and any check that a build has a card.

**Smallest build** (about 150 lines in `records.py`, no new tool)
- A new kind, `K` (card), made with `records new K`, with these front-matter fields:
  - `capability` (C-ids);
  - `gate` (text), `ceiling_without` / `ceiling_with` (from `capacity.ladder` where it is food; else stated);
  - `cross_household` (the dependency it creates, or "none");
  - `measure` (an audit metric name, see §5);
  - `probe` (the three rung worlds, see §2);
  - `predict_strong`, `predict_weak`, `kill` (a threshold on a named metric);
  - `cost_words`, `cost_acts`, `cost_run_usd`;
  - `code` (package and rows), `tests` (owned test paths, §8);
  - `status`: draft, probed, isolated, integrated, admitted, frozen or killed.
- `records check` fails a card with an empty required field.
- The commit check treats a `build` commit that adds a technique, verb, item or package row and has no `Card:` trailer as soft at
  first, then hard.
- Lock `predict_*` and `kill` once a card leaves draft: changing them needs `--by zach`, so a prediction can't be edited to fit
  the result.
- A rendered view, CARDS.md.
- **Backfill:** [[W4-2 Every engine mechanic and every proposed extension audited against…|W4-2]]'s audit tables are the first cards, one per mechanic.

## 2. Unit test: a tutorial world with instructions, run by Opus; it must succeed

**Exists**
- **The live acceptance check** (`docs/review/40_stable_engine/acceptance.md`, 25 Nov): Eelmouth over 4 days (3 Opus heads, 1
  Sonnet, 4 Haiku) cost $2.12; World 0b with Haiku 4.5 over 4 days cost $5.70. Every refusal was read with `tools/refusals.py`
  (works on any run directory). It found **five engine faults** (for example "drive" read as the herd act rather than the hunting
  craft), all fixed with tests. This is the nearest thing to a unit test, but it covers a whole world, gives no instructions and
  checks no particular mechanic.
- **The goal probe** (`38_space_engine/53_goal_probe_design.md`, `54_goal_probe_results.md`; maker
  `cybertron2/specs/make_goal_probe.py`): three arms, run as 18 runs of 6 days for about $14.
  - The arms are no goal, a family memory, and a graded line. Each is fixed for good in the "kept" lines ([[D4-64 Lines kept for good, passed on through care, replacing customs|D4-64]]), so it can't be
    dropped.
  - Result: "a graded number is hit exactly, and fast". So **the "told" channel works**, and the no-goal arm is the "unprompted"
    rung.
  - The hunger probe (`66_hunger_probe_design.md`) reuses the maker with a cost attached, a child who goes hungry.
- **The replay probe** (`79_wording_probe.md`, `79_wording_probe/wording_probe.py`): it re-asks real prompts with one change, 21
  calls in all. This is the cheap way to test "knows it": ask the question at a real decision point, with no run.
- **Free coverage of the interface:**
  - the act tour (`tools/act_tour.py`) tries every act, alias and technique on a lived-in world in CI and records the result or
    refusal;
  - the world check (`cybertron2/world_checks.py`) and the start gate (`landgen/gate_check.py`, P1–P21, M1–M8, and a dry probe
    that tries each technique once) prove a craft is *possible*.

  [[D2-298 Bot runs test interfaces and basic functioning only|D2-298]] limits all of these: "bot runs test interfaces and basic functioning only".
- **Name clash:** the benchmark session's "ladder tests" (`bench40/ladder_tests.md`) are the *dependence ladder* of worlds, not
  the knows / told / unprompted probe, which nothing runs per mechanic.

**Missing:** a tutorial world per mechanic, a pass criterion, and a runner.

**Smallest build:** `tools/probe.py CARD`, extending `make_goal_probe.py` rather than writing a new maker.
- **The world:** one household of two adults, both Opus, food plentiful (as the goal probe does, so hunger doesn't confound), the
  mechanic's inputs at hand, and the craft known at capable.
- **Three arms, one per rung:**
  - *Told:* a kept fixed line instructing the act, e.g. "Today set a trap in the river and take the catch". This is the unit
    test.
  - *Unprompted:* the same world with no line.
  - *Knows:* one replay-probe call at a day-1 prompt: "How could your household get more fish?"
- **Pass:** in the told arm, the card's `measure` event happens within 3 days, and `refusals.py` finds no refusal kind unexplained.
  A fail in the told arm means the interface is broken; a pass told and a fail unprompted is the planning gap the ideology wants
  to separate from the menu.
- **Cost:** Opus ran about $0.18 a person-day (all-Opus Fallowmere: $129 for 12 founders × 60 days). Two people × 3 days is about
  $1.10 an arm, so **about $2.50 a mechanic** for all three rungs.
- **Do these first** on the existing mechanics the runs never used or barely used: drives and nets (never), hunting (0.08 return),
  the mill, the pack ox (from `bench40/food_returns.md` and the river run findings). That answers "planning or menu?" before any
  new mechanic is built.

## 3. Isolation test: a seeded-knowledge world, does the gate behave as the card predicted?

**Exists**
- **The nutrition worlds are seeded-knowledge isolation worlds already** (`cybertron2/specs/nutrition/`, [[W-69 Nutrition worlds|W-69]]).
  - Eelmouth runs on the river runs alone: no fields, no resident fish, about 8 days of larder.
  - It comes in arms low, medium and high, differing only in seeded skill and capital. The weir exists in the high arm only.
  - The README admits the isolation "is approximate". The maker's report has `checks.capacity ok: false (0.75)` and
    `dependence ok: false` (`runs_high.report.json`).
- **Null arms by switch:**
  - packs (`cybertron2/engine/packs.py`: "an experiment's null arm is the same world with the pack off");
  - the fishing probe's `water` / `dry` arms (`specs/make_fishing_probe.py`, "the water system's acceptance world");
  - on the overhaul branch, the unplug test (`tests/test_arch_unplug.py`: worlds run with a feature package removed).
- **The engine ceiling under competent play:**
  - the livelihood bots (`cybertron2/engine/bots_livelihood.py`: "so a world's live model runs can be read against what the world
    allows"; only the `runs` policy is written);
  - the capacity model (`cybertron2/capacity/`, levels bare → ceiling);
  - the fuel budget (`cybertron2/fuel_budget.py`, a year of bots and firewood).
- **Gate open versus gate binding:** `world_checks.py` and `gate_check.py` check that a gate is *open* (the craft can be done).
  Nothing checks that it *binds*: that the ceiling without the mechanic falls below what the world needs.

**Missing**
- Any link from a prediction to a measured result.
- The weir's overpowering was found by the hand audit (`bench40/food_returns.md`: 17 meals a take), not by an isolation test,
  though the high arm already held a weir.
- Capacity models food only.

**Smallest build:** `tools/isolate.py CARD`
- **Free tier:** build the card's world with the mechanic's pack or switch on and off.
  - Report the `capacity.ladder` people fed for each arm.
  - Play both arms with livelihood bots, and run the §5 audit on each.
  - Fail if the measured ceiling falls outside the card's `ceiling_without` / `ceiling_with`, or if the new source's return per
    unit of work under bots is above the best existing source's by more than a set factor. That would have flagged the weir.
- **Paid tier:** one live run of each arm (Opus heads, Haiku rest) against `predict_strong` / `predict_weak`. Needed only when the
  first new mechanic is proposed.

## 4. Integration: the full world, Haiku, 3 seeds, no breakages elsewhere

**Exists**
- **Free, on every change:** `tools/arch_checks.py behaviour` (CI job `behaviour`, `.github/workflows/ci.yml`).
  - It plays six worlds Zach named (`BEHAVIOUR`: world0b, mono m1 and m5, peoples w4, runs_models, eelmouth) with bots for 6 days,
    on this tree and on the merge base.
  - It compares the first step where the world differs, the end fields, events by kind, refused acts, deaths, prompts and reply
    schemas.
  - It flags "an outcome that happened at the base happens no more", needs `Behaviour-Change:` / `Instrument-Change:` trailers,
    and adds the act tour and the checkpoint property check.
  - It is **report-only**, about 2 minutes.
- **Repeated Haiku runs, by hand** (`bench/variation_findings.md`):
  - six Haiku 5.5 seeds each of Fallowmere ($0.94–2.42 a run, 60 days) and the Scattering ($2.25–3.05, 50 days);
  - all-Haiku Narrowdale over 45 days cost $3.75 (`bench40/findings_since_monoculture.txt`).
  - These ran on a session machine (`/home/user/mono1`, subscription backend, `39_monoculture/supervise.py`), not in CI.

**Missing**
- Any runner that launches N seeds and gathers results.
- CI cannot run live models: it has no key, and runs use the subscription backend.
- **A rule to reconcile:** CLAUDE.md and `scenario_design.md` say "never an all-Haiku society". A Haiku-only regression world is an
  instrument, not an experiment, but the exception should be written down by Zach. Haiku also ignores most uplift, so an all-Haiku
  run will miss breakage in mechanics only strong models use.

**Smallest build:** `tools/regress.py run --suite suite.yaml --seeds 3`
- It wraps `python3 -m cybertron2.engine run WORLD --seed S` (`run.py:1310`) with every seat Haiku 5.5.
- It writes `runs/regress/<ENGINE_VERSION>/<world>_s<seed>/`, then runs the §5 audit on each.
- It runs from a session machine. Integration for a card is this plus its isolation world.

## 5. Economy audit, automatic after every change

**Exists** (all on `origin/claude/fervent-carson-601q18`, all read-only, no model calls)

| Script | Reads | Gives | Distance from "any run" |
|---|---|---|---|
| `docs/review/40_bicultural/overnight_14dec/food_returns.py` (805 lines) | journal `changes` (every create, destroy and transfer of a food good, with its reason and actor), `events` (acts by technique), dawn checkpoints, `days.jsonl` (meals, hungry nights), `turns.jsonl` | food by source, acts and units of work by source, meals per act and per unit, return on seed and on capital, losses, food between households | Run list hard-coded (`runs()`, line 128, patterns under `/home/user/mono1`). **Each food source mapped by hand from the reason text** (`source_of`, line 60; `ACT_SOURCE`): a new mechanic's food is counted as "processing" without a word. Units are nominal from `TECHNIQUES`: "the engine records no units spent per act". Slow: 1 GB of change journal a long run, cached. |
| `docs/review/40_bicultural/seed_return.py` (296) | journal `changes` (crop snapshots and draws) | loss breakdown of each sowing into 12 causes; the books close per sowing (checked) | `RUNS` hard-coded; otherwise generic |
| `docs/review/40_bicultural/overnight_14dec/mechanics.py` (483) | `turns.jsonl` plans and results, state `acts`, journal events and changes, day-0 checkpoint | each verb and technique planned, done, refused or failed, by model; what each world seeds | default `/home/user/mono1`; uses a "simplified copy of shapes.normalize", which drifts from the engine |
| `docs/review/40_bicultural/food_sources.py` (175) | result text by regex | food by source per people and season | brittle: depends on wording |
| `tools/refusals.py` (main) | `turns.jsonl` | refusals by kind, one example each | **already generic** |
| `cybertron2/capacity/retro.py` (main) | journal spec and last checkpoint | each past run against its land's capacity | generic |

**Missing**
- One entry point.
- A source tag on the engine's own technique rows, so classification can't drift.
- Units actually spent per act, written to the journal.
- A stored `audit.json` per run, and an "unclassified source" failure.

**Smallest build:** `tools/audit.py RUN_DIR [...]`, writing `RUN_DIR/audit.json`.
- Move `food_returns.scan`, `seed_return`, the mechanics counts and `refusals.py` into it (about 1,200 lines moved, not
  rewritten).
- Replace `source_of` with a `source` field on technique and process rows in `engine/data.py` / `rows/`. A food create with no
  source fails the audit by name: that is the automatic catch for the next mechanic.
- Have `run` call it when a run ends.
- Run it in CI on the `behaviour` bot runs too: return per unit of work under competent play is a property of the engine's
  physics, so [[D2-298 Bot runs test interfaces and basic functioning only|D2-298]] doesn't forbid reading it.
- **Cost:** none in models; minutes of CPU on a long run (the change scan).

## 6. Admission: version-tag the engine and add the mechanic to the benchmark suite

**Exists**
- **Tags:** `engine-runs-1` (34afb75f, 25 Nov, "passed the full suite (935 passed)") exists **only locally**. `git ls-remote --tags
  origin` lists only `archive/cybertron1-inherited`: sessions get a 403 when they push a tag.
- **Provenance on main:** the journal records the git sha, a sha per module, a dirty flag with its diff sha, and `git describe
  --match engine-runs-*` (`cybertron2/engine/journal.py`, `provenance`).
- **Versioning without tags, unmerged:** on the benchmark branch, [[D5-34 The engine carries a version|D5-34]] adds `ENGINE_VERSION = "0.2.3"`
  (`cybertron2/engine/__init__.py:8`), recorded in `run.json` and in the journal provenance. Its changelog,
  `docs/cybertron2/engine_versions.md`, runs from v0.0 to v0.2.3, each change with its reason and the runs on it. **It is not on
  main** (that branch is 572 commits ahead).
- **A benchmark suite:**
  - In code, the only list of canonical worlds is `BEHAVIOUR` in `arch_checks.py`.
  - As proposals: `monoculture_five_worlds.md` (discussion, nothing built), `descendants_benchmark.md` (deferred, [[L-104 MAJOR the descendants benchmark|L-104]]),
    `peoples_benchmark.md` (partly accepted), `dependence_ladder.md` (designed, not run).
  - `bench/variation_findings.md` gives the evidence for choosing worlds: the Scattering ranks models (Haiku person-days SD 0.048),
    while Fallowmere is noisy at the bottom (SD 0.127) and saturated at the top.

**Missing:** versioning on main, a suite manifest, and an admission record.

**Smallest build**
- Merge [[D5-34 The engine carries a version|D5-34]]'s `ENGINE_VERSION` and `engine_versions.md` to main. This removes the need to push tags: a version in code travels
  with every run. Zach can still push tags, or cut a GitHub release, at admission.
- Add `cybertron2/specs/suite.yaml` listing each benchmark world, its seeds, its cast, and the cards it exercises.
- Admission becomes one `records` call: card status `admitted`, `ENGINE_VERSION` bumped with a line in the changelog, the world
  or flag added to `suite.yaml`. `records check` fails an admitted card that no suite entry names.

## 7. Regression suite on every engine change

**Exists**
- **CI, all report-only:**
  - `ci.yml` has three jobs. *checks*: the load check on four worlds held out from tuning, a guard on changes to the checks,
    hygiene and ruff against the merge base. *behaviour*: as in §4. *tests*: 92 test files over 4 shards, about 3 minutes.
  - `nightly.yml` runs the whole suite, including the slow tests, and looks for stranded records.
  - (`records.yml` checks the records.)
- **Stored references:** they were built and then withdrawn in favour of comparing with the merge base ("nothing is stored";
  board, 8 Dec; `tests/reference/` survives only on `origin/claude/phase0-prompt-snapshots`).
- **Comparing metrics between engine versions:** nothing does it. The bot comparison covers one change against its base. Live
  metrics are compared by hand in session notes (`runs_compare.py`, `w0_compare.py`).

**Missing:** stored per-version metrics, a comparison with thresholds, and a schedule.

**Smallest build:** `tools/regress.py compare VERSION_A VERSION_B`
- It reads `audit.json` for each world and seed and reports each metric's change against the between-seed spread:
  - food share by source;
  - return per unit of work by source;
  - refusals per 100 acts;
  - seed-loss shares;
  - person-days;
  - deaths by cause;
  - mechanics used (any that fell to zero).
- **Worlds:** the Scattering (low noise) and all-Haiku Narrowdale (two peoples, so cross-people exchange shows). Fallowmere is too
  noisy: a 0.1 gap needs about 34 runs a model.
- **Cost:** 3 seeds of the Scattering at about $2.25–3.05, plus 3 of Narrowdale at about $3.75: **about $16–20 a version at full
  length**, or about $8–10 cut to 25–30 days.
- **Power:** with Haiku's SD of 0.048, three seeds a side detect a shift in person-days of about 0.1 (standard error of the
  difference about 0.04). That is a fifth of the Haiku–Sonnet gap (0.19).
- Add one Opus-heads seed now and then (Opus heads with Haiku rest on Fallowmere cost $34) so regressions in mechanics only
  strong models use still show.
- Trigger it on each `ENGINE_VERSION` bump, from a session machine. CI's free bot tier with the audit (§5) runs on every change.

## 8. Tests owned by Zach, written from the cards, not by the agents

**Exists**
- **The guard on changes to checks** (`arch_checks.py`):
  - `PROTECTED` covers `landgen/gates.py`, `gate_check.py`, `arch_checks.py`, `hygiene.py`, `.github/workflows/`,
    `tests/slow_tests.txt`, and the fixtures `mono_*` and `world0b_*`.
  - `ADDED` flags `warn_only` / `waive` / `allow_weak` added to specs, and `skip` / `xfail` added to tests.
  - A change to a check must go alone, in a commit typed `check` with a `Cause:` trailer (`builder_review.md` §2 item 3; [[DV-4 A failed check is evidence|DV-4]]: a
    failed check is evidence).
  - **It is report-only, and main is unprotected** ("until main is protected (default 1)").
- **Ownership:** there is no `CODEOWNERS`. Ownership exists only in the records ("the area's owner is named on the merge",
  [[D2-237 Code changes live under a thread|D2-237]]).
- **Evidence the risk is real:** [[WV-5 An audit for over-fitting|WV-5]]'s over-fitting audit (board, 8 Dec): "the fill-and-repair prototype's sweep graded itself",
  checks hard-coded `ok: True` (G7), refusals matched by wording (E3). `design.md` §4's fresh-context verifier is not built.

**Missing**
- Any line between tests Zach owns and agents' tests. Today an agent may rewrite any test's assertions: the guard sees only
  skip/xfail.
- Any enforcement at all. Report-only CI and direct pushes mean nothing can be refused.

**Smallest build**
- `tests/owned/`: tests generated from each card's `measure`, `predict_*` and `kill` fields, plus the suite's audit thresholds
  (`cybertron2/specs/suite_thresholds.yaml`). Agents may propose them. They land only with Zach's approval.
- Add `tests/owned/`, `suite.yaml`, `suite_thresholds.yaml` and the locked card fields to `PROTECTED`.
- `.github/CODEOWNERS` with these paths assigned to Zach's GitHub account.
- Branch protection on main requiring a code owner's review and the `checks` job. **Only Zach can do this** (GitHub settings;
  sessions get a 403 on pushing a tag, and will on these settings too).
- Without protection, CODEOWNERS is advice: the honest floor is the guard flagging any commit that touches an owned path, in the
  run summary.

## Proposed order of building

1. **Merge engine versioning ([[D5-34 The engine carries a version|D5-34]]) to main.** No model cost. Everything that compares versions needs it.
2. **`tools/audit.py`**, generalised from the benchmark scripts, with a `source` field on the engine's rows and the failure on an
   unclassified source. Run it on the 36 existing runs to fix a baseline. No model cost.
3. **The audit on CI's bot runs:** return per unit of work under competent play, by source, against the merge base. No model cost.
   It would have caught the weir.
4. **The card kind in the records**, backfilled from [[W4-2 Every engine mechanic and every proposed extension audited against…|W4-2]]'s audit, one per existing mechanic.
5. **`tools/probe.py`: the three rungs** (knows / told / unprompted) on the unused existing mechanics (drives, nets, hunting, the
   mill, the pack ox). About $2.50 a mechanic. It tests the interface-hiding suspicion before anything new is built.
6. **The regression suite:** `suite.yaml` plus `regress.py run` / `compare`, with the baseline on the current version. About
   $16–20.
7. **Owned tests, CODEOWNERS, branch protection.** Needs Zach for the GitHub settings, and for writing down the all-Haiku
   exception.
8. **`tools/isolate.py`**, once saturation justifies the first new mechanic.

*Read-only audit, 21 Dec 2026. Costs are from the run records cited; the per-mechanic probe cost is an estimate from Opus's
per-person-day cost.*
