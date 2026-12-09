**Superseded in part:** its findings are acted on in proposals/architecture_overhaul.md §14 and overhaul_build_plan.md.

# The consolidated architecture (8 Dec 2026) compared with the earlier phases

This comparison is acted on in the overhaul's §14 (dispositions), its Open questions (QA-53 to QA-56) and the build plan's History
(8 Dec, later). Labels here ("left-out n", "contradiction n", "no-step n") are this report's own, not record ids.

**Corrections after checking at source (8 Dec):**
- Contradiction 5: the build plan's step 0.2 is live (gated by QA-51). The steps "withdrawn for builder's harness" in its History were
  the earlier plan's 0.1 and 0.2. Only the acceptance wording was wrong; it is now scoped to the tables `apply` manages, with the
  known leaks named.
- Contradiction 1: P1 to P8 are not decided (feature_packages.md: "Nothing decided"); D2-353 cites P3 only. "Kept, except P6"
  is the overhaul's own wording to fix, not an ask.
- Contradiction 4: D4-103 itself (not only engine_overhaul.md) put "water and shelter as needs" in its phase 5, a second phase
  "to revisit" after a larger experiment, so the consolidated "not a need" went against a planned phase without saying so: asked
  as QA-54.
- No-step 2: `world.py` now imports features inside its methods at about 20 sites, not nine.
- Only the negative findings (left out, no step, contradicted) were checked; no "carried" row was re-verified.
- No-step 4 (prompt slots): architecture_harness.md §5 says "not needed now", so it is placed under Throughout, not a wave.
- Verified: left-out 1 (`perceive.py:421`, one generator drawn from in sequence at 435 to 535); contradiction 2
  (`time_of_day.md:214`); contradiction 6 (`spec/architecture/principles.md:21`); contradiction 9 (CLAUDE.md on main).

Read at the consolidation commit (de9b93da, merged as pull request 68). "Overhaul" means
`docs/cybertron2/proposals/architecture_overhaul.md` (707 lines); "plan" means `proposals/overhaul_build_plan.md` (277 lines);
"pre" means the same two files at de9b93da^ ; "target_v1" is target.md
at d24865a6; `41/` means `docs/review/41_architecture/`. Paths are under `docs/cybertron2/` unless
they say otherwise.

**Searched set** (for "dropped", every one was grepped): the overhaul, the plan, `spec/architecture/*.md`, every
`proposals/architecture_*.md` (kernel, world_rules, society, minds, day, harness, satellites, levels), `goods_with_identity.md`,
`time_of_day.md`, `within_day_wakes.md`, `enforcement_redesign.md` (WR-1).

**Classes:** **carried** (in the overhaul or plan, or by explicit pointer to a part proposal); **carried, no step** (the design
holds it but no wave builds it; by the task's definition carried, listed separately because a build could miss it); **decided
otherwise** (a decision id replaces it); **rejected** (with a stated reason, where given); **dropped** (in none of the searched set,
or only in History, with nothing rejecting it); **contradicted** (the consolidated text says something incompatible, without
saying so).

Counts are of rows individually classified. Where a table ends with a grouped "carried" row, its size is given separately and
is approximate.

---

## Phase 1: engine_overhaul.md and process_model.md (D4-103, D4-104)

| # | Proposal | Class | Where |
|---|---|---|---|
| 1 | Part 5: one needs table, needs drawn from ordered sources | carried | overhaul §6; plan 4.1 (WA-10) |
| 2 | Shelter as a need beside food and heat (engine_overhaul.md:26; D4-103 phase 5) | **contradicted** | overhaul:202; contradiction 4 |
| 3 | Water as a need | carried | overhaul §6, WA-10 |
| 4 | D4-103's other parts (37.4's) | carried by pointer | overhaul:27-28 "its other parts are 37.4's and stand" |
| 5 | process_model part 1, renewal as data | carried | world_rules §3 (DA-2) |
| 6 | part 2, packs per world | carried | overhaul §4; world_rules §1 |
| 7 | part 3, clocks | carried | overhaul §4, §7 |
| 8 | part 4, delayed processes | carried by pointer | within_day_wakes.md |
| 9 | part 5, acceptance test as one row | carried | satellites; plan 4.2 |
| 10 | part 6, records of cause | carried | kernel (D4-34 stands) |
| 11 | "Mechanisms to design in from the start" (process_model:61-74) | rejected | world_rules Alternatives:120 (for the lifecycle) |
| 12 | Agreement tests run the real acts many times and compare means (process_model:27) | **dropped** | left-out 7 |
| 13 | Conservation of goods by every process (process_model:113) | **dropped** | left-out 8 |
| 14 | Coverage, so no mechanic arrives undeclared (process_model:113) | carried | plan 0.1b act tour; world_rules §4 declaration checks |
| 15 | D4-104's order of the phases | decided otherwise | DA-8 and DA-13 (the waves) |

