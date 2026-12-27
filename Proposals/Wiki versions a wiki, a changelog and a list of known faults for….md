---
id: docs/cybertron2/proposals/wiki_versions.md
kind: proposal
updated: "2026-12-27"
---
# Wiki versions: a wiki, a changelog and a list of known faults for each benchmark version

*proposal · partly accepted: DE-6 · `docs/cybertron2/proposals/wiki_versions.md`*

> a wiki for each benchmark version, with a changelog, its runs and its known faults


**Status:** partly accepted: [[DE-6 One numbering for benchmarks and engines. A benchmark is numbered 0.x…|DE-6]], the numbering (27 Dec 2026); the rest in discussion. The wiki for Society Eval 0.1 is in the mock, with its changes, faults and runs. Nothing is built in
the site.

**Owner:** site. The version tags are `engine_lines.md`'s (arch, bench); the fault list is 37.4's (`bugs.md`).

## Summary

Each set of rules that published runs were played on gets its own copy of the wiki, frozen with it. A later release adds a new wiki and a changelog. Each version lists the
runs played on it and its known faults, so a reader of a run can see which rules it was played under and what may have distorted it.

## The proposal

| Part of a version | Made by | Changes after release |
|---|---|---|
| Lists (acts, crafts, goods, buildings) | a script, from that version's engine tables | never |
| Explanation pages | an agent, before the release, each claim tied to a line of code | corrections only |
| Changelog: numbers | a script, comparing the two versions' tables | never |
| Changelog: behaviour | an agent, from the engine versions log | corrections only |
| Faults resolved | the bug register | never |
| Known faults | the bug register, each with the versions it stands in | **grows**, as faults in old versions are still being found |
| Runs and experiments | the published catalogue (every run records its engine) | grows |

- **Updating a page:** only the claims whose cited code changed between the two versions are read again.
- **A fault carries:** the versions it stands in, checked in each version's code and not assumed from the date it was found; what it may distort;
  and how often it struck, where measured.
- **A run's page** links to its version's wiki and shows the faults that stand in that version.
- **Between benchmark releases** no wiki is made: the engine changes too often for a page a change.

## What stands today (measured 27 Dec)

- Society Eval 0.1 spans **two** engines, by the hash of every engine file each run recorded: 00c8cb9b for Worlds 1 and 3 (00c8cb9b and
  008566eb hold the same engine files) and 1c7681be for World 2. Some later runs add only who plays a household's head and a crash fix.
- The wiki calls them **0.1.0** (00c8cb9b, Worlds 1 and 3) and **0.1.1** (1c7681be, World 2); pages in `docs/review/44_wiki_check/v0.1.0/` and
  `v0.1.1/`. These are the wiki's public numbers, **not** the engine version log's, where v0.1.1 is another engine: 0.1.0 here is the log's
  v0.0 and v0.1, and 0.1.1 here is its v0.2.2 (v0.2.1 for Wealdmarch runs 4 and 5).
- Of 40 faults listed, 33 stand in both engines and 7 only in the engine of Worlds 1 and 3 (one, childhood memories, treats
  models differently: only Haiku models are shown them).

## Open questions

None.

Answered: the numbering ([[DE-6 One numbering for benchmarks and engines. A benchmark is numbered 0.x…|DE-6]]): benchmark 0.x includes only engines 0.x.y, every world of a benchmark wholly on one engine.

Answered: the first is made for 0.1 (Zach, 27 Dec: "Yes, make the 0.1 wiki now").

## Affects

[[LE-4 A Wiki tab on the website beside Experiments, Models, Worlds and Runs|LE-4]], [[L-129 A wiki of the world's rules, generated from the development process…|L-129]], [[LR-9 Engine lines|LR-9]], W-223, [[W4-4 The engine bug register|W4-4]].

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

## Sources

Zach, 27 Dec: "if I have set versions for the different benchmark runs, we could have different versions for the wiki ... could have past
version wikis, a changelog for what changed since the previous version, and then each version could maybe also list which experiments /
runs ran under it / have a list of known bugs".
