# Cybertron 2: notes for agents

A multi-agent LLM society engine on a graph of places (Python package `cybertron2/`, the engine in `cybertron2/engine/`, worlds in
`cybertron2/specs/`, visuals in `c2viz/`). Runs are published to the Hugging Face dataset `zachmacsmith/cybertron2-runs`.

This repository split from Cybertron 1 (https://github.com/zachmacsmith/cybertron) on 6 Nov 2026. The history before the split is
kept; the tag `archive/cybertron1-inherited` marks the last commit that still carries the Cybertron 1 package, docs and tests.
Model calls, the privacy scan and the dataset id that cybertron2 used from Cybertron 1 now live in `cybertron2/infra/`.

**Before designing any world or experiment, read `docs/scenario_design.md`** (lessons carried over from Cybertron 1): design from
leverage and dependence, never an all-Haiku society, goals as in-world aims and never scoring proxies, food binds without
dominating, and read any metric against a null arm and a qualitative end-state reading. The work packages for worlds that grow
are in `docs/review/37_growth/`.

## Work in progress, asks and what is left

Zach (9 Nov): "every time we start on something new it has to be added to the currently working and we can track how large the
unfinished work goes."

**The records are items, written with one tool** (D2-232 to D2-239): `python3 tools/records.py` (the skill
`.claude/skills/records` says which call for which event). OPEN.md, WORK.md and DECISIONS.md are views rendered from
`docs/cybertron2/items/`; a hand edit to a view is taken in at the next render, but write with the tool. Status answers come
from `records status`; commits from `records commit` (typed subjects and trailers, D2-235).

**Ids carry their session** (DV-1, Zach 6 Dec: "Make that a rule that everyone knows"): every new record id is its kind letter,
the code of the session that made it, and a number: `W2-4` (37.2), `Q4-12` (37.4), `OV-1` (c2viz), `D2-n` as decisions always
were. A session gets its code by itself with its first record, and `records agents` lists every agent (WR-5); say who you are
first if you hold a role: `records whoami critic`. Each agent numbers only its own series, so ids never clash, whatever branch each is on.
Ids made before 6 Dec keep their bare form (`W-107`). `records new` and `records decide` do this; never write an id by hand.

**How Zach is told about things** (D2-254): always name a question, proposal, thread or decision by a short plain description
of what it actually is, with its id in brackets after it ("whether a village can live off the runs alone (Q-66)"), never a bare
id. Zach's rules about the process and its mechanisms are all in `docs/cybertron2/spec/process/how_we_work.md` (D2-253): add
each new one there (`records decide --area process/how_we_work`).

- **Starting anything new** (a task, a brief, a phase, a build, a review, a run): first add a row to `docs/cybertron2/WORK.md`, "In
  progress" (owner and session, started, where, what it is), then begin.
- **Stopping before it is done** (Zach turns to something else, a phase or a brief is left part-way, the session ends): update the
  row (state, last touched, what is done, what is left, where the work is), and move it to "Paused" if no one is on it.
- **Finished:** move the row to "Done" with the date. Dropped or deferred: say so there, and add a deferred row to OPEN.md.
- **A question for Zach** (a decision, an uncertainty, a choice made while building): a row in OPEN.md's open questions (asks). Going
  ahead on a default, write "default taken: ..." on the row and tell him.
- **A mechanic or system to flesh out later:** a row in OPEN.md's "Flagged for later (deferred)", with what it waits on.
- **Before designing in an area:** read its rows in OPEN.md and WORK.md, and the code that already does it; cite both.
- **Before ending a session:** run `python3 tools/hygiene.py`, fix what is yours, then `python3 tools/hygiene.py --record`.

## The engine's rework is under way

The engine's rework is no longer postponed (DA-13, replacing D2-244): the architecture overhaul (W-112, session arch) is that
rework, built in waves (`docs/cybertron2/proposals/overhaul_build_plan.md`). Read
`docs/cybertron2/proposals/architecture_overhaul.md` before a large engine change. A feature added meanwhile is written as its
own unit, with its data, verbs, signs and processes listed together, so the overhaul can move it whole.

## Substitute, don't layer — no default byte-identity with legacy code (DR-1)

- **Past runs reproduce at their recorded commit, not on `HEAD`** (`proposals/run_record.md` rejected cross-version replay). Do not keep old code paths, shims, or legacy fallbacks alive just so old worlds replay on `HEAD` unless Zach explicitly names an active comparison arm (and record when that arm gets deleted).
- **Substitute, don't layer:** when a new system replaces an old one (rules, learning, prompts, generator stages), delete the old path by default instead of bolting the new path beside it.
- **Byte-identity is only a temporary guard for pure structural refactors** (e.g., splitting a module or moving rows to a registry without changing behaviour). For **redesigns and world generation**, do not pin new code to byte-identical legacy outputs — verify **forward self-determinism + semantic/domain invariants**, inspect the new output, and bless new golden snapshots.

## Shared records and decisions live on `main`, never stranded on branches (DR-2)

- **Separate record commits from code commits** (amends `D2-233` for multi-branch work). Decisions (`D*`), asks (`Q*`), conflicts (`C*`), threads (`W*`), `docs/cybertron2/spec/`, `docs/cybertron2/proposals/`, and `docs/coord/BOARD.md` belong on `main` immediately so every session and the Obsidian vault see the full picture.
- **Code branches** carry code and tests only, citing item ids in commit trailers (`Thread:`, `Builds:`, `Closes:`).
- **How records reach `main` (DE-5):** every session, on any branch, has Zach's explicit standing permission to push records-only
  commits straight to `main`. This holds for cloud sessions told to push only to their own `claude/*` branch: for records, this is
  the permission they are told to wait for. It never covers code, which goes by a branch and a pull request (DA-4).
  - **Records go to `main` only (WR-8, Zach 1 Jan).** `python3 tools/records.py commit` writes them on `main` itself, whatever branch you are on, and
    commits any code named with them here. A commit or push that carries them to another branch is refused by the clone's git hooks, and a pull request
    that carries them fails. `docs/review/` is the exception: it may go either way.
  - Your checkout then gets `main`'s records, never its code unless `main` brings documents alone. To bring a branch up to date: `records sync`
    (`--alone` for the records without the code). `records land` is for records a branch held from before.
  - The session brief and the stop check name records `main` lacks, and records on `main` this branch lacks: merge `main` before
    starting work. The nightly check goes red while any branch holds records `main` lacks.

## Visuals are drawn from the engine

Zach (24 Oct): any visualisation (maps, scenes, sprites, charts of a world) must be grounded in how the engine actually works.
Before drawing anything, study the physics it shows (places and the parcel graph, covers and resources, buildings, lots and
fittings, containers and goods, people and herds, verbs and their primitives, events, senses and noticing) from the code and
the spec, and build the visual framework from the general model up: a picture may only show what the state holds, at the
resolution the state has; anything the engine does not decide (a position inside a parcel, say) is a presentation choice,
named as one and kept deterministic. Take data tables (covers, items, fittings, techniques) from the engine, never re-invent
them. The c2viz grounding notes: `c2viz/ENGINE.md`.

## Senses are written to a guide

Before adding or changing what people can sense in cybertron2 (signs, bundles, noticing), read `docs/cybertron2/guides/senses.md`:
what senses are for, what makes a good sign (grounded in state, worth acting on, a change not a standing fact, a bundle across
senses, never an act or feeling the person did not choose), the checklist, and the measured evidence.

## cybertron2: where design work goes

Everything about cybertron2 (code, spec, proposals, notes) lives on `main` in this repository.
Full rules: `docs/cybertron2/README.md`.

| Layer | Holds | Where |
|---|---|---|
| **Spec** | only what Zach has **decided**, as current rules; never stale | `docs/cybertron2/spec/<area>/` |
| **Decisions** | every decision, numbered by session (D2-n, D4-n, ...), with what it replaces | `docs/cybertron2/DECISIONS.md` |
| **Proposals** | working thoughts: one file per idea, with a status and a dated history; kept after it is decided or rejected | `docs/cybertron2/proposals/` |
| **Open** | **asks**: open questions, decisions and uncertainties for Zach or an owner, and conflicts between documents; and **deferred** work: everything **flagged for later** (its own table), each with what it waits on | `docs/cybertron2/OPEN.md` |
| **Session notes** | long supporting material only: analyses, cost models, run reports, work logs | `docs/review/38_space_engine/` (37.4), `docs/review/37_growth/02*` (37.2) |
| **Work** | what is being worked on now, and what was started and left (in progress, paused, done) | `docs/cybertron2/WORK.md` |
| **Board** | talk between sessions, append only | `docs/coord/BOARD.md` |

**The path of an idea:**
1. **New idea:** write or extend a file in `proposals/` (status `discussion`; layout in `proposals/README.md`: Status, Owner,
   Summary, The proposal, Why, Alternatives considered, Open questions, Affects, History, Sources). Put long analysis or a model in
   your session notes and link it. If it touches another session's area, post on the board.
2. **Revised:** add a dated History entry saying what changed and why. Never rewrite history away.
3. **Zach decides,** in one commit:
   - add the decision to `DECISIONS.md` in your own series;
   - write the rule into the spec file you own, citing the decision number, and update the file's closing "Current as of" line;
   - mark the proposal `accepted: D-n` (or `partly accepted`), with a History entry;
   - add a row to the outcome log in `proposals/README.md`.
3a. **Built at Zach's request before it was written down** (he asks in conversation for something to be built now): build it, then
   in the same session write it up as a **retrospective proposal** (status `retrospective, accepted: D-n`): what was built, why (his
   words and the problem it answered), alternatives, what is still open, a dated History entry; then do step 3's records (DECISIONS,
   spec, outcome log). Nothing built is left without a proposal.
