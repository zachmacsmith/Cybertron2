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
  stranded [--main REF]
                       record items (decisions, asks, conflicts, threads: D, Q, C, W) that a remote branch holds and main does
                       not, or holds differently (DR-2 (3)): run nightly. Reports; --strict fails.
  behaviour --base REF  the worlds Zach named (BEHAVIOUR: the monocultural and the big shared runs' worlds) played by bots on this
                       tree and on the merge base, compared (WB-2, defaults 2 and 5; the one harness, WA-8): the first step whose
                       world differs (by value), the fields that differ at the end, the outcome counts (events by kind, acts
                       refused, deaths), kinds that fell to none, the prompts and the reply schemas that changed. A change in
                       behaviour needs a `Behaviour-Change:` trailer saying why; a change in what agents read, an
                       `Instrument-Change:` trailer. Reports; --strict fails. Nothing is stored.
  determinism          the same code under two PYTHONHASHSEED values: bot runs of the behaviour worlds and the generator's
                       worlds must come out the same (WB-4). Fails on a difference. Nightly.
  selfcheck            faults planted in a scratch copy of this commit (FAULTS), each of which the check beside it must fail
                       on: proof the checks are alive (WB-4). Fails on a fault not caught or no longer plantable. Nightly.
  shard --index I --of N
                       the test files of shard I of N, balanced by the seconds measured per file (tests/durations.json), so
                       CI runs the whole suite on every change in N parallel jobs (default 4, revised: builder_review.md §5).
  scope --base REF     whether a change since REF could alter how a world plays: prints engine=true or engine=false. Only the paths in
                       APART (records tools and their tests, documents) are known not to; anything else, and any doubt, is true.
  carry --before SHA --head SHA
                       whether a push to a pull request added documents alone, so that the checks of the commit before it still speak for
                       the code: prints carry=<that commit's run> or carry= (none). `carry --wait RUN` waits for that run and passes or
                       fails as it did.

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
             ".github/workflows/", "tests/slow_tests.txt", "tests/fixtures/mono_", "tests/fixtures/world0b_")   # the worlds behaviour plays
ADDED = (("cybertron2/specs/", re.compile(r"\b(warn_only|waive|allow_weak)\b"), "a waiver added to a world"),
         ("tests/", re.compile(r"pytest\.mark\.(skip|xfail)|pytest\.(skip|xfail)\("), "a test skipped or expected to fail"))
CODE = ("cybertron2/", "c2viz/", "tests/", "tools/", "pyproject.toml")

RUFF = ["--select", "E9,F,B,BLE001", "--ignore", "B023"]                 # default 7


def git(*a, cwd=None) -> str:
    return subprocess.run(["git", *a], cwd=cwd or ROOT, check=True, capture_output=True, text=True).stdout


def merge_base(ref: str) -> str:
    return git("merge-base", ref, "HEAD").strip()


# ---- load ----------------------------------------------------------------------------------------------------------------

def load(args) -> int:
    sys.path.insert(0, str(ROOT))
    from cybertron2.engine import iface, run as RUN, schema as SC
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
                    RUN.run(str(ROOT / "cybertron2/specs" / spec), out, days=args.days, bots=True)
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


# ---- stranded ------------------------------------------------------------------------------------------------------------

def item_blobs(ref: str) -> dict:
    """{path: blob} of the items in a tree."""
    out = {}
    for line in git("ls-tree", "-r", ref, "--", "docs/cybertron2/items/").splitlines():
        meta, path = line.split("\t", 1)
        if re.match(r"docs/cybertron2/items/[A-Z][^/]*\.md$", path):
            out[path] = meta.split()[2]
    return out


