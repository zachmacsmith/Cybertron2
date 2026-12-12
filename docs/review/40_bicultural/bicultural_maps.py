"""Marchwater and Narrowdale as built: the two worlds of two peoples drawn the way Fallowmere and the Scattering are
(docs/review/39_monoculture/built_map.py), from a run's world at dawn on day 0 and the generator's cells. The rings take the
people's colour (the Ashfolk orange, the Reedfolk blue), the letters the household.

    python3 docs/review/40_bicultural/bicultural_maps.py [runs_root]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "39_monoculture"))
import built_map as B  # noqa: E402

sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
from cybertron2.specs.make_bicultural import PEOPLE  # noqa: E402

SPECS = os.path.abspath(os.path.join(HERE, "..", "..", "..", "cybertron2", "specs", "bicultural"))
WORLDS = [("marchwater", "marchwater_1_ash-sonnet55_reed-haiku55", "Marchwater as built (two peoples)", "built_map_marchwater.png"),
          ("narrowdale", "narrowdale_1_ash-haiku55_reed-opus55", "Narrowdale as built (two peoples)", "built_map_narrowdale.png")]

if __name__ == "__main__":
    root = sys.argv[1] if len(sys.argv) > 1 else "/home/user/mono1"
    for m, run, title, out in WORLDS:
        B.draw(m, run, title, out, root, specs=SPECS, peoples=PEOPLE, outdir=HERE)
