"""The registry of agents (WR-5; docs/cybertron2/proposals/agents_registry.md): a session is given a code by its first record.

One file per agent, docs/cybertron2/agents/<CODE>.md: its code, name, role, start date and the fingerprint of its session. A code is
taken only when its file lands on main, in a commit of its own made without touching the checkout. Git takes one of two pushes
that race, so the loser reads main again and takes the next code. The number series belongs to the agent and not to its name: a
second `critic` gets a code of its own.

What an agent did last, and on which thread, is read from its commits (`Agent-Code:`, else `Agent:`), never typed.
Its subagents are read from the small files Claude Code keeps for each, and logged in agents/<CODE>.subagents.jsonl by
`records commit`. The repository is public: no session id is written, only a fingerprint; a subagent's task line is scanned by the
privacy gate first and withheld if it does not pass; its model is given by size, not by name.
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import uuid

import records as R

AGENTS = "docs/cybertron2/agents"
SINGLE = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"                   # no I or O, no 0 or 1: they are misread
CODES = list(SINGLE) + [a + d for a in "ABCDEFGHJKLMNPQRSTUVWXYZ" for d in "23456789"]
TOKEN = os.path.join(R.GITDIR, "records-token")
CARD = os.path.join(R.GITDIR, "records-card.json")            # this session's own card, kept so that a commit needs no network
TRAILER = os.path.join(R.GITDIR, "records-trailers")          # what the git hook adds
SIZES = {"haiku": "small", "sonnet": "middle", "opus": "large", "fable": "large"}


def fingerprint(create=True) -> str:
    """This session, unreadably: a hash of the cloud session's id, or of a random token kept in the checkout."""
    s = os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID", "")
    if not s:
        try:
            s = open(TOKEN).read().strip()
        except OSError:
            if not create:
                return ""
            s = uuid.uuid4().hex
            open(TOKEN, "w").write(s)
    return hashlib.sha256(("cybertron2 agent " + s).encode()).hexdigest()[:16]


def has_origin() -> bool:
    return bool(R.git("rev-parse", "--verify", "-q", "origin/main").strip())


def all_agents() -> dict:
    """Every agent, by code: the files on main as last fetched, and any in this checkout that main lacks."""
    texts = {}
    d = os.path.join(R.ROOT, AGENTS)
    if os.path.isdir(d):
        for n in os.listdir(d):
            if n.endswith(".md"):
                texts[n] = open(os.path.join(d, n), encoding="utf-8").read()
    texts.update({os.path.basename(p): t for p, t in R.read_tree("origin/main", AGENTS, ".md").items()})
    out = {}
    for t in texts.values():
        a = R.parse_item(t)
        if a.get("code"):
            a["code"] = str(a["code"])
            out[a["code"]] = a
    return out


def _find(agents, fp):
    return next((a for a in agents.values() if fp and fp in R.as_list(a.get("sessions"))), None)


def mine() -> dict:
    """This session's card, or {} if it has none yet. Never registers."""
    fp = fingerprint(create=False)
    try:
        c = json.load(open(CARD))
        if fp and fp in R.as_list(c.get("sessions")):
            return c
    except (OSError, ValueError):
        pass
    a = _find(all_agents(), fp)
    if a:
        _keep(a)
    return a or {}


def _keep(a):
    json.dump(a, open(CARD, "w"), ensure_ascii=False)
    open(R.WHOAMI, "w").write(a["name"])
    open(TRAILER, "w").write(f"Agent: {a['name']}\nAgent-Code: {a['code']}\n")
    install_hook()


HOOK = """#!/bin/sh
# records: names the agent on a commit an agent types by hand (WR-5). Not on a person's own commits, nor on a commit replayed.
[ -n "$CLAUDECODE" ] || exit 0
case "$2" in ""|message|template) ;; *) exit 0 ;; esac
g=$(git rev-parse --git-dir) && c=$(git rev-parse --git-common-dir) || exit 0
for f in CHERRY_PICK_HEAD REVERT_HEAD rebase-merge rebase-apply; do [ -e "$g/$f" ] && exit 0; done
[ -f "$c/records-trailers" ] || exit 0
grep -q '^Agent:' "$1" && exit 0
git interpret-trailers --in-place --if-exists addIfDifferent --trailer "$(sed -n 1p "$c/records-trailers")" --trailer "$(sed -n 2p "$c/records-trailers")" "$1"
exit 0
"""


GUARD = """#!/bin/sh
# records: no record file is committed or pushed anywhere but to main (WR-8; tools/records_guard.py)
c=$(git rev-parse --git-common-dir) && [ -f "$c/records-guard.py" ] || exit 0
exec python3 "$c/records-guard.py" {hook} '{pattern}'
"""


