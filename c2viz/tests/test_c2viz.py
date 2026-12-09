"""c2viz against the engine as it is now: what c2viz uses still exists, a short run builds to the data contract and replays, and
the renderer's modules load in order. When the engine changes, these say where c2viz must follow.

    python -m pytest c2viz/tests -q
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

from c2viz import model as MD, schema, touch

ROOT = Path(__file__).resolve().parents[2]


def test_the_engine_still_has_what_c2viz_touches():
    assert touch.check() == []


@pytest.fixture(scope="module")
def short_run(tmp_path_factory):
    out = tmp_path_factory.mktemp("run")
    subprocess.run([sys.executable, "-m", "cybertron2.engine", "run", str(ROOT / "cybertron2/specs/hamlet_s1.yaml"), "--out", str(out), "--bots",
                    "--days", "2"], check=True, cwd=ROOT, capture_output=True)
    return out


def test_a_run_builds_to_the_contract_and_replays(short_run):
    viz = json.loads(MD.build(short_run).read_text())
    assert viz["meta"]["schema"] == schema.SCHEMA_VERSION
    assert schema.validate(viz) == []
    state = MD.world_at(MD.open_run(short_run), "d0.memory").s
    assert touch.check(state) == []
    for d in viz["days"]:
        assert d["timeline"]["unreplayed"] == 0                  # every journaled change replays through the engine's chokepoint
        assert all(0 <= a["t0"] <= a["t1"] <= 1 for a in d["timeline"]["acts"])


def test_the_renderer_modules_load_in_order():
    js = ROOT / "c2viz/js"
    names = (js / "MANIFEST").read_text().split()
    defined = set()
    for n in names:
        src = (js / f"{n}.js").read_text()
        m = re.search(r"const \{ ([^}]*) \} = X;", src)
        needs = [x.strip() for x in m.group(1).split(",")] if m else []
        missing = [x for x in needs if x not in defined]
        assert not missing, f"{n}.js needs {missing} before it is defined (js/MANIFEST order)"
        e = re.search(r"Object\.assign\(X, \{ ([^}]*) \}\);", src)
        defined |= {x.strip() for x in e.group(1).split(",")} if e else set()
    assert "api" in names[-1:]


def test_a_generated_world_is_drawn_from_its_ground_truth(tmp_path):
    """A generated world's cells are packed for the renderer, and every road recovered by the generator's own rule leaves by the
    parcels the world file says (c2viz/ground.py)."""
    import yaml
    from c2viz import ground as GR
    from cybertron2.landgen import write as LW
    from cybertron2.engine.world import World
    spec = yaml.safe_load((ROOT / "cybertron2/specs/twin_bays_gen.yaml").read_text())
    world, cells, report = LW.generate(spec, str(ROOT / "cybertron2/specs/twin_bays_gen.yaml"))
    LW.write(world, cells, report, str(tmp_path / "w.yaml"), store=False)
    w = World({**world, "agents": world.get("agents") or {}})            # the land and roads; no people needed
    land = GR.pack(tmp_path, world, w.s["roads"], tmp_path / "w.cells.npz")
    assert land and land["roads_check"]["roads"] == len(w.s["roads"]) and land["roads_check"]["unmatched"] == []
    assert set(land["sites"]) == set(w.s["nodes"]) and land["rivers"]
    assert schema.validate({"meta": {k: 0 for k in schema.META}, "tables": {}, "static": {k: 0 for k in schema.STATIC}, "days": [],
                            "land": land}) == []
    assert set(land["colours"]["eco"]) and land["colours"]["shade"]["per_m"] > 0     # the generator's own picture's colours and light
    from c2viz import model as MD                                                  # an unrun world is drawn too (`--world`)
    (tmp_path / "w.yaml").write_text(yaml.safe_dump({**world, "agents": world.get("agents") or {}}))
    viz = json.loads(MD.build_world(tmp_path / "w.yaml", out=tmp_path / "viz.json").read_text())
    assert schema.validate(viz) == [] and viz["land"]["parcels"]


def test_the_site_builds_a_run_in_parts_the_same_as_whole(short_run):
    """The site builds a run's head and each day on its own (model.RunModel); together they are the whole build."""
    whole = json.loads(MD.build(short_run).read_text())
    RM = MD.RunModel(short_run)
    head = RM.head()
    assert set(head["static"]["buildings_ever"]) >= {b for d in whole["days"] for b in d["buildings"]}
    for d in RM.days:
        assert json.dumps(RM.day(d), sort_keys=True, default=str) == json.dumps(whole["days"][d], sort_keys=True, default=str)


