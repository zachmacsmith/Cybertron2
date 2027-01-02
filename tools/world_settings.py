"""Every setting of a world's file, and how many worlds and published runs have each (WR-6, DR-6; docs/cybertron2/proposals/settings_answered.md).

  check                     every setting the engine reads is on the list (tools/world_settings.yaml), and every one on it is read
  count [--ref REF]         which worlds have each feature, by family; and settings a world names that nothing reads
  runs [--refresh]          the same over the published runs, from the world file each keeps in its journal (kept in RUNS once read)

What the engine reads is found from its code's structure (the world's file under any name it is given, read by a fixed key), not by its spelling. Tried
against three bot worlds played with a file that notes every key asked for: only `view` was asked for that this does not find, and nothing uses the answer (core.py).
"""
import argparse
import ast
import collections
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CODE = ("cybertron2/engine", "cybertron2/wild")
LIST = Path(__file__).with_name("world_settings.yaml")
RUNS = ROOT / "docs/review/42_enforcement/settings_of_runs.json"
HUB = "https://huggingface.co/{}datasets/zachmacsmith/cybertron2-runs/"
NOT_THE_FILE = {"hab"}                                        # a wild kind's own row is called spec too (wild/loads.py)


def _is_spec(n, names):
    """Whether an expression is the world's file: x.spec, a name that holds it, or either with `or {}`."""
    if isinstance(n, ast.Attribute):
        return n.attr == "spec"
    if isinstance(n, ast.Name):
        return n.id in names
    if isinstance(n, ast.BoolOp):
        return _is_spec(n.values[0], names)
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "getattr" and len(n.args) > 1:
        return isinstance(n.args[1], ast.Constant) and n.args[1].value == "spec"
    return False


def reads(text, rel) -> list:
    """[(key, how, default, file:line)] of every read of the world's file by a fixed name."""
    out = []
    tree = ast.parse(text)
    for fn in [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.Lambda))] + [tree]:
        names = {a.arg for a in fn.args.args if a.arg in ("spec", "world_spec")} if not isinstance(fn, ast.Module) else set()
        for _ in range(2):
            for n in ast.walk(fn):
                if isinstance(n, ast.Assign) and _is_spec(n.value, names):
                    names |= {t.id for t in n.targets if isinstance(t, ast.Name)}
        for n in ast.walk(fn):
            at = f"{rel}:{getattr(n, 'lineno', 0)}"
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("get", "setdefault", "pop") and n.args \
                    and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str) and _is_spec(n.func.value, names):
                out.append((n.args[0].value, "get", ast.unparse(n.args[1]) if len(n.args) > 1 else "None", at))
            elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "setting" and len(n.args) == 1 \
                    and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str):
                out.append((n.args[0].value, "setting", "None", at))                              # Here.setting(key): the same file
            elif isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Constant) and isinstance(n.slice.value, str) and _is_spec(n.value, names) \
                    and isinstance(n.ctx, ast.Load):
                out.append((n.slice.value, "[]", "", at))
            elif isinstance(n, ast.Compare) and isinstance(n.left, ast.Constant) and isinstance(n.left.value, str) and len(n.ops) == 1 \
                    and isinstance(n.ops[0], (ast.In, ast.NotIn)) and _is_spec(n.comparators[0], names):
                out.append((n.left.value, "in", "", at))
    return sorted(set(out))


def listed() -> dict:
    return yaml.safe_load(LIST.read_text())


def known(L) -> set:
    return {k for part in ("feature", "dial", "content", "run", "retired") for k in L[part]} | set(L["maker"])


def read_now(root=ROOT) -> dict:
    out = collections.defaultdict(list)
    for d in CODE:
        for p in sorted((root / d).rglob("*.py")):
            for key, _, _, at in reads(p.read_text(), str(p.relative_to(root))):
                if key not in NOT_THE_FILE:
                    out[key].append(at)
    return out


def check() -> list:
    L, now = listed(), read_now()
    out = [f"{k} is read ({now[k][0]}) and is not in {LIST.name}: say what a world loses without it" for k in sorted(set(now) - known(L))]
    out += [f"{k} is on the list and nothing in the engine reads it: is it retired?" for k in sorted({k for part in ("feature", "dial", "content", "run") for k in L[part]} - set(now))]
    return out + [f"{k} is listed as retired, and is read at {now[k][0]}" for k in sorted(set(L["retired"]) & set(now))]


# ---------------------------------------------------------------------- what a world has
def _on(row) -> bool:
    return row.get("default") in (True, "on")                 # YAML reads `on` as true


def has(spec, L) -> dict:
    """{feature or pack: True or False}, defaults counted."""
    on = {}
    for k, row in L["feature"].items():
        v = spec.get(k, _on(row))
        if "is" in row:                                       # on only at this value
            v = v == row["is"]
        on[k] = bool(v.get("on", True) if k == "children" and isinstance(v, dict) else v)
    packs = spec.get("packs") or spec.get("systems") or []
    if "shelter_levels" not in spec:
        on["shelter_levels"] = "wild" in packs
    for p, row in L["packs"].items():
        on[f"pack {p}"] = p in packs or (_on(row) and p not in (spec.get("packs_off") or []))
    return on


def _load(a):
    path, text = a
    try:
        d = yaml.load(text, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))
    except yaml.YAMLError:
        return path, None
    return path, d if isinstance(d, dict) else None


