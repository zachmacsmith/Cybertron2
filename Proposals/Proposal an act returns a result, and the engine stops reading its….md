---
id: docs/cybertron2/proposals/act_results.md
kind: proposal
updated: "2027-01-02"
---
# Proposal: an act returns a result, and the engine stops reading its own sentences

*proposal · partly accepted: DF-7 (2 Jan) · `docs/cybertron2/proposals/act_results.md`*

> an act returns a result with a code and facts beside its words; the engine stops reading its own sentences; the order with the body and mind


**Status:** partly accepted: that it is built, by the body and mind session, in the order below ([[DF-7 The results of acts are built now, by the session building the body…|DF-7]]). Steps 4, 5 and 7, and the results half of 6, are built on `claude/body-mind-split`, not merged; see "Built".
**Owner:** bodymind ([[WF-2 An act returns a result with a code and facts beside its words, and…|WF-2]]), under the overhaul ([[W-112 Priority thread b|W-112]]). Scoped by review.
**Carries out:** step 3.1 of [overhaul_build_plan.md](overhaul_build_plan.md), [[LF-4 An act returns a result|LF-4]], and the bug [[BG-1 The engine reads its own sentences back as facts|BG-1]]. Needed by [mind_body_split.md](mind_body_split.md): what one's acts came to cannot go into a mind while the
engine still reads it back as text.

## Summary

Zach, 2 Jan: "Can you scope out the act results as a build then pass it on to the agent building right now with the appraise order".

Every act, and every other line a person is told of their day, becomes a small record: whether it was done, why not, and the facts, beside the words. Code reads the facts;
people read the words. The words do not change. Three pull requests that change nothing in play, then two fixes that do.

## Today (the overhaul branch, 115e6968d)

| What | Count | Where |
|---|---|---|
| places that turn a refusal into a sentence | 2 | `verbs.do` (`verbs.py:499, 518`), the only way in for an act |
| refusals raised | 319 in `engine/` | `verbs.py` 107, `features/building/acts.py` 55, `book.py` 27, `agreements.py` 19, 20 more files |
| engine callers of `do` | 6 | the day's loop, lightening a load, children's work (`day.py:972, 1000, 1043`), `evening.py:155`, `book.py:1297`, `fuse.py:118` |
| callers outside the engine | 4 tools | `landgen/gates.py`, `fuel_budget.py`, `tools/act_tour.py`, `specs/peoples_settle_probe.py` |
| places the engine reads a result by its words | about 25 | below |
| the same in tests | 76 calls of `do`, 111 checks of "Refused" | text searches, so approximate |

**What is decided from the words:**

| Decided | Where |
|---|---|
| whether units are spent; whether to try the same act again | `day.py:973-990`, `evening.py:156`, `book.py:1300`, `fuel_budget.py:240` |
| too heavy to set off, so ask what to leave | `day.py:973` ("Refused: travel: you carry") |
| units speech costs; private messages left | `day.py:320, 345, 894, 936`, `evening.py:131` |
| which offer was just made | `day.py:384, 638`, `agreements.py:464` |
| what was said and what was done, when the day is closed | `perceive.py:704, 708` |
| rest, in the morning's line | `core.py:133` |
| the messages and refusals in a run's record and page | `exchange.py:183`, `chronicle.py:91-113`, `tools/refusals.py`, `tools/arch_checks.py:332`, `tools/act_tour.py:238` |

Two of [[BG-1 The engine reads its own sentences back as facts|BG-1]]'s rows are **not** here: what goes in the lasting list (`perceive.py:713`) and whether a household's rule on a sign holds (`book.py:1108`). They read words a mind holds, not
results. They belong to the mind's step, where an entry says what it is about.

## The record

| Field | Holds |
|---|---|
| `kind` | act, said, told, offered, explained, noted, rested, pushed on, road, and whatever else a line can be; from one list |
| `ok` | done or not |
| `code` | why not, from one list; empty when done |
| `text` | the sentence the person reads, as today |
| `verb`, `units` | the act, and what it cost |
| `facts` | what a reader needs: the offer's id, who was told, the units rested |

