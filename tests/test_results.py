"""The store of trial results (D4-136), the list of mechanics, and the rules the sorter's verdicts are held to (D4-135)."""
import json
import sys
from pathlib import Path

import pytest

from checks import leads as LD
from checks import results as RS
from checks.trials.run import every

ROOT = Path(__file__).resolve().parents[1]


def test_every_craft_and_act_is_in_one_mechanic():
    from cybertron2.engine import verbs
    from cybertron2.engine.data import MONUMENTS, TECHNIQUES
    ms = RS.mechanics()
    have = [r for m in ms.values() for r in m["rows"]]
    assert len(have) == len(set(have)), sorted(r for r in set(have) if have.count(r) > 1)
    want = {n for n, t in TECHNIQUES.items() if t.get("verb") != "modifier"} | set(verbs.HANDLERS)
    assert not want - set(have), f"in no mechanic of checks/mechanics.yaml: {sorted(want - set(have))}"
    assert not set(have) - want - set(MONUMENTS), "no such craft or act"
    assert not {n for m in ms.values() for n in m["needs"]} - set(ms), "needs a mechanic that is not listed"


def test_mechanics_name_trials_that_exist_and_every_trial_is_named():
    ms, ts = RS.mechanics(), {t.name for t in every()}
    named = {t for m in ms.values() for t in m["trials"]}
    assert named == ts
    assert all(m["kind"] in ("act", "process", "told") and m["does"] and m["owner"] for m in ms.values())


def row(**kw):
    return {"trial": "weir", "level": "wants", "model": "m", "n": 0, "done": True, "steps": [["built", 11]], "dir": "/nowhere", **kw}


def test_a_try_is_kept_once_and_an_old_world_is_named(tmp_path, monkeypatch):
    runs = iter("abcde")
    monkeypatch.setattr(RS, "line", lambda r, note=None: {**{k: r.get(k) for k in RS.KEPT}, "world": "old", "version": "2.6.1", "run": r["dir"]})
    f = tmp_path / "t.json"
    f.write_text(json.dumps([row(dir=next(runs)), row(dir=next(runs), done=False, steps=[["built", None]])]))
    assert len(RS.add([f], tmp_path)) == 2
    assert RS.add([f], tmp_path) == []
    page = RS.page(RS.kept(tmp_path))
    assert "| weir | m | 2.6.1 |  |  | 1 of 2, day 11 (an earlier world) |  |" in page


def test_the_world_mark_leaves_out_who_plays_and_the_seed():
    a = {"seed": 1, "days": 3, "agents": {"P": {"model": "x", "home": "h"}}}
    assert RS.mark_of(a) == RS.mark_of({"seed": 2, "days": 3, "agents": {"P": {"model": "y", "home": "h"}}})
    assert RS.mark_of(a) != RS.mark_of({**a, "days": 4})


# ---------------------------------------------------------------------- the sorter
WHY = "read three of them in the journal: the store was full and the page said so"


def lead(n=10, looked=100, **kw):
    return {"rule": "memory kept", "kind": "cut short", "commit": "c1", "n": n, "looked": looked, "waits": "new", "verdict": None, **kw}


def test_a_verdict_is_written_with_the_rate_it_was_judged_at(tmp_path):
    assert LD.judge("memory kept", "cut short", "bug", WHY, "sorter", [lead()], {"B-1"}, "B-1", here=tmp_path) == []
    v, = LD.verdicts(tmp_path)
    assert (v["rate"], v["n"], v["bug"]) == (0.1, 10, "B-1")


@pytest.mark.parametrize("kw,says", [({"verdict": "bug"}, "names no bug"), ({"verdict": "bug", "bug": "B-9"}, "not in the register"), ({"verdict": "false alarm", "why": "no"}, "say what was read"),
                                     ({"verdict": "false alarm", "bug": "B-1"}, "only a bug"), ({"verdict": "false alarm", "kind": "other"}, "no lead is")])
def test_a_verdict_without_its_grounds_is_refused(tmp_path, kw, says):
    a = {"kind": "cut short", "why": WHY, "bug": None, **kw}
    assert says in " ".join(LD.judge("memory kept", a["kind"], a["verdict"], a["why"], "sorter", [lead()], {"B-1"}, a["bug"], here=tmp_path))
    assert LD.verdicts(tmp_path) == []


def test_two_readers_who_differ_leave_it_not_known(tmp_path):
    LD.judge("memory kept", "cut short", "false alarm", WHY, "sorter", [lead()], {"B-1"}, here=tmp_path)
    LD.judge("memory kept", "cut short", "bug", WHY, "sorter", [lead()], {"B-1"}, "B-1", here=tmp_path, again=True)
    first, second = LD.verdicts(tmp_path)
    assert first["verdict"] == "false alarm" and second["verdict"] == "not known" and "bug" not in second and WHY in second["why"]
    assert LD.again(LD.verdicts(tmp_path)) == []                # judged again already


def test_not_known_is_not_asked_again_until_there_is_more_to_see():
    v = {"verdict": "not known", "n": 10}
    assert LD.due([lead(n=12, waits="not known", verdict=v)]) == []
    assert LD.due([lead(n=40, waits="not known", verdict=v)])
    assert LD.due([lead()]) and not LD.due([lead(waits="")])


def test_a_persons_verdict_is_never_given_out_again():
    vs = [{"rule": "r", "kind": str(k), "verdict": "bug", "by": "37.4"} for k in range(200)]
    assert LD.again(vs) == []
    got = LD.again([{**v, "by": "sorter"} for v in vs])
    assert 5 < len(got) < 45


# ---------------------------------------------------------------------- what the investigator takes up
def test_the_large_and_unsure_come_first_and_one_just_looked_into_waits():
    sys.path.insert(0, str(ROOT / "tools"))
    import records_register as RR
    bug = {"kind": "bug", "state": "open", "created": "2026-12-01"}
    ev = {"on": "2027-01-01", "by": "x", "says": "for", "strength": "seen", "where": "r, day 3", "what": "w"}
    items = {"B-1": {**bug, "size": "small", "sure": "suspected"}, "B-2": {**bug, "size": "large", "sure": "confirmed"}, "B-3": {**bug, "size": "large", "sure": "suspected"},
             "B-4": {**bug, "size": "large", "sure": "suspected", "evidence": [ev]}, "B-5": {**bug, "size": "large", "sure": "suspected", "state": "shut"}}
    assert RR.due_to_look(items, "2027-01-02") == ["B-3", "B-2", "B-1"]
    assert RR.due_to_look(items, "2027-02-02")[:2] == ["B-3", "B-4"]
