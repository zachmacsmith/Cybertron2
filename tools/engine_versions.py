"""The engine's versions: one file each in docs/cybertron2/engine_versions/ (README.md there says what a file holds; DE-6, DR-5).

  list                       the versions, their commits and tags
  compare A B                every table value that differs between two versions (or commits), and the functions
  check [VERSION]            a version's file against its commit, and its changes against what the comparison finds
  match PROVENANCE.json      the version a run was played on, from the hashes of the engine files it recorded
  release VERSION --commit C a new version's file, and what its changes still have to name (nothing is tagged here)
  stale VERSION              the wiki's sections whose code changed since the version before
"""
import argparse
import fnmatch
import functools
import hashlib
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import time
from io import BytesIO
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
HOME = ROOT / "docs/cybertron2/engine_versions"
WIKI = ROOT / "docs/cybertron2/wiki"
CACHE = Path(os.environ.get("ENGINE_CACHE") or Path(tempfile.gettempdir()) / "cybertron2_engines")
NAME = re.compile(r"\d+\.\d+\.\d+")
FILES = re.compile(r"cybertron2/(engine|wild)/[^/]+\.py")


def order(v):
    return tuple(map(int, v.split(".")))


def benchmark(v):
    return v.rsplit(".", 1)[0]


def versions(home=None) -> dict:
    """{version: its file}, oldest first."""
    got = {f.stem: yaml.safe_load(f.read_text()) for f in (home or HOME).glob("*.yaml") if NAME.fullmatch(f.stem)}
    return {v: {**got[v], "version": v} for v in sorted(got, key=order)}


def previous(v, known=None):
    older = [x for x in (known or versions()) if order(x) < order(v)]
    return older[-1] if older else None


def changes(v, home=None) -> list:
    """The changes a version made. Until changes are entries of the records (DR-5; built under WR-5) they are read from
    changes/<version>.yaml, in the entries' own fields; that folder goes when they move."""
    f = (home or HOME) / "changes" / f"{v}.yaml"
    return yaml.safe_load(f.read_text()) if f.exists() else []


# ---------------------------------------------------------------------- an engine, taken out of the history
def git(*a, text=True):
    return subprocess.run(["git", "-C", str(ROOT), *a], check=True, capture_output=True, text=text).stdout


def fetched(ref, tries=6) -> str:
    """Two processes fetching at once shut each other out of git's lock (the tests run side by side), so it is tried again."""
    for left in reversed(range(tries)):
        try:
            git("fetch", "-q", "--depth=1", "origin", ref)
        except subprocess.CalledProcessError as e:
            if not left:
                sys.exit(f"{ref} is not here and could not be fetched: {e.stderr.strip()}")
            time.sleep(1 + os.getpid() % 5 / 2)
        try:
            return git("rev-parse", "--verify", ref + "^{commit}").strip()
        except subprocess.CalledProcessError:
            if not left:
                raise
    raise AssertionError


def tree(ref) -> Path:
    """The code at a version or a commit, in a folder of its own."""
    known = versions()
    ref = known[ref]["commit"] if ref in known else ref
    try:
        sha = git("rev-parse", "--verify", ref + "^{commit}").strip()
    except subprocess.CalledProcessError:               # a checkout without its history: that one commit is fetched
        sha = fetched(ref)
    at = CACHE / sha
    if not at.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        part = Path(tempfile.mkdtemp(dir=CACHE))
        with tarfile.open(fileobj=BytesIO(git("archive", sha, "cybertron2", text=False))) as t:
            t.extractall(part, filter="data")
        try:
            part.rename(at)
        except OSError:                                 # another process made it first
            pass
    return at


def hashes(root) -> dict:
    """The engine's files as a run records them (journal.provenance)."""
    return {str(f.relative_to(root)): hashlib.sha256(f.read_text().encode()).hexdigest()[:16]
            for f in sorted((root / "cybertron2").rglob("*.py")) if FILES.fullmatch(str(f.relative_to(root)))}


@functools.lru_cache(8)
def contents(ref) -> dict:
    root = tree(ref)
    tool = ROOT / "tools/engine_tables.py"
    out = root / f"tables-{hashlib.sha256(tool.read_bytes()).hexdigest()[:8]}.json"
    if not out.exists():
        part = out.with_suffix(f".{os.getpid()}")
        subprocess.run([sys.executable, str(tool), str(root), str(part)], check=True, cwd=root)
        part.rename(out)
    return json.loads(out.read_text())


