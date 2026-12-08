# 02zzzp: an audit for over-fitting (8 Dec 2026)

For W-115. Zach (8 Dec): "a holistic dig into the new worlds generated and mechanisms fixed to find over optimisation to fix specific
things rather than broadly improved design, with failures intended to identify them."

Scope: the land generator since 20 Oct (`cybertron2/landgen/`), the engine's fixes since 10 Nov (`engine/`, the gates, livelihoods,
capacity, wild), the world-making scripts and specs (`cybertron2/specs/`), c2viz's catch-up (W-113), and this session's
fill-and-repair prototype (W-114, `proto/landfill/`). Three areas were read by subagents (their reports are condensed here, with their
evidence); this session audited its own work and re-measured the prototype. Claims marked **(checked)** were re-run or re-read for this
report; the rest are the readers' measurements, with the commit or line they cite.

## 1. The answer

Over-fitting is common, and it has one shape: **a check fails, and the world, the seed, the threshold or the check is changed, not the
model underneath.** No engine code branches on a world's name. The fitting sits in four places instead:

1. **The checks.** Turned to warnings for every world (`warn_only: [capacity]` in 31 spec files; P17 for every world), exempted by a
   free-form flag (any tagged line skips the no-scores check, P20), matched on the wording of refusals, hard-coded `ok: True`, or set
   to what the code already makes (the fen and saltmarsh promises; a wood share that cannot fail).
2. **The order of checking.** The world-making scripts check the generated world, then patch it, so the world that runs is never
   checked. The food check refuses two nutrition worlds as written; their reports say `refused: []`.
3. **Quotas and named special cases instead of models.** Lakes are a count with a laid-lake exemption; the fen has five branches; the
   breach is capped at 6 m; pins fall back quietly to something nearer what the land has.
4. **Calibration against the world in front of the session.** Weir wear on Eelmouth's river; rat illness against today's rat
   densities; resident fish x2.2 to keep the old balance; a lake primitive tuned on the 17 cases it was tested on.

The failures that were meant to identify a design fault, and were answered around instead:

| The failure | What it was saying | How it was answered |
|---|---|---|
| capacity refused (24 of 24 calibration worlds **(checked)**, all water worlds) | the allocator sizes land with a hand copy of the capacity model, the checker with the real one (generation_redesign's two-model fault) | `warn_only` in every maker; the second check is computed after refusal is decided |
| a laid lake drained, or 0 to 37 km² | lakes are a quota, not hydrology (W-54 faults 9, 10) | the laid lake exempted from the quota; the calibration maker moves the mere and replaces seeds |
| food over the run refused, on the world as written | the economy check counts no fish or runs; the worlds live on fish | checked before the fish are added; then not checked again |
| M4 (no stone within a day) in Eelmouth | the generator's dependence rule (a village lacks stone) and the gate's M4 contradict each other in a one-village world | a rock parcel added by hand |
| firewood took half of all acts | the reply format's example steered the fallback (steering.md §1.1) | fuel stocked to 30 so the symptom stops showing |
| the fisher refused by M1 in 18 of 18 generated worlds (**withdrawn**: see §2.2) | the prototype ran without the water pack; with it the generated water has shallows and runs, and lacks only each body's resident stock | (in this session's prototype) the fisher banned and another living drawn: the gate passes |

## 2. This session's own work (W-114, W-113)

This session's prototype has the same faults, and its headline numbers are overstated. Re-measured for this report:

**2.1 The fill was graded by its own objective.** The sweep counted a fact as met by `fill.fact_mask`, the same predicate the fill
searched and repaired against, with thresholds written for it (25 fen cells within the reach, 8 saltmarsh, 60 downs, 80 forest).
Today's pins were graded by masks they never aimed at. An independent reading **(checked, `proto/landfill/written.py`)** puts each
place through the generator's own allocator at the fill's site and reads the fact from its written parcels, the ground a living works.
Seed 1, the four stated worlds, 72 cases:

| Fact | Fill: met on the cells | Fill: in the written parcels | Today: met on the cells | Today: in the written parcels |
|---|---|---|---|---|
| salt marsh | 17 | **5** | 0 | 0 |
| downs | 18 | **3** | 1 | 1 |
| fen | 18 | 17 | **0** | **16** |
| mill site | 36 | 34 | 18 | 25 |
| on big river | 35 | 35 | 8 | 12 |
| copper, woods, lake, hills, stone | met | held | | held |

