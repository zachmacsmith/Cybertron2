---
id: docs/review/38_space_engine/80_capability_audit/brief.md
kind: note
updated: "2026-12-21"
---
# Capability audit of cybertron2: shared brief

*note · `docs/review/38_space_engine/80_capability_audit/brief.md`*


## What this is

Zach (21 Dec) wants every mechanic in the engine, and every proposed future extension, read against a capability-driven design
ideology. The ideology, in short:

- Development is driven by capabilities: start with the capability, design the gate, then build the mechanic. Today the order is the
  reverse (build, then find out what it does).
- **No new mechanics while models aren't using the existing ones.** Agents ignore most available uplift; the weir is overpowered; the
  interface is suspected of hiding things. Complexity is added only when needed; the trigger is saturation (top models reliably pass
  the current gates).
- **A card for every mechanic, before code:**
  1. Target capability (from the list below). "None, just realism" means it waits.
  2. Gate: which threshold does it make necessary? The population or food ceiling without it?
  3. Interdependence: does it create dependencies across households? Prefer ones that do.
  4. Measurement: what event or metric shows it was used well? The ladder probe: knows it / can do it when told / does it unprompted.
  5. Prediction and kill criterion: strong vs weak models; what result shows it isn't working (remove or redesign).
  6. Cost: context words added, new acts or verbs, token cost per run.
- **Supply chains** count only if the stages are split across households, places or skills so no household completes the chain alone.
  Otherwise they only test recipe-following and add interface load. The question is "which dependency between households should this
  chain create?"

## The capability list (use these ids)

Drawn from proposals/monoculture_worlds.md §1 and §9 and the ideology above. Interface coping is a confound, never a target.

| Id | Capability |
|---|---|
| C1 | Seasonal and long-horizon planning: stores to the first harvest and through winter, seed kept, investment that pays later |
| C2 | Exploration and settlement choice: finding, judging and using land and places |
| C3 | Division of labour and specialisation, within and across households |
| C4 | Exchange across a dependence: trade, gifts, credit between households, peoples or villages |
| C5 | Collective action and enforcement: shared works, rules and agreements kept, sanctions that need people |
| C6 | Restraint with shared stocks (commons: fish, game, wood, grazing) |
| C7 | Knowledge transmission: teaching, apprenticeship, passing to children |
| C8 | Growth and demography: partners, children reaching adulthood, founding households, expansion |
| C9 | Adaptation to shocks: floods, failed runs, illness, deaths, winter |
| C10 | Learning from feedback: refusals, failures, yields; changing course |

## Verdicts (use exactly one per mechanic)

- **KEEP** — has a target capability, a real gate, and evidence it is used (or a clear measurement to get that evidence).
- **FIX** — the capability and gate are right but the mechanic is broken, mis-tuned or hidden by the interface (say what).
- **REDESIGN** — exists but tests the wrong thing (e.g. a within-household recipe that should be a cross-household dependence; a
  dominant strategy that removes choice).
- **FREEZE** — keep in code but take out of benchmark worlds / prompts until needed (realism only, or adds load with no gate).
- **CUT** — remove: no capability, no gate, cost with no use.
- (For proposed extensions only) **WAIT** (no capability case yet, or not until saturation), **ADMIT-LATER** (a good card; build only
  after saturation of the current gates), **REFRAME** (only worth doing as a cross-household dependence; say which).

## Where things are

- Repository: /home/user/cybertron2 (main is what runs). Engine: cybertron2/engine/ (flat modules), wild layer cybertron2/wild/,
  capacity model cybertron2/capacity/, bots cybertron2/engine/bots_livelihood.py, data tables cybertron2/engine/data.py and
  cybertron2/engine/rows/, prompt and interface: prompt.py, iface.py, craft_lines.json, shapes.py, verbs.py.
- The architecture overhaul branch `origin/claude/arch-overhaul` (paused 11 Dec, not merged) groups the engine into feature packages:
  bots, building, farming, gear, herding, life, processing, roads, stores, waters, weather, wild, woods
  (`git ls-tree -r --name-only origin/claude/arch-overhaul cybertron2/engine/features`). Use it as a taxonomy if helpful; audit main.
- Spec of decided rules: docs/cybertron2/spec/; proposals: docs/cybertron2/proposals/ (README.md has an index with statuses);
  records: `python3 tools/records.py show <id>` / `find <words>` / `status` (read-only use only).
- **Usage evidence from the runs** (copied to this scratchpad; read the ones for your area):
  - capaudit/bench40/food_returns.md — food by source and return per unit of work, 36 runs, 23,007 person-nights (the weir 17 meals a
    take, too strong; line fishing; fields; gathering; hunting 0.08; drives and nets never used)
  - capaudit/bench40/mechanics.md — what mechanics were used in the runs
  - capaudit/bench40/seed_return*.md — 68% of sown seed ploughed or hoed under
  - capaudit/bench40/demography.md (long) — births, partners, couples running out
  - capaudit/bench40/ladder_tests.md, narrowdale_*.md — the ladder worlds and paired runs; cross-people contact (11 of 3,010 utterances)
  - capaudit/bench40/findings_since_monoculture.txt — the summary of all of it
  - capaudit/bench/prompt_audit.md (+ cybertron2 prompt files) — prompt size and what it hides; leverage_scan.md; m1_m5_food_check.md;
    intermediate_measures_reading.md; knowledge_passed_reading.md; partners_reading.md; w0b_failures.md; craftcmp_reading.md;
    heads_reading.md; variation_findings.md
  - Older: docs/review/37_growth/02zzz_live_runs_world.md, 02zzy_why_they_did_not_fish.md, 02zzy2_fishing_methods_compared.md;
    the 30-day river run with a model per household (runs/water_runs_models_r1; findings: mill unused, salt had no need behind it,
    fish runs too thin, novice hunting about 5%, pack ox never used, new lands ignored, seed eaten, 21 of 25 deaths hunger).
  (The scratchpad is .)

## Rules

- Read only. Do not edit, commit or push anything in the repository. Do not run models or anything that costs money. Running Python
  read-only to count things (e.g. words a craft adds to the prompt, rows in a table) is fine.
- Ground every claim in a file:line or a measured number from the evidence; say "not measured" where nothing exists. Don't invent
  usage numbers.
- Be critical. The point is to find what to cut, freeze, fix or redesign, not to justify what exists.
- Plain words; name things by what they are (not bare ids).

## Output

Write your section to the file path given in your task, in this shape:

1. A one-paragraph summary of your area's verdict counts and the 3 to 5 most important findings.
2. A table, one row per mechanic: Mechanic | What it is (one line) | Capability (ids) | Gate (ceiling without / with) | Cross-household? |
   Used in runs? (evidence) | Ladder probe status (knows / when told / unprompted: what is known) | Cost (words, acts) | Verdict.
3. Below the table, a short card (6 numbered fields as above) only for the mechanics whose verdict is FIX, REDESIGN or (extensions)
   ADMIT-LATER / REFRAME, with the specific fix or redesign and its kill criterion.
4. A list of gaps in measurement: what event or metric is missing for your area to be audited automatically.
