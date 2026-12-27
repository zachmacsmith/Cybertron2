"""records land (WB-3; DR-2 (2)): the record commits of a code branch reach main, their record files only, the board kept from both
sides and the views rendered again; code stays on its branch; a commit is never landed twice. Played on a scratch clone whose
`origin` is a bare repository made from this one, so nothing outside the test is touched."""
import json
import os
import subprocess
import sys

import pytest


ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ENV = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="t",
           GIT_COMMITTER_EMAIL="t@example.invalid", RECORDS_AGENT="builder")


def sh(cwd, *a, check=True):
    r = subprocess.run(list(a), cwd=cwd, env=ENV, capture_output=True, text=True)
    if check and r.returncode:
        raise AssertionError(f"{a}: {r.stderr or r.stdout}")
    return r.stdout


def commit(cwd, msg, **files):
    for path, text in files.items():
        p = os.path.join(cwd, path.replace("__", "/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        mode = "a" if text.startswith("+") else "w"
        with open(p, mode) as f:
            f.write(text.lstrip("+"))
        sh(cwd, "git", "add", "--", p)
    sh(cwd, "git", "commit", "-q", "-m", msg)
    return sh(cwd, "git", "rev-parse", "HEAD").strip()


@pytest.fixture
def repo(tmp_path):
    # main as one parentless commit of this tree: pushable from a shallow checkout (CI's) too; it leaves a loose object only
    head = sh(ROOT, "git", "commit-tree", "HEAD^{tree}", "-m", "upkeep: the tree under test").strip()
    origin, work = tmp_path / "origin.git", tmp_path / "work"
    sh(tmp_path, "git", "init", "-q", "--bare", str(origin))
    sh(ROOT, "git", "push", "-q", str(origin), f"{head}:refs/heads/main")
    sh(origin, "git", "symbolic-ref", "HEAD", "refs/heads/main")
    sh(tmp_path, "git", "clone", "-q", "-b", "main", str(origin), str(work))
    for tool in [f"tools/{n}" for n in os.listdir(os.path.join(ROOT, "tools")) if n.startswith("records")]:                    # the tools as they are in this checkout, committed or not
        with open(os.path.join(ROOT, tool)) as f, open(os.path.join(work, tool), "w") as g:
            g.write(f.read())
    if sh(work, "git", "status", "--porcelain").strip():
        sh(work, "git", "add", "tools")
        sh(work, "git", "commit", "-q", "-m", "upkeep: the tools under test")
        sh(work, "git", "push", "-q", "origin", "main")
    sh(work, "git", "checkout", "-q", "-b", "claude/feature")
    return work


def land(work, *a):
    return subprocess.run([sys.executable, "tools/records.py", "land", *a], cwd=work, env=ENV, capture_output=True, text=True)


def test_land_takes_the_records_and_leaves_the_code(repo):
    work = repo
    board = "docs__coord__BOARD.md"
    rec = commit(work, "record WB-3: a note\n\nAgent: builder\nThread: WB-3", **{board: "+\n\nfrom the branch\n",
                                                                                   "docs__review__zz_land__note.md": "a note\n"})
    commit(work, "build WB-3: code\n\nAgent: builder\nThread: WB-3", **{"cybertron2__zz_land.py": "X = 1\n"})
    mixed = commit(work, "build WB-3: both\n\nAgent: builder\nThread: WB-3",
                   **{"cybertron2__zz_land2.py": "Y = 2\n", "docs__review__zz_land__two.md": "two\n"})
    # main moves on meanwhile, appending to the board too
    sh(work, "git", "checkout", "-q", "main")
    commit(work, "record WB-3: on main\n\nAgent: builder\nThread: WB-3", **{board: "+\n\nfrom main\n"})
    sh(work, "git", "push", "-q", "origin", "main")
    sh(work, "git", "checkout", "-q", "claude/feature")

    r = land(work)
    assert r.returncode == 0, r.stderr + r.stdout
    assert "landed 2 commit(s) on main" in r.stdout, r.stdout
    sh(work, "git", "fetch", "-q", "origin", "main")
    files = sh(work, "git", "ls-tree", "-r", "--name-only", "origin/main").split("\n")
    assert "docs/review/zz_land/note.md" in files and "docs/review/zz_land/two.md" in files
    assert "cybertron2/zz_land.py" not in files and "cybertron2/zz_land2.py" not in files     # the code stays here
    text = sh(work, "git", "show", "origin/main:docs/coord/BOARD.md")
    assert "from the branch" in text and "from main" in text                                    # both sides of the board
    log = sh(work, "git", "log", "origin/main", "-2", "--format=%B")
    assert f"Landed-From: {rec}" in log and f"Landed-From: {mixed}" in log
    assert "Thread: WB-3" in log
    sh(work, "git", "worktree", "prune")
    assert len(sh(work, "git", "worktree", "list").strip().split("\n")) == 1                  # the scratch worktree is gone

    again = land(work)                                                            # never twice
    assert again.returncode == 0 and "nothing to land" in again.stdout, again.stdout


def test_land_without_main_pushes_a_records_branch(repo):
    work = repo
    commit(work, "record WB-3: a note\n\nAgent: builder\nThread: WB-3", **{"docs__review__zz_land__note.md": "a note\n"})
    r = land(work, "--pr", "--no-pr")
    assert r.returncode == 0, r.stderr + r.stdout
    assert "pushed 1 commit(s) to claude/feature-records" in r.stdout
    assert sh(work, "git", "ls-remote", "origin", "refs/heads/main") == sh(work, "git", "ls-remote", "origin", "main")
    sh(work, "git", "fetch", "-q", "origin", "claude/feature-records")
    assert "zz_land/note.md" in sh(work, "git", "diff", "--name-only", "origin/main", "FETCH_HEAD")
    scope = subprocess.run([sys.executable, "tools/records.py", "scope", "origin/main"], cwd=work, env=ENV, capture_output=True,
                           text=True)
    assert scope.returncode == 0 and not scope.stdout.strip()                                    # records only


def test_scope_names_what_is_not_a_record(repo):
    work = repo
    commit(work, "build WB-3: code\n\nAgent: builder\nThread: WB-3", **{"cybertron2__zz_land.py": "X = 1\n",
                                                                        "docs__review__zz_land__note.md": "n\n"})
    r = subprocess.run([sys.executable, "tools/records.py", "scope", "origin/main"], cwd=work, env=ENV, capture_output=True, text=True)
    assert r.returncode == 1 and r.stdout.split() == ["cybertron2/zz_land.py"]


ITEM = "docs/cybertron2/items/WB-3.md"


def records(work, *a, stdin=None):
    return subprocess.run([sys.executable, *a], cwd=work, env=ENV, capture_output=True, text=True, input=stdin)


def stop(work, tmp_path):
    t = tmp_path / "t.jsonl"
    t.write_text(json.dumps({"type": "user", "timestamp": "2099-01-01T00:00:00Z", "message": {"content": "go"}}) + "\n"
                 + json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "Done."}]}}) + "\n")
    return records(work, "tools/records_hooks.py", "stopcheck", stdin=json.dumps({"transcript_path": str(t)})).stdout