Worlds with every fact met: the fill **43 of 72** in the written parcels, against 70 on its own cells; today's pins **11 of 72**,
against 7. The fill still meets far more than today's pins, but the sweep's 267 of 270 overstated it by about 40%, and it
understated today's pins on the fen (my mask demanded more fen than the allocator needs to give a village a fen parcel). A repair
that makes saltmarsh cells near the site does not make a saltmarsh parcel: the allocator's quotas decide that.

**2.2 "Fishes" and the missing fish (corrected).** **Correction, 8 Dec (later):** the fisher's refusal was this session's error, not the generator's: the prototype's worlds were made with the calibration suite's packs (`wild` only). With the `water` pack on, generated water holds the shallows (every water and fen parcel) and the wild layer's eel, salmon and lamprey runs, and M1's fish within a day passes. What a generated world lacks is each water body's resident fish stock (`waters.py`, D2-229; drawn by angling), which only the world-making scripts write (L-75). So "fishes" met by water cells is met for the shallows and the runs, not for angling. The use stage's ban of the fisher (§2.3) stands as over-fitting of its own kind: it banned a living on a refusal without asking why, and the why was a setting of the run.

**2.3 The use stage passed the gate by making the gate its objective.** The draw scored each living by how many of the gate's needs it
met, and banned a living the gate refused. "16 of 18 default worlds pass their own run gate" is therefore what was optimised, not
evidence that the worlds work: M6 (no trap maker in reach) was answered by putting a basket maker in nearly every village, and M1 (no
fish) by banning the fisher in 18 of 18 worlds. Both were reported, but the headline hides them. The farmer was exempt from the ban
(`FOOD[:1]`), and a mill site was read as "a parcel on a river", which decided 29 millers.

**2.4 The lake was tuned on its test cases.** Four versions of the tarn (the level's percentile, the standing-water rule, the
flattest centre, the depth rule) were each changed against the same 17 cases until the area check passed; the rim was measured only
after. The sweep's numbers (52 of 52 at area; rim 96% raised) came from the third version; the committed code is the fifth, and the
sweep was not re-run on it.

**2.5 One lever was written for the cases at hand.** The "places that will not stand together" lever was added after four failures in
one statement and tested on them; two of its kind still failed in the full sweep.

**2.6 c2viz (W-113).** Two fixes hide something rather than draw it. The river "claims its own ground" (O-10): pieces of a parcel the
smoothed river line cuts off are given to the wild ground, so the drawn field is smaller than the state's. This is a second patch on an
artefact of the first drawing choice (the river drawn as a smooth line through cell centres), and against "a picture may only show
what the state holds". The fix is to draw the river on its own cells. The close-up scale of 1.5 (Q-115) was chosen on two worlds
because it is where the buildings stop falling off their parcels; the cause is sprites about six times true size. That one was Zach's
choice among stated options, so it is a presentation decision, not a hidden one.

## 3. The generator (`cybertron2/landgen/`)

| # | What | Targeted | What the failure was saying | General fix | Verdict |
|---|---|---|---|---|---|
| G1 | 3a2c15b2: a laid lake kept outside the lake cap (`physical.py:295`) | the calibration lake world (w12): "ten larger upland hollows took the cap and the mere was drained on both seeds" | lakes are a quota by count, not hydrology; neither W-54 fault 9 nor 10 fixed; w12 seed 2 now holds a 37 km² "mere" | a lake primitive with a water level and rim, in the lake stage; lakes from depth, catchment and water balance | over-fit, high |
| G2 | the capacity check a required refusal that every maker turns to a warning (`write.py:456`); 67a7356f widened the tolerance | the wild region first, then every maker | the allocator and the checker use two models of capacity | allocate with `capacity.node` in a loop to the target; drop `warn_only` for it | over-fit, high |
| G3 | b92dbd76: the breach capped at 6 m, deeper hollows filled flat | the trench: "42% of a large river's cells below 1 m" | relief is uneroded noise full of pits; the same commit's cause fix (channels cut from the drained surface) removes the trench alone (0% below 1 m with the cap off, measured), while the cap leaves 5 to 13% of all cells as flat terraces at spill − 6 m | erosion or diffusion before the hydrology, or a least-cost breach | partly, medium-high |
| G4 | pins that fall back: `on: lake` to any pond (`settle.py:100`), lake water to any river (`:334`), a soil pin dropped and written over (`:187`), `fish: true` making wet ground water (`:394`) | the lake world; the peoples worlds | the land did not have what the world asked; D2-180 says refuse, never drop | refuse by name, or a stated repair that changes the land and reports it | over-fit, medium |
| G5 | the fen in five branches gated on the laid fen mask (`physical.py:64, 251, 281, 312, 347`) | flat-ground artefacts | no water table and one-way routing on flats: the fen exists only inside its disc (W-54 fault 8) | wetness from a water-table model; divergent flow on flats | partly, medium (templates were chosen on purpose) |
| G6 | promises set to what the code makes in the commit that measured them (fen 0.30 against 32 to 35%; saltmarsh 0.003 against 1%); the wood-share check compares with the target ecology clears to (cannot fail); the landscape test on one seed | the 54-world pass | checks that cannot fail detect nothing | promises from real landscapes; tests over several seeds | partly, medium |
| G7 | "every pin met" and "access gates" hard-coded `ok: True` (`write.py:618, 671`) | | pins do go unmet (G4) | compute them | misleading |