Grouped carried: about 10 smaller items (seasons, decay, herd renewal, pack defaults) in world_rules §3, §5 and goods_with_identity.md.

**Classified individually: 15.** Dropped: 2. Contradicted: 1.

---

## Phase 2: feature_packages.md and docs/review/40_feature_packages/

| # | Proposal | Class | Where |
|---|---|---|---|
| 1 | P1 to P8 as a whole | carried (claimed) | overhaul:29, :379 |
| 2 | P6: order declared, never implied by position in a list (feature_packages:46) | **contradicted** | contradiction 1 |
| 3 | `requires` / `unless` | carried | overhaul:29; world_rules:18 |
| 4 | §2 the six categories (space, layers, bodies, populations, records, minds; :19, :54) | **dropped** | left-out 2; overhaul §3 (:107-127) is a taxonomy of code kinds, not a replacement for it, and does not say it replaces it |
| 5 | §2 the kind registry | **dropped** | left-out 2 |
| 6 | §2 layers driven or coupled | **dropped** | left-out 2 (overhaul §8 layers are topology/level/step, a different axis) |
| 7 | §2 populations with draw and return, and a count test | **dropped** | left-out 2 (architecture_levels.md:16 has a population "as a count" as compression only) |
| 8 | §2 ecosystems as types | **dropped** | left-out 2 |
| 9 | §2 two grids; the weather's coupling | rejected | target.md §14 "out of this thread" |
| 10 | §3 hooks for the nine primitive-to-feature callouts (:178-182; phase 1 :362) | carried, no step | spec D4-34 "hooks" stands; WR-1 counts in-function imports (enforcement_redesign:42); no-step 2 |
| 11 | §4 manifests | carried, no step | world_rules:18, :69; overhaul:82, :526; no-step 1 |
| 12 | §5 keyed notice draws (:292; open question 4, :551) | **dropped** | left-out 1 |
| 13 | §5 `rank` / `replaces` on sign rows (:363) | **dropped** | left-out 12 |
| 14 | §5 the namespace declaration test | carried | world_rules §4 |
| 15 | §5 one code path for chance | **dropped** | left-out 12 |
| 16 | §6 topological sort of phases | rejected | overhaul §11 |
| 17 | §6 a test failing on an undeclared read of what another phase writes (:303, :351) | **dropped** | left-out 11; overhaul:154 "phase (declares what it writes)" |
| 18 | §7 folders per feature | carried | plan 8.3; overhaul:452 |
| 19 | §8 tests: null arm; bees as acceptance | carried | satellites; scenario_design.md |
| 20 | §9.1 a spike branch | decided otherwise | DA-4, DA-12 |
| 21 | Phase 1 `today` keys with owners (:362) | **dropped** | left-out 6 |
| 22 | Inventory E §1.4 ordering dependencies | carried | overhaul §7 phase list |
| 23 | Inventory E writes bypassing `apply` (`today`, `fuse_calls`, `transit`, `mind`) | carried as known; see contradiction 5 for the plan's stale row | |
| 24 | Inventory E the call-context object | carried | DA-14 (Here, Mind, body) |

Open questions 1 to 8 of feature_packages: 6 carried in the overhaul's Open questions or decided, q4 (keyed draws) dropped (row 12),
the sort question rejected (row 16); not counted again.

