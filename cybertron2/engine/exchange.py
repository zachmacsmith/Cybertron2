"""Export, publish, import and fetch a run (spec/record/exchange.md, D1-1, D1-3, D1-4, D1-5; R5 of proposals/run_record.md).

    export RUN... --out DIR          DIR/<run>/journal/<table>.parquet (lossless, one to one with run.db), views/<table>.parquet
                                     (for analysis and a site), manifest.json (row counts and checksums), run.json
    import DIR --out RUN             rebuilds run.db exactly from the journal tables (checked against the manifest)
    publish RUN... [--push]          stages the export under runs/ with the dataset card, through the privacy
                                     gate (this machine's session, container, account and organisation ids and the account email
                                     replaced, then every text and every compressed blob scanned); uploads only with --push
    fetch RUN_ID [--revision R] --out RUN   downloads a published run (pinned to a dataset revision) and imports it

Export, import and replay reproduce the run byte for byte (tests/test_cybertron2_exchange.py).
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sqlite3
import time
import zlib
from pathlib import Path

from cybertron2.engine import farm as FM, journal as JN, views as VW

FOLDER = "runs"
SQL_TYPES = {"TEXT": "string", "INTEGER": "int64", "REAL": "float64", "BLOB": "binary"}
ID_VARS = ("CLAUDE_CODE_SESSION_ID", "CLAUDE_CODE_REMOTE_SESSION_ID", "CLAUDE_CODE_CONTAINER_ID", "CLAUDE_CODE_ACCOUNT_UUID",
           "CLAUDE_CODE_ORGANIZATION_UUID", "CLAUDE_CODE_USER_EMAIL")
COMPRESSED = {("blobs", "z"), ("checkpoints", "z"), ("parts", "z")}
# The files of a run from before the journal, and the dataset's card with a line per known run.
PRE_JOURNAL_FILES = ("run.json", "turns.jsonl", "rounds.jsonl", "days.jsonl", "perception.jsonl", "memory.jsonl", "state.json")   # those a run has   # (moved from the first prototype's publish_hf.py, 8 Dec)

CARD = """# Cybertron 2 runs: index

**These runs come from an experimental engine and are not comparable with the Cybertron 1 runs in zachmacsmith/charter-runs.** cybertron2 is a rewrite
in progress: the world is a graph of places, agents act only where they are, and they see only their own place (everything else
is a dated belief). Its physics, prompts and output format differ from the main engine's, it has no institutions or laws yet, and
nothing here is in `catalog.parquet` or the site. Treat each run as a probe of the mechanics, not a measurement.

Code and write-ups: https://github.com/zachmacsmith/Cybertron2 (`cybertron2/` and `docs/review/38_space_engine/`).

## Runs

| Run | World | Agents | Rounds | Cost | In one line |
|---|---|---|---|---|---|
{rows}

## Files in each run folder

- `run.json`: the spec, each agent's model and its system prompt.
- `turns.jsonl`: one line per agent and round: the turn prompt it saw, its reply (`why`: a few sentences on why it chose its actions;
  `actions`, `say`, `tell`, `note`), what each action did, usage.
- `rounds.jsonl` (older runs) or `days.jsonl`: one line per round or day: meals, shelter, deaths, the cold, fires, births.
- `perception.jsonl` and `memory.jsonl` (newer runs): what each agent noticed each day, and the memories each wrote itself.
- `state.json`: the final state, with every agent's knowledge store (what it saw where, and when).
- `report.md`: the generated summary.

