"""Which runs belong to which experiment (DE-2), and which make up a comparison of models (DE-4): the table docs/cybertron2/experiments.yaml,
read, checked, and published beside the run catalogue as charts/experiments.json for the website to group by.

A comparison has three layers: a setup (a world, who the model plays there, each model's runs), a set (setups compared together, with the
runs that count fixed), and the models, chosen on the page.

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
CEILINGS = ROOT / "docs/cybertron2/ceilings.json"                               # the most each world's founders could become
FILE = "charts/experiments.json"
STATUS = ("running", "paused", "done", "stopped")
PLAYS = ("everyone", "heads")
ROLES = {"arms": "arm", "references": "reference", "pilots": "pilot"}         # and `void`: {run: why it says nothing}


def load(path=None) -> dict:
    """The table as the website reads it: {areas, worlds, experiments: [{id, area, title, question, status, write_up, runs: [{run, arm, role, note}]}],
    setups: {id: {world, plays, peoples, ceiling, runs: [{run, models: [one, or one a people]}]}}, sets: {id: {title, question, note, day,
    score (left out: share of the ceiling; ratio: against Haiku 5.5), setups, models, counts: {setup: [run]}, pilots}}, ceilings: {name: {founders, alive, person_days}}}."""
    import yaml
    t = yaml.safe_load(Path(path or TABLE).read_text())
    out = []
    for i, x in (t.get("experiments") or {}).items():
        runs = [{"run": r, "arm": arm, "role": role} for k, role in ROLES.items() for arm, rs in (x.get(k) or {}).items() for r in rs]
        runs += [{"run": r, "arm": None, "role": "void", "note": why} for r, why in (x.get("void") or {}).items()]
        out.append({"id": i, **{k: x.get(k) for k in ("area", "title", "question", "status", "write_up", "note")}, "runs": runs})
    setups = {i: {**x, "runs": [{"run": r, "models": [m.strip() for m in str(key).split("/")]} for key, rs in (x.get("runs") or {}).items() for r in rs]}
              for i, x in (t.get("setups") or {}).items()}
    return {"areas": t.get("areas") or {}, "worlds": t.get("worlds") or {}, "experiments": out, "setups": setups, "sets": t.get("sets") or {},
            "ceilings": json.loads(CEILINGS.read_text())["ceilings"]}


def _runs(t: dict) -> set:
    """Every run the table places somewhere."""
    return ({r["run"] for x in t["experiments"] for r in x["runs"]} | {r["run"] for x in t.get("setups", {}).values() for r in x["runs"]}
            | {r for x in t.get("sets", {}).values() for r in x.get("pilots") or ()})


def _comparisons(t: dict, known=None, catalog=None) -> list:
    """What is wrong with the setups and sets; with the catalogue ({run: its line}), also a run filed under a model that did not play it."""
    from cybertron2.engine.tables import said
    out, setups = [], t.get("setups", {})
    for i, x in setups.items():
        peoples, names = x.get("peoples") or [], [r["run"] for r in x["runs"]]
        if not x.get("world") or x.get("plays") not in PLAYS:
            out.append(f"setup {i}: needs a world, and plays: {' or '.join(PLAYS)}")
        c = x.get("ceiling")
        if peoples and c is not None and (not isinstance(c, dict) or set(c) != set(peoples)):
            out.append(f"setup {i}: its ceiling must be one a people")
        out += [f"setup {i}: no ceiling called {n!r}" for n in (c.values() if isinstance(c, dict) else [c] if c else []) if n not in t["ceilings"]]
        out += [f"setup {i}: {n} is in it twice" for n in sorted({n for n in names if names.count(n) > 1})]
        for r in x["runs"]:
            if len(r["models"]) != max(1, len(peoples)):
                out.append(f"setup {i}: {r['run']} needs {max(1, len(peoples))} model(s), one a people")
                continue
            line = (catalog or {}).get(r["run"])
            for p, m in zip(peoples or [None], r["models"], strict=True) if line else ():
                seats = line["roles"].get(p or "all") or {}
                heads, others = ({said(q) for q in seats.get(s) or ()} for s in ("head", "other"))
                if heads != {m} or others - {m if x["plays"] == "everyone" else "Haiku 5.5"}:
                    out.append(f"setup {i}: {r['run']} is filed under {m}{f' for the {p}' if p else ''}, but was played by heads {sorted(heads)}, others {sorted(others)}")
        out += [f"setup {i}: {n} is not a run on the Hub" for n in names if known is not None and n not in known]
    for i, x in t.get("sets", {}).items():
        out += [f"set {i}: no {k}" for k in ("title", "question", "day", "setups", "models") if not x.get(k)]
        out += [f"set {i}: no setup {s!r}" for s in x.get("setups") or () if s not in setups]
        for s, rs in (x.get("counts") or {}).items():
            here = {r["run"] for r in setups[s]["runs"]} if s in (x.get("setups") or ()) and s in setups else set()
            out += [f"set {i}: {r} counts in {s}, which has no such run" for r in rs if r not in here]
        there = {m for s in x.get("setups") or () for r in setups.get(s, {"runs": []})["runs"] for m in r["models"]}
        out += [f"set {i}: no runs of {m}" for m in x.get("models") or () if m not in there]
        out += [f"set {i}: {n} is not a run on the Hub" for n in x.get("pilots") or () if known is not None and n not in known]
    return out


def problems(t: dict, known=None, catalog=None) -> list:
    out = _comparisons(t, known, catalog)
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
    return sorted(set(known) - _runs(t) - set(declared))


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
        catalog = {r["name"]: r for r in json.loads(fs.cat(f"datasets/{repo}/charts/catalog.json"))["runs"]}
    except FileNotFoundError:
        catalog = {}
    t = load()
    bad, left = problems(t, known, catalog), unsorted(t, known, [n for n, r in catalog.items() if r.get("declared")])
    print(f"{len(t['experiments'])} experiments, {len(t['setups'])} setups, {len(t['sets'])} sets; {len(known)} runs on the Hub, {len(left)} in none" + (": " + ", ".join(left) if left else ""))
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
