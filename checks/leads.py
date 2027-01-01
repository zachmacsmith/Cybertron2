"""Leads: what the trusted rules find in runs, grouped, and set against what has been decided of each group (WR-9, D4-130, D4-131).

python3 -m checks leads read RUN...          read runs' journals; one file a run in docs/cybertron2/leads/runs/, written again whenever a rule changes
python3 -m checks leads                      the page docs/cybertron2/leads/README.md, and what waits for a verdict
python3 -m checks leads new [--most N]        read the published runs not read yet, or read by older rules (the nightly job)
python3 -m checks leads bug ID RUN...        the checks whose failures led to this bug, run again on these runs (give it runs of the fixed version)

A lead is one rule and one kind of break at one commit, never a single hit. Nothing here decides anything: the verdicts are written by
whoever sorts (verdicts.yaml), are never overwritten, and name a kind of break, never a whole rule. A lead that has a verdict speaks
again when its bug is fixed at that commit, or when it is far commoner than when it was judged."""
from __future__ import annotations

import collections
import fnmatch
import hashlib
import json
from pathlib import Path

from checks import rules as R
from checks.journal import Journal

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "docs/cybertron2/leads"
VERDICTS = ("bug", "false alarm", "not known", "as designed")
JUMP, LEAST = 3.0, 10                                  # so many times commoner than when judged, and at least so many cases: it speaks again


# ---------------------------------------------------------------------- reading runs
def stamp() -> str:
    """The rules as they are: a run read by other rules is out of date."""
    h = hashlib.sha256()
    for p in sorted((ROOT / "checks").glob("rules/*.py")) + [ROOT / "checks/journal.py"]:
        h.update(p.read_bytes())
    return h.hexdigest()[:12]


def commit_of(j) -> str:
    try:
        return str(json.loads(j.meta.get("provenance") or "{}").get("git") or "")[:12]
    except ValueError:
        return ""


def read(path, only=None) -> dict:
    """One run's findings: {run, commit, rules, looked, not_checked, found: [{rule, kind, n, people, examples}]}. Trusted rules only."""
    j = Journal(path)
    names = [n for n in R.RULES if R.STATE[n] == "trusted" and (not only or n in only)]
    got, looked = R.run(j, names), dict(R.LOOKED)
    found = []
    for name, v in got.items():
        if isinstance(v, str):
            continue
        for kind, n, _ in R.groups(v):
            bs = [b for b in v if b.group == kind]
            seen, ex = set(), []
            for b in bs:                                # three examples, of different people
                if b.who not in seen and len(ex) < 3:
                    seen.add(b.who)
                    ex.append({"day": b.day, "who": b.who, "what": b.what})
            found.append({"rule": name, "kind": kind, "n": n, "people": len({b.who for b in bs}), "examples": ex})
    return {"run": j.path.resolve().name, "commit": commit_of(j), "rules": stamp(),
            "looked": {n: looked.get(n, 0) for n, v in got.items() if not isinstance(v, str)},
            "not_checked": {n: v for n, v in got.items() if isinstance(v, str)}, "found": found}


def save(r, here=HERE) -> Path:
    p = here / "runs" / f"{r['run']}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(r, indent=1, ensure_ascii=False) + "\n")
    return p


TREE = "https://huggingface.co/api/datasets/zachmacsmith/cybertron2-runs/tree/main/runs?limit=1000"


def published() -> list:
    """The runs in the data set, from its public listing."""
    import re
    import urllib.request
    out, url = [], TREE
    while url:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "checks"}), timeout=60) as r:
            out += [x["path"].split("/")[-1] for x in json.load(r) if x.get("type") == "directory"]
            m = re.search(r'<([^>]+)>; rel="next"', r.headers.get("Link") or "")
            url = m.group(1) if m else None
    return sorted(out)


FILES = ("run.json", *(f"journal/{t}.parquet" for t in ("changes", "events", "responses", "steps", "requests", "blobs", "meta", "data")))