- **Made in one place.** `do` makes it. A handler goes on returning its words, or words with facts where a reader needs one. About 145 return lines stay as they are.
- **Not a string in disguise.** A subclass of `str` would let every `startswith` go on working, and the fault with it.
- **Kept whole in the checkpoint,** since a day's results are carried between steps (`runner.carry.results`) and a run may be resumed or branched there. Its schema number goes up;
  an older run is read at its own version ([[DR-1 Substitute, don't layer|DR-1]]).
- **Two fields left out on purpose:** the act's start and effort class ([[DA-7 Within a day|DA-7]]), and the pieces moved ([[QA-40 Whether goods with identity is built as proposed|QA-40]], unanswered). Each is added when something fills it. A named record
  takes a new field without touching its readers, so acts are not built twice.

## The codes

A short list, by what a person could do about it, not one a sentence. First draft, from reading a quarter of the 319:

| Code | Means |
|---|---|
| `unclear` | the act was not said fully or sensibly (no "what", not a number) |
| `unknown` | no such craft, good, beast or verb, or not one this person knows of |
| `not_here` | the person, thing or place meant is not here |
| `not_allowed` | no right to it, or not one's role |
| `not_able` | the craft is not known well enough, or the body cannot |
| `short` | too little material, tool, food or goods |
| `no_room` | no space, store or hands for it |
| `not_now` | the season, hour, ripeness or state is wrong |
| `already` | it is done, or another work is under way |
| `no_units` | not enough units left ("Not done") |
| `too_heavy` | carrying too much to set off |
| `too_many` | past a reply's limit |

Only `no_units`, `too_heavy` and `ok` are branched on today. The rest are for counting, and for the one record of what the engine refuses ([[LF-8 One record of what the engine skips, defaults or refuses, so nothing…|LF-8]]).

## The order, with the body and the mind

| # | Pull request | Done when | Play |
|---|---|---|---|
| 1 | the body's questions | as its own scope says | the same |
| 2 | the body's calls, and the one death | | the same, but for who learns of a death ([[DG-3 Every death is recorded, whatever its cause|DG-3]]), on its own |
| | *the fever can be built from here ([[LF-9 A fever with causes, a course of some days, signs, and ways to answer…|LF-9]])* | | changes |
| 3 | skill | | the same |
| 4 | **results of acts:** the record; `do` and its ten callers | nothing reads "Refused" or "Not done" from an act | the same |
| 5 | **the other lines:** talk, offers, notes, rest, the road; their readers | no code in the engine or its tools reads a result by its words, and a check fails a new one | the same |
| 6 | the mind: talk and writing; what features teach; results and looks | | the same |
| 7 | **the codes:** each of the 319 given one; a check fails a refusal without one | none left without a code | the same |
| 8 | the gateway check | | the same |

- **4 and 5 must come before 6.** They do not need 1 to 3, and may be built beside them, if their files do not clash (`day.py` and `evening.py` are in both).
- **7 waits on nothing after 4,** touches 24 files in small ways, and is best done in one sitting to avoid clashes. Until then a refusal without a code says `unsorted`, and the count
  of those may only fall.

**Checks for 4, 5 and 7:** the six worlds, their prompts and the act tour unchanged; a run paused and resumed in the middle of a day ends the same; the tables of messages and refusals
from one run the same before and after.

## Built (2 Jan, on `claude/body-mind-split`)

`engine/results.py` holds the record, its list of kinds, its list of codes, the few makers and the few readers. Steps 4, 5 and 7 went in together: half the lines as records and half as words
would have needed a reader for both.

- **As proposed:** the fields; `do` as the one maker of an act's result; words unchanged; kept whole in the checkpoint.
- **Every refusal in the engine has a code** (320): unclear 83, not_here 75, short 38, not_able 37, not_allowed 30, not_now 20, already 16, unknown 11, no_room 10. Where an act passes on a reason a helper
  worked out, the code is the act's best single guess, so counts by code are good to a first look and no more.
- **Different from the proposal:** the codes took no step of their own. A finished run's `turns.jsonl` keeps the words as they were and gains a list beside them, `outcomes`, so a reader of the words alone goes
  on working. Runs made before are read by their words in one marked place, for analyses only.
- **Into the mind:** the day's results are taken in when the day is closed, with their facts; what was said, told and rested is read from the facts.
- **Guarded** (`tests/test_arch_results.py`): nothing in the engine or tools asks how a result's words begin; every refusal has a code; a result comes through a checkpoint the same.

**Checked:** 12 bot worlds and the act tour the same in play; a run paused in the middle of a day and resumed ends the same; the tables of messages and refusals of three runs the same. Bots never misplace a
field of a reply, so four worlds were also played with faked model replies that fill, overfill and misplace every field: 93 turns, about 2,950 lines, the same. The full suite: 1,215 pass in the engine and its tools, 166 in the records tool (run apart). It had found a crash on just that path
(a "say" put among the acts), which the bot worlds could not; it is mended.

**Words still read, left on purpose:** what goes in the lasting list, and a household's rule on a sign (both read a mind's entries: the mind's step, and [[BG-1 The engine reads its own sentences back as facts|BG-1]] stays open for them); `landgen/gates.py` asks whether gear can be
made from a refusal's words, which no code says.

## Two fixes that come with it

Both are pinned to the overhaul by Zach already, and both change play, so each is a pull request of its own after 5:

1. **What is cut is told ([[B4-9 A person's fourth private message in one reply is dropped without a…|B4-9]]).** A reply is cut without a word at 3 things said, 3 private messages, 3 offers, 2 explanations, 3 look-ups, 10 acts, and 600 letters a message (`day.py:42-43, 318-395, 925`,
   `evening.py:117, 125`). Only the private messages are in the bug; the rest are the same fault. Each becomes a result, `too_many`. [[B4-9 A person's fourth private message in one reply is dropped without a…|B4-9]] also says a person is told they have up to six messages
   and only three are read: the limit must be the one they are told.
2. **Hunting parties form ([[BC-9 Hunting parties never form|BC-9]]).** The parties are made from the day's plans before their words are put in the usual form (`day.py:932`; `features/wild/parties.py:25` knows only "gather"). Put the plans in
   form once, before anything reads them, and give a companion who could not join a result that says so.

## Not in this build

The rest of how an act works ([[LF-4 An act returns a result|LF-4]]): the order of its checks (meant, able, allowed), stopping part-way, and what is used up on a failure. It changes play and is not designed. Nor the kinds of yield as a
registry (step 3.2), the one record of skips and refusals ([[LF-8 One record of what the engine skips, defaults or refuses, so nothing…|LF-8]]; its form is [[QA-37 Whether the engine gets one diagnostics stream|QA-37]]), and a private answer that never reaches the asker ([[BC-24 A private answer given in the morning's talk mostly never reaches the…|BC-24]]), which belongs to talk in the mind's step.

## Alternatives considered

- **The codes first.** Rejected: 319 small edits before anything reads them, and the mind waits.
- **A result only for refusals.** Less work, but offers, speech and rest would still be read from their words, and the mind needs those most.
- **Words built from the code.** One place for wording, but it changes what people read; a redesign of its own.

## Open questions

None for Zach before building. The codes' names are not shown to people.

## Affects

`verbs.py`, `day.py`, `evening.py`, `book.py`, `fuse.py`, `agreements.py`, `perceive.py`, `core.py`, `exchange.py`, `chronicle.py`, `errors.py`, every file that refuses, the journal's checkpoints, `tools/act_tour.py`,
`tools/refusals.py`, `tools/arch_checks.py`, `landgen/gates.py`, `fuel_budget.py`.

## History

- **2 Jan 2027, built:** the record, the readers, the codes and their checks, at Zach's word ([[DF-7 The results of acts are built now, by the session building the body…|DF-7]]); what differs is under "Built".
- 2 Jan 2027: accepted in part: [[DF-7 The results of acts are built now, by the session building the body…|DF-7]] (The results of acts are built now, by the session building the body and the mind).
- **2 Jan 2027:** scoped at Zach's request from the code at 115e6968d. The shape `{ok, code, text, data}` is from the build plan and contracts.md; the order, the counts, the codes and the two
  fields left out are new.

## Sources

The code at 115e6968d; body_mind_map.md section 7; contracts.md; architecture_day.md point 4; [[DA-7 Within a day|DA-7]], [[DR-1 Substitute, don't layer|DR-1]], [[QA-40 Whether goods with identity is built as proposed|QA-40]], [[LF-4 An act returns a result|LF-4]], [[LF-8 One record of what the engine skips, defaults or refuses, so nothing…|LF-8]], [[BG-1 The engine reads its own sentences back as facts|BG-1]], [[B4-9 A person's fourth private message in one reply is dropped without a…|B4-9]], [[BC-9 Hunting parties never form|BC-9]].