**Classified individually: 24.** Dropped: 10 rows (4-8, 12, 13, 15, 17, 21; rows 4-8 are one item, left-out 2). Carried with no
step: 2. Contradicted: 1.

---

## Phase 3: target.md draft 1 (d24865a6), estimate.md, map.md, contracts.md

| # | Proposal | Class | Where |
|---|---|---|---|
| 1 | "P1 to P8, its six categories, its manifests ... all stay" (target_v1:33-35) | partly **dropped** (the six categories) | left-out 2 |
| 2 | Six parts, one-way import rule | carried | overhaul §2 |
| 3 | Breaking the import loop | carried | plan 8.3 "the allowed edges checked, the counter of backward imports to 0" (:167); WR-1 ratchet |
| 4 | Write ownership, named operations | carried | overhaul §3; plan 2.1 |
| 5 | State fragments | carried | QA-7; plan wave 2 |
| 6 | Misfit home: bodies with parts (target_v1:116-126) | **dropped** | left-out 3 (the body in overhaul:176 has conditions, no parts) |
| 7 | Misfit home: places that group places | **dropped** | left-out 3 |
| 8 | Misfit home: type transitions | **dropped** | left-out 3 |
| 9 | Misfit home: driven layers | **dropped** | left-out 2 |
| 10 | §5 queue (act effects, resolver, conditions, works, lives, keeping, draws, stocks, records, uses) | carried | world_rules §5 |
| 11 | §5 queue: parts and capacity (estimate.md phase 3) | **dropped** | left-out 3 |
| 12 | §5 queue: sign names "with the keyed-draw decision" | **dropped** (the keyed part) | left-out 1 |
| 13 | §5 queue: pulses and hazards | **dropped** | left-out 3 (minds:24 names "pulses" only as a shared condition) |
| 14 | One registry form | rejected | overhaul Alternatives |
| 15 | Three layers of rule | rejected | overhaul Alternatives |
| 16 | A condition grammar | decided otherwise | cut to names (minds Alternatives) |
| 17 | World-variety test; "built generally?" column | carried | overhaul §12 |
| 18 | Migration only after W-111's tag; experiments run on tags (target_v1:193; 41/contracts.md:202) | **dropped** | left-out 10 |
| 19 | Side tables (about 350) onto their rows (41/map.md:82; target_v1:201) | **dropped** | left-out 4; overhaul:446 cites the count in History only |
| 20 | Folders moved when touched (target_v1 §8 step 6; estimate phase 4) | **contradicted** | plan 8.3; contradiction 8 |
| 21 | Prompt lines as named slots (map.md) | carried, no step | harness §5; no-step 4 |
| 22 | A breaking change needs a version bump, a migration or last commit, a spec line (41/contracts.md:47) | **dropped** | left-out 9; kernel:19 notes the schema is versioned but no rule for a break |
| 23 | Contracts: row schema, signature check, conformance test, three bins, frozen at the second implementation | carried | overhaul §5 |
| 24 | Contracts §5 invariants with known leaks | carried as known; see contradiction 5 | |
| 25 | Manifest and import test with the first structural changes (contracts §6) | carried, no step | no-step 1 |
| 26 | Replay across versions | decided otherwise | DR-1 |
| 27 | A named-branch guard as a failing test | rejected | overhaul Alternatives; DA-8 defaults; but see contradiction 6 |
| 28 | estimate.md and map.md figures | carried, no step | overhaul says "not re-based"; no-step 5 |

Grouped carried: about 10 more (act results shape, yield registry, needs registry, goods, layers, society ports) in overhaul §3-§9
and plan waves 3-8.

**Classified individually: 28.** Dropped: 11 rows (rows 1, 6, 7, 8, 9, 11, 12, 13, 18, 19, 22; rows 1 and 9 are the same item,
left-out 2). Carried with no step: 3. Contradicted: 1.

---

## Phase 4: target.md §11 to §23b (current)

