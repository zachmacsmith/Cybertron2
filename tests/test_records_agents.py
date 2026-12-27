"""The registry of agents (WR-5): an unknown session's first record gives it a code; two that race get two; every commit names its
agent; subagents are logged under it. Played on clones of a scratch bare repository, never on the real main."""
import json
import os
import subprocess
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOOLS = [f"tools/{n}" for n in os.listdir(os.path.join(ROOT, "tools")) if n.startswith("records")]


def env(session, **kw):
    e = {k: v for k, v in os.environ.items() if not k.startswith(("RECORDS_", "CLAUDE"))}
    return {**e, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid", "GIT_COMMITTER_NAME": "t",
            "GIT_COMMITTER_EMAIL": "t@example.invalid", "CLAUDE_CODE_REMOTE_SESSION_ID": session, "CLAUDECODE": "1", **kw}


def sh(cwd, *a, e=None, check=True):
    r = subprocess.run(list(a), cwd=cwd, env=e or env("setup"), capture_output=True, text=True)
    assert not check or r.returncode == 0, f"{a}: {r.stderr or r.stdout}"
    return r.stdout.strip()


def rec(cwd, e, *a, check=True):
    return sh(cwd, sys.executable, "tools/records.py", *a, e=e, check=check)


@pytest.fixture
def clones(tmp_path):
    """Two clones of one bare repository holding this tree with four items, and the tools as they stand in this checkout."""
    origin, one = tmp_path / "origin.git", tmp_path / "one"
    sh(tmp_path, "git", "init", "-q", "--bare", "-b", "main", str(origin))
    sh(tmp_path, "git", "init", "-q", "-b", "main", str(one))
    for d in ("docs/cybertron2/items/_views", "docs/cybertron2/agents", "docs/cybertron2/proposals", "tools", "cybertron2/infra"):
        os.makedirs(one / d)
    keep = ["docs/cybertron2/items/WR-5.md", "docs/cybertron2/items/D2-280.md", "docs/cybertron2/agents/R.md",
            "docs/cybertron2/agents/A.md", "cybertron2/__init__.py", "cybertron2/infra/__init__.py", "cybertron2/infra/privacy.py", ".gitattributes"]
    keep += [f"docs/cybertron2/items/_views/{n}.md" for n in ("OPEN", "WORK", "DECISIONS")] + TOOLS
    for f in keep:
        text = open(os.path.join(ROOT, f)).read()
        if f.endswith("R.md"):
            text = "\n".join(l for l in text.split("\n") if not l.startswith("sessions:"))
        (one / f).write_text(text.replace('parent: ["WR-4"]\n', ""))
    (one / "docs/cybertron2/items/WB-1.md").write_text("---\nid: WB-1\nkind: thread\ntitle: t\nstate: active\nseq: 1\n---\n**t**\n")
    (one / "docs/cybertron2/items/QC-1.md").write_text("---\nid: QC-1\nkind: ask\ntitle: q\nstate: open\nseq: 1\n---\n**q**\n")
    sh(one, sys.executable, "tools/records.py", "render")
    sh(one, "git", "add", "-A")
    sh(one, "git", "commit", "-q", "-m", "upkeep: start")
    sh(one, "git", "remote", "add", "origin", str(origin))
    sh(one, "git", "push", "-q", "-u", "origin", "main")
    sh(tmp_path, "git", "clone", "-q", str(origin), str(tmp_path / "two"))
    for w in (one, tmp_path / "two"):
        sh(w, "git", "checkout", "-q", "-b", f"claude/{w.name}")
    return one, tmp_path / "two"


def test_a_first_record_gives_a_code_past_every_one_in_use(clones):
    one, _ = clones
    i = rec(one, env("s1"), "new", "W", "--title", "first")
    assert i == "WD-1"                                        # A and R are cards, B and C are in ids alone
    assert rec(one, env("s1"), "new", "Q", "--title", "x", "--parent", i) == "QD-1"
    card = sh(one, "git", "show", "origin/main:docs/cybertron2/agents/D.md")
    assert "name: agent-D" in card and "s1" not in card       # landed, and the session's id is not in it
    assert "D  agent-D" in rec(one, env("s1"), "agents")


