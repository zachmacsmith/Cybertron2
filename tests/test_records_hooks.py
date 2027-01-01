"""Which shell commands the commit check reads (D2-235): a commit, however it is typed, and not a script that holds the words."""
import json
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def refused(cmd):
    r = subprocess.run([sys.executable, "tools/records_hooks.py", "commit-check"], cwd=ROOT, capture_output=True, text=True, input=json.dumps({"tool_input": {"command": cmd}}))
    return "deny" in r.stdout


@pytest.mark.parametrize("cmd", [
    "git commit -m 'x'", 'git add -A && git commit -qm "x"', "cd /a; git -C /b commit -m x", "git -c user.name=t commit -m 'x'", "A=1 git commit --amend -m x",
    "git add a\ngit commit -m x", "git commit -q -F - <<'EOF'\nx\n\nno trailers\nEOF", "if true; then git commit -m x; fi"])
def test_a_commit_without_trailers_is_refused(cmd):
    assert refused(cmd)


@pytest.mark.parametrize("cmd", [
    "git log --oneline", "python3 - <<'EOF'\nsh(w, \"git\", \"add\", p)\ncommit(w, \"-m\", \"x\")\nEOF", "cat > t.py <<'PY'\ngit commit -m x\nPY\npython3 t.py",
    "grep -n 'git commit' CLAUDE.md", "git show HEAD --stat  # the last commit", "git commit -m 'build W-1: x\n\nAgent: a\nThread: WR-5'", "python3 tools/records.py commit -m x",
    "git log -1 --format=%B && gh api repos/a/b/commits"])
def test_what_is_no_bare_commit_is_let_through(cmd):
    assert not refused(cmd)
