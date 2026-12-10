# The six demonstration behaviour changes (rule E.4 of DA-24), for Zach to accept or revert

Each was made as a carved feature's demonstration that one small real change touches only its folder (DA-24 rule E.4), on a default
taken. DA-25 pauses any more until Zach has ruled on these (the ask is QA-98). Each is one build commit with one test commit; to
revert one, revert its two commits. Commits are as pushed on `claude/arch-overhaul`.

| # | change | feature | the build commit (its only file) | its test | its ask | the four check worlds |
|---|---|---|---|---|---|---|
| 1 | Beasts housed in stalls in winter graze nothing where they stand (before, a herd's whole head was counted as grazing its parcel, stalled or not) | herding | 94fcd8a3b (features/herding/husbandry.py) | e83f4afc4 | QA-98 (no ask of its own was made) | unchanged |
| 2 | Beasts grazing a field eat down a dead crop still standing | farming | d2b6a5d30 (features/farming/farm.py) | e02df9d81 | QA-88 | unchanged |
| 3 | Dead wood rots slower in winter | woods | fb3b3017b (features/woods/forests.py) | 2682a047e | QA-89 | unchanged |
| 4 | With shelter in levels, a painted line on a wattle building fades when the building loses a level, as it does with each break without levels | building | 78ca04172 (features/building/night.py) | 3b857b7d8 | QA-90 | unchanged |
| 5 | A water body's fish growth rate is its parcels' rates under the largest parcel's renewal rule, weighted by their K (before: the largest parcel's rate alone) | waters | a91af4c38 (features/waters/bodies.py) | d3a457177 | QA-95 | unchanged; none of today's 20 multi-parcel bodies changes |
| 6 | Tracks on a marsh stretch read as "sunk deep in the mud" | roads | 511519302 (features/roads/signs.py) | bbd1cce6d | QA-96 (item in the lane's defaults) | unchanged |

What they show:
- None of the six leaked out of its folder: each build commit touches one file in the feature's folder.
- None changes the four check worlds' hashes, so the only evidence each works is its own test. None was chosen as the change most
  likely to leak out of the folder (DA-25 asks for that from now on): each was a small change picked to fit.
- Two (1, 2) change what a world simulates over time in worlds with stalls or dead standing crops; 3 and 5 change rates; 4 and 6
  change only words or a fading line.
