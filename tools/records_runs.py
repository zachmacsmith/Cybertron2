"""The published runs as entries on the threads they were made for (WR-5). Three files are read, and each says one thing:

  docs/cybertron2/published_runs.json   what a run is: day started, world, engine, models, days played. Copied from the Hub by `records runs --refresh`
  docs/cybertron2/experiments.yaml      what it was for: its experiment's question (the website's table, DE-2)
  docs/cybertron2/run_threads.yaml      the thread it was made for, with what shows it, or that it is a guess

What none of them says is written as unknown. The engine's version is the website's registry's (engine_versions), never the number a run gave itself."""
from __future__ import annotations

import collections
import fnmatch
import json
import os

import records as R

INDEX, TABLE, EXPERIMENTS = (os.path.join(R.C2, n) for n in ("published_runs.json", "run_threads.yaml", "experiments.yaml"))
FILES = (INDEX, TABLE, EXPERIMENTS)
HUB = "https://huggingface.co/datasets/zachmacsmith/cybertron2-runs/resolve/main/"
TREE = "https://huggingface.co/api/datasets/zachmacsmith/cybertron2-runs/tree/main/runs?expand=true"
SAYS, GUESS, NONE = "record", "guess", "none"


def readable() -> bool:
    """Two of the tables are YAML, and the records must work on a machine with nothing but Python: there, they work without the runs."""
    import importlib.util
    return importlib.util.find_spec("yaml") is not None


def _yaml(path) -> dict:
    import yaml
    return (yaml.safe_load(open(path)) or {}) if os.path.exists(path) else {}


def runs() -> dict:
    """{run: {started, on_hub, world, engine, commit, models, days, for, arm, experiments, thread, how, evidence, note}}; "" where nothing says."""
    if not os.path.exists(INDEX) or not readable():
        return {}
    lines, table = _yaml(TABLE).get("threads") or [], _yaml(EXPERIMENTS)
    names = {i: n for n, ids in (table.get("worlds") or {}).items() for i in ids}
    out = {}
    for n, x in json.load(open(INDEX))["runs"].items():
        line = next((l for l in lines if any(fnmatch.fnmatchcase(n, p) for p in l["runs"])), {})
        how = GUESS if line.get("guess") else NONE if line.get("none") else SAYS if line.get("thread") else ""
        world = next((v for k, v in names.items() if x.get("world_id", "").startswith(k)), "") or x.get("world", "")
        out[n] = {**{k: x.get(k, "") for k in ("started", "on_hub", "engine", "commit", "models", "days")}, "world": world, "for": "", "arm": "", "note": "",
                  "experiments": [], "thread": line.get("thread", ""), "how": how, "evidence": line.get("says") or line.get("guess") or line.get("none") or ""}
    for i, e in (table.get("experiments") or {}).items():
        placed = [(r, a, "") for k in ("arms", "pilots") for a, rs in (e.get(k) or {}).items() for r in rs]
        placed += [(r, "", str(why)) for r, why in (e.get("void") or {}).items()]
        for r, arm, note in placed:                           # a run its experiment only reads against is not for that experiment
            if r in out:
                o = out[r]
                o["experiments"].append(i)
                o["for"], o["arm"], o["note"] = o["for"] or e.get("question", ""), o["arm"] or arm, o["note"] or note
    return out


def says(x) -> str:
    """A run in a line: world, models, engine, how long, what for."""
    eng = f"engine {x['engine']}" if x["engine"] else f"engine at {x['commit'][:8]}, no version number" if x["commit"] else "engine unknown"
    return (f"{x['world'] or 'world unknown'}; {x['models'] or 'models unknown'}; {eng}; {x['days'] or '?'} days; "
            + (f"for: {x['for']}" if x["for"] else "what for: unknown"))


def entries() -> tuple:
    """For the database: (rows of entries, rows of entry_threads)."""
    es, ts = [], []
    for n, x in runs().items():
        es.append((n, (x["started"] or x["on_hub"])[:16].replace("T", " "), x["thread"], "published run", says(x) + ("" if x["started"] else "; dated by when it reached the Hub"), x["evidence"], "run guessed" if x["how"] == GUESS else "run", "", 1, "[]"))
        if x["thread"]:
            ts.append((n, x["thread"]))
    return es, ts


def page(n) -> list:
    x = runs()[n]
    day = x["started"][:10] or ("unknown" + (f"; on the Hub by {x['on_hub'][:10]}" if x["on_hub"] else ""))
    who = {SAYS: f"{x['thread']}: {x['evidence']}", GUESS: f"{x['thread']}, a guess: {x['evidence']}", NONE: f"none: {x['evidence']}"}.get(x["how"], "unknown")
    eng = (x["engine"] or "no version number") + f", commit {x['commit'][:8]}" if x["commit"] else "unknown"
    return [f"The published run {n}", f"  started: {day}", f"  world: {x['world'] or 'unknown'}", f"  models: {x['models'] or 'unknown'}", f"  engine: {eng}",
            f"  played: {x['days'] or 'unknown'} days", f"  what for: {x['for'] or 'unknown; it is in no experiment'}" + (f" ({', '.join(x['experiments'])})" if x["experiments"] else ""),
            f"  its part: {x['arm']}" if x["arm"] else None, f"  not read as a result: {x['note']}" if x["note"] else None, f"  thread: {who}"]