def test_a_record_commit_reaches_main_by_itself(repo, tmp_path):
    work = repo
    os.makedirs(os.path.join(work, "docs/review/zz_land"))
    open(os.path.join(work, "docs/review/zz_land/n.md"), "w").write("n\n")
    r = records(work, "tools/records.py", "commit", "-m", "a note", "--thread", "WB-3", "--type", "record",
                "docs/review/zz_land/n.md")
    assert r.returncode == 0 and "landed 1 commit(s) on main" in r.stdout, r.stdout + r.stderr
    sh(work, "git", "fetch", "-q", "origin", "main")
    assert sh(work, "git", "show", "origin/main:docs/review/zz_land/n.md") == "n\n"
    assert stop(work, tmp_path) == ""


def test_records_left_behind_are_told_to_the_agent(repo, tmp_path):
    work = repo
    commit(work, "record WB-3: a note\n\nAgent: builder\nThread: WB-3", **{"docs__review__zz_land__note.md": "a note\n"})
    assert "a note" in json.loads(stop(work, tmp_path))["reason"]
    assert "1 commit(s) here hold records main lacks" in records(work, "tools/records.py", "brief").stdout
    assert land(work).returncode == 0
    assert stop(work, tmp_path) == ""
    out = records(work, "tools/records.py", "brief").stdout
    assert "main lacks" not in out and "this checkout lacks" not in out                          # its own, landed, is not news


