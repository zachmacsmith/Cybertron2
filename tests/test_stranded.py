"""Records a branch holds that main lacks (tools/arch_checks.py stranded, DR-2): what counts, and what is only an older copy."""
import os
import subprocess
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import arch_checks as A  # noqa: E402


@pytest.fixture
def repo(tmp_path, monkeypatch):
    def git(*a, day=1):
        when = f"2026-12-{day:02}T12:00:00Z"
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *a], cwd=tmp_path, check=True, capture_output=True, text=True,
                              env={**os.environ, "GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when}).stdout.strip()

    def save(item, text, day, *more):
        f = tmp_path / f"docs/cybertron2/items/{item}.md"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text)
        git("add", "-A")
        git("commit", "-q", "-m", "\n\n".join(["x", *more]), day=day)
        return git("rev-parse", "HEAD")

    def check():
        git("update-ref", "refs/remotes/origin/side", "side")
        return A.stranded(type("args", (), {"main": "main", "strict": True}))

    git("init", "-q", "-b", "main")
    save("WZ-1", "first", 1)
    git("checkout", "-q", "-b", "side")
    monkeypatch.setattr(A, "ROOT", tmp_path)
    return git, save, check


@pytest.mark.parametrize("item", ["WZ-2", "OZ-1", "LZ-1"])
def test_an_item_main_lacks_is_stranded_whatever_its_kind(repo, item, capsys):
    git, save, check = repo
    save(item, "new", 2)
    assert check() == 1 and item in capsys.readouterr().out


def test_a_change_newer_than_mains_is_stranded(repo):
    git, save, check = repo
    save("WZ-1", "side's", 5)
    assert check() == 1
    git("checkout", "-q", "main")
    save("WZ-1", "main's", 3)
    assert check() == 1


def test_a_change_older_than_mains_is_said_but_does_not_fail(repo, capsys):
    git, save, check = repo
    save("WZ-1", "side's", 2)
    git("checkout", "-q", "main")
    save("WZ-1", "main's", 3)
    assert check() == 0 and "to compare if in doubt (WZ-1)" in capsys.readouterr().out


def test_a_change_landed_by_hand_is_not_stranded_until_it_changes_again(repo):
    git, save, check = repo
    c = save("WZ-1", "side's", 5)
    git("checkout", "-q", "main")
    save("WZ-1", "both", 4, f"Landed-From: {c}")
    assert check() == 0
    git("checkout", "-q", "side")
    save("WZ-1", "side's again", 6)
    assert check() == 1
