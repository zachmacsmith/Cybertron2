"""The scheduler (DA-16, wave 1.2): events at a day and a time within it, run in order; the day's steps recurring on it; its
borders (only the run and branching use it)."""
import ast
import pathlib

from cybertron2.engine import branch as BR, scheduler as SC


def test_events_run_by_day_then_time_then_the_order_they_were_put_on():
    s = SC.Scheduler()
    s.at(1, 500, "b")
    s.at(0, 900, "a")
    s.at(1, 500, "c")
    s.at(1, 100, "first of day 1")
    assert [(e.day, e.name) for e in s.run(5)] == [(0, "a"), (1, "first of day 1"), (1, "b"), (1, "c")]


def test_a_recurring_event_comes_again_each_day_until_the_end():
    s = SC.Scheduler()
    s.at(2, 10, "tick", every=1)
    s.at(3, 5, "once")
    assert [(e.day, e.name) for e in s.run(5)] == [(2, "tick"), (3, "once"), (3, "tick"), (4, "tick")]


def test_the_days_steps_keep_their_order_and_the_journal_reads_the_same_one():
    s = SC.Scheduler()
    s.daily(3)
    got = [e.name for e in s.run(5)]
    one = [n for n, _, _ in SC.DAY]
    assert got == one + one
    assert SC.STEPS == ("dawn", "decide", "talk.0", "work", "evening", "settle", "night", "memory")     # the journal's keys
    keys = [f"d{d}.{n}" for d in (0, 1) for n in SC.STEPS]
    assert sorted(keys, key=BR.order) == keys                                                         # branching's order is the run's


def _imports_scheduler(path) -> bool:
    try:
        tree = ast.parse(path.read_text(errors="ignore"))
    except SyntaxError:
        return False
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom) and n.module == "cybertron2.engine" and any(a.name == "scheduler" for a in n.names):
            return True
        if isinstance(n, (ast.Import, ast.ImportFrom)) and "cybertron2.engine.scheduler" in (
                [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module or ""]):
            return True
    return False


def test_only_the_run_and_branching_use_the_scheduler():
    root = pathlib.Path(__file__).resolve().parents[1]
    users = sorted(str(p.relative_to(root)) for d in ("cybertron2", "c2viz", "tools") for p in (root / d).rglob("*.py")
                   if _imports_scheduler(p))
    assert users == ["cybertron2/engine/branch.py", "cybertron2/engine/run.py"], users
