#!/usr/bin/env python3
"""The code checks CI runs on every change (WB-1; docs/review/42_enforcement/builder_review.md). Report-only until main is
protected (default 1): each subcommand prints Markdown for the run's summary.

  load                 the registries' interface check, c2viz's touchpoints, and a short bot run of each held-out world whose
                       final state must hold only declared fields (schema.unknown) and what c2viz reads (touch.check).
                       Fails on a fault not in KNOWN.
  guard --base REF     changes to the checks themselves (default 3): protected files, warn_only/waive added in specs,
                       skip/xfail added in tests. A change to a check goes alone, in a commit typed `check` with a `Cause:`
                       trailer. Reports; --strict fails.
  compare --base REF   hygiene and ruff on this tree against the merge base, both read on the same day, so only what the
                       change itself added shows. Reports; --strict fails.
  behaviour --base REF the held-out worlds played by bots on this tree and on the merge base (WB-2, defaults 2 and 5): the first
                       step whose world state differs, the outcome counts (events by kind, acts refused, deaths) side by side,
                       kinds that fell to none, and the prompts that changed. A change in behaviour needs a `Behaviour-Change:`
                       trailer saying why, a change in what agents are shown an `Instrument-Change:` trailer. Reports; --strict
                       fails. Nothing is stored: the bots are deterministic, so the base is played again.

Run from the repository root:  python3 tools/arch_checks.py <load|guard|compare> [--base origin/main] [--strict]
"""
import argparse
import collections
import contextlib
import datetime
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# The held-out worlds (default 2): the wave's world, an older water world, a classic village, a generated world with people.
WORLDS = ("nutrition/eelmouth.yaml", "water/river.yaml", "valley_s5.yaml", "ladder/ladder_b00.yaml")
DAYS = 3

# Faults the load check has found and that are recorded; each names its record. A fault not here fails the check.
KNOWN = {
    ("nutrition/eelmouth.yaml", "unknown", "buildings.crew"): "LB-1",
    ("nutrition/eelmouth.yaml", "unknown", "buildings.gap"): "LB-1",
    ("nutrition/eelmouth.yaml", "unknown", "buildings.sections"): "LB-1",
}

# What counts as a check (default 3). Whole files, and lines added elsewhere.
PROTECTED = ("cybertron2/landgen/gates.py", "cybertron2/landgen/gate_check.py", "tools/arch_checks.py", "tools/hygiene.py",
             ".github/workflows/")
ADDED = (("cybertron2/specs/", re.compile(r"\b(warn_only|waive|allow_weak)\b"), "a waiver added to a world"),
         ("tests/", re.compile(r"pytest\.mark\.(skip|xfail)|pytest\.(skip|xfail)\("), "a test skipped or expected to fail"))
CODE = ("cybertron2/", "c2viz/", "tests/", "tools/", "pyproject.toml")

RUFF = ["--select", "E9,F,B,BLE001", "--ignore", "B023"]                 # default 7


def git(*a, cwd=ROOT) -> str:
    return subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout


def merge_base(ref: str) -> str:
    return git("merge-base", ref, "HEAD").strip()


# ---- load ----------------------------------------------------------------------------------------------------------------

def load(args) -> int:
    sys.path.insert(0, str(ROOT))
    from cybertron2.engine import iface, run as R, schema as SC
    from c2viz import touch

    faults, lines = [], ["## Load check (held-out worlds, a bot run of %d days each)" % args.days, ""]
    try:
        iface.check()
        lines.append("- registries' interface fields (iface.check): ok")
    except Exception as e:                                               # noqa: BLE001  any failure is the finding
        faults.append(("*", "iface", str(e)))
    miss = touch.check()
    lines.append(f"- c2viz touchpoints (touch.check): {'ok' if not miss else ', '.join(miss)}")
    faults += [("*", "touch", m) for m in miss]
    with tempfile.TemporaryDirectory() as tmp:
        for spec in args.worlds:
            out = Path(tmp) / spec.replace("/", "_")
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    R.run(str(ROOT / "cybertron2/specs" / spec), out, days=args.days, bots=True)
                s = json.loads((out / "state.json").read_text())
            except Exception as e:                                       # noqa: BLE001  a world that will not run is the finding
                faults.append((spec, "run", f"{type(e).__name__}: {e}"))
                lines.append(f"- `{spec}`: does not run ({type(e).__name__}: {e})")
                continue
            un = [f"{t}.{k}" for t, k in SC.unknown(s)]
            tm = touch.check(s)
            faults += [(spec, "unknown", u) for u in un] + [(spec, "touch", m) for m in tm]
            lines.append(f"- `{spec}`: day {s.get('day')}; undeclared fields: {', '.join(un) or 'none'}; "
                         f"c2viz misses: {', '.join(tm) or 'none'}")
    new = [f for f in faults if f not in KNOWN]
    known = [f for f in faults if f in KNOWN]
    if known:
        lines += ["", "Known faults (recorded): " + "; ".join(f"`{w}` {k} {x} ({KNOWN[(w, k, x)]})" for w, k, x in known)]
    gone = [k for k in KNOWN if k not in faults and k[0] in args.worlds]
    if gone:
        lines += ["", "Known faults no longer seen (close their records and take them out of KNOWN): "
                  + "; ".join(f"`{w}` {k} {x} ({KNOWN[(w, k, x)]})" for w, k, x in gone)]
    lines += ["", f"**load: {'FAIL' if new else 'ok'}**" + (": " + "; ".join(f"`{w}` {k} {x}" for w, k, x in new) if new else "")]
    print("\n".join(lines))
    return 1 if new else 0


