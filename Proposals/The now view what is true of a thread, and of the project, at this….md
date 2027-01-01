---
id: docs/cybertron2/proposals/now_view.md
kind: proposal
updated: "2027-01-01"
---
# The "now" view: what is true of a thread, and of the project, at this moment

*proposal · sent to be built (OR-13) · `docs/cybertron2/proposals/now_view.md`*

> what is true of a thread, and of the whole project, at this moment: what is shown, what is missing


**Status:** the additions accepted by Zach and sent to the build chat (1 Jan 2027; [[OR-13 Rebuild the now view as a view only|OR-13]]), not built. A first now view is built by the build chat on `claude/records-build`, not merged ([[WR-5 Building the records and agents tooling|WR-5]]); this file says what it should gain.
**Owner:** critic · **Thread:** [[WR-3 Threads as running histories|WR-3]]. **Builds on:** `threads_as_history.md` ("Now is separate from then"), the written histories ([[WR-5 Building the records and agents tooling|WR-5]], [[OC-3 Make the histories cheap to keep up|OC-3]]).

## Summary

Zach, 1 Jan: "can we review the 'now' view. How does it work? Consider what would be needed as of now, what is provided, what gaps there are, if we are missing any design or systems".

And later, on a first design in which the agent at work wrote where things stand: "I don't really think most of this should be an agent written thing because it will always be changing, but more about the information viewed, no? Otherwise every
single action an agent does would have to update their current state" (spelling corrected).

So: **now is a view and holds nothing.** Agents record events, as they do already: a question opened, a decision, a merge. Now is worked out from those each time it is looked at, so it cannot be out of date with them. The typed "next" line stays, as a dated note and not as a state (Zach, below).

## The view already built (`open [[W-28 The Cybertron 2 website|W-28]] now`, 1 Jan, 18:57)