def stranded(args) -> int:
    main, ever = item_blobs(args.main), set()
    for ln in git("log", "--no-merges", "--raw", "--no-abbrev", "--no-renames", "--format=", args.main, "--",
                  "docs/cybertron2/items").splitlines():
        if ln.startswith(":"):
            meta, path = ln.split("\t", 1)
            ever.add((path, meta.split()[3]))
    landed = set(git("log", args.main, "--grep", "^Landed-From:", "--format=%(trailers:key=Landed-From,valueonly)").split())
    last = lambda span, p: (git("log", "-1", "--format=%H %at", span, "--", p).split() + ["", "0"])[:2]      # its last commit, and when written
    refs = [r for r in git("for-each-ref", "--format=%(refname:short)", "refs/remotes/origin").split()
            if r not in (args.main, "origin/HEAD", "origin", "origin/vault")
            and not r.endswith("-records")]                                   # the land tool's copies of another branch's commits
    lines, found = [f"## Records off main (DR-2): items a branch holds that {args.main} does not, or holds differently", ""], 0
    for ref in sorted(refs):
        if subprocess.run(["git", "merge-base", "--is-ancestor", ref, args.main], cwd=ROOT).returncode == 0:
            continue                                                          # all of it is on main already
        mine = item_blobs(ref)
        new = sorted(p for p in mine if p not in main)
        base = git("merge-base", ref, args.main).strip()
        then = item_blobs(base)
        moved = sorted(p for p in mine if p in main and mine[p] != main[p] and mine[p] != then.get(p)     # changed on the branch,
                       and (p, mine[p]) not in ever)                      # to text main never held (not landed, then moved on)
        was = {p: last(f"{args.main}..{ref}", p) for p in moved}
        moved = [p for p in moved if was[p][0] not in landed]                 # merged by hand when it landed: main never held its exact text
        old = [p for p in moved if was[p][0] and int(was[p][1]) < int(last(args.main, p)[1])]
        moved = [p for p in moved if p not in old]
        if old:                                                               # said, since main's later text may have missed it; not a failure
            lines.append(f"- `{ref}`: {len(old)} changed there before main's own later change, to compare if in doubt ({', '.join(Path(p).stem for p in old[:12])})")
        if new or moved:
            found += len(new) + len(moved)
            ids = lambda ps: ", ".join(Path(p).stem for p in ps[:12]) + (f" and {len(ps) - 12} more" if len(ps) > 12 else "")
            lines.append(f"- `{ref}`: " + "; ".join(x for x in (f"{len(new)} not on main ({ids(new)})" if new else "",
                                                                  f"{len(moved)} changed there ({ids(moved)})" if moved else "") if x))
    lines += ["", f"**stranded: {found or 'none'}**" + ("" if args.strict else " (report-only)")]
    print("\n".join(lines))
    return 1 if (found and args.strict) else 0


# ---- behaviour -----------------------------------------------------------------------------------------------------------
# The one harness for bot runs and prompts (WB-2; arch's withdrawn in its favour, board 8 Dec, WA-8). Each world is played by bots
# on this tree and on the merge base, on the same machine, and compared; nothing is stored (bot runs are deterministic).

# The worlds Zach named (8 Dec, through arch: "the ones used for monocultural runs or very big shared runs"): path from the
# repository root, and the bots that play it ("runs": the runs bots, which reach more of Eelmouth).
BEHAVIOUR = {
    "world0b": ("tests/fixtures/world0b_sonnet55.yaml", True),
    "m1": ("tests/fixtures/mono_m1.yaml", True),
    "m5": ("tests/fixtures/mono_m5.yaml", True),
    "w4": ("cybertron2/specs/peoples/w4.yaml", True),
    "runs_models": ("cybertron2/specs/water/runs_models.yaml", True),
    "eelmouth": ("cybertron2/specs/nutrition/eelmouth.yaml", "runs"),
}
BEHAVIOUR_DAYS = 6
SCHEMA_PEOPLE = 5          # reply schemas compared for this many people a world (the first by name alive at the end)