class Busy(Exception):
    """The data set's host asks us to come back later: stop, and leave the rest for the next time."""


def fetch(run, to) -> Path:
    """A published run's record, downloaded file by file."""
    import shutil
    import time
    import urllib.error
    import urllib.request
    at = Path(to) / run
    (at / "journal").mkdir(parents=True, exist_ok=True)
    for f in FILES:
        url = f"https://huggingface.co/datasets/zachmacsmith/cybertron2-runs/resolve/main/runs/{run}/{f}"
        for wait in (5, 30, None):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "checks"}), timeout=120) as r, (at / f).open("wb") as out:
                    shutil.copyfileobj(r, out)
                break
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    raise FileNotFoundError(f"{f} is not published") from e
                if e.code != 429:
                    raise
                if wait is None:
                    raise Busy(run) from e
                time.sleep(wait)
    return at


def read_new(here=HERE, most=20) -> tuple:
    """Published runs with no findings here, then those read by older rules, one at a time: (read, left for next time, failed {run: why}).
    Runs named in older.txt were published before the leads began, and are read only when asked for."""
    import tempfile
    have = {p.stem: json.loads(p.read_text())["rules"] for p in (here / "runs").glob("*.json")}
    old = set((here / "older.txt").read_text().split()) if (here / "older.txt").exists() else set()
    names = published()
    todo = [r for r in names if r not in have and r not in old] + [r for r in names if r in have and have[r] != stamp()]
    done, failed = [], {}
    for run in todo[:most]:
        with tempfile.TemporaryDirectory() as d:
            try:
                save(read(fetch(run, d)), here)
                done.append(run)
            except Busy:
                return done, todo[todo.index(run):], failed
            except Exception as e:                      # noqa: BLE001 (one run that cannot be read does not stop the rest: it is named)
                failed[run] = f"{type(e).__name__}: {str(e)[:120]}"
    return done, todo[most:], failed


# ---------------------------------------------------------------------- verdicts
def verdicts(here=HERE) -> list:
    import yaml
    p = here / "verdicts.yaml"
    return (yaml.safe_load(p.read_text()) or []) if p.exists() else []


def faults(vs) -> list:
    """What is wrong with the verdicts as written."""
    out = []
    for k, v in enumerate(vs):
        at = f"verdict {k + 1} ({v.get('rule')}: {v.get('kind')})"
        if v.get("rule") not in R.RULES:
            out.append(f"{at}: no such rule")
        if not str(v.get("kind") or "").strip("* "):
            out.append(f"{at}: names a whole rule; a verdict is on a kind of break")
        if v.get("verdict") not in VERDICTS:
            out.append(f"{at}: the verdict is one of {', '.join(VERDICTS)}")
        if v.get("verdict") == "bug" and not v.get("bug"):
            out.append(f"{at}: names no bug")
        for f in ("why", "by", "on"):
            if not v.get(f):
                out.append(f"{at}: no {f!r}")
    return out


def verdict_on(rule, kind, vs, commit=None):
    """The last verdict written on this kind of break, or None. One that names a commit is about that commit alone, and goes before the rest."""
    mine = [v for v in vs if v["rule"] == rule and fnmatch.fnmatchcase(kind, v["kind"])]
    return next((v for v in reversed(mine) if v.get("commit") and v["commit"] == commit), None) or next((v for v in reversed(mine) if not v.get("commit")), None)


