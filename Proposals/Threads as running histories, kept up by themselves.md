---
id: docs/cybertron2/proposals/threads_as_history.md
kind: proposal
updated: "2026-12-27"
---
# Threads as running histories, kept up by themselves

*proposal · discussion · `docs/cybertron2/proposals/threads_as_history.md`*

> threads as running histories kept up by themselves: entries that never change, groups that can be redone, a generated view of what is true now, ideas followed across threads, handing over to a new agent; a trial on the website thread


**Status:** discussion (27 Dec 2026). Nothing decided; only a trial is built.

**Owner:** critic ([[WR-3 Threads as running histories|WR-3]], under [[WR-1 Record-keeping to enforcement redesign|WR-1]]).

## Summary

A thread today is a card: a next step and a note, overwritten each time, with links to items. It should be a history: everything done
on it, in order, that can be skimmed in a line, opened in full, followed to other threads, and handed to a new agent. Work is captured
by code, tidied by a model, and explained by agents. What happened is kept apart from how it is grouped, so threads can split and
merge without losing anything. A trial on the website thread is in docs/review/43_threads/.

## The proposal

### What it must do (Zach, 27 Dec)

1. **Comprehensive:** nothing done is lost; reports, bug lists, charts, scripts and data are pinned where they were made.
2. **Easy to navigate:** one line first, detail on demand, by many routes.
3. **Automatic:** it keeps itself up while he works in his own way, without telling agents to pin things.
4. **Organic:** ideas and threads split, join, return and clash.
5. **For handing over:** a new agent can be given something and find out what has been worked on and why. This is a purpose of the
   records as a whole, not only of threads.

### Four parts

| Part | What it is | Changes? |
|---|---|---|
| **Entry** | one thing that happened: when, a type, one line, its text, its files, its commits, who | never edited; a correction is a new entry |
| **Group** | a run of entries under one summary; groups nest | redone at any time |
| **Thread** | the home of a piece of work: its entries, plus what is true now | grows; splits and joins are entries |
| **Idea** | a page for an idea across threads: noted, came up again, became, clashed | grows |

**One home, many links.** An entry lives on one thread and may link to anything: an item, a file, a run, a page, another entry.

**Now is separate from then.** The trial's clearest failure was telling what is still true. So each thread also has a generated *now*
view: what is in hand, what waits on whom, live decisions, open offers and questions. Asks and offers stay items, because they have
a state; an entry only records that they were opened, reworded or answered.

**Types are open.** Any word is allowed (`bug-sweep`, `mock`). One that keeps recurring can be given its own fields and view.

### Who does what

| | Does | Marked as |
|---|---|---|
| **Code**, on every push | one entry for each commit, placed by its trailer, else by files; files sorted into charts, scripts, data, reports; copies merged | placed by trailer, or inferred |
| **A model**, on a schedule | one-liners, groups, suggested links, "this resembles an idea noted in November", entries that look misplaced | machine-written, each linked to its source |
| **Agents** | why; which remark of Zach's is an idea for later | theirs |
| **Zach** | nothing required | |

- Capture runs on GitHub, since hooks do not load in every session.
- Scratch scripts and chart data are saved with the thread by default; large files go to storage with a link.
- The repository is public: transcripts and private pages are linked, never copied in.

### The guide layer (Zach, 27 Dec)

An outline like the website's (its phases, its turning points, its ideas) is worth storing, for agents to read first. It sits on top
of the records and is never part of them.

- **Kept apart and labelled:** its own folder, each page headed "machine-written, may be wrong". Nothing may cite it as evidence, and a
  decision, an ask or a rule never comes from it.
- **Every sentence names its entries,** so a reader can check it in one step. A guess is marked as one.
- **It knows when it is stale:** a page keeps the list of entries it was written from; new entries on the thread mark it behind, and only
  then is it rewritten.
- **Corrections last:** when Zach or an agent corrects a page, the correction is an entry, and later rewrites must keep to it.
- **Cheap models, in the background,** through `cybertron2/infra/llm.py` (`claude -p` on the subscription), whose usage stop reads the
  account's own five-hour and weekly figures. This work stops well below the level runs stop at, so it never takes a run's share.

### Catching an idea that returns

On each new thread, ask, deferral, offer or remark of Zach's:

1. **Shortlist by code:** the ten older later-items most alike in wording.
2. **A cheap model reads the ten** and answers: the same idea, builds on it, clashes with it, or unrelated, with the words that show it.
3. **A possible link is stored as `maybe`,** with its reason, on both ends. It shows in the thread's view as a possible link.
4. **It is settled in passing:** the agent on the thread is shown it at once ("this may be the idea noted on 12 Nov") and confirms or
   drops it. Dropped pairs are remembered, so they are not raised again.
