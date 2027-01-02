"""Invariants of a run that no counter can stand in for (WB-4, from neon's invariant proposal §3 and §4C):

- crash and resume at every step: a run paused after any committed step and resumed in a fresh process ends exactly where the
  same run played straight through ends. Anything the engine keeps in memory and not in its checkpoint (a link restored on load,
  the runner's carried state) breaks it at the step where it is lost.
- two worlds in one process: two different worlds played day by day in turn, in the same process, end exactly as each does
  alone in a fresh process. A module-level table that survives from one world into the other breaks it.

Every world here is played by bots, with no model calls. The straight runs and each pause and resume run in their own process.
Eelmouth's every-step case is in tests/slow_tests.txt (nightly)."""
import io
import contextlib
import subprocess
import sys
from pathlib import Path

import pytest

from cybertron2.engine import run as R, scheduler as SC

ROOT = Path(__file__).resolve().parents[1]
WORLDS = {"valley_s5": ("cybertron2/specs/valley_s5.yaml", True),
          "eelmouth": ("cybertron2/specs/nutrition/eelmouth.yaml", "runs")}
# a world whose water bodies share one fish stock across parcels, which a checkpoint must link again on load (D2-229)
LINKED = {"river": ("cybertron2/specs/water/river.yaml", True)}
ALL = {**WORLDS, **LINKED}
DAYS = 2
STEPS = [f"d{d}.{s}" for d in range(DAYS) for s in SC.STEPS]
ENDS = ("state.json", "days.jsonl", "memory.jsonl")


def fresh(code: str) -> None:
    """Run engine code in a new Python process, as a restarted run would be."""
    r = subprocess.run([sys.executable, "-c", "from cybertron2.engine import run as R\n" + code], cwd=ROOT, capture_output=True,
                       text=True)
    assert r.returncode == 0, (r.stderr or r.stdout)[-2000:]


def start(name: str, out: Path, until: str | None = None) -> None:
    spec, bots = ALL[name]
    fresh(f"R.run({str(ROOT / spec)!r}, {str(out)!r}, days={DAYS}, bots={bots!r}, until={until!r})")


def ends(out: Path) -> dict:
    return {f: (out / f).read_text() for f in ENDS}


@pytest.fixture(scope="module")
def straight(tmp_path_factory):
    """Each world played straight through, once, in its own process (when a test first asks for it)."""
    class Straight(dict):
        def __missing__(self, name):
            out = tmp_path_factory.mktemp(f"straight_{name}")
            start(name, out)
            self[name] = ends(out)
            return self[name]
    return Straight()


def paused_and_resumed(straight, tmp_path, name, step):
    start(name, tmp_path, until=step)
    fresh(f"R.run(None, {str(tmp_path)!r}, mode='resume')")
    got = ends(tmp_path)
    for f in ENDS:
        assert got[f] == straight[name][f], f"{name}: paused after {step}, resumed: {f} differs from the straight run"


@pytest.mark.parametrize("step", STEPS)
def test_paused_after_any_step_and_resumed_in_a_fresh_process_the_run_ends_the_same(straight, tmp_path, step):
    paused_and_resumed(straight, tmp_path, "valley_s5", step)


@pytest.mark.parametrize("step", STEPS)
def test_eelmouth_paused_after_any_step_and_resumed_ends_the_same(straight, tmp_path, step):
    """The same on a world with the wild and water packs and the runs bots: about 4 CPU-minutes, so nightly (slow_tests.txt)."""
    paused_and_resumed(straight, tmp_path, "eelmouth", step)


@pytest.mark.parametrize("name", list(ALL))
def test_gone_on_from_a_days_checkpoint_in_a_fresh_process_the_run_ends_the_same(straight, tmp_path, name):
    """resume_last loads the world from the end of the last day done instead of playing the run again: the one path where
    anything not in the checkpoint (a link restored on load, D2-229) can be lost."""
    for d in range(DAYS - 1):
        start(name, tmp_path, until=f"d{d}.memory") if d == 0 else None
        fresh(f"R.run(None, {str(tmp_path)!r}, mode='resume_last', until={f'd{d + 1}.memory' if d + 1 < DAYS - 1 else None!r})")
    got = ends(tmp_path)
    for f in ENDS:
        assert got[f] == straight[name][f], f"{name}: gone on from a day's checkpoint: {f} differs from the straight run"


def test_two_worlds_played_in_turn_in_one_process_end_as_each_does_alone(straight, tmp_path):
    outs = {name: tmp_path / name for name in WORLDS}
    with contextlib.redirect_stdout(io.StringIO()):
        for d in range(DAYS):
            for name, (spec, bots) in WORLDS.items():           # Valley's day, then Eelmouth's, then Valley's next ...
                until = f"d{d}.memory" if d < DAYS - 1 else None
                if d == 0:
                    R.run(str(ROOT / spec), outs[name], days=DAYS, bots=bots, until=until)
                else:
                    R.run(None, outs[name], mode="resume", until=until)
    for name in WORLDS:
        got = ends(outs[name])
        for f in ENDS:
            assert got[f] == straight[name][f], f"{name}: played in turn with another world in one process: {f} differs"


def shared(s) -> list:
    """Where one record is held in two places in a world's state (a body's fish stock in each of its parcels, D2-229): the sets
    of paths that reach the same dict or list. Saving drops this; loading must make it again."""
    seen: dict = {}

    def walk(x, path):
        if isinstance(x, (dict, list)):
            first = id(x) not in seen
            seen.setdefault(id(x), []).append(path)
            if first:
                for k, v in (x.items() if isinstance(x, dict) else enumerate(x)):
                    walk(v, f"{path}/{k}")
    walk(s, "")
    return sorted(sorted(p) for p in seen.values() if len(p) > 1)


@pytest.mark.parametrize("name", list(ALL))
def test_a_world_restored_from_a_checkpoint_shares_what_the_live_world_shares(tmp_path, monkeypatch, name):
    """Independent of what the bots do: a run gone on from a day's checkpoint holds the same shared records as the same run
    played straight. (The bot runs above leave the river's fish alone, so an unlinked stock would not show in their output.)"""
    worlds = []

    class Kept(R.World):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            worlds.append(self)
    monkeypatch.setattr(R, "World", Kept)
    spec, bots = ALL[name]
    with contextlib.redirect_stdout(io.StringIO()):
        R.run(str(ROOT / spec), tmp_path / "straight", days=DAYS, bots=bots)
        live = shared(worlds[-1].s)
        R.run(str(ROOT / spec), tmp_path / "gone_on", days=DAYS, bots=bots, until="d0.memory")
        R.run(None, tmp_path / "gone_on", mode="resume_last")
        restored = shared(worlds[-1].s)
    assert restored == live, f"{name}: shared records lost or made by loading a checkpoint: " \
                             f"{[p for p in live if p not in restored][:3]} / {[p for p in restored if p not in live][:3]}"
