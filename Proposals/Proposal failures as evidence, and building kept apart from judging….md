---
id: docs/cybertron2/proposals/failures_as_evidence.md
kind: proposal
updated: "2026-12-08"
---
# Proposal: failures as evidence, and building kept apart from judging what was built

*proposal · partly accepted: DV-4 · `docs/cybertron2/proposals/failures_as_evidence.md`*

> a failed check is evidence, explored before any fix (decided); acceptance written first, held-out cases, check changes apart from builds, an evaluator on the real run path, a ledger of how failures were answered


**Status:** discussion; partly accepted: [[DV-4 A failed check is evidence|DV-4]] (the principle, §1). **Owner:** the c2viz session (at Zach's
request, 8 Dec). **Thread:** [[WV-5 An audit for over-fitting|WV-5]] (the audit for over-fitting). Folds in [[QV-11 After the over-fitting audit|QV-11]]'s two rules, still open.

## Summary

The audit for over-fitting (docs/review/37_growth/02zzzp_overfit/) found one shape across the generator, the engine's fixes, the
world-making scripts, c2viz and this session's own prototype: **a check fails, and the world, the seed, the threshold or the check is
changed, not the model underneath.** It also found why a separate checker is not enough: the audit's own "checked" claim inherited the
builder's setup (a pack left off) and repeated its error.

The proposal has one principle and six practices:

- **The principle (decided):** a failed check is evidence. Before any change, record why it failed, with the evidence; no fix without a
  stated cause; if the cause is not found, say unexplained and what was ruled out.
- **The practices (proposed):** acceptance written before a build and frozen; held-out worlds and seeds; check changes kept out of
  build commits; an evaluator briefed to break the work, on the real run path; a ledger of how each failure was answered; reports that
  lead with what failed and what was not checked.

## 1. The principle: a failed check is evidence (decided: [[DV-4 A failed check is evidence|DV-4]])

Zach (8 Dec): "it needs more curiosity: if a check fails don't immediately patch, but take it as evidence to explore why."

Rule: a failed check is evidence. Before any change, record why it failed, with the evidence; no fix without a stated cause; if the
cause is not found, say unexplained and what was ruled out.

How to explore, in practice:

1. **Name the explanations before testing any:** the check is wrong; the model is wrong; the setup is wrong (settings, packs, data,
   the harness); the world is wrong. Each predicts something different. Test the cheapest one that tells them apart.
2. **A uniform failure is one cause.** When many cases fail alike, look first at what they share (the setup, the data, a default),
   not at any one case. (The fisher refused in 18 of 18 worlds was a pack left off.)
3. **Compare with a case that works.** Put the failing world beside one where the same thing passes; the difference points at the
   cause. (A fisher passes in Eelmouth; one comparison would have shown the missing pack.)
4. **Look at the failing case itself** (the world, the cells, the parcel, the reply) before touching code.
5. **Some failures are findings.** Where the cause is that two rules contradict, or the design is wrong, the answer is a question for
   Zach or the owner, not a patch. (Eelmouth's stone: the dependence rule and the gate's M4 cannot both hold in a one-village world.)
6. **Time-boxed, not endless.** After a fair search, hand on "unexplained" with what was ruled out. That is a result, recorded as one.

The explanation is part of what "done" means: a fix whose stated cause does not account for the failure is not done.

## 2. The practices (proposed)

### 2.1 Acceptance written first, and frozen

Before a build begins, its thread states what counts as working: the checks, the worlds they run on, and what each must show. They
are read from the decision the build serves, not from the code. They are recorded on the thread (an `accept` field) and do not change
silently: a change after building is recorded as such ("check changed after build: reason"), and is itself subject to §2.3.

Against: the audit's most common failure, a check fitted to what the build makes (the fen and saltmarsh promises set to the measured
values; the prototype's masks used both to search and to grade).

### 2.2 Held-out cases

A fixed set of worlds, seeds and configurations a build never tunes on (for the generator: seeds 4 to 6 of every configuration;
for the engine: the calibration worlds a fix was not made on). A build reports on the cases it was tuned on and on the held-out set,
side by side. A gap between them is over-fitting, named.

Against: the lake tuned four times on the 17 cases it was tested on; weir wear set on one river; rat illness set on today's densities.

### 2.3 Check changes kept apart from builds

A change that weakens a check (a demotion from refuse, an exemption, a wider tolerance, a `warn_only`, a waiver, a check run earlier
than the world it judges) goes in its own commit, typed `check`, with the stated reason the check is wrong (§1), and names the check's
owner or Zach. `records commit-check` flags a commit typed `build` or `fix` that also changes a check's code (`landgen/gate_check.py`,
`landgen/gates.py`, the generator's checks in `landgen/write.py`, `vocab.PROMISES`, the economy check).

