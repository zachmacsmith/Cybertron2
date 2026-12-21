---
id: W4-3
kind: thread
state: active
updated: "2026-12-21"
---

# The benchmark worlds again, all Haiku, with the written craft lines on (W4-3)

*active · 37.4 · touched 21 Dec (today)*

## Done so far, and what is left
Changed 21 Dec on Zach's word ("run them all on the same engine version they each originally ran on but just with the craft lines changed"): each world as its baseline ran it (the spec in its run.json), on that run's engine, found by matching the journal's code hash to a commit: World 0 9b0f8893 (switch ported, the only engine without it), Fallowmere and the Scattering e2b66a25 (their all-Haiku controls of 29 Nov), Narrowdale d21c09b8, Marchwater d2592645, Twinmere 0ca024e3, Fairwater 8475edaf, Wealdmarch 1c7681be. Eight of nine runs' code hash equals their baseline's. Lengths are the baselines' (Scattering 40, Narrowdale 45; Marchwater 45 a choice). Weekly stop 99% (Zach). The first form (all on v0.2.3) was stopped after 3 to 6 days and not published. Baselines that were not all-Haiku (Marchwater, Twinmere, Fairwater) differ from these in models too.

## Where
- `branch claude/craftlines-haiku-w4-3 (db2659df): cybertron2/specs/craftlines/ (specs, make_specs.py, queue)`
- `World 0's engine with the switch ported: claude/w0-engine-craftlines-port (69647f84)`
- `runs in /home/user/clrepeat/v2/runs, published as craftlines_<world>_haiku55`
