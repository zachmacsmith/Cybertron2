"""The register of bugs and changes (WR-5; docs/cybertron2/proposals/bug_register.md; DR-3, DR-5): two kinds of entry, and what follows from them.

  bug new "what happens" --type engine|interface|report --part P (--run R --day N [--who NAME] | --version V --where FILE:LINE) [--size S] [--text "..."]
  bug seen B --run R --day N [--who NAME] [--note "..."]     a sighting; one after its fix raises a flag
  bug check B --version V --yes FILE:LINE | --no FILE:LINE   its code read in a version
  bug confirm B --why "..." | bug shut B --why "..." [--same-as B2]
  bug evidence B --says for|against|cause --strength made|read|seen|guess --where W --what "..."     added by date, never rewritten (D4-135)
  bug next [--most N]                                        the bugs the investigator should look into first
  bugs [--version V] [--part P] [--open] [--json]
  change new "what, in a reader's words" --line frozen|next --type number|rule|message|fix --part P [--size headline|detail]
         [--from X --to Y] [--fixes B,..] [--fulfils ID,..] [--part-fixes "B: what is left"] [--guard TEST | "none: why"] [--touches T,..] [--commits C,..]
  change import FILE.yaml --version V   |  change release V --line L      fills the version of that line's changes that have none
  changes [--version V] [--json]
  change-check --base REF [--body FILE]   a change to the engine's files names a change entry, or says "no change to the rules"

A bug (B) says what is wrong and where it was seen; a change (E) what was done to the engine, and which bugs it fixes. Whether a version has a bug is
worked out (`standing`) and never typed. docs/cybertron2/bugs.md is a page made from the entries: its prose is items/_views/BUGS.md.
`changes(version)` and `faults(version)` give both in the shapes tools/engine_versions.py and tools/wiki.py read.
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import re
import subprocess

import records as R

PAGE = "docs/cybertron2/bugs.md"
VERSIONS = os.path.join(R.C2, "engine_versions")
PARTS = ["animals", "births", "building", "death", "farming", "fire", "fishing", "food", "gathering", "households", "hunting", "illness", "knowledge",
         "memory", "players", "property", "signs", "stores", "talk", "travel", "work"]
TYPES = {"bug": ["engine", "interface", "report"], "change": ["number", "rule", "message", "fix"]}
SURE = ["suspected", "confirmed", "not a bug"]
SIZES = {"bug": ["small", "some", "large"], "change": ["headline", "detail"]}
LINES = ["frozen", "next"]
SAYS = {"for": "shows that it is real", "against": "shows that it is not, or is not what the entry says", "cause": "says what makes it happen"}
STRENGTH = {"made": "made to happen in a small world", "read": "read in the code", "seen": "seen in a run", "guess": "a guess"}      # strongest first
HEAD = "https://huggingface.co/datasets/zachmacsmith/cybertron2-runs/resolve/main/runs/"
ENGINE = re.compile(r"cybertron2/(engine|wild|infra/llm)[/.].*py$")
QUIET = re.compile(r"(?i)\bno change to the rules\b")
HAS, PROBABLY, FIXED, NOT, UNKNOWN, BACK = "has it", "probably has it", "fixed", "does not have it", "not checked", "came back"


# ---------------------------------------------------------------------- versions
def order(v) -> tuple:
    return tuple(int(x) for x in re.findall(r"\d+", v))


def series(v) -> str:
    """The versions that follow one another: 0.1.0 and 0.1.1. Another 0.x is another line, and says nothing of this one (DE-6)."""
    return v.rsplit(".", 1)[0]


def versions(items) -> list:
    """Every engine version known: the registry's files, and any an entry names."""
    got = {os.path.basename(p)[:-5] for p in glob.glob(os.path.join(VERSIONS, "*.yaml"))}
    for it in items.values():
        got |= {s.get("version") for s in as_rows(it.get("seen")) + as_rows(it.get("checked"))}
        if it.get("kind") == "change":
            got.add(it.get("version"))
    return sorted((v for v in got if v and re.fullmatch(r"\d+\.\d+\.\d+", v)), key=order)


def as_rows(v) -> list:
    return [x for x in v if isinstance(x, dict)] if isinstance(v, list) else []


def bugs_of(items) -> dict:
    return {i: it for i, it in items.items() if it.get("kind") == "bug"}