def test_weather_by_place_with_the_scheduler(tmp_path):
    """A world with the weather scheduler (D4-109) gives each place its values and the region its sky, and the contract holds."""
    out = tmp_path / "run"
    subprocess.run([sys.executable, "-m", "cybertron2.engine", "run", str(ROOT / "cybertron2/specs/plenty/brookend.yaml"), "--out", str(out),
                    "--bots", "--days", "2"], check=True, cwd=ROOT, capture_output=True)
    viz = json.loads(MD.build(out, timelines=False).read_text())
    assert schema.validate(viz) == []
    assert viz["static"]["climate_layout"]
    for d in viz["days"]:
        assert d["sky"]["type"] and "storms" in d["sky"]
        for v in d["places"].values():
            assert {"temp", "low", "rain", "wind", "fog", "storm", "frost", "coming"} <= set(v)


def _toy_land():
    """A 6 x 8 land: a river down column 5, and the cells of a toy world's parcels (one too small, one too large, one missing)."""
    import numpy as np
    place = np.full((6, 8), "", dtype="<U8")
    place[2, 1] = "v_a"                                                  # v_a: size 3, one cell in the land
    place[1:4, 3] = "v_b"                                                # v_b: size 1, three cells
    place[2:4, 5] = "v_w"                                                # v_w: the water, on the river
    river = np.zeros((6, 8), dtype=int)
    river[:, 5] = 1
    z = {"place": place, "sea": np.zeros((6, 8), bool), "lake": np.zeros((6, 8), bool), "river": river}
    spec = {"nodes": {"v": {"parcels": {"v_a": {"size": 3, "cover": "field", "adj": ["v_b"]}, "v_b": {"size": 1, "cover": "built", "adj": ["v_a", "v_c"]},
                                        "v_w": {"size": 2, "cover": "water", "adj": ["v_b"]}, "v_c": {"size": 1, "cover": "rock", "adj": ["v_b"]}}}}}
    for n in spec["nodes"].values():
        for p in n["parcels"].values():
            p["node"] = "v"
    return z, spec


def test_parcels_are_fitted_to_their_cells_and_the_fit_is_reported():
    from c2viz import ground as GR
    z, spec = _toy_land()
    cells, rep = GR.fit(z, spec)
    assert {k: len(v) for k, v in cells.items()} == {"v_a": 3, "v_b": 1, "v_c": 1, "v_w": 2}     # each its size, a unit one cell
    assert rep["v_w"].get("ok") and rep["v_a"]["added"] == 2 and rep["v_b"]["dropped"] == 2 and rep["v_c"] == {"cells": 0, "size": 1, "added": 1}
    assert cells["v_b"] == [(2, 3)]                                      # too many: the cells nearest its middle are kept
    taken = [q for v in cells.values() for q in v]
    assert len(taken) == len(set(taken))                                 # no cell is two parcels'
    assert all(z["river"][q] == 0 for k in ("v_a", "v_c") for q in cells[k])   # dry parcels grow onto dry land, not the river
    assert GR.fit(*_toy_land()) == (cells, rep)                          # deterministic


def test_a_run_keeps_its_worlds_land(tmp_path):
    """D2-208's first step: a generated world's cells beside its file are copied into the run, with their hash in run.json."""
    import hashlib
    from cybertron2.engine.run import keep_land
    (tmp_path / "w.cells.npz").write_bytes(b"cells")
    (tmp_path / "w.cells.report.json").write_text(json.dumps({"nodes": {}}))
    out = tmp_path / "run"
    out.mkdir()
    rec = keep_land({"generated": {"by": "cybertron2.landgen"}}, tmp_path / "w.yaml", out)
    assert rec == {"kept": True, "from": "w.cells.npz", "sha256": hashlib.sha256(b"cells").hexdigest()}
    assert (out / "land.npz").read_bytes() == b"cells" and (out / "land.report.json").exists()
    assert keep_land({}, tmp_path / "w.yaml", out) is None                                       # a world made by hand has none
    assert keep_land({"generated": {"by": "x"}}, tmp_path / "other.yaml", out)["kept"] is False  # generated, its cells not beside it