It gives the next note in full, the decisions that hold, the chapter under way, open questions and what is put off, in plain sentences. It was made while this was being written, and covers about half of it. **Missing from it:** work in flight (pull request 202 is not on [[W4-5 How the engine's checks, their worlds, documents and results are…|W4-5]]'s
page), what the thread waits on, the threads under it, the next note's date, and past plans. So: add these to it, and build no second view.

## What `open [[W-28 The Cybertron 2 website|W-28]]` showed before it

| Line | From | Good? |
|---|---|---|
| state (active, waiting, quiet ...) | worked out: an entry in the last few days, an open question, and so on | yes, but "active" means touched lately, not that someone is on it |
| what | the record's text | when there is any |
| next | typed by an agent, cut at 220 characters | the weak point: see below |
| open questions, offers, put off, threads under it | links | right where links exist; three shown, newest first |
| decided | links | the newest three, not the ones that bind |
| history, last entries | commits | yes |

## Measured (1 Jan, 100 live threads)

- **Next does too many jobs.** It holds where things stand, what is waited on, what comes next and some history, in one line. 21 threads have none; 13 are over 300 characters, so their end is cut off.
- **It goes stale quietly.** 17 name a question or thread that is already closed (some rightly, as history); 11 were last written two days or more before the thread's last entry.
- **Waiting on Zach is mostly prose.** 54 name Zach. 22 of those have no open question under the thread. `digest` lists 10 asks as his, of 146 open.
- **Work in flight is missing.** Six threads name a branch, and none shows its pull request. The checks thread ([[W4-5 How the engine's checks, their worlds, documents and results are…|W4-5]]) does not say that pull request 202 is open and waiting.
- **No view of the whole.** `status` is 197 lines and about 4,400 words, by owner.
- **Rules in force cannot be trusted.** 377 of 587 live decisions name no thread, and only ten name what they replace.

## Who asks, and for what

| | Needs | Today |
|---|---|---|
| **Zach**, coming back | what moved, what waits on me, what is running, what is stuck; the whole project in a minute | no such page |
| **An agent taking a thread over** | what exists and works, what is half done and where, the next step, what binds it, what not to touch | partly |
| **The same agent after its context is summarised** | what it was in the middle of | its summary, not the records |
| **An agent about to change something** | is anyone else in this area | no |

## The proposal

### 1. One thread's now, all worked out

| Part | Worked out from |
|---|---|
| **On main** | what the thread has merged, by its pull requests and code commits |
| **In flight** | branches with code commits that name the thread and are not on `main`; their pull requests and checks; who made the last commit and when |
| **Waiting** | open questions under it, with whom and since when; threads and runs it is linked to as waiting on |
| **Left** | open items under it: offers taken up, things put off, threads not begun |
| **Binds** | live decisions under it, those touching the files in flight first |
| **Lately** | the last entries |

**The next note stays** (Zach, 1 Jan: "I actually do think keeping the current next note is probably good context. do we keep the past history of next notes so we can see what was considered to be the next steps in the past"). It is read as *what the agent thought came next, on that
day*, so it is never wrong, only old:
- shown last, in full, with its date and how many entries came since. It decides nothing: what waits and what is left come from items.
- written when the plan changes or the agent stops, not after each act.

**Its past is kept already.** Each version is in git, and the records' database has 896 over 135 threads since 20 Nov (the website's has 97). No command shows them but `sql`. To add: `open [[W-28 The Cybertron 2 website|W-28]] plans`, each change of plan with its date and what became of it:
- **done**, **dropped** or **unknown**. Code says done or dropped only where the note names an item that has since closed; the rest is unknown until the agent writes the history step, which should say what was planned and left, and why.
- most versions are one plan reworded. Code joins those that share most of their words, or name the same records. 377 of the 896 name one, so at most about four in ten can have their end worked out.
- **Where they are seen,** in three places, each one step deeper: on the now page one line, the plan before this one and what became of it; in the history, each chapter ends with what was planned and left, which is where a person reads it; and the full list by `open [[W-28 The Cybertron 2 website|W-28]] plans`, newest first.
  Every wording stays in git and is not shown.

**A next note names what it is about, where a record exists** (Zach, 1 Jan: "Should the next refer to specific things then? Like if it is saying we should be building X, it is referring to the logged offer, or the past related decisions etc?"). Three parts a link can play:

| | Names | Then code can say |
|---|---|---|
| **do** | an offer, a thing put off, a thread, a bug | done or dropped, when it closes |
| **waits on** | a question, a pull request, a run, another thread | free to go, when it is answered or merged |
| **because** | a decision | the plan may be out of date, if the decision is replaced |

*Of 79 live next notes:* 56 already name a record, 9 more only a pull request or a document, 14 neither. The 23 without a record, read one by one: about a third are not a next step at all but a report of what was done; a few point to a question that exists and is not named ([[W-103 Signs and what people can know of the state of things|W-103]] and [[Q-90 The signs design's eight choices|Q-90]]); the rest are either a small step ("read the
remaining hits by hand") or a question to Zach that was never opened ("stop here or play on", [[W-58 The runs world with a model to each household|W-58]]). So:
- written as a sentence, with the id after what it describes, as everywhere ([[D2-254 Everything shown to Zach names each question, proposal, thread or…|D2-254]]); code reads the ids, nobody fills in a form;
- **a wait on Zach must name its question;** the commit says so and shows the thread's open ones to choose from;
- **a small step stays plain words.** No record is made only to be pointed at: that would fill the records with chores;
- a report of what was done is not a next step: that is the last entries' job;
- it works both ways: opening an offer shows which threads have it as their next step, and "the next step of nobody" becomes a list of its own.

**What no event holds,** such as "half-way through, the second test fails and I think it is the clock", is a **handover note**: one dated entry, when an agent stops or before its context is summarised. It is never updated. Now shows the last one only while it is
newer than the work after it.

**If a sentence is wanted,** a small model may write one from the view when it is opened, kept until something under it changes, and marked as a model's. It is a reading, never a record.

### Tried on 100 live threads (1 Jan)

- Branches with unmerged code were found for **24**, from commit trailers alone; only 6 name a branch by hand. For the checks thread ([[W4-5 How the engine's checks, their worlds, documents and results are…|W4-5]]) it found pull request 202, and a second branch (`claude/blind-rules`) with none.
- **69** have at least one open item under them, 40 an open question.
- **15 are begun, not paused, and show nothing left.** Each is either finished and not closed, or its next step exists only as a sentence. This is the list to go through once.
- 25 threads not counted as live still have code on a branch that `main` lacks: left behind, or merged in another form. Not looked into.

### What it costs

The view is only as good as the events. Three must be caught, two by code: a merge (from GitHub), a branch begun (from its first commit), and a question to Zach, which an agent must open and not only mention. A thread whose text says it waits on Zach with no question
open can be found by code and flagged.

### 2. The project's now

The same view over every thread, in this order: **waiting on you** (every one, oldest first, with what it holds up); **moving**; **stuck**, and on what; **changed since you last looked**. Threads not begun are a count, not a list.

### 3. What stays out

How it got here is the history's, which is written, because the past does not change. The plan for later threads is not now.

## What was missing from the design

1. **A now for the whole project.** Only the thread's was ever named.
2. **Waiting as a thing of its own,** with a who and a since. Today a wait is a word in a sentence.
3. **A link from a thread to its branch and pull request,** which code can make from commit trailers.
4. **Who is at work at this moment.** The agents list knows an agent's last commit, not whether it is running.
5. **Decisions that no longer hold.** Without it, "what binds this" stays a guess (also found by the build chat today).

## Order

1. Add to the view already built: in flight, waits, the note's date, past plans; tried on three threads. Then the links in next notes.
2. The project page, tried on Zach for a few days.
3. The test: a fresh agent given only the view says what it would do next and what it must not do.

## Open questions

1. Where does Zach read the project page: a file in the repository, the vault, or a page that opens on his phone?
2. Is the model's sentence wanted at all? Recommended: leave it out until the view alone is found hard to read.

## Alternatives considered

- **The agent at work writes where things stand** (this file's first version). It changes with every act, so it is either always being written or wrong. Turned down by Zach, above.
- **Drop the typed `next`** (this file's second version). Zach keeps it: its fault was being shown as true now, with no date.
- **Take it from the history's last step.** That says what happened, and grows; now must shrink.

## Affects

`tools/records_threads.py` (`open`), `status`, `digest`, the records skill.

## History

- **1 Jan 2027:** written from Zach's question.
- **1 Jan 2027, later:** now is only a view, at Zach's correction; the written standing and next are gone, and the view was tried by script on the live threads.
- **1 Jan 2027, later still:** the next note kept, dated, with its past versions shown, at Zach's word.
- **1 Jan 2027, evening:** links in next notes, and where past plans are seen, at Zach's questions; the build chat's own view found, so this becomes additions to it.
- **1 Jan 2027, night:** built with all the additions ([[WR-5 Building the records and agents tooling|WR-5]]), and read by critic on [[W-28 The Cybertron 2 website|W-28]] and [[W-73 Fishing, hunting and their materials developed together|W-73]]: right, and too long. Zach: shorten it "how u see appropriate". The page is to fit in about 250 words: in flight, waiting and the next note whole; three decisions, those built in the files in flight, else the newest; what is put off and threads under it as a count and
  three titles; the chapter under way in two sentences, without its choices. The rest is one step away.

## Sources

Counts from the items and the thread database on 1 Jan; `threads_as_history.md`.
