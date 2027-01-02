"""Records go to main only (WR-8): `records commit` writes them there, the clone's hooks refuse them anywhere else, and the pull request's check sees
what got past. Each refusal, and each thing let through. Played on clones of a scratch bare repository."""
import os
import subprocess
import sys

import pytest
from test_records_agents import ROOT, clones, env, rec, sh  # noqa: F401

E = env("s1", RECORDS_AGENT="g")
NOTE, CODE, ITEM = "docs/cybertron2/proposals/n.md", "cybertron2/engine.py", "docs/cybertron2/items/WB-1.md"


def put(w, path, text):
    os.makedirs(os.path.dirname(w / path), exist_ok=True)
    (w / path).write_text(text)
    return path


def try_(w, *a):
    return subprocess.run(list(a), cwd=w, env=E, capture_output=True, text=True)


def commit(w, *a):
    return try_(w, sys.executable, "tools/records.py", "commit", "--thread", "WB-1", *a)


def by_hand(w, path, text, *more):
    """A commit past the hooks, as a clone without them would make it."""
    put(w, path, text)
    sh(w, "git", "add", "--", path, e=E)
    sh(w, "git", "commit", "-q", "--no-verify", "-m", "record WB-1: by hand\n\nAgent: g\nThread: WB-1", *more, e=E)
    return sh(w, "git", "rev-parse", "HEAD")


def main_has(w, path):
    sh(w, "git", "fetch", "-q", "origin", "main")
    return sh(w, "git", "show", f"origin/main:{path}", check=False)


def subjects(w, ref="HEAD", *a):
    return sh(w, "git", "log", "--format=%s", "--no-merges", *a, ref).split("\n")


@pytest.fixture
def two(clones):  # noqa: F811
    one, other = clones
    for w in clones:
        rec(w, E, "brief")                                                                     # as a session's start does
    return one, other


def on_main(w, path, text):
    """A commit of someone else's on main."""
    sh(w, "git", "fetch", "-q", "origin", "main")
    sh(w, "git", "checkout", "-q", "--detach", "origin/main")
    by_hand(w, path, text)
    sh(w, "git", "push", "-q", "origin", "HEAD:main", e=E)


# ---------------------------------------------------------------------- records commit
def test_a_record_is_written_on_main_and_the_branch_gets_no_commit_of_it(two):
    w, _ = two
    rec(w, E, "set", "WB-1", "next=go on")
    r = commit(w, "-m", "next step")
    assert r.returncode == 0 and "landed 1 commit(s) on main" in r.stdout, r.stdout + r.stderr
    assert 'next: go on' in main_has(w, ITEM) and "go on" in (w / ITEM).read_text()
    assert "record WB-1: next step" in subjects(w, "origin/main") and "Landed-From" not in sh(w, "git", "log", "-1", "--format=%B", "origin/main")
    assert sh(w, "git", "rev-parse", "HEAD") == sh(w, "git", "rev-parse", "origin/main")          # nothing of its own: it simply moved up
    assert sh(w, "git", "status", "--porcelain", "--", "docs", "cybertron2") == ""


def test_records_and_code_together_part_ways(two):
    w, _ = two
    rec(w, E, "set", "WB-1", "next=both")
    put(w, CODE, "X = 1\n")
    r = commit(w, "-m", "both", "--type", "fix", CODE)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "next: both" in main_has(w, ITEM) and main_has(w, CODE) == ""
    assert "record WB-1: both" in subjects(w, "origin/main")
    assert subjects(w, "origin/main..HEAD") == ["fix WB-1: both"]
    assert sh(w, "git", "log", "--format=", "--name-only", "--no-merges", "origin/main..HEAD") == CODE
    assert sh(w, "git", "status", "--porcelain", "--", "docs", "cybertron2") == ""
    assert try_(w, "git", "push", "-q", "origin", "HEAD").returncode == 0


def test_a_branch_is_never_given_mains_code_by_a_record(two):
    w, other = two
    put(w, CODE, "HELD = 1\n")
    commit(w, "-m", "code", CODE)
    on_main(other, "cybertron2/new_engine.py", "NEW = 1\n")
    on_main(other, "docs/cybertron2/items/QC-1.md", (other / "docs/cybertron2/items/QC-1.md").read_text() + "theirs\n")
    put(w, CODE, "HALF = 1\n")                                                                 # code in hand, not committed
    rec(w, E, "set", "WB-1", "next=held")
    r = commit(w, "-m", "held", put(w, NOTE, "a note\n"))
    assert r.returncode == 0, r.stdout + r.stderr
    assert not (w / "cybertron2/new_engine.py").exists() and (w / CODE).read_text() == "HALF = 1\n"
    assert "theirs" in (w / "docs/cybertron2/items/QC-1.md").read_text() and "next: held" in (w / ITEM).read_text()
    assert main_has(w, NOTE) == "a note" and (w / NOTE).read_text() == "a note\n"
    assert sh(w, "git", "status", "--porcelain", "--", "docs", "cybertron2") == f"M {CODE}"                                # (the leading space is stripped)
    assert subjects(w)[0].startswith("upkeep: the records as main has them")
    assert try_(w, "git", "push", "-q", "origin", "HEAD").returncode == 0                      # main's own text may be pushed
    assert try_(w, sys.executable, "tools/records.py", "on-main", "origin/main").returncode == 0