def changes_of(items) -> dict:
    return {i: it for i, it in items.items() if it.get("kind") == "change"}


def fixes(i, items) -> list:
    """[(version or "", change id, line)] of the changes that fix this bug whole."""
    return [(str(c.get("version") or ""), k, c.get("line", "")) for k, c in changes_of(items).items() if i in R.as_list(c.get("fixes"))]


def standing(i, v, items) -> tuple:
    """Whether version v has bug i, and why. Only what was seen, read or fixed on v's own line counts."""
    it = items[i]
    same = [f for f in fixes(i, items) if f[0] and series(f[0]) == series(v) and order(f[0]) <= order(v)]
    fix = max(same, key=lambda f: order(f[0]), default=None)
    yes = [(s["version"], "seen in " + str(s.get("run") or "a run")) for s in as_rows(it.get("seen")) if s.get("version")]
    yes += [(c["version"], "read at " + str(c.get("where", ""))) for c in as_rows(it.get("checked")) if c.get("has") == "yes"]
    here = [w for x, w in yes if x == v]
    if here:
        return (BACK, f"{here[0]}, after {fix[1]} fixed it in {fix[0]}") if fix else (HAS, here[0])
    no = next((c for c in as_rows(it.get("checked")) if c.get("has") == "no" and c.get("version") == v), None)
    older = [x for x, _ in yes if series(x) == series(v) and order(x) < order(v)]
    after = [x for x in older if not fix or order(x) >= order(fix[0])]
    if fix and not after:
        return FIXED, f"by {fix[1]} in {fix[0]}"
    if no:
        return NOT, f"read at {no.get('where', '')}"
    if after:
        return PROBABLY, f"{max(after, key=order)} has it, and nothing since fixes it"
    return UNKNOWN, ""


def summary(i, items, vs=None) -> str:
    """Its standing in every version, in a line."""
    by: dict = {}
    for v in vs or versions(items):
        by.setdefault(standing(i, v, items)[0], []).append(v)
    todo = [f"{k} on the {ln} line, not yet released" for v, k, ln in fixes(i, items) if not v]
    return "; ".join([f"{w}: {', '.join(by[w])}" for w in (BACK, HAS, PROBABLY, FIXED, NOT, UNKNOWN) if w in by] + ([f"fixed by {', '.join(todo)}"] if todo else []))


# ---------------------------------------------------------------------- a run's record
def provenance(run) -> dict:
    """The code a run ran under, from its own journal: a folder here, else the published copy."""
    for d in (run, os.path.join(R.ROOT, "runs", run)):
        for db in glob.glob(os.path.join(d, "journal*")) if os.path.isdir(d) else []:
            if os.path.isfile(db):
                import sqlite3
                try:
                    row = sqlite3.connect(f"file:{db}?mode=ro", uri=True).execute("select value from meta where key='provenance'").fetchone()
                except sqlite3.Error:
                    continue
                if row:
                    return json.loads(row[0])
    import tempfile
    import urllib.request
    try:
        import pyarrow.parquet as pq
        with tempfile.NamedTemporaryFile(suffix=".parquet") as f:
            with urllib.request.urlopen(urllib.request.Request(f"{HEAD}{run}/journal/meta.parquet", headers={"User-Agent": "records"}), timeout=30) as r:
                f.write(r.read())
            f.flush()
            rows = {r["key"]: r["value"] for r in pq.read_table(f.name).to_pylist()}
    except Exception as e:                                    # noqa: BLE001  said, and the version asked for by hand
        raise SystemExit(f"bug: {run}'s record could not be read ({type(e).__name__}: {str(e)[:120]}). If you know its engine from its record, add --version and --commit")
    return json.loads(rows["provenance"])


def engine_of(run) -> tuple:
    """(version or "", commit) of a run: the version whose files it recorded, by the version registry where there is one."""
    p = provenance(run)
    try:
        import engine_versions as E
        v = E.match(p.get("modules") or {}) or ""
    except ImportError:
        v = ""
    return v, str(p.get("git") or "")[:12]


def sighting(a) -> dict:
    v, commit = a.version, a.commit
    if not v:
        v, commit = engine_of(a.run)
        if not v:
            raise SystemExit(f"bug: {a.run} ran at commit {commit}, which matches no version in docs/cybertron2/engine_versions; add --version and --commit")
    return {k: x for k, x in (("run", a.run), ("day", a.day), ("who", a.who), ("version", v), ("commit", commit), ("note", a.note), ("on", str(R.TODAY))) if x}


