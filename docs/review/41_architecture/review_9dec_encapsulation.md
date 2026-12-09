# The overhaul on 9 Dec: encapsulation against the design and the plan (a review, critic session)

Thread: WR-2. Asked by Zach, 9 Dec: "How does the architectural restructure seem to be going, compared to what was specced and
scoped?", then "is there really nothing to cut?" and "how is it going in terms of improving encapsulation and moving things behind
actual interfaces and reducing hidden imports, directly reading state?". Zach's own view: changes that have to be made across many
files are now the main problem.

The review compares the point where `claude/arch-overhaul` left main (c26110de) with the branch at 13e40c60, using my own AST scans,
not the branch's ratchet test. A subagent read the code for duplicated jobs; three of its findings were checked by reading the code
(marked "checked"). Three outside analyses Zach brought in were checked against the code, and what holds is folded in (§5). The full
test suite passed on 13e40c60 (980 passed, 17 skipped, no failures). The behaviour check (identical output) was not run.

## 1. Against the plan

- **Wave 0 (the act tour, the checkpoint property) and most of wave 1** merged on main one pull request per step (82, 84, 88, 92, 93,
  99), as `overhaul_build_plan.md` says.
- **Since 9 Dec the work left the plan**, and the plan (still "Current as of 8 Dec") does not say so:
  - **One long-lived branch** (DA-18) replaced one short pull request per step (DA-4, the plan's "How every step is built").
  - **The bar:** the suite, determinism and read output (WA-11's next, 9 Dec), in place of the plan's "six worlds unchanged" for
    structural steps.
  - **Packages first:** `cybertron2/wild/` and a package loader (`engine/packages.py`). That is wave 8.3 brought forward, which the
    plan rejects in its own words: "One step at the end, not folders moved as touched". The design it follows
    (`feature_packages.md`) is "nothing decided". Zach's go is a note on WA-11, not a decision.
  - **Two asks built on their defaults, against the session's own recommendation:** QA-58 (recommended a, built b) and QA-59.
- **The features:** time of day has its seam only (the scheduler, 50 lines, running the existing steps). Goods with identity, society
  and reacting within the day are proposals only, with about 14 open asks between them. They cost design attention, not build time.

## 2. Encapsulation, measured

| Measure | Where the branch left main | Branch at 13e40c60 |
|---|---|---|
| imports of `cybertron2` placed inside functions | 1,139 | 1,139 |
| direct state reads `x.s["key"]` | 1,287 | 1,282 |
| `apply("set", ...)` generic writes | 188 | 188 |
| largest import cycle, counting imports inside functions | 50 modules | 44 modules |
| reaching into another module's private names | 93 | 90 |
| `cybertron2/engine/` lines | 37,479 | 32,667 |
| whole `cybertron2/` lines | 56,043 | 56,683 |

- The engine's line drop is mostly wild moving out of `engine/`; the package grew.
- **Real gains:**
  - packs are no longer a global (1.1);
  - typed day and run contexts;
  - the night's parts named;
  - the core runs with no package installed, and names wild in 16 lines (14 in `founders.py`);
  - `w.s["wild"]` is touched almost only inside `wild/`;
  - `run.run` (426 lines) split.
- **One direction only.** `wild/` imports from 27 engine modules, 186 import statements in all: `data` 79, `things` 19, `farm` 11,
  `knowledge` 11, `here` 10, `gear` 9. A change to goods, farming or knowledge still edits wild.
- **The minds owner is a registry of keys, not an interface.** `minds.slot` hands back the live record. These places still read
  the record directly, spelled `w.s.get("mind")` or `["mind"]`, which the ratchet's text match does not count ("mind writers: 2";
  really 7 files):
  - `book.py:1108`
  - `views.py:52`
  - `wild/layer.py:1131`
  - `wild/methods.py:280`
  - `world.py:272, 875, 890-891`
- **Slots.** Wild's manifest fills about 44 slot kinds, many shaped to one call site: `fitting_rate`, `kill_readings`,
  `broke_signs`, `rats`, `spate`, and five `work_*` hooks. They are tuples of strings with positional meaning, resolved by dotted
  path, unchecked at registration (contracts.md asks for signatures). Dotted paths are dependencies no import scan sees.
- **Imports inside functions.** 455 module pairs in `cybertron2/` are linked only that way.
  - 243 could move to the top with no cycle, even all together.
  - 212 sit inside the cycle.
  - 44 repeat an import already at the top.
  - 23 modules do work at import, so moving an import can change the order tables are built in.
- **Tests.** 69 of 90 test files read raw state, about 2,100 times, so each restructure rewrites its own tests.

## 3. Duplicated jobs (what is left to cut)

Coverage finds about 48 dead statements (QA-60); the rest is working features. What can be cut is the same job written several
times, and at least ten of the copies disagree.

1. **Drawing a need from ordered stores, about eight loops**: `night._eat`, `acting.consume`, `verbs._top_up`, house fires
   (`night.py:111`), the smoke fire (`process.py:458`), fodder (`farm.py:1514`), the pack ox's hay (`herds.py:513`), the open fire
   (`night.py:598`).
   - Checked: a house fire burns from one container or none (`any(FO.burn(..) for cid in [stock] + piles)`), so a store and a
     woodpile that hold enough only together leave the house cold. The smoke fire draws across both.
   - Fodder and fuel ignore the household book's held-back goods.
2. **Delivering speech, four copies**: `day.talk`, `evening.apply`, `day.meeting_step`, `roads.meeting_talk`.
   - Checked: on the road a private `tell` goes to the whole meeting, cut at 400 characters (600 elsewhere), offers capped at 2.
   - `meeting_step` drops `tell` and never applies the reply's notes or rules.
   - The "call a wave of models and log it" scaffold appears 8 times in `day.py`.
3. **Carry capacity, three copies**: `World.capacity`, `wild/layer.carry_of`, `capacity/space.carry`.
   - Checked: `carry_of` adds the ox to the pack where the engine takes the best one, and ignores creel and handcart: 125 against
     100.
4. **Ration weights, four copies**: `life.ration_factor` (the engine's), `founders.ration`, `bots_livelihood.ration`,
   `landgen/economy._eaters`. Each weighs ages differently; the founders' copy ignores pregnancy.
5. **A world's carrying capacity, two models.**
   - `engine/capacity.py` (with `landgen/settle.py` and `landgen/economy.py`) against the `capacity/` package (the run's baseline).
     They differ on cold nights and regrowth.
   - `capacity/food.rate` passes fittings to `night.spoil_rate`, which ignores them.
6. **Shortest road-days, five searches**: `founders`, `peoplegen/world`, `capacity/space`, `specs/make_peoples`,
   `climate._distances`. Some read road days as whole days, some as fractions.
7. **Bots re-deriving rules.**
   - `wild/bot.py:51` copies the forage rule without the per-kind factor or skill.
   - `bots_livelihood.COMMON` burns 4 firewood on a cold night where the engine burns 3.
8. **Smaller copies:**
   - "the household's house" looked up 6 times; `landgen/write.py:526` has no beds check;
   - `gate_check.py:56` re-inlines `holdings_of`;
   - name resolvers that match differently (`here.herd` against `farm._herd_on`, `here.building` against `book._building`);
   - at least 8 inline renderings of a list of goods with different thresholds;
   - crop records built in 4 places.

Rough size: 450 to 750 lines (an estimate). The point is the disagreements: each fix is a behaviour change. Items 1 and 5 touch
calibrated numbers.

## 4. Recommendations to the architecture session

1. **Ownership before a second package** (wave 2).
   - Pilot on one small table (`herds`, 17 modules), then the body, goods, `people` (37), `buildings` (30), `parcels` (40).
   - Each owner has named operations, so no write happens outside it.
   - Each owner declares its record's type and defaults, applied once at load: `schema.py` has names only, and about 1,259 reads
     carry their own default.
   - Duplicated jobs (§3) unify under the owner they move to, each as its own behaviour-change commit.
2. **Slots converge before the second package.**
   - Merge wild's single-use slots, such as one work lifecycle in place of the five `work_*` hooks.
   - A new slot needs a second user or a written reason.
   - Resolve every manifest path and check its signature at load.
   - Choose the second package from files that change together often with no import between them. Report how many new slots it
     needed.
3. **The bar, by kind of commit.**
   - Structural commits keep the behaviour check identical. The world's random draws are keyed by purpose (`w.rng(*parts)`), so pure
     moves keep the state's fingerprints. A step that turns out to change output is relabelled a behaviour change, with the reason,
     and goes on.
   - Behaviour-change commits state the expected change first and show the differing fields. Redesigns also compare several seeds
     (deaths, food eaten, acts refused) with the old code within a tolerance.
4. **A fixed reference while tests change.**
   - The behaviour check and the act tour stay fixed.
   - Tests are rewritten in their own commits.
   - New tests go through owners' public operations.
   - Arch may lower a ratchet ceiling; a change to how a counter counts goes past the critic.
5. **Ratchets on what matters, counted on the AST.** State reads and writes per record kind outside its owner (any spelling);
   imports inside functions; the largest cycle; private reaches; each package's imports into the engine; slots per package; tests'
   raw state reads; functions over a complexity limit. Plus files touched per feature change, from git history.
6. **Imports inside functions.**
   - Hoist the 243 safe pairs and delete the 44 repeats in one structural commit, keeping identical output.
   - Turn on ruff `PLC0415` (ruff 0.16.9 has it), with an allowlist for the package loader and heavy optional libraries.
   - Report progress by the cycle's size, not the count.
7. **Records and process.**
   - Bring `overhaul_build_plan.md` up to date with DA-18, the bar and packages first.
   - Record the packages-first go as a decision, or not.
   - Pause the designs of goods with identity, society and wakes, except QA-20, QA-25 and QA-40, which shape the act contract.
   - Rebase daily (21 behind main at 13e40c60).
   - Agree merge points with Zach at milestones.
   - Clean up the roughly 60 stale `arch-*-records` branches.
8. **Readability.**
   - Fix the clashing module aliases now: `PK` is `packs` in 30 files and `packages` in 26.
   - Run a formatter only as the first commit after the branch merges.
   - Mutation testing per owner's module, not the whole engine; the suite takes about 45 minutes run one test at a time.

## 5. The outside analyses, as checked

- **Confirmed:**
  - 28 functions over 100 lines and 7 over 200;
  - 33 broad exception handlers;
  - tests coupled to internals;
  - the hash mechanism (`tools/arch_checks.py`: SHA-256 of the sorted state after each step; it names the differing fields);
  - the `PK` clash;
  - ruff `PLC0415`.
- **Corrected:**
  - "mind writes down to two files" is 7 by any spelling;
  - "harmless changes trip the hash", such as reordering the night's parts or which person goes first, are changes to play, not
    harmless; with keyed random draws, pure moves keep the hash;
  - "typed records generated from `schema.py`" needs types and defaults that `schema.py` does not hold;
  - "no copy-pasted blocks" holds for exact copies only (§3).
- **Not checked:** the count of about 430 decimal literals in `verbs.py`, `night.py` and `farm.py`; the 2,721 string comparisons.

*Current as of 9 Dec 2026.*
