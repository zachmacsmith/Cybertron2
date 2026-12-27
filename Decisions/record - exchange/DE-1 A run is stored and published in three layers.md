---
id: DE-1
kind: decision
state: live
updated: "2026-12-27"
---

# A run is stored and published in three layers (DE-1)

*live · 23 Dec · spec: [[record - exchange|record/exchange]]*

## The rule
**A run is stored and published in three layers: the record (the journal, each repeated piece of a checkpoint stored once and rebuilt to the byte, with the engine code the run had where main lacks it), tables for questions (runs/<run>/tables/), and small chart files with a catalogue of runs for the website (charts/); the last two are built when a run is published and can be rebuilt from the record at any time**

## Where it came from
conversation (23 Dec: "Yes implement those updates")


## Linked
- parent: [[W-28 The Cybertron 2 website|The Cybertron 2 website (W-28)]]
- decides: [[OE-1 Extend proposalsrun_data_interface.md|Extend proposals/run_data_interface.md (OE-1)]]


## Mentioned by
- [[W-28 The Cybertron 2 website|The Cybertron 2 website (W-28)]]
- [[LE-2 Better views of each world on the website's Worlds tab|Better views of each world on the website's Worlds tab (LE-2)]]
- [[OE-1 Extend proposalsrun_data_interface.md|Extend proposals/run_data_interface.md (OE-1)]]
- [[A fixed data interface for runs versioned shapes, one read layer…|A fixed data interface for runs: versioned shapes, one read layer…]]
- [[Test infrastructure how the checks, their worlds, documents and…|Test infrastructure: how the checks, their worlds, documents and…]]
- [[Wiki versions a wiki, a changelog and a list of known faults for…|Wiki versions: a wiki, a changelog and a list of known faults for…]]
- [[Export, publish, import|Export, publish, import]]
- [[The journal|The journal]]
