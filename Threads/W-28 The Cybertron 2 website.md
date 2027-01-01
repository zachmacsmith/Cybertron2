---
id: W-28
kind: thread
state: active
updated: "2027-01-01"
---

# The Cybertron 2 website (W-28)

*active · site (c2viz, session "Cybertron website") · touched 1 Jan (365 days ago)*

> **Next:** All 183 runs' page files are on the Hub ([[DE-7 Every published run has page files, runsrunsite|DE-7]], 1 Jan) and the new site reads them live. Pull request 200 waits for Zach: his look, then the merge on his word. Open: remaking four runs' out-of-date charts ([[QE-7 Whether to replace the charts and tables of four runs that were…|QE-7]]); whether Netlify makes previews; then the new site in the old one's place, the home page's wording, and the map's first picture in large worlds (13-15 s).

## What it is
The Cybertron 2 website: home, runs page, run explorer with each day's messages; viewer files on the Hub so it runs with no server (static on Netlify)

## Done so far, and what is left
built and pushed. Publishing a finished run with --push now also builds and uploads its viewer files from the local journal (redacted and scanned; --viewer / --no-viewer to force or skip), at Zach's request. --lean fetches only what the viewer reads; a build is about 12 times faster.

**Left:** viewer files for the older runs published since 11 Dec

## Where
- `main: c2viz/site/ (viewer_publish.py, static.py, server.py, run.html, web/), netlify.toml`
- `the Hub: `runs/<run>/viewer/`, `viewer/catalog.json``


## Linked
- under it: [[DE-1 A run is stored and published in three layers|A run is stored and published in three layers (DE-1)]] (live)
- under it: [[DE-2 Runs stay in one flat list on the Hub. An experiments table kept in…|Runs stay in one flat list on the Hub. An experiments table kept in… (DE-2)]] (live)
- under it: [[DE-3 The engine names a run from its start|The engine names a run from its start (DE-3)]] (live)
- under it: [[DE-4 Model comparisons are built in three layers|Model comparisons are built in three layers (DE-4)]] (live)
- under it: [[DE-6 One numbering for benchmarks and engines. A benchmark is numbered 0.x…|One numbering for benchmarks and engines. A benchmark is numbered 0.x… (DE-6)]] (live)
- under it: [[DE-7 Every published run has page files, runsrunsite|Every published run has page files, `runs/<run>/site/` (DE-7)]] (live)
- under it: [[LE-2 Better views of each world on the website's Worlds tab|Better views of each world on the website's Worlds tab (LE-2)]] (open)
- under it: [[LE-3 Comparing runs on the website|Comparing runs on the website (LE-3)]] (open)
- under it: [[LE-4 A Wiki tab on the website beside Experiments, Models, Worlds and Runs|A Wiki tab on the website beside Experiments, Models, Worlds and Runs (LE-4)]] (open)
- under it: [[LE-5 A better Models tab and page for each model on the website|A better Models tab and page for each model on the website (LE-5)]] (open)
- under it: [[LE-6 Experiments and new chart types reaching the website from the Hub…|Experiments and new chart types reaching the website from the Hub… (LE-6)]] (open)
- under it: [[LE-8 Examples on each model's page|Examples on each model's page (LE-8)]] (open)
- under it: [[OE-1 Extend proposalsrun_data_interface.md|Extend proposals/run_data_interface.md (OE-1)]] (closed)
- under it: [[OE-2 Publish bench's population ceiling with each world setup, alongside…|Publish bench's population ceiling with each world setup, alongside… (OE-2)]] (closed)
- under it: [[OE-3 Move the list of other experiments off the website's compare page and…|Move the list of other experiments off the website's compare page and… (OE-3)]] (closed)
- under it: [[OE-4 Take to the overhaul's society part|Take to the overhaul's society part (OE-4)]] (closed)
- under it: [[OE-6 Build the model page in the mock with little shown at first|Build the model page in the mock with little shown at first (OE-6)]] (closed)
- under it: [[OE-7 Redo the model page in the mock|Redo the model page in the mock (OE-7)]] (closed)
- under it: [[QE-1 Whether to republish the older runs' checkpoints in pieces|Whether to republish the older runs' checkpoints in pieces (QE-1)]] (open)
- under it: [[QE-2 How runs are grouped into experiments|How runs are grouped into experiments (QE-2)]] (closed)
- under it: [[QE-3 How runs are named|How runs are named (QE-3)]] (closed)
- under it: [[QE-4 Whether model comparisons are built from three layers instead of…|Whether model comparisons are built from three layers instead of… (QE-4)]] (closed)
- under it: [[QE-6 Whether to put the new site's extra files on Hugging Face|Whether to put the new site's extra files on Hugging Face (QE-6)]] (closed)
- under it: [[QE-7 Whether to replace the charts and tables of four runs that were…|Whether to replace the charts and tables of four runs that were… (QE-7)]] (closed)
- under it: [[QE-8 Whether to list the runs published on 25 Dec that no table, chart or…|Whether to list the runs published on 25 Dec that no table, chart or… (QE-8)]] (open)


