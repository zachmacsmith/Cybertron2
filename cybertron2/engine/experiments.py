"""Which runs belong to which experiment (DE-2): the table docs/cybertron2/experiments.yaml, read, checked, and published beside the run
catalogue as charts/experiments.json for the website to group by.

    python -m cybertron2.engine experiments           check the table against the runs on the Hub; list those in no experiment
    python -m cybertron2.engine experiments --push    and publish it

A run may be in several experiments. A run can also say its own at its start (`run --experiment ID --arm ARM`), which the catalogue
carries as `declared`; the table wins where the two differ."""
from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TABLE = ROOT / "docs/cybertron2/experiments.yaml"
FILE = "charts/experiments.json"
STATUS = ("running", "paused", "done", "stopped")
ROLES = {"arms": "arm", "references": "reference", "pilots": "pilot"}         # and `void`: {run: why it says nothing}


def load(path=None) -> dict:
    """The table as the website reads it: {areas, worlds, experiments: [{id, area, title, question, status, write_up, runs: [{run, arm, role, note}]}]}."""
    import yaml
    t = yaml.safe_load(Path(path or TABLE).read_text())
    out = []
    for i, x in (t.get("experiments") or {}).items():
        runs = [{"run": r, "arm": arm, "role": role} for k, role in ROLES.items() for arm, rs in (x.get(k) or {}).items() for r in rs]
        runs += [{"run": r, "arm": None, "role": "void", "note": why} for r, why in (x.get("void") or {}).items()]
        out.append({"id": i, **{k: x.get(k) for k in ("area", "title", "question", "status", "write_up", "note")}, "runs": runs})
    return {"areas": t.get("areas") or {}, "worlds": t.get("worlds") or {}, "experiments": out}


def problems(t: dict, known=None) -> list:
    out = []
    for x in t["experiments"]:
        i, names = x["id"], [r["run"] for r in x["runs"]]
        out += [f"{i}: no {k}" for k in ("title", "question") if not x.get(k)]
        if x.get("area") not in t["areas"]:
            out.append(f"{i}: its area {x.get('area')!r} is not one of {', '.join(t['areas'])}")
        if x.get("status") not in STATUS:
            out.append(f"{i}: its status {x.get('status')!r} is not one of {', '.join(STATUS)}")
        out += [f"{i}: {n} is in it twice" for n in sorted({n for n in names if names.count(n) > 1})]
        out += [f"{i}: {n} is not a run on the Hub" for n in names if known is not None and n not in known]
    return out


def unsorted(t: dict, known, declared=()) -> list:
    return sorted(set(known) - {r["run"] for x in t["experiments"] for r in x["runs"]} - set(declared))


def check_id(i: str) -> str:
    """An experiment named at a run's start must be in the table: a slip of the keys would leave the run unsorted."""
    ids = [x["id"] for x in load()["experiments"]]
    if i not in ids:
        raise SystemExit(f"no experiment {i!r} in {TABLE.relative_to(ROOT)}: add it there first, or use one of: {', '.join(ids)}")
    return i


def _edited() -> int:
    """When the table was last changed: its last commit, or now if it has changes not committed."""
    git = lambda *a: subprocess.run(["git", *a, "--", str(TABLE)], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    return int(time.time()) if git("status", "--porcelain") else int(git("log", "-1", "--format=%ct") or 0)


def main(push=False, repo=None) -> int:
    from cybertron2.infra import publish as P
    from huggingface_hub import HfApi, HfFileSystem
    repo, fs = repo or P.default_repo(), HfFileSystem()
    known = [p["name"].split("/")[-1] for p in fs.ls(f"datasets/{repo}/runs", detail=True) if p["type"] == "directory"]
    try:
        declared = [r["name"] for r in json.loads(fs.cat(f"datasets/{repo}/charts/catalog.json"))["runs"] if r.get("declared")]
    except FileNotFoundError:
        declared = []
    t = load()
    bad, left = problems(t, known), unsorted(t, known, declared)
    print(f"{len(t['experiments'])} experiments; {len(known)} runs on the Hub, {len(left)} in none" + (": " + ", ".join(left) if left else ""))
    for b in bad:
        print(f"  problem: {b}")
    if bad or not push:
        return 1 if bad else 0
    ours = _edited()
    try:
        theirs = json.loads(fs.cat(f"datasets/{repo}/{FILE}")).get("edited", 0)
    except FileNotFoundError:
        theirs = 0
    if theirs > ours:
        raise SystemExit("the table on the Hub is newer than this one (this checkout is behind): nothing uploaded")
    HfApi().upload_file(path_or_fileobj=json.dumps({"edited": ours, **t}, ensure_ascii=False, separators=(",", ":")).encode(), path_in_repo=FILE,
                        repo_id=repo, repo_type="dataset", commit_message=f"experiments ({len(t['experiments'])})")
    print(f"published: {FILE}")
    return 0