def cmd_runs(thread="", refresh_=False) -> int:
    if refresh_:
        return refresh()
    if not readable():
        print("runs: this needs PyYAML (pip install pyyaml); the other records work without it, and leave the published runs out")
        return 1
    every = runs()
    if not every:
        print("runs: no index yet: records runs --refresh")
        return 1
    if thread:
        mine = sorted((x["started"] or "0", n) for n, x in every.items() if x["thread"] == thread)
        print(f"{thread}: {len(mine)} published runs")
        for d, n in mine:
            print(f"  {d[:10] if d != '0' else 'day unknown':<11} {'~' if every[n]['how'] == GUESS else ''}{n}: {says(every[n])}")
        return 0
    n = collections.Counter(x["how"] for x in every.values())
    print(f"{len(every)} published runs: {n[SAYS]} on a thread the record shows, {n[GUESS]} on one by a guess, {n[NONE]} from before threads were kept, {n['']} on none")
    print(f"  not known: the day of {sum(not x['started'] for x in every.values())}, the engine's version of {sum(not x['engine'] for x in every.values())} "
          f"(its commit of {sum(not x['commit'] for x in every.values())}), what {sum(not x['for'] for x in every.values())} were for")
    lost = [r for r, x in every.items() if not x["how"]]
    if lost:
        print("  on no thread (add a line to docs/cybertron2/run_threads.yaml): " + ", ".join(lost))
    lost = [r for r, x in every.items() if not x["experiments"]]
    if lost:
        print("  in no experiment (experiments.yaml): " + ", ".join(lost))
    for t, k in collections.Counter(x["thread"] for x in every.values() if x["thread"]).most_common():
        print(f"  {t:<7}{k}")
    print("More: records runs W-n; records open RUN; records runs --refresh")
    return 0


# ---------------------------------------------------------------------- the Hub
def _get(url):
    import time
    import urllib.error
    import urllib.request
    for k in range(6):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "records"}), timeout=60)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code != 429 or k == 5:
                raise
            time.sleep(20 * (k + 1))                          # the Hub allows so many calls a minute


def folders() -> dict:
    """{run: the day its folder was last changed on the Hub}, page by page."""
    import re
    out, url = {}, TREE
    while url:
        r = _get(url)
        for x in json.load(r):
            if x["type"] == "directory":
                out[x["path"].split("/")[-1]] = ((x.get("lastCommit") or {}).get("date") or "")[:10]
        m = re.search(r'<([^>]+)>; rel="next"', r.headers.get("Link") or "")
        url = m and m.group(1)
    return out


def _said(models) -> str:
    """The models played, as the catalogue writes them: all X, or X and Y."""
    ms = sorted({m if m.startswith("bot") else " ".join([m.split("-")[1].title(), ".".join(p for p in m.split("-")[2:] if len(p) < 3)]) for m in models if m})
    return "" if not ms else f"all {ms[0]}" if len(ms) == 1 else ", ".join(ms[:-1]) + f" and {ms[-1]}"


def _own(n) -> dict:
    """A run the catalogue lacks, from its own folder: its journal, or for the first runs its run.json."""
    import io
    r = _get(f"{HUB}runs/{n}/journal/meta.parquet")
    if r:
        import engine_versions as E
        import pyarrow.parquet as pq
        m = {x["key"]: x["value"] for x in pq.read_table(io.BytesIO(r.read())).to_pylist()}
        spec, p = json.loads(m["spec"]), json.loads(m["provenance"])
        who = spec["agents"] if isinstance(spec["agents"], list) else spec["agents"].values()
        return {"world": spec.get("name", ""), "engine": E.match(p.get("modules") or {}) or "", "commit": (p.get("git") or "")[:12], "models": _said(a.get("model") for a in who)}
    r = _get(f"{HUB}runs/{n}/run.json")
    m = json.load(r) if r else {}
    return {"world": (m.get("spec") or {}).get("name", ""), "models": _said((m.get("models") or {}).values())}


def refresh() -> int:
    was = json.load(open(INDEX))["runs"] if os.path.exists(INDEX) else {}
    cat = {x["name"]: x for x in json.load(_get(HUB + "charts/catalog.json"))["runs"]}
    out = {}
    for n, day in sorted(folders().items()):
        x = cat.get(n)
        if x:
            e = x.get("engine") or {}
            out[n] = {"started": (x.get("started") or "")[:16], "world": x.get("world_name") or "", "world_id": x.get("world") or "", "engine": e.get("version") or "",
                      "commit": (e.get("git") or "")[:12], "models": x.get("cast") or "", "days": x.get("days") or ""}
        else:                                                 # read once, but for a version the registry had not then
            out[n] = {**(was[n] if n in was and "on_hub" in was[n] and ("engine" in was[n] or "commit" not in was[n]) else _own(n)), "on_hub": day}
        out[n] = {k: v for k, v in out[n].items() if v}
    with open(INDEX, "w") as f:
        f.write('{"about": "Copied from the Hub by `records runs --refresh`; do not edit. What a run lacks here, neither its catalogue nor its folder says.",\n"runs": {\n'
                + ",\n".join(f"{json.dumps(n)}: {json.dumps(x, ensure_ascii=False)}" for n, x in out.items()) + "\n}}\n")
    print(f"{len(out)} published runs; {len(set(out) - set(was))} new, {len(set(was) - set(out))} gone; {sum(n not in cat for n in out)} not in the Hub's catalogue")
    return 0