## Mentioned by
- [[DE-1 A run is stored and published in three layers|A run is stored and published in three layers (DE-1)]]
- [[DE-2 Runs stay in one flat list on the Hub. An experiments table kept in…|Runs stay in one flat list on the Hub. An experiments table kept in… (DE-2)]]
- [[DE-3 The engine names a run from its start|The engine names a run from its start (DE-3)]]
- [[DE-4 Model comparisons are built in three layers|Model comparisons are built in three layers (DE-4)]]
- [[DE-6 One numbering for benchmarks and engines. A benchmark is numbered 0.x…|One numbering for benchmarks and engines. A benchmark is numbered 0.x… (DE-6)]]
- [[DE-7 Every published run has page files, runsrunsite|Every published run has page files, `runs/<run>/site/` (DE-7)]]
- [[QE-1 Whether to republish the older runs' checkpoints in pieces|Whether to republish the older runs' checkpoints in pieces (QE-1)]]
- [[QE-2 How runs are grouped into experiments|How runs are grouped into experiments (QE-2)]]
- [[QE-3 How runs are named|How runs are named (QE-3)]]
- [[QE-4 Whether model comparisons are built from three layers instead of…|Whether model comparisons are built from three layers instead of… (QE-4)]]
- [[QE-5 Private answers in the morning's talk mostly never reach the person…|Private answers in the morning's talk mostly never reach the person… (QE-5)]]
- [[QE-6 Whether to put the new site's extra files on Hugging Face|Whether to put the new site's extra files on Hugging Face (QE-6)]]
- [[QE-7 Whether to replace the charts and tables of four runs that were…|Whether to replace the charts and tables of four runs that were… (QE-7)]]
- [[QE-8 Whether to list the runs published on 25 Dec that no table, chart or…|Whether to list the runs published on 25 Dec that no table, chart or… (QE-8)]]
- [[W-28b Build brief 4b written|Build brief 4b written (W-28b)]]
- [[L-129 A wiki of the world's rules, generated from the development process…|A wiki of the world's rules, generated from the development process… (L-129)]]
- [[LE-2 Better views of each world on the website's Worlds tab|Better views of each world on the website's Worlds tab (LE-2)]]
- [[LE-3 Comparing runs on the website|Comparing runs on the website (LE-3)]]
- [[LE-4 A Wiki tab on the website beside Experiments, Models, Worlds and Runs|A Wiki tab on the website beside Experiments, Models, Worlds and Runs (LE-4)]]
- [[LE-5 A better Models tab and page for each model on the website|A better Models tab and page for each model on the website (LE-5)]]
- [[LE-6 Experiments and new chart types reaching the website from the Hub…|Experiments and new chart types reaching the website from the Hub… (LE-6)]]
- [[LE-7 The spec and the engine disagree in 67 listed places, and some…|The spec and the engine disagree in 67 listed places, and some… (LE-7)]]
- [[LE-8 Examples on each model's page|Examples on each model's page (LE-8)]]
- [[LR-12 Build the bug register as entries, a new kind of record|Build the bug register as entries, a new kind of record (LR-12)]]
- [[OC-2 Fix what is wrong with the website's written history and write it…|Fix what is wrong with the website's written history and write it… (OC-2)]]
- [[OE-1 Extend proposalsrun_data_interface.md|Extend proposals/run_data_interface.md (OE-1)]]
- [[OE-2 Publish bench's population ceiling with each world setup, alongside…|Publish bench's population ceiling with each world setup, alongside… (OE-2)]]
- [[OE-3 Move the list of other experiments off the website's compare page and…|Move the list of other experiments off the website's compare page and… (OE-3)]]
- [[OE-4 Take to the overhaul's society part|Take to the overhaul's society part (OE-4)]]
- [[OE-6 Build the model page in the mock with little shown at first|Build the model page in the mock with little shown at first (OE-6)]]
- [[OE-7 Redo the model page in the mock|Redo the model page in the mock (OE-7)]]
- [[OR-10 Set up the two engine lines, frozen and next, with runs labelled by…|Set up the two engine lines, frozen and next, with runs labelled by… (OR-10)]]
- [[The bug register as entries|The bug register as entries]]
- [[Engine lines a frozen version for benchmark runs beside the one…|Engine lines: a frozen version for benchmark runs beside the one…]]
- [[The now view what is true of a thread, and of the project, at this…|The "now" view: what is true of a thread, and of the project, at this…]]
- [[The run page's files on the Hub tables arranged by day, rather than…|The run page's files on the Hub: tables arranged by day, rather than…]]
- [[Thread tracking a registry, hooks, checks and a commit schema|Thread tracking: a registry, hooks, checks and a commit schema]]
- [[Threads as running histories, kept up by themselves|Threads as running histories, kept up by themselves]]
- [[Version lists what Zach wants in the next engine version, pinned…|Version lists: what Zach wants in the next engine version, pinned…]]
- *and 3 index or audit notes*