def test_code_alone_and_old_records_are_not_left_behind(repo, tmp_path):
    work = repo
    with open(os.path.join(work, ITEM)) as f:
        old = f.read()
    sh(work, "git", "checkout", "-q", "main")
    commit(work, "record WB-3: moved on\n\nAgent: builder\nThread: WB-3", **{ITEM: "+\nmoved on\n"})
    sh(work, "git", "push", "-q", "origin", "main")
    sh(work, "git", "checkout", "-q", "claude/feature")
    commit(work, "build WB-3: code\n\nAgent: builder\nThread: WB-3", **{"cybertron2__zz_land.py": "X = 1\n"})
    commit(work, "record WB-3: there\n\nAgent: builder\nThread: WB-3", **{ITEM: old + "\nmoved on\n"})   # main's own text
    assert stop(work, tmp_path) == ""


def test_a_clash_is_said_and_the_commit_stands(repo):
    work = repo
    sh(work, "git", "checkout", "-q", "main")
    commit(work, "record WB-3: x\n\nAgent: builder\nThread: WB-3", **{"docs__review__zz_land__n.md": "theirs\n"})
    sh(work, "git", "push", "-q", "origin", "main")
    sh(work, "git", "checkout", "-q", "claude/feature")
    os.makedirs(os.path.join(work, "docs/review/zz_land"))
    open(os.path.join(work, "docs/review/zz_land/n.md"), "w").write("mine\n")
    r = records(work, "tools/records.py", "commit", "-m", "a note", "--thread", "WB-3", "--type", "record",
                "docs/review/zz_land/n.md")
    assert r.returncode == 0 and "NOT ON MAIN YET" in r.stdout and "n.md" in r.stdout, r.stdout + r.stderr
    assert "a note" in sh(work, "git", "log", "-1", "--format=%s")
    sh(work, "git", "fetch", "-q", "origin", "main")
    assert sh(work, "git", "show", "origin/main:docs/review/zz_land/n.md") == "theirs\n"
    # settled by merging main, as the message says: it lands as settled, once
    sh(work, "git", "merge", "-q", "origin/main", check=False)
    open(os.path.join(work, "docs/review/zz_land/n.md"), "w").write("theirs\nmine\n")
    sh(work, "git", "add", "-A")
    sh(work, "git", "commit", "-q", "--no-edit")
    r = land(work)
    assert r.returncode == 0 and "landed 1 commit(s)" in r.stdout, r.stdout + r.stderr
    sh(work, "git", "fetch", "-q", "origin", "main")
    assert sh(work, "git", "show", "origin/main:docs/review/zz_land/n.md") == "theirs\nmine\n"
    assert "Thread: WB-3" in sh(work, "git", "log", "-1", "--format=%B", "origin/main")
    assert "nothing to land" in land(work).stdout


def test_a_record_moved_to_a_path_that_is_no_record_is_not_deleted_from_main(repo):
    """Only the deletion landed, and 22 pages went from main (27 Dec)."""
    work = repo
    page = "".join(f"line {k} of a page\n" for k in range(30))
    commit(work, "record WB-3: a page\n\nAgent: builder\nThread: WB-3", **{
        "docs__review__zz_land__page.md": page, "docs__review__zz_land__again.md": "short\n", "docs__review__zz_land__old.md": "old\n"})
    assert land(work).returncode == 0
    os.makedirs(os.path.join(work, "docs/cybertron2/zz_wiki"))
    sh(work, "git", "mv", "docs/review/zz_land/page.md", "docs/cybertron2/zz_wiki/page.md")
    sh(work, "git", "rm", "-q", "docs/review/zz_land/again.md", "docs/review/zz_land/old.md")
    commit(work, "record WB-3: moved\n\nAgent: builder\nThread: WB-3", **{
        "docs__review__zz_land__note.md": "moved\n", "docs__cybertron2__zz_wiki__again.md": "written afresh, and at length\n"})
    r = land(work)
    assert r.returncode == 0 and "2 file(s) stay on main" in r.stdout and "page.md" in r.stdout, r.stdout + r.stderr
    sh(work, "git", "fetch", "-q", "origin", "main")
    files = sh(work, "git", "ls-tree", "-r", "--name-only", "origin/main").split("\n")
    assert {"docs/review/zz_land/page.md", "docs/review/zz_land/again.md", "docs/review/zz_land/note.md"} <= set(files)
    assert "docs/review/zz_land/old.md" not in files                                         # a plain deletion still lands
    assert "docs/cybertron2/zz_wiki/page.md" not in files
    assert "nothing to land" in land(work).stdout
