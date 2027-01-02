"""What is true of a thread at this moment, and the plans it had before (WR-3, WR-5; Zach, 1 Jan: now is a view, and no agent keeps it up). All of it is worked out from
the records, the branches and GitHub each time it is looked at.

  open W-n now      in flight, waiting, what holds, what is left, and the next note with its date
  open W-n plans    what was thought to come next, newest first, and what became of it
  open offers       the open offers that are no thread's next step"""
from __future__ import annotations

import datetime as dt
import json
import re
import subprocess

import records as R
import records_threads as T

CODE = ("cybertron2/", "c2viz/", "tests/", "tools/", "checks/", "pyproject.toml", ".github/")
PR = re.compile(r"\b(?:[Pp]ull requests?|PRs?)[ #]*(\d+)(?:(?:, | and | or )(\d+)\b(?! [a-z]))?|(?<!\w)#(\d{2,4})\b")
WAITS = re.compile(r"\bZach(?:'s)?(?: \w+)? to (?:say|decide|judge|choose|confirm|answer|settle|look|read|approve)|\b(?:wait\w*|ask\w*) (?:for|on|to)?:? ?Zach|\bZach (?:judges|decides|on|chooses|confirms|says|settles|answers|reads|looks)\b"
                   r"|(?<!\bat )\bZach's (?:word|look|answers?|yes|go|to|call)\b|(?:^|[.;] )Zach: ", re.I)
ALIKE, NAMED = .5, .6             # two wordings are one plan if the shorter's words, or what they name, are this much the same


def day(at) -> str:
    try:
        d = dt.date.fromisoformat(at[:10])
        return f"{d.day} {d:%b}"
    except ValueError:
        return "no date"


def _short(s, n) -> str:
    """The first sentence, or as much of it as fits."""
    s = re.sub(r"\s+", " ", s).strip()
    for m in re.finditer(r"(?<=[a-z0-9)])[.;:] ", s):
        head = s[:m.start()]
        if head.count("(") == head.count(")") and (len(head) >= 40 or m[0] != ": "):       # a few words before a colon say too little alone
            s = head
            break
    return T.cut(s.strip(" .*"), n)


def pulls_in(text) -> list:
    return list(dict.fromkeys(x for m in PR.findall(text or "") for x in m if x))


def named(text) -> set:
    return set(T.ID.findall(text or "")) | {f"#{n}" for n in pulls_in(text)}


# ---------------------------------------------------------------------- in flight
def _api(path):
    """What GitHub answers, or None if it cannot be asked."""
    try:
        r = subprocess.run(["gh", "api", f"repos/{R._repo_slug()}/{path}"], cwd=R.ROOT, capture_output=True, text=True, timeout=15, check=False)
        return json.loads(r.stdout) if r.returncode == 0 else None
    except (OSError, ValueError, subprocess.TimeoutExpired, SystemExit):
        return None


def branches(c, t) -> list:
    """[(branch, this thread's commits of code on it that main lacks, newest first)], a branch that only repeats another's left out and counted on it."""
    mine = {}
    for i, at, line, agent, commits in c.execute("select e.id, e.at, e.line, e.agent, e.commits from entries e join entry_threads t on t.entry=e.id where t.thread=? and e.on_main=0 "
                                                 "and e.placed in ('trailer','subject') and exists (select 1 from files f where f.entry=e.id and (" + " or ".join(f"f.path like '{p}%'" for p in CODE) + "))", (t,)):
        mine.update({h: (at, i, line, agent) for h in json.loads(commits)})
    if not mine:
        return []
    found = {}
    for ref in R.git("for-each-ref", "--no-merged", "origin/main", "--format=%(refname)", "refs/remotes/origin").split():
        name = ref.replace("refs/remotes/origin/", "")
        if name in ("HEAD", "main", "vault"):
            continue
        es = {mine[h[:8]] for h in R.git("rev-list", "--no-merges", f"origin/main..{ref}").split() if h[:8] in mine}
        if es:
            found[name] = es
    out = []
    for name, es in sorted(found.items(), key=lambda x: (-len(x[1]), x[0])):
        over = next((o for o in out if es <= o[1]), None)
        if over:
            over[2].append(name)
        else:
            out.append((name, es, []))
    return [(n, sorted(es, reverse=True), more) for n, es, more in out]