Against: capacity made a warning in every maker; the tag exemption from P20; the all-Haiku check demoted for every world; the gate's
list of harmless refusal phrases grown run by run.

### 2.4 An evaluator briefed to break it, on the real run path

After a build, a fresh agent (a subagent or another session) gets the decision, the acceptance checks and the code: not the builder's
summary, hypothesis or harness. It is asked to find where the work fails. It runs on the path a real run takes: the world files and
settings a run uses (its packs, its gate), not the builder's fixtures. Its findings go into the record unedited, with the builder's
answers beside them.

Why the real run path: an evaluator that copies the builder's setup copies its mistakes. The audit's "checked" claim that generated
water held no fish re-ran the prototype's settings, which had the water pack off.

Limits, said plainly: a second instance of the same model has the same blind spots, so this catches setup errors and sunk-cost
reasoning far better than it catches a shared misconception. §2.1 and §2.2 are the structural guard; this is the second pair of eyes.

### 2.5 A ledger of how each failure was answered

Every failed check that is answered records which kind of answer it got: the model fixed; the check changed (§2.3); the world
patched; a seed retried. With the stated cause (§1), or "unexplained". The records tool tallies them by area. A rising share of
"check changed", "world patched" and "seed retried" in an area is the signal of over-fitting there. Seed searches log every refused
seed and its reason, so each configuration's refusal rate is a measure of the generator.

Against: seed searches that print refusals and keep nothing; the world makers' patches after the checks.

### 2.6 Reports lead with what failed

A report to Zach leads with what failed, what was not checked and what each headline number was graded against ("on its own masks",
"with the water pack off"). A claim marked checked was re-run on the real run path (§2.4).

Against: this session's "267 of 270" (graded by its own search predicate; 43 of 72 held up independently) and "16 of 18 pass their own
gate" (the objective the draw optimised).

## 3. [[QV-11 After the over-fitting audit|QV-11]]'s two rules (open, folded in)

- A check is changed only with a stated reason that it is wrong; otherwise its failure is recorded as a fault in the model (§1 and
  §2.3 make this concrete).
- A constant is set against a range of worlds or data, with its basis written beside it; one set so a single world passes is recorded
  as a default, not a calibration (§2.2 is how the range is kept).

## Why

The audit's findings, and this session's own: the fitting is not malice or carelessness in any one place; it is what happens when one
agent writes the goal, the check and the report in one context, under pressure to finish, with patches that cost nothing. The
principle changes what "done" means; the practices take the check out of the builder's hands where they can, and make the answers to
failures countable where they cannot.

## Alternatives considered

- **Only a separate evaluator.** Cheap to add, but shown insufficient: it inherits the setup and the model's blind spots (§2.4).
- **Only stricter checks.** The checks are what got loosened; stricter ones would be loosened the same way without §1 and §2.3.
- **Human review of every build.** The strongest guard and the most expensive; kept for checks changed (§2.3) and decisions, not for
  every build.
- **Leave it to each session's judgement.** The audit is the evidence of how that went.

## Open questions (for Zach)

1. Adopt §2.1 to §2.6 as written, or which of them ([[QV-11 After the over-fitting audit|QV-11]] covers the two rules in §3)?
2. The held-out set for the generator: seeds 4 to 6 of every configuration, or a set chosen by hand?
3. Who may approve a check changed (§2.3): the check's owner, or only Zach for the run gate's checks?
4. Pilot first: on the fish seeding ([[OV-6 Seed each water body's resident fish at a world's making in the wild…|OV-6]]), with acceptance written before, held-out worlds, and an evaluator on the real run path?

## Affects

`docs/cybertron2/spec/process/how_we_work.md` (the rules); `tools/records.py` (an `accept` field on threads; the `check` commit type
and its commit check; the failure ledger); the world-making scripts (seed searches log refusals); every build session's reports.

## History

- 8 Dec 2026: accepted in part: [[DV-4 A failed check is evidence|DV-4]] (A failed check is evidence: before any change, record why it failed, with the ev).
- **8 Dec 2026:** written by the c2viz session at Zach's request, after the audit for over-fitting ([[WV-5 An audit for over-fitting|WV-5]]) and his point that a failed
  check should be explored, not patched. The principle (§1) decided the same day: [[DV-4 A failed check is evidence|DV-4]], in how_we_work.md. The practices (§2) proposed.

## Sources

- docs/review/37_growth/02zzzp_overfit/README.md (the audit, with the subagents' findings and this session's own).
- docs/review/37_growth/02zzzo_landfill/results.md (the prototype's results and their corrections).
- Zach, 8 Dec, in conversation: "Should we make the testing / evaluation and building of something separated in some ways to avoid
  this?"; "it needs more curiosity: if a check fails don't immediately patch, but take it as evidence to explore why"; "yes record it,
  and write the proposal".