NONE = "(none)"


def compare(a, b) -> dict:
    """What differs: {"tables": {key: (before, after)}, "functions": {name: what}, "failed": [modules not read]}."""
    x, y = contents(a), contents(b)
    tables = {k: (x["tables"].get(k, NONE), y["tables"].get(k, NONE)) for k in sorted({*x["tables"], *y["tables"]})
              if x["tables"].get(k, NONE) != y["tables"].get(k, NONE)}
    funcs = {}
    for k in sorted({*x["functions"], *y["functions"]}):
        p, q = x["functions"].get(k), y["functions"].get(k)
        if not p or not q:
            funcs[k] = "new" if q else "gone"
        elif p["mark"] != q["mark"]:
            funcs[k] = "changed" if p["numbers"] == q["numbers"] else "changed, numbers too"
    return {"tables": tables, "functions": funcs, "failed": x["failed"] + y["failed"]}


def names(pattern, key) -> bool:
    """A pattern names a key, or everything under it. * stands for anything; [ is an index, not a set."""
    p = pattern.replace("[", "[[]")
    return any(fnmatch.fnmatchcase(key, p + end) for end in ("", ".*", ":*", "[[]*"))


def check(v, home=None) -> tuple:
    """(what is wrong, what is worth a look) in a version's file."""
    known = versions(home)
    me, was = known[v], previous(v, known)
    wrong, look = [], []
    here = hashes(tree(me["commit"]))
    if me["files"] != here:
        wrong.append("its file hashes are not its commit's: " + ", ".join(sorted(k for k in {*here, *me["files"]} if here.get(k) != me["files"].get(k))))
    have = contents(me["commit"])
    have = [*have["tables"], *have["functions"]]
    for page, secs in sources(v).items():
        wrong += [f"the wiki's {page}, {s or 'opening'}, rests on {p}, which this engine does not have"
                  for s, pats in secs.items() for p in pats if not any(names(p, k) for k in have)]
    if not was:
        return wrong, look
    d = compare(known[was]["commit"], me["commit"])
    wrong += [f"tables not read: {x}" for x in d["failed"]]
    cs, plain = changes(v, home), me.get("no_effect") or {}
    named = [(p, c["what"]) for c in cs for p in c.get("touches") or []] + [(p, "no_effect") for p in plain]
    keys = [*d["tables"], *d["functions"]]
    for p, of in named:
        if not any(names(p, k) for k in keys):
            wrong.append(f"{p} did not change, but is named by: {of}")
    free = lambda ks: [k for k in ks if not any(names(p, k) for p, _ in named)]
    for k in free(d["tables"]):
        a, b = (str(q)[:60] for q in d["tables"][k])
        wrong.append(f"{k} went from {a} to {b}, and no change names it")
    look += [f"{k} ({d['functions'][k]}), and no change names it" for k in free(d["functions"])]
    for c in cs:
        for f in {"kind", "part", "size", "what"} - set(c):
            wrong.append(f"a change has no {f}: {c}")
        if c.get("kind") not in ("number", "rule", "message", "fix"):
            wrong.append(f"not a kind of change: {c.get('kind')}")
        if c.get("kind") == "number" and not {"label", "from", "to"} <= set(c):
            wrong.append(f"a number needs a label, from and to: {c['what']}")
    return wrong, look


# ---------------------------------------------------------------------- which version a run was played on
def match(modules, known=None):
    """The version whose engine files a run recorded; a file may differ only in a form the version's file lists under `also`."""
    mine = {k: h for k, h in modules.items() if FILES.fullmatch(k)}
    for v, me in (known or versions()).items():
        also = {k: [q["hash"] for q in x] for k, x in (me.get("also") or {}).items()}
        if mine and set(mine) == set(me["files"]) and all(h == me["files"][k] or h in also.get(k, ()) for k, h in mine.items()):
            return v
    return None


# ---------------------------------------------------------------------- the wiki's sections whose code changed
def sources(v) -> dict:
    f = WIKI / v / "sources.yaml"
    return yaml.safe_load(f.read_text()) if f.exists() else {}


