Taken into the build plan (8 Dec, OA-12): [proposals/overhaul_build_plan.md](../../cybertron2/proposals/overhaul_build_plan.md) carries these waves with steps and acceptance; this note keeps the reasoning.

# The overhaul's parts and the order to build them (arch, 8 Dec 2026)

Zach, 8 Dec: "Look at all the aspects of the restructure and outline them to me, and then decide which orders would make sense.
E.g separating body and mind could make sense as early things to pull out, as it seems like most things will build on top of them.
Generalising the time system should also be pretty early, before rebuilding all the other features etc.?"

A working note for the build plan's rewrite (OA-7, WA-7); nothing here is decided. Sources: `proposals/architecture_overhaul.md`
(§2 to §8), `proposals/overhaul_build_plan.md`, `proposals/architecture_world_rules.md`, `proposals/goods_with_identity.md` §5,
`proposals/within_day_wakes.md`, `spec/architecture/day.md`, the asks QA-1 to QA-50, DA-7, DA-13, DA-14.

## 1. Measured on main, 8 Dec

- **The body is not small.** Its fields (hunger, missed meals, wounds, frailty, pregnancy, worn, attack, defence) are read or
  written in 18 engine modules; `hunger` alone in 10. The mind's table (`s["mind"]`) is touched directly in 12.
- **The safety net has a hole for acts.** CI's behaviour check plays six worlds with bots on the change and its base. The bots reach
  about 36% of `verbs.py`. There is no act tour and no checkpoint property test on main (both in the critic's design, WR-1 layer 3,
  not built). Pull request 59 changed two acts' behaviour and the check reported every world unchanged.
- **Owners named for time are stale.** The time phase waits on "the spec from 37.4 and 37.2": 37.2's last commit is 24 Nov, 37.4's
  6 Dec.

## 2. The aspects

Kind: **S** structural (outputs byte-identical, guarded by the behaviour check), **R** redesign (behaviour changes, re-blessed,
calibrated with bots, then with models where it touches what agents face). State: decided (id), ask (open), or not proposed.

| # | Aspect | What it is | Kind | State |
|---|---|---|---|---|
| 1 | Act tour and property test | every act tried in each reference world; checkpoint plus changes gives the next checkpoint | test | proposed (WR-1), not built |
| 2 | Per-world context | `packs.CURRENT` stops being a module global | S | in the plan (2.1) |
| 3 | Day and night as phase lists | the day's steps and the night's parts as one hand-ordered list the run and branching read | S | in the plan (2.5) |
| 4 | Seed steps | `World.__init__`'s installs as named steps | S | in the plan (2.6) |
| 5 | Rows by feature | `data.py` split into row files per feature, fixed order | S | unblocked by DA-13 (plan 2.4) |
| 6 | Calendar per place | new code reads season and daylight through a per-place query | S | ask QA-21 |
| 7 | Write ownership and state fragments | each record has one owner; others use its named operations; `today`'s keys owned | S | asks QA-12, QA-7 |
| 8 | The mind | written and read only through one memory interface; physics never reads a mind | S | ask QA-38 |
| 9 | The body | conditions written only by the body's processes; read as felt lines, signs, full state | S then R | DA-14 |
| 10 | Confinement checked | nothing outside Here and the senses reads the world behind Here; bots get what players get | S, but the bots' change is R | ask QA-45 |
| 11 | Act results | `{ok, code, text, data}`, carrying units spent and intensity (DA-7), pieces moved (QA-40) | S | in the plan (2.2); the time fields wait on QA-20, QA-25 |
| 12 | Yield kinds as a registry | `_technique`'s 23 branches as registered handlers | S | in the plan (2.3) |
| 13 | Needs as a registry | draws from ordered sources (food, fodder, fuel) as rows; capacity reads them | S then R | WA-10; D4-103 part 5 |
| 14 | The timeline | plans with anchors, sleep as a quantity, chosen durations, effort by class | R | DA-7; the seam asks QA-20, QA-25 |
| 15 | Goods with identity | pieces in the kernel's goods store | S then R | asks QA-40 to QA-43; its own order (§5) |
| 16 | Reacting within the day | the fuse registry made general; wakes | R | asks QA-22, QA-23 |
| 17 | Spreading layers | weather, rivers, wildlife, fire, disease, each sense, on one shared map; signs between places | R | ask QA-47; D2-74, D2-72 decided, not built |
| 18 | The parts and the import rule | six parts, allowed edges, the folder cut | S | ask QA-1 |
| 19 | Society's part | institutions as rows, ports physics declares, claims split three ways, agreements as speech and acts | R | asks QA-10, QA-16 to QA-18 |
| 20 | Diagnostics stream | one journal table for load errors, skips, defaults, refusals | S | ask QA-37 |
| 21 | Shared-mechanism promotions | works, wear, keeping, stocks, sign names, the resolver, each with its content | S then R | ask QA-4, QA-36 |
| 22 | The experiment's layer; levels | world, packs, instrument version, arms; behaviour and recipes at levels | R | asks QA-39, QA-19, QA-24, QA-28 |