# ---------------------------------------------------------------------- writing
def _get(i, kind):
    items = R.load_items()
    if i not in items or items[i].get("kind") != kind:
        raise SystemExit(f"{i}: no such {kind}")
    return items, items[i]


def _save(it, opens=False):
    prob = problems(it, R.load_items() | {it["id"]: it})
    if prob:
        raise SystemExit(f"{it['kind']}: " + "; ".join(prob))
    R.write_item(it)
    R.note("opens" if opens else "threads", it["id"] if opens else "W4-4")
    if opens:
        R.note("threads", *(R.as_list(it.get("parent")) or []))
    R.render()


def _seq(items, kind) -> int:
    return int(max([float(x.get("seq", 0) or 0) for x in items.values() if x.get("kind") == kind] + [0])) + 1


def alike(text, items, least=0.35) -> list:
    import records_precedents as P
    bs = bugs_of(items)
    ix = P.Index({i: f"{R.title_of(b)} {b.get('reader_title', '')} {b.get('reader_what', '')} {b.get('body', '')[:900]}" for i, b in bs.items()})
    return [i for s, i in ix.nearest(ix.vec(P.terms(text))) if s >= least][:3]


def bug_new(a) -> int:
    items = R.load_items()
    near = [] if a.really_new else alike(f"{a.title} {a.text}", items)
    if near:
        print("It may be known already:")
        for i in near:
            print(f"  {i}: {R.title_of(items[i])}")
        print(f"If it is one of these: bug seen {near[0]} --run ... --day ... If not, the same command with --really-new.")
        return 1
    it = {"id": R.next_id("B" + R.session_code()), "kind": "bug", "title": a.title, "owner": "37.4", "state": "open", "created": str(R.TODAY), "parent": ["W4-4"],
          "type": a.type, "part": a.part, "sure": "suspected", "sure_by": R.agent_name(), "size": a.size, "seq": _seq(items, "bug"), "body": a.text}
    if a.run:
        it["seen"] = [sighting(a)]
    if a.where:
        it["checked"] = [{"version": a.version, "has": "yes", "where": a.where, "by": R.agent_name(), "on": str(R.TODAY)}]
    _save(it, opens=True)
    print(it["id"])
    return 0


def bug_seen(a) -> int:
    items, it = _get(a.id, "bug")
    it["seen"] = as_rows(it.get("seen")) + [sighting(a)]
    _save(it)
    v = it["seen"][-1]["version"]
    s, why = standing(a.id, v, R.load_items())
    print(f"{a.id} in {v}: {s} ({why})")
    if s == BACK:
        import records_flags as F
        F.raise_flags([{"on": a.id, "kind": "concern", "line": f"A fixed bug came back in {v}: " + " ".join(R.short_title(it).split()[:16]), "evidence": why}], "bug register")
    return 0


def bug_check(a) -> int:
    items, it = _get(a.id, "bug")
    has = "yes" if a.yes else "no"
    row = {"version": a.version, "has": has, "where": a.yes or a.no, "by": R.agent_name(), "on": str(R.TODAY)}
    it["checked"] = [c for c in as_rows(it.get("checked")) if c.get("version") != a.version] + [row]
    _save(it)
    print(f"{a.id} in {a.version}: " + " ".join(standing(a.id, a.version, R.load_items())))
    return 0


def bug_evidence(a) -> int:
    items, it = _get(a.id, "bug")
    if a.strength != "guess" and not re.search(r"[\w./-]+:\d+|day \d+|\.py\b", a.where):
        raise SystemExit("bug: where is a file and line, a run and day, or the small world's file: someone else must be able to look")
    row = {"on": str(R.TODAY), "by": R.agent_name(), "says": a.says, "strength": a.strength, "where": a.where, "what": " ".join(a.what.split())}
    it["evidence"] = as_rows(it.get("evidence")) + [row]
    _save(it)
    print(f"{a.id}: {len(it['evidence'])} pieces of evidence")
    return 0


