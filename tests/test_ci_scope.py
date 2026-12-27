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