# ---------------------------------------------------------------------- leads
def leads(reads, vs, fixed=None) -> list:
    """[{rule, kind, commit, runs, n, looked, rate, examples, verdict, waits}]: `waits` says why someone should look, '' if nobody need.
    `fixed(bug, commit)` tells whether that bug is fixed at that commit."""
    by = collections.defaultdict(list)
    for r in reads:
        for f in r["found"]:
            by[(f["rule"], f["kind"], r["commit"])].append((r, f))
    out = []
    for (rule, kind, commit), rows in by.items():
        n, looked = sum(f["n"] for _, f in rows), sum(r["looked"].get(rule, 0) for r in reads if r["commit"] == commit)
        v = verdict_on(rule, kind, vs, commit)
        rate = n / looked if looked else None
        waits = ""
        if v is None:
            waits = "new"
        elif v["verdict"] == "not known":
            waits = "not known"
        elif v["verdict"] == "bug" and fixed and fixed(v["bug"], commit):
            waits = f"{v['bug']} is marked as fixed here"
        elif v.get("rate") and rate and n >= LEAST and rate > JUMP * float(v["rate"]):
            waits = f"{rate / float(v['rate']):.0f} times commoner than when judged"
        out.append({"rule": rule, "kind": kind, "commit": commit, "runs": sorted(r["run"] for r, _ in rows), "n": n, "looked": looked, "rate": rate,
                    "people": sum(f["people"] for _, f in rows), "examples": [{"run": r["run"], **f["examples"][0]} for r, f in rows][:3],
                    "verdict": v, "waits": waits})
    return sorted(out, key=lambda x: (x["waits"] != "new", not x["waits"], -len(x["runs"]), -x["n"]))


def register():
    """(fixed(bug, commit), title(bug)) from the bug register; (None, None) where it is not installed."""
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    try:
        import records as RC
        import records_register as RR
    except ImportError:
        return None, None
    items = RC.load_items()
    of = {}
    for it in items.values():                           # a commit's version, as the register's own sightings have it
        for s in RR.as_rows(it.get("seen")) + RR.as_rows(it.get("checked")):
            if s.get("commit") and s.get("version"):
                of[str(s["commit"])[:12]] = s["version"]

    def fixed(bug, commit):
        v = of.get(commit)
        if bug not in items or not v:
            return False
        if RR.standing(bug, v, items)[0] in (RR.FIXED, RR.BACK, RR.NOT):
            return True
        return any(c.get("has") == "no" and c.get("version") == v for c in RR.as_rows(items[bug].get("checked")))
    return fixed, lambda b: RC.title_of(items[b]) if b in items else "no such bug"


def page(rows, reads, title=None) -> str:
    """The page people read: what waits first, then what is known."""
    def words(x):
        e = x["examples"][0]
        v = x["verdict"]
        name = (f"{title(v['bug'])} ({v['bug']})" if v and v.get("bug") and title else v["verdict"] if v else "")
        rate = f"{x['n']:,} of {x['looked']:,}" if x["looked"] else f"{x['n']:,}"
        return f"| {x['rule']} | {x['kind']} | {x['commit'] or 'not recorded'} | {rate} | {len(x['runs'])} | {x['waits'] or name} | {e['run']}, day {e['day']}, {e['who']}: {e['what'][:170].replace('|', '/')} |"
    head = "| Rule | Kind of break | Engine commit | Breaks, of cases looked at | Runs | {} | An example |\n|---|---|---|---|---|---|---|"
    waiting, known = [x for x in rows if x["waits"]], [x for x in rows if not x["waits"]]
    quiet = {n for n in R.RULES if R.STATE[n] == "trusted"} - {x["rule"] for x in rows}
    looked = {n: sum(r["looked"].get(n, 0) for r in reads) for n in quiet}
    L = ["# Leads: what the checks find in runs", "",
         "Made by `python3 -m checks leads`; do not edit. Decisions on them are in `verdicts.yaml`, which people and agents write (D4-130).", "",
         f"{len(reads)} runs read; {len(waiting)} leads wait for a verdict, {len(known)} have one.", "", "## Waiting", "", head.format("Why")]
    L += [words(x) for x in waiting] + ["", "## Decided", "", head.format("What it is")] + [words(x) for x in known]
    L += ["", "## Rules that found nothing", "", "A rule that looked at few cases, or none, says little.", "", "| Rule | Cases looked at |", "|---|---|"]
    L += [f"| {n} | {k:,} |" for n, k in sorted(looked.items(), key=lambda t: t[1])]
    L += ["", "**Not feeding this page** (on trial, their hits not all read by hand): " + (", ".join(n for n in R.RULES if R.STATE[n] == "trial") or "none") + "."]
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------------- after a fix
def recheck(bug, paths, vs) -> list:
    """D4-131: each check that led to this bug, on each run: [(rule, kind, run, still, looked, a kind never judged)]. `still` is how many breaks of that kind
    are left; a check that looked at nothing proves nothing, and says so."""
    mine = [v for v in vs if v.get("bug") == bug]
    out = []
    for p in paths:
        r = read(p, {v["rule"] for v in mine})
        for v in mine:
            hit = [f for f in r["found"] if f["rule"] == v["rule"] and fnmatch.fnmatchcase(f["kind"], v["kind"])]
            other = [f["kind"] for f in r["found"] if f["rule"] == v["rule"] and verdict_on(f["rule"], f["kind"], vs) is None]
            out.append({"rule": v["rule"], "kind": v["kind"], "run": r["run"], "commit": r["commit"], "still": sum(f["n"] for f in hit),
                        "looked": r["looked"].get(v["rule"], 0), "new_kinds": other, "example": hit[0]["examples"][0] if hit else None})
    return out


