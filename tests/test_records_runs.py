"""The published runs on their threads (WR-5): from three small tables, and the real ones agree with each other. No network."""
import json
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import records as R  # noqa: E402
import records_runs as U  # noqa: E402

INDEX = {"a1": {"started": "2026-12-01T10:00", "world": "w_file", "world_id": "abcde123", "engine": "0.1.0", "commit": "1234567890ab", "models": "all Haiku", "days": 30},
         "a2": {"started": "2026-12-02T10:00", "world": "w_file", "commit": "1234567890ab", "models": "all Haiku", "days": 4},
         "a3": {"world": "w_file", "on_hub": "2026-11-06"}, "b1": {"started": "2026-12-03T10:00"}, "c1": {"started": "2026-10-03T10:00"}}
THREADS = """threads:
  - {runs: [a2], thread: WZ-2, guess: "same day"}
  - {runs: ["a*"], thread: WZ-1, says: "its title"}
  - {runs: ["c*"], none: "before threads"}
"""
EXPERIMENTS = """worlds: {Fairfield: [abcde]}
experiments:
  one: {question: "Does it?", arms: {plain: [a1]}, void: {a2: "stopped early"}, references: {old: [b1]}}
"""


@pytest.fixture
def small(tmp_path, monkeypatch):
    for name, text in (("INDEX", json.dumps({"runs": INDEX})), ("TABLE", THREADS), ("EXPERIMENTS", EXPERIMENTS)):
        (tmp_path / name).write_text(text)
        monkeypatch.setattr(U, name, str(tmp_path / name))
    return U.runs()


def test_a_run_has_its_thread_and_what_shows_it(small):
    assert [(n, x["thread"], x["how"]) for n, x in small.items()] == [
        ("a1", "WZ-1", U.SAYS), ("a2", "WZ-2", U.GUESS), ("a3", "WZ-1", U.SAYS), ("b1", "", ""), ("c1", "", U.NONE)]
    assert "a guess: same day" in "\n".join(l for l in U.page("a2") if l)


def test_what_a_run_was_for_comes_from_its_own_experiment_only(small):
    assert (small["a1"]["for"], small["a1"]["arm"], small["a1"]["world"]) == ("Does it?", "plain", "Fairfield")
    assert small["a2"]["note"] == "stopped early" and small["b1"]["for"] == ""                 # b1 is only read against


def test_what_is_not_known_is_said_so(small):
    a3 = "\n".join(l for l in U.page("a3") if l)
    for l in ("started: unknown; on the Hub by 2026-11-06", "models: unknown", "engine: unknown", "played: unknown days", "what for: unknown"):
        assert l in a3
    assert "no version number" in U.says(small["a2"]) and "engine 0.1.0" in U.says(small["a1"])


def test_as_entries_a_guess_is_marked_and_a_run_on_no_thread_is_kept(small):
    es, ts = U.entries()
    assert {e[0]: e[6] for e in es} == {"a1": "run", "a2": "run guessed", "a3": "run", "b1": "run", "c1": "run"}
    assert ts == [("a1", "WZ-1"), ("a2", "WZ-2"), ("a3", "WZ-1")]
    assert next(e for e in es if e[0] == "a3")[1] == "2026-11-06" and "reached the Hub" in next(e for e in es if e[0] == "a3")[4]


def test_the_tables_kept_here_agree():
    lines, every = U._yaml(U.TABLE)["threads"], U.runs()
    for l in lines:
        assert set(l) in ({"runs", "thread", "says"}, {"runs", "thread", "guess"}, {"runs", "none"}), l
    fits = {id(next(l for l in lines if any(U.fnmatch.fnmatchcase(n, p) for p in l["runs"]))) for n, x in every.items() if x["how"]}
    assert [l["runs"] for l in lines if id(l) not in fits] == []                               # no line that places nothing
    here = R.load_items()
    assert [x["thread"] for x in every.values() if x["thread"] in here and here[x["thread"]]["kind"] != "thread"] == []


def test_the_thread_and_the_run_open(tmp_path):
    say = lambda *a: subprocess.run([sys.executable, "tools/records.py", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout    # noqa: E731
    assert "published runs (" in say("open", "W-204")
    assert "thread: W-35" in say("open", "pw1_opus_sonnet_r1")
    assert "~" in say("runs", "W-204")


def test_without_a_yaml_reader_the_records_still_open(tmp_path):
    """The first try broke `open` wherever PyYAML is missing, GitHub's records tests among them."""
    (tmp_path / "sitecustomize.py").write_text("import importlib.util as u\nf = u.find_spec\nu.find_spec = lambda n, *a: None if n == 'yaml' else f(n, *a)\n"
                                               "import sys\nsys.modules['yaml'] = None\n")
    e = {**os.environ, "PYTHONPATH": str(tmp_path)}
    code = "import sys; sys.path.insert(0, 'tools'); import records_runs as U; assert U.runs() == {} and U.entries() == ([], []); sys.exit(U.cmd_runs())"
    r = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=e, capture_output=True, text=True)
    assert r.returncode == 1 and "needs PyYAML" in r.stdout, r.stdout + r.stderr