Legitimate, and cause-level: channels cut from the drained surface (b92dbd76); laid-river profiles as a running minimum and the
missing east and north seas (53d4d4aa); ties by first occurrence, not hash order (80e66b6b); a resource pin 4 km from its mine
(67a7356f); the milk yield read from data (f8e5a971); the laid-river bounds set from medians over 30 worlds (b4fb26c2).

## 4. The engine's fixes (since 10 Nov)

| # | What | Targeted | What the failure was saying | General fix | Verdict |
|---|---|---|---|---|---|
| E1 | b7d32dd6: any kept line `fixed` with a tag skips P6 and P20 (`gate_check.py:22`) | "so World 0b's goal line gates clean"; Zach's D5-3 | P20 is scenario_design §3 (no scores in prompts); in bench's Narrowdale 220 lines are tagged and only 22 needed it; D5-3 is not in this repository's DECISIONS.md **(checked)** and scenario_design.md was not amended | a world-level declaration that a run is a scored benchmark, its goal named once, reported by the gate | partly (Zach's decision, a mechanism wider than it) |
| E2 | 047ef82d: P17 (all-Haiku) a warning for every world | bench's monoculture benchmarks; Zach's D5-4 | a per-world opt-out (`cast.allow_weak`) already existed; now no world is refused, and `allow_weak` only quiets a warning **(checked)** | keep the refusal, let benchmark worlds set `allow_weak` | partly, high |
| E3 | the gate passes refusals by matching their wording (`gates.py:29-32`, M8's `("spring", "racks", "full")`); P14 checks the founders' exact phrases; M3 knows only traps | grown from runs; one phrase fixed in e69a8979 | the same false pass as the fixed "in hand" case | structured refusal reasons from the verbs, read by the gate | over-fit, high |
| E4 | weir costs (16 timber, so a mend rounds to 1), a bot setting for traps beside a weir, wear and mend halved to "the measured year's wear on the runs world's river" | one bot test; Eelmouth's river | rounding and one river's regime | fractional mend; wear across river regimes or from a stated flood hazard | over-fit (cost), partly (wear) |
| E5 | e04fc588: rat illness 120 to 1200, a test pinning `>= 1000` | Fallowmere's night-1 death in every arm | the dose was saturated (a real fault), but the rat densities themselves were taken as truth | check densities against data, then set the dose | partly, medium (Zach's D5-15) |

Legitimate: the hunting-drive chain ended in a general rule (`verbs._check_names`), the model of how to finish one of these; M7 never
fired and now reads the cost data; M3 no longer swallows errors; refusals and waivers shown at a run's start; the lamprey runs; the
traveller's filter; the arrival count; even shares with no share rule; the founders' lines following the engine. Every person setting
traps (`wild/methods.py:321` `seed_by_land`, every take method whose kinds are present) is an open design question (Q-121), not a fit;
note that `livelihoods.fill` removes "trap in water" and `seed_by_land` puts it back at build.

## 5. The world-making scripts (`cybertron2/specs/`)

No world turns a gate off directly (no `gates: {...: false}`, no `gate: waive`, no `allow_weak`, none all-Haiku). The silencing is:

| # | What | What it hides | General fix | Verdict |
|---|---|---|---|---|
| S1 | every generate-then-patch maker checks before it patches (`make_water_worlds.py:461` then `:470`; nutrition `:250` then `:254`; peoples; wild region) | the food check refuses `nutrition/eelmouth.yaml` and `runs_low.yaml` as written; their reports say `refused: []` | checks on the final world: patches as generator inputs, or a check pass after patching; designed hardship declared | over-fit by structure, high |
| S2 | `warn_only: [capacity]` with no stand-in (water worlds; the wild region's claimed stand-in never refuses) | the generator misses its pinned food share by 0.1 to 0.2 (the heat target's short year, `make_peoples.py:43`) | fix the heat target; `warn_only` to name a stand-in check that can refuse | over-fit, high (legitimate for calibration, which has no people) |
| S3 | fuel stocked (firewood 30, timber 20) "so that gathering fuel does not take the season" | the cause was the prompt's example steering the fallback | drop the top-up; fix the fallback (L-142) | partly (Zach asked for it, on a wrong cause) |
| S4 | a rock parcel and quarrying added to Eelmouth after M4 | the dependence rule and M4 contradict in a one-village world | the generator places a source the dependence is met from, or the dependence is declared designed | partly |
| S5 | `RESIDENT_FISH = 2.2` (about 1 / 0.46) | the move to real fish energy (D2-258) would starve fishing worlds; the lever restores the old balance | stock density from real standing biomass | partly |
| S6 | a goal line naming a score and "day 200" in a 100-day run (`make_runs_models.py:35`) | breaks scenario_design §3; no null arm stated | graded lines only in labelled probes with a null arm | partly |
| S7 | seed searches that keep the first seed passing, printing the refusals and recording nothing (water, nutrition, wild region; calibration keeps spares) | how often the generator refuses each configuration | log refused seeds and reasons; a refusal rate per configuration as a measure of the generator | partly |

Legitimate: the ladder's food-share search (the burden is the variable, with a null rung); the hunger probe's dilemma; physics breaks
off in two wild tests (kept as L-131); the goal probe's score arms; the calibration expectations (orderings added after results, none
loosened); the probe worlds built by hand on purpose.

## 6. The pattern, and what it says to do

Three habits produce nearly all of it:

- **A check is fixed at the check.** When a check and the world disagree, the check is widened, demoted, exempted, run earlier, or
  matched on wording. Where a fault was chased to its cause (the drive names, M7, channels from the drained surface), the fix came out
  general and tested. The rule this suggests: **a check may be changed only with a stated reason that it is wrong; a check that is
  right and failing is a fault in the model, recorded as one.**
- **One model is copied, or replaced by a quota.** The allocator copies capacity; lakes, water parcels, plots and wood share fill
  counts; the economy check has no fish. Each disagreement then gets a patch. The generator review (02zzzn) and the fill-and-repair
  proposal (§8, one model) already say this; the audit adds the evidence of what the two-model fault has cost.
- **Calibration is to the world in front of the session.** Numbers are set so the current world or test comes out right (a river's
  wear, today's rats, the old fish balance, the 17 lake cases). The rule this suggests: **a constant is set against a range of worlds or
  against data, and its basis written beside it; a number chosen so one world passes is recorded as a default, not a calibration.**

What this changes in W-114's results (corrected in `02zzzo_landfill/results.md` and the proposal): the fill meets every stated fact in
43 of 72 seed-1 worlds as written (not 267 of 270 on its own cells); "16 of 18 pass their own gate" is the objective it optimised; the
fisher's refusal came from a pack left off (§2.2); the lake's numbers are from an earlier version of the code. The design's case still stands on
the comparison with today's pins (43 against 11), but its own checks need the same rule: every fact read from the world the engine runs,
by a test the fill did not search against.

## 7. Sources

- Subagent reports (8 Dec): the generator (git log since 20 Oct, measurements in the session scratchpad: `breach.py`, `cap.py`,
  `climb.py`); the engine's fixes (about 25 of 130 commits read in full; bench's D5 decisions on `origin/claude/fervent-carson-601q18`);
  the world scripts (`EC.check` run on the world files as written).
- `proto/landfill/written.py`, `results/written.json` (the independent reading of the prototype's sites).
- `docs/review/37_growth/02zzzo_landfill/patch_scripts.md` (the scripts' inventory), `02zzzn_generator_review.md`, W-54's audit,
  `docs/scenario_design.md`, `02zzzj_steering/steering.md`.