def says(x, usual=None) -> str:
    """In words. `usual`: the rate before the fix; with it, how many breaks one would have expected among the cases looked at."""
    if x["still"]:
        e = x["example"]
        return f"STILL THERE: {x['still']} of {x['looked']:,} looked at (day {e['day']}, {e['who']}: {e['what'][:140]})"
    want = usual * x["looked"] if usual else None
    if not x["looked"]:
        return "CANNOT TELL: it never came up in this run"
    if want is not None and want < 3:
        return f"CANNOT TELL: none of {x['looked']:,} looked at, but at the old rate only {want:.1f} would be expected"
    return f"gone: none of {x['looked']:,} looked at" + (f"; at the old rate {want:,.0f} would be expected" if want is not None else "")


def main(args) -> int:
    from concurrent.futures import ProcessPoolExecutor
    here = Path(args.dir) if args.dir else HERE
    vs = verdicts(here)
    bad = faults(vs)
    if bad:
        print("\n".join(bad))
        return 1
    if args.what == "bug":
        bug, paths = args.rest[0], args.rest[1:]
        if not any(v.get("bug") == bug for v in vs):
            print(f"{bug}: no check's failures are written down as leading to it; it was found another way, and needs a small world or a reading of the code")
            return 2
        rate = {(v["rule"], v["kind"]): v.get("rate") for v in vs}
        rows = recheck(bug, paths, vs)
        for x in rows:
            print(f"{x['run']} ({x['commit'] or 'no commit'}) {x['rule']}: {x['kind']}: {says(x, rate[(x['rule'], x['kind'])])}"
                  + (f"; and kinds never judged: {', '.join(x['new_kinds'])}" if x["new_kinds"] else ""))
        return int(any(x["still"] for x in rows))
    if args.what == "read":
        with ProcessPoolExecutor(4) as ex:
            for r in ex.map(read, args.rest):
                print(save(r, here))
    if args.what == "new":
        done, left, failed = read_new(here, args.most)
        print(f"read {len(done)}: {', '.join(done) or 'none'}" + (f"; {len(left)} left for next time" if left else ""))
        for r, why in failed.items():
            print(f"could not read {r}: {why}")
    reads = [json.loads(p.read_text()) for p in sorted((here / "runs").glob("*.json"))]
    old = [r["run"] for r in reads if r["rules"] != stamp()]
    if old:
        print(f"read by older rules, and to be read again: {', '.join(old)}")
    fixed, title = register()
    rows = leads(reads, vs, fixed)
    (here / "README.md").write_text(page(rows, reads, title))
    for x in rows:
        if x["waits"]:
            print(f"{x['waits']}: {x['rule']}: {x['kind']} ({x['n']} in {len(x['runs'])} runs at {x['commit'] or 'no commit'})")
    print(f"{sum(bool(x['waits']) for x in rows)} of {len(rows)} leads wait; {here / 'README.md'}")
    return 0