def stale(v) -> dict:
    """{page: {section: [what changed under it]}}, from the sources of the version before; "" is a page's opening. What changed under
    no section at all comes last, as {"": {"": [...]}}: a new part of the engine is under none, and may need a section."""
    was = previous(v)
    if not was:
        return {}
    d = compare(was, v)
    keys, out = [*d["tables"], *d["functions"]], {}
    under = set()
    for page, secs in sources(was).items():
        for s, pats in secs.items():
            hit = [k for k in keys if any(names(p, k) for p in pats)]
            if hit:
                out.setdefault(page, {})[s] = hit
                under |= {*hit}
    plain = known_plain(v)
    rest = [k for k in keys if k not in under and not any(names(p, k) for p in plain)]
    return {**out, "": {"": rest}} if rest else out


def known_plain(v):
    return versions()[v].get("no_effect") or {}


def release(v, commit) -> Path:
    known = versions()
    if not NAME.fullmatch(v) or v in known:
        sys.exit(f"{v} is not a new version number (0.x.y)")
    was = previous(v, known)
    if was != (list(known) or [None])[-1]:
        sys.exit(f"{v} would come before {list(known)[-1]}")
    sha = git("rev-parse", "--verify", commit + "^{commit}").strip()
    f = HOME / f"{v}.yaml"
    f.write_text(yaml.safe_dump({"date": git("log", "-1", "--format=%cs", sha).strip(), "commit": sha, "worlds": [], "headline": "", "summary": "",
                                 "lists_world": known[was]["lists_world"] if was else "", "files": hashes(tree(sha))},
                                sort_keys=False, allow_unicode=True, width=110))
    return f


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list").add_argument("--commits", action="store_true", help="only each version and its whole commit")
    p = sub.add_parser("compare"); p.add_argument("a"); p.add_argument("b"); p.add_argument("--functions", action="store_true")
    p = sub.add_parser("check"); p.add_argument("version", nargs="?")
    p = sub.add_parser("match"); p.add_argument("file")
    p = sub.add_parser("release"); p.add_argument("version"); p.add_argument("--commit", required=True)
    p = sub.add_parser("stale"); p.add_argument("version")
    a = ap.parse_args(argv)
    if a.cmd == "list" and a.commits:
        print(*(f"{v} {x['commit']}" for v, x in versions().items()), sep="\n")
    elif a.cmd == "list":
        tags = set(git("tag").split())
        for v, x in versions().items():
            print(f"{v}  {x['commit'][:8]}  {x['date']}  worlds {', '.join(map(str, x['worlds'])) or 'none'}  {'tagged' if f'engine-{v}' in tags else 'no tag here'}")
    elif a.cmd == "compare":
        d = compare(a.a, a.b)
        for k, (x, y) in d["tables"].items():
            print(f"{k}\n    {str(x)[:150]}\n    {str(y)[:150]}")
        if a.functions:
            print(*(f"{k}: {w}" for k, w in d["functions"].items()), sep="\n")
        print(f"{len(d['tables'])} values and {len(d['functions'])} functions differ" + "".join(f"\nNOT READ {x}" for x in d["failed"]))
    elif a.cmd == "check":
        bad = 0
        for v in [a.version] if a.version else versions():
            wrong, look = check(v)
            bad += len(wrong)
            print(f"{v}: {len(wrong)} wrong, {len(look)} to look at", *(f"  WRONG {x}" for x in wrong), *(f"  look  {x}" for x in look), sep="\n")
        return bool(bad)
    elif a.cmd == "match":
        m = json.loads(Path(a.file).read_text())
        print(match(m.get("modules", m)) or "no version")
    elif a.cmd == "release":
        f = release(a.version, a.commit)
        wrong, look = check(a.version)
        print(f"wrote {f.relative_to(ROOT)}; still to be named: {len(wrong)}", *(f"  {x}" for x in wrong), f"and {len(look)} functions to look at", sep="\n")
    elif a.cmd == "stale":
        for page, secs in stale(a.version).items():
            for s, hit in secs.items():
                print(f"{f'{page}: ' + (s or 'opening') if page else 'UNDER NO SECTION'}: {', '.join(hit[:4])}{f' and {len(hit) - 4} more' if len(hit) > 4 else ''}")


if __name__ == "__main__":
    sys.exit(main())
