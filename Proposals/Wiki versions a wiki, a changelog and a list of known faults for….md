---
id: docs/cybertron2/proposals/wiki_versions.md
kind: proposal
updated: "2026-12-27"
---
# Wiki versions: a wiki, a changelog and a list of known faults for each benchmark version

*proposal · discussion · `docs/cybertron2/proposals/wiki_versions.md`*

> a wiki for each benchmark version, with a changelog, its runs and its known faults


**Status:** discussion (27 Dec 2026). A first wiki, of one version, is in the Society Eval mock. Nothing else is built.

**Owner:** site. The version tags are `engine_lines.md`'s (arch, bench); the fault list is 37.4's (`bugs.md`).

## Summary

Each benchmark release gets its own copy of the wiki, frozen with it. A later release adds a new wiki and a changelog. Each version lists the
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

- Society Eval 0.1 spans three engines, one a world: v0.0 (the Scattering), v0.1 (Fallowmere) and v0.2.x (Wealdmarch). One wiki can cover
  them, with a note where a world differs.
- Between v0.0 (00c8cb9b) and v0.2.2 (1c7681be), nine crafts, two goods and a few physics settings differ in number, and one way of
  working is added; so a tables changelog is short and can be made by script.
- The first wiki in the mock was written from `main` (5542d5a4, 24 Dec), **not** from those engines. Its pages must be checked against
  them before it can be called 0.1's.

## Open questions

1. One wiki for each benchmark release (recommended), or one for each engine version.
2. Whether the first is made for 0.1, the version the published results come from (recommended), or waits for 0.2.

## Affects

[[LE-4 A Wiki tab on the website beside Experiments, Models, Worlds and Runs|LE-4]], [[L-129 A wiki of the world's rules, generated from the development process…|L-129]], [[LR-9 Engine lines|LR-9]], W-223, [[W4-4 The engine bug register|W4-4]].

## History

- **27 Dec 2026:** written from Zach's description, after the first wiki was put in the mock.

## Sources

Zach, 27 Dec: "if I have set versions for the different benchmark runs, we could have different versions for the wiki ... could have past
version wikis, a changelog for what changed since the previous version, and then each version could maybe also list which experiments /
runs ran under it / have a list of known bugs".
