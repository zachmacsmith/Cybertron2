---
id: docs/cybertron2/proposals/capability_driven_development.md
kind: proposal
updated: "2026-12-27"
---
# Capability-driven development: a card for every mechanic, a pipeline to admit it, a regression suite

*proposal · discussion · `docs/cybertron2/proposals/capability_driven_development.md`*

> a card for every mechanic before code (capability, gate, interdependence, measurement and ladder probe, kill criterion, cost); no new mechanics while the existing ones go unused; an admission pipeline, an automatic economy audit and a Haiku regression suite; from the capability audit (38.80)


**Status:** discussion (21 Dec 2026). Nothing decided, nothing built.

**Owner:** 37.4 (drafted). It touches every session that builds content (37.2, arch, c2viz, bench, builder, critic), and the
records tool ([[W-65 The records system|W-65]]).

**Thread:** every mechanic and proposed extension audited against capability-driven design ([[W4-2 Every engine mechanic and every proposed extension audited against…|W4-2]]). The audit is
docs/review/38_space_engine/80_capability_audit/README.md.

## Summary

Zach brought this way of working on 21 Dec: start from the capability, design the gate, then build the mechanic; no new
mechanics while models are not using the existing ones; a card for every mechanic before code; a fixed admission pipeline; a cheap
regression suite on every engine change; and supply chains only where their stages are split across households.

The audit against it (38.80) found:
- the benchmark tests seasonal planning well;
- it does not test exchange, collective action or restraint, because nothing in the engine or the worlds makes a household need
  another;
- one mechanic dominates (the weir), and the social mechanics go unused;
- the interface demonstrably changes behaviour.

This proposal turns the ideology into a standing process for cybertron2.

## The proposal

1. **The rule for now.** No new mechanic, good or craft is built until the existing ones are used. The trigger for adding a harder
   gate is saturation: top models reliably pass the current gates in a world. This replaces the stability freeze on new content
   (stable_engine_for_runs.md §1) with a capability rule.
2. **A card for every mechanic, before code,** as a new item kind in the records (`records new K`). Its fields:
   - the target capability, from the list C1 to C10 (38.80, the brief). "None, realism" means it waits.
   - the gate: the population or food ceiling without it and with it, from the capacity model or a bot.
   - interdependence: which households, places or skills it makes depend on each other. A chain whose stages a single household
     completes is admitted only as a planning test (C1).
   - measurement: the event or metric that shows good use, and the ladder probe (knows / does when told / does unprompted).
   - prediction and kill criterion: what strong and weak models will do, and the result that removes or redesigns the mechanic.
     Kill criteria rest on use rates and gate events, never on small differences in person-days.
   - cost: prompt words, new acts, tokens per run.
   - **kind:** a mechanic, or a **floor** (gathering, the hearth, seasons). A floor is judged only on staying a floor.

   The records check refuses a build commit (`--type build`) that adds an act or a technique without a card it names. The existing
   mechanics are backfilled from 38.80's tables.
3. **The admission pipeline:**
   1. **Unit:** a bot plays the mechanic in a tutorial world and must reach its predicted yield and gate (free). An Opus run with
      instructions is needed only where the question is the interface.
   2. **Isolation:** a seeded-knowledge world, Haiku and a strong model. Does the gate behave as the card predicted?
   3. **Integration:** the full world, Haiku, 3 seeds; no other measure moves outside its range.
   4. **Economy audit,** automatic, on every run: food by source, return per unit of work, refusals by kind and their repeats, seed
      turned under, the insularity index (the share of gives, offers, lessons, partnerships and words that cross households),
      commons pressure, losses by source.
   5. **Admission:** an engine version tag, the card marked admitted, and the mechanic added to the benchmark world suite.
4. **The regression suite.** The Scattering and Narrowdale, Haiku, 3 fixed seeds each, about $16 to $20 an engine version. It is
   compared on the audit's measures against the previous version, on every engine change that alters behaviour; the bot-played CI
   worlds cover the rest for free. The suite is an exception to "never an all-Haiku society", to be written into
   docs/scenario_design.md.
5. **Tests that judge the agents are owned, not written by the builders.**
   - Zach approves each card and its kill criterion.
   - The tests are written from the card by a session other than the one building it (the critic), or are bots.
   - They live in a protected directory, with CODEOWNERS and branch protection on main.
6. **For the writeup:** the cards and the pipeline are the method. The benchmark is built against measurement goals, not
   accumulated features.

## Why

The audit's evidence (38.80 §1):
- food from other households was 0.00 to 0.07 meals a person-night;
- 11 of 3,010 utterances crossed between peoples;
- the weir gave 14% of all food from two seeded weirs, and none was ever built;
- hunting drives: 0 done of 27 planned;
- the prompt is about 6,100 words, and 57 of 99 making crafts show no description;
- a wording change alone moved a household's store from 19 grain to 91;
- 68% of seed was ploughed under before anyone measured it.

Each of these was found by hand after a run, and some only weeks later. The card and the audit make them visible before or at the
first run.

## Alternatives considered

- **Keep building for realism and audit after.** The current practice. It produced most of the 23 FREEZE rows and the dead chains,
  and it leaves the interface confound unresolved.
- **Freeze everything and build only measurement.** This loses the fixes that make the designed dependences real (the weir as a
  crew work, the mill's dependence, copper across households), which need small rule changes, not new mechanics.
- **Opus tutorial worlds as the unit test for every mechanic.** Clean, but about $2.50 a mechanic and a run, where a bot gives yield
  and gate for free. Kept for the interface question only.

## Open questions (for Zach)

1. Adopt the process (cards, pipeline, regression suite) as a rule in how_we_work.md, in your words?
2. The capability list: are C1 to C10 the right list for the writeup, and is "interface coping" kept out of it?
3. The all-Haiku exception for regression worlds: yes?
4. Owned tests: branch protection and CODEOWNERS on GitHub (only you can set them); the critic as the session that writes tests from
   cards?
5. The freeze list (38.80 sections A to C, about 23 mechanics): freeze them out of the prompt now, in one versioned change, with the
   suite re-baselined?

## Affects

tools/records.py (a card kind, a check on build commits); a new tools/audit.py and tools/probe.py; CI (the audit on bot runs); a
suite definition and a regress tool; docs/scenario_design.md (the all-Haiku exception); how_we_work.md; every content thread's
next step ([[W-76 The timber economy|W-76]], [[W-88 The coast and the sea|W-88]] to [[W-95 Stone and quarrying|W-95]] wait for cards).

## History

- 21 Dec 2026: drafted by 37.4 after the capability audit (38.80), from Zach's statement of the approach that day.
- 27 Dec 2026: where the parts live is now proposed in [test_infrastructure.md](test_infrastructure.md) ([[W4-5 How the engine's checks, their worlds, documents and results are…|W4-5]]). It would change item 2: a
  card is a file beside the mechanic's code, not a record kind, so CI can read it. Open with that proposal ([[Q4-4 Whether to adopt one structure for the engine's checks, their worlds…|Q4-4]]).

## Sources

docs/review/38_space_engine/80_capability_audit/ (README and sections A to E); the benchmark session's analyses on
`claude/fervent-carson-601q18` (docs/review/39_monoculture/, 40_bicultural/); proposals/monoculture_worlds.md §1 and §9;
proposals/stable_engine_for_runs.md; proposals/dependence_ladder.md.