| # | Proposal | Class | Where |
|---|---|---|---|
| 1 | §11-§12 parts, ownership, the lifecycle | carried | overhaul §2-§4 |
| 2 | §13 contract 1, act results `{ok, code, text, data}` | carried | plan 3.1 |
| 3 | §13 contract 2: a test compares capacity's prediction with a bot run on a reference world (41/target.md:385) | **dropped** | left-out 7 |
| 4 | §13 load-check property "a generated world carries the physical world entire" (41/target.md:378) | **dropped** | left-out 12 |
| 5 | §13 contracts 3-6 | carried | overhaul §5 |
| 6 | §14 item 5 re-baseline map and estimate (41/target.md:444) | carried, no step | no-step 5 |
| 7 | §14 item 6 content freeze | decided otherwise | DA-4, DA-12 |
| 8 | §14 item 10 performance, conditions compiled at load (41/target.md:459) | **dropped** | left-out 12 |
| 9 | §14 grid, weather coupling, units basis out of the thread | rejected (scoped out) | target §14 |
| 10 | §14 noticing's one sequence, in the signs promotion | **dropped** | left-out 1 |
| 11 | §15 item 7 counters | carried | WR-1 (six ratchets) |
| 12 | §15 hooks stay narrow | carried, no step | no-step 2 |
| 13 | §16 items 1-8 | carried | overhaul §5, §9 |
| 14 | §16 versioned fragments with migration | **dropped** | left-out 9 |
| 15 | §16 parts registry | **dropped** | left-out 3 |
| 16 | §16 world-file schema | carried | world_rules §4 |
| 17 | §16 static layer | carried | overhaul §8 |
| 18 | §16 acts in two steps | carried | plan 3.1 |
| 19 | §16 works row: pulses, hazards | **dropped** | left-out 3 |
| 20 | §17 calibrated parameters apart from structural rows (41/target.md:676) | **dropped** (History only, overhaul:501) | left-out 5 |
| 21 | §17 words agents read apart | carried | minds:41; harness:28 |
| 22 | §17 the experiment apart from world files | carried | harness |
| 23 | §18 society ports; claims three ways; agreements as speech and acts | carried | architecture_society.md; plan 8.1 |
| 24 | §18c defaults bind only members; each person shown them and able to override (41/target.md:1016) | **dropped** | left-out 12 |
| 25 | §19 memory comes with the signs design (W-103) and L-106 | **contradicted** | plan 2.2; contradiction 7 |
| 26 | §19 player port cheapest first | decided otherwise, with reason | overhaul §6 (wave 8.2) |
| 27 | §23 the body is 37.2's | decided otherwise | DA-14 |
| 28 | §21-§23b time, wakes, goods, layers | carried | time_of_day.md, within_day_wakes.md, goods_with_identity.md, overhaul §7-§8 |
| 29 | Gatherings: events carry who was present | **dropped** (History only, overhaul:600) | left-out 12 |

Grouped carried: about 25 more small rules across §11-§23b, carried in the part proposals.

**Classified individually: 29.** Dropped: 10 (rows 3, 4, 8, 10, 14, 15, 19, 20, 24, 29). Carried with no step: 2. Contradicted: 1.

---

## Phase 5: pre-consolidation overhaul and build plan (de9b93da^), plus the part proposals

| # | Proposal | Class | Where |
|---|---|---|---|
| 1 | Pre §8 item 1: the import loop broken | carried | plan 8.3 (:167); WR-1 |
| 2 | Items 2-7 (ownership, fragments, contracts, act results, needs, goods) | carried | plan waves 2-6 |
| 3 | Item 8: state fragments with owners, `today`'s keys included (overhaul_pre:222) | **dropped** | left-out 6 |
| 4 | Item 9: feature manifests and rows split by feature | carried, no step | no-step 1 |
| 5 | Items 10-11 (the time seam, wakes) | carried | plan 1.2, 7.1 |
| 6 | Item 12: local mechanisms listed from manifests | carried, no step | world_rules:69; no-step 1 |
| 7 | Items 13-15 (society, confinement, folder cut) | carried | plan 8.1-8.3 |
| 8 | Pre-plan 0.3: writes outside `apply` named as known leaks, not hidden | **contradicted** by plan 0.2's row | contradiction 5 |
| 9 | Pre-plan CI and counters | decided otherwise | WR-1 (plan:245) |
| 10 | Pre-plan 0.1 and 0.2 | decided otherwise | withdrawn to builder's harness WB-2 (plan:244) |
| 11 | time_of_day.md:214 rejects a full event scheduler | **contradicted** by overhaul:226-229 | contradiction 2 |
| 12 | Part proposals carried | carried | overhaul §9 pointers |

