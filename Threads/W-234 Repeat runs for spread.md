---
id: W-234
kind: thread
state: queued
updated: "2027-01-01"
---

# Repeat runs for spread (W-234)

*queued · bench · touched 26 Dec (6 days ago)*

> **Next:** 04:10 UTC 26 Dec: hourly check disabled (Zach: 'stop the hourly reminbder'; trigger trig_01JwuPMVGZGdCDGyJ7JowRFz kept, enabled=false, can be turned back on). Without it the background watch is not renewed and the idle container will be reclaimed, stopping the queues; all runs are held at the weekly 90% stop anyway (resets 31 Dec 04:00 UTC). Nothing resumes on its own after the reset: the queues need restarting by hand (repeats.sh, spread3.sh, staging_clean.sh; fix2313 done). Left: m5_sonnet56_s2313 day 40, m1b_sonnet56_s2313 day 4, Wealdmarch 6s seeds days 66-73, Wealdmarch 9 and 15 not started. [[O-265 The weekly usage window reached 0.90 at 1730 UTC on 25 Dec and the…|O-265]], [[O-264 Disk 11 GB free and falling|O-264]] awaiting Zach

## What it is
Repeat runs for spread (Zach, 24 Dec: "do 1 and then 2 with also 3 in parallel from the start so it's cheapest. Run so we have 5 copies of each of the haiku runs in all 3 (both mono and wealdmarth). Some need to be extended while others started."): the Scattering Opus 5.6, Opus 5.5 then Sonnet 5.6 at seeds 2312 and 2313 to day 99, one after the other after Wealdmarch run 14, with runs 9 and 15 postponed behind them (default taken: postponed, not dropped); in parallel from the start, Haiku 5.5: Wealdmarch 6c, 6d, 6e (identical copies of run 6) and the still-alive Scattering (s2313-s2316) and Fallowmere (s2312-s2314) seed runs extended to day 99

## Done so far, and what is left
started

## Where
- `/home/user/mono1`
- `docs/review/40_bicultural/bin/repeats.sh, seed_stop90.sh`


## Linked
- under it: [[O-251 Add an Opus 5 run in World 1|Add an Opus 5 run in World 1 (O-251)]] (closed)
- under it: [[O-255 Keep or stop the World 1 Opus 5 run|Keep or stop the World 1 Opus 5 run (O-255)]] (dropped)
- under it: [[O-257 Redraw the World 1 ECI chart with a linear fit to the seven models…|Redraw the World 1 ECI chart with a linear fit to the seven models… (O-257)]] (closed)
- under it: [[O-259 Error bars on the World 1 and pooled charts|Error bars on the World 1 and pooled charts (O-259)]] (open)
- under it: [[O-260 Repeats to estimate each world's spread|Repeats to estimate each world's spread (O-260)]] (open)
- under it: [[O-261 World 3 (Fallowmere) repeats for the expensive models|World 3 (Fallowmere) repeats for the expensive models (O-261)]] (open)
- under it: [[O-262 World 2 (Wealdmarch) pairings against a common neighbour|World 2 (Wealdmarch) pairings against a common neighbour (O-262)]] (open)
- under it: [[O-263 Fallowmere Sonnet 5.5 seed 2313 could not be restored|Fallowmere Sonnet 5.5 seed 2313 could not be restored (O-263)]] (closed)
- under it: [[O-264 Disk 11 GB free and falling|Disk: 11 GB free and falling (O-264)]] (open)
- under it: [[O-265 The weekly usage window reached 0.90 at 1730 UTC on 25 Dec and the…|The weekly usage window reached 0.90 at 17:30 UTC on 25 Dec and the… (O-265)]] (open)
- under it: [[O-266 While every run is held at the weekly 90% stop|While every run is held at the weekly 90% stop (O-266)]] (closed)
- under it: [[O-267 Household food share per head|Household food share per head (O-267)]] (open)
- under it: [[O-268 Land this branch's record backlog on main and take main's records…|Land this branch's record backlog on main and take main's records… (O-268)]] (accepted)
- under it: [[W-235 Why World 1's Opus 5.6 village did so well|Why World 1's Opus 5.6 village did so well (W-235)]] (queued)


## Mentioned by
- [[QE-8 Whether to list the runs published on 25 Dec that no table, chart or…|Whether to list the runs published on 25 Dec that no table, chart or… (QE-8)]]
- [[W-235 Why World 1's Opus 5.6 village did so well|Why World 1's Opus 5.6 village did so well (W-235)]]
- [[O-251 Add an Opus 5 run in World 1|Add an Opus 5 run in World 1 (O-251)]]
- [[O-255 Keep or stop the World 1 Opus 5 run|Keep or stop the World 1 Opus 5 run (O-255)]]
- [[O-257 Redraw the World 1 ECI chart with a linear fit to the seven models…|Redraw the World 1 ECI chart with a linear fit to the seven models… (O-257)]]
- [[O-259 Error bars on the World 1 and pooled charts|Error bars on the World 1 and pooled charts (O-259)]]
- [[O-260 Repeats to estimate each world's spread|Repeats to estimate each world's spread (O-260)]]
- [[O-261 World 3 (Fallowmere) repeats for the expensive models|World 3 (Fallowmere) repeats for the expensive models (O-261)]]
- [[O-262 World 2 (Wealdmarch) pairings against a common neighbour|World 2 (Wealdmarch) pairings against a common neighbour (O-262)]]
- [[O-263 Fallowmere Sonnet 5.5 seed 2313 could not be restored|Fallowmere Sonnet 5.5 seed 2313 could not be restored (O-263)]]
- [[O-264 Disk 11 GB free and falling|Disk: 11 GB free and falling (O-264)]]
- [[O-265 The weekly usage window reached 0.90 at 1730 UTC on 25 Dec and the…|The weekly usage window reached 0.90 at 17:30 UTC on 25 Dec and the… (O-265)]]
- [[O-266 While every run is held at the weekly 90% stop|While every run is held at the weekly 90% stop (O-266)]]
- [[O-267 Household food share per head|Household food share per head (O-267)]]
- [[O-268 Land this branch's record backlog on main and take main's records…|Land this branch's record backlog on main and take main's records… (O-268)]]
- [[OC-1 Test the returning-ideas check on returns it was not tuned on, named…|Test the returning-ideas check on returns it was not tuned on, named… (OC-1)]]