def install_hook():
    """This clone's hooks, and the guard they call, as this copy of the tool has them. A hook that is someone else's is left alone."""
    d = os.path.join(R.ROOT, R.git("rev-parse", "--git-path", "hooks").strip())
    common = os.path.join(R.ROOT, R.git("rev-parse", "--git-common-dir").strip())
    guard = open(os.path.join(R.ROOT, "tools", "records_guard.py"), encoding="utf-8").read()
    want = {os.path.join(common, "records-guard.py"): guard, os.path.join(d, "prepare-commit-msg"): HOOK,
            **{os.path.join(d, h): GUARD.format(hook=h, pattern=R.MAIN_ONLY.pattern) for h in ("pre-commit", "pre-push")}}
    os.makedirs(d, exist_ok=True)
    for p, text in want.items():
        was = open(p, encoding="utf-8").read() if os.path.exists(p) else ""
        if was == text or was and p.startswith(d) and "# records:" not in was:
            continue
        open(p, "w", encoding="utf-8").write(text)
        os.chmod(p, 0o755)


def used_codes(agents) -> set:
    """The codes of the registry, and those of every id on any branch: a code typed by hand before the registry counts."""
    used = set(agents)
    refs = [r for r in R.git("for-each-ref", "--format=%(refname)", "refs/remotes/origin").split() if not r.endswith("/HEAD")]
    names = set(os.listdir(R.ITEMS)) if os.path.isdir(R.ITEMS) else set()
    for ref in refs:
        names |= {os.path.basename(x) for x in R.git("ls-tree", "--name-only", ref, "docs/cybertron2/items/").split()}
    return used | {R.num(n[:-3])[0][1:] for n in names if re.fullmatch(R.ID_RE + r"\.md", n)}


def card(code, name, role, sessions) -> dict:
    return {"code": code, "name": name, "role": role or "", "started": str(R.TODAY), "sessions": sessions}


def dump(a) -> str:
    keys = ["code", "name", "role", "started", "sessions"]
    return "---\n" + "\n".join(f"{k}: {R.dump_value(a[k])}" for k in keys if a.get(k)) + "\n---\n" + (a.get("body") or "")


def register(name="", role="") -> dict:
    """This session's card, made and landed on main if it has none. A name whose card names no session yet (those from before the
    registry) is taken over by the first session that gives it; any other name already held means a new agent and a new code."""
    fp = fingerprint()
    asked = name
    name = name or R.agent_name()
    for _ in range(12):
        R.git("fetch", "-q", "origin")
        agents = all_agents()
        a = _find(agents, fp)
        if a:
            if asked and asked != a["name"]:
                raise SystemExit(f"records: this session is {a['name']} ({a['code']}); a session has one name")
            _keep(a)
            return a
        a = next((x for x in agents.values() if name and x["name"] == name and not x.get("sessions")), None)
        if a:
            a = {**a, "sessions": [fp], "role": role or a.get("role", "")}
            what = f"{name} is {a['code']}"
        else:
            used = used_codes(agents)
            code = next((c for c in CODES if c not in used), None)
            if not code:
                raise SystemExit("records: every code is taken; add longer ones to CODES in tools/records_agents.py")
            a = card(code, name or f"agent-{code}", role, [fp])
            what = f"{a['name']} registers as {code}"
        path = f"{AGENTS}/{a['code']}.md"
        if not has_origin():                                  # a repository of its own: nothing to race with
            os.makedirs(os.path.join(R.ROOT, AGENTS), exist_ok=True)
            open(os.path.join(R.ROOT, path), "w", encoding="utf-8").write(dump(a))
            _keep(a)
            return a
        was = R.git("rev-parse", "origin/main").strip()
        err = _push_one(path, dump(a), f"upkeep agents: {what}\n\nAgent: {a['name']}\nAgent-Code: {a['code']}\n"
                        + (R.ATTRIBUTION + "\n" if R.ATTRIBUTION else ""))
        if not err:
            R.git("fetch", "-q", "origin", "main")
            _keep(a)
            print(f"registered: {what} (ids W{a['code']}-1, Q{a['code']}-1, ...)", file=sys.stderr)
            return a
        R.git("fetch", "-q", "origin", "main")
        if R.git("rev-parse", "origin/main").strip() == was:  # refused, not overtaken
            raise SystemExit(f"records: this session has no code, and main refused the registration: {err[-300:]}")
    raise SystemExit("records: main kept moving; run it again")


def _push_one(path, text, msg) -> str:
    """One file onto origin/main as a commit of its own, the checkout untouched: "" if main took it, else git's words."""
    base = R.git("rev-parse", "origin/main").strip()
    with tempfile.TemporaryDirectory() as tmp:
        env = {**os.environ, "GIT_INDEX_FILE": os.path.join(tmp, "index")}

        def g(*a, stdin=None):
            r = subprocess.run(["git", *a], cwd=R.ROOT, env=env, input=stdin, capture_output=True, text=True)
            if r.returncode:
                raise SystemExit(f"records: git {a[0]}: {r.stderr.strip()}")
            return r.stdout.strip()

        g("read-tree", base)
        blob = g("hash-object", "-w", "--stdin", stdin=text)
        g("update-index", "--add", "--cacheinfo", f"100644,{blob},{path}")
        sha = g("commit-tree", g("write-tree"), "-p", base, "-F", "-", stdin=msg)
    r = subprocess.run(["git", "push", "-q", "origin", f"{sha}:refs/heads/main"], cwd=R.ROOT, capture_output=True, text=True)
    return (r.stderr or r.stdout or "refused").strip() if r.returncode else ""