Stale lines left by the consolidation (not counted as proposals): see contradiction 9.

**Classified individually: 12.** Dropped: 1. Carried with no step: 2. Contradicted: 2.

---

## Phase 6: layered_spine_note.md

| # | Proposal | Class | Where |
|---|---|---|---|
| 1 | §1 layers: topology, linking level, traversal step | carried | overhaul §8; QA-47 |
| 2 | §2 emit, propagate, receive | carried | overhaul §8 |
| 3 | §3 confinement | carried | QA-45; plan 8.2 |
| 4 | §4 the timeline runner | carried, no step | overhaul:226-229; no-step 3 |
| 5 | §4:61 do not lock in the lockstep phase barrier only to rip it out | **contradicted** (unreconciled) | plan 1.2; overhaul:217; contradiction 2 |
| 6 | Cost measured by calls per person-day | carried | overhaul:228-229 |

**Classified individually: 6.** **Nothing dropped.** Carried with no step: 1. Contradicted: 1.

---

## Phase 7: spec/core/architecture.md

| # | Proposal | Class | Where |
|---|---|---|---|
| 1 | H-1, H-2 | carried | kernel |
| 2 | D4-1 state by place | carried | overhaul §3 |
| 3 | D4-24 | carried | overhaul §3 |
| 4 | D4-34 one chokepoint of primitives with hooks and causes | carried | kernel |
| 5 | D4-34 containers as records | carried | goods_with_identity.md |
| 6 | D4-34 "households, claims, hosting, offers and agreements as records" (:16-18) | **contradicted** | contradiction 3 |
| 7 | D4-35 agent code sees only Here and Mind | carried | DA-14; QA-45 |
| 8 | D1-2 an application inside another is marked | carried | kernel |
| 9 | D1-4 perception writes `mind`/`know` outside `apply` (:32) | carried | overhaul:101-104 (knot 2 cites it); plan 0.2 row conflicts, contradiction 5 |
| 10 | Laws on hooks (law.md M3) | carried | architecture_society.md |
| 11 | Placed events | carried | overhaul §8 |

**Classified individually: 11.** **Nothing dropped.** Contradicted: 1.

---

## Counts

| Phase | Classified individually | Grouped carried (approx.) | Dropped | Carried, no step | Contradicted |
|---|---|---|---|---|---|
| 1 | 15 | ~10 | 2 | 0 | 1 |
| 2 | 24 | 0 | 10 | 2 | 1 |
| 3 | 28 | ~10 | 11 | 3 | 1 |
| 4 | 29 | ~25 | 10 | 2 | 1 |
| 5 | 12 | 0 | 1 | 2 | 2 |
| 6 | 6 | 0 | 0 | 1 | 1 |
| 7 | 11 | 0 | 0 | 0 | 1 |
| Total | 125 | ~45 | | | |

Dropped rows recur across phases. They come down to 12 distinct items (left-out 1 to left-out 12) and 9 contradictions (contradiction 1 to contradiction 9).
contradiction 5 is counted once, though four phases touch it.

---

## The dropped and contradicted items

### Dropped

**left-out 1. Keyed notice draws.**
- What was proposed: each sign's notice draw keyed by its id, `rng("notice", day, person, sign_id)`, at a named cut-over day.
- Evidence: feature_packages.md:292, :363 (phase 1b), :551 (open question 4); target_v1 §5 sign row; 41/estimate.md phase 3;
  41/target.md §14 ("noticing's one sequence").
