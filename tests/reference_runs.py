"""Reference bot runs: the overhaul's safety net, step 0.1 (proposals/overhaul_build_plan.md; DA-3, DA-8, DR-1).

Eight worlds are played by bots, with no model calls. For each, the reference keeps:
- a hash of the world state at every committed step (by value: the state's keys sorted, so moving rows without changing a value
  does not count as a change; the journal itself keeps the engine's own order, which its iteration depends on, journal.py);
- the final world state in full (gzip), so a failure can name the fields that differ;
- prompt snapshots (step 0.2): for three people a world, the system prompt, the morning prompts of days 0 and 3, and the reply
  schema at the end, as text files, so a change to what agents read shows as a diff of its lines;
- the outcome counts (events by kind, acts refused, deaths; builder's, from WB-2), so a bless prints how behaviour moved and
  names any kind of event that no longer happens.

A structural change (code moved, behaviour unchanged) must leave every hash as it was. A redesign changes them on purpose: run
`python3 tests/reference_runs.py bless` and commit the new reference with the change, saying what changed and why (DR-1).

    python3 tests/reference_runs.py check [NAME ...]   # play and compare; exit 1 on a difference
    python3 tests/reference_runs.py bless [NAME ...]   # play and write the reference, printing what changed
"""
from __future__ import annotations

import difflib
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

# name: (world file from the repository's root, bots, days). Chosen 8 Dec (WA-8): the worlds Zach runs (8 Dec: "the ones used for
# monocultural runs or very big shared runs"): World 0b (a fixture copy of bench's), Fallowmere (m1, its Opus 5.5 arm: bots
# ignore the model) and the Scattering (m5), from bench's branch; the peoples world w4 and the multi-model runs world, both on
# the old prompt; Eelmouth with the runs bots. And two more: a world drawn by the generator, and a farming village on the old
# prompt. Revisit when the standard worlds are chosen (Q-101).
WORLDS = {
    "world0b": ("tests/fixtures/world0b_sonnet55.yaml", True, 6),
    "m1": ("cybertron2/specs/mono/mono_m1_opus55.yaml", True, 6),
    "m5": ("cybertron2/specs/mono/m5.yaml", True, 6),
    "w4": ("cybertron2/specs/peoples/w4.yaml", True, 6),
    "runs_models": ("cybertron2/specs/water/runs_models.yaml", True, 6),
    "eelmouth": ("cybertron2/specs/nutrition/eelmouth.yaml", "runs", 6),
    "river": ("cybertron2/specs/water/river.yaml", True, 6),
    "wenbridge": ("cybertron2/specs/wenbridge.yaml", True, 6),
}


def canonical(x) -> bytes:
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def digest(x) -> str:
    return hashlib.sha256(canonical(x)).hexdigest()[:16]


PEOPLE = 3                     # prompt snapshots for this many people a world: the first by name among those asked on day 0
TURNS = ("d0.decide", "d3.decide")


def play(name: str, out: Path) -> tuple[dict, dict, dict, dict]:
    """Play a reference world with bots into `out`; return ({step: hash of the world}, the final world, {file: prompt text},
    the outcome counts)."""
    from cybertron2.engine import run as R
    spec, bots, days = WORLDS[name]
    gate = R.start_gate
    R.start_gate = lambda spec, ungated=False: {"line": "gate: not checked (reference run)", "verdict": "not checked",
                                                "ungated": False, "refuse": [], "waived": []}
    try:
        R.run(str(ROOT / spec), out, days=days, bots=bots)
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
    return steps, final, prompts(out, final), outcomes(out)


def outcomes(out: Path) -> dict:
    """Events by kind, acts refused and deaths over the run (builder's counts, tools/arch_checks.py at 89c54c6b, WB-2)."""
    import collections
    db = sqlite3.connect(str(out / "run.db"))
    try:
        counts = collections.Counter(f"event {k}" for (k,) in db.execute("SELECT kind FROM events"))
    finally:
        db.close()
    counts["acts refused"] += 0
    counts["deaths"] += 0
    for line in (out / "turns.jsonl").read_text().splitlines():
        counts["acts refused"] += sum(1 for x in json.loads(line).get("results") or [] if str(x).startswith("Not done"))
    for line in (out / "days.jsonl").read_text().splitlines():
        counts["deaths"] += len(json.loads(line).get("deaths") or [])
    return dict(sorted(counts.items()))


