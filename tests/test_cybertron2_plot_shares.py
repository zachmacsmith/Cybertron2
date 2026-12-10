"""Plot shares and a crop for each holding (D2-163, D2-172; review 37_growth/02zi): claims in plots, sowing one's own then the
unclaimed plots, working another's holding by naming it (allowed, and seen), fertility kept per holding, herds trampling by plots,
inheritance in whole plots, land changing hands by an agreement's leg, and every world held whole running as it did."""
import glob
import os

import pytest


from cybertron2.engine import run as RUN

PEOPLE = {"Rafe": "Reed", "Rose": "Reed", "Wat": "Webb", "Col": "Cole", "Wyn": "Wynn"}


# ---------------------------------------------------------------------- 8. worlds held whole run as they did
WORLDS = sorted(glob.glob("cybertron2/specs/*.yaml") + glob.glob("cybertron2/specs/ladder/*.yaml"))


@pytest.mark.parametrize("path", ["cybertron2/specs/valley_s5.yaml", "cybertron2/specs/hollins_s7.yaml"], ids=os.path.basename)
def test_a_world_held_whole_runs_and_replays_with_its_fields_kept_whole(path, tmp_path):
    RUN.run(path, tmp_path / "r", days=4, bots=True)
    import json
    st = json.loads((tmp_path / "r" / "state.json").read_text())
    for pid, p in st["parcels"].items():
        if p["cover"] == "field":
            assert not p.get("shares"), pid                                            # nothing held in part, as before
    rep = RUN.run(None, tmp_path / "r", mode="replay")
    assert rep["mismatches"] == []