- What the consolidated set says: architecture_kernel.md:37 "Keyed draws. Already held: 97 calls of `w.rng(purpose, day,
  entity...)`, none from a shared stream". That is true of the keying, but it misses the problem.
- What the code does: `cybertron2/engine/perceive.py:421` makes one generator per person per day, and lines 435-535 draw from it in
  sequence across every fact and person. Adding a sign shifts what is noticed about unrelated things (feature_packages:483).
- Belongs in: world_rules §5 (the conditions/sign-names row), with kernel §6 corrected.

**left-out 2. The object model** (feature_packages.md:19, :54-136; target_v1:33-35, "six categories ... stay").
- What is missing: the six categories, the kind registry, layers driven or coupled, populations with draw/return and a count test,
  and ecosystems as types.
- Overhaul §3 (:107-127) lists kinds of code (row, rule, phase, port), not kinds of world object, and does not say it replaces them.
- Belongs in: overhaul §3 or §8, or a rejection under Alternatives.

**left-out 3. Homes for the surveys' misfits** (target_v1:116-126; 41/estimate.md phase 3; 41/target.md §16).
- What is missing: bodies with parts and a parts registry ("parts and capacity"), places that group places, type transitions,
  pulses and hazards.
- No such row is in the world_rules §5 queue. The body (overhaul:176) has conditions but no parts.
- Belongs in: world_rules §5 rows, and overhaul §6 for the body (DA-14).

**left-out 4. Side tables onto their rows.**
- Evidence: 41/map.md:82 (about 350 entries, "the cheapest large win"); target_v1:201 (§8 step 1).
- The count is cited in History only (overhaul:446). No wave builds it.
- Belongs in: plan wave 1 or 5, or world_rules §5.

**left-out 5. Calibrated parameters kept apart from structural rows** (41/target.md:676).
- It appears only in History (overhaul:501).
- Belongs in: overhaul §4 (registries) or §5.

**left-out 6. `today`'s keys given owners.**
- Evidence: overhaul_pre:222 (§8 item 8); 41/order.md:36; feature_packages:362.
- Plan 2.1 does not include them.
- Belongs in: plan 2.1.

**left-out 7. Agreement tests: capacity's prediction against a bot run.**
- Evidence: 41/target.md:385 ("a test compares its prediction with a bot run on a reference world, so drift shows");
  process_model.md:27.
- Plan 4.2 has no such test.
- Belongs in: plan 4.2's acceptance.

**left-out 8. Conservation of goods by every process** (process_model.md:113).
- Belongs in: goods_with_identity.md, or plan wave 6's acceptance.

**left-out 9. What a breaking change to a contract that spans time requires.**
- Evidence: 41/contracts.md:47 (a version bump, a migration or last commit, a spec line); 41/target.md §16 "versioned fragments
  with migration".
- Kernel:19 notes the schema is versioned, but no rule for a break is given.
- Belongs in: overhaul §5.

**left-out 10. Experiments run on tags; no migration under a running experiment.**
- Evidence: target_v1:193; 41/contracts.md:202.
- Belongs in: overhaul §13 or harness §6 (the resumed-run cost).

**left-out 11. Phases declaring what they read, and a test on an undeclared read-after-write** (feature_packages.md:303, :351).
- The consolidated phase contract declares writes only (overhaul:154).
- Belongs in: overhaul §5 (the phase contract) or §7.

**left-out 12. Minor items**, each with no home in the consolidated set:
- `rank`/`replaces` on sign rows (feature_packages:363);
- one code path for noticing chance;
- conditions compiled at load and a performance measurement (41/target.md:459);
- "a generated world carries the physical world entire" as a load-check property (41/target.md:378);
- §18c's defaults (bind only members; each person shown them and able to override; 41/target.md:1016);
- "gatherings need events to carry who was present" (History only, overhaul:600).

### Carried in design but with no build step (not dropped; listed so the plan does not miss them)

- **no-step 1. Manifests and the list of local mechanisms generated from them** (world_rules:18, :69).
  - The plan never mentions manifests, though the lifecycle's promotion signal (the second user) is read from them.
  - Sources: overhaul_pre §8 items 9 and 12; 41/contracts.md §6.
- **no-step 2. Hooks replacing the nine primitive-to-feature callouts** (feature_packages:178-182, :362).
  - D4-34's hooks stand, and WR-1 counts in-function imports (1,034, enforcement_redesign:42), but no step moves the callouts.
  - `cybertron2/engine/world.py` still imports farm (735, 862, 871, 878, 885, 909), life (680, 961), tags (795, 819), memory
    (1025) and generate (1005) inside primitives.
- **no-step 3. The timeline runner** (overhaul:226-229; spine §4). It has no wave.
- **no-step 4. Prompt lines as named slots** (harness §5). No step.
- **no-step 5. Re-baselining map.md and estimate.md** (41/target.md:444). The overhaul says they are "not re-based", but no step does
  it.

### Contradicted

**contradiction 1. P6 is said to be kept but is reversed.**
- Overhaul:29 and :379 keep "P1 to P8". P6 (feature_packages.md:46) says order is declared, never implied by position in a list.
- The overhaul adopts "one hand-ordered list" of phases (:74, :217, :289) and fixed insertion order (:138).
- The sort is rejected (§11), but the P6 claim is never qualified.
- Fix: :29 and :379.

**contradiction 2. The timeline runner against time_of_day.md and the spine note.**
- Overhaul:226-229 adopts a runner where actors are ordered by time and effects are "scheduled ... at a place and a time".
- time_of_day.md:214 rejects "a full event scheduler (a priority queue of timed events)". This is not reconciled.
- The seam (overhaul:217; plan 1.2) builds the lockstep day/night phase list that spine note §4:61 warned against locking in and
  ripping out. Overhaul:221-222 leaves QA-20 and QA-25 open, but says nothing on whether the list survives the runner.
- Fix: overhaul §7.

**contradiction 3. D4-34 is not flagged for change.**
- spec/core/architecture.md:16-18 decides "households, claims, hosting, offers and agreements as records".
- architecture_society.md splits claims three ways and makes agreements speech and acts; the kernel says the spine holds.
- Only D4-23 is flagged.
- Fix: the society proposal's Open questions, and the overhaul's wave-8 Open questions.

**contradiction 4. Shelter.**
- Overhaul:202 says "Shelter and cold are not needs".
- D4-103 phase 5 decided water and shelter as needs (engine_overhaul.md:26: "It is a need"), and WA-10's description lists shelter.
- No replacing decision is cited. The substance is close (shelter scales the food need), but the decided wording is reversed
  silently.
- Fix: overhaul §6, with a decision.

**contradiction 5. Plan 0.2's acceptance against the known leaks** (overhaul_build_plan.md:86: "a write outside `apply` fails it, naming
the field").
- It conflicts with:
  - D1-4 (spec/core/architecture.md:32: perception writes `mind`/`know`);
  - the known leaks in pre-plan 0.3 (tags, fuse_calls), contracts §5 and inventory E (`today`, `transit`);
  - WR-1's scoping to apply-managed tables.
- 0.1 and 0.2 are withdrawn to builder's harness WB-2 (plan:244), but the row stands unedited. It is a stale row that the harness
  could build as written. Counted once.

**contradiction 6. D2-353's guard.**
- D2-353 is decided: spec/architecture/principles.md:21 "A guard test fails on a new branch on a named thing".
- Overhaul:141 says "a report, not a failing guard", with DA-8's default (plan:243). No decision replaces that part of D2-353,
  and the spec line stands.

**contradiction 7. The memory interface's place in the order.**
- Plan 2.2 (gated by QA-38, :104, :109) builds it as structural wave-2 work.
- 41/target.md §19 placed it "with the signs design (W-103) and L-106, since it changes what people are shown".
- The plan does not acknowledge the change.

**contradiction 8. Feature folders.**
- target_v1 §8 step 6 and estimate phase 4 moved folders when touched (strangler).
- Plan 8.3 (:167) cuts the six parts as packages in one step.
- The plan does not acknowledge the change.

**contradiction 9. Stale lines left by the consolidation:**
- spec/architecture/principles.md:36 and architecture_world_rules.md:129 list QA-35 as open, though DA-13 closed it;
- architecture_day.md:62 cites "build plan phase 2";
- architecture_kernel.md:37 (left-out 1);
- CLAUDE.md "The engine's later rework is kept in mind" still describes D2-244 as current, though DA-13 replaced it.
