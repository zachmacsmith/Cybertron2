"""The worlds and their jobs (worlds.yaml), and what each exercises, measured: each playable world is played by bots for a few days and its
journal counted (acts, the primitives they come down to, and the kinds of event). Bots are not models: what none does may still be done."""
from __future__ import annotations

import contextlib
import io
import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
LIST, MEASURED = Path(__file__).with_name("worlds.yaml"), Path(__file__).with_name("worlds_measured.json")
FOLDERS = ("cybertron2/specs", "tests/fixtures")
NOT_WORLDS = {"cybertron2/specs/calibration/expectations.yaml"}


def files(root=ROOT) -> set:
    return {str(p.relative_to(root)) for d in FOLDERS for p in (root / d).rglob("*.yaml")} - NOT_WORLDS


def faults(listed, there, read=lambda f: (ROOT / f).read_text()) -> list:
    """What is wrong with the list, given the files there are."""
    jobs, worlds = set(listed["jobs"]), listed["worlds"]
    out = [f"{f}: not on the list: give it a job in checks/worlds.yaml" for f in sorted(there - set(worlds))]
    out += [f"{f}: on the list, and there is no such file" for f in sorted(set(worlds) - there)]
    for f, row in worlds.items():
        if not (isinstance(row, list) and len(row) == 3 and all(isinstance(x, str) and x.strip() for x in row)):
            out.append(f"{f}: wants three things: its job, its owner, and why it is there")
        elif row[0] not in jobs:
            out.append(f"{f}: {row[0]!r} is not a job ({', '.join(sorted(jobs))})")
        elif f in there:
            d = yaml.load(read(f), Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader)) or {}
            if (row[0] == "recipe") != ("agents" not in d and "base" not in d):
                out.append(f"{f}: is {'a recipe but has people' if row[0] == 'recipe' else 'not a recipe but has nobody in it'}")
    return out


def play(f, days) -> dict:
    """What one world exercises in a few days of bot play; run in its own process."""
    import collections

    from checks.journal import Journal
    from cybertron2.engine import run as R
    with tempfile.TemporaryDirectory() as out:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            R.run(str(ROOT / f), out, days=days, bots=True, ungated=True)
        j = Journal(out)
        return {"people": len(j.spec["agents"]), "acts": dict(sorted(collections.Counter(c.cause["verb"] for c in j.changes if c.cause.get("verb")).items())),
                "primitives": dict(sorted(collections.Counter(c.primitive for c in j.changes).items())),
                "events": dict(sorted(collections.Counter(e.kind for e in j.events).items()))}


def measure(days, jobs=4) -> int:
    listed = yaml.safe_load(LIST.read_text())["worlds"]
    todo = [f for f, r in listed.items() if r[0] != "recipe"]
    code = "import json, sys; from checks.worlds import play; print(json.dumps(play(sys.argv[1], int(sys.argv[2]))))"

    def one(f):
        r = subprocess.run([sys.executable, "-c", code, f, str(days)], cwd=ROOT, capture_output=True, text=True, check=False)
        return json.loads(r.stdout.strip().split("\n")[-1]) if r.returncode == 0 else {"failed": r.stderr.strip().split("\n")[-1][:200]}
    with ThreadPoolExecutor(jobs) as ex:
        got = dict(zip(todo, ex.map(one, todo), strict=True))
    MEASURED.write_text(json.dumps({"days": days, "worlds": got}, indent=1, sort_keys=True) + "\n")
    bad = [f"{f}: could not be played: {g['failed']}" for f, g in got.items() if "failed" in g]
    print("\n".join(bad) or f"{len(got)} worlds played {days} days")
    return 1 if bad else 0


def unexercised(measured) -> dict:
    """{kind: (done in no world, done in one world alone {what: world})}"""
    from cybertron2.engine import verbs as V
    from cybertron2.engine.world import PRIMITIVES
    out = {}
    for kind, every in (("acts", set(V.VERB)), ("primitives", set(PRIMITIVES)), ("events", set())):
        by = {}
        for f, g in measured["worlds"].items():
            for k in g.get(kind) or {}:
                by.setdefault(k, []).append(f)
        out[kind] = (sorted(every - set(by)), {k: v[0] for k, v in sorted(by.items()) if len(v) == 1})
    return out


def main(args) -> int:
    listed = yaml.safe_load(LIST.read_text())
    bad = faults(listed, files())
    print("\n".join(bad) or f"{len(listed['worlds'])} world files, each with one job")
    if bad:
        return 1
    if args.measure:
        return measure(args.days)
    for job in listed["jobs"]:
        here = [Path(f).stem for f, r in listed["worlds"].items() if r[0] == job]
        print(f"- {job} ({len(here)}): {', '.join(here)}")
    if MEASURED.exists():
        m = json.loads(MEASURED.read_text())
        print(f"\nMeasured over {m['days']} days of bot play (bots are not models):")
        for kind, (none, one) in unexercised(m).items():
            if none:
                print(f"- {kind} no world exercises ({len(none)}): {', '.join(none)}")
            print(f"- {kind} only one world exercises ({len(one)}): " + (", ".join(f"{k} ({Path(f).stem})" for k, f in one.items()) or "none"))
    return 0