def canonical(x) -> str:
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def play(args) -> int:
    """Run inside a tree (PYTHONPATH = the tree): play one world with bots and write what the comparison reads to out/summary.json.
    The world compared by value (keys sorted: rows moved without a value changed are no difference); outcome counts; every request's
    text and each system prompt; the reply schema at the end."""
    import hashlib
    import sqlite3
    import zlib
    from cybertron2.engine import journal as JN, run as RUN
    out = Path(args.out)
    bots = {"true": True, "runs": "runs"}[args.bots]
    with contextlib.redirect_stdout(io.StringIO()):
        RUN.run(args.spec, out, days=args.days, bots=bots)
    con = sqlite3.connect(str(out / "run.db"))
    steps, final = {}, None
    # through checkpoint(), which every engine this may play has: the merge base's journal can be older than this tree's
    for step, attempt in con.execute("SELECT step, attempt FROM steps WHERE status = 'committed' ORDER BY rowid"):
        final = JN.checkpoint(out / "run.db", step, attempt)["world"]
        steps[step] = hashlib.sha256(canonical(final).encode()).hexdigest()[:16]
    counts = collections.Counter(f"event {k}" for (k,) in con.execute("SELECT kind FROM events"))
    blobs = dict(con.execute("SELECT sha, z FROM blobs"))
    prompts = {f"{key}": zlib.decompress(blobs[sha]).decode() for key, sha in
               con.execute("SELECT key, message_sha FROM requests WHERE attempt = 1 AND message_sha IS NOT NULL") if sha in blobs}
    con.close()
    sys.path.insert(0, str(Path(__file__).resolve().parent))   # the tools beside this one, on either tree's engine
    from results_reader import RS
    # every refusal and crash, not only acts past one's units ("Not done"), which is all this counted before WF-2
    for line in (out / "turns.jsonl").read_text().splitlines():
        counts["acts refused"] += sum(1 for x in RS.of_turn(json.loads(line)) if not x.ok)
    for line in (out / "days.jsonl").read_text().splitlines():
        counts["deaths"] += len(json.loads(line).get("deaths") or [])
    run = json.loads((out / "run.json").read_text())
    for agent, text in (run.get("systems") or {}).items():
        prompts[f"system {agent}"] = text if isinstance(text, str) else canonical(text)
    schemas = {}
    try:                                                     # the reply schema models answer in (arch, WA-8): enums can reorder
        from cybertron2.engine import prompt as PR          # when rows move, with no prompt line changed
        from cybertron2.engine.features.waters import api as WA
        from cybertron2.engine.here import Here, Mind
        from cybertron2.engine.world import World
        w = World(run["spec"])
        w.s = final
        WA.link(w)                                           # a body's stock one record again (D2-229)
        for a in sorted(p for p, v in final["people"].items() if v.get("alive", True))[:SCHEMA_PEOPLE]:
            schemas[a] = json.dumps(PR.schema_for(Here(w, a), Mind(w, a)), indent=1, ensure_ascii=False)
    except Exception as e:  # noqa: BLE001 -- an older tree may lack these; the comparison says so
        schemas = {"(not read)": f"{type(e).__name__}: {e}"}
    try:                                                     # the act tour (WA-8, wave 0.1): every act tried before the last
        sys.path.insert(0, str(Path(__file__).resolve().parent))   # day's work; this tree's tour on either tree's engine
        import act_tour
        tour = act_tour.tour(out)
    except Exception as e:  # noqa: BLE001 -- a tour that cannot run says so in the comparison
        tour = {"error": f"{type(e).__name__}: {e}"}
    try:                                                     # the event tour (WA-12): a death, a birth, plots changing hands and
        import event_tour                                    # a building raised, which the worlds' six days hold none or few of
        events = event_tour.tour(out)
    except Exception as e:  # noqa: BLE001 -- a tour that cannot run says so in the comparison
        events = {"error": f"{type(e).__name__}: {e}"}
    try:                                                     # the checkpoint property (WA-8, wave 0.2)
        import checkpoint_property
        prop = checkpoint_property.check(out)
    except Exception as e:  # noqa: BLE001 -- a check that cannot run says so
        prop = {"error": f"{type(e).__name__}: {e}"}
    (out / "summary.json").write_text(canonical({"steps": steps, "final": final, "counts": counts, "prompts": prompts,
                                                 "schemas": schemas, "tour": tour, "events": events,
                                                 "property": prop}))
    return 0


def play_in(tree: Path, name: str, days: int, out: Path, hashseed=None) -> dict:
    """Play `name` with the code of `tree`; the tree's own copy of the world when it has one, else this tree's."""
    import os
    rel, bots = BEHAVIOUR[name]
    spec = tree / rel if (tree / rel).exists() else ROOT / rel
    env = dict(os.environ, PYTHONPATH=str(tree), **({"PYTHONHASHSEED": str(hashseed)} if hashseed is not None else {}))
    r = subprocess.run([sys.executable, str(ROOT / "tools/arch_checks.py"), "_play", str(spec), str(out), "--days", str(days),
                        "--bots", "runs" if bots == "runs" else "true"], cwd=tree, env=env, capture_output=True, text=True)
    if r.returncode or not (out / "summary.json").exists():
        return {"error": ((r.stderr or r.stdout).strip().splitlines() or ["no run"])[-1]}
    s = json.loads((out / "summary.json").read_text())
    s["counts"] = collections.Counter(s["counts"])
    s["borrowed"] = spec.is_relative_to(ROOT) and tree != ROOT
    return s


def paths(a, b, path="", out=None, limit=12) -> list:
    """The first fields where two states differ."""
    out = [] if out is None else out
    if len(out) >= limit:
        return out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b), key=str):
            if k not in a or k not in b:
                out.append(f"{path}/{k}: {'added' if k not in a else 'removed'}")
            else:
                paths(a[k], b[k], f"{path}/{k}", out, limit)
            if len(out) >= limit:
                break
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b, strict=True)):
            paths(x, y, f"{path}[{i}]", out, limit)
    elif canonical(a) != canonical(b):
        out.append(f"{path}: {json.dumps(a)[:60]} -> {json.dumps(b)[:60]}")
    return out