def worlds(ref="") -> dict:
    """{path: its file}, a variant merged over its base as the engine does; in this checkout, or at a ref."""
    if ref:
        def git(*a, **k):
            return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, check=True, **k).stdout
        rows = [x.split("\t") for x in git("ls-tree", "-r", ref, "--", "cybertron2/specs").decode().split("\n") if x.endswith(".yaml")]
        raw = git("cat-file", "--batch", input="".join(m.split()[2] + "\n" for m, _ in rows).encode())
        texts, k = {}, 0
        for _, p in rows:
            end = raw.index(b"\n", k)
            n = int(raw[k:end].split()[2])
            texts[p] = raw[end + 1:end + 1 + n].decode()
            k = end + 2 + n
    else:
        texts = {str(p.relative_to(ROOT)): p.read_text() for p in (ROOT / "cybertron2/specs").rglob("*.yaml")}
    with ProcessPoolExecutor() as ex:
        got = {p: d for p, d in ex.map(_load, texts.items(), chunksize=4) if d}

    def whole(p, deep=0):
        d = got[p]
        if d.get("base") and deep < 5:
            for q in (d["base"], os.path.normpath(os.path.join(os.path.dirname(p), os.path.basename(d["base"])))):
                if q in got:
                    return {**whole(q, deep + 1), **d}
        return d
    return {p: w for p in got if "nodes" in (w := whole(p))}


def table(specs, L, family) -> list:
    """Markdown: each feature by family of worlds (or of runs), and the settings nothing reads."""
    fams = collections.defaultdict(list)
    for p, d in specs.items():
        fams[family(p)].append(has(d, L))
    names = sorted(fams, key=lambda f: (-len(fams[f]), f))
    out = ["| | all | " + " | ".join(names) + " |", "|---|---|" + "---|" * len(names)]
    every = [h for f in names for h in fams[f]]
    for k in sorted(every[0], key=lambda k: sum(h[k] for h in every)):
        out.append(f"| {k} | {sum(h[k] for h in every)} of {len(every)} | " + " | ".join(
            (lambda n, of: "all" if n == of else "none" if not n else f"{n} of {of}")(sum(h[k] for h in fams[f]), len(fams[f])) for f in names) + " |")
    odd = collections.Counter(k for d in specs.values() for k in d if k not in known(L))
    gone = collections.Counter(k for d in specs.values() for k in d if k in L["retired"])
    out += ["", "**Named by a world, read by nothing on main:** " + (", ".join(f"`{k}` ({n})" for k, n in gone.most_common()) or "none") + "."]
    out += ["**Not on the list at all** (a misspelling would show here): " + (", ".join(f"`{k}` ({n})" for k, n in odd.most_common()) or "none") + "."]
    return out


# ---------------------------------------------------------------------- the published runs
def _get(url):
    for wait in (0, 30, 120, 200):
        time.sleep(wait)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "world-settings"}), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
    raise OSError("the hub goes on refusing: try later")


def fetch_runs() -> dict:
    """{run: the settings its world names, places and people left out}, read from journal/meta.parquet; runs already kept are not read again."""
    import pyarrow.parquet as pq
    have = json.loads(RUNS.read_text()) if RUNS.exists() else {}
    names = [x["path"].split("/")[-1] for x in json.loads(_get(HUB.format("api/") + "tree/main/runs?limit=1000"))]
    for k, n in enumerate(names):
        if n in have:
            continue
        try:
            with tempfile.NamedTemporaryFile(suffix=".parquet") as f:
                f.write(_get(HUB.format("") + f"resolve/main/runs/{n}/journal/meta.parquet"))
                f.flush()
                meta = {r["key"]: r["value"] for r in pq.read_table(f.name).to_pylist()}
            spec = json.loads(meta["spec"])
            have[n] = {k2: (v if isinstance(v, (bool, int, str)) or k2 in ("packs", "packs_off", "systems") else {"on": v.get("on", True)} if k2 == "children" and isinstance(v, dict) else bool(v))
                       for k2, v in spec.items()}
        except (urllib.error.HTTPError, KeyError) as e:
            have[n] = {"unread": str(e)[:60]}
        if k % 10 == 9 or n == names[-1]:
            RUNS.write_text(json.dumps(have, ensure_ascii=False, sort_keys=True, indent=0) + "\n")
    RUNS.write_text(json.dumps(have, ensure_ascii=False, sort_keys=True, indent=0) + "\n")
    return have


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    sub.add_parser("count").add_argument("--ref", default="")
    sub.add_parser("runs").add_argument("--refresh", action="store_true")
    a = ap.parse_args()
    if a.cmd == "check":
        bad = check()
        print("\n".join(bad) or f"every setting the engine reads is on the list ({len(known(listed()))} listed)")
        return 1 if bad else 0
    L = listed()
    if a.cmd == "count":
        ws = worlds(a.ref)
        print(f"{len(ws)} worlds" + (f" at {a.ref}" if a.ref else "") + "\n")
        print("\n".join(table(ws, L, lambda p: "/".join(p.split("/")[2:-1]) or "(top)")))
        return 0
    rs = fetch_runs() if a.refresh or not RUNS.exists() else json.loads(RUNS.read_text())
    read = {k: v for k, v in rs.items() if "unread" not in v}
    print(f"{len(read)} published runs keep their world; {len(rs) - len(read)} do not\n")
    print("\n".join(table(read, L, lambda n: "runs")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