Models were called through Claude Code (`claude -p`). The 5.5 models return no thinking text there, so `why` is the only view of
their intentions.
"""

SUMMARIES = {                                                         # one line per known run (the write-ups: review 38.01, 38.03)
    "wild_region_s7": "the wild region (seed 7): four villages on three frontiers after wild briefs 1 to 4b, autumn, 30 days, 37 people "
                      "(Fable 5.2 carrier, an Opus-only and a Haiku-only household): 29 alive of 38; Holtham starved (blight, murrain, wolves, "
                      "a bear); trade by pack ox between Corneby and Weirford, copper tools as currency; Stanmoor cut off (02zze)",
    "e2_labour": "Wenbridge, a year from summer, phase 2's labour rules on: 12 of 14 died; the world fed 2.7 of 12 as it stood, so it "
                 "cannot answer the labour question (38.64 §9)",
    "e2_nolabour": "the same, labour rules at zero: 9 of 14 died (38.64 §9)",
    "live_spring_seed7": "run 6's wild-pack village (Meadcombe and Brookford) after wild briefs 1 and 2, spring, 8 days: 16 of 19 "
                         "lived (3 elders of old age); snares, eel traps, shutting up against the fox, a deer drive, a snare-robbing "
                         "apology, a public appeal over green-cut barley (02zx)",
    "p1_brookend": "a small village fed far above its 8 people: all lived; trade around grain, millstones and ox, a hand mill to get "
                   "round the ox; nobody sowed (the lore named spring only); 137 fencing acts on a season clock (D4-114)",
    "p2_brookend": "Brookend after D4-114 (ox, fences, lore, room to build), 48 days planned, stopped at day 14: all lived, a "
                   "pregnancy; reaping too slow for the ripe window, so the harvest rotted and the summer resowing did not happen",
    "forest_households_seed1": "two households in a forest: they stocked up for winter; one starved on a risky hunt",
    "hills_and_forest_seed2": "two forest households and a hill household that cannot gather food: the raiders never raided; "
                              "they traded blades in good faith, and two starved",
}


def _pa():
    import pyarrow as pa
    import pyarrow.parquet as pq
    return pa, pq


def _sha(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _redactor(strings):
    strings = [s for s in strings if s and len(s) >= 6]

    def red(v):
        if not strings:
            return v
        if isinstance(v, str):
            for s in strings:
                v = v.replace(s, "<redacted>")
            return v
        return v
    return red


# ---------------------------------------------------------------------- export
def export(run, out, redact=()) -> Path:
    """A run's journal tables (lossless) and view tables, as Parquet, with a manifest."""
    pa, pq = _pa()
    run, out = Path(run), Path(out)
    dst = out / run.name
    if dst.exists():
        shutil.rmtree(dst)
    (dst / "journal").mkdir(parents=True)
    (dst / "views").mkdir()
    db = sqlite3.connect(str(run / "run.db"))
    db.execute("PRAGMA wal_checkpoint(FULL)")
    red = _redactor(redact)
    manifest = {"schema": JN.SCHEMA, "run": run.name, "exported": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "redacted": bool([s for s in redact if s]), "journal": {}, "views": {}}
    for table in JN.TABLES:
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name = ?", (table,)).fetchone():
            continue                                                            # (a run begun before the journal had it)
        cols = [(c[1], c[2].split()[0].upper() if c[2] else "TEXT") for c in db.execute(f"PRAGMA table_info({table})").fetchall()]
        rows = db.execute(f"SELECT {', '.join(c for c, _ in cols)} FROM {table} ORDER BY rowid").fetchall()
        data = {}
        for i, (c, t) in enumerate(cols):
            vals = [r[i] for r in rows]
            if (table, c) in COMPRESSED and redact:
                vals = [zlib.compress(red(zlib.decompress(v).decode()).encode(), 6) if v is not None else None for v in vals]
            elif t == "TEXT":
                vals = [red(v) for v in vals]
            data[c] = pa.array(vals, type=getattr(pa, SQL_TYPES.get(t, "string"))())
        f = dst / "journal" / f"{table}.parquet"
        # in small groups where the values are big: a reader takes a group whole, and one group of a gigabyte needs five times that in memory
        pq.write_table(pa.table(data), f, row_group_size={"checkpoints": 64, "parts": 2000, "blobs": 2000}.get(table, 100_000))
        manifest["journal"][table] = {"rows": len(rows), "columns": [c for c, _ in cols], "types": [t for _, t in cols], "sha256": _sha(f)}
    db.close()
    for name, rows in view_tables(run).items():
        f = dst / "views" / f"{name}.parquet"
        rows = [{k: (json.dumps(v) if isinstance(v, (dict, list)) else (red(v) if isinstance(v, str) else v)) for k, v in r.items()}
                for r in rows]
        pq.write_table(pa.Table.from_pylist(rows) if rows else pa.table({}), f)
        manifest["views"][name] = {"rows": len(rows), "sha256": _sha(f)}
    if (run / "run.json").exists():
        (dst / "run.json").write_text(red((run / "run.json").read_text()))
    (dst / "manifest.json").write_text(json.dumps(manifest, indent=1))
    return dst


