# An outside review of the overhaul, checked against the code (8 Dec 2026)

Session arch, W-112. Zach passed on a review of the overhaul by another model, covering the branch `claude/zen-mayer-5so84r`:
target.md §1 to §23b, contracts.md, estimate.md, map.md, and the proposals for goods with identity, time within a day and
reacting within the day. Each claim was checked here against the code on this branch, main, and the run journal of
water_runs_models_r1. "Holds" means checked and true. "Partly" means true with a correction. "False" means checked and wrong.

## The code

| Claim | How checked | Verdict | Action |
|---|---|---|---|
| `waters.link` aliases one dict into `s["waters"]` and every parcel on the body | waters.py:52-59; run.py:920 | **partly**: the aliasing is deliberate (a body's stock is one record, D2-229), and `link` runs again when a world is restored. It is not a leak, but a property test that loads a checkpoint from JSON without re-linking will report false mismatches | OA-1: the test re-links after loading |
| Writes outside `apply`: `fuse_calls`, container tags, `salt`, `wild`, run state | fuse.py:63, tags.py:46-69, branch.py:144, wild.py:89 | **partly**: tags and `fuse_calls` are world writes outside `apply`; `salt` is the harness's; `wild.py:89` is seed time, and the rest of wild goes through `set_wild` | OA-1: the property test covers the tables that go through `apply`, and lists the rest as known leaks |
| `p_wear` calls `p_destroy` directly, bypassing `apply` | world.py:746; `PRIMITIVES` | **false**: `wear` is itself a registered primitive, so the destroy inside it is part of one logged change | none |
| Byte-identical replay depends on dict insertion order; moving rows or registrations changes it | journal.py:41-44, :220 | **holds**: an important miss. Splitting `data.py`, registering primitives by call, or seed steps can reorder keys with no change of value | contracts.md: fixed registration order, frozen after load, for byte-identical phases; or a one-time normalisation under the replay policy (QA-3) |
| `branch.STEPS` lacks the evening, and `step_of` assumes only `talk` is dotted | branch.py:24-58; `order("d3.evening")` called | **holds, and worse**: `order()` raises on any step outside the tuple, and it runs through the SQL function `key_later` on every request key when a run is cut. So rewinding or forking any run with an evening (every current standard world), or with a night's urgent call, should fail. Checked by reading and calling `order()`, not end to end | a deferred bug for 37.4 (LA-3); the phase list's contract owns step order |
| Pure rules take `w`; a conformance test needs a read-only `ctx` | contracts.md §3 | **holds** as a design point | contracts.md: the rule test wraps `ctx` read-only and bans `w` from a rule's signature |

## The process and the documents

| Claim | How checked | Verdict | Action |
|---|---|---|---|
| The design has outrun the build: nothing of phase 0 (stored replays, CI) has landed; the branch holds many unmerged commits | `git rev-list`: 50 commits not on main; merge base 6 Dec | **holds**: this is the review's strongest point. A dry run of a merge with main conflicts only in the shared logs and views (BOARD, DECISIONS, OPEN, proposals/README), which are resolved by keeping both sides and re-rendering | QA-27: land the documents and records on main; the `tools/records.py` change as a pull request |
| The target-shape ask (QA-1) and the satellites ask (QA-8) still state what §15 overturned (one registry form, three layers; readers read the journal only) | the items against target.md §15 items 6 and 8 | **holds**, and both defaults fall due on 10 Dec. The condition-grammar ask (QA-2) is in the same state (§15 changes its recommendation to stable names) | QA-1, QA-2, QA-8: default dates cleared, marked to rewrite before answering |
| estimate.md is from 24 Nov and omits everything since | its header; last touched 6 Dec | **holds** | at the target's rewrite (W-112 next) |
| The settings paths for old worlds (QA-6) multiply every estimate while undecided | QA-6 | **holds** | none new: QA-6 is open |
| "What the overhaul leaves room for" adds requirements to contracts with no first implementation | architecture_overhaul.md | **partly**: the section was meant as "do not rule out", but its wording reads as things to build (state to resume in `ActResult`, a time budget in `ctx`) | reworded: do not rule out; add nothing until a first implementation |
| `WORLD_SCHEMA = 16` collides: another branch (W4-1, node positions) already takes 16 | `claude/pensive-ramanujan-jcu37a`: schema.py says 16; main says 15 | **holds** | goods_with_identity.md: "the next schema number", coordinated with 37.4 |
| The generator redesign (WV-6, world_as_built.md) overlaps DA-1 and contracts.md §4 (world-file schema, builder stage) | that branch's proposal: no reference to DA-1, W-112 or contracts.md | **holds**: a gap between documents | conflict CA-2; board post to c2viz |
| `claude/busy-turing-v54rhu` still has unmerged fixes (e04fc588, 158f5623) | `git rev-list origin/main..` that branch: 0; both in main's log | **false**: both are on main | none |
| Code pull requests that touch the rendered views will conflict | DA-4; the dry-run merge above | **holds** | in QA-27: a code pull request carries no rendered views; records are written on main after the merge |

## The proposals

| Claim | Verdict | Action |
|---|---|---|
| Goods with identity: laid gear (`lay`, `unlay`, `set.pieces`) is listed but not designed | **holds**: listed in "What exists", absent from the design items | an open question in the proposal |
| Goods with identity: counts beside pieces can drift | **partly**: the counts stay the quantity so no reader changes; but for an identity kind the primitives should write the count from the pieces, with a check | in the proposal |
| Goods with identity: an act naming no piece should take the one held when there is one, and otherwise refuse with the list | **holds**: better than "oldest" or "newest" for documents and keys | the proposal's open question 1 gains this as its recommendation |
| Goods with identity: dangling fields, prompt bloat with many pieces, raw ids in prompts | **holds** as open design | an open question in the proposal |
| Time within a day: an act that collides with an anchor is undefined | **holds**: DA-7 did not specify it | an open question in time_of_day.md |
| Time within a day: where the evening call, the night's processes and a dawn act sit is undefined | **holds** | an open question in time_of_day.md |
| Time within a day: effort by class shifts food by role, not only by world | **holds**: the "same on average" calibration does not hold per person | an open question in time_of_day.md; recalibration runs budgeted |
| Reacting within the day: a schema change restarts the conversation mid-day | **holds, measured**: in water_runs_models_r1, of about 3,200 calls after the day's first, the schema changed on 149 (5%), and 146 of those started a new conversation; all 4 urgent calls with a changed schema started cold. Fuse choices are already in every schema (prompt.py:81) | in within_day_wakes.md: the schema is held fixed for the day |
| Reacting within the day: wakes at different units serialise | **partly**: wakes in one unit share a barrier, so a day has at most as many barriers as units with a wake; still a cost | in within_day_wakes.md |
| Reacting within the day: a resumable act is a large checkpoint burden | **holds** | not in any contract until a first resumable act is built |
| Society: §18b and §18d disagree, and the claims code should not be touched until QA-18 picks | **holds** | WA-4's next step |
| Society: a third place where society state changes a physical act: `say` into a building checks `access` | **holds**: run.py:304-307 | WA-4: added to §18c's list at the rewrite |
| Society: co-resident shared belief hides disagreement | **holds** as a critique of §18d | WA-4: an open question |
| Society: keys for barred doors need seeding and an inside latch | **holds** | WA-4 and WA-1: an open question |

## Summary

Of 29 claims:
- 22 hold;
- 5 hold only in part;
- 2 are false: `p_wear` does go through `apply`, and the busy-turing fixes are on main.

The one claim made worse by checking is `branch.order`: rewinding or forking any current run should fail.

The review's main point stands: the design has run ahead of the build.

## Part 2: what the overhaul fixes, extensibility, and process (8 Dec, later)

Zach passed on the review's second part. It maps past failures, the benched threads and the purpose of the engine against
the overhaul. Checked the same way, plus a new measurement of why conversations restart (`restart_cause.py`, beside this file).

**Why conversations restart, water_runs_models_r1.** Each figure is a share of that model's cost. "Net" is the saving if those
starts had been continued calls (a continued call costs about 0.18 of a start).

| Cause | Opus 5.5 | Sonnet 5.5 | Fable 5.2 |
|---|---|---|---|
| first call | 2% | 3% | 3% |
| stretch boundary (by design, D4-27) | 27% | 30% | 24% |
| the harness: a stopped run resumed, often under new code that changed everyone's schema at once | 18% | 18% | 29% |
| the schema design: what one person knows changed (people met, places learned, a death) | 12% (net 10%) | 11% (net 9%) | 9% (net 8%) |
| other | 5% | 9% | 4% |

A schema held fixed for a stretch would save about 8 to 10% of a run's cost. The review's 65 to 71% is all conversation starts
(target.md §23's table), most of which are stretch boundaries and resumes. §23's point 5 stands: the harness is the larger cause.
It now also says that the code changed between segments, which restarts everyone. That is an argument for the instrument's version
being fixed for a run.

### What the overhaul fixes

| Claim | How checked | Verdict | Action |
|---|---|---|---|
| Stimulus corruption (acts or lines missing, edits on a dead prompt path) is the overhaul's strongest win | target.md §15, §16; OA-1; QA-6 | **holds as design**: prompt snapshots and frozen legacy paths answer it; none is built | OA-1 |
| Hub sprawl and side tables | target.md §15 | **holds as design**, nothing built | none |
| Silent engine failures | target.md §15; contracts.md §7 | **holds** mostly: load checks, refusal codes, `BLE001` | none |
| Over-fitting to one world: no code architecture stops a session loosening a check or tuning a constant to one world | failures_as_evidence.md (c2viz, WV-5, DV-4), on `claude/eloquent-cori-2382wu`, 64 commits off main | **holds** | WA-6 notes: its checks carry DV-4's practices that are mechanical (check changes in their own commits, held-out worlds); board post to c2viz |
| Economy breaks across worlds: there is no multi-world viability check | OA-2 (an offer, open); scenario_design.md | **holds** | WA-6 notes: a viability gate over a fixed held-out set of worlds, built with OA-2 |
| Experimental confounds: arms are settings flags and code paths | target.md, the row "The experiment" ("an arm should be a declared difference, not a different code path"); `CORE.on`, `VW.on` in prompt.py, evening.py, render_eelmouth.py | **holds**: named in one row, not designed | W-112's next: the target's rewrite gives the experiment its own layer (world, packs, instrument, experiment with arms as declared differences) |

### Extensibility against the benched threads

| Claim | How checked | Verdict | Action |
|---|---|---|---|
| Timber, stone, textiles, pottery, husbandry become mostly data rows plus small feature modules | the threads (W-76, W-95, W-90, W-91, W-67) | **not checkable** until phases 1 and 2 exist. A forecast. New acts (felling, sawing) still need verbs and signs | none |
| Trade, boats and barrels, the coast, bulk provenance all want a vessel: a container holding goods (or people) that moves on a typed network | goods_with_identity.md: no nesting (open question 6); no boat or cart in the engine; moving is by road | **holds** as a gap | goods_with_identity.md question 6: a vessel is not ruled out, nothing built |
| Floods, fire, contagion and unified space need a typed spatial graph; `waters.py` "hacks" shared stocks by aliasing | roads.py (places joined by roads in stretches); waters.py (bodies as groups, D2-229); no flow or adjacency between parcels or reaches | **partly**: the aliasing is deliberate, not a hack; the graph of places and roads exists; no flow or adjacency edges between parcels or reaches exist, which W-49, W-87 and W-96 need | none now: those threads are benched |
| Four separate ways to run mid-day calls (`talk`, `meeting_step`, `evening_step`, `fuse_calls`); forays and institutions add more | run.py:288, :510, :600, :727 | **holds** | within_day_wakes.md History: one episode runner (participants, what they know, choices, a cap, a journaled transcript) to hold the four, wakes, forays and councils |
| A feature can be well registered and still unusable: prompt bloat, optional fields never used | 57_society_lessons.md | **holds** | WA-6 notes: telemetry per run (prompt tokens per section, refusals by code, use of optional fields) |

### Structural suggestions

| Claim | Verdict | Action |
|---|---|---|
| Make the experiment and the instrument's version a layer | **holds** | W-112's next (above) |
| A schema that does not change within a stretch; affordances in the message text, checked by the verbs; "cuts 65 to 71% of cost" | **holds in direction, wrong in size**: measured 8 to 10% net (above). The precedent is in prompt.py: "to" was made free text because an enum of ways "restarted the conversation at every move". Moving enums to free text changes the stimulus and needs an arm | an ask for Zach (QA-28); the code is 37.4's (board) |
| One episode runner | **holds** | within_day_wakes.md History |
| Places groups as records by id, not aliased dicts; a vessel seam | **partly**: by-id is cleaner for replay (the re-link trap in part 1); the aliasing is not wrong today | none until a thread needs it |
| A viability gate across held-out worlds | **holds** | WA-6 notes |
| Telemetry | **holds**, cheap | WA-6 notes |

### Process

| Claim | How checked | Verdict | Action |
|---|---|---|---|
| Join the overhaul's checks (WA-6) and the over-fitting practices (WV-5) into one workflow | failures_as_evidence.md: one decided principle (DV-4), six proposed practices | **holds** that they are complementary; they have different owners, so joined by reference, not merged | board post to c2viz; WA-6 notes |
| Keep rendered views off code pull requests | QA-27 | **holds**: already in QA-27 | none |
| Too many asks: split Zach's decisions (stimulus, philosophy, replay cutoffs, paid runs) from engineering that can go ahead on green checks | `records status`: 62 open asks, 66 provisional resolutions; this session's asks run to QA-27 | **holds**. Whether to adopt it is a process rule, Zach's to decide | an ask for Zach (QA-29) |
| A vertical spike before broad design; rewrite active design documents in place | 50 commits on this branch, none code; target.md 1,770 lines, appended | **holds, and lands on this session** | QA-27 (pause design until OA-1 and OA-3 land); W-112's next: the rewrite |
| A hard limit on work in progress; branches with code unmerged for days | `records status`: 37.2 has 35 live threads, 12 active, against a soft limit of 6 (D2-239); `WORLD_SCHEMA` 16 taken on two branches | **holds** | contracts.md §9 already proposes the branch-age check; WA-6 notes |

### Part 2 summary

Of 22 claims:
- 18 hold, two of them as design only, with nothing built;
- 1 holds in direction but is wrong in size: a fixed schema saves 8 to 10% of a run's cost, not 65 to 71%;
- 2 hold only in part;
- 1 cannot be checked yet: the data-only forecast;
- none is false.

The useful additions are four: the experiment as its own layer, one episode runner, a viability gate across held-out worlds, and
telemetry on the prompt. None needs building before OA-1 and OA-3.