def first_diff(a: dict, b: dict, keys: list, label: str) -> list:
    import difflib
    d = list(difflib.unified_diff(a.get(keys[0], "").splitlines(), b.get(keys[0], "").splitlines(), f"base {keys[0]}",
                                  f"here {keys[0]}", lineterm="", n=1))
    return ["", f"{label}, the first of {len(keys)}:", "```diff"] + d[:40] + (["..."] if len(d) > 40 else []) + ["```"]


def prompt_length(run: dict) -> float:
    """The mean length of what one request sends (the turn's text, system prompts aside): what a model reads and is paid for."""
    xs = [len(t) for k, t in run["prompts"].items() if not k.startswith("system ")]
    return sum(xs) / len(xs) if xs else 0.0


def trailer(cs, name) -> list:
    return [m.group(1).strip() for _, _, body in cs for m in re.finditer(rf"^{name}:\s*(.+)$", body, re.M)]


def behaviour(args) -> int:
    import concurrent.futures as CF
    import os
    base = merge_base(args.base)
    tmp = Path(tempfile.mkdtemp(prefix="c2beh-"))
    runs = {}
    try:
        git("worktree", "add", "--detach", "--quiet", str(tmp / "base"), base)
        jobs = [(n, side, tree) for n in args.worlds for side, tree in (("base", tmp / "base"), ("here", ROOT))]
        with CF.ThreadPoolExecutor(max_workers=args.jobs or os.cpu_count() or 2) as ex:
            got = ex.map(lambda j: play_in(j[2], j[0], args.days, tmp / f"{j[1]}-{j[0]}"), jobs)
            runs = {(n, side): r for (n, side, _), r in zip(jobs, got, strict=True)}
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", str(tmp / "base")], cwd=ROOT, capture_output=True)
        shutil.rmtree(tmp, ignore_errors=True)
    cs = commits(base)
    lines = [f"## Behaviour against the merge base ({args.base}, {base[:8]}): bot runs of {args.days} days", ""]
    changed, shown, lost, prop_bad = [], [], [], []
    for n in args.worlds:
        b, h = runs[(n, "base")], runs[(n, "here")]
        if "error" in b or "error" in h:
            lines += [f"### `{n}`: does not run" + "".join(f"; {side}: {r['error']}" for side, r in (("base", b), ("here", h))
                                                          if "error" in r), ""]
            if "error" in h:
                changed.append(n)
            continue
        first = next((st for st in h["steps"] if b["steps"].get(st) != h["steps"][st]), None)
        if first is None and list(b["steps"]) != list(h["steps"]):
            first = "(the steps run differ)"
        dp = sorted(k for k in set(b["prompts"]) | set(h["prompts"]) if b["prompts"].get(k) != h["prompts"].get(k))
        ds = sorted(k for k in set(b["schemas"]) | set(h["schemas"]) if b["schemas"].get(k) != h["schemas"].get(k))
        lb, lh = prompt_length(b), prompt_length(h)
        grew = f" ({(lh - lb) / lb:+.1%})" if lb and lh != lb else ""
        lines.append(f"### `{n}`: world {'unchanged' if first is None else 'differs from ' + first}; prompts changed: {len(dp)} "
                     f"of {len(h['prompts'])}; reply schemas changed: {len(ds)} of {len(h['schemas'])}; prompt length "
                     f"{lh:,.0f} characters a request{grew}"
                     + (" (the base played this tree's copy of the world)" if b.get("borrowed") else ""))
        if first is not None:
            changed.append(n)
            lines += ["", "Fields that differ at the end:"] + [f"- `{p}`" for p in paths(b["final"], h["final"])]
        if dp or ds:
            shown.append(n)
        tb, th = b.get("tour") or {}, h.get("tour") or {}
        if "error" in tb or "error" in th or not th:
            lines += ["", "Act tour: does not run" + "".join(f"; {side}: {t.get('error', 'missing')}" for side, t in
                                                             (("base", tb), ("here", th)) if "error" in t or not t)]
        else:
            import act_tour
            tc = act_tour.compare(tb, th)
            n_diff = len(tc["changed"]) + len(tc["added"]) + len(tc["removed"])
            diff = (f"{len(tc['changed'])} changed, {len(tc['added'])} added, {len(tc['removed'])} removed" if n_diff
                    else "unchanged")
            lines += ["", f"Act tour ({th['counts']['attempts']} acts by {', '.join(th['people'])} before {th['step']}'s work, "
                          f"plain and stocked): {diff}; refused {th['counts']['refused']}, errors {th['counts']['errors']}"
                          + (f"; gaps: {'; '.join(th['gaps'])}" if th.get("gaps") else "")]
            if n_diff and n not in changed:
                changed.append(n)
            for k, x, y in tc["shown"]:
                lines.append(f"- `{k[:140]}`: {str(x['r'])[:100]!r} -> {str(y['r'])[:100]!r}"
                             + ("" if x["r"] != y["r"] else f" (cost {x['c']} -> {y['c']}; state {x['h']} -> {y['h']})"))
        eb, eh = b.get("events") or {}, h.get("events") or {}
        if "error" in eb or "error" in eh or not eh:
            lines += ["", "Event tour: does not run" + "".join(f"; {side}: {t.get('error', 'missing')}" for side, t in
                                                              (("base", eb), ("here", eh)) if "error" in t or not t)]
        else:
            import event_tour
            ec = event_tour.compare(eb, eh)
            lines += ["", f"Event tour ({'; '.join(k + ': ' + str(v.get('who')) for k, v in eh['results'].items())}): "
                          + (f"{len(ec['changed'])} of {len(eh['results'])} changed" if ec["changed"] else "unchanged")
                          + (f"; not toured: {', '.join(eh['missing'])}" if eh.get("missing") else "")]
            for k, x, y in ec["shown"]:
                lines.append(f"- `{k}`: " + ("; ".join(f"`{q}`" for q in paths(x.get("delta") or x, y.get("delta") or y, limit=6))
                                             or f"{x.get('error') or x.get('out')} -> {y.get('error') or y.get('out')}"))
            if ec["changed"] and n not in changed:
                changed.append(n)
        pr = h.get("property") or {}
        if "error" in pr or not pr:
            lines += ["", f"Checkpoint property: does not run ({pr.get('error', 'missing')})"]
        else:
            import checkpoint_property
            bad = checkpoint_property.unexpected(pr)
            cls = collections.Counter(d["class"] for d in pr["differences"].values())
            lines += ["", f"Checkpoint property ({pr['steps']} steps replayed): "
                          + ("holds" if not bad else f"{len(bad)} written outside apply") + f"; designed {cls['designed']}, "
                          f"known leaks {cls['known']} ({', '.join(k for k, d in pr['differences'].items() if d['class'] == 'known')})"]
            lines += [f"- outside apply: `{x}`" for x in bad[:12]]
            prop_bad += [f"`{n}` {x}" for x in bad]
        if dp:
            lines += first_diff(b["prompts"], h["prompts"], dp, "Prompts")
        if ds:
            lines += first_diff(b["schemas"], h["schemas"], ds, "Reply schemas")
        keys = sorted(set(b["counts"]) | set(h["counts"]))
        moved = [(k, b["counts"][k], h["counts"][k]) for k in keys if b["counts"][k] != h["counts"][k]]
        if moved:
            lines += ["", "| outcome | base | here |", "|---|---:|---:|"] + [f"| {k} | {x} | {y} |" for k, x, y in moved]
        lost += [f"`{n}` {k}" for k, x, y in moved if x > 0 and y == 0 and k not in ("deaths", "acts refused")]
        lines.append("")
    why_b, why_i = trailer(cs, "Behaviour-Change"), trailer(cs, "Instrument-Change")
    probs = []
    if changed and not why_b:
        probs.append(f"behaviour changed ({', '.join(changed)}) and no commit says why in a `Behaviour-Change:` trailer")
    if shown and not why_i:
        probs.append(f"what agents read changed ({', '.join(shown)}) and no commit says why in an `Instrument-Change:` trailer")
    if lost:
        probs.append("an outcome that happened at the base happens no more: " + "; ".join(lost))
    if prop_bad:
        probs.append("the checkpoint property fails (a write outside apply, or a change filed under the wrong step): "
                     + "; ".join(prop_bad[:6]))
    lines += [f"- stated: {x}" for x in why_b + why_i] + [f"- problem: {x}" for x in probs]
    lines += ["", f"**behaviour: {'FAIL' if probs else 'ok'}**" + ("" if args.strict else " (report-only)")]
    print("\n".join(lines))
    return 1 if (probs and args.strict) else 0