# ---- guard ---------------------------------------------------------------------------------------------------------------

def protected(path: str) -> bool:
    return any(path == p or (p.endswith("/") and path.startswith(p)) for p in PROTECTED)


def added_lines(base: str) -> dict:
    """{path: [added line, ...]} between the merge base and HEAD."""
    out, path = collections.defaultdict(list), None
    for line in git("diff", "--unified=0", "--no-color", base, "HEAD").splitlines():
        if line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else None
        elif line.startswith("+") and path:
            out[path].append(line[1:])
    return out


def commits(base: str) -> list:
    """[(sha, subject, body)] from the merge base to HEAD, merges left out."""
    raw = git("log", "--no-merges", "--format=%H%x1f%s%x1f%B%x1e", f"{base}..HEAD")
    return [tuple(c.strip("\n").split("\x1f", 2)) for c in raw.split("\x1e") if c.strip()]


def staged_checks(cwd=ROOT) -> list:
    """The changes to the checks in what is staged for the next commit, [(path, what)]: for the commit hook and `records commit`."""
    changed = [p for p in git("diff", "--cached", "--name-only", cwd=cwd).splitlines() if p]
    hits = [(p, "a check file changed") for p in changed if protected(p)]
    path = None
    for line in git("diff", "--cached", "--unified=0", "--no-color", cwd=cwd).splitlines():
        if line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else None
        elif line.startswith("+") and path and not protected(path):
            hits += [(path, what) for prefix, rx, what in ADDED if path.startswith(prefix) and rx.search(line[1:])]
    return hits


def check_commit_problem(subject: str, message: str, cwd=ROOT):
    """Why the staged change may not be committed with this message (default 3), or None."""
    hits = staged_checks(cwd)
    if hits and not subject.startswith("check"):
        return ("this commit changes a check (" + "; ".join(f"{p}: {w}" for p, w in hits[:3]) + "): a change to a check goes in "
                "its own commit typed `check`, with a `Cause:` line saying why the check was wrong (builder_review.md §2.3, DV-4)")
    if subject.startswith("check") and not re.search(r"^Cause:\s*\S", message, re.M):
        return "a commit typed `check` carries a `Cause:` line saying why the check itself was wrong (DV-4)"
    return None


def guard(args) -> int:
    base = merge_base(args.base)
    changed = [p for p in git("diff", "--name-only", base, "HEAD").splitlines() if p]
    adds = added_lines(base)
    hits = [(p, "a check file changed") for p in changed if protected(p)]
    for p, lines in adds.items():
        for prefix, rx, what in ADDED:
            if p.startswith(prefix) and not protected(p):
                hits += [(p, f"{what}: `{ln.strip()[:100]}`") for ln in lines if rx.search(ln)]
    lines = [f"## Changes to the checks (against {args.base}, merge base {base[:8]})", ""]
    if not hits:
        lines.append("**guard: ok** (no check changed)")
        print("\n".join(lines))
        return 0
    lines += [f"- `{p}`: {w}" for p, w in hits]
    check_paths = {p for p, _ in hits}
    other = [p for p in changed if p.startswith(CODE) and p not in check_paths]
    cs = commits(base)
    typed = [c for c in cs if c[1].startswith("check ")]
    caused = [c for c in typed if re.search(r"^Cause:\s*\S", c[2], re.M)]
    probs = []
    if other:
        probs.append(f"the change also touches other code ({len(other)} files, e.g. `{other[0]}`): a change to a check goes alone")
    if not caused:
        probs.append("no commit typed `check` with a `Cause:` trailer saying why the check was wrong")
    lines += [""] + [f"- problem: {x}" for x in probs]
    lines += ["", f"**guard: {'FAIL' if probs else 'ok'}**" + ("" if args.strict else " (report-only)")]
    print("\n".join(lines))
    return 1 if (probs and args.strict) else 0