def view_tables(run) -> dict:
    """The tables for analysis and a site, from the journal (regenerable): one row a day from each day's last checkpoint."""
    people, holdings, buildings, parcels, claims, messages = [], [], [], [], [], []
    for step in [s["step"] for s in VW.steps(run) if s["step"].endswith(".memory")]:
        day = int(step.split(".")[0][1:])
        cp = JN.checkpoint(Path(run) / "run.db", step)
        w = cp["world"]
        hh = {m: h for h, i in w["institutions"].items() for m in (i.get("members") or [])}
        for n, a in w["people"].items():
            people.append({"day": day, "name": n, "alive": a.get("alive"), "stage": a.get("stage"), "sex": a.get("sex"),
                           "household": hh.get(n), "at": a.get("at"), "road": (a.get("transit") or {}).get("road"),
                           "hunger": a.get("hunger"), "model": a.get("model"), "pregnant": a.get("pregnant") is not None,
                           "partner": a.get("partner")})
        for cid, c in w["containers"].items():
            for item, q in (c.get("goods") or {}).items():
                if q > 1e-9:
                    holdings.append({"day": day, "container": cid, "kind": c.get("kind"), "of": c.get("of"), "item": item, "qty": q})
        for bid, b in w["buildings"].items():
            buildings.append({"day": day, "id": bid, "name": b.get("name"), "node": b.get("node"), "parcel": b.get("parcel"),
                              "structure": b.get("structure"), "size": b.get("size"), "condition": b.get("condition"),
                              "fire": b.get("fire"), "warm": b.get("warm"), "fittings": b.get("fittings")})
        for pid, p in w["parcels"].items():
            parcels.append({"day": day, "id": pid, "node": p.get("node"), "cover": p.get("cover"), "size": p.get("size"),
                            "crop": (FM.main_crop(p) or {}).get("kind"),
                            "fertility": FM.field_fertility(p) if p.get("cover") == "field" else p.get("fertility"),
                            "res": {k: r.get("S") for k, r in (p.get("res") or {}).items()}})
        for cl in (w.get("claims") or {}).values():
            claims.append({"day": day, "thing": cl.get("thing"), "claimant": cl.get("claimant"), "rights": cl.get("rights"),
                           "grounds": cl.get("grounds"), "until": cl.get("until")})
        res = JN.unslim(((cp.get("runner") or {}).get("carry") or {}).get("results") or {}, Path(run) / "run.db")
        for who, lines in res.items():
            for line in lines:
                if line.startswith("You told "):
                    to, text = line[len("You told "):].split(":", 1)
                    messages.append({"day": day, "from": who, "to": to, "where": "private", "text": text.strip()})
                elif line.startswith("You said ("):
                    where, text = line[len("You said ("):].split("):", 1)
                    messages.append({"day": day, "from": who, "to": None, "where": where, "text": text.strip()})
    return {"people_days": people, "holdings": holdings, "buildings": buildings, "parcels": parcels, "claims": claims,
            "messages": messages, "calls": VW.calls(run), "layout": VW.layout(run), "frames": VW.frames(run)}


# ---------------------------------------------------------------------- import
def import_(src, out) -> Path:
    """run.db rebuilt exactly from exported journal tables (each file checked against the manifest first)."""
    _, pq = _pa()
    src, out = Path(src), Path(out)
    man = json.loads((src / "manifest.json").read_text())
    for table, m in man["journal"].items():
        if _sha(src / "journal" / f"{table}.parquet") != m["sha256"]:
            raise SystemExit(f"{table}.parquet does not match its manifest")
    out.mkdir(parents=True, exist_ok=True)
    for f in ("run.db", "run.db-wal", "run.db-shm"):
        (out / f).unlink(missing_ok=True)
    JN.Journal(out / "run.db").db.close()                                      # the tables, empty
    db = sqlite3.connect(str(out / "run.db"))
    for table, m in man["journal"].items():
        t = pq.read_table(src / "journal" / f"{table}.parquet").to_pydict()
        cols = m["columns"]
        rows = list(zip(*[t[c] for c in cols])) if cols and t else []
        db.executemany(f"INSERT INTO {table} ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})", rows)
        if len(rows) != m["rows"]:
            raise SystemExit(f"{table}: {len(rows)} rows, the manifest says {m['rows']}")
    db.commit()
    db.close()
    if (src / "run.json").exists():
        shutil.copy(src / "run.json", out / "run.json")
    return out


# ---------------------------------------------------------------------- publish and fetch
def _private() -> list:
    return [v for v in (os.environ.get(x, "") for x in ID_VARS) if len(v) >= 6]


def scan(root, strings) -> list:
    """The privacy gate for Parquet: every text value and every compressed blob read back and searched."""
    _, pq = _pa()
    hits = []
    for f in Path(root).rglob("*"):
        if not f.is_file():
            continue
        if f.suffix == ".parquet":
            t = pq.read_table(f).to_pydict()
            for col, vals in t.items():
                for v in vals:
                    if isinstance(v, bytes):
                        try:
                            v = zlib.decompress(v).decode()
                        except Exception:
                            continue
                    if isinstance(v, str) and any(s in v for s in strings):
                        hits.append(f"{f}:{col}")
                        break
        else:
            text = f.read_text(errors="ignore")
            if any(s in text for s in strings):
                hits.append(str(f))
    return hits