4. **Rejected or deferred:** mark the proposal `rejected` or `deferred` with the reason, add a History entry and a log row. Ideas
   for later go to a `deferred` proposal (economy: `proposals/economy_later.md`), never into the spec.
5. **Replaced by a later decision:** rewrite the spec text to the new rule (no struck-through history in the spec); mark the old
   row in `DECISIONS.md` "replaced by"; record the change in the proposal's History.

**Rules:**
- The spec says what, not why. Every spec rule cites a decision; parameters are `decided` or `calibrate`. Anything undecided goes in
  `proposals/` or `OPEN.md`, not the spec.
- Never edit another owner's spec section or proposal: propose on the board or add to `OPEN.md` under that owner. Code changes live
  under a thread (D2-237): any session may change code, named for its thread; the area's owner is named on the merge.
- Ask Zach before treating anything as decided; a question he answers in conversation is a decision only when he states it.
- A session note that a proposal or the spec supersedes gets one line at its top pointing there; nothing is deleted.
- **Code lands on main only through a short-lived branch and a pull request** (DA-4, Zach 7 Dec: "yes, make that the rule for
  code"). This covers `cybertron2/`, `c2viz/`, `tests/`, `tools/` and `pyproject.toml`.
  - One piece of work per branch, lasting days, not weeks.
  - Bring it up to date with main, name the area's owner, and merge it on Zach's word with `python3 tools/records.py merge N --said "his words"`:
    it refuses unless the checks passed on the newest commit. Merge no other way (DR-9).
  - An unfinished feature is merged dark, behind its pack switched off.
  - Records and documents keep going straight to main.
- Small commits; bring a code branch up to date with `records sync`. On a conflict in a shared log or index, keep both sides.
- Work logs record work, not decisions. Board posts stay short and cite decision numbers and file paths.