def checks_of(sha) -> str:
    got = _api(f"commits/{sha}/check-runs?per_page=100")
    if got is None:
        return "its checks could not be read"
    runs = got["check_runs"]
    bad = sorted({r["name"] for r in runs if r["status"] == "completed" and r["conclusion"] not in ("success", "skipped", "neutral")})
    busy = sum(r["status"] != "completed" for r in runs)
    return f"checks failed: {', '.join(bad[:4])}" if bad else f"{busy} checks still running" if busy else "its checks passed" if runs else "no checks have run"


def in_flight(c, t) -> tuple:
    """(lines, the files of code under way)."""
    brs, pulls = branches(c, t), _api("pulls?state=open&per_page=100")
    out, told = [], set()

    def one(p):
        told.add(p["number"])
        return f"pull request {p['number']}{' (a draft)' if p.get('draft') else ''}, open since {day(p['created_at'])}, {checks_of(p['head']['sha'])}"
    for name, es, more in brs:
        at, _, line, agent = es[0]
        ps = [p for p in pulls or [] if p["head"]["ref"] in (name, *more)]
        out.append(f"- {name}: {len(es)} commit{'s' * (len(es) > 1)} of code not on main; the last {day(at)}{f' by {agent}' if agent else ''}, \"{T.cut(line, 100)}\""
                   + (f"; the same work is on {len(more)} more branch{'es' * (len(more) > 1)}" if more else "")
                   + ("; " + "; ".join(map(one, ps)) if ps else "; no pull request open" if pulls is not None else ""))
    for p in pulls or []:
        if p["number"] not in told and t in T.ID.findall(f"{p['title']} {p['head']['ref']}"):
            out.append(f"- {T.cut(p['title'], 120)}: {one(p)}")
    if pulls is None:
        out.append("- GitHub could not be asked: whether a pull request is open is not known here")
    files = {f for _, es, _ in brs for e in es for f, in c.execute("select path from files where entry=?", (e[1],)) if f.startswith(CODE)}
    return out, files


def built_by(ids, files) -> dict:
    """{decision: how many of these files the commits that built it touched}."""
    n = {}
    if not files or not ids:
        return n
    for rec in R.git("log", "--all", "--no-merges", "--format=%x1e%(trailers:key=Builds,valueonly,separator=%x2c)%x1f", "--name-only", "--grep=^Builds:").split("\x1e")[1:]:
        head, body = rec.split("\x1f", 1)
        hit = len(files & set(body.split("\n")))
        for d in set(T.ID.findall(head)) & set(ids) if hit else ():
            n[d] = n.get(d, 0) + hit
    return n


# ---------------------------------------------------------------------- plans
def versions(c, t) -> list:
    """[(when, the next note)], oldest first, each change of it once."""
    out = []
    for at, v in c.execute("select at, value from changes where item=? and field='next' order by at", (t,)):
        if v.strip() and (not out or out[-1][1] != v):
            out.append((at, v))
    return out


def _words(s) -> set:
    return {w for w in re.findall(r"[a-z]{4,}", s.lower())}


def same_plan(a, b) -> bool:
    x, y = _words(a), _words(b)
    p, q = named(a), named(b)
    return bool(x and y and len(x & y) / min(len(x), len(y)) >= ALIKE) or len(p & q) >= 2 and len(p & q) / min(len(p), len(q)) >= NAMED


def plans(c, t) -> list:
    """[{first, last, text, wordings}], oldest first: wordings of one plan joined, its last one shown."""
    out = []
    for at, v in versions(c, t):
        if out and same_plan(out[-1]["text"], v):
            out[-1].update(last=at, text=v, wordings=out[-1]["wordings"] + 1)
        else:
            out.append({"first": at, "last": at, "text": v, "wordings": 1})
    return out


def merged() -> dict:
    """{pull request: the day it was merged to main}."""
    out = {}
    for l in R.git("log", "--format=%cI %s", "origin/main", "-E", "--grep=pull request #?[0-9]+|\\(#[0-9]+\\)$").split("\n"):
        m = re.match(r"(\S+) .*(?:pull request #?|\(#)(\d+)\)?", l)
        if m:
            out.setdefault(m[2], m[1])
    return out