def due_to_look(items, today=None, rest=14) -> list:
    """The bugs to look into first: open, of this engine, not looked into these `rest` days. The large before the rest; in each, what is not sure, then
    what has no cause written; then the oldest."""
    import datetime
    now, last = datetime.date.fromisoformat(str(today or R.TODAY)), (versions(items) or [""])[-1]
    out = []
    for i, it in bugs_of(items).items():
        ev = as_rows(it.get("evidence"))
        if it.get("state") != "open" or (last and standing(i, last, items)[0] in (FIXED, NOT)):
            continue
        if ev and (now - datetime.date.fromisoformat(str(ev[-1]["on"]))).days < rest:
            continue
        cause = any(e["says"] == "cause" and e["strength"] in ("made", "read") for e in ev)
        out.append(((it.get("size") != "large", it.get("sure") != "suspected", cause, it.get("size") != "some", str(it.get("created"))), i))
    return [i for _, i in sorted(out)]


def bug_end(a, sure) -> int:
    items, it = _get(a.id, "bug")
    if sure == "confirmed" and not (as_rows(it.get("seen")) and as_rows(it.get("checked"))):
        raise SystemExit("bug: confirmed means its code was read and a run shows it: add the missing one first (bug check, bug seen)")
    it["sure"], it["sure_by"], it["sure_why"] = sure, R.agent_name(), a.why
    if sure == "not a bug":
        it["state"] = "shut"
        if a.same_as:
            it["same_as"], it["sure"] = a.same_as, it["sure"] if not a.same_as else "suspected"
    _save(it)
    return 0


def change_new(a) -> int:
    items = R.load_items()
    it = {"id": R.next_id("E" + R.session_code()), "kind": "change", "title": a.what, "owner": R.agent_name(), "state": "made", "created": str(R.TODAY),
          "parent": R.as_list(a.parent), "line": a.line, "type": a.type, "part": a.part, "size": a.size, "from": getattr(a, "from"), "to": a.to, "label": a.label,
          "fixes": R.as_list(a.fixes), "fulfils": R.as_list(a.fulfils), "fixes_in_part": [a.part_fixes] if a.part_fixes else [], "guard": a.guard, "touches": R.as_list(a.touches),
          "commits": R.as_list(a.commits), "seq": _seq(items, "change"), "body": a.text}
    _save(it, opens=True)
    print(it["id"])
    return 0


def change_import(path, version, line="frozen") -> int:
    """A version's changes written before this kind existed (a list in a file, as 0.1.1's were): `kind` is a change's type here, and a
    fix names its bug by the title readers are shown."""
    import yaml
    items = R.load_items()
    by = {b.get("reader_title") or R.title_of(b): i for i, b in bugs_of(items).items()}
    rows = yaml.safe_load(open(path, encoding="utf-8")) or []
    lost = [t for c in rows for t in c.get("fixes") or [] if t not in by and t not in items]
    if lost:
        raise SystemExit("change: these fixes name no bug: " + "; ".join(lost))
    if any(c.get("version") == version for c in changes_of(items).values()):
        raise SystemExit(f"change: {version} already has changes in the records")
    prefix, n, seq, made = "E" + R.session_code(), 0, _seq(items, "change"), []
    n = R.num(R.next_id(prefix))[1]
    for k, c in enumerate(rows):
        it = {"id": f"{prefix}-{n + k}", "kind": "change", "title": c["what"], "owner": R.agent_name(), "state": "made", "created": str(R.TODAY), "line": line,
              "type": c["kind"], "part": c["part"], "size": c["size"], "from": c.get("from"), "to": c.get("to"), "label": c.get("label"), "decision": c.get("decision"),
              "fixes": [by.get(t, t) for t in c.get("fixes") or []], "touches": c.get("touches") or [], "commits": c.get("commits") or [], "version": version,
              "guard": c.get("guard") or ("none: made before guards were kept" if c["kind"] == "fix" else ""), "seq": seq + k, "body": ""}
        made.append({x: (str(v) if isinstance(v, (int, float)) and x in ("from", "to") else v) for x, v in it.items() if v not in (None, "", [])})
    everything = items | {m["id"]: m for m in made}
    bad = [f"{m['title'][:50]}: {p}" for m in made for p in problems(m, everything)]
    if bad:
        raise SystemExit("change: " + "; ".join(bad))
    for m in made:
        R.write_item(m)
    R.note("opens", *[m["id"] for m in made])
    R.render()
    print(f"{len(made)} changes in {version}: {made[0]['id']} to {made[-1]['id']}")
    return 0