# ---- compare -------------------------------------------------------------------------------------------------------------

def hygiene_counts(tree: Path, today: str) -> dict:
    r = subprocess.run([sys.executable, "tools/hygiene.py", "--today", today], cwd=tree, capture_output=True, text=True)
    counts = {}
    for line in r.stdout.splitlines():
        m = re.match(r"\|\s*(\d+)\.\s*(.+?)\s*\|\s*(\d+)\s*\|$", line)
        if m:
            counts[f"{m.group(1)}. {m.group(2)}"] = int(m.group(3))
    return counts


def ruff_findings(tree: Path):
    exe = shutil.which("ruff")
    if not exe:
        return None
    r = subprocess.run([exe, "check", *RUFF, "--output-format", "json", "--exit-zero", "cybertron2", "c2viz"], cwd=tree,
                       capture_output=True, text=True)
    found = collections.Counter()
    for f in json.loads(r.stdout or "[]"):
        rel = str(Path(f["filename"]).resolve().relative_to(tree.resolve()))
        found[(rel, f["code"], f["message"])] += 1                      # no line numbers: moved code is not new
    return found


def compare(args) -> int:
    base = merge_base(args.base)
    today = args.today or datetime.date.today().isoformat()
    tmp = Path(tempfile.mkdtemp(prefix="c2base-"))
    try:
        git("worktree", "add", "--detach", "--quiet", str(tmp / "base"), base)
        hb, hh = hygiene_counts(tmp / "base", today), hygiene_counts(ROOT, today)
        rb, rh = ruff_findings(tmp / "base"), ruff_findings(ROOT)
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", str(tmp / "base")], cwd=ROOT, capture_output=True)
        shutil.rmtree(tmp, ignore_errors=True)
    lines, worse = [f"## Against the merge base ({args.base}, {base[:8]}), read on {today}", ""], False
    up = [(k, hb.get(k, 0), v) for k, v in hh.items() if v > hb.get(k, 0)]
    down = [(k, hb[k], hh.get(k, 0)) for k in hb if hh.get(k, 0) < hb[k]]
    lines.append("### Hygiene")
    lines += [f"- up: {k}: {a} to {b}" for k, a, b in up] or ["- nothing up"]
    lines += [f"- down: {k}: {a} to {b}" for k, a, b in down]
    worse |= bool(up)
    lines += ["", "### ruff (" + " ".join(RUFF) + ")"]
    if rb is None or rh is None:
        lines.append("- ruff not installed: not compared")
    else:
        new = rh - rb
        lines.append(f"- {sum(rh.values())} findings here, {sum(rb.values())} at the merge base; {sum(new.values())} new")
        lines += [f"  - `{p}` {c}: {m}" + (f" (x{n})" if n > 1 else "") for (p, c, m), n in sorted(new.items())[:40]]
        worse |= bool(new)
    lines += ["", f"**compare: {'worse' if worse else 'ok'}**" + ("" if args.strict else " (report-only)")]
    print("\n".join(lines))
    return 1 if (worse and args.strict) else 0


# ---- behaviour -----------------------------------------------------------------------------------------------------------

def bot_run(tree: Path, spec: str, days: int, out: Path) -> dict:
    """A bot run of `spec` with the code of `tree`, read back: world state per step, outcome counts, prompts."""
    import os
    import sqlite3
    import zlib
    env = dict(os.environ, PYTHONPATH=str(tree))
    r = subprocess.run([sys.executable, "-m", "cybertron2.engine", "run", f"cybertron2/specs/{spec}", "--out", str(out),
                        "--days", str(days), "--bots"], cwd=tree, env=env, capture_output=True, text=True)
    if r.returncode or not (out / "run.db").exists():
        return {"error": (r.stderr or r.stdout).strip().splitlines()[-1:] or ["no run"]}
    con = sqlite3.connect(str(out / "run.db"))
    world = {}
    for step, z in con.execute("SELECT s.step, c.z FROM steps s JOIN checkpoints c USING(step, attempt) "
                               "WHERE s.status = 'committed' ORDER BY s.started"):
        world[step] = json.dumps(json.loads(zlib.decompress(z))["world"], separators=(",", ":"))   # the journal's order
    counts = collections.Counter(f"event {k}" for (k,) in con.execute("SELECT kind FROM events"))
    prompts = {}
    for line in (out / "turns.jsonl").read_text().splitlines():
        t = json.loads(line)
        prompts[f"d{t['day']} {t['agent']}"] = t.get("prompt") or ""
        counts["acts refused"] += sum(1 for x in t.get("results") or [] if str(x).startswith("Not done"))
    for line in (out / "days.jsonl").read_text().splitlines():
        counts["deaths"] += len(json.loads(line).get("deaths") or [])
    for agent, text in (json.loads((out / "run.json").read_text()).get("systems") or {}).items():
        prompts[f"system {agent}"] = text if isinstance(text, str) else json.dumps(text, sort_keys=True)
    con.close()
    return {"world": world, "counts": counts, "prompts": prompts}


