"""Leads (checks/leads.py; WR-9, D4-130, D4-131): what waits for a verdict, what speaks again, and a fixed bug's checks run again."""
import json

from checks import leads as L
from tests.test_journal_rules import CASES

V = {"rule": "goods", "kind": "destroy *", "verdict": "bug", "bug": "B1", "rate": 0.01, "why": "read", "by": "x", "on": "1 Jan"}


def run(name="r1", commit="aaa", n=1, looked=100, kind="destroy grain from stock", rule="goods"):
    ex = [{"day": 1, "who": "Ann", "what": "took it"}]
    return {"run": name, "commit": commit, "rules": "x", "looked": {rule: looked}, "not_checked": {},
            "found": [{"rule": rule, "kind": kind, "n": n, "people": 1, "examples": ex}] if n else []}


def waits(reads, vs, fixed=None):
    return [x["waits"] for x in L.leads(reads, vs, fixed)]


def test_runs_of_one_commit_are_one_lead_with_all_they_looked_at():
    got = L.leads([run(), run("r2", n=3), run("r3", n=0), run("r4", "bbb")], [])
    assert [(x["commit"], x["n"], x["looked"], len(x["runs"])) for x in got] == [("aaa", 4, 300, 2), ("bbb", 1, 100, 1)]
    assert waits([run()], []) == ["new"]


def test_a_known_bug_is_quiet_until_it_is_fixed_or_far_commoner():
    assert waits([run()], [V]) == [""]
    assert waits([run()], [V], lambda b, c: c == "aaa") == ["B1 is marked as fixed here"]
    assert waits([run(n=9)], [V]) == [""]                                                 # nine times commoner, but of too few to say
    assert waits([run(n=90, looked=1000)], [V]) == ["9 times commoner than when judged"]


def test_what_is_not_known_keeps_waiting_and_a_commits_own_verdict_goes_first():
    assert waits([run()], [{**V, "verdict": "not known"}]) == ["not known"]
    assert waits([run(), run(commit="bbb")], [{**V, "verdict": "not known", "commit": "bbb"}, V]) == ["not known", ""]


def test_a_verdict_on_a_whole_rule_or_without_a_reason_is_refused():
    assert L.faults([V]) == []
    assert len(L.faults([{**V, "kind": "*"}])) == 1
    assert len(L.faults([{**V, "why": "", "verdict": "fine"}])) == 2


def test_a_fixed_bugs_checks_say_still_there_gone_or_cannot_tell(monkeypatch):
    runs = {"still": run("still", n=2), "gone": run("gone", n=0, looked=1000), "few": run("few", n=0, looked=50), "never": run("never", n=0, looked=0),
            "other": run("other", kind="transfer grain from hands")}
    monkeypatch.setattr(L, "read", lambda p, only=None: runs[p])
    said = {x["run"]: L.says(x, 0.01) for x in L.recheck("B1", list(runs), [V])}
    assert said["still"].startswith("STILL THERE: 2 of 100")
    assert said["gone"].startswith("gone") and said["few"].startswith("CANNOT TELL") and said["never"].startswith("CANNOT TELL")
    assert L.recheck("B1", ["other"], [V])[0]["new_kinds"] == ["transfer grain from hands"]   # the fault may have changed its look
    assert L.recheck("B2", list(runs), [V]) == []


def test_only_trusted_rules_make_leads(monkeypatch):
    bad = CASES["goods"][0]
    bad.path = L.Path("r")
    bad.meta = {"provenance": json.dumps({"git": "a" * 40})}
    monkeypatch.setattr(L, "Journal", lambda p: bad)
    got = L.read("r")
    assert got["commit"] == "a" * 12 and [f["rule"] for f in got["found"]] == ["goods"] and "milk" not in got["looked"]
    monkeypatch.setitem(L.R.STATE, "goods", "trial")
    assert not L.read("r")["found"]


def test_the_nightly_reads_new_runs_first_and_one_that_fails_stops_nothing(monkeypatch, tmp_path):
    (tmp_path / "older.txt").write_text("long_ago\n")
    L.save({**run("stale"), "rules": "before"}, tmp_path)
    L.save({**run("fresh"), "rules": L.stamp()}, tmp_path)
    monkeypatch.setattr(L, "published", lambda: ["bad", "fresh", "good", "long_ago", "stale", "zzz"])
    monkeypatch.setattr(L, "fetch", lambda r, d: r)

    def read(r, only=None):
        if r == "bad":
            raise OSError("no journal")
        return {**run(r), "rules": L.stamp()}
    monkeypatch.setattr(L, "read", read)
    done, left, failed = L.read_new(tmp_path, most=3)
    assert done == ["good", "zzz"] and left == ["stale"] and list(failed) == ["bad"]