def publish(runs, staging=None, push=False, repo=None, viewer=None) -> Path:
    """Runs exported, checked and (with `push`) uploaded; then the website's viewer files for them (c2viz.site.viewer_publish), of
    finished runs only (`viewer` None), of every run (True) or of none (False)."""
    staging = Path(staging or f"out/_publish/cybertron2_{time.strftime('%Y%m%dT%H%M%S', time.gmtime())}")
    root = staging / FOLDER
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    private = _private()
    rows = []
    for r in map(Path, runs):
        if (r / "run.db").exists():
            export(r, root, redact=private)
        else:                                                                    # a run from before the journal: its files
            (root / r.name).mkdir()
            for f in PRE_JOURNAL_FILES:
                if (r / f).exists():
                    text = (r / f).read_text()
                    for s in private:
                        text = text.replace(s, "<redacted>")
                    (root / r.name / f).write_text(text)
        spec = json.loads((r / "run.json").read_text())["spec"] if (r / "run.json").exists() else {}
        days = [json.loads(x) for x in (r / "days.jsonl").read_text().splitlines()] if (r / "days.jsonl").exists() else []
        rows.append(f"| {r.name} | `{spec.get('name')}` | {len(spec.get('agents') or {})} | {len(days)} | "
                    f"${(days[-1].get('cost_usd', 0.0) if days else 0.0):.2f} | {SUMMARIES.get(r.name, '')} |")
    card = CARD.format(rows="\n".join(rows)) + """
## Runs with a journal (newer)

`<run>/journal/*.parquet` are the run's journal tables, one to one with its `run.db` (spec/record/journal.md): `python -m
cybertron2.engine fetch <run>` downloads and rebuilds it as a local run that can be replayed, viewed, forked and continued.
`<run>/views/*.parquet` are tables for analysis: people_days, holdings, buildings, parcels, claims, messages, calls, layout, frames.
`<run>/tables/*.parquet` are more tables for analysis (index.json there says what each holds): people, nights, meals, goods, acts, skills,
households, rules, trades, happenings, houses, diaries. `charts/<run>.json` is a run in numbers a day, small enough to load many at once;
`charts/catalog.json` lists every run with its world, models by role, engine and outcome, and the runs it compares with.
"""
    (root / "README.md").write_text(card)
    hits = scan(root, private) if private else []
    if hits:
        raise SystemExit(f"privacy gate: private strings found in {hits[:5]}: nothing uploaded")
    if not push:
        return root
    if not os.environ.get("HF_TOKEN"):
        raise SystemExit("HF_TOKEN is not set: a token with write access to the dataset is needed to upload")
    from cybertron2.infra import publish as P
    from huggingface_hub import HfApi
    HfApi().upload_folder(repo_id=repo or P.default_repo(), repo_type="dataset", folder_path=str(staging),
                          allow_patterns=[f"{FOLDER}/**"], commit_message=f"runs ({', '.join(Path(r).name for r in runs)})")
    try:
        from cybertron2.engine import tables as TB
        TB.after_publish(root, [Path(r).name for r in runs], private, repo or P.default_repo())
    except Exception as e:                                                       # noqa: BLE001 (the runs are up: say so, and how to retry)
        print(f"the runs are published, but their tables and charts are not: {type(e).__name__}: {e}\n"
              f"  try again: python -m cybertron2.engine tables {' '.join(Path(r).name for r in runs)}", flush=True)
    if viewer is not False:
        try:
            from c2viz.site.viewer_publish import after_publish
            after_publish(runs, staging, private, repo or P.default_repo(), FOLDER, always=bool(viewer))
        except Exception as e:                                                   # noqa: BLE001 (the runs are up: say so, and how to retry)
            print(f"the runs are published, but their viewer files are not: {type(e).__name__}: {e}\n"
                  f"  try again: python -m c2viz.site.viewer_publish --lean --only {' '.join(Path(r).name for r in runs)}", flush=True)
    return root


def fetch(run_id, out, revision=None, repo=None) -> Path:
    """A published run, downloaded at a pinned revision of the dataset and imported."""
    from cybertron2.infra import publish as P
    from huggingface_hub import snapshot_download
    local = snapshot_download(repo_id=repo or P.default_repo(), repo_type="dataset", revision=revision,
                              allow_patterns=[f"{FOLDER}/{run_id}/journal/*", f"{FOLDER}/{run_id}/manifest.json", f"{FOLDER}/{run_id}/run.json"])
    return import_(Path(local) / FOLDER / run_id, out)
