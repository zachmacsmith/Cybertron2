---
id: docs/review/37_growth/02zzzq_pipeline/design/09_response_to_critique.md
kind: note
updated: "2026-12-08"
---
# 09: The integrator's answer to the critique (08)

*note · `docs/review/37_growth/02zzzq_pipeline/design/09_response_to_critique.md`*


8 Dec 2026, the c2viz session ([[WV-7 The generator redesign's design package|WV-7]]). Each claim of `08_critic_review.md` checked against the code on `main`, the design documents
at `97b0f33a`, and the engine-architecture branch it cites (`origin/claude/zen-mayer-5so84r`, [[W-112 Priority thread b|W-112]]). Nothing here is decided;
§3 lists the changes to 07 this recommends, and §4 the one choice that is Zach's.

## 1. The critique's claims, checked

| # | Claim (08) | Verdict | Evidence |
|---|---|---|---|
| 1 | The package cut collides with the engine-architecture thread ([[W-112 Priority thread b|W-112]]): the run gate inside `engine/admission` against [[W-112 Priority thread b|W-112]]'s `analysis/` outside the engine; `defs/tables` split by the 16 Nov feature-package layout against [[W-112 Priority thread b|W-112]]'s plain registries; a home-made import test against import-linter | **Holds, and is larger than 08 says.** [[W-112 Priority thread b|W-112]] rests on decisions of Zach's that the package never saw, because they sit only on the unmerged branch (`DECISIONS.md` there, lines 509-512): [[DA-1 World generation is a pipeline of stages, each adding to one world…|DA-1]] (generation is a pipeline of stages, each writing only the world file), [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]] (analyses, the capacity model and the gate check, hold no physics and call the engine's own functions), [[DA-3 The architecture's checks|DA-3]] (the checks run in CI), [[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|DA-4]] (code lands through short-lived branches and pull requests merged when green). `target.md` §13 puts `capacity` and the gates in an `analysis/` satellite beside the engine and moves the start checks into a `runner/`; "the engine never imports a satellite". 03 has the engine's run start calling `engine.admission`, and `capacity` as a level the engine may import | `target.md` §13, §15 items 3 and 6; `contracts.md` §2, line 131; `DECISIONS.md` on that branch |
| 2 | M0 to M3 are about 128 working days before any new capability, much of it a byte-identity tax on a format M5 retires | **Holds on the arithmetic** (9 + 18 + 55 + 46). **Partly on the tax:** M0 and M1 deliver capabilities of their own (worlds made the same in any process, the land kept whole, a record of every attempt) and 08 itself recommends them. The tax is in M2 and M3, and is concentrated in F-4 (compile from layers back to today's bytes) and O9 (every stage wrapped) | 07 §5 |
| 3 | `settle()` keeps downstream stages' `repairs` and `seen` when an upstream stage is repaired and the plan re-runs from it | **Holds: two real bugs.** (a) `run_step` puts `st.repairs` in the cache key, but a re-run calls `make` and never re-applies those repairs, so the key claims repairs the stored layer does not contain. (b) Cycles are detected per stage (`layer.hash in owner.seen`): a stage re-made after an upstream change, then repaired to a layer it held before under different upstream layers, is refused as a cycle that is not one. The fix: clear downstream `repairs` and `seen` on an upstream repair, and detect a cycle on the tuple of all layer hashes up to the repairing stage | `03_orchestrator.md:636-698` |
| 4 | Single-request greedy repair may oscillate across distinct hashes until the budget runs out | **Plausible, not shown.** No two real stages have been run under the protocol. 08's spike (lake and siting on held-out seeds) is the right test | |
| 5 | 07's R1 (ecology before holdings) breaks 05's `holdings.stores` repair requested by `ecology`, and hides fields, herds and stores from the spin-up | **First half holds as written; it dissolves rather than breaks.** With ecology upstream, holdings reads the first run's day directly and sizes the stores to it; no request is needed, and 05's row (`05:416`) is edited. **Second half does not hold in the code.** The spin-up reads no holdings field: crops, livestock and stores are foods derived from each area's cover and its `settled` flag (`wild/ecology.py:39-66`), and people's take in the history is by presence, from the home areas' positions (`ecology.py:402-407`, `presence`). All of it comes from settlement. The sentence 08 quotes ("the households' take") is from `world_as_built.md` §4, and 06 corrected it. If the spin-up should one day see real herds and stores, 08's split (baseline stocks before holdings, spin-up after) is the remedy; it is a model change, not needed now | code read |
| 6 | The stated lake is unproven: 59 to 70% anchored, shapes never looked at, thresholds unsourced | **Holds**, and 04 says so itself (its "Not shown"). The thresholds are marked `calibrate` in 04, which is not a source | `04` §3.2 |
| 7 | The capacity models disagree (C2 0.57 to 0.65, C5 1.03 standing against 5.5 worked) and `capacity.analyse` takes 10.6 s, too slow inside siting and repair loops | **Holds.** 05 plans one call a build in `finish` and per touched village inside rounds; no per-village timing was measured | `05` §2.5, §3.5 |
| 8 | The living draw (P11) is unprototyped | **Holds**; 05's own weakest point 2 | |
| 9 | 02's grammar and selector language are over-engineered: 2 of 4 rewritten scripts already exceed the selector list | **Partly.** The overflow is real, but both cases are in the **settings** (casting "the youngest couple's household"; `not` in a cast selector), not in the world statement. The grammar's size is the larger issue: it designs words for stages not yet built. [[W-112 Priority thread b|W-112]]'s own rule (`target.md` §4: promote a mechanism when a second user needs it) applies here. **Do not take 08's remedy as stated:** "small typed Python arm helpers" is the scripts again, the thing the redesign removes. One-off probes already have a door: hand layers and `layers.legacy` (02 §3.9) | `02` §4.2 (d) |
| 10 | The definitions hash churns on any prose edit | **Holds.** 03's `Definitions.hash` is "over every table" (`03` §3.13), and the admission stamp compares it, so editing a row's `doc` would mark every built world stale. The cache already keys per slice, but the slice includes prose fields | `03_orchestrator.md:1027-1031` |
| 11 | Round the cells' floats by default in M1 (1.7 MB, robust hashes) | **Right direction; it rests on a fault 08 did not see** (§2, item 1) | |
| 12 | Recording views only in contract tests, never in production builds | **Holds for the layers.** The statement's unread-leaf check (02 §3.14) records only the statement, which is small, and should stay on every build | |

## 2. What 08 missed

1. **A cache hit and a fresh build give different inputs downstream.** 01 stores the land as `float32` while "the generator still
   computes in `float64`" (01 §4 step B). A stage after `land` reads `float64` in a fresh build and `float32` on a cache hit, so the
   same statement can give two worlds. The rule that fixes it: **every stage reads its upstream layers as stored, in a fresh build
   too** (write, then read back). With that rule, rounding to a declared precision per field is safe, and 08's item 11 can be
   taken. Neither 01, 03 nor 08 states it.
2. **The road-heading fix already exists, built another way.** [[W4-1 Node positions|W4-1]] (`origin/claude/pensive-ramanujan-jcu37a`, `7bbba7db`) puts each
   node's `xy` into state and bumps `WORLD_SCHEMA` to 16. 06's E-1 reads it from `World.land`, outside state, and 06's own schema
   steps start at 16. E-1 is to be dropped; E-11 then moves `xy` out of state in a later schema step. 08 mentions a collision on 16
   between [[W4-1 Node positions|W4-1]] and [[WA-1 Goods with identity|WA-1]]; I did not find [[WA-1 Goods with identity|WA-1]] and have not checked that.
3. **[[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|DA-4]] changes how the package is built:** each item lands through a short-lived branch and a pull request, merged on green
   with the owner named; an unfinished feature merges dark behind a pack switched off. 07 assumes commits to `main`.
4. **[[W-112 Priority thread b|W-112]]'s runner** (`target.md` §13, contract 2) is where the start checks go. That is a better home than 03's "the engine's
   run start calls admission": the engine then never imports the gate, and `gen`'s `finish` imports the analysis package, not the
   engine.

## 3. Changes to 07 this recommends

| # | Change | Replaces |
|---|---|---|
| C1 | **Before M2, one package map agreed with the architecture session ([[CR-1 Package cut and gate placement conflict between generator redesign|CR-1]]).** Proposed: `analysis/admission` and `analysis/capacity` beside the engine, called by a `runner/` at a run's start and by `gen`'s `finish`; the engine imports neither. The pure rules live where [[W-112 Priority thread b|W-112]]'s Rule kind puts them; 03's `defs/rules` is the same idea under another name. O5 keeps only the definitions' assembly and hash; O19 (the tables split by package) is dropped in favour of [[W-112 Priority thread b|W-112]]'s plan. O2 becomes import-linter contracts (`contracts.md`); 03's AST closure stays only for stage hashes | 03 §3.12 to §3.16; O2, O12, O19 |
| C2 | **M2 and M3's acceptance becomes "the engine's day-0 state equal, canonically and with ids mapped, under 16 hash seeds"**, not "the compiled `world.yaml` byte-identical". It is as strict about meaning and does not depend on dict order or float formatting. Byte-identity stays for M0 and M1, where nothing is restructured | 03 §4's "identical"; 05 §4; 07 §5 |
| C3 | **A 2 to 3 day spike before M2:** wrap `land`, `features` and `settlement` as stages under the fixed `settle()`, with one real repair (the lake's level against siting), on 20 held-out seeds, with pictures. It answers three things at once: whether wrapping is cheap, whether repair converges, whether the lakes look like lakes. If wrapping proves costly, the society stages are built new beside the old generator (old statements stay on the old path until their scripts retire) and O9 shrinks to the land stages | O9 as one L item |
| C4 | `settle()` fixed (§1 item 3) | 03 §3.9 |
| C5 | R1 kept; 05's `stores` row edited to read the first run's day upstream | 05 §3.2 |
| C6 | The definitions hash over mechanical fields only (no `doc`, `hint`, `does`), per table; the stamp compares the tables a world uses | 03 §3.13, 01 §3.3, 06 §3.8 |
| C7 | Stages read upstream layers as stored; rounding to declared precision per field from M1 | 01 open question 3, F-7 |
| C8 | 02 trimmed to what the four generated families and Eelmouth need; selectors deferred until a second user needs one; one-off probes through hand layers | 02 §3.5 word list, §3.10 selectors; S-7, S-11 |
| C9 | E-1 dropped ([[W4-1 Node positions|W4-1]] built it); 06's schema steps renumbered after 16 | 06 §3.12, §4 step 1 |
| C10 | Every item lands by pull request ([[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|DA-4]]) | 07 §9 |

With C1 to C3, M2 and M3 shrink, by an amount the spike measures. The order 08 recommends stands: M0 and M1 now, the spike and
[[CR-1 Package cut and gate placement conflict between generator redesign|CR-1]] next, M2 only after both.

## 4. For Zach

One choice is his, and C3 is how to make it on evidence: **whether the society stages are built by wrapping today's code first and
then changing it (07 as written), or built new beside the old generator** (no wrapper, old statements left on the old path until
retired). The first is safer to compare and costs the wrapper. The second gets to the new behaviour sooner and leaves two
generators side by side for some months. Recommended: decide after the spike.

## 5. A second review (pasted by Zach, 8 Dec), and where it moves this answer

An outside reviewer read the package and the engine-architecture branch. Its verdict: keep the world's data model (the statement,
the built world as a content-addressed directory, the settings apart, the creation record and attempts log, 06's engine
cleanups); cut the framework around it (the statement's selector language, the backward repair of `settle()`, the read-recording
views, the byte-identity wrappers); spike the three hard models first.

**Checked.**

- Its picture of the engine names `actions.py` and `loop.py` as god-modules; neither exists (the large files are `verbs.py`
  3,319 lines, `run.py` 1,448, `world.py` 1,180, `night.py` 838). Its grep of the design folder named two files that do not exist
  (`04_land_and_waters.md`, `05_people_and_living.md`). So its engine claims and its verdict on [[W-112 Priority thread b|W-112]] ("a clear net win") are not
  checked against the code, and I have not read `target.md` whole: no view is taken here on [[W-112 Priority thread b|W-112]] beyond [[CR-1 Package cut and gate placement conflict between generator redesign|CR-1]].
- "~90% of the benefit at 30 to 40% of the cost" is an estimate with no basis shown.
- "Reordering broke `holdings.stores` repair (R1)" is the same claim as 08's §2.4; as §1 item 5 shows, R1 turned that request into
  a forward read. That is evidence **for** its own recommendation (data flowing forward), not a breakage.

**Where it moves this answer: the backward repair should go.** Listing every cross-stage request the three stage documents
design gives eight edges, and each has a forward form:

| Request (designed) | Forward form |
|---|---|
| `features` → `land.basin` (04, [[L-8 Herds wandering onto edges|L-8]]) | the land stage plans a stated lake itself, from the statement, on the breached land (04's planner already runs there) |
| `settlement` → `land` control point (04 §3.4 step 3) | the land stage lays control points for stated places with a stated position before siting; an unpositioned place is sited where the land already holds its musts (04's own finding: the place should follow the lake) |
| `settlement` → `features` lake level | the same: plan the lake before siting |
| `holdings` → `settlement` (more built ground; a `links` must) (05 §3.2) | settlement sizes built ground from the statement's households, and checks stated links itself |
| `people` → `holdings/resize` (05, forward variant only) | none needed with the backward variant; the forward variant keeps today's second pass, recorded, until it is retired |
| `livelihoods` → `holdings/living` (maker in reach; 05 §3.4) and `finish` → `holdings/living` (P3) | holdings checks a maker in reach when it draws the living (05 already moves most gate rules to their own stage) |
| `ecology` → `settlement` (a water parcel) and → `features` (06 §3.7) | settlement's own check: a place stated on a body holds a parcel on it |

What is left of repair is **local**: a stage adjusting its own layer against its own checks, within a bound, recorded as a repair
event, else refusing by name. 03's protocol shrinks to that; the two bugs of §1 item 3 disappear with the machinery. A world the
forward pipeline refuses is refused by name and recorded in the attempts log. A seed retry is allowed only as an explicit,
counted choice whose acceptance rate the report states (03's `keep_if`, `set_aside`), never as the default. That keeps [[DV-4 A failed check is evidence|DV-4]]: each
failure is recorded with its cause.

**Typed stage inputs in place of recording views: agreed.** A stage takes the layers it reads as typed records. The cache keys by
layer, which is the grain a typed input gives. Field-level "never read" findings (orphans) become one test, not production
machinery. The statement keeps a strict schema; that catches the silent drops, which were the original fault.

**The statement language: agreed in part.** The selector language goes, and the grammar shrinks to flat parameters, the place
words in use, features as outcomes, and overrides by id. Python may **write** statements: a recipe with loops and helpers that emits
a resolved statement, stored with the recipe's hash. Python never **edits a built world**. That edit, made after the checks, is
what broke the trap worlds ([[Q-100 Old water worlds|Q-100]]), and it is the line between this and the scripts of today.

**Spike the hard models first: agreed.** The lake has had its spike (04, `proto/lake/`); capacity per village and the living
draw have not.

**What this does to 07:** M2 and M3 become much smaller. There is no general repair router; stages take typed inputs; the
selector language is gone; equality is tested on the day-0 state (C2). The spike of C3 becomes three spikes: lake with siting,
the living draw on held-out seeds, and capacity per village under a second. 07 is to be rewritten after Zach's answer, not
patched.

*Current as of 8 Dec 2026.*