def became(c, p, items, pulls, since="") -> str:
    """What is known to have become of a plan: only what it names and closed after it was first written. Never guessed."""
    out, since = [], since or p["first"]
    for i in sorted(x for x in named(p["text"]) if x[0] != "#"):
        it = items.get(i)
        if not it or it["kind"] == "decision" or not R.is_closed(it):
            continue
        at, = c.execute("select max(at) from changes where item=? and field='state' and value=?", (i, str(it.get("state", "")))).fetchone()
        if at and at >= since:
            how = "done" if it["kind"] == "thread" and it["state"] == "done" else "dropped" if it["state"] in ("dropped", "rejected") else "answered" if it["kind"] == "ask" else "closed"
            out.append(f"{i} {how} {day(at)}")
    out += [f"pull request {n} merged {day(pulls[n])}" for n in pulls_in(p["text"]) if n in pulls and pulls[n][:10] >= since[:10]]
    return ", ".join(out) or "unknown"


def cmd_plans(c, t) -> int:
    ps = plans(c, t)
    if not ps:
        print(f"{t} has had no next note")
        return 0
    items, pulls = R.load_items(), merged()
    n = sum(p["wordings"] for p in ps)
    out = [f"{t}: {len(ps)} plans in {n} wordings, newest first. Code joined them, and says what became of one only where a record it names has closed."]
    for k, p in enumerate(reversed(ps)):
        out += ["", f"{day(p['first'])}" + (f" to {day(p['last'])}" if day(p["last"]) != day(p["first"]) else "") + (", now" if not k else f". What became of it: {became(c, p, items, pulls)}"), f"  {T.cut(p['text'], 420)}"]
    return T.cap(out, "An id opens its record: open ID", 1500)


# ---------------------------------------------------------------------- the page
def lines(c, t) -> list:
    import records_history as Y
    import records_overruled
    import records_sort
    items, h = R.load_items(), Y.load(t)
    gone = records_overruled.overruled_by(items)
    title, state, why, nxt = c.execute("select title, state, why, next from threads where id=?", (t,)).fetchone()
    flying, files = in_flight(c, t)
    out = [f"{_short(title, 120)} ({t}): {state}, {why}", "", *(["In flight:", *flying] if flying else ["In flight: nothing, no code of this thread is off main and no open pull request names it"])]

    def mine(kind):
        return [i for i, in c.execute("select id from entries where type=? and id in (select entry from entry_threads where thread=? union select entry from sorted where thread=?) order by at desc", (kind, t, t)) if i in items]

    def line(i, more=""):
        return f"- {_short(R.title_of(items[i]), 100)} ({i}){records_sort.mark(i)}{more}"

    def still(kind):
        return [i for i in mine(kind) if not R.is_closed(items[i])]

    def since(i):
        d = str(items[i].get("created") or "")
        return f": {whose(i)}, since {day(d)}" + (f" ({T.days(d)} days)" if T.days(d) not in (0, 9999) else "")

    def whose(i):
        who = str(items[i].get("owner") or "")
        return "for Zach" if "zach" in who.lower() else f"asked by {who}" if who else "nobody named"
    waits = [line(i, since(i)) for i in reversed(still("ask"))] + [line(i, since(i)) for i in still("conflict")]
    it = items.get(t, {})
    for o in R.as_list(it.get("waits_on")):
        if o in items and o not in still("ask"):
            waits.append(line(o, ": closed, so free to go on" if R.is_closed(items[o]) else ": linked as waited on"))
    if it.get("waits_on_text"):
        waits.append(f"- {T.cut(str(it['waits_on_text']), 200)} (as typed)")
    out += ["", f"Waiting ({len(waits)}):" if waits else "Waiting: on no open question, and nothing is linked as waited on", *waits[:5], *([f"- {len(waits) - 5} more, all later: open {t} links"] if len(waits) > 5 else [])]
    if nxt and no_question(t, nxt, items):
        out.append("- its next note waits on Zach, and names no open question")
    kids = c.execute("select id from threads where id in (select src from links where edge='parent' and dst=?) and state!='done' order by state!='active', last desc", (t,)).fetchall()

    def few(head, ids, more):
        if ids:
            out.extend(["", f"{head} ({len(ids)}): " + "; ".join(f"{_short(R.title_of(items[i]), 60)} ({i}){records_sort.mark(i)}" for i in ids[:3]) + (f"; the rest: open {t} {more}" if len(ids) > 3 else "")])
    if h:
        s = h["chapters"][-1]
        out += ["", f"Under way, chapter {len(h['chapters'])}, {s['title']}: " + " ".join(re.split(r"(?<=[.!?])\s+", Y.para(s))[:2])]
    live = [i for i in mine("decision") if items[i].get("state") != "replaced"]
    near = built_by(live, files)
    live.sort(key=lambda i: -near.get(i, 0))                  # the rest stay newest first
    if live:
        out += ["", f"Zach decided, and it holds ({len(live)}):"]
        out += [f"- {_short(R._body_md(items[i]) or R.title_of(items[i]), 110)} ({i})" + records_sort.mark(i) + (" [holds in part: open it]" if i in gone else "") + (" [built in the files in flight]" if i in near else "") for i in live[:3]]
        if len(live) > 3:
            out.append(f"- {len(live) - 3} more: open {t} links")
    few("Threads under it", [k for k, in kids if k in items], "links")
    few("Offers open", still("offer"), "links")
    few("Put off", still("deferred"), "links")
    import records_pins
    want = records_pins.wanted(t, items)
    if want:
        out += ["", want[0].upper() + want[1:]]
    late = c.execute("select count(*) from sorted where thread=?", (t,)).fetchone()[0]
    if late:
        out += ["", f"Sorted here afterwards by a model: {late}. Marked where shown, and nothing is worked out from them: open {t} entries"]
    if nxt:
        vs, ps = versions(c, t), plans(c, t)
        at = vs[-1][0] if vs and vs[-1][1] == nxt else ""
        n = c.execute("select count(*) from entries e join entry_threads t on t.entry=e.id where t.thread=? and e.at>? and e.placed!='item' and e.type!='published run'", (t, at)).fetchone()[0] if at else 0
        out += ["", (f"The next note, written {day(at)}" + (f", {n} entries ago" if n > 1 else ", 1 entry ago" if n else "") if at else "The next note, with no date") + f" (what was thought then, not a state): {T.cut(nxt, 500)}"]
        closed = became(c, {"text": nxt, "first": at}, items, merged()) if at else "unknown"
        if closed != "unknown":
            out.append(f"Of what it names, over since it was written: {closed}")
        if len(ps) > 1:
            out.append(f"The plan before ({day(ps[-2]['last'])}): \"{T.cut(ps[-2]['text'], 110)}\". What became of it: {became(c, ps[-2], items, merged())}. All {len(ps)}: open {t} plans")
    else:
        out += ["", "No next note"]
    return out


