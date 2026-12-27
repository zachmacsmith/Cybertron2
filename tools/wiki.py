"""The wiki, one for each engine version, put together from what is kept elsewhere (docs/cybertron2/proposals/wiki_versions.md):
the version registry and its changes, the faults, the engine's own tables, the published runs, and the pages in docs/cybertron2/wiki/.

  lists VERSION           read the version's lists from its engine into its folder (once, at its release)
  start VERSION           a new version's pages: a copy of the last one's, and to_check.yaml, the sections whose code changed
  make --out DIR [--runs FILE]   every version's file and the list of versions, as the site reads them
                          (--runs: runs' recorded engines, {run: {...provenance}}; without it they are read from Hugging Face)
"""
import argparse
import io
import json
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import engine_versions as E
import yaml

PAGES = ["day", "food", "farming", "animals", "building", "families", "memory", "senses", "talk", "death"]
FAULTS = E.ROOT / "docs/review/44_wiki_check/v0.1.0"
HUB = "https://huggingface.co/datasets/zachmacsmith/cybertron2-runs/resolve/main/"
TRIAL = 20                                         # a run of fewer days is a trial, and is left out


def words(xs) -> str:
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def worlds(x) -> str:
    return f"World{'s' if len(x['worlds']) > 1 else ''} {words(x['worlds'])}" if x["worlds"] else ""


def played(v, known) -> str:
    """Which worlds were played on this version, and on the others of its benchmark."""
    me, out = known[v], []
    out.append(f"{worlds(me)} {'were' if len(me['worlds']) > 1 else 'was'} played on it." if me["worlds"] else "No published run was played on it.")
    for o, x in known.items():
        if o != v and E.benchmark(o) == E.benchmark(v) and x["worlds"]:
            out.append(f"{worlds(x)} {'were' if len(x['worlds']) > 1 else 'was'} played on {o}.")
    return " ".join(out)


def about(v, known) -> str:
    n = [o for o in known if E.benchmark(o) == E.benchmark(v)]
    whole = f"{'It belongs' if len(n) == 1 else 'Both belong' if len(n) == 2 else 'All ' + str(len(n)) + ' versions belong'}"
    return f"{played(v, known)} {whole} to the benchmark Society Eval v{E.benchmark(v)}."


# ---------------------------------------------------------------------- faults
def faults(v) -> list:
    """The faults a version has, in readers' words. Until faults are entries of the records (DR-3; built under WR-5) they are read from
    the check of 27 Dec, which read each in both engines of Society Eval 0.1; any other version has none checked."""
    key = {"0.1.0": "v00", "0.1.1": "v02"}.get(v)
    if not key:
        return []
    fixed = {t: o for o in E.versions() for c in E.changes(o) for t in c.get("fixes") or []}
    rows = json.loads((FAULTS / "faults_fixed.json").read_text()) + [f for f in json.loads((FAULTS / "faults.json").read_text()) if "title" in f]
    return [{"title": f["title"], "what": f["what"], "affects": f["affects"], "seen": f.get("seen") or "", "status": f["status"], "size": f["size"],
                 "fixed": f"Fixed in {fixed[f['title']]}" if f["title"] in fixed else ""} for f in rows if f[key] == "yes"]


# ---------------------------------------------------------------------- the changelog, from the changes
def changelog(v, known) -> str:
    me, was, cs = known[v], E.previous(v, known), E.changes(v)
    after = next((o for o in known if E.previous(o, known) == v), None)
    out = [f"{me['summary']} {played(v, known)}".strip()]
    if after and known[after]["headline"]:
        out.append(f"The next version, {after}, {known[after]['headline']}.")
    if me.get("compare"):
        out.append(f"**Comparing worlds.** {me['compare']}")
    top = [c for c in cs if c["size"] == "headline"]
    if n := [c for c in top if c["kind"] == "number"]:
        out.append("\n".join(["## Numbers changed", "", f"| What | {was} | {v} |", "|---|---|---|", *(f"| {c['label']} | {c['from']} | {c['to']} |" for c in n)]))
    if r := [c for c in top if c["kind"] in ("rule", "message")]:
        out.append("\n".join(["## Rules changed", "", *(f"- {c['what']}" for c in r)]))
    if f := [c for c in top if c["kind"] == "fix"]:
        out.append("\n".join(["## Faults fixed", "", *(f"- **{' '.join(t + '.' for t in c['fixes'])}** {c['what']}" for c in f)]))
    if s := [c for c in cs if c["size"] != "headline"]:
        out.append("\n".join(["## Smaller changes", "", *(f"- {c['what']}" for c in s)]))
    return "\n\n".join(out)


