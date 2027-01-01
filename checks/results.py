"""What the trials gave, kept (D4-136): one line a try, by engine, and a page that sets them against the list of mechanics.

python3 -m checks results                     the page docs/cybertron2/trials/README.md, written again
python3 -m checks results add FILE... [--push] [--note WORDS]   the tries in a `trials --json` file; --push also keeps their runs, in the data set's folder trials/

A line is never changed. Tries are compared only where the trial's world is the same (`world`, a mark of it): a changed world begins a new series."""
from __future__ import annotations

import collections
import datetime
import hashlib
import json
import os
import tempfile
from pathlib import Path

from checks.trials import LEVELS, levels, world

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "docs/cybertron2/trials"
KEPT = ("trial", "level", "model", "n", "done", "steps", "error")


def mechanics() -> dict:
    """{name: {owner, kind, does, rows, needs, trials}}"""
    import yaml
    return {m: dict(zip(("owner", "kind", "does", "rows", "needs", "trials"), v, strict=True))
            for m, v in yaml.safe_load(Path(__file__).with_name("mechanics.yaml").read_text()).items()}


def mark_of(spec, apart=("seed", "name")) -> str:
    """The trial's world as it was played, whoever played it: its seed and the models are not part of it."""
    s = {k: v for k, v in spec.items() if k not in apart}
    s["agents"] = {n: {k: v for k, v in a.items() if k != "model"} for n, a in s["agents"].items()}
    return hashlib.sha256(json.dumps(s, sort_keys=True).encode()).hexdigest()[:10]


def line(row, note=None) -> dict:
    """One try, as kept: what it gave, and which engine and world gave it, both read from its own run."""
    from checks.journal import Journal
    from cybertron2.infra import versions as VN
    out = {k: row[k] for k in KEPT if row.get(k) is not None or k == "done"}
    d = Path(row["dir"])
    try:
        j = Journal(d)
        prov = json.loads(j.meta.get("provenance") or "{}")
        mark = VN.mark(prov.get("modules"))
        known = {VN.mark(v.get("files")): n for n, v in VN.versions().items()}
        out |= {"commit": str(prov.get("git") or "")[:12], "engine": mark, "version": known.get(mark), "world": mark_of(json.loads(d.with_name(d.name + ".json").read_text())),
                "calls": row.get("calls", 0)}
        out["run"] = f"{row['trial'].replace(' ', '_')}.{row['level']}.{row['model']}.{row['n']}.{hashlib.sha256(json.dumps([out, prov, row.get('acts')], default=str).encode()).hexdigest()[:6]}"
    except FileNotFoundError:
        out["run"] = None
    return out | {"on": str(datetime.datetime.now(datetime.UTC).date())} | ({"note": note} if note else {})


def add(files, here=HERE, note=None, push=False) -> list:
    """The tries of these files written down; those already there are left alone."""
    new, runs = [], {}
    have = {x["run"] for x in kept(here)}
    for f in files:
        for row in json.loads(Path(f).read_text()):
            x = line(row, note)
            if x["run"] and x["run"] in have:
                continue
            new.append(x)
            runs[x["run"]] = row["dir"]
    if push and runs:
        upload({k: v for k, v in runs.items() if k})
    here.mkdir(parents=True, exist_ok=True)
    by = collections.defaultdict(list)
    for x in new:
        by[x.get("version") or x.get("engine") or "unknown"].append(x | ({"kept": True} if push and x["run"] else {}))
    for v, xs in by.items():
        with (here / f"{v}.jsonl").open("a") as out:
            out.writelines(json.dumps(x, ensure_ascii=False) + "\n" for x in xs)
    return new


def upload(runs) -> None:
    """The runs, through the same export and privacy gate as any published run, into the data set's folder trials/."""
    from cybertron2.engine import exchange as X
    from cybertron2.infra import publish as P
    private = X._private()
    with tempfile.TemporaryDirectory() as d:
        root = Path(d) / "trials"
        for name, at in runs.items():
            X.export(at, root, redact=private).rename(root / name)
        hits = X.scan(root, private) if private else []
        if hits:
            raise SystemExit(f"privacy gate: private strings found in {hits[:5]}: nothing uploaded")
        if not os.environ.get("HF_TOKEN"):
            raise SystemExit("HF_TOKEN is not set: the runs cannot be kept")
        from huggingface_hub import HfApi
        HfApi().upload_folder(repo_id=P.default_repo(), repo_type="dataset", folder_path=d, allow_patterns=["trials/**"], commit_message=f"trials ({len(runs)} tries)")


def kept(here=HERE) -> list:
    return [json.loads(x) for p in sorted(here.glob("*.jsonl")) for x in p.read_text().splitlines() if x.strip()]


def page(rows, ms=None) -> str:
    from checks.trials.run import every
    ms, ts = ms or mechanics(), {t.name: t for t in every()}
    now = {(t.name, lv): mark_of(world(t, lv)) for t in ts.values() for lv in levels(t)}
    by = collections.defaultdict(list)
    for r in rows:
        by[(r["trial"], r["model"], r.get("version") or r.get("engine") or "unknown", r["level"], r.get("world"))].append(r)
    L = ["# What the trials gave", "", "Made by `python3 -m checks results`; do not edit. Each try is a line in a file by engine beside this page (D4-136). Two tries show what can happen, not how often.", "",
         f"{len(rows)} tries of {len({r['trial'] for r in rows})} trials. {sum(bool(m['trials']) for m in ms.values())} of {len(ms)} mechanics are in a trial.", "",
         "## Trials", "", "A level reads *passed of tried*. For a goal of several steps, the days are when each try finished.", "",
         "| Trial | Played by | Engine | " + " | ".join(LEVELS) + " |", "|---|---|---|" + "---|" * len(LEVELS)]
    for trial, model, engine in sorted({k[:3] for k in by}):
        cells = []
        for lv in LEVELS:
            bits = []
            for k, rs in by.items():
                if k[:4] != (trial, model, engine, lv):
                    continue
                ran = [r for r in rs if r["done"] is not None]
                days = [str(r["steps"][-1][1]) for r in ran if r.get("steps") and r["steps"][-1][1]]
                bits.append(f"{sum(r['done'] for r in ran)} of {len(ran)}" + (f", day {', '.join(days)}" if days else "")
                            + (f"; {len(rs) - len(ran)} could not run" if len(ran) < len(rs) else "")
                            + ("" if trial not in ts or k[4] == now.get((trial, lv)) else " (an earlier world)" if (trial, lv) in now else " (a level since dropped)"))
            cells.append("; ".join(bits))
        L.append(f"| {trial} | {model} | {engine} | " + " | ".join(cells) + " |")
    L += ["", "## Mechanics", "", "| Owner | Mechanic | What it does | Kind | In the trials |", "|---|---|---|---|---|"]
    L += [f"| {m['owner']} | {n} | {m['does']} | {m['kind']} | {', '.join(m['trials']) or '**none**'} |" for n, m in ms.items()]
    return "\n".join(L) + "\n"


def main(args) -> int:
    here = Path(args.dir) if args.dir else HERE
    if args.what == "add":
        new = add(args.files, here, args.note, args.push)
        print(f"{len(new)} tries written down" + (", and their runs kept" if args.push else ""))
    (here / "README.md").write_text(page(kept(here)))
    print(here / "README.md")
    return 0