def test_a_clash_commits_nothing_and_leaves_both_versions_to_settle(two):
    w, other = two
    on_main(other, NOTE, "theirs\n")
    rec(w, E, "set", "WB-1", "next=kept")
    r = commit(w, "-m", "mine", put(w, NOTE, "mine\n"))
    assert r.returncode and "Nothing was committed" in r.stderr and NOTE in r.stderr
    text = (w / NOTE).read_text()
    assert "<<<<<<<" in text and "theirs" in text and "mine" in text and "next: kept" in (w / ITEM).read_text()
    assert main_has(w, NOTE) == "theirs" and "kept" not in main_has(w, ITEM)
    r = commit(w, "-m", "mine", NOTE)
    assert r.returncode and "still in" in r.stderr                                             # not settled yet
    r = commit(w, "-m", "mine", put(w, NOTE, "theirs\nmine\n"))
    assert r.returncode == 0 and main_has(w, NOTE) == "theirs\nmine" and "next: kept" in main_has(w, ITEM), r.stdout + r.stderr


def test_two_at_once_both_reach_main(two):
    ps = []
    for w in two:
        put(w, f"docs/cybertron2/proposals/{w.name}.md", "x\n")
        ps.append(subprocess.Popen([sys.executable, "tools/records.py", "commit", "-m", w.name, "--thread", "WB-1", f"docs/cybertron2/proposals/{w.name}.md"],
                                   cwd=w, env=E, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
    assert [p.wait() for p in ps] == [0, 0], [p.stdout.read() for p in ps]
    assert main_has(two[0], "docs/cybertron2/proposals/one.md") and main_has(two[0], "docs/cybertron2/proposals/two.md")


def test_when_main_refuses_they_go_by_a_pull_request_and_stay_in_the_files(two, tmp_path):
    w, _ = two
    put(w, CODE, "x\n")
    assert rec(w, E, "new", "W", "--title", "registered first: that goes to main too")
    h = tmp_path / "origin.git/hooks/update"
    h.write_text('#!/bin/sh\n[ "$1" != refs/heads/main ]\n')
    h.chmod(0o755)
    r = commit(w, "-m", "refused", put(w, NOTE, "a note\n"))
    assert r.returncode == 0 and "push to main was refused" in r.stdout, r.stdout + r.stderr
    sh(w, "git", "fetch", "-q", "origin")
    assert sh(w, "git", "show", "origin/claude/one-records:" + NOTE) == "a note" and (w / NOTE).read_text() == "a note\n"


def test_a_file_taken_away_beside_a_new_one_and_a_path_that_is_not_there(two):
    """One missing path, and git added nothing: the new file was left out, and the commit said it had landed (1 Jan)."""
    w, _ = two
    commit(w, "-m", "one", put(w, NOTE, "x\n"))
    sh(w, "git", "rm", "-q", NOTE)
    other = put(w, "docs/cybertron2/proposals/new.md", "new\n")
    r = commit(w, "-m", "swap", other, NOTE)
    assert r.returncode == 0 and main_has(w, other) == "new" and main_has(w, NOTE) == "", r.stdout + r.stderr
    r = commit(w, "-m", "typo", "docs/cybertron2/proposals/nwe.md")
    assert r.returncode and "no such file: docs/cybertron2/proposals/nwe.md" in r.stderr


# ---------------------------------------------------------------------- the hooks
def test_a_commit_of_records_typed_by_hand_is_refused_with_the_command_to_use(two):
    w, _ = two
    sh(w, "git", "add", put(w, NOTE, "x\n"), e=E)
    r = try_(w, "git", "commit", "-m", "record WB-1: x")
    assert r.returncode and NOTE in r.stderr and "python3 tools/records.py commit" in r.stderr and "claude/one" in r.stderr
    sh(w, "git", "reset", "-q")
    (w / NOTE).unlink()
    sh(w, "git", "rm", "-q", ITEM)                                                             # taking one away is a change too
    assert try_(w, "git", "commit", "-m", "x").returncode


@pytest.mark.parametrize("path", [CODE, "docs/review/99/chart.svg", "docs/cybertron2/wiki/a.md", "CLAUDE.md"])
def test_what_is_no_record_is_let_through(two, path):
    w, _ = two
    sh(w, "git", "add", put(w, path, "x\n"), e=E)
    assert try_(w, "git", "commit", "-qm", "build WB-1: x").returncode == 0 and try_(w, "git", "push", "-q", "origin", "HEAD").returncode == 0


def test_on_main_itself_and_merging_main_are_let_through(two):
    w, other = two
    sh(w, "git", "checkout", "-q", "main")
    sh(w, "git", "add", put(w, NOTE, "x\n"), e=E)
    assert try_(w, "git", "commit", "-qm", "record WB-1: x").returncode == 0 and try_(w, "git", "push", "-q", "origin", "main").returncode == 0
    by_hand(other, CODE, "x\n")
    sh(other, "git", "fetch", "-q", "origin")
    r = try_(other, "git", "merge", "--no-edit", "origin/main")
    assert r.returncode == 0 and try_(other, "git", "push", "-q", "origin", "HEAD").returncode == 0, r.stderr


def test_a_merge_settled_by_hand_is_let_through(two):
    w, other = two
    by_hand(w, NOTE, "mine\n")
    on_main(other, NOTE, "theirs\n")
    sh(w, "git", "fetch", "-q", "origin")
    assert try_(w, "git", "merge", "origin/main").returncode
    sh(w, "git", "add", put(w, NOTE, "both\n"), e=E)
    assert try_(w, "git", "commit", "-qm", "upkeep: merged").returncode == 0


def test_a_push_of_records_is_refused_until_they_are_landed(two):
    w, _ = two
    by_hand(w, NOTE, "x\n")
    by_hand(w, CODE, "x\n")
    r = try_(w, "git", "push", "-q", "origin", "HEAD")
    assert r.returncode and NOTE in r.stderr and "python3 tools/records.py land" in r.stderr and CODE not in r.stderr
    assert sh(w, "git", "ls-remote", "origin", "refs/heads/claude/one") == ""
    rec(w, E, "land")
    assert main_has(w, NOTE) == "x" and try_(w, "git", "push", "-q", "origin", "HEAD").returncode == 0


def test_a_branch_that_holds_old_records_on_github_can_still_push_code(two):
    w, _ = two
    by_hand(w, NOTE, "old\n")
    sh(w, "git", "push", "-q", "--no-verify", "origin", "HEAD", e=E)
    by_hand(w, CODE, "x\n")
    assert try_(w, "git", "push", "-q", "origin", "HEAD").returncode == 0
    assert try_(w, "git", "push", "-q", "origin", "--delete", "claude/one").returncode == 0


def test_someone_elses_hook_is_left_alone(two):
    w, _ = two
    h = w / ".git/hooks/pre-push"
    h.write_text("#!/bin/sh\nexit 0\n")
    rec(w, E, "brief")
    assert h.read_text() == "#!/bin/sh\nexit 0\n"


# ---------------------------------------------------------------------- the pull request's check
def checked(w):
    sh(w, "git", "fetch", "-q", "origin", "main")
    return try_(w, sys.executable, "tools/records.py", "on-main", "origin/main")


def test_a_pull_request_with_records_fails_until_they_are_landed(two):
    w, _ = two
    by_hand(w, CODE, "x\n")
    assert checked(w).returncode == 0
    by_hand(w, NOTE, "x\n")
    r = checked(w)
    assert r.returncode == 1 and NOTE in r.stdout and "records.py land" in r.stdout
    rec(w, E, "land")
    assert checked(w).returncode == 0


def test_a_pull_request_of_records_alone_passes(two):
    w, _ = two
    by_hand(w, NOTE, "x\n")
    assert checked(w).returncode == 0


# ---------------------------------------------------------------------- sync
def test_sync_takes_mains_records_where_the_two_clash_and_keeps_the_code(two):
    w, other = two
    on_main(other, NOTE, "one\n")
    put(w, CODE, "X = 1\n")
    commit(w, "-m", "code", CODE)
    rec(w, E, "sync", "--alone")
    on_main(other, NOTE, "two\n")
    on_main(other, "cybertron2/new_engine.py", "NEW = 1\n")
    r = try_(w, sys.executable, "tools/records.py", "sync")
    assert r.returncode == 0, r.stdout + r.stderr
    assert (w / NOTE).read_text() == "two\n" and (w / CODE).read_text() == "X = 1\n" and (w / "cybertron2/new_engine.py").exists()
    assert sh(w, "git", "status", "--porcelain", "--", "docs", "cybertron2") == ""


def test_a_pull_request_with_a_record_main_has_moved_past_passes(two):
    w, other = two
    by_hand(w, CODE, "x\n")
    by_hand(w, NOTE, "draft\n")
    by_hand(w, NOTE, "final\n")                                                                 # main gets the last one alone, as a record of several is landed
    on_main(other, NOTE, "final\n")
    assert checked(w).returncode == 0