def change_release(version, line) -> int:
    got = [c for c in changes_of(R.load_items()).values() if c.get("line") == line and not c.get("version")]
    for c in got:
        c["version"] = version
        R.write_item(c)
    R.render()
    print(f"{len(got)} changes on the {line} line are in {version}: " + ", ".join(c["id"] for c in got))
    return 0


# ---------------------------------------------------------------------- checks
def problems(it, items) -> list:
    """What an entry still lacks, for `records check` and before one is written."""
    k = it.get("kind")
    if k not in TYPES:
        return []
    out = []
    for f, ok in (("type", TYPES[k]), ("part", PARTS), ("size", SIZES[k])):
        if it.get(f) not in ok and not (f == "size" and k == "bug" and not it.get(f)):
            out.append(f"{f} is one of {', '.join(ok)}")
    if k == "bug":
        if it.get("sure") not in SURE:
            out.append(f"sure is one of {', '.join(SURE)}")
        if not as_rows(it.get("seen")) and not as_rows(it.get("checked")):
            out.append("it was seen in no run and read in no version's code (--run and --day, or --version and --where)")
        out += [f"a sighting has no version: {s}" for s in as_rows(it.get("seen")) if not s.get("version")]
        out += [f"a piece of evidence lacks {f}: {e}" for e in as_rows(it.get("evidence")) for f in ("on", "by", "says", "strength", "where", "what") if not e.get(f)]
        if it.get("same_as") and it["same_as"] not in items:
            out.append(f"same_as names {it['same_as']}, which is not a bug")
        return out
    if it.get("line") not in LINES:
        out.append(f"line is one of {', '.join(LINES)}")
    named = R.as_list(it.get("fixes")) + [x.split(":")[0].strip() for x in R.as_list(it.get("fixes_in_part"))]
    out += [f"fixes {b}, which is not a bug" for b in named if (items.get(b) or {}).get("kind") != "bug"]
    out += [f"fulfils {x}, which is no record here" for x in R.as_list(it.get("fulfils")) if x not in items]
    if it.get("type") == "fix":
        if not named and not it.get("version"):
            out.append("a fix names the bug it fixes (--fixes, or --part-fixes \"B: what is left\")")
        g = str(it.get("guard") or "")
        if not g or re.fullmatch(r"none:?\s*", g):
            out.append("a fix has a guard, the test that failed before it and passes after, or \"none: why\"")
    if it.get("type") == "number" and not (it.get("from") and it.get("to") and R.as_list(it.get("touches"))):
        out.append("a number has --from, --to and --touches (the table it is in)")
    return out


def change_check(base, body="") -> int:
    """Whether a change to the engine says what it changed (reports; the behaviour check shows whether 'no change' is so)."""
    def git(*a):
        return subprocess.run(["git", *a], cwd=R.ROOT, capture_output=True, text=True).stdout
    files = [f for f in git("diff", "--name-only", f"{base}...HEAD").split("\n") if ENGINE.match(f)]
    if not files:
        print("**changes: ok** (no engine file changed)")
        return 0
    made = [os.path.basename(f)[:-3] for f in git("diff", "--name-only", "--diff-filter=A", f"{base}...HEAD", "--", "docs/cybertron2/items").split("\n")
            if re.match(r"E[0-9A-Z]{1,2}-\d+\.md$", os.path.basename(f))]
    told = git("log", "--format=%B", f"{base}..HEAD") + (open(body, encoding="utf-8").read() if body and os.path.exists(body) else "")
    if made:
        print(f"**changes: ok** ({len(files)} engine files; described by {', '.join(made)})")
        return 0
    if QUIET.search(told):
        print(f"**changes: said to be none** ({len(files)} engine files; \"no change to the rules\"). The behaviour check shows whether that is so.")
        return 0
    print(f"**changes: MISSING.** {len(files)} engine files changed ({', '.join(files[:4])}{' ...' if len(files) > 4 else ''}) and nothing says what that does to a run. "
          "Add an entry (`records change new ...`), or write \"no change to the rules\" in the pull request.")
    return 1


# ---------------------------------------------------------------------- reading
def row(i, items, vs=None) -> str:
    b = items[i]
    return f"{R.title_of(b)} ({i}; {b['type']}, {b['sure']}{', ' + b['size'] if b.get('size') else ''}; {summary(i, items, vs)}" + (f"; {wanted}" if (wanted := _wanted(i, items)) else "") + ")"


