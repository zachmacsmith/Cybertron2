---
id: DE-1
kind: decision
owner: site
state: live
by: zach
created: "2026-12-23"
seq: 540
parent: ["W-28"]
decides: ["OE-1"]
area: record/exchange
date: 23 Dec
source: "conversation (23 Dec: \"Yes implement those updates\")"
---
**A run is stored and published in three layers: the record (the journal, each repeated piece of a checkpoint stored once and rebuilt to the byte, with the engine code the run had where main lacks it), tables for questions (runs/<run>/tables/), and small chart files with a catalogue of runs for the website (charts/); the last two are built when a run is published and can be rebuilt from the record at any time**
