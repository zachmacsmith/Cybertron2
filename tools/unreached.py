"""Engine code that no test world reaches (WR-7): the six worlds of the behaviour check are played by bots, and every engine function never entered is
listed by file. Reports only.

  python3 tools/unreached.py [--days N] [--worlds NAME ...] [--jobs N]

Three kinds, told apart: tried by the act tour alone (an act exists and works, and no bot thought of it); reached by nothing; and, among those, named
nowhere else in the code, so probably dead. Bots are not models: "no bot does it" is not "no model would". A test may still reach what this lists.
"""
import argparse
import ast
import collections
import json
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
FOLDERS = ("cybertron2/engine", "cybertron2/wild")
APART = re.compile(r"/(api|branch|bots_livelihood|chronicle|exchange|founders|generate|livelihoods|play|report|schema|serve|variants|views|__main__)\.py$|/wild/(areas)\.py$")
#        tools round the engine and the generator's own: not the rules a world is played by


def functions() -> dict:
    """{file:first line: name} of every engine function."""
    out = {}
    for d in FOLDERS:
        for p in sorted((ROOT / d).rglob("*.py")):
            rel = str(p.relative_to(ROOT))
            if APART.search(rel):
                continue

            def walk(node, inside, rel=rel):
                for n in ast.iter_child_nodes(node):
                    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                        name = f"{inside}{n.name}"
                        if not isinstance(n, ast.ClassDef):
                            first = min([n.lineno] + [x.lineno for x in n.decorator_list])
                            out[f"{rel}:{first}"] = name
                        walk(n, name + ".")
                    else:
                        walk(n, inside)
            walk(ast.parse(p.read_text()), "")
    return out


def child(spec, out, days, bots):
    """Play one world, noting each function the first time it is entered: in the run, then in the act tour after it."""
    import types
    mon, seen, phase = sys.monitoring, {"run": set(), "tour": set()}, ["run"]
    mon.use_tool_id(3, "unreached")

    def start(code, _):
        if "/cybertron2/" in code.co_filename:
            at = f"cybertron2/{code.co_filename.split('/cybertron2/')[-1]}:{code.co_firstlineno}"
            if at not in seen["run"]:
                seen[phase[0]].add(at)
        return mon.DISABLE
    mon.register_callback(3, mon.events.PY_START, start)
    mon.set_events(3, mon.events.PY_START)                    # before the engine is loaded: what runs while it loads is reached too
    import arch_checks
    from cybertron2.engine import run as R
    play = R.run

    def run(*a, **k):
        r = play(*a, **k)
        phase[0] = "tour"
        mon.restart_events()
        return r
    R.run = run
    arch_checks.play(types.SimpleNamespace(spec=spec, out=out, days=days, bots=bots))
    (Path(out) / "reached.json").write_text(json.dumps({k: sorted(v) for k, v in seen.items()}))


def report(run, tour, fns, worlds, days) -> str:
    text = "\n".join(p.read_text() for d in ("cybertron2", "c2viz", "tools", "tests") for p in (ROOT / d).rglob("*.py"))
    words = collections.Counter(re.findall(r"\w+", text))
    only = {f: n for f, n in fns.items() if f in tour and f not in run}
    never = {f: n for f, n in fns.items() if f not in run and f not in tour}
    dead = {f for f, n in never.items() if words[n.split(".")[-1]] == 1}
    out = ["## Engine code no test world reaches", "", f"{len(worlds)} worlds ({', '.join(worlds)}), {days} days of bots each. Of {len(fns)} functions: "
           f"{len(fns) - len(only) - len(never)} reached in play, {len(only)} only by the act tour, **{len(never)} by nothing**, of which {len(dead)} are named nowhere else in the code.", ""]
    per = collections.defaultdict(lambda: [0, [], []])
    for f, n in fns.items():
        row = per[f.split(":")[0]]
        row[0] += 1
        if f in never:
            row[1].append(n + (" (named nowhere else)" if f in dead else ""))
        elif f in only:
            row[2].append(n)
    out += ["| File | Functions | By nothing | Only by the tour |", "|---|---|---|---|"]
    for p, (n, a, b) in sorted(per.items(), key=lambda x: (-len(x[1][1]) / x[1][0], x[0])):
        if a or b:
            def some(xs):
                return f"{len(xs)}: " + ", ".join(xs[:8]) + (" ..." if len(xs) > 8 else "") if xs else ""
            out.append(f"| {p.replace('cybertron2/', '')} | {n} | {some(a)} | {some(b)} |")
    return "\n".join(out)


def main() -> int:
    import arch_checks as A
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--days", type=int, default=A.BEHAVIOUR_DAYS)
    ap.add_argument("--worlds", nargs="*", default=list(A.BEHAVIOUR), choices=list(A.BEHAVIOUR))
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
    ap.add_argument("--child", nargs=4, help=argparse.SUPPRESS)
    a = ap.parse_args()
    if a.child:
        child(a.child[0], a.child[1], int(a.child[2]), a.child[3])
        return 0
    run, tour, failed = set(), set(), []
    with tempfile.TemporaryDirectory() as tmp:
        def one(name):
            spec, bots = A.BEHAVIOUR[name]
            out = Path(tmp) / name
            r = subprocess.run([sys.executable, __file__, "--child", str(ROOT / spec), str(out), str(a.days), "runs" if bots == "runs" else "true"], cwd=ROOT,
                               env={**os.environ, "PYTHONPATH": str(ROOT)}, capture_output=True, text=True)
            f = out / "reached.json"
            return name, json.loads(f.read_text()) if f.exists() else (r.stderr.strip().splitlines() or ["no result"])[-1]
        with ThreadPoolExecutor(a.jobs) as ex:
            for name, got in ex.map(one, a.worlds):
                if isinstance(got, str):
                    failed.append(f"{name}: {got}")
                else:
                    run |= set(got["run"])
                    tour |= set(got["tour"])
    print(report(run, tour, functions(), [w for w in a.worlds if not any(x.startswith(w + ":") for x in failed)], a.days))
    if failed:
        print("\n**Not played, so what only they reach is listed above:** " + "; ".join(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
