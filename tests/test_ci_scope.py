"""Which changes run the engine's tests in CI (tools/arch_checks.py scope): only records and documents alone leave them out."""
import os
import subprocess
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import arch_checks as A  # noqa: E402


@pytest.mark.parametrize("path, apart", [
    ("tools/records_flags.py", True), ("tests/test_records_land.py", True), ("docs/cybertron2/spec/environment/land.md", True),
    ("CLAUDE.md", True), (".claude/skills/records/SKILL.md", True), (".github/workflows/records.yml", True),
    ("cybertron2/engine/world.py", False), ("c2viz/site/server.py", False), ("tools/arch_checks.py", False), ("tests/durations.json", False),
    ("tests/test_cybertron2_landgen.py", False), ("pyproject.toml", False), (".github/workflows/ci.yml", False), ("something/new.py", False)])
def test_only_records_and_documents_stand_apart(path, apart):
    assert bool(A.APART.match(path)) is apart


def test_one_engine_file_among_records_runs_everything_and_so_does_doubt(tmp_path, monkeypatch, capsys):
    def save(path=""):
        if path:
            os.makedirs(tmp_path / os.path.dirname(path), exist_ok=True)
            (tmp_path / path).write_text("x")
        for a in (["add", "-A"], ["commit", "-q", "--allow-empty", "-m", "x"]):
            subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *a], cwd=tmp_path, check=True)

    def scope(base):
        A.scope(type("args", (), {"base": base}))
        return capsys.readouterr().out.strip()

    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=tmp_path, check=True)
    monkeypatch.setattr(A, "ROOT", tmp_path)
    save()
    subprocess.run(["git", "tag", "base"], cwd=tmp_path, check=True)
    assert scope("base") == "engine=true"                     # nothing changed: nothing known
    save("tools/records.py")
    assert scope("base") == "engine=false" and scope("no-such-ref") == "engine=true"
    save("cybertron2/a.py")
    assert scope("base") == "engine=true"


def run(i, status="completed", conclusion="success"):
    return {"id": i, "status": status, "conclusion": conclusion}


@pytest.mark.parametrize("paths, runs, want", [
    (["docs/cybertron2/items/W-1.md"], [run(7)], 7), (["docs/a.md", "CLAUDE.md"], [run(7, "in_progress", None)], 7),
    (["docs/a.md"], [run(7, conclusion="failure")], 7),                            # a failure is carried too: records do not mend it
    (["docs/a.md"], [run(7, conclusion="cancelled")], None), (["docs/a.md"], [], None), ([], [run(7)], None),
    (["docs/a.md"], [run(7), run(9, "queued", None)], 9),
    (["docs/a.md", "tools/records.py"], [run(7)], None), (["cybertron2/engine/a.py"], [run(7)], None)])
def test_a_push_of_documents_alone_takes_the_verdict_before_it(paths, runs, want):
    assert A.carried(paths, runs) == want


@pytest.mark.parametrize("conclusion, code", [("success", 0), ("failure", 1), ("cancelled", 1)])
def test_a_carried_verdict_is_the_one_given(monkeypatch, conclusion, code):
    monkeypatch.setattr(A, "_api", lambda p: {"status": "completed", "conclusion": conclusion, "html_url": "u"})
    assert A.carry(type("args", (), {"wait": "7"})) == code