# ---- determinism ---------------------------------------------------------------------------------------------------------
GENERATED = ("cybertron2/specs/ladder/ladder_b00_gen.yaml",)   # worlds the generator builds, people included
HASHSEEDS = (1, 31337)


def determinism(args) -> int:
    """The same code, run twice under two different PYTHONHASHSEED values (neon's proposal §4D; WB-4): bot runs of the behaviour
    worlds and the generator's worlds must come out the same. A difference is an order taken from a set or a dict of hashed keys
    (a tie broken by iteration order, say) and makes a run depend on the process that ran it."""
    import concurrent.futures as CF
    import os
    tmp = Path(tempfile.mkdtemp(prefix="c2det-"))

    def gen(spec, seed):
        out = tmp / f"gen-{seed}-{Path(spec).stem}.yaml"
        env = dict(os.environ, PYTHONHASHSEED=str(seed))
        r = subprocess.run([sys.executable, "-m", "cybertron2.landgen", spec, "--out", str(out), "--people"], cwd=ROOT, env=env,
                           capture_output=True, text=True)
        if r.returncode:
            return {"error": ((r.stderr or r.stdout).strip().splitlines() or ["no world"])[-1]}
        text = out.read_text().split("\n", 2)[-1]                         # the first two lines name the file itself
        return {"world": text, "cells": (out.with_suffix("").with_suffix(".cells.npz")).read_bytes()
                if out.with_suffix("").with_suffix(".cells.npz").exists() else b""}

    try:
        jobs = [("run", n, s) for n in args.worlds for s in HASHSEEDS] + [("gen", g, s) for g in GENERATED for s in HASHSEEDS]
        with CF.ThreadPoolExecutor(max_workers=args.jobs or os.cpu_count() or 2) as ex:
            got = list(ex.map(lambda j: play_in(ROOT, j[1], args.days, tmp / f"{j[2]}-{j[1]}", hashseed=j[2]) if j[0] == "run"
                              else gen(j[1], j[2]), jobs))
        res = {(k, n, s): r for (k, n, s), r in zip(jobs, got, strict=True)}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    a, b = HASHSEEDS
    lines, bad = [f"## Determinism: the same code under PYTHONHASHSEED {a} and {b}", ""], []
    for n in args.worlds:
        x, y = res[("run", n, a)], res[("run", n, b)]
        if "error" in x or "error" in y:
            lines.append(f"- `{n}`: does not run ({x.get('error') or y.get('error')})")
            bad.append(n)
            continue
        first = next((st for st in x["steps"] if x["steps"][st] != y["steps"].get(st)), None)
        dp = sorted(k for k in set(x["prompts"]) | set(y["prompts"]) if x["prompts"].get(k) != y["prompts"].get(k))
        ds = sorted(k for k in set(x["schemas"]) | set(y["schemas"]) if x["schemas"].get(k) != y["schemas"].get(k))
        same = first is None and not dp and not ds and list(x["steps"]) == list(y["steps"])
        lines.append(f"- `{n}` ({args.days} days with bots): " + ("the same" if same else
                     f"DIFFERS: world from {first}; prompts {len(dp)}; reply schemas {len(ds)}"))
        if not same:
            bad.append(n)
            lines += [f"  - `{p}`" for p in paths(x["final"], y["final"], limit=6)]
            if dp:
                lines += first_diff(x["prompts"], y["prompts"], dp, "Prompts")
    for g in GENERATED:
        x, y = res[("gen", g, a)], res[("gen", g, b)]
        if "error" in x or "error" in y:
            lines.append(f"- generator `{g}`: does not build ({x.get('error') or y.get('error')})")
            bad.append(g)
            continue
        same = x == y
        lines.append(f"- generator `{g}`: " + ("the same" if same else "DIFFERS"))
        if not same:
            bad.append(g)
            import difflib
            d = list(difflib.unified_diff(x["world"].splitlines(), y["world"].splitlines(), f"hashseed {a}", f"hashseed {b}",
                                          lineterm="", n=2))
            lines += ["```diff"] + d[:30] + ["```"]
    lines += ["", f"**determinism: {'FAIL' if bad else 'ok'}**"]
    print("\n".join(lines))
    return 1 if bad else 0



