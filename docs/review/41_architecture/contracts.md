# The programme's contracts: which interfaces to solidify (W-112)

Session arch, 7 Dec 2026, at Zach's ask: "what contracts / stable interface requirements (e.g like the abstract classes) should we
require / solidify across the programme?" Design only; nothing built. It is meant as the spine of target.md's rewrite. Read from
`main`'s engine code (identical on this branch at 3bf3b3ba).

## 1. What a contract is here, instead of an abstract class

No type checker runs on this code: `pyproject.toml` has no mypy or pyright, and `engine/` has no `Protocol`, `ABC` or dataclass.
An abstract class or a `Protocol` alone would therefore be prose. The history (target.md §16) shows that prose holds until the next
hand-over. So a contract here has three parts, each checked by a machine:

1. **A row schema checked at load.** It lists the fields, types, units and clocks, links to other rows, and required doc fields. A
   broken row stops the world from building. This is the data-central equivalent of an abstract class's declared attributes.
2. **A signature checked at registration.** The registering decorator checks that the function's parameters and declared fields
   match the contract, at import. A `Protocol` class may be written beside it as the readable statement, but the check is what
   makes it hold.
3. **One conformance test run over every registered implementation.** One test, parametrised over the registry, checks for every
   act handler, rule or phase, present and future:
   - it writes only through the chokepoint;
   - it draws only keyed randomness;
   - it returns a valid result;
   - if it is a rule, it changes nothing.

   A new implementation is tested without anyone writing a test for it. This is what an abstract class cannot give.

Adding a type checker later, on the contract modules only, is an option. It is not the first step: the 40,000 untyped lines would
make it noisy everywhere else.

