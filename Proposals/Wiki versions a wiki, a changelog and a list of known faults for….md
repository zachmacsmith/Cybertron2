---
id: docs/cybertron2/proposals/wiki_versions.md
kind: proposal
updated: "2026-12-27"
---
# Wiki versions: a wiki, a changelog and a list of known faults for each benchmark version

*proposal · partly accepted: DE-6 · `docs/cybertron2/proposals/wiki_versions.md`*

> a wiki for each benchmark version, with a changelog, its runs and its known faults


**Status:** partly accepted: [[DE-6 One numbering for benchmarks and engines. A benchmark is numbered 0.x…|DE-6]] (the numbering), [[DR-5 Every bug has an identifier and says which engine version it was…|DR-5]] (changes and bugs as entries); the version registry and the scripts are built as scoped in `bug_register.md` §7 (Zach,
27 Dec: "Hand it over"), on site's branch, not on `main`. Nothing is built in the site or put on Hugging Face.

**Owner:** site. The version tags are `engine_lines.md`'s (arch, bench); the fault list is 37.4's (`bugs.md`).

## Summary

Each set of rules that published runs were played on gets its own copy of the wiki, frozen with it. A later release adds a new wiki and a changelog. Each version lists the
runs played on it and its known faults, so a reader of a run can see which rules it was played under and what may have distorted it.

## The proposal

Zach, 27 Dec: these parts "should be reading from some sort of shared registries". The wiki keeps no facts of its own. It is put together from
three registries and one folder of pages.

| Shown in the wiki | Read from | Kept by |
|---|---|---|
| Version, dates, worlds, changelog | **the version registry**: one file an engine version | whoever changes the engine |
| Known faults, faults fixed | **the bug register** ([[DR-3 The bug register is a set of formatted entries that tools can search…|DR-3]]) | whoever finds or fixes a bug |
| Runs and experiments | the run catalogue and experiments table ([[DE-1 A run is stored and published in three layers|DE-1]], [[DE-2 Runs stay in one flat list on the Hub. An experiments table kept in…|DE-2]]) | publishing a run |
| Lists (acts, crafts, goods, buildings) | the engine's own tables at that version | a script |
| Explanation pages | `docs/cybertron2/wiki/<version>/`, each section tied to the code it rests on | an agent, at a release |

### 1. The version registry (built)

`docs/cybertron2/engine_versions/`: one file a version (its README lists the fields), in place of the prose log on the benchmark's branch. A run is matched by the hashes of the
engine files it recorded. A changelog line is a **change entry** (`bug_register.md` §2), not a line in a shared `next.yaml`; until the records have that kind, 0.1.1's
37 stand in `changes/0.1.1.yaml` in the entries' own fields. One field is added there, `touches`: the tables and functions a change altered.

### 2. What the bug register needs for this (for [[DR-3 The bug register is a set of formatted entries that tools can search…|DR-3]]'s form)

- **Stands in:** yes, no or not checked, for each version, with the line of code read. "Fixed in" alone is not enough: an old bug found today must be
  checked in every version that has published runs.
- **For readers:** a plain title, what happens, and what to be careful about when reading results. Engineers' text stays separate.
- **Only for some models:** yes or no.

### 3. What happens at a release (built, `tools/engine_versions.py`, `tools/wiki.py`)

1. **By script:** the version's file is written from its commit, and the two engines are compared, every table value and every function. A changed value that no
   change names fails the check. A changed function that none names is listed.
2. **By script:** its lists are made from its engine. The last version's pages are carried over, with the sections whose code changed listed in `to_check.yaml`.
3. **By an agent:** those sections are read again and put right. **The release does not wait for them:** the site is told which are not checked.
   - **Who:** the agent that changes the engine writes the change's line, in the same pull request. The pages are written at a release by another agent, not by each builder: pages
     written piece by piece drift, and one release holds many builders' work.
   - **From what:** the code at that version decides. The changes, with their commits and decisions, say where to look and why. The spec and the records are not enough: they say what was
     decided, and the engine differed from them in places (`docs/review/44_wiki_check/spec_v_code.md`).
   - **Checked** by an agent that did not write it, reading each claim against the code, as was done for 0.1.
   - **Woken** (proposed, not set up): by a scheduled Claude task that starts on the GitHub release the workflow makes. It runs on the subscription, with no API key, in a new
     session of its own; it works on a `claude/` branch and opens a pull request. If the version has no `to_check.yaml` it stops at once. Not tried: whether a release made by a
     workflow starts one. A queue that any agent's next commit reads was the other idea: it waits for someone to commit, and puts the work on an agent with its mind on something else.
     It is worth having only as a reminder: the brief says a version has sections not checked.
4. When the file lands on `main`, a workflow checks it and makes the release and its tag (sessions cannot push tags, [[Q-110 The engine-runs-1 tag could not be pushed|Q-110]]).
5. The version's wiki is put on the Hub beside the run catalogue, at Zach's word.

**Tried on 0.1.0 to 0.1.1:** 82 of about 18,000 values and 61 functions differ, and each is now named. It found nine small changes the hand-made changelog had left out. All 11
sections whose rules changed were listed for reading, among 33 of 64. Not a blind test: the map of sections to code was written knowing what had changed.

### 4. Old versions stay side by side, not only in git history

- One folder a version in the repository, one file a version on the Hub. The site must open any of them, and an old one still changes: faults go on being
  found in it and runs added. A version is about 130 KB.
- **Pages and lists are frozen** at release, corrections apart. **Faults and runs are not copied into the folder:** they are read afresh each time the
  file is made, so a bug found next year shows in 0.1.0 by itself.
- Made again when the bug register or the run catalogue changes, by the same workflow.

### 5. How a run finds its version (built, Zach 27 Dec: "add that"; not yet run on the Hub)