## 3. What rests on what

- Anything that moves act code (5, 7 to 13, 15) rests on **1**: without it, a structural step that changes an act is not caught.
- **9 and 8 rest on 7.** Moving the body and the mind into owned tables is write ownership applied to two records. Built before
  the ownership mechanism, they invent it twice.
- **11 rests on the decisions of 14 and 15, not on their builds.** An act result is built once in its final shape (overhaul §8
  item 11). That needs QA-20 and QA-25 (does the act carry time) and QA-40 (does it carry pieces) answered, not the timeline built.
- **14 rests on 9 and 13.** DA-7's sleep shortfall is paid as tiredness, a body condition; effort by class sets food, a need.
  Without the body and the needs table, the timeline writes tiredness and food into loose fields again.
- **16 and 17 rest on 14.** A wake happens at a time; a sign that travels takes steps in time.
- **19 rests on 7 and 10.** Ports need owners on both sides, and physics reading society is a confinement question.
- **18's folder cut rests on 7 and 5.** Cut before ownership is settled, files move twice. The import counter can run from now
  (critic's CI).
- **13's capacity tool** (Zach's reason for needs now) needs only 9's fields moved and 13 itself, not 14.

## 4. The recommended order

| Wave | What | Kind | Unblocked by |
|---|---|---|---|
| 0 | **The missing net:** the act tour and the checkpoint property test (1) | test | who builds it (critic's WR-1 is designed, not built) |
| 1 | **The joins nobody needs to decide:** per-world context (2), the day and night as phase lists (3), seed steps (4), rows by feature (5) | S | nothing; 5 by DA-13 |
| 2 | **Ownership, piloted on the person:** write ownership and state fragments (7), first applied to the mind (8) and the body (9's fields moved, nothing changed in play) | S | QA-12, QA-7, QA-38 |
| 3 | **The act contract, once:** act results in final shape (11), the yield-kind registry (12) | S | QA-20, QA-25, QA-40; the refusal codes' words |
| 4 | **Needs on the body** (13): the draw from ordered sources promoted; the capacity tool reads the table | S | wave 2 |
| 5 | **One recalibration campaign:** the timeline (14), the body's conditions as rows (9's redesign: tiredness, effort), heat (QA-48) | R | DA-7; QA-48; bots first, then one model calibration |
| 6 | **Goods with identity** (15), its own §5 order; can run beside waves 4 and 5 where the files do not collide | S then R | QA-40 to QA-43 |
| 7 | **On the timeline:** wakes (16), after a dry run counting them; spreading layers and signs between places (17) | R | QA-22, QA-23, QA-47; cost checked by the dry run |
| 8 | **Society's part** (19), confinement enforced (10), the folder cut and the import rule (18) | S and R | QA-10, QA-16 to QA-18, QA-45, QA-1 |
| 9 | **The experiment's layer and levels** (22) | R | QA-39, QA-19, QA-24, QA-28 |
| throughout | promotions (21) with the content that needs them; the diagnostics stream (20) when first needed | S then R | QA-4, QA-36, QA-37 |

**Why this order and not another:**
- **Structural first, redesigns batched.** Waves 0 to 4 cost no model calls: the behaviour check plays bots. The redesigns that
  change food and tiredness (timeline, body conditions, heat) share one calibration campaign in wave 5 rather than three. API cost
  is the constraint (Zach, 8 Dec), not waiting time.
- **The person early, as the first owner.** Zach's instinct holds: most features read the body and the mind. But what they rest
  on is ownership; the body and the mind are its first two clients, which also tests the ownership mechanism on the two records
  with the most readers.
- **Time split in two.** Zach's instinct holds for the seam: the phase lists (wave 1) and the act result carrying time (wave 3)
  come before features are rebuilt, so handlers are written once. The timeline's behaviour waits for the body and the needs,
  because DA-7 writes into both.

## 5. The one alternative that differs

**Time first:** the timeline (14) built right after wave 1, before ownership, so every later rebuild lands on it directly.
- For: features are rebuilt against the final time once.
- Against: a redesign on act code with no act tour and no owners; the calibration baseline moves before the structural steps it
  should guard; tiredness and effort have no body or needs table to write to, so they become loose fields to move again in wave 2.
  Not recommended.

## 6. What unblocks the first waves

- **Wave 0:** who builds the act tour and the property test: the critic session (WR-1's layer 3), or arch now.
- **Wave 2:** write ownership (QA-12), state fragments (QA-7), the memory interface (QA-38).
- **Wave 3:** whether acts carry time (QA-20, QA-25) and pieces (QA-40).
- **Wave 5:** the time spec's owners are stale (37.2 since 24 Nov); whether arch writes it, as DA-14 moved the body.
