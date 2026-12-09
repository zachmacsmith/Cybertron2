# A lake of a stated outcome: prototype (8 Dec 2026)

Scratch prototype from the generator redesign's design package (WV-7), written by the author of
`docs/review/37_growth/02zzzq_pipeline/design/04_land_features_places.md` (§3.2.4 gives the algorithm and the measured results).
Kept here as evidence; not engine or generator code. `lake.py` plans and cuts a lake on the drained land and checks it with the
land's own flood; `summ.py` and `final.py` summarise `results/` (seeds 1-2 used while writing; 3-8 held out, run once after the
last change). Paths inside the scripts point at the session's scratchpad and must be edited to rerun.