- **The version is worked out when the run catalogue is made, not typed by the run.** Every published run already holds a hash of each of its engine's files. The publishing script matches them
  to the registry and writes `engine.version` on the run's line in `charts/catalog.json` (`cybertron2/infra/versions.py`), each time the catalogue is written.
  `python -m cybertron2.engine tables --versions` does it for every run already there. Tried on all 183 without uploading: 41 on 0.1.0, 17 on 0.1.1, 125 on none. No run's own files change, so every old run gets its version at once.
- **A run's own number is not trusted:** 19 runs of 20 days or more say 0.1.2, 0.2.1 or 0.2.2 in the old log's numbering (27 Dec).
- **A run on no numbered version** says so, with its commit, and has no wiki link. Of 96 published runs of 20 days or more, 51 match 0.1.0 or 0.1.1; 45 are on 25 other states of the engine,
  mostly tests. No versions are made for those.
- The site then links a run to `wiki/<version>`, and the wiki lists its runs from the catalogue alone.
- Later: a run meant for a benchmark is refused at its start if its engine is not a numbered version (`engine_lines.md`).

### What stays by hand

The explanation pages, the words of each change and fault, and what each section rests on (`sources.yaml`). The hunting chances, said here before to be out of a
script's reach, are in tables and are found.

## What stands today (measured 27 Dec)

- Society Eval 0.1 spans **two** engines, by the hash of every engine file each run recorded: 00c8cb9b for Worlds 1 and 3 (00c8cb9b and
  008566eb hold the same engine files) and 1c7681be for World 2. Some later runs add only who plays a household's head and a crash fix.
- The wiki calls them **0.1.0** (00c8cb9b, Worlds 1 and 3) and **0.1.1** (1c7681be, World 2); pages in `docs/cybertron2/wiki/`. These are the wiki's public numbers, **not** the engine version log's, where v0.1.1 is another engine: 0.1.0 here is the log's
  v0.0 and v0.1, and 0.1.1 here is its v0.2.2 (v0.2.1 for Wealdmarch runs 4 and 5).
- Of 40 faults listed, 33 stand in both engines and 7 only in the engine of Worlds 1 and 3 (one, childhood memories, treats
  models differently: only Haiku models are shown them).

## Open questions

1. When the code goes to `main` (Zach). The tags are made only then.
2. Whether the scheduled task that writes the pages is set up (Zach adds it on the web: a session can only make ones that run by the clock).
3. Putting the wiki files, and the versions in the run catalogue, on the Hub needs Zach's go-ahead.

Answered: the numbering ([[DE-6 One numbering for benchmarks and engines. A benchmark is numbered 0.x…|DE-6]]): benchmark 0.x includes only engines 0.x.y, every world of a benchmark wholly on one engine.
Answered: the first is made for 0.1 (Zach, 27 Dec: "Yes, make the 0.1 wiki now").

## Affects

[[LE-4 A Wiki tab on the website beside Experiments, Models, Worlds and Runs|LE-4]], [[L-129 A wiki of the world's rules, generated from the development process…|L-129]], [[LR-9 Engine lines|LR-9]], [[W-223 Engine versions and a running log of every engine change and why, on…|W-223]], [[W4-4 The engine bug register|W4-4]], [[DR-3 The bug register is a set of formatted entries that tools can search…|DR-3]] (three fields), [[Q-110 The engine-runs-1 tag could not be pushed|Q-110]].

## History

- 27 Dec 2026: accepted in part: [[DE-6 One numbering for benchmarks and engines. A benchmark is numbered 0.x…|DE-6]] (One numbering for benchmarks and engines. A benchmark is numbered 0.x and includ).
- **27 Dec 2026:** written from Zach's description, after the first wiki was put in the mock.
- **27 Dec 2026, later:** Zach: "I imagine I would have future sets. Yes, make the 0.1 wiki now". Built in the mock: one data file a version, a
  picker that appears with a second version, addresses that name the version, and a link from each run to its own version's rules and faults.
- **27 Dec 2026, later:** at Zach's suggestion the left column holds content only; the version, changelog, known faults and runs moved to
  one row at the top right. No right column: it would narrow the lists for three links.
- **27 Dec 2026, later:** Zach: the version on its own row above the other three, paged like search results. Built: every version shown up to
  five, then five at a time with a step back and forward at fixed places.
- **27 Dec 2026, later:** Zach: "Shouldn't we just separate version 0.1 into 0.1 and 0.1.1 for the world 2 version?" Done: one version for
  each set of rules, no notes on where a world differs, and a real changelog (16 numbers, 5 rules, 7 faults fixed).
- **27 Dec 2026, later:** Zach accepted one numbering for benchmarks and engines ([[DE-6 One numbering for benchmarks and engines. A benchmark is numbered 0.x…|DE-6]]). The first version in the mock is now 0.1.0.
- **27 Dec 2026, later:** rewritten round shared registries, at Zach's word: a version registry, the bug register, the run catalogue; a wiki made at each
  release; old versions side by side. Not yet decided.
- **27 Dec 2026, later:** the registry, the comparison, the release and the wiki script built. Brought into line with [[DR-5 Every bug has an identifier and says which engine version it was…|DR-5]]: changes are entries, and a release does
  not wait for its pages. The mock's wiki is now made by the script.
- **27 Dec 2026, later:** §5 added at Zach's question: how each run on Hugging Face finds its version.
- **27 Dec 2026, later:** §5 built. §3: how the page writer is woken, at Zach's question.

## Sources

Zach, 27 Dec: "if I have set versions for the different benchmark runs, we could have different versions for the wiki ... could have past
version wikis, a changelog for what changed since the previous version, and then each version could maybe also list which experiments /
runs ran under it / have a list of known bugs".
