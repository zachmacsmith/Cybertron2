"""The one command that merges (DR-9): it refuses unless all-checks passed on the pull request's newest commit. GitHub is played by the test."""
import json
import os
import sys
import types

import pytest

sys.path.insert(0, os.path.join(os.path.abspath(os.path.dirname(__file__)), "..", "tools"))
import records as R  # noqa: E402

PR = {"state": "open", "draft": False, "mergeable": True}
GREEN = dict(all_checks="success", tests="success", records_tests="skipped")


def runs(**k):
    return [{"name": n.replace("_", "-"), "status": "completed" if c != "running" else "in_progress", "conclusion": None if c == "running" else c}
            for n, c in k.items()]


@pytest.mark.parametrize("pr, checks, why", [
    ({}, GREEN, None),
    ({}, {**GREEN, "tests": "failure"}, "tests failure"), ({}, {**GREEN, "all_checks": "running"}, "all-checks in_progress"),
    ({}, {**GREEN, "tests": "cancelled"}, "tests cancelled"), ({}, {"tests": "success"}, "all-checks has not run"), ({}, {}, "nor has anything else"),
    ({"mergeable": False}, GREEN, "conflicts with main"), ({"mergeable": None}, GREEN, "try again"),
    ({"state": "closed", "merged": True}, GREEN, "merged already"), ({"draft": True}, GREEN, "a draft")])
def test_what_stops_a_merge(pr, checks, why):
    got = R.merge_blocks({**PR, **pr}, runs(**checks))
    assert got == [] if why is None else why in "; ".join(got)


@pytest.mark.parametrize("tests, merges", [("failure", False), ("success", True)])
def test_only_a_green_one_is_sent(monkeypatch, tests, merges):
    sent = []

    def gh(a, **k):
        sent.append(a)
        out = {"check_runs": runs(**{**GREEN, "tests": tests})} if "check-runs" in a[2] else {**PR, "title": "x (WB-1)", "head": {"sha": "abc"}, "sha": "def"}
        return types.SimpleNamespace(returncode=0, stdout=json.dumps(out), stderr="")
    monkeypatch.setattr(R, "_repo_slug", lambda: "o/r")
    monkeypatch.setitem(sys.modules, "records_agents", types.SimpleNamespace(mine=lambda: {"name": "t", "code": "T"}))
    monkeypatch.setattr(R.subprocess, "run", gh)
    if merges:
        assert R.cmd_merge(1, "Merge it", "") == 0
        assert "sha=abc" in sent[-1] and any("Zach: \"Merge it\"" in x for x in sent[-1])       # the commit that was checked, and no newer
    else:
        with pytest.raises(SystemExit, match="stays open: not passed: tests failure"):
            R.cmd_merge(1, "Merge it", "")
        assert not any("PUT" in a for a in sent)