# ---- selfcheck -----------------------------------------------------------------------------------------------------------
# Faults planted to prove the checks are alive (neon's proposal §4G; WB-4): each check named beside a fault must pass on a scratch
# copy of this commit and fail once the fault is put in (a check that fails on the clean tree proves nothing). A plant whose text is no longer in the file fails too: the code moved, and the plant
# must move with it, or the check would go unproven without anyone seeing.
FAULTS = [
    ("a prompt heading renamed", "cybertron2/engine/view.py", 'f"## Now\\n{cal', 'f"## Today\\n{cal',
     ["tools/arch_checks.py", "behaviour", "--base", "HEAD", "--worlds", "eelmouth", "--days", "2", "--strict"]),
    ("a tie broken by hash order", "cybertron2/landgen/write.py", '"position": max(sorted(set(fields["position"][rc].tolist())),',
     '"position": max(set(fields["position"][rc].tolist()),', ["tools/arch_checks.py", "determinism", "--worlds"]),
    ("the water relink on load dropped", "cybertron2/engine/run.py", "        WA.link(w)  ", "        pass  ",
     ["-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_run_invariants.py", "-k", "shares and eelmouth"]),
    ("a GitHub token kind no longer caught", "cybertron2/infra/privacy.py", "gh[pousr]_", "gh[po]_",
     ["-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_privacy_adversarial.py"]),
    ("a waiver added to a world, unannounced", "cybertron2/specs/valley_s5.yaml", "\ndays: 20\n", "\ndays: 20\nwarn_only: true\n",
     ["tools/arch_checks.py", "guard", "--base", "HEAD~1", "--strict"]),
]