# ---------------------------------------------------------------------- runs
def recorded() -> dict:
    """{run: what it recorded of its engine} for every published run that is not a trial or played by bots, from Hugging Face."""
    import pyarrow.parquet as pq

    def get(p, tries=5):
        try:
            return urllib.request.urlopen(HUB + p, timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503) or not tries:
                raise
            time.sleep(min(60, int(e.headers.get("Retry-After") or 0) or 3 * (6 - tries)))
            return get(p, tries - 1)
    cat = json.loads(get("charts/catalog.json"))
    rows = next(v for v in cat.values() if isinstance(v, (list, dict)) and len(v) > 20)
    rows = list(rows.values()) if isinstance(rows, dict) else rows
    keep = [r["name"] for r in rows if (r.get("days") or 0) >= TRIAL and "bots" not in r["name"]]

    def one(run):
        kept = E.CACHE / "recorded" / f"{run}.json"             # what a run recorded never changes
        if kept.exists():
            return run, json.loads(kept.read_text())
        t = pq.read_table(io.BytesIO(get(f"runs/{run}/journal/meta.parquet")))
        meta = dict(zip(t.column(0).to_pylist(), t.column(1).to_pylist(), strict=True))
        kept.parent.mkdir(parents=True, exist_ok=True)
        kept.write_text(meta.get("provenance") or "{}")
        return run, json.loads(meta.get("provenance") or "{}")
    with ThreadPoolExecutor(6) as pool:
        return dict(pool.map(one, keep))


def runs_of(rec, known) -> dict:
    out = {v: [] for v in known}
    for run, p in sorted(rec.items()):
        v = E.match(p.get("modules") or {}, known)
        if v:
            out[v].append(run)
    return out


def runs_note(me) -> str:
    small = sorted({q["note"] for x in (me.get("also") or {}).values() for q in x if q.get("note")})
    return "Trials and test runs with scripted villagers are left out." + (f" Some of these runs differ slightly: {'; '.join(small)}." if small else "")


# ---------------------------------------------------------------------- pages and lists
def page(f) -> dict:
    m = re.match(r"# (.+?)\n+(.+?)\n{2,}(.*)", f.read_text().strip(), re.DOTALL)
    return {"t": m[1].strip(), "sum": " ".join(m[2].split()), "md": m[3].strip()}


def lists(v) -> Path:
    root, f = E.tree(v), E.WIKI / v / "lists.json"
    subprocess.run([sys.executable, str(E.ROOT / "tools/wiki_lists.py"), str(root), str(root / E.versions()[v]["lists_world"]), str(f)], check=True, cwd=root)
    return f


def start(v) -> dict:
    """The last version's pages carried over, and what has to be read again before they can be trusted."""
    at, was = E.WIKI / v, E.previous(v)
    if any((at / f"{p}.md").exists() for p in PAGES):
        sys.exit(f"{at.relative_to(E.ROOT)} has pages already")
    at.mkdir(parents=True, exist_ok=True)
    for name in [*(f"{p}.md" for p in PAGES), "sources.yaml"]:
        shutil.copy(E.WIKI / was / name, at / name)
    todo = E.stale(v)
    todo.update({"new": n} if (n := todo.pop("", None)) else {})
    (at / "to_check.yaml").write_text(f"# Sections carried over from {was} whose code changed. Read the code, put the section right, then take its line out.\n"
                                      + yaml.safe_dump(todo, sort_keys=False, allow_unicode=True, width=110))
    return todo


def make(out, rec) -> dict:
    known = {v: x for v, x in E.versions().items() if (E.WIKI / v / "lists.json").exists()}
    out.mkdir(parents=True, exist_ok=True)
    runs, made = runs_of(rec, E.versions()), {}
    for v, me in known.items():
        at = E.WIKI / v
        todo = yaml.safe_load((at / "to_check.yaml").read_text()) if (at / "to_check.yaml").exists() else {}
        made[v] = {"v": v, "about": about(v, known), "pages": {p: page(at / f"{p}.md") for p in PAGES}, "ref": json.loads((at / "lists.json").read_text()),
                       "changed": changelog(v, known), "faults": faults(v), "runs": runs[v], "runsNote": runs_note(me),
                       "unchecked": {p: list(s) for p, s in (todo or {}).items() if p in PAGES}}
        (out / f"{v}.json").write_text(json.dumps(made[v], ensure_ascii=False, separators=(",", ":")))
    (out / "index.json").write_text(json.dumps([{"v": v} for v in reversed(known)]))
    return made


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for c in ("lists", "start"):
        sub.add_parser(c).add_argument("version")
    p = sub.add_parser("make")
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--runs", type=Path)
    a = ap.parse_args(argv)
    if a.cmd == "lists":
        print("wrote", lists(a.version).relative_to(E.ROOT))
    elif a.cmd == "start":
        todo = start(a.version)
        print(f"{sum(map(len, todo.values()))} sections to read again")
    else:
        for v, m in make(a.out, json.loads(a.runs.read_text()) if a.runs else recorded()).items():
            print(f"{v}: {len(m['pages'])} pages, {len(m['ref']['crafts'])} crafts, {len(m['faults'])} faults, {len(m['runs'])} runs, "
                  f"{sum(map(len, m['unchecked'].values()))} sections not checked")


if __name__ == "__main__":
    main()
