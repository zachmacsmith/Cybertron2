"""The act tour (tools/act_tour.py; the overhaul's wave 0.1, WA-8): every registered act and technique is tried, the tour is the
same run to run, and a change to an act's result shows in the comparison."""
import contextlib
import io
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import act_tour as T  # noqa: E402

from cybertron2.engine import run as RUN  # noqa: E402
from cybertron2.engine import verbs as V  # noqa: E402
from cybertron2.engine.data import TECHNIQUES  # noqa: E402

W0B = os.path.join(ROOT, "tests/fixtures/world0b_sonnet55.yaml")


@pytest.fixture(scope="module")
def run_dir(tmp_path_factory):
    out = tmp_path_factory.mktemp("tour")
    with contextlib.redirect_stdout(io.StringIO()):
        RUN.run(W0B, out, days=2, bots=True)
    return out


@pytest.fixture(scope="module")
def toured(run_dir):
    return T.tour(run_dir, people=1, per_face=1)


@pytest.mark.slow
def test_every_verb_and_technique_is_attempted(toured):
    acts = [json.loads(k.split(" | ", 1)[1]) for k in toured["results"]]
    words = {f["word"]: v for v, row in V.VERB.items() for f in row.get("iface") or [] if f.get("word")}
    done = {words.get(a["do"], a["do"]) for a in acts}
    assert set(V.VERBS) <= done | {f.split(":")[0] for f in toured["gaps"]}
    tried = {a.get("what") for a in acts}
    assert {t for t, r in TECHNIQUES.items() if not r.get("modifies")} <= tried
    assert toured["counts"]["errors"] == 0


@pytest.mark.slow
def test_the_tour_is_the_same_run_to_run(run_dir, toured):
    assert T.tour(run_dir, people=1, per_face=1) == toured


@pytest.mark.slow
def test_a_changed_result_shows(run_dir, toured, monkeypatch):
    real = V.HANDLERS["rest"]
    monkeypatch.setitem(V.HANDLERS, "rest", lambda here, mind, a, party: real(here, mind, a, party) + " (changed)")
    c = T.compare(toured, T.tour(run_dir, people=1, per_face=1))
    assert c["changed"] and all("rest" in k for k in c["changed"])
    assert not c["added"] and not c["removed"]