def _wanted(i, items) -> str:
    import records_pins
    return records_pins.wanted(i, items)


def pick(items, version="", part="", still=False) -> list:
    out = []
    for i, b in bugs_of(items).items():
        if (part and b.get("part") != part) or (still and b.get("state") != "open"):
            continue
        if version and standing(i, version, items)[0] not in (HAS, PROBABLY, BACK):
            continue
        out.append(i)
    size = {"large": 0, "some": 1, "small": 2}
    return sorted(out, key=lambda i: (size.get(items[i].get("size"), 3), R.num(i)))


def cmd_bugs(version, part, still, as_json) -> int:
    import records_threads as T
    items = R.load_items()
    ids = pick(items, version, part, still)
    if as_json:
        print(json.dumps(faults(version) if version else [{**items[i], "path": None, "standing": {v: standing(i, v, items)[0] for v in versions(items)}} for i in ids],
                         ensure_ascii=False, indent=1))
        return 0
    head = f"{len(ids)} bugs" + (f" that {version} has or probably has" if version else "") + (f", part {part}" if part else "")
    return T.cap([head] + ["  " + row(i, items, [version] if version else None) for i in ids], "One in full: open B. Narrower: --version V, --part P, --open")


def cmd_changes(version, as_json) -> int:
    import records_threads as T
    items = R.load_items()
    cs = {i: c for i, c in changes_of(items).items() if not version or c.get("version") == version}
    if as_json:
        print(json.dumps(changes(version) if version else [{**c, "path": None} for c in cs.values()], ensure_ascii=False, indent=1))
        return 0
    return T.cap([f"{len(cs)} changes" + (f" in {version}" if version else "")] + [
        f"  {c.get('version') or 'unreleased, ' + c.get('line', '')}  {c['part']}, {c['type']}: {c.get('label') or R.title_of(c)}"
        + (f", {c['from']} to {c['to']}" if c.get("from") else "") + (f"; fixes {', '.join(R.as_list(c.get('fixes')))}" if c.get("fixes") else "") + f" ({i})"
        for i, c in sorted(cs.items(), key=lambda x: (x[1].get("size") != "headline", x[1]["part"], R.num(x[0])))], "One in full: open E. --version V")


def page(i, items) -> list:
    """A bug or a change on one page, its sightings, checks and fixes in date order."""
    it = items[i]
    if it["kind"] == "change":
        out = [f"{R.title_of(it)} ({i})", f"  a {it['type']}, {it['part']}, {it['size']}; {it['line']} line; " + (f"in {it['version']}" if it.get("version") else "not yet released")]
        if it.get("from"):
            out.append(f"  {it.get('label') or 'from'}: {it['from']} to {it['to']}")
        out += [f"  fixes {b}: {R.title_of(items[b])}" for b in R.as_list(it.get("fixes")) if b in items]
        out += [f"  brings {x}, which was wanted: {R.title_of(items[x])}" for x in R.as_list(it.get("fulfils")) if x in items]
        out += [f"  fixes in part {x}" for x in R.as_list(it.get("fixes_in_part"))]
        return out + [f"  {k}: {', '.join(R.as_list(it[k])) if isinstance(it[k], list) else it[k]}" for k in ("guard", "touches", "commits", "decision", "causes") if it.get(k)]
    out = [f"{R.title_of(it)} ({i})", f"  {it['type']} bug, {it['part']}; {it['sure']} ({it.get('sure_by', '')})" + (f"; {it['size']}" if it.get("size") else "")
           + ("" if it.get("state") == "open" else "; shut" + (f": the same as {it['same_as']}" if it.get("same_as") else "")), "  " + summary(i, items), *([f"  {w}"] if (w := _wanted(i, items)) else [])]
    ev = [(s.get("on", ""), f"seen in {s.get('run', 'a run')}" + (f", day {s['day']}" if s.get("day") else "") + (f", {s['who']}" if s.get("who") else "")
           + f" (engine {s['version']}{', ' + s['commit'] if s.get('commit') else ''})" + (f": {s['note']}" if s.get("note") else "")) for s in as_rows(it.get("seen"))]
    ev += [(c.get("on", ""), f"{'in' if c['has'] == 'yes' else 'not in'} {c['version']}, read at {c.get('where', '')} by {c.get('by', '')}") for c in as_rows(it.get("checked"))]
    ev += [(e["on"], f"evidence {'about the cause' if e['says'] == 'cause' else e['says']}, {STRENGTH[e['strength']]} ({e['where']}; {e['by']}): {e['what']}") for e in as_rows(it.get("evidence"))]
    ev += [(str(items[k].get("created", "")), f"fixed by {k} ({'in ' + v if v else ln + ' line, unreleased'}): {R.title_of(items[k])}") for v, k, ln in fixes(i, items)]
    ev += [(str(c.get("created", "")), f"fixed in part by {k}: {x}") for k, c in changes_of(items).items() for x in R.as_list(c.get("fixes_in_part")) if x.startswith(i + ":")]
    out += [f"  {d} {x}" for d, x in sorted(ev, key=lambda e: e[0])]
    out += [f"  {k.replace('_', ' ')}: {it[k]}" for k in ("reader_seen", "breaks", "only_for", "sure_why", "note") if it.get(k)]
    return out + (it.get("body") or "").split("\n")


