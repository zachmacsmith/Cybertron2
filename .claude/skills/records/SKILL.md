---
name: records
description: Record and query cybertron2's design records (threads, asks, offers, deferrals, decisions, documents) with tools/records.py. Use whenever Zach decides something, work starts, pauses or finishes, something is left open or promised, before any status answer ("what is in progress", "is X done"), before designing in an area, when handing work to another agent or subagent, and to commit.
---

# The records (D2-232 to D2-239)

Every record is a node. Small nodes are **items**, one file each in `docs/cybertron2/items/`:

| Kind letter | Kind | Example |
|---|---|---|
| W | thread (work) | W2-4 |
| Q | ask | Q4-12 |
| O | offer or promise | OV-1 |
| L | deferred | L2-30 |
| C | conflict | C4-2 |
| D (H, Zach's own) | decision | D2-239 |
| B | bug, in the engine or in what people are told | BC-3 |
| E | change to what the engine does or says | EC-7 |

**Every new id carries the code of the session that made it (DV-1):** kind letter, session code, number (`W2-4` is 37.2's fourth
thread). A session is given its code by its first record: nothing to edit, nothing to ask for. Each agent numbers only its own series,
so ids never clash across sessions or branches. Ids made before 6 Dec keep their bare form (`W-107`, `Q-63`).
`agents` lists every agent, its last commit and thread; `agents R` shows one with the subagents it started. `whoami critic [--role "..."]`
names you: a role that changes hands keeps its name, and the new agent gets a new code. A subagent's task line is logged and
**published** with your next `commit`: write it as if public.

Large nodes are **documents**: spec files, proposals and session notes, where they already are.

OPEN.md, WORK.md, DECISIONS.md and bugs.md are **views rendered from the items**. Never edit them by hand: their prose lives in
`docs/cybertron2/items/_views/`, and `records render` writes them.

Run everything from the repository root: `python3 tools/records.py <verb>`. Each event is **one call**. Record only what outlives the
turn. A question you answered in the turn, an explanation, or a fix that is committed needs nothing more.

## Which call for which event

| Event | Call |
|---|---|
| Work starts | `surface W-n` first (everything put off for it, D2-300); or `new W --title "..." [--parent W-n]`, then `set W-n state=active next="..."` |
| A prospective thread (not begun, kept so things can be tagged to it) | `new W --title "..." ` then `set W-n state=benched` |
| The next step changes, or the work is set aside | `set W-n next="..."`: what you think comes next, not a report of what was done, with the id of each record it is about after the words; a wait on Zach names its open question (`new Q`); a small step stays plain words. Write it when the plan changes or you stop, not after each act. `set W-n state=paused notes="done ...; left ..."` |
| Work finishes | `close W-n --by agent --note "what it passed"`. It refuses while open children remain: move each (`set X parent=W-m`), close it, or `set X revisit="why"` |
| You promise or offer something ("I'll ...", "shall I ...") | `new O --title "..." --parent W-n default="do it" default_on=YYYY-MM-DD` |
| A question for Zach | `new Q --title "..." --parent W-n recommend="..." default="..." default_on=YYYY-MM-DD` |
| Zach flags or defers something | `new L --title "..." --parent W-n waits_on_text="..." bears_on=W-a,W-b`: tag every prospective thread it will most likely matter to (D2-300) |
| Zach decides (his own words only) | `decide --rule "the rule, stated as a rule" --area economy/production --quote "his words" --closes Q-n [--replaces D2-k] [--parent W-n] [--proposal proposals/x.md]` |
| Something resolved that Zach did not settle | `close Q-n --by agent --note "why"`, or `--by default` or `--by relayed`. These are provisional. Never `--by zach` without `--answer "his words"` |
| Something whoever works on a thread should look at: a question, a likeness to older work, a worry | `flag W-n --line "under 30 words" [--kind question, looks-like, concern or note] [--evidence "the quoted words"] [--about OLDER] [--tier answer, compare or context] [--to critic]`. It is for the agent there, not for Zach; a question only Zach can answer is an ask |
| A flag on your thread | `flags` lists yours; `reply F-n "..."`; `settle F-n --why "what the record now holds"`; `reject F-n --why "..."` (a rejected pair is not raised again); `settle F-n --asked Q-n --why "..."` once it is put to Zach; `group NAME F-n F-m` pools flags about one thing, and settles as one. Each says how seriously to take it: **answer** (a thread cannot be closed over one), **compare** (open the older one, compare, settle it yourself; not a question for Zach), **context** (background, no reply needed) |
| New work may be an old idea coming back | `returns` writes a reading task for one agent of the middle model, then `returns --take ANSWERS` raises each match as a flag, a "maybe". Settle it and the two are linked; reject it and it is not raised again |
| Look for what nobody noticed: old ideas that are back, decisions overruled, questions answered elsewhere | `sweep --due` says whether enough is new; `sweep` writes the readings for two agents of the middle model, and `sweep --finish` raises the flags and writes a one-page report in docs/review/sweeps. One agent does it, when its brief says so: the critic |
| Zach wants something in an engine version ("in the next one", "push pottery back", "not any more") | `pin ID --for next\|after\|later\|NAME --want fix\|redesign\|new --said "his words"`; the same on a pinned one moves it (`--why`); `pin drop ID`; a wish with no record: `pin --new "title" --parent W-n ...`. Do it on his words without asking back, and tell him in one line what went to which version; ask only where his words could mean two things. No words of his: `pin suggest ID ... --why`. `version` shows the order, `version NAME --design` what still needs designing, `version new NAME --after NAME --about "..."` adds one. A thread or thing put off brings what is under it. A change that brings a wanted thing says `--fulfils ID` |
| An engine version is released | `version release NAME --number 0.x.y`: refused while a pin is not in; then `tools/engine_versions.py release` |
| What was offered and nobody has as a next step | `open offers` |
| Work on no thread: commits, decisions, questions, notes | `loose --from DATE` writes the readings for agents of the middle model; `loose --take` puts each firm answer on its thread. What a model placed reads "sorted here afterwards by a model" wherever it is shown; nothing is worked out from it, and do not take it as proof. Having read one: `place ID --on W-n --why "..."` puts your name to it or moves it, `--on none` takes it back, `--batch NAME --on none` takes back all of one sorting. `loose` and `--batch` only on Zach's word |
| Which runs a thread made, or what a published run was | `runs W-n`, `open RUN`. A new run: `runs --refresh` copies it from the Hub, then a line in `docs/cybertron2/run_threads.yaml` says its thread and what shows it; `guess:` where nothing does |
| Take over a thread, or look into one | `open W-n now` first (branches and pull requests in flight, what waits, what was decided and still holds, what is put off, the next note with its date; worked out each time, nobody keeps it up), `open W-n plans` (what was thought to come next before), then `open W-n chapters` (how it got here: a minute), `chapter 2` (what was decided in it and why), `chapter 2 entries`, `chapters full`, `entries all`, `threads` (what other threads it is tied to) |
| Your thread's purpose has changed, or your context is about to be summarised (you are told, and the summary waits) | `chapter W-n` shows the chapter it is in, what is new, what makes a new one (seldom: most often you go on with the one you are in), and the form; `chapter W-n FILE` takes it; `--merge 3-4` makes one of two that turn out to be one; `--same` if there is nothing to add |
| A commit says a chapter has ended and nobody has read it | When your own work is done: `history W-n`, and do what it prints: one small agent reads it cold, and what it cannot follow comes back to you once |
| Someone is about to take over an old thread that has no history | `history W-n`: agents read all of it and write one (about 375,000 tokens; not for a thread nobody is picking up) |
| A commit is on the wrong thread, or on none | `place COMMIT... --on W-n --why "..."` |
| A fault found in a run or in the code | `bug new "what happens" --type engine, interface or report --part fire --run R --day 8` (the version is read from the run's record), or `--version 0.1.1 --where needs.py:33` when only read. It shows any bug alike first: then `bug seen B --run R --day 3`. Then `bug check B --version V --yes FILE:LINE` (or `--no`), and `bug confirm B --why "..."` once it is both read and seen. Not to be fixed until Zach says (D5-11, D4-125) |
| The engine does or says something new (a number, a rule, a message, a fix) | `change new "in a reader's words" --line frozen or next --type fix --part fire --fixes B --guard tests/...`, in the same pull request as the code. Only moving code about: write "no change to the rules" in the pull request instead |
| Zach says to merge a pull request | `merge N --said "his words"`. It refuses, and says why, unless every check passed on the newest commit and nothing conflicts. Merge no other way (DR-9) |
| Link two nodes | `link X waits_on Y`; `link X relates Y --reason "why"`. Edges: parent, waits_on, blocks, replaces, decides, relates, bears_on |
| A decision no longer holds, because of a later one | `replaced OLD --by NEW`, or `--part "what no longer holds"`. If you know when you record it, `decide --replaces` marks it there; nothing asks you: `overruled` looks for them afterwards (a model reads the new against every older one; each find is a flag on the newer one; settling it marks the older) |
| Commit | `commit -m "<what>" [--thread W-n] [--type build] [--builds D2-k W-n] [paths...]`. Records are written on `main` itself, whatever the branch; code named with them is committed here, as its own commit (WR-8). The type, subject and trailers are written for you. If `main` changed the same lines, nothing is committed and both versions are in the file: settle, run it again. Typed `git commit` is for code: with records in it the hook refuses; it must carry `Agent:` and `Thread:` in the last paragraph |
| Bring a branch up to date | `sync`: `main` merged, its records taken wherever the two clash. `sync --alone`: the records without the code, for a branch held to one engine |
| Records left on a branch, to main (DR-2, DE-5) | `land`: the branch's record commits that main lacks, their record files only, pushed to main. This is for records a branch held from before, or committed past the hooks; the push check names it. If the push is refused, or with `--pr`, they go by a records-only pull request that merges itself once `records check` passes. `land --dry` shows what would go. On "does not apply cleanly": merge main into the branch, settle, land again. The brief and the stop check name what is left behind |

## Reading

| Call | Shows |
|---|---|
| `status [--owner 37.2] [--differ]` | the live threads, their state worked out (and what the record says where that differs; `--differ` lists only those), next steps, asks, provisional closes, branches no thread names. **Every status answer comes from here, not from memory.** |
| `open <id, path or hash> [entries, links or full]` | one page on a thread, item, document or single entry: what it is, its state **worked out from what happened**, what is open, its last entries. `entries` lists all, `links` everything tied to it, `full` the whole text. This is also what to hand to another agent |
| `why <file:line, id or words in the code>` | what led to it: the entry, the thread, the decision, Zach's words |
| `since [date] [--thread W-n or --all]` | what changed on your threads since you last asked |
| `precedent "the question"` (or an ask's id) | how Zach ruled on questions like it: weight (rule, ruling, remark), Zach's words, the reason if given, what changed it since and which part, the closest newer rulings. Take a ruling as a default only if you can say why it fits; mark it provisional |
| `bugs [--version 0.1.1] [--part fire]`, `changes [--version V]` | the bugs, and which versions have each; what each version changed. Never typed: worked out from the sightings, checks and changes. `docs/cybertron2/bugs.md` is a page made from them |
| `sql ["select ..."]` | anything else, read only: every entry and item as a database. With no query, its tables |
| `surface <thread> [--closed]` | everything put off for a thread and its child threads: items that bear on it, wait on it, sit under it or name it (D2-300). Run it when work on a thread begins |
| `tree W-n` | the thread's sub-threads and items |
| `area <spec area>` | every decision in it, and the open items |
| `find <words>` | search |
| `digest` | Zach's asks, the most waited-on first. At most about 8, one choice each, with a recommendation and a default |
| `brief` | runs at session start and after each compaction. Read it before working |

## Rules

- **Name things for Zach by description first** (D2-254): "the nutrition worlds' livelihoods and levels (Q-66)", never a bare
  id. When you create an item, give it a `title` that says accurately what it asks or does, in plain words.
- **A process decision** goes to `--area process/how_we_work` (D2-253).
- **Decisions only on Zach's own statement,** quoted. A "sure" to your recommendation is "default taken" (`--by default`), not a
  decision.
- **Every new ask, offer and deferral has a parent thread.** Every code change has a thread (D2-237).
- **Before designing in an area,** run `area <name>` and `open` its documents.
- **A promise left in a reply with no record is sent back** by the stop check. Record it, or run `ack "why"` if it is already
  recorded or is not a promise.
- **If you hold a role, say so once, before your first record:** `whoami critic`. Otherwise you are named after your code.
