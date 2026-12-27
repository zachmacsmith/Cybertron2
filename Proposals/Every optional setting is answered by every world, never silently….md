---
id: docs/cybertron2/proposals/settings_answered.md
kind: proposal
updated: "2026-12-27"
---
# Every optional setting is answered by every world, never silently left off

*proposal · accepted: DR-6, DR-7, DR-8 · `docs/cybertron2/proposals/settings_answered.md`*

> every optional setting answered by every world, and counted; none silently off


**Status:** accepted: [[DR-6 Every optional setting of the engine is counted and flagged|DR-6]], [[DR-7 A new feature is on by default in every new world|DR-7]], [[DR-8 The engine keeps one list of every optional setting, and a switch not…|DR-8]] (27 Dec 2026). Nothing built. **Owner:** critic; builder [[WR-5 Building the records and agents tooling|WR-5]]'s session. **Thread:** [[WR-6 Every optional setting answered by every world, and counted|WR-6]].

## Summary

A feature is built, its switch is off unless a world names it, and later worlds do not name it. Nobody decides to leave it out and nothing says so. A world should have to answer every switch, and a run should say what it was played without.

## What was found (27 Dec)

The design for the single-model worlds listed the climate as a thing to vary and gave setting `climate:` by hand as the stopgap (monoculture_worlds.md, G2); the later worlds do not have it.

Read from the world files on `main` (47 worlds) and on the bench's branch (253, many of them variants of one world), with `docs/review/42_enforcement/settings_audit.py`.

- **The varied weather (`climate:`, [[D4-109 The weather scheduler|D4-109]]) is off in all 66 worlds of the four recent families** (the m1 and m5 single-model worlds, Narrowdale, Wealdmarch, the craft wording test). They get the older weather: one draw a day for the whole region, no eras, no differences between places. World 0, Eelmouth and the river and lake worlds have it on. No reason was found written down; whether it was chosen is not known.
- Livelihoods (`skills`), the newer learning rules (`learning: record`) and the newer standing instructions (`prompt: core`) are each on in 96 of the 253. The older worlds (Eelmouth, river, lake) are without all three.
- `memory_at_evening` is on nowhere, by a recorded decision ([[D4-80 The memory is asked in its own call after the night, not at the…|D4-80]]): the case that is fine.
- The code itself says "a world without the setting keeps the old one", so old worlds replay. That reason ended with [[DR-1 Substitute, don't layer|DR-1]] (old runs replay at their own commit).

Limits: this counts files, not runs, and finds settings by how the code reads them, so a few may be missed.

## The proposal

1. **One list of settings**, each with what it does, since when, its thread and what a world loses without it. A new switch not on the list fails the checks.
2. **A world answers each one:** on, or off with a reason. A world that leaves one out does not load, and the message names it. A name the engine does not know is refused too, so a misspelt setting is not lost.
3. **On by default for new worlds.** The generator writes every setting on; turning one off is what takes the reason. ([[DR-7 A new feature is on by default in every new world|DR-7]].) A comparison already under way keeps the settings it began with (critic's reading, said to Zach with the question).
4. **Said where it is seen:** before a run starts, in its record and on its page: "played without: varied weather (reason)".
5. **Counted:** how many worlds and how many runs use each setting; one that no recent world uses is flagged on its thread, in the weekly sweep.
6. **Fewer switches.** Where a new version replaces an old one, the old one goes ([[DR-1 Substitute, don't layer|DR-1]]) and the switch with it. A switch stays only for something a world may really lack, or a comparison being run.

Old world files get their present answers written in once by a script, marked "never chosen", so nothing changes for them and the list of unchosen ones is itself the work left.

## Alternatives considered

- **Only a report.** Cheaper, but it is one more thing to read; the silence is at the moment a world is made, so that is where it should be stopped.
- **On by default with no answer needed.** Then a feature switched on in the middle of a comparison changes it silently: the same fault the other way round.

## Affects

`engine/packs.py`, each `on(w)`, the world loader, the generator, `run.py`'s start checks, the overhaul's feature manifests (which should carry this list), the run record.

## History

- 27 Dec 2026: accepted in part: [[DR-8 The engine keeps one list of every optional setting, and a switch not…|DR-8]] (The engine keeps one list of every optional setting, and a switch not on it fail).
- 27 Dec 2026: accepted in part: [[DR-7 A new feature is on by default in every new world|DR-7]] (A new feature is on by default in every new world; turning one off is what needs).
- 27 Dec 2026: accepted in part: [[DR-6 Every optional setting of the engine is counted and flagged|DR-6]] (Every optional setting of the engine is counted and flagged: a world that leaves).
- 27 Dec 2026: written at Zach's word: "I feel like I keep building things and then agents make the default for it to be off and then worlds just silently don't implement it."
- 27 Dec 2026: accepted by Zach: "I agree with your 1-5, all are good. New features on by default in every new world." New worlds have the varied weather on by the same rule ([[QR-10 Whether the next worlds have the varied weather on|QR-10]]).