def selfcheck(args) -> int:
    import os
    tmp = Path(tempfile.mkdtemp(prefix="c2self-"))
    wt = tmp / "tree"
    lines, bad = ["## Self-check: faults planted, each check must fail", ""], []
    try:
        head = git("rev-parse", "HEAD").strip()
        git("worktree", "add", "--detach", "--quiet", str(wt), head)
        env = dict(os.environ, PYTHONPATH=str(wt), GIT_AUTHOR_NAME="selfcheck", GIT_AUTHOR_EMAIL="selfcheck@example.invalid",
                   GIT_COMMITTER_NAME="selfcheck", GIT_COMMITTER_EMAIL="selfcheck@example.invalid")
        for name, rel, old, new, cmd in FAULTS:
            if args.only and not any(o in name for o in args.only):
                continue
            subprocess.run(["git", "checkout", "--quiet", "--detach", "--force", head], cwd=wt, capture_output=True)   # clean again
            f = wt / rel
            text = f.read_text()
            if text.count(old) != 1:
                lines.append(f"- {name}: NOT PLANTED: `{old[:50]}` is not in `{rel}` once (move the plant with the code)")
                bad.append(name)
                continue
            results = []
            for planted in (False, True):                        # first the clean tree, where the check must pass; then the fault
                subprocess.run(["git", "checkout", "--quiet", "--detach", "--force", head], cwd=wt, capture_output=True)
                if planted:
                    f.write_text(text.replace(old, new))
                if "guard" in cmd:                               # the guard reads commits: the change goes in as one, unannounced
                    subprocess.run(["git", "commit", "--quiet", "--no-verify", "--allow-empty", "-am", "build W-0: a change"],
                                   cwd=wt, env=env, capture_output=True)
                results.append(subprocess.run([sys.executable, *cmd], cwd=wt, env=env, capture_output=True, text=True))
            clean, faulty = results
            if clean.returncode != 0:
                tail = ((clean.stdout + clean.stderr).strip().splitlines() or [""])[-1][:120]
                lines.append(f"- {name}: CHECK BROKEN: `{' '.join(cmd[:3])}` fails on the clean tree too ({tail})")
                bad.append(name)
                continue
            caught = faulty.returncode != 0
            lines.append(f"- {name} (`{rel}`): " + ("caught" if caught else f"NOT CAUGHT by `{' '.join(cmd[:3])}`"))
            if not caught:
                bad.append(name)
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", str(wt)], cwd=ROOT, capture_output=True)
        shutil.rmtree(tmp, ignore_errors=True)
    lines += ["", f"**selfcheck: {'FAIL' if bad else 'ok'}** ({len(bad)} of the planted faults not caught)"]
    print("\n".join(lines))
    return 1 if bad else 0


# ---- shard ---------------------------------------------------------------------------------------------------------------

def test_files() -> list:
    """Every test file the suite holds: tests/, and each feature's own tests (engine/features/<name>/tests/, DA-25 item 5a)."""
    found = list((ROOT / "tests").glob("test_*.py")) + list((ROOT / "cybertron2/engine/features").glob("*/tests/test_*.py"))
    return sorted(str(p.relative_to(ROOT)) for p in found)


def shard(args) -> int:
    known = json.loads((ROOT / "tests/durations.json").read_text())["files"]
    files = test_files()
    weight = {f: max(known.get(f, 10.0), 2.0) for f in files}             # a file not measured yet counts as 10 s; none below 2
    loads, out = [0.0] * args.of, [[] for _ in range(args.of)]
    for f in sorted(files, key=lambda f: (-weight[f], f)):                 # longest first, each to the lightest shard
        i = loads.index(min(loads))
        loads[i] += weight[f]
        out[i].append(f)
    print(" ".join(sorted(out[args.index])))
    print(f"shard {args.index} of {args.of}: {len(out[args.index])} files, about {loads[args.index]:.0f} s measured", file=sys.stderr)
    return 0


# Paths no world, engine test or picture reads: a change to these alone runs the records' tests and not the engine's (Zach, 27 Dec).
APART = re.compile(r"^(docs/|\.claude/|tools/records[^/]*\.py$|tests/test_records[^/]*\.py$|\.gitattributes$|(CLAUDE|README)\.md$"
                   r"|\.github/workflows/records[^/]*\.yml$)")