def stored_outcomes(name: str) -> dict:
    f = HERE / f"{name}.outcomes.json"
    return json.loads(f.read_text()) if f.exists() else {}


def compare_outcomes(name: str, counts: dict) -> list:
    """The outcome counts that moved, and any kind of event that happened in the reference and no longer does."""
    ref = stored_outcomes(name)
    if not ref:
        return []
    moved = [(k, ref.get(k, 0), counts.get(k, 0)) for k in sorted(set(ref) | set(counts)) if ref.get(k, 0) != counts.get(k, 0)]
    found = [f"{name}: outcome {k}: {x} -> {y}" for k, x, y in moved]
    found += [f"{name}: NO LONGER HAPPENS: {k} ({x} in the reference)" for k, x, y in moved
              if x > 0 and y == 0 and k.startswith("event ")]
    return found


def prompts(out: Path, final: dict) -> dict:
    """The prompt snapshots: what three people read (from the journal) and the reply schema they would answer in (at the end)."""
    from cybertron2.engine import journal as JN
    from cybertron2.engine import prompt as PR
    from cybertron2.engine import waters as WA
    from cybertron2.engine.here import Here, Mind
    from cybertron2.engine.world import World
    db = out / "run.db"
    asked = JN.read(db, "SELECT key, agent, system_sha, message_sha FROM requests WHERE kind = 'decision' AND attempt = 1")
    people = sorted({a for k, a, _, _ in asked if k.startswith("d0.decide.")})[:PEOPLE]
    snap = {}
    for k, a, sys_sha, msg_sha in asked:
        if a not in people:
            continue
        step = ".".join(k.split(".")[:2])
        if step == "d0.decide" and sys_sha:
            snap[f"{a}.system.txt"] = JN.unblob(db, sys_sha)
        if step in TURNS and msg_sha:
            snap[f"{a}.{step}.txt"] = JN.unblob(db, msg_sha)
    w = World(json.loads((out / "run.json").read_text())["spec"])
    w.s = final
    WA.link(w)                                                       # a body's stock one record again (D2-229)
    for a in people:
        if a in w.s["people"]:
            snap[f"{a}.schema.json"] = json.dumps(PR.schema_for(Here(w, a), Mind(w, a)), indent=1, ensure_ascii=False)
    return {f: t for f, t in sorted(snap.items()) if t is not None}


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


def stored_prompts(name: str) -> dict:
    d = HERE / f"{name}.prompts"
    return {f.name: f.read_text() for f in sorted(d.iterdir())} if d.exists() else {}


def compare_prompts(name: str, snap: dict) -> list:
    """What differs in what agents read: each snapshot added, removed or changed, with the first lines of its diff."""
    ref, found = stored_prompts(name), []
    for f in sorted(set(ref) | set(snap)):
        if f not in snap or f not in ref:
            found.append(f"{name}: prompt snapshot {f} {'removed' if f not in snap else 'added'}")
        elif ref[f] != snap[f]:
            found.append(f"{name}: prompt snapshot {f} changed:")
            diff = difflib.unified_diff(ref[f].splitlines(), snap[f].splitlines(), "stored", "now", n=0, lineterm="")
            found += [f"    {line}" for line in list(diff)[2:14]]
    return found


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


def bless(name: str, steps: dict, final: dict, snap: dict, counts: dict) -> None:
    HERE.mkdir(exist_ok=True)
    (HERE / f"{name}.outcomes.json").write_text(json.dumps(counts, indent=0) + "\n")
    (HERE / f"{name}.steps.json").write_text(json.dumps(steps, indent=0) + "\n")
    (HERE / f"{name}.final.json.gz").write_bytes(gzip.compress(canonical(final), 9, mtime=0))
    d = HERE / f"{name}.prompts"
    d.mkdir(exist_ok=True)
    for f in d.iterdir():
        if f.name not in snap:
            f.unlink()
    for f, text in snap.items():
        (d / f).write_text(text)


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    cmd = argv.pop(0) if argv else "check"
    names = argv or list(WORLDS)
    bad = False
    for name in names:
        with tempfile.TemporaryDirectory() as tmp:
            steps, final, snap, counts = play(name, Path(tmp) / name)
        new_prompts = not stored_prompts(name)
        diff = (compare(name, steps, final) + compare_outcomes(name, counts)
                + ([] if new_prompts else compare_prompts(name, snap)))
        if cmd == "bless":
            new = stored(name)[0] is None
            bless(name, steps, final, snap, counts)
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