# ---------------------------------------------------------------------- the page made from them, and what the wiki's scripts read
def render_page(items) -> str:
    """bugs.md: the prose of _views/BUGS.md, with the entries where its marker stands; signed, so that a hand edit is noticed."""
    p = os.path.join(R.VIEWS, "BUGS.md")
    if not os.path.exists(p):
        return ""
    vs = versions(items)
    bs = {i: b for i, b in bugs_of(items).items() if b.get("state") == "open"}
    newest = {series(v): v for v in vs}                       # vs is oldest first
    gone = {i for i in bs if (now := {standing(i, v, items)[0] for v in newest.values()}) & {FIXED, NOT} and not now & {HAS, PROBABLY, BACK}}
    out = []
    for title, ids in (("Standing", set(bs) - gone), ("Gone from the newest version of its line", gone)):
        if not ids:
            continue
        out += [f"### {title} ({len(ids)})", ""]
        for part in PARTS:
            mine = [i for i in pick(items) if i in ids and items[i]["part"] == part]
            if mine:
                out += [f"**{part.capitalize()}**", ""] + [f"- {row(i, items, vs)}" for i in mine] + [""]
    text = open(p, encoding="utf-8").read().replace("<!-- records:bugs -->", "\n".join(out).rstrip())
    return text.rstrip("\n") + f"\n\n<!--made:{hashlib.sha1(text.strip().encode()).hexdigest()[:10]}-->\n"


def by_hand(text) -> bool:
    """Whether the page was edited since it was made."""
    m = re.search(r"\n*<!--made:([0-9a-f]{10})-->\n?\Z", text)
    return not m or hashlib.sha1(text[:m.start()].strip().encode()).hexdigest()[:10] != m.group(1)


def changes(v) -> list:
    """A version's changes as the version registry and the wiki read them: `kind` is a change's type, `fixes` the readers' names of the bugs, and `wanted` what was
    pinned and this brought."""
    keep = ("part", "size", "label", "from", "to", "touches", "commits", "decision", "guard", "line")
    items = R.load_items()

    def called(ids):
        return [items[i].get("reader_title") or R.title_of(items[i]).rstrip(".") for i in R.as_list(ids) if i in items]
    return [{"id": i, "kind": c["type"], **{k: c[k] for k in keep if c.get(k)}, "what": R.title_of(c), "fixes": called(c.get("fixes")), "wanted": called(c.get("fulfils"))}
            for i, c in sorted(changes_of(items).items(), key=lambda x: R.num(x[0])) if c.get("version") == v]


def read_as(b) -> str:
    """How sure a bug is, in the three words the website turns into a sentence: a run showed it and its code was read; a run alone; the code alone."""
    if b["sure"] == "confirmed":
        return "confirmed"
    run_only = as_rows(b.get("seen")) and not any(c.get("has") == "yes" for c in as_rows(b.get("checked")))
    return "likely" if run_only or b.get("sure_why") == "likely" else "read in the code only"


def faults(v) -> list:
    """The bugs a version has, in readers' words, largest first; those with none written yet are left out."""
    items = R.load_items()
    out = []
    for i in pick(items, v):
        b = items[i]
        if not b.get("reader_title") or b.get("sure") == "not a bug":
            continue
        fixed = sorted((f[0] for f in fixes(i, items) if f[0] and order(f[0]) > order(v)), key=order)
        out.append({"id": i, "title": b["reader_title"], "what": b.get("reader_what", ""), "affects": b.get("reader_care", ""), "seen": b.get("reader_seen", ""),
                    "status": read_as(b), "size": {"some": "medium"}.get(b.get("size"), b.get("size", "")), "standing": standing(i, v, items)[0],
                    "fixed": f"Fixed in {fixed[0]}" if fixed else ""})
    return out