def scope(args) -> int:
    r = subprocess.run(["git", "diff", "--name-only", "--no-renames", f"{args.base}...HEAD"], cwd=ROOT, capture_output=True, text=True)
    touching = [p for p in r.stdout.splitlines() if p and not APART.match(p)]
    engine = bool(r.returncode or not r.stdout.strip() or touching)
    print(f"engine={'true' if engine else 'false'}")
    print("could change how a world plays: " + (", ".join(touching[:5]) or "not known, so everything runs") if engine
          else "records and documents only: the engine's tests are left out", file=sys.stderr)
    return 0


DOCUMENTS = re.compile(r"^(docs/|\.claude/|(CLAUDE|README)\.md$)")       # narrower than APART: the records' tools are code, and have tests


def carried(paths, runs):
    """The run whose verdict a push may take, or None: it changed documents alone, and the commit before it was checked, or is being."""
    if not paths or not all(DOCUMENTS.match(p) for p in paths):
        return None
    known = [r for r in runs if r["status"] != "completed" or r["conclusion"] in ("success", "failure", "timed_out")]
    return max(known, key=lambda r: r["id"])["id"] if known else None            # one cancelled says nothing: then all is run


def _api(path):
    import os
    r = subprocess.run(["gh", "api", f"repos/{os.environ['GITHUB_REPOSITORY']}/{path}"], capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else {}


def carry(args) -> int:
    import time
    if args.wait:
        for _ in range(180):                                               # 45 minutes: longer than any job may take
            r = _api(f"actions/runs/{args.wait}")
            if r.get("status") == "completed":
                print(f"this push added documents alone; the code before it: {r['conclusion']} ({r['html_url']})")
                return 0 if r["conclusion"] == "success" else 1
            time.sleep(15)
        print(f"run {args.wait} did not end")
        return 1
    r = subprocess.run(["git", "diff", "--name-only", "--no-renames", args.before, args.head], cwd=ROOT, capture_output=True, text=True)
    paths = r.stdout.split("\n")[:-1] if r.returncode == 0 else []
    got = carried(paths, _api(f"actions/workflows/ci.yml/runs?event=pull_request&head_sha={args.before}").get("workflow_runs", [])) if paths else None
    print(f"carry={got or ''}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("load")
    a.add_argument("--days", type=int, default=DAYS)
    a.add_argument("--worlds", nargs="*", default=list(WORLDS))
    for name in ("guard", "compare"):
        a = sub.add_parser(name)
        a.add_argument("--base", default="origin/main")
        a.add_argument("--strict", action="store_true")
        if name == "compare":
            a.add_argument("--today", help="the day both trees are read on (YYYY-MM-DD); default today")
    a = sub.add_parser("stranded")
    a.add_argument("--main", default="origin/main")
    a.add_argument("--strict", action="store_true")
    a = sub.add_parser("behaviour")
    a.add_argument("--base", default="origin/main")
    a.add_argument("--strict", action="store_true")
    a.add_argument("--days", type=int, default=BEHAVIOUR_DAYS)
    a.add_argument("--worlds", nargs="*", default=list(BEHAVIOUR), choices=list(BEHAVIOUR))
    a.add_argument("--jobs", type=int, default=0, help="runs at once; default one a core")
    a = sub.add_parser("determinism")
    a.add_argument("--days", type=int, default=3)
    a.add_argument("--worlds", nargs="*", default=list(BEHAVIOUR), choices=list(BEHAVIOUR))
    a.add_argument("--jobs", type=int, default=0)
    a = sub.add_parser("selfcheck")
    a.add_argument("--only", nargs="*", help="only the faults whose names hold one of these words")
    a = sub.add_parser("_play")                                     # internal: run inside a tree by behaviour
    a.add_argument("spec")
    a.add_argument("out")
    a.add_argument("--days", type=int, required=True)
    a.add_argument("--bots", choices=("true", "runs"), required=True)
    a = sub.add_parser("shard")
    a.add_argument("--index", type=int, required=True)
    a.add_argument("--of", type=int, required=True)
    sub.add_parser("scope").add_argument("--base", default="origin/main")
    a = sub.add_parser("carry")
    a.add_argument("--before", default="")
    a.add_argument("--head", default="")
    a.add_argument("--wait", default="")
    args = ap.parse_args()
    return {"load": load, "guard": guard, "compare": compare, "stranded": stranded, "behaviour": behaviour, "determinism": determinism,
            "selfcheck": selfcheck, "_play": play, "shard": shard, "scope": scope, "carry": carry}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
