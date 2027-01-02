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

## Start here, every session

1. **Read the records brief:** `python3 tools/records.py brief`. A hook runs it at the start and after each compaction, but only in a session started inside
   this repository; if you have not seen "# The records, <date>", run it yourself, and again after each compaction (D2-285).
2. **Load the skill** `.claude/skills/records/SKILL.md`: it says which call goes with which event. This page does not repeat it.
3. **Say who you are** if you hold a role: `records whoami critic`. Otherwise your first record gives you a code.
4. **Find the work:** `records status` for what is live, then `records open W-n now` and `open W-n chapters` for the thread you are on. Before designing in an area:
   `records area <area>`, and the code that already does it; cite both.

(`records` below means `python3 tools/records.py`.)

## What waits for Zach's word

- **Nothing is built until Zach asks for that thing to be built** (README rule 10). A decision, a spec line or an approved write-up is not permission to build.
- **Bugs are logged, not fixed:** `records bug new`, with the evidence. It is fixed only once Zach has confirmed it (D5-11) and, for the engine, on the
  overhaul's restructured code (D4-125).
- **Live runs** only on his go. A run that models played is then published as soon as it stops, after the privacy check; bot runs are not (D5-27).
- **Merging:** only `records merge N --said "his words"` (DR-9).
- **A decision is recorded only from his own words, quoted.** If they could mean two things, or you find a case they do not cover, ask; record the part that is clear. Text he pastes from another model, or that an agent drafted for him, is not his (DV-9, DF-1).

## Recording work, asks and decisions

Zach (9 Nov): "every time we start on something new it has to be added to the currently working and we can track how large the
unfinished work goes."

**Every record is an item, written with the tool, never by hand.** OPEN.md, WORK.md, DECISIONS.md and bugs.md are views rendered from `docs/cybertron2/items/`:
do not edit them. Status answers come from `records status`, never from memory. Commits are made with `records commit` (D2-232 to D2-239).

| When | Call |
|---|---|
| anything new starts (a task, a design, a build, a review, a run) | `new W`, before you begin |
| the plan changes, or you stop part-way | `set W-n next="..."`; `state=paused notes="done ...; left ..."` |
| it is finished | `close W-n --by agent --note "..."` |
| a question, an uncertainty or a choice for Zach | `new Q`, with a recommendation; going ahead on a default, say so to him |
| something for later | `new L`, with what it waits on |
| you promise or offer something | `new O` |
| Zach decides | `decide --quote "his words"`, then **the spec** (below) |
| Zach wants something in an engine version | `pin ID --for next, after or later --said "his words"` (DR-11) |
| the engine does or says something new | `change new`, in the same pull request as the code |
| your context is about to be summarised | the hook asks for the thread's chapter: write it, then go on |

- **Ids** (DV-1) are given by the tool and carry the session that made them (`W2-4`, `QD-6`). Never write one by hand.
- **One thread, one subject.** When the work has moved to something that could be picked up by itself, give it a thread of its own (`--parent` only if it is truly a part of the first;
  otherwise `link` the two).
- **How Zach is told about things** (D2-254): always name a question, proposal, thread or decision by a short plain description
  of what it actually is, with its id in brackets after it ("whether a village can live off the runs alone (Q-66)"), never a bare id.
- **Zach's rules about the process** are all in `docs/cybertron2/spec/process/how_we_work.md` (D2-253); a new one goes there (`decide --area process/how_we_work`).
- **Before ending a session:** run `python3 tools/hygiene.py`, fix what is yours, then `python3 tools/hygiene.py --record`.

## When a decision changes a rule, the old rule goes

`records decide` only **adds** one line to one spec file. The old rule stays, often in other words, in a table, or in another file, and the next agent follows
it. So recording a decision is not finished until you have:

1. searched `docs/cybertron2/spec/` for the subject in its ordinary words ("ox cart", "two oxen", "stretch"), not only for decision numbers;
2. rewritten every line, table row and summary that is no longer true, to the new rule alone;
3. marked the older decisions: `decide --replaces D-n`, or afterwards `records replaced OLD --by NEW [--part "what no longer holds"]`.

- **This holds in files another session owns:** rewrite only what the decision overrides, and tell the owner with a post on the board. Everything else there stays the owner's.
- **Decided but not built:** the spec states the new rule and says "not built yet"; what the engine does until then belongs in the proposal.
- **If it is too much to do now,** put a line at the top of the file saying which part is out of date and by which decision, and record the rest (`new L`).

## The engine: the overhaul and its versions

The architecture overhaul (W-112, session arch) is the engine's rework, being built now (DA-13). Read
`docs/cybertron2/proposals/architecture_overhaul.md` before a large engine change.

- **The next version is the overhaul,** its bug fixes, and redesigns only of parts it already rebuilds. New features go to the version after it (DR-10):
  `records version` shows what is pinned where.
- **A new feature is on by default in every new world;** leaving one off needs a reason, written in the world (DR-7, DR-8). Only an unfinished feature is merged
  switched off (DA-4).
- A feature is its own unit, with its data, verbs, signs and processes listed together.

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
  - The session brief and the stop check name records `main` lacks, and records on `main` this branch lacks: run `records sync` before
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
   - `records decide ... --area <spec file> --proposal <file>` writes the decision, its line in the spec and the proposal's History entry;
   - rewrite what it makes untrue ("When a decision changes a rule", above), and update the spec file's closing "Current as of" line;
   - mark the proposal `accepted: D-n` (or `partly accepted`);
   - add a row to the outcome log in `proposals/README.md`.
3a. **Built at Zach's request before it was written down** (he asks in conversation for something to be built now): build it, then
   in the same session write it up as a **retrospective proposal** (status `retrospective, accepted: D-n`): what was built, why (his
   words and the problem it answered), alternatives, what is still open, a dated History entry; then do step 3's records (DECISIONS,
   spec, outcome log). Nothing built is left without a proposal.
4. **Rejected or deferred:** mark the proposal `rejected` or `deferred` with the reason, add a History entry and a log row. Ideas
   for later go to a `deferred` proposal (economy: `proposals/economy_later.md`), never into the spec.
5. **Replaced by a later decision:** rewrite the spec text to the new rule (no struck-through history in the spec); mark the old
   decision replaced, with the tool; record the change in the proposal's History.

**Rules:**
- The spec says what, not why. Every spec rule cites a decision; parameters are `decided` or `calibrate`. Anything undecided goes in
  `proposals/` or `OPEN.md`, not the spec.
- Never edit another owner's spec section or proposal, except to rewrite what a decision of Zach's overrides: otherwise propose on the board or open an ask (`new Q`). Code changes live
  under a thread (D2-237): any session may change code, named for its thread; the area's owner is named on the merge.
- Ask Zach before treating anything as decided; a question he answers in conversation is a decision only when he states it.
- A session note that a proposal or the spec supersedes gets one line at its top pointing there; nothing is deleted.
- **Code lands on main only through a short-lived branch and a pull request** (DA-4, Zach 7 Dec: "yes, make that the rule for
  code"). This covers `cybertron2/`, `c2viz/`, `tests/`, `tools/` and `pyproject.toml`.
  - One piece of work per branch, lasting days, not weeks.
  - Bring it up to date with main, name the area's owner, and merge it on Zach's word with `python3 tools/records.py merge N --said "his words"`:
    it refuses unless the checks passed on the newest commit. Merge no other way (DR-9).
  - An unfinished feature is merged dark, behind its pack switched off; once finished it is on by default (DR-7).
  - Records and documents keep going straight to main.
- Small commits; bring a code branch up to date with `records sync`. On a conflict in a shared log or index, keep both sides.
- Work logs record work, not decisions. Board posts stay short and cite decision numbers and file paths.