5. **When a link is confirmed, the old note is updated by code:** "taken up by ...", so it no longer reads as untouched.

**First test, step 1 only (27 Dec):** ten known returns, matched by shared words with all ids removed, against 114 to 204 older items.
The right one was in the first four for 4, in the first ten for 8. The two missed (the society layer, the engine overhaul) had
changed vocabulary altogether; matching by meaning, or against each idea's whole history, is the next thing to try. Whether the model's
step rejects the other nine well was tested next.

**Second test, the model's step (27 Dec; docs/review/43_threads/model_tests/):** given all 74 older notes at once and no shortlist, a cheap
model gave 39 matches for 125 newer items: 32 right, 3 partly, 4 wrong, and none wrong at high confidence. With a middle model beside
it, all eight known returns were found and 22 right links had no direct record. So step 1 is dropped while the list is short; a middle
model checks the unsure ones. The outline test favours the middle model: the cheap one gets the order right but misses causes.

### Experiments, gaps and reasons (Zach, 27 Dec)

- **An experiment is a thing a thread holds** ([[LR-5 Experiments linked to threads|LR-5]]): the question and what prompted it, its runs, its charts and its reading, then the
  decisions that used it. The experiments table ([[DE-2 Runs stay in one flat list on the Hub. An experiments table kept in…|DE-2]]) already has the question and the runs; the thread adds what came before and after. It
  points to the entry on Hugging Face and copies nothing.
- **Gaps are said** ([[LR-6 Gaps flagged in the guide layer|LR-6]]). The guide layer lists what seems to have been run or built but is not stored: a commit, file or run that is named
  and cannot be found. It tells an agent "this may exist on some machine; ask before redoing it". Code finds most of these. The first
  look found 25 published runs whose engine commits are not on GitHub (engine_lines.md).
- **Unknown reasons are asked for** ([[LR-7 Reasons asked of Zach and kept as looking-back notes on earlier…|LR-7]]). A turning point with no recorded reason is marked "reason unknown", never guessed silently.
  These gather into a short batch for Zach. His answer is a **looking-back note**: dated both when it was said and what it is about, shown
  beside the old entries, changing none of them. The three rebuilt threads now carry his first six.
- **Ideas are marked when he says them** ([[LR-8 Ideas Zach is likely to come back to marked as such when he says…|LR-8]]), as "may come back". The returning-idea check reads that list first. It has a start: 198
  open later-items, of which 80 carry his own words; the rest are mostly engineering leftovers that he would not think of again.

### Where threads touch

Three larger threads rebuilt on 27 Dec turned out to be one story, and two of them had changed the same engine files on two branches with
nothing on one side naming the other. So:

- **A thread's page shows what it touched:** the threads that opened from it, stopped it, or changed the same files at the same time.
- **Code finds overlap,** since it needs no judgement: two unmerged branches changing the same files raise a possible clash on both
  threads.
- **A plan that is left is an entry:** when work departs from its written plan, the entry says so and why.

### The layers (27 Dec)

| Layer | Holds | Written by | Can it change? |
|---|---|---|---|
| 1. Sources | commits, run journals, documents, conversations | the work itself | never |
| 2. Entries | one dated event each: who, what kind, one line, a pointer to its source. Zach's words and later explanations are entries too, with the period they are about | code; agents add a note | only added to |
| 3. Things and links | threads, ideas, decisions, questions, runs, agents, and typed links between them, each with a reason and "confirmed" or "maybe" | agents confirm; models suggest | yes, and each change is itself an entry |
| 4. Shape | which entries make a phase, which threads sit in an area | a model, corrected by people | redone freely |
| 5. Readings | outlines, what is true now, warnings | a model | thrown away and rebuilt |

- **Each layer is made from those below it and cites them.** A sentence in a reading names its entries; an entry names its source.
- **A reading says which entries it had seen,** so the tool can say "nine entries newer than this outline".
- **A reading never becomes a fact by itself.** A person or agent confirms it, and the confirmation is an entry.
- **State is worked out, not typed.** Active means something happened lately; waiting means its question is still open; done is an entry.
  Typed state is why at least 23 of 76 unfinished threads are wrong today (docs/review/43_threads/outdated_threads.md).

### Tools that use the layers (27 Dec)

Searching by word uses none of the structure. These do:

| Tool | Answers |
|---|---|
| `open X`, with a depth | one line, outline, phases, entries, source: zoom in only where needed |
| `why X` | X is a line of code, a rule or a world's setting: back to the commit, the thread, the decision and Zach's words |
| `since` | what changed in what I care about since I last looked |
| `before X` | I am about to change X: the decisions that bind it, who else is on it, what was tried and failed |
| `trace X` | an idea wherever it turned up, "maybe" links marked |
| `asof X date` | what was believed then, for reading an old choice fairly |
| `gaps` | runs with no result, decisions never built, questions answered but still open, stale readings |
| `ask "..."` | a cheap model reads and answers in a few lines, with entries cited; the asking agent's own context stays small |
| `sql` | anything else: all of it in one local database file, rebuilt when needed, with full-text search |

- **Checked:** of 109 random lines of engine code, 91 come from a commit naming a record, 80 lead to a decision and 56 to Zach's words. The
  last two lean on a loose step (from a thread to up to three of its decisions), so read them as upper figures.
- **Weak spot:** links other than parent are few (81 "relates", 16 "replaces", 23 "waits on" over 575 decisions), so `before` and `trace` wait
  on the returning-idea matching.
- **Start with four:** `open`, `why`, `since`, `sql`. Agents forget tools they rarely need; the rest are added when their lack is felt.

### Reading it

- `thread [[W-28 The Cybertron 2 website|W-28]]`: groups, one line each; then one group; then one entry in full.
- `thread [[W-28 The Cybertron 2 website|W-28]] now`; `thread [[W-28 The Cybertron 2 website|W-28]] --type chart`; the same across all threads ("every chart, and where it is").
- `why <decision>`: what led to it. `idea <words>`: everywhere it came up.
- `handover [[W-28 The Cybertron 2 website|W-28]]`: now, the groups, live decisions, open questions, where the files are. It replaces `pack`.

### Order of work

1. Entries for all threads from git since 20 Nov (98% of commits on main name their thread), and the *now* view.
2. Capture on push; `handover`.
3. The model's pass: groups, links, ideas. Checked by hand on two threads before it runs alone.
4. Before 20 Nov, where 61% of commits name no thread or item: guessed, and marked so.

## Why

- Reports are committed under a thread but do not show on it: the bug sweep's five findings files are absent from [[W4-4 The engine bug register|W4-4]]'s view.
- In the trial's handover test, a new agent could say why the compare page was dropped from the rebuilt thread, and not from the
  records tool.
- Ideas return from other threads, and their notes are not updated when they do (ideas_that_came_back.md).

## Alternatives considered

- **Agents pin entries by hand.** Relies on remembering, which is what fails today. Kept only for the why.
- **A longer notes field.** The website's next step was rewritten 76 times in five days and once ran to about 4,400 words.
- **Threads as folders.** One home is right, but the links are a web, not a tree.
- **Only search over git.** Finds commits, not reasons, state or groups.

## Open questions

1. Where entries are kept: files in the repository, or rebuilt from git on demand with only groups and links stored (recommended:
   there is then nothing to fall out of step).
2. Whether chats are a source. Much of the why is only there, but they are private and long. Recommended: agents write the why at the
   commit; chats are not read.
3. What a wrong placement costs, and who notices. Recommended: inferred entries are marked, and moving one is a single call.
4. Whether ideas get pages of their own from the start, or grow out of the later-list.

## Affects

spec/process/how_we_work.md; tools/records.py (`pack`, `log`, `show`); the records skill; [[LR-3 A thread has no log of reports|LR-3]] (a log on each thread) is taken up here.

## History

- **27 Dec 2026:** written from a conversation with Zach, after a review of how the records tool is used. He described threads as "a
  file system / OS for the process of development over time". He added that it must be automated, then that ideas return and
  clash, then that it is for handing work to new agents. Trial built the same day.
- **27 Dec 2026:** the outline matched Zach's memory, and the ideas found were the ones he would have named. Added at his questions: the
  guide layer, and catching returning ideas, with a first test of the shortlist.
- **27 Dec 2026:** three messier threads rebuilt at Zach's ask; "Where threads touch" added from what they showed.
- **27 Dec 2026:** Zach confirmed the trigger guessed for the overhaul and gave the reasons for its pause, the fishing thread's and the
  benchmark branch's growth. Added: experiments, gaps, looking-back notes, marking ideas.
- **27 Dec 2026:** both model tests run; the shortlist by words dropped, and who writes what settled as a recommendation.
- **27 Dec 2026:** five layers named, state worked out from entries, and tools that use the structure, after Zach: "Is grep etc. really it".

## Sources

docs/review/43_threads/; thread_tracking.md; records_and_workflow.md; [[LR-3 A thread has no log of reports|LR-3]]; [[W-65 The records system|W-65]]; [[WR-1 Record-keeping to enforcement redesign|WR-1]].
