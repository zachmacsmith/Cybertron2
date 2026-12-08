"""Reference bot runs: the overhaul's safety net, step 0.1 (proposals/overhaul_build_plan.md; DA-3, DA-8, DR-1).

Three worlds are played by bots, with no model calls. For each, the reference keeps:
- a hash of the world state at every committed step (by value: the state's keys sorted, so moving rows without changing a value
  does not count as a change; the journal itself keeps the engine's own order, which its iteration depends on, journal.py);
- the final world state in full (gzip), so a failure can name the fields that differ.

A structural change (code moved, behaviour unchanged) must leave every hash as it was. A redesign changes them on purpose: run
`python3 tests/reference_runs.py bless` and commit the new reference with the change, saying what changed and why (DR-1).

    python3 tests/reference_runs.py check [NAME ...]   # play and compare; exit 1 on a difference
    python3 tests/reference_runs.py bless [NAME ...]   # play and write the reference, printing what changed
"""
from __future__ import annotations

import gzip
import hashlib
import json
import sqlite3
import sys
import tempfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
HERE = Path(__file__).resolve().parent / "reference"

# name: (world file under cybertron2/specs, bots, days). Chosen 8 Dec (WA-8): the core prompt with a livelihood's bots; a world
# drawn by the generator; a farming village on the old prompt. Revisit when the standard worlds are chosen (Q-101).
WORLDS = {
    "eelmouth": ("nutrition/eelmouth.yaml", "runs", 6),
    "river": ("water/river.yaml", True, 6),
    "wenbridge": ("wenbridge.yaml", True, 6),
}


def canonical(x) -> bytes:
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def digest(x) -> str:
    return hashlib.sha256(canonical(x)).hexdigest()[:16]


def play(name: str, out: Path) -> tuple[dict, dict]:
    """Play a reference world with bots into `out`; return ({step: hash of the world}, the final world)."""
    from cybertron2.engine import run as R
    spec, bots, days = WORLDS[name]
    gate = R.start_gate
    R.start_gate = lambda spec, ungated=False: {"line": "gate: not checked (reference run)", "verdict": "not checked",
                                                "ungated": False, "refuse": [], "waived": []}
    try:
        R.run(str(ROOT / "cybertron2" / "specs" / spec), out, days=days, bots=bots)
    finally:
        R.start_gate = gate
    db = sqlite3.connect(str(out / "run.db"))
    try:
        rows = db.execute("SELECT s.step, c.z FROM steps s JOIN checkpoints c ON c.step = s.step AND c.attempt = s.attempt "
                          "WHERE s.status = 'committed' ORDER BY s.rowid").fetchall()
    finally:
        db.close()
    steps, final = {}, None
    for step, z in rows:
        final = json.loads(zlib.decompress(z).decode())["world"]
        steps[step] = digest(final)
    return steps, final


def _paths(a, b, path="", out=None, limit=20) -> list:
    """The first fields where two states differ."""
    out = [] if out is None else out
    if len(out) >= limit:
        return out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b), key=str):
            if k not in a or k not in b:
                out.append(f"{path}/{k}: {'added' if k not in a else 'removed'}")
            else:
                _paths(a[k], b[k], f"{path}/{k}", out, limit)
            if len(out) >= limit:
                break
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            _paths(x, y, f"{path}[{i}]", out, limit)
    elif canonical(a) != canonical(b):
        out.append(f"{path}: {json.dumps(a)[:60]} -> {json.dumps(b)[:60]}")
    return out


def stored(name: str) -> tuple[dict, dict] | tuple[None, None]:
    f, g = HERE / f"{name}.steps.json", HERE / f"{name}.final.json.gz"
    if not f.exists() or not g.exists():
        return None, None
    return json.loads(f.read_text()), json.loads(gzip.decompress(g.read_bytes()))


def compare(name: str, steps: dict, final: dict) -> list:
    """What differs from the reference: the first step whose state changed, and the fields that differ at the end."""
    ref_steps, ref_final = stored(name)
    if ref_steps is None:
        return [f"{name}: no reference stored (run: python3 tests/reference_runs.py bless {name})"]
    found = []
    if list(ref_steps) != list(steps):
        found.append(f"{name}: the steps differ: {len(ref_steps)} stored, {len(steps)} now")
    first = next((s for s in ref_steps if steps.get(s) != ref_steps[s]), None)
    if first:
        found.append(f"{name}: the world first differs after step {first}")
        found += [f"  {p}" for p in _paths(ref_final, final)]
    return found


def bless(name: str, steps: dict, final: dict) -> None:
    HERE.mkdir(exist_ok=True)
    (HERE / f"{name}.steps.json").write_text(json.dumps(steps, indent=0) + "\n")
    (HERE / f"{name}.final.json.gz").write_bytes(gzip.compress(canonical(final), 9, mtime=0))


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    cmd = argv.pop(0) if argv else "check"
    names = argv or list(WORLDS)
    bad = False
    for name in names:
        with tempfile.TemporaryDirectory() as tmp:
            steps, final = play(name, Path(tmp) / name)
        diff = compare(name, steps, final)
        if cmd == "bless":
            new = stored(name)[0] is None
            bless(name, steps, final)
            print(f"{name}: blessed ({len(steps)} steps)" + ("; the first reference" if new else "; it changed:" if diff else
                                                             "; unchanged"))
            for line in ([] if new else diff):
                print(line)
        else:
            print(f"{name}: " + ("differs" if diff else f"matches ({len(steps)} steps)"))
            for line in diff:
                print(line)
            bad = bad or bool(diff)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