**Where contracts sit: only at boundaries.**
- between the parts (kernel, world rules, society, minds, the day, the harness);
- between features (a feature's declared public names);
- to the satellites (their touch files);
- **across time**: the state, the journal, the world file, the prompt and the reply.

**Inside a feature there are none.** Its local mechanisms change freely (target.md §4). This is the answer to D2-354's fear of being
"too rigid that the only way to keep building quickly is turn back to ad hoc fixes".

**When a contract is frozen.** §4's lifecycle applies to interfaces too: an interface is frozen when it has **two implementations
and a machine check**. A contract with one implementation, or none, is named here but not frozen. That sorts the list into three
bins (§2 to §4).

**This is not the universal registry form coming back.** target.md §15 item 6 dropped the one form designed in advance. Each
registry here has its own schema and its own conformance test. They share one small helper (the schema checker) and three fields
that every registry must declare where they apply: units, clocks (§16) and `decided` (§16 item 4).

**What a breaking change requires:**
- **Across time** (state, journal, world file, prompt and reply): a version bump; a migration, or the last commit that replays the
  old form recorded (QA-3); and a line in that contract's spec file.
- **Extension contracts** (act handlers, rules, phases, rows): the contract's version moves, and every implementation is updated in
  the same merge. The conformance test refuses any it missed.

**Most checks need a runner.** Load checks enforce themselves, since a broken row stops a world from building. Conformance tests,
property tests and counters do not: they need the CI job that is still an open question (QA-9). Today the only CI runs the records
check.

## 2. Solidify now: they exist, they have users, and a check is cheap

| Contract | Guarantees | Today | Checked by | Owner |
|---|---|---|---|---|
| **The state's shape** (`World.s`) | every table's fields and `today`'s keys are declared and versioned | `schema.py`: `WORLD_SCHEMA = 15`, a fingerprint per version, every field listed; `tests/test_cybertron2_schema.py` fails on an unlisted field in a bot run's checkpoints. Already working. | the test; CI (QA-9) | 37.4 (`spec/core/world_schema.md`) |
| | **to add:** an owner per table and field (state fragments, QA-7), and units | | | |
| **The journal's format** | the tables of `run.db` and their columns; old journals stay readable | `journal.py` `SCHEMA = 1`, `TABLES`; read by `views.py` and c2viz | the journal tests; CI | 37.4 (`spec/record/journal.md`) |
| **The chokepoint and the primitives** | every write to a world table goes through `w.apply(prim, place, **kw)`, journaled with its cause; each primitive is `(function, the records it touches)` | `World.apply` (`world.py:483`), `PRIMITIVES` (`world.py:1131`) | **to build**: a property test, checkpoint plus logged changes equals the next checkpoint (OA-1). Known leaks: 9 in area C, and the mind's dict. | kernel |
| **Keyed draws** | all randomness through `w.rng(purpose, day, entity...)`, so a new feature shifts no one else's draws | 97 calls, none from a shared stream (`world.py:396`) | **to build**: a counter that the module `random` is used nowhere else, with an allowed list: climate, the views' layout and the generator seed their own instances by string (climate.py:131, views.py:149, generate.py:239; corrected 8 Dec, first written as "now 0") | kernel |
| **The interface registry** | every act, technique and way has its interface fields, or the world does not build | `iface.check` (W-109), run at load | itself, at load | 37.2 |
| **A satellite's touch file** | a satellite touches the engine only through one file, which lists any name the engine no longer has | `c2viz/touch.py` `check()`, tested | its test; to extend to the capacity model and the generator | c2viz, then each satellite |
| **Import direction** | each part imports only the parts above it; a satellite only through its touch file | not held: 5 backward imports | **to build**: a counter that may only fall | kernel |

## 3. Require each when its registry is built (two or more implementations exist today, as branches)

*8 Dec: what each contract must leave room for, for features beside the overhaul (time within a day, reacting within the day), is listed in proposals/architecture_overhaul.md, "What the overhaul leaves room for".*

| Contract | Its form | Today | Its conformance test |
|---|---|---|---|
| **Act handler** (yield kind) | `handler(ctx) -> ActResult{ok, code, text, data}`; `ctx` holds the person's view, the row, the site and the arguments | 22 branches of `verbs._technique`; acts return a sentence, read by `startswith` in 18 places | each kind run on a fixture world: writes only through `apply`; draws keyed; `code` from a registered list of refusal codes |
| **Rule** (pure) | `rule(params, row, ctx) -> value`, with the keys of `ctx` declared; a rule that draws also gives a distribution form for analyses (`yields.dist` is the model) | renewal's rules `(p, res, ctx)` (`renewal.py`), `night.spoil_rate`, `yields.dist`. Not yet held: `fast` imports the night inside itself, and `ctx` is an undeclared dict. | called twice on a deep copy: the same result, no state changed; it reads only declared keys |
| **Phase** | `phase(day) -> None`, declaring the tables it writes; one hand-ordered list | the night's ~25 parts in `night.py:20-260`; dawn, settle | the property test: what it wrote is within what it declared |
| **Seed step** | `seed(world, spec) -> None`, declaring the world-file section it reads and the tables it writes | about 9 installs inline in `World.__init__` (`world.py:224-299`) | a world built with each step's section absent still builds, or fails with a load error naming the step |
| **Row schema** of each registry | fields, types, **units, clocks**, links to other rows, required doc fields, `decided` | `ITEMS`, `TECHNIQUES`, `FITTINGS`, `RESOURCES`, `PROCESSES`, the wild kinds, `VERB`: no schema; about 350 side-table entries beside their rows (map.md §3) | the load check |
| **Sign row** | a stable name; a condition over a declared context namespace; words; a sense | 5 row formats, about 20 walkers (map.md); ids by position | the load check (names unique, the context declared); prompt snapshots |
| **Named predicate** (target.md §16) | `name`, what it reads, its words; no combinators yet | `spate`, `iced`, the book's "seen" rules | the load check; the purity test |
| **Feature manifest** | name, `requires`, public names, registrations, state fragment, row files | none; the units of D2-244 group code but declare nothing | the import test: nothing outside a feature imports a name it did not declare public |

## 4. Named, not frozen: one implementation or none

Each is written down so that the first implementation is built toward it. It is frozen when a second one arrives.

| Contract | Why not yet | First needed by |
|---|---|---|
| **Player** (prompt in, reply out) | `run.decide` takes a prompt (`run.py:201`); `bots_livelihood.plan(w, name, ...)` takes the world (`:86`). Whether a bot may read the world is QA-8. | the stored replays (OA-1), if bots are to play from the shared view |
| **World-file schema** (each field with the stage that writes it and the rule that reads it) | none exists (target.md §16; the fisher's lore reads `river_class`, which nothing writes) | the waters made general (W-108) |
| **Builder stage** (`stage(doc, config, rng) -> doc, report`, the fields it writes) | DA-1 is decided; landgen's stage code has not been read for this | the livelihood fill as a stage for every world |
| **Reply schema and the instrument's version** | W-109's unfinished half (D §9); the prompt lines not yet named slots | the signs design (W-103) |
| **Read model for readers** | c2viz rebuilds a `World` and uses `Here` (§15 item 8) | the economy atlas (OA-2) |
| **Society ports** (default sources, concern, home, life events, settlement) | QA-10 open | institutions (W-86) |
| **Engine-side model service** | no implementation (forays, W-12) | forays |

## 5. Cross-cutting invariants: every line of code, each with its check and its known leaks

| Invariant | Check | Known leaks today |
|---|---|---|
| World tables written only through the chokepoint | the property test (to build) | 9 writes in area C; the mind's dict |
| Randomness only keyed | a counter (to build) | none |
| No module global holds world state | a counter (to build) | `packs.CURRENT` (`packs.py:19`) |
| Imports only downward; satellites only through their touch file | a counter that only falls (to build) | 5 backward imports; 1,034 imports inside functions hide the rest |
| `Here`'s world reached only inside `here.py` | a counter that only falls | 73 |
| A record's fields written only by the feature that owns it, through named primitives (target.md §19) | a counter of generic `set` and `set_thing` calls that only falls | 187 and 48; 23 fields written from two or more modules |
| A mind written only through the memory interface; physics never reads a mind (target.md §19) | a counter that only falls | direct writes from about ten modules; roads and things read minds |
| Nothing fails silently: a skip, a fallback or a refusal goes to the diagnostics stream with a code | the stream (target.md §7, not built) and a counter of broad `except` | 21 broad `except` sites |
| Every quantity field declares its unit and clock | the row schemas' load check | the water's food "on two clocks"; timber at 25 kg against 240 (target.md §16) |
| Names compared to literals only in rows or the marked legitimate list | the named-branch count, as a report (§15 item 7) | about 1,600 sites |

## 6. Order

1. **Now, with the CI job (QA-9):** the counters and the property test (§5), and the existing schema test and `iface.check` run on
   every push. These are cheap, and they are the ones that guard the experiments.
2. **With the first structural changes:** the act handler and its result object (the yield-kind registry), the rule contract
   (with the meal loop made a rule), and the manifest and import test.
3. **As each registry is built:** its row schema, with units, clocks and `decided`.
4. **§4's contracts:** each written toward its first implementation and frozen at the second.

## 7. The tools that run these checks (7 Dec, at Zach's ask: "Are there any dev tools we should be using e.g. to enforce types?")

Measured on `cybertron2/` at 111ee1cc. **Ruff, mypy and pyright are installed in the sessions' environment, but none is configured
or run:** no config in `pyproject.toml`, no pre-commit, and no CI step. Hypothesis and import-linter are not installed.

| Tool | What it enforces here | Measured today | How to adopt |
|---|---|---|---|
| **ruff** (lint) | bug classes (`F`, `B`, `E9`); broad `except` (`BLE001`, the "no silent failure" invariant); and, through its banned-API rule (`TID251`), **the module `random` banned in `engine/` and `wild/`**, which is the keyed-draw invariant as a lint rule | with only the bug rules, 271 findings, 46 fixable by `--fix`; no undefined names (`F821`: 0). The 55 "loop variable in a closure" findings sampled are false positives (the lambda is used at once). | the bug rules and the ban on `random` on every push; the existing findings fixed or marked once, then none new |
| **import-linter** | the layers (§2, contracts.md; target.md §15, §18) as contracts: the engine never imports `capacity`, `landgen` or `c2viz`; physics never imports the society part; satellites only through their touch file | not installed; the 5 backward imports and 1,034 in-function imports are the baseline. Note: imports inside functions are seen by import-linter. | a `layers` contract and `forbidden` contracts, with the 5 known breaches listed as ignored and the list allowed only to shrink |
| **pyright** (types) | the contract modules' signatures: the act handler's context and result, rules, phases, ports, the player | basic mode on `engine/`: 319 errors in 20 s. Most are inference noise from untyped row dicts (`.get` on a value that may be a string; possibly unbound variables in branches): wild 108, farm 53, book 32, verbs 32. | **strict on the contract modules only** (the kernel, the ports, the result types), basic elsewhere with the count as a ratchet. Rows get types from their schemas (`TypedDict`) as each registry is built; before that, typing them is noise. (basedpyright keeps a baseline file of known errors; whether plain pyright now does, I do not know.) |
| **Hypothesis** | the property tests: a rule is pure; a checkpoint plus its logged changes gives the next checkpoint; a primitive replays from its arguments | not installed | one dev dependency; used only in the conformance and property tests |
| **coverage.py over the live worlds** | **code no live world runs**: the history's "built into a path no live world takes" (target.md §16) shows up as uncovered | not run | run the stored bot replays of the standard worlds under coverage; report lines never reached; a growing count is a review item, not a failure |
| **syrupy** (or a plain file compare) | prompt snapshots: a change to what agents read shows as a reviewable diff | snapshots do not exist | either a pytest snapshot plugin or a dozen lines of file compare; the files are the instrument's version |
| **A Claude Code hook after each edit** | runs ruff (and pyright on the file, if quick) on the file a session just edited, and shows the findings to the session at once | `.claude/settings.json` has SessionStart and commit hooks only | a `PostToolUse` hook on Edit and Write. This is the "checked at the moment of writing" that the history shows holds (target.md §16). Hooks do not load for sessions started outside the repository (D2-285), and fail open, so CI stays the guarantee. |

**Not recommended now:**
- mypy as well as pyright: one type checker is enough, and pyright is faster here.
- a formatter pass over the whole package: it would touch every file and collide with every session's open work.
- a type-everything push: rows are dicts by design, and typing them before their schemas exist produces noise, not safety.

**Profiling** is a separate need. Zach on 10 Nov: "Why does everything with the generator take infinite time" (02zzf). A sampling
profiler (py-spy) answers that with evidence, and it needs no change to the code.

**All of it rests on CI** (QA-9). Locally, a session's tools are advisory. The hook helps at the moment of writing. Only a job on
every push makes any of this hold.

## 8. When CI runs (7 Dec; Zach: "I agree this should become CI. Maybe not for every push but only merges to main ... Is every push make sense?")

DA-3 decides that the checks run in CI. When they run depends on how work reaches `main` today:
- **There are almost no merges to main.** Since 20 Nov, `main` has 349 ordinary commits and 10 merge commits. Sessions rebase and
  push straight to `main` (`git pull --rebase`, CLAUDE.md), so a push to `main` *is* the merge.
- **Most pushes are not code.** 107 of the 349 commits (31%) touch `cybertron2/`, `c2viz/`, `tests/` or `tools/`; the rest are
  records and documents.
- **Peaks are heavy:** 120 commits on 23 Nov.
- **A check after a push cannot refuse it.** `records.yml` says so already ("a direct push to main cannot be refused"). Only pull
  requests with required checks (branch protection) can stop a change before it lands.

**Proposed:**
1. **Run on every push to `main` that touches code**, with a path filter (`cybertron2/**`, `c2viz/**`, `tests/**`, `tools/**`,
   `pyproject.toml`). On the numbers above, that is about a third of pushes. Records-only pushes skip it.
2. **Two tiers:**
   - a fast tier on each such push: ruff's rules, import-linter, the load check on several worlds, the schema test, the counters
     and the conformance tests; aim for a couple of minutes;
   - a slow tier: the stored replays, the prompt snapshots and coverage, on the same trigger if they fit in about ten minutes, or
     else nightly and on demand. Their time is not measured yet.
3. **A red `main` is fixed first, by the session whose commit turned it red.** The run names the commit and its thread. That is what
   makes a check after the fact work.
4. **A branch may run it on demand** (`workflow_dispatch`, or pushes to a branch with the same path filter). A session can then see
   green before rebasing onto `main`, without CI on every branch push.
5. **Not yet: pull requests with required checks.** That is the only true gate, but it changes how six sessions land work
   (a pull request per change, auto-merge when green, more conflicts while waiting). Move to it only if a red `main` keeps
   recurring under rule 3.

Every push to every branch would mostly re-check records commits and branches nobody will land, at a cost in Actions minutes and
noise. Only merges to `main` would miss everything, since there are almost none.

## 9. Code on branches, merged when ready (7 Dec; Zach: "maybe we shouldn't always be pushing to main tho, but developing new features in their branches and then merging in when ready?")

That is standard practice, and it is what makes §8's gate real: a pull request with required checks can refuse a change, while a
check after a push cannot. **But this repository's own branches show the risk of long-lived ones:**
- `claude/fervent-carson-601q18`: 319 commits not on `main`, from 23 Nov to 3 Dec, including builds (W-204, "the kept lines shown
  as 'Your long-term memories'"), across 351 files.
- `claude/zen-mayer-5so84r` (this thread): 25 commits not on `main`.
- `w107-people-backward`, `w82-clock-bots`, `water-worlds-2`: unmerged.
- Earlier, the peoples run used the `peoples-worlds` branch, whose engine had 63 goods against `main`'s 39 (02zzj part 9).

**A branch held by one AI session for a week becomes a second engine.** It is integrated late, in one large merge, against a `main`
that moved.

**Proposed: short-lived branches for code, `main` for records** (trunk-based development, the standard form of this):
1. **Code goes through a branch and a pull request.** One piece of work per branch: days, not weeks. Each piece is merged when its
   CI passes, after a rebase onto `main`. This applies to `cybertron2/`, `c2viz/`, `tests/`, `tools/` and `pyproject.toml`.
2. **An unfinished feature is merged dark, behind its pack switched off.** Packs already exist (D4-103), so a feature can land in
   small pieces without being live in any world. That is what keeps the branches short.
3. **Records and documents keep going straight to `main`.** They are how sessions coordinate. DV-1 made their ids safe across
   branches, and `records.yml` checks them.
4. **Merging is automatic when green.** The area's owner is named on the pull request (D2-237). Zach is not the merge gate: his
   queue is already the slowest part (target.md §16).
5. **Hygiene flags old branches:** a branch with unmerged code older than a few days is listed, as hygiene already lists branches.
6. **Experiments run on tags** (W-111), so `main` moving does not touch a run.

What it costs:
- a pull request per piece of work;
- waiting a few minutes for green;
- a rebase when `main` has moved.

GitHub's required checks are not path-aware, so a documents-only pull request needs a job that reports success when nothing under
the code paths changed. That is a known pattern, a few lines.

This is a process rule, so it belongs in `how_we_work.md` (D2-253) on Zach's word, and in CLAUDE.md for every session.

*Current as of 7 Dec 2026: §7 to §9 added.*