def test_two_that_race_get_two_codes(clones):
    ps = [subprocess.Popen([sys.executable, "tools/records.py", "new", "W", "--title", w.name], cwd=w, env=env(w.name),
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for w in clones]
    out = [p.communicate() for p in ps]
    assert all(p.returncode == 0 for p in ps), out
    assert {o[0].strip() for o in out} == {"WD-1", "WE-1"}, out


def test_the_loser_of_a_race_takes_the_next_code(clones, monkeypatch):
    """The race forced: the other clone registers between this one's look at main and its push."""
    one, two = clones
    (one / "race.py").write_text(
        "import sys, subprocess, os\nsys.path.insert(0, 'tools')\nimport records as R, records_agents as A\n"
        "push, n = A._push_one, []\n"
        "def slow(*a):\n    n.append(1)\n    if len(n) == 1:\n        subprocess.run([sys.executable, 'tools/records.py', 'whoami', 'other'],"
        f" cwd={str(two)!r}, env={{**os.environ, 'CLAUDE_CODE_REMOTE_SESSION_ID': 's2'}}, check=True)\n    return push(*a)\n"
        "A._push_one = slow\nprint('mine', A.register('me')['code'], len(n))\n")
    assert sh(one, sys.executable, "race.py", e=env("s1")).split("\n")[-1] == "mine E 2"
    assert "other" in sh(one, "git", "show", "origin/main:docs/cybertron2/agents/D.md")


def test_an_older_agent_keeps_its_code_and_a_second_of_its_name_gets_another(clones):
    one, two = clones
    assert rec(one, env("s1"), "whoami", "critic").startswith("critic (ids WR-n")
    assert rec(two, env("s2"), "whoami", "critic").startswith("critic (ids WD-n")
    for f in ("records-card.json", "records-agent"):          # a rebuilt container: known again by its session alone
        os.remove(one / ".git" / f)
    assert rec(one, env("s1"), "whoami").startswith("critic (ids WR-n")


def test_commits_name_their_agent_even_typed_by_hand(clones):
    one, _ = clones
    e = env("s1")
    rec(one, e, "whoami", "tester")
    (one / "docs/cybertron2/proposals/x.md").write_text("# X\n")
    rec(one, e, "commit", "-m", "x", "--thread", "WR-5", "docs/cybertron2/proposals/x.md")
    body = sh(one, "git", "log", "-1", "--format=%(trailers)")
    assert "Agent: tester" in body and "Agent-Code: D" in body and "Thread: WR-5" in body
    sh(one, "git", "commit", "-q", "--allow-empty", "-m", "by hand", e=e)
    assert "Agent-Code: D" in sh(one, "git", "log", "-1", "--format=%(trailers)")
    sh(one, "git", "commit", "-q", "--allow-empty", "-m", "a person", e={k: v for k, v in e.items() if k != "CLAUDECODE"})
    assert "Agent" not in sh(one, "git", "log", "-1", "--format=%B")


def test_subagents_are_logged_once_and_a_private_task_line_is_withheld(clones, tmp_path):
    one, _ = clones
    d = tmp_path / "cfg/projects/p/sess/subagents"
    os.makedirs(d)
    (d / "agent-a1.meta.json").write_text(json.dumps({"agentType": "Explore", "description": "Find the hearth code", "model": "haiku"}))
    (d / "agent-a2.meta.json").write_text(json.dumps({"agentType": "Explore", "description": "Mail someone@example.com about it"}))
    e = env("s1", CLAUDE_CONFIG_DIR=str(tmp_path / "cfg"), CLAUDE_CODE_SESSION_ID="sess", CLAUDE_CODE_USER_EMAIL="someone@example.com")
    for k in "xy":
        (one / f"docs/cybertron2/proposals/{k}.md").write_text(k)
        rec(one, e, "commit", "-m", k, "--thread", "WR-5", f"docs/cybertron2/proposals/{k}.md")
    rows = [json.loads(x) for x in sh(one, "git", "show", "origin/main:docs/cybertron2/agents/D.subagents.jsonl").split("\n")]
    assert sorted(r["id"] for r in rows) == ["D.1", "D.2"]
    by = {r["task"]: r for r in rows}
    assert by["Find the hearth code"]["model"] == "small" and by["Find the hearth code"]["threads"] == ["WR-5"]
    assert "(withheld by the privacy scan)" in by