# ---------------------------------------------------------------------- what a next note names
def no_question(t, nxt, items) -> bool:
    """A next note that waits on Zach and names nothing that can be answered: an open question, an offer, a conflict, or a pull request."""
    return bool(WAITS.search(nxt)) and not pulls_in(nxt) and not any(items.get(i, {}).get("kind") in ("ask", "offer", "conflict") and not R.is_closed(items[i]) for i in T.ID.findall(nxt))


def say(before, items) -> None:
    """At a commit: each thread whose next note was changed to wait on Zach with no question named."""
    for t, old in before.items():
        it = items.get(t, {})
        nxt = str(it.get("next") or "")
        if nxt and nxt != old and no_question(t, nxt, items):
            own = [i for i, x in items.items() if x["kind"] == "ask" and t in R.as_list(x.get("parent")) and not R.is_closed(x)]
            print(f"{t}'s next note waits on Zach and names no open question, so nobody can see it is answered. Name it in the note"
                  + (": " + "; ".join(f"{T.cut(R.title_of(items[i]), 80)} ({i})" for i in own[:6]) if own else "; none is open under it")
                  + f". Not there? Open it: python3 tools/records.py new Q --title \"...\" --parent {t}")


def next_of(i, items=None) -> list:
    """The live threads whose next note names this."""
    return [t for t, it in (items or R.load_items()).items() if it["kind"] == "thread" and not R.is_closed(it) and i in T.ID.findall(str(it.get("next") or ""))]


def cmd_offers() -> int:
    items = R.load_items()
    open_ = [i for i, it in items.items() if it["kind"] == "offer" and not R.is_closed(it)]
    step = {x for it in items.values() if it["kind"] == "thread" and not R.is_closed(it) for x in T.ID.findall(str(it.get("next") or ""))}
    left = sorted((i for i in open_ if i not in step), key=lambda i: str(items[i].get("created") or ""))
    return T.cap([f"{len(open_)} offers are open; {len(left)} are the next step of no thread, oldest first:"]
                 + [f"- {T.cut(R.title_of(items[i]), 130)} ({i}): {items[i].get('owner') or 'nobody'}, {day(str(items[i].get('created') or ''))}" for i in left], "One: open <offer>", 2500)
