---
id: docs/cybertron2/spec/record/exchange.md
kind: spec
updated: "2027-01-01"
---
# Export, publish, import

*spec · `docs/cybertron2/spec/record/exchange.md` · area [[record - exchange|record/exchange]]*

> A run exports to Parquet as two kinds of table: - journal tables, which lose nothing; - view tables, for analysis and the site.


## Summary

A run exports to Parquet as two kinds of table:
- journal tables, which lose nothing;
- view tables, for analysis and the site.

Publishing uploads both. Importing turns published journal tables back into a local run that can be replayed, viewed, forked and
continued from any committed step.

## Decided

- [[D1-1 The run record supports everything cybertron 1's instrument did|D1-1]]: the website is generated from published data, as cybertron 1's.
- [[D1-3 The inverse of publishing|D1-3]]: the inverse of publishing: a published run converts back to something that runs locally and can be forked and continued
  from any point.
- [[D1-4 proposalsrun_record.md is adopted as the spec area record|D1-4]]: as below.
- [[D1-5 Storage|D1-5]]: Parquet for export, publishing and the site.
- [[DE-1 A run is stored and published in three layers|DE-1]]: A run is stored and published in three layers: the record (the journal, each repeated piece of a checkpoint stored once and rebuilt to the byte, with the engine code the run had where main lacks it), tables for questions (runs/<run>/tables/), and small chart files with a catalogue of runs for the website (charts/); the last two are built when a run is published and can be rebuilt from the record at any time
- [[DE-2 Runs stay in one flat list on the Hub. An experiments table kept in…|DE-2]]: Runs stay in one flat list on the Hub. An experiments table kept in the repository names each experiment, its question, and its runs with their arm and role; a run may be in several; it is published beside the run catalogue for the website to group by, and a run in none shows as unsorted
- [[DE-3 The engine names a run from its start|DE-3]]: The engine names a run from its start (UTC, to the second), its world and its models (20261224-131104_fallowmere_opus56); each run has a unique id made at its start, and publishing refuses a name already on the Hub under another id; a fork or continuation is a new run that names its parent; runs from before keep their names
- [[DE-4 Model comparisons are built in three layers|DE-4]]: Model comparisons are built in three layers: a world setup (one world, who the model plays, its days, and the runs each model has there, a two-people run keyed by both peoples' models); a named set of setups, which fixes the runs that count (Society Eval v0.1 is the first); and the models, chosen when viewing. A model is pooled only with a scoreable run in every world shown. The population ceiling of a world's founders is published with its setups, and the website's compare page reads it all from the Hub
- [[DE-6 One numbering for benchmarks and engines. A benchmark is numbered 0.x…|DE-6]]: One numbering for benchmarks and engines. A benchmark is numbered 0.x and includes only engines numbered 0.x.y; two numbers always mean a benchmark, three an engine. Within one benchmark every world is played wholly on one engine. A change that alters how hard a world is (births, harvests, hunting and the like) starts a new 0.x; a crash fix, a clearer message or a new world is a new 0.x.y. Society Eval 0.1 holds engines 0.1.0 (Worlds 1 and 3; the engine log's v0.0 and v0.1) and 0.1.1 (World 2; the log's v0.2.1 and v0.2.2), kept as it is though 0.1.1 changed 16 numbers. The engine log takes these numbers from the next release; its past entries stay
- [[DE-7 Every published run has page files, runsrunsite|DE-7]]: Every published run has page files, `runs/<run>/site/`: tables arranged by day that the website's run page reads in parts. They are made when a run is published, from its published files, and are added beside what is there.

## Mechanics

- **Journal tables** mirror `run.db` one to one (journal.md: meta, data, segments, steps, requests, responses, blobs,
  checkpoints, events, changes, interventions), with a manifest carrying each table's row count and checksum.
- **View tables** are derived from the journal tables and can be regenerated:
  - `people_days`, `holdings` (container, item, qty, day), `claims`, `buildings`, `parcels`;
  - `acts`, `beliefs` (agent, day, about, what, as of), `messages` (said, told, heard by whom, where), `calls`;
  - `frames` and `layout` (views.md).
- **Tables** ([[DE-1 A run is stored and published in three layers|DE-1]]): `<run>/tables/*.parquet`, with `index.json` saying what each holds. Built from the published record alone, so they can be
  rebuilt for any run:
  - `people`, `nights` (a person a night: ate, missed, short, hunger, work, where slept), `meals`, `goods` (made and lost, why, by whom), `acts`,
    `skills`, `households`, `rules`, `trades`, `happenings`, `houses`, `diaries`;
  - missed meals come from the nightly log. A person's `hunger` (0, -1, -2) is how starved they are, not a count.
- **Names** ([[DE-3 The engine names a run from its start|DE-3]]): `<start, UTC, to the second>_<world>_<models>`, made by the engine at a run's start, never typed.
  - The world is the world file's `world`, else its `name`. One model: `opus56`; heads on another: `opus56-haiku55`, heads first; two peoples:
    `ash-fable52-haiku55_reed-opus55-haiku55`; more than two models in one group: `mixed`. A second run in the same second gets `-2`.
  - The seed, the engine and the settings are in the record and the catalogue, not the name.
- **Which run it is** ([[DE-3 The engine names a run from its start|DE-3]]): `run_id` in the journal's meta, made at the start and kept through every resume. A rewind, fork or continuation
  gets its own, and names its parent. A run from before ids is known by the moment its first step began.
  - Publishing a run again as it goes on replaces it; publishing another run under a name that is taken stops before anything goes up.
- **Comparisons of models** ([[DE-4 Model comparisons are built in three layers|DE-4]]): the same table holds `setups` (a world, who the model plays, each model's runs; a two-people run is keyed by
  both peoples' models) and `sets` (setups compared to a day, with the runs that count named). Runs are added by hand. The check refuses a run
  filed under models that did not play it. `docs/cybertron2/ceilings.json` holds the most person-days each world's founders could live. All
  are published in `charts/experiments.json`; where the website scores them, repeats are
  averaged, then peoples, then worlds, by the geometric mean (missed meals by the plain mean).
- **Experiments** ([[DE-2 Runs stay in one flat list on the Hub. An experiments table kept in…|DE-2]]): `docs/cybertron2/experiments.yaml` names each experiment, its question, status and runs, as arms, references, pilots or
  void with the reason; published as `charts/experiments.json`. A run may be in several, and one in none shows as unsorted. A run started
  with `--experiment ID --arm ARM` says so itself (`declared` in the catalogue) until the table lists it; where they differ, the table wins.
- **Chart files** ([[DE-1 A run is stored and published in three layers|DE-1]]): `charts/<run>.json`, numbers a day for each group of people (their people, seat, model) and for the world;
  `charts/catalog.json`, a line a run: id, start, parent, who played in words (`cast`, for a title), world, seed, models by role, engine, outcome, and the runs it compares with (`repeats`, `swaps`,
  `references`).
- **Publish:**
  - both kinds of table, the analysis tables, the chart file with its catalogue line, and the dataset's README, made from what is published (totals, benchmark, engine versions, experiments; no list of runs);
  - through the privacy gate (this machine's session, container, account and organisation ids and the account email replaced and
    then scanned for, as `cybertron2/publish_hf.py` and cybertron 1's publisher do);
  - only with `--push`;
  - runs stay under `experimental/cybertron2/` until Zach decides otherwise.
- **Import** rebuilds `run.db` exactly from the journal tables. **Fetch** downloads a published run (pinned to a dataset commit)
  and imports it. Checkpoints are JSON, so publishing and loading them is safe; cybertron 1 never published its pickled
  checkpoints and rebuilt them by replay.
- **Round trip.** Export, import and replay must reproduce the run byte for byte (a test).
- **The website** reads the published Parquet in the browser, as `site/lib/cybertron-data.js` does today. A cybertron2 run page
  shows the map, each agent's context by day, and the chronicle.

## Commands

```
python -m cybertron2.engine export RUN... --out DIR
python -m cybertron2.engine publish RUN... [--push] [--viewer | --no-viewer]     # website files too: by default for finished runs
python -m cybertron2.engine tables [RUN...] [--force] [--out DIR]     # tables and chart files of published runs (default: those with none)
python -m cybertron2.engine experiments [--push]     # check the experiments table against the published runs; publish it
python -m cybertron2.engine import DIR --out RUN
python -m cybertron2.engine fetch RUN_ID [--revision vX.Y] --out RUN
```

## Parameters

| Parameter | Value | Status |
|---|---|---|
| dataset folder | `experimental/cybertron2/` | decided (board Post 3) |

## What agents see

Nothing.

## Open

None beyond journal.md.

## Sources

proposals/run_record.md §6; cybertron 1: `cybertron/export.py`, `publish.py`, `fetch.py`, docs/data_format.md,
`site/lib/cybertron-data.js`.

*Current as of 1 Jan 2027: [[D1-1 The run record supports everything cybertron 1's instrument did|D1-1]], [[D1-3 The inverse of publishing|D1-3]], [[D1-4 proposalsrun_record.md is adopted as the spec area record|D1-4]], [[D1-5 Storage|D1-5]], [[DE-1 A run is stored and published in three layers|DE-1]], [[DE-2 Runs stay in one flat list on the Hub. An experiments table kept in…|DE-2]], [[DE-3 The engine names a run from its start|DE-3]], [[DE-4 Model comparisons are built in three layers|DE-4]], [[DE-7 Every published run has page files, runsrunsite|DE-7]].*
