"""The dataset's front page (engine/card.py): worked out from the catalogue, the experiments and the engine's versions."""
from cybertron2.engine import card as CD

RUNS = [{"name": n, "person_days": 1000, "cost_usd": c, "started": f"2026-12-0{i}T00:00:00Z", "engine": {"version": v}}
        for i, (n, c, v) in enumerate((("a", 1.6, "0.1.0"), ("b", None, "0.1.0"), ("c", 2.0, None)), 1)]
X = {"areas": {"one": "Area one", "none": "Empty area"},
     "experiments": [{"title": "T | x", "area": "one", "question": "Q?", "runs": [{"run": "a"}, {"run": "a"}, {"run": "c"}]}],
     "setups": {"s": {"world": "Vale", "plays": "heads", "runs": [{"run": "a", "models": ["Opus"]}, {"run": "c", "models": ["Haiku"]}]}},
     "sets": {"society-eval-v0.1": {"title": "Eval", "question": "How far?", "setups": ["s"], "models": ["Opus"], "counts": {"s": ["a"]}}, "other": {"setups": ["s"]}}}
KNOWN = {"0.1.0": {"headline": "the first"}, "0.1.1": {"headline": "the second"}}


def test_the_card_counts_what_is_there():
    text = CD.card(RUNS, X, 7, KNOWN)
    for line in ("| Runs | 7 |", "| With a full journal | 3 |", "| Days lived, all agents | 3,000 |", "| Latest run started | 2026-12-03 |",
                 "| Vale | Household heads of one people | Opus | 1 | 0.1.0 |", "| The first | 2 |", "| The second | 0 |", "| Not numbered | Test engines | 1 |", "| T \\| x | Q? | 2 |"):
        assert line in text or line.lstrip("| ") in text, line
    assert "$" not in text                                                     # no cost: the runs are played on a subscription (Zach, 27 Dec)
    assert "Empty area" not in text and text.startswith("---\nlicense")


def test_the_card_stands_with_nothing_known():
    assert "| Runs | 0 |" in CD.card([], {}, 0, {})


def test_the_card_goes_up_with_the_tables_and_never_holds_them_back(tmp_path, monkeypatch):
    import types

    import pytest
    hub = pytest.importorskip("huggingface_hub")                               # publishing's own library: the checks run without it
    pytest.importorskip("pyarrow")
    from cybertron2.engine import tables as TB
    (tmp_path / "old.json").write_text('{"runs": []}')
    sent = []
    api = types.SimpleNamespace(dataset_info=lambda r: types.SimpleNamespace(sha="s"), upload_folder=lambda **k: sent.append(k["allow_patterns"]))
    monkeypatch.setattr(hub, "HfApi", lambda: api)
    monkeypatch.setattr(hub, "hf_hub_download", lambda **k: str(tmp_path / "old.json"))
    line = {"r": {"name": "r", "world": "w", "roles": {}, "settings": "s", "engine": {}}}
    monkeypatch.setattr(CD, "now", lambda repo, sha, runs: f"{len(runs)} run")
    TB.put_up("a/b", tmp_path / "out", line, ["r"])
    assert (tmp_path / "out/README.md").read_text() == "1 run" and "README.md" in sent[0]

    def broken(*a):
        raise KeyError("x")
    monkeypatch.setattr(CD, "now", broken)
    TB.put_up("a/b", tmp_path / "out", line, ["r"])
    assert "README.md" not in sent[1] and "charts/catalog.json" in sent[1]


def test_every_chart_file_goes_up_in_one(tmp_path, monkeypatch):
    import json
    from pathlib import Path

    import pytest
    hub = pytest.importorskip("huggingface_hub")
    from huggingface_hub.errors import EntryNotFoundError

    from cybertron2.engine import tables as TB

    class Gone(EntryNotFoundError):
        def __init__(self):
            pass
    there, asked = tmp_path / "hub", []
    for f, c in (("charts/a", {"days": 1, "households": {}}), ("charts/b", {"days": 2}), ("out/charts/new", {"days": 3, "contact": {}})):
        p = (there if f.startswith("charts") else tmp_path) / f"{f}.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(c))

    def get(filename, **k):
        asked.append(filename)
        if not (there / filename).exists():
            raise Gone
        return there / filename
    monkeypatch.setattr(hub, "hf_hub_download", get)
    TB.together("a/b", "s", tmp_path / "out", ["a", "b", "new", "no chart"])      # the first time: every run's own file is read
    f = tmp_path / "out/charts/all.json"
    assert json.loads(f.read_text()) == {"a": {"days": 1}, "b": {"days": 2}, "new": {"days": 3}}
    (there / "charts/all.json").write_text(f.read_text())
    asked.clear()
    TB.together("a/b", "s", tmp_path / "out", ["a", "new"])                       # later: only the one file; a run taken off the catalogue goes
    assert asked == ["charts/all.json"] and set(json.loads(f.read_text())) == {"a", "new"} and isinstance(f, Path)