# ---------------------------------------------------------------------- subagents
def _safe(line) -> str:
    """A subagent's task line as it may be published, or why it may not."""
    try:
        sys.path.insert(0, R.ROOT)
        from cybertron2.infra import privacy as P
        hits = P.scan_text(line, P.collect_private(), "subagent")
    except Exception:                                         # noqa: BLE001  what cannot be checked is not published
        return "(withheld: the privacy scan could not run)"
    return "(withheld by the privacy scan)" if hits else line


def subagent_log(code) -> str:
    return os.path.join(R.ROOT, AGENTS, f"{code}.subagents.jsonl")


def read_subagents(code) -> list:
    try:
        return [json.loads(x) for x in dict.fromkeys(open(subagent_log(code), encoding="utf-8")) if x.strip()]
    except OSError:
        return []


def log_subagents(a, threads) -> str:
    """The subagents this session has started and not yet logged, under it as CODE.1, CODE.2, with the thread; the log's path, or ""."""
    sid = os.environ.get("CLAUDE_CODE_SESSION_ID", "")
    home = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
    files = glob.glob(os.path.join(home, "projects", "*", sid, "subagents", "**", "*.meta.json"), recursive=True) if sid else []
    have = read_subagents(a["code"])
    seen = {x["key"] for x in have}
    new = []
    for f in sorted(files, key=os.path.getmtime):
        key = hashlib.sha256(os.path.basename(f).encode()).hexdigest()[:10]
        if key in seen:
            continue
        try:
            m = json.load(open(f))
        except (OSError, ValueError):
            continue
        model = str(m.get("model", ""))
        new.append({"id": f"{a['code']}.{len(have) + len(new) + 1}", "date": str(R.dt.date.fromtimestamp(os.path.getmtime(f))),
                    "task": _safe(str(m.get("description", ""))[:200]), "type": _safe(str(m.get("agentType", ""))[:60]),
                    "model": next((s for n, s in SIZES.items() if n in model), "as its parent"), "threads": threads, "key": key})
    if not new:
        return ""
    os.makedirs(os.path.dirname(subagent_log(a["code"])), exist_ok=True)
    with open(subagent_log(a["code"]), "a", encoding="utf-8") as f:
        f.writelines(json.dumps(x, ensure_ascii=False) + "\n" for x in new)
    return os.path.relpath(subagent_log(a["code"]), R.ROOT)


# ---------------------------------------------------------------------- reading
def last_commits() -> dict:
    """code or name -> (date, thread) of its newest commit on any branch."""
    out = {}
    log = R.git("log", "--all", "--no-merges", "--since=2026-11-01", "--date=short",
                "--format=%ad%x1f%(trailers:key=Agent,valueonly,separator=%x2c)%x1f%(trailers:key=Agent-Code,valueonly,separator=%x2c)"
                "%x1f%(trailers:key=Thread,valueonly,separator=%x2c)")
    for line in log.split("\n"):
        p = line.split("\x1f")
        if len(p) == 4:
            for k in ([("code", p[2])] if p[2] else [("name", p[1])] if p[1] else []):
                out.setdefault(k, (p[0], p[3].split(",")[0]))
    return out


def cmd_agents(code="") -> int:
    agents, last, me = all_agents(), last_commits(), mine().get("code")
    if code:
        a = agents.get(code) or next((x for x in agents.values() if x["name"] == code), None)
        if not a:
            print(f"{code}: no such agent")
            return 1
        print(f"{a['name']} ({a['code']}), started {a.get('started', '')}" + (f": {a['role']}" if a.get("role") else ""))
        for s in read_subagents(a["code"])[-20:]:
            print(f"  {s['id']}  {s['date']}  {s['task']}  ({s['type']}, {s['model']} model; {', '.join(s['threads'])})")
        return 0
    held = {}
    for a in agents.values():
        held[a["name"]] = held.get(a["name"], 0) + 1
    for c in sorted(agents, key=lambda c: (len(c), c)):
        a = agents[c]
        d, t = max(last.get(("code", c), ("", "")), last.get(("name", a["name"]), ("", "")) if held[a["name"]] == 1 else ("", ""))
        n = len(read_subagents(c))
        print(f"{c:<3}{a['name']:<16}" + (f"last commit {d}" + (f" on {t}" if t else "") if d else "no commit yet")
              + (f"; {n} subagent{'s' if n > 1 else ''}" if n else "") + ("  <- this session" if c == me else "")
              + (f"  | {a['role']}" if a.get("role") else ""))
    print("One of them: records agents CODE. A new session registers itself with its first record.")
    return 0