# ---------------------------------------------------------------------- the command line
def add_parsers(sub):
    s = sub.add_parser("bug", help="a fault in the engine or what people are told: new, seen, check, confirm, shut").add_subparsers(dest="verb", required=True)
    for name in ("new", "seen"):
        p = s.add_parser(name)
        p.add_argument("title" if name == "new" else "id")
        for f in ("run", "day", "who", "version", "commit", "note"):
            p.add_argument("--" + f, default="", required=name == "seen" and f == "run")
        if name == "new":
            p.add_argument("--type", required=True, choices=TYPES["bug"])
            p.add_argument("--part", required=True, choices=PARTS)
            p.add_argument("--size", default="", choices=["", *SIZES["bug"]])
            p.add_argument("--where", default="", help="FILE:LINE, read in --version")
            p.add_argument("--text", default="")
            p.add_argument("--really-new", action="store_true")
    p = s.add_parser("check")
    p.add_argument("id")
    p.add_argument("--version", required=True)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--yes")
    g.add_argument("--no")
    p = s.add_parser("evidence")
    p.add_argument("id")
    p.add_argument("--says", required=True, choices=SAYS)
    p.add_argument("--strength", required=True, choices=STRENGTH)
    p.add_argument("--where", required=True)
    p.add_argument("--what", required=True)
    p = s.add_parser("next")
    p.add_argument("--most", type=int, default=3)
    for name in ("confirm", "shut"):
        p = s.add_parser(name)
        p.add_argument("id")
        p.add_argument("--why", required=True)
        p.add_argument("--same-as", default="")
    p = sub.add_parser("bugs", help="the bugs, and which versions have each")
    p.add_argument("--version", default="")
    p.add_argument("--part", default="", choices=["", *PARTS])
    p.add_argument("--open", action="store_true")
    p.add_argument("--json", action="store_true")
    s = sub.add_parser("change", help="something the engine now does or says differently: new, import, release").add_subparsers(dest="verb", required=True)
    p = s.add_parser("new")
    p.add_argument("what")
    p.add_argument("--line", required=True, choices=LINES)
    p.add_argument("--type", required=True, choices=TYPES["change"])
    p.add_argument("--part", required=True, choices=PARTS)
    p.add_argument("--size", default="detail", choices=SIZES["change"])
    for f in ("from", "to", "label", "fixes", "fulfils", "part-fixes", "guard", "touches", "commits", "parent", "text"):
        p.add_argument("--" + f, default="")
    p = s.add_parser("import")
    p.add_argument("file")
    p.add_argument("--version", required=True)
    p.add_argument("--line", default="frozen", choices=LINES)
    p = s.add_parser("release")
    p.add_argument("version")
    p.add_argument("--line", required=True, choices=LINES)
    p = sub.add_parser("changes", help="what each version changed")
    p.add_argument("--version", default="")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("change-check", help="does a change to the engine say what it changed")
    p.add_argument("--base", default="origin/main")
    p.add_argument("--body", default="")


def run(a) -> int:
    if a.cmd == "bugs":
        return cmd_bugs(a.version, a.part, a.open, a.json)
    if a.cmd == "changes":
        return cmd_changes(a.version, a.json)
    if a.cmd == "change-check":
        return change_check(a.base, a.body)
    if a.cmd == "change":
        return {"new": lambda: change_new(a), "import": lambda: change_import(a.file, a.version, a.line), "release": lambda: change_release(a.version, a.line)}[a.verb]()
    if a.verb == "next":
        items = R.load_items()
        for i in due_to_look(items)[:a.most]:
            print(f"{i} ({items[i].get('size') or 'no size'}, {items[i]['sure']}): {R.title_of(items[i])}")
        return 0
    return {"evidence": lambda: bug_evidence(a), "new": lambda: bug_new(a), "seen": lambda: bug_seen(a), "check": lambda: bug_check(a), "confirm": lambda: bug_end(a, "confirmed"),
            "shut": lambda: bug_end(a, "not a bug")}[a.verb]()
