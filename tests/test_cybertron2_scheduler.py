"""The scheduler (DA-16): events at a day and a time within it, run in order; the day's events recurring on it, grouped into the
journal's steps; its borders (only the run uses it)."""
import ast
import pathlib

from cybertron2.engine import branch as BR, day as DY, scheduler as SCH


def test_events_run_by_day_then_time_then_the_order_they_were_put_on():
    s = SCH.Scheduler()
    s.at(1, 500, "b")
    s.at(0, 900, "a")
    s.at(1, 500, "c")
    s.at(1, 100, "first of day 1")
    assert [(e.day, e.name) for e in s.run(5)] == [(0, "a"), (1, "first of day 1"), (1, "b"), (1, "c")]


def test_a_recurring_event_comes_again_each_day_until_the_end():
    s = SCH.Scheduler()
    s.at(2, 10, "tick", every=1)
    s.at(3, 5, "once")
    assert [(e.day, e.name) for e in s.run(5)] == [(2, "tick"), (3, "once"), (3, "tick"), (4, "tick")]


def test_the_days_events_keep_their_order_and_the_journal_reads_the_same_steps():
    s = SCH.Scheduler()
    s.daily(3, [(n, t, st) for n, t, st, _ in DY.DAY])
    got = [(e.name, e.step) for e in s.run(5)]
    one = [(n, st) for n, _, st, _ in DY.DAY]
    assert got == one + one
    assert DY.STEPS == ("dawn", "decide", "talk.0", "work", "evening", "settle", "night", "memory")     # the journal's keys
    night = [n for n, st in one if st == "night"]
    assert night[0] == "nightfall" and night[-1] == "night's record" and len(night) == 26              # the night's parts inside it
    assert night[night.index("night: growth") + 1] == "night: woods"                                  # the woods' own, after growth
    keys = [f"d{d}.{n}" for d in (0, 1) for n in DY.STEPS]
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


def test_only_the_run_uses_the_scheduler():
    root = pathlib.Path(__file__).resolve().parents[1]
    users = sorted(str(p.relative_to(root)) for d in ("cybertron2", "c2viz", "tools") for p in (root / d).rglob("*.py")
                   if _imports_scheduler(p))
    assert users == ["cybertron2/engine/run.py"], users