def trailer(cs, name) -> list:
    return [m.group(1).strip() for _, _, body in cs for m in re.finditer(rf"^{name}:\s*(.+)$", body, re.M)]


def behaviour(args) -> int:
    import difflib
    base = merge_base(args.base)
    tmp = Path(tempfile.mkdtemp(prefix="c2beh-"))
    runs = {}
    try:
        git("worktree", "add", "--detach", "--quiet", str(tmp / "base"), base)
        for spec in args.worlds:
            for side, tree in (("base", tmp / "base"), ("head", ROOT)):
                runs[(spec, side)] = bot_run(tree, spec, args.days, tmp / f"{side}-{spec.replace('/', '_')}")
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", str(tmp / "base")], cwd=ROOT, capture_output=True)
        shutil.rmtree(tmp, ignore_errors=True)
    cs = commits(base)
    lines = [f"## Behaviour against the merge base ({args.base}, {base[:8]}): bot runs of {args.days} days", ""]
    changed, shown, lost = [], [], []
    for spec in args.worlds:
        b, h = runs[(spec, "base")], runs[(spec, "head")]
        if "error" in b or "error" in h:
            lines.append(f"### `{spec}`: does not run ({'base: ' + b['error'][0] if 'error' in b else ''} "
                         f"{'here: ' + h['error'][0] if 'error' in h else ''})")
            if "error" in h and "error" not in b:
                changed.append(spec)
            continue
        first = next((st for st in h["world"] if b["world"].get(st) != h["world"][st]), None)
        if first is None and set(b["world"]) != set(h["world"]):
            first = "(the steps run differ)"
        diff_p = sorted(k for k in set(b["prompts"]) | set(h["prompts"]) if b["prompts"].get(k) != h["prompts"].get(k))
        lines.append(f"### `{spec}`: world {'unchanged' if first is None else 'differs from ' + first}; "
                     f"prompts changed: {len(diff_p)} of {len(h['prompts'])}")
        if first is not None:
            changed.append(spec)
        if diff_p:
            shown.append(spec)
            d = list(difflib.unified_diff(b["prompts"].get(diff_p[0], "").splitlines(), h["prompts"].get(diff_p[0], "").splitlines(),
                                          f"base {diff_p[0]}", f"here {diff_p[0]}", lineterm="", n=1))
            lines += ["", "```diff"] + d[:40] + (["..."] if len(d) > 40 else []) + ["```"]
        keys = sorted(set(b["counts"]) | set(h["counts"]))
        moved = [(k, b["counts"][k], h["counts"][k]) for k in keys if b["counts"][k] != h["counts"][k]]
        if moved:
            lines += ["", "| outcome | base | here |", "|---|---:|---:|"] + [f"| {k} | {x} | {y} |" for k, x, y in moved]
        lost += [f"`{spec}` {k}" for k, x, y in moved if x > 0 and y == 0 and k not in ("deaths", "acts refused")]
        lines.append("")
    why_b, why_i = trailer(cs, "Behaviour-Change"), trailer(cs, "Instrument-Change")
    probs = []
    if changed and not why_b:
        probs.append(f"behaviour changed ({', '.join(changed)}) and no commit says why in a `Behaviour-Change:` trailer")
    if shown and not why_i:
        probs.append(f"prompts changed ({', '.join(shown)}) and no commit says why in an `Instrument-Change:` trailer")
    if lost:
        probs.append("an outcome that happened at the base happens no more: " + "; ".join(lost))
    lines += [f"- stated: {x}" for x in why_b + why_i] + [f"- problem: {x}" for x in probs]
    lines += ["", f"**behaviour: {'FAIL' if probs else 'ok'}**" + ("" if args.strict else " (report-only)")]
    print("\n".join(lines))
    return 1 if (probs and args.strict) else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("load")
    a.add_argument("--days", type=int, default=DAYS)
    a.add_argument("--worlds", nargs="*", default=list(WORLDS))
    for name in ("guard", "compare", "behaviour"):
        a = sub.add_parser(name)
        a.add_argument("--base", default="origin/main")
        a.add_argument("--strict", action="store_true")
        if name == "compare":
            a.add_argument("--today", help="the day both trees are read on (YYYY-MM-DD); default today")
        if name == "behaviour":
            a.add_argument("--days", type=int, default=DAYS)
            a.add_argument("--worlds", nargs="*", default=list(WORLDS))
    args = ap.parse_args()
    return {"load": load, "guard": guard, "compare": compare, "behaviour": behaviour}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
