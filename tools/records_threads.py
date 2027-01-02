"""Threads as histories (WR-5; docs/cybertron2/proposals/threads_as_history.md): one database file rebuilt from git and the items when
either has moved, never committed, and the questions agents ask of it. Nothing here is typed by hand, so nothing can fall out of step.

  open X [page|entries|links|full]   a thread, item, document or entry (a commit's hash): one page first, more on demand
  why X                              X is FILE:LINE, a file, an id, or words in the code: back to the commit, the thread, the decision, Zach's words
  since [DATE] [--thread W-n | --all]  what changed in this agent's threads since it last asked
  sql ["select ..."]                 anything else, read only; with no query, the tables

An entry is one thing that happened: a commit (its rebased and landed copies are one entry), or an ask, offer, deferral, decision or
thread made. A commit is placed on a thread by its `Thread:` trailer, else by an id in its subject, else by the files it touched
(marked ~, a guess). A thread's state is worked out from its entries (`work_out`) and shown beside the typed one where they differ.
"""
from __future__ import annotations

import collections
import datetime as dt
import json
import os
import re
import sqlite3
import subprocess

import records as R

DB = os.path.join(R.GITDIR, "records.db")
LOOKED = os.path.join(R.GITDIR, "records-looked.json")
WORDS = 380                                                   # a page; every answer ends by saying how to see more
LATELY = 7                                                    # days: a thread with an entry this recent is active
GUESS = 0.5                                                   # the share of a commit's files one thread must hold for it to be placed there
BULK = 60                                                     # a commit changing more items than this moved them all; it says nothing of each
ID = re.compile(r"\b(" + R.ID_RE + r")\b")
SKIP = re.compile(r"docs/cybertron2/(OPEN|WORK|DECISIONS)\.md$|docs/coord/BOARD\.md$|docs/cybertron2/items/")
DONE = re.compile(r"(?i)^\W*(?:all )?(?:done|finished|complete[d]?|nothing left)\b(?!\s*(?:when|if|once|:?\s*nothing))")


SCHEMA = """
create table entries(id text primary key, at text, thread text, type text, line text, text text, placed text, agent text,
                     on_main int, commits text);
create table entry_threads(entry text, thread text);
create table sorted(entry text, thread text, was text, at text, sure text, rests text, why text, batch text);
create table files(entry text, how text, path text);
create table changes(entry text, at text, item text, field text, value text);
create table items(id text primary key, kind text, title text, state text, owner text, by text, created text, body text,
                   fields text, branch text);
create table links(src text, edge text, dst text);
create table threads(id text primary key, title text, owner text, typed text, state text, why text, first text, last text,
                     entries int, next text);
create table flags(id text primary key, on_id text, about text, kind text, line text, evidence text, source text, by text, recipient text,
                   state text, why text, owes text, grp text, at text, tier text);
create virtual table search using fts5(id, kind, title, text);
"""
FIELDS = """entries: one row per thing that happened. id is a commit's first 8 characters or an item's id; type is build, fix, check, design,
  decision, run, record, upkeep, for items thread, ask, offer, deferred, conflict,
  and for a run on the Hub published run (its id is its name); placed is trailer, subject, files (a guess), model, item, run, run guessed or none
sorted: what a model put on a thread afterwards, commits and items, and was: the thread it was on before. In no other table of placings, so nothing is worked out from it
entry_threads: every thread an entry is on.   files: how is A, M or D.   changes: what a commit set in an item (state, next, by)
items: every item on any branch; branch is empty for those here; fields is the whole head as JSON (json_extract(fields,'$.source'))
links: src, edge, dst (parent, waits_on, relates, decides, replaces, ...)
threads: typed is the state written, state the one worked out, why its reason
flags: on_id is the thread, owes who has the next word, source the check that raised it, grp the group it is pooled in
search: full text over entries and items: select id, title from search where search match 'tallow'"""


# ---------------------------------------------------------------------- building
def _stamp() -> str:
    d = os.path.join(R.ROOT, "docs", "cybertron2", "flags")
    st = [os.stat(os.path.join(f, n)) for f in (R.ITEMS, d) if os.path.isdir(f) for n in os.listdir(f)]
    import hashlib
    import records_runs
    import records_sort
    st += [os.stat(p) for p in (records_sort.PLACED,) if os.path.exists(p)]
    st += [os.stat(f) for f in records_runs.FILES if os.path.exists(f)]
    raw = R.git("for-each-ref") + R.git("rev-parse", "HEAD") + str(R.TODAY) + str((len(st), sum(s.st_size for s in st), max(s.st_mtime_ns for s in st))) \
        + str(os.path.getmtime(os.path.abspath(__file__)))
    return hashlib.sha1(raw.encode()).hexdigest()


def db():
    """The database, rebuilt first if git or an item has moved since it was made."""
    c = _db()
    c.create_function("names", 2, lambda text, i: int(i in ID.findall(text or "")), deterministic=True)     # DV-1 is not in DV-13
    return c


def _db():
    stamp = _stamp()
    try:
        c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
        if c.execute("pragma user_version").fetchone()[0] == int(stamp[:7], 16):
            return c
        c.close()
    except sqlite3.Error:
        pass
    tmp = f"{DB}.{os.getpid()}"
    c = sqlite3.connect(tmp)
    try:
        c.executescript(SCHEMA)
        build(c)
        c.execute(f"pragma user_version={int(stamp[:7], 16)}")
        c.commit()
        c.close()
        os.replace(tmp, DB)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return sqlite3.connect(f"file:{DB}?mode=ro", uri=True)


def every_item() -> dict:
    """The items here, and those on another branch alone, each from the branch last committed to: a thread lives where its work is."""
    items = R.load_items()
    for it in items.values():
        it["_branch"] = ""
    refs = R.git("for-each-ref", "--sort=-committerdate", "--format=%(refname:short)", "refs/remotes/origin").split()
    want = {}
    for ref in refs:
        if ref in ("origin", "origin/HEAD", "origin/vault"):
            continue
        for l in R.git("ls-tree", ref, "docs/cybertron2/items/").split("\n"):
            if l.endswith(".md"):
                meta, p = l.split("\t", 1)
                i = os.path.basename(p)[:-3]
                if i not in items and i not in want:
                    want[i] = (meta.split()[2], ref.replace("origin/", ""))
    for i, text in zip(want, R.blobs([b for b, _ in want.values()])):
        it = R.parse_item(text)
        if it.get("id") == i:
            it["_branch"] = want[i][1]
            items[i] = it
    return items


def commits() -> list:
    """Every commit on every branch, copies joined: a rebase keeps the subject and the author's time; a landing names its source."""
    out = subprocess.run(["git", "log", "--exclude=refs/remotes/origin/vault", "--all", "--no-merges", "--no-renames", "--name-status",
                          "--format=%x1e%H%x1f%at%x1f%s%x1f%(trailers:key=Thread,valueonly,separator=%x2c)%x1f"
                          "%(trailers:key=Agent,valueonly,separator=%x2c)%x1f%(trailers:key=Landed-From,valueonly,separator=%x2c)%x1f%b%x1f"],
                         cwd=R.ROOT, capture_output=True, text=True, errors="replace").stdout
    main = set(R.git("rev-list", "origin/main").split())
    rows, by, key = [], {}, {}
    for rec in reversed(out.split("\x1e")[1:]):               # oldest first, so that a copy finds its original
        h, at, subj, thr, agent, landed, body, files = rec.split("\x1f")
        if subj.startswith("vault:"):
            continue
        src = next((by[x] for x in landed.split(",") if x in by), None) or key.get((subj, at))
        fs = [l.split("\t") for l in files.strip().split("\n") if "\t" in l]
        if src is None:
            src = dict(h=h, at=int(at), subj=subj, threads=[t for t in re.split(r"[,\s]+", thr) if ID.fullmatch(t)], agent=agent,
                       body=body, files=fs, commits=[], main=False)
            rows.append(src)
        by[h] = src
        key[(subj, at)] = src
        src["commits"].append(h)
        src["main"] |= h in main
    return rows


def begun(it) -> str:
    return min((d for d in (str(it.get("created", "")), R.iso(str(it.get("started", "")))) if d), default="9")


def clean(body) -> str:
    return re.sub(r"\n[A-Z][A-Za-z-]+: [^\n]*(?=(\n[A-Z][A-Za-z-]+: [^\n]*)*\s*$)", "", "\n" + body).strip()


def build(c):
    items = every_item()
    rows = commits()
    of = {h: r for r in rows for h in r["commits"]}
    # placing: trailer, subject, files
    votes: dict = {}
    import records_sort
    put, model = records_sort.by_hand(), records_sort.by_model()
    for r in rows:
        r["placed"] = "trailer" if r["threads"] else "none"
        right = next((put[h[:8]] for h in r["commits"] if h[:8] in put), "")
        if right:                                             # filed wrong, and put right by hand (records place)
            r["threads"], r["placed"] = [right], "trailer"
        late = next((model[h[:8]]["thread"] for h in r["commits"] if h[:8] in model), "")
        if late:                                              # a model's placing, kept apart: it is no vote for where its files belong
            r["threads"], r["placed"], r["late"] = [], "model", late
            continue
        if not r["threads"]:
            ids = [i for i in ID.findall(r["subj"]) if i[0] == "W"]
            if ids:
                r["threads"], r["placed"] = ids[:1], "subject"
        for t in r["threads"][:1]:
            for f in r["files"]:
                if not SKIP.match(f[-1]):
                    votes.setdefault(f[-1], collections.Counter())[t] += 1
    for r in rows:
        if r["threads"] or r["placed"] == "model":
            continue
        n = collections.Counter()
        day = str(dt.date.fromtimestamp(r["at"]) + dt.timedelta(days=7))
        fs = [f[-1] for f in r["files"] if f[-1] in votes]
        for f in fs:
            tot = sum(votes[f].values())
            for t, k in votes[f].items():
                if begun(items.get(t, {})) <= day:
                    n[t] += k / tot
        if n and n.most_common(1)[0][1] / len(r["files"]) >= GUESS:
            r["threads"], r["placed"] = [n.most_common(1)[0][0]], "files"
    ents, et, fl = [], [], []                                 # a guess never puts work on a thread from before it was begun
    for r in rows:
        i = r["h"][:8]
        m = re.match(r"(" + "|".join(R.TYPES) + r")\b", r["subj"])
        typ = {"decide": "decision"}.get(m.group(1), m.group(1)) if m else "build"
        line = re.sub(r"^\w+ " + R.ID_RE + r": (?:" + R.ID_RE + r": )?", "", r["subj"]) if m else r["subj"]
        when = dt.datetime.fromtimestamp(r["at"], dt.timezone.utc).strftime("%Y-%m-%d %H:%M")
        r["when"], r["id"] = when, i
        ents.append((i, when, (r["threads"] or [r.get("late", "")])[0], typ, line, clean(r["body"]), r["placed"], r["agent"], int(r["main"]),
                     json.dumps(sorted({h[:8] for h in r["commits"]}))))
        et += [(i, t) for t in dict.fromkeys(r["threads"])]
        fl += [(i, f[0][0], f[-1]) for f in r["files"]]
    # what each commit set in an item
    ch, cur, item = {}, None, None
    for l in R.git("log", "--all", "--no-merges", "--no-renames", "-p", "-U0", "--format=@@@%H", "--", "docs/cybertron2/items").split("\n"):
        if l.startswith("@@@"):
            cur = of.get(l[3:])
        elif l.startswith("+++ "):
            item = os.path.basename(l)[:-3]
        elif cur and l.startswith(("+state: ", "+next: ", "+by: ")):
            f, v = l[1:].split(": ", 1)
            ch.setdefault(cur["id"], {})[(item, f)] = str(R.parse_value(v))
    when = {r["id"]: r["when"] for r in rows}
    changes = [(e, when[e], i, f, v) for e, d in ch.items() if len({i for i, _ in d}) <= BULK for (i, f), v in d.items()]
    # the items, each an entry on its parent thread
    links, found = [], [r["id"] for r in rows if r["placed"] == "model"]
    for i, it in items.items():
        for e in R.EDGES:
            links += [(i, e, o) for o in R.as_list(it.get(e))]
        links += [(i, e, b) for e in ("fixes", "fulfils") for b in R.as_list(it.get(e))]
        up = [i] if it.get("kind") == "thread" else [p for p in R.as_list(it.get("parent")) if p[:1] == "W"]
        late = it.get("kind") != "thread" and i in model and (not up or model[i]["thread"] in up) and model[i]["thread"]      # its own parent, set since, is what counts
        day = str(it.get("created") or R.iso(str(it.get("started", ""))) or R.iso(str(it.get("date", ""))) or "")
        ents.append((i, day, (up or [late or ""])[0], "decision" if it.get("kind") == "decision" else it.get("kind", ""), R.title_of(it), "", "item",
                     it.get("owner", ""), int(not it["_branch"]), "[]"))
        et += [(i, t) for t in up if t != late]
        if late:
            found.append(i)
    import records_runs
    es, ts = records_runs.entries()
    ents, et = ents + es, et + ts
    c.executemany("insert into entries values(?,?,?,?,?,?,?,?,?,?)", ents)
    c.executemany("insert into entry_threads values(?,?)", et)
    c.executemany("insert into sorted values(?,?,?,?,?,?,?,?)", [x for x in records_sort.table(items) if x[0] in {*found}])
    c.executemany("insert into files values(?,?,?)", fl)
    c.executemany("insert into changes values(?,?,?,?,?)", changes)
    c.executemany("insert into links values(?,?,?)", links)
    c.executemany("insert into items values(?,?,?,?,?,?,?,?,?,?)", [
        (i, it.get("kind", ""), R.title_of(it), str(it.get("state", "")), str(it.get("owner", "")), it.get("by", ""), str(it.get("created", "")),
         it.get("body", ""), json.dumps({k: v for k, v in it.items() if k not in ("body", "path", "_branch")}, ensure_ascii=False), it["_branch"])
        for i, it in items.items()])
    c.executemany("insert into search values(?,?,?,?)", [(e[0], e[3], e[4], e[5]) for e in ents if e[6] != "item"]
                  + [(i, it.get("kind", ""), R.title_of(it), it.get("body", "") + " " + str(it.get("source", ""))) for i, it in items.items()])
    import records_flags
    c.executemany("insert into flags values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", [
        tuple(f[k] for k in ("id", "on", "about", "kind", "line", "evidence", "source", "by", "to", "state", "why", "owes", "group", "at", "tier"))
        for f in records_flags.load().values()])
    c.executescript("create index a on entry_threads(thread); create index b on files(path); create index d on changes(item);"
                    "create index e on files(entry); create index f on entry_threads(entry);")
    # the threads: also those only a commit names
    names = {t for _, t in et} | {i for i, it in items.items() if it.get("kind") == "thread"}
    first_last = {t: (a, b, n) for t, a, b, n in c.execute(
        "select t.thread, min(nullif(e.at, '')), max(e.at), count(*) from entry_threads t join entries e on e.id=t.entry group by 1")}
    # its last work: what it opened, a commit naming it and no other, not a bulk edit
    work = {t: w for t, w in c.execute("select t.thread, max(e.at) from entry_threads t join entries e on e.id=t.entry "
                                       "where e.placed!='item' and e.type not in ('upkeep', 'published run') group by 1")}
    closed_at = {i: a for i, a in c.execute("select item, max(at) from changes where field='state' and value in "
                                            "('done','closed','dropped') group by 1")}
    rowsT, got, under = [], {}, {}
    for t in names:
        for p in R.as_list(items.get(t, {}).get("parent")):
            under.setdefault(p, []).append(t)
        it = items.get(t, {})
        a, b, n = first_last.get(t, ("", "", 0))
        st, why = work_out(t, it, items, work.get(t, ""), closed_at.get(t, ""))
        got[t] = (st, why)
        rowsT.append((t, R.title_of(it) if it else "(named by commits; no item on any branch)", str(it.get("owner", "")), str(it.get("state", "")),
                      st, why, a, b, n, str(it.get("next", ""))))
    for k, r in enumerate(rowsT):
        busy = [x for x in under.get(r[0], []) if got[x][0] == "active"]
        if busy and r[4] not in ("done", "active"):
            rowsT[k] = r[:5] + (r[5] + f"; but active below it: {', '.join(sorted(busy, key=R.num)[:3])}",) + r[6:]
    c.executemany("insert into threads values(?,?,?,?,?,?,?,?,?,?)", rowsT)


def days(at) -> int:
    try:
        return (R.TODAY - dt.date.fromisoformat(at[:10])).days
    except ValueError:
        return 9999


def work_out(t, it, items, work, closed) -> tuple:
    """A thread's state from what happened, and why. In order: closed; its own next step says done; worked on lately; an open question
    it waits on; what it waited on is over; never begun; else quiet."""
    if not it:
        return "unknown", "no item"
    typed = str(it.get("state", ""))
    if R.is_closed(it):
        return "done", "closed" + (f"; but worked on since, {work[:10]}" if closed and work[:10] > closed[:10] else "")
    nxt = str(it.get("next", ""))
    if DONE.match(nxt):
        return "done", "its next step says so; not closed"
    if work and days(work) <= LATELY:
        return "active", f"last entry {work[:10]}"
    named = set(R.as_list(it.get("waits_on"))) | {i for i in ID.findall(nxt) if i[0] in "QCO"}
    mine = {i for i, x in items.items() if x.get("kind") == "ask" and t in R.as_list(x.get("parent"))}
    known = {i for i in named | mine if i in items}
    still = sorted((i for i in known if not R.is_closed(items[i]) and items[i].get("kind") != "decision"), key=R.num)
    ago = f"; last worked on {work[:10]}" if work else ""
    if typed == "paused":
        return "paused", "set aside" + ago
    if still:
        return "waiting", f"on {', '.join(still[:3])}" + (f" and {len(still) - 3} more" if len(still) > 3 else "") + ago
    over = sorted((i for i in named & known if R.is_closed(items[i])), key=R.num)
    if over:
        return "ready", f"what it waited on is closed ({', '.join(over[:3])}){ago}"
    if not work:
        return "not begun", "no commit names it"
    return "quiet", f"nothing for {days(work)} days"


SAME = {"active": {"active"}, "waiting": {"waiting"}, "queued": {"not begun"}, "paused": {"paused"}, "benched": {"not begun"}}


def differs(typed, state) -> bool:
    if state == "unknown" or (state == "done" and typed not in SAME):
        return False
    return state not in SAME.get(typed.split(" ")[0], {typed})


# ---------------------------------------------------------------------- printing
def cap(lines, more, words=WORDS) -> int:
    """Lines up to a page, then how to see the rest."""
    n = 0
    lines = [l for l in lines if l is not None]
    for k, l in enumerate(lines):
        n += len(l.split())
        if n > words:
            print(f"... {len(lines) - k} more lines. {more}")
            return 0
        print(l)
    if more:
        print(more)
    return 0


def cut(s, n) -> str:
    return R._cut(str(s or "").replace("**", ""), n)


def row(e, n=130) -> str:
    """id, when, type, line; ~ marks a placing that was guessed."""
    import records_sort
    i, at, typ, line, placed = e
    return f"  {at[5:10]} {i:<9}{'~' if placed in ('files', 'run guessed') else ''}{typ}: {cut(line, n)}{records_sort.mark(i)}"


ROW = "e.id, e.at, e.type, e.line, e.placed"


def both(c, t, more="") -> list:
    """Everything shown on a thread, oldest first: its own entries, and those a model sorted here afterwards, which `row` marks."""
    return c.execute(f"select {ROW} from entries e where e.id in (select entry from entry_threads where thread=? union select entry from sorted where thread=?) {more} order by e.at, e.id", (t, t)).fetchall()


def resolve(c, x) -> tuple:
    """What X is: ('thread'|'item'|'entry'|'doc'|'', its id)."""
    if c.execute("select 1 from threads where id=?", (x,)).fetchone():
        return "thread", x
    if c.execute("select 1 from items where id=?", (x,)).fetchone():
        return "item", x
    if c.execute("select 1 from flags where id=?", (x,)).fetchone():
        return "flag", x
    if re.fullmatch(r"[0-9a-f]{7,40}", x):
        r = c.execute("select id from entries where commits like ? or id like ?", (f'%"{x[:8]}%', x[:8] + "%")).fetchone()
        if r:
            return "entry", r[0]
    if c.execute("select 1 from entries where id=? and type='published run'", (x,)).fetchone():
        return "run", x
    d = R._doc_key(x, R.load_docs()) or (x if x in R.load_docs() else None)
    return ("doc", d) if d else ("", x)


def cmd_open(x, depth="page", rest=()) -> int:
    if x == "offers":
        import records_now
        return records_now.cmd_offers()
    c = db()
    what, i = resolve(c, x)
    if not what:
        print(f"{x}: not found. By words: records find {x}")
        return 1
    if what == "flag":
        import records_flags
        return records_flags.cmd_flags(i)
    if what == "run":
        import records_runs
        return cap(records_runs.page(i), "")
    if depth in ("chapters", "chapter", "now", "plans", "threads"):
        if what != "thread":
            print(f"{x} is no thread: only a thread has {depth}")
            return 1
        import records_history
        return records_history.cmd_read(i, depth, list(rest))
    if depth == "links":
        return cap([f"  {e:<10}{d}  {cut(_title(c, d), 90)}" for e, d in c.execute("select edge, dst from links where src=?", (i,))]
                   + [f"  {e + ' of':<13}{s}  {cut(_title(c, s), 90)}" for s, e in c.execute("select src, edge from links where dst=? order by src", (i,))]
                   + [f"  names it: {m}" for m in sorted(R.Web().mentions.get(i, ()))[:40]], "")
    if what == "entry":
        return _open_entry(c, i, depth)
    if depth == "full" or what == "doc":
        it = c.execute("select branch, body from items where id=?", (i,)).fetchone()
        if it and it[0]:
            print(f"(only on the branch {it[0]})\n{it[1]}")
            return 0
        if depth == "full":
            return R.cmd_show(R.Web(), i)
        import contextlib
        import io
        text = io.StringIO()
        with contextlib.redirect_stdout(text):
            R.cmd_show(R.Web(), i)
        return cap([x[:900] for x in text.getvalue().rstrip().split("\n")], f"More: open {x} full; or read {i}")
    if what == "item":
        return _open_item(c, i)
    if depth == "entries":
        es = both(c, i)[::-1]
        late = c.execute("select count(*) from sorted where thread=?", (i,)).fetchone()[0]
        return cap([f"{i}: {len(es)} entries, newest first" + (f"; {late} of them sorted here afterwards by a model" if late else "")] + [row(e, 100) for e in es],
                   f"All: open {i} entries all", 10 ** 6 if "all" in rest else WORDS)
    return _open_thread(c, i)


def _title(c, i) -> str:
    r = c.execute("select title, state from items where id=?", (i,)).fetchone()
    return f"{r[0]} ({r[1]})" if r else ""


def _open_thread(c, i) -> int:
    t = c.execute("select title, owner, typed, state, why, first, last, entries, next from threads where id=?", (i,)).fetchone()
    title, owner, typed, state, why, first, last, n, nxt = t
    r = c.execute("select branch, body, fields from items where id=?", (i,)).fetchone() or ("", "", "{}")
    out = [f"{cut(title, 200)} ({i}), {owner}",
           f"  {state}: {why}" + (f"  [the record says {typed}]" if differs(typed, state) else "")
           + (f"  [only on the branch {r[0]}]" if r[0] else "")]
    import records_flags
    import records_sort
    out[1:1] = records_flags.on_thread(i)
    body = R._body_md({"body": r[1], "title": title})
    if body:
        out.append("  what: " + cut(body, 280))
    if nxt:
        out.append("  next, as typed: " + cut(nxt, 220))
    kids = c.execute("select x.id, x.kind, x.title from links l join items x on x.id=l.src where l.edge='parent' and l.dst=? "
                     "and x.kind!='decision' order by x.created desc", (i,)).fetchall()
    items = {k[0]: R.parse_item("---\n---\n") for k in kids}
    for k, kind, ttl in kids:
        items[k] = {"kind": kind, "state": c.execute("select state from items where id=?", (k,)).fetchone()[0], "title": ttl}
    live = [k for k in items if not R.is_closed(items[k])]
    for kind, label in (("ask", "open questions"), ("offer", "open offers"), ("deferred", "put off"), ("thread", "threads under it")):
        ks = [k for k in live if items[k]["kind"] == kind]
        if ks:
            out.append(f"  {label} ({len(ks)}): " + "; ".join(f"{cut(items[k]['title'], 70)} ({k}){records_sort.mark(k)}" for k in ks[:3]) + (" ..." if len(ks) > 3 else ""))
    dec = c.execute("select x.id, x.title from links l join items x on x.id=l.src where l.edge='parent' and l.dst=? and x.kind='decision' "
                    "and x.state!='replaced' order by x.created desc", (i,)).fetchall()
    if dec:
        out.append(f"  decided ({len(dec)}): " + "; ".join(f"{cut(d[1], 80)} ({d[0]}){records_sort.mark(d[0])}" for d in dec[:3]) + (" ..." if len(dec) > 3 else ""))
    es = c.execute(f"select {ROW} from entries e join entry_threads t on t.entry=e.id where t.thread=? and e.id!=? order by e.at", (i, i)).fetchall()
    import records_history
    told = records_history.standing(c, i)
    if told:
        out.append(f"  {told}")
    pub = [e[0] for e in es if e[2] == "published run"]
    if pub:
        out.append(f"  published runs ({len(pub)}): {', '.join(pub[:3])}{' ...' if len(pub) > 3 else ''}; what each was: runs {i}")
    st = stretches(es)
    if len(st) > 1:
        out.append(f"  history: {n} entries, {first[:10]} to {last[:10]}")
        for s in st[-5:]:
            kinds = ", ".join(f"{k} {v}" for v, k in ((v, k) for v, k in collections.Counter(e[2] for e in s).most_common(3)))
            out.append(f"    {s[0][1][5:10]} to {s[-1][1][5:10]} ({kinds}): from \"{cut(s[0][3], 60)}\" to \"{cut(s[-1][3], 60)}\"")
    late = c.execute("select entry, line from sorted s join entries e on e.id=s.entry where s.thread=? order by e.at desc", (i,)).fetchall()
    if late:
        out.append(f"  sorted here afterwards by a model, and not counted in anything above ({len(late)}): " + "; ".join(f"{cut(x[1], 60)} ({x[0]})" for x in late[:3]) + (f" ...; all, marked: open {i} entries" if len(late) > 3 else ""))
    out.append("  last entries:")
    out += [row(e, 95) for e in reversed(es[-6:])]
    return cap(out, f"More: open {i} entries | now | plans | chapters | threads | links | full; open <entry id>; since --thread {i}")


def stretches(es, gap=4) -> list:
    """Runs of entries with no more than `gap` quiet days between them: the outline code can make without a model."""
    out = []
    for e in es:
        if out and days(out[-1][-1][1]) - days(e[1]) <= gap:
            out[-1].append(e)
        else:
            out.append([e])
    return out


def _open_item(c, i) -> int:
    kind, title, state, owner, by, created, body, fields, branch = c.execute(
        "select kind, title, state, owner, by, created, body, fields, branch from items where id=?", (i,)).fetchone()
    f = json.loads(fields)
    if kind in ("bug", "change"):
        import records_register
        here = R.load_items()
        if i in here:
            return cap(records_register.page(i, here), f"More: open {i} full | links")
    out = [f"{cut(title, 300)} ({i})", f"  {kind}, {state}" + (f" by {by}" if by else "") + f"; {owner}" + (f"; made {created}" if created else "")
           + (f"; only on the branch {branch}" if branch else "")]
    late = c.execute("select thread from sorted where entry=?", (i,)).fetchone()
    if late:
        out.append(f"  on {cut(_title(c, late[0]), 90)} ({late[0]}){_mark_full(c, i)}")
    if kind == "decision":
        import records_overruled
        stands = records_overruled.overruled_by({i: {"kind": kind, "state": state, "body": body}}).get(i)
        if stands:
            out.append(f"  ! {'NO LONGER HOLDS' if state == 'replaced' else 'HOLDS IN PART'}: {stands}")
    rest = R._body_md({"body": body, "title": title})
    if rest and rest != title:
        out.append("  " + cut(rest, 900))
    for k in ("source", "recommend", "default", "default_on", "answer", "waits_on_text", "resolution", "revisit", "replaces_text"):
        if f.get(k):
            out.append(f"  {k.replace('_', ' ')}: {cut(f[k], 400)}")
    for e, d in c.execute("select edge, dst from links where src=? limit 8", (i,)):
        out.append(f"  {e}: {cut(_title(c, d), 90)} ({d})")
    for s, e in c.execute("select src, edge from links where dst=? and (edge!='relates' or ?='deferred') limit 6", (i, kind)):
        out.append(f"  {'taken up by' if e == 'relates' else e.replace('_', ' ') + ' of'}: {cut(_title(c, s), 90)} ({s})")
    import records_pins
    want = records_pins.wanted(i, R.load_items())
    if want:
        out.append(f"  {want}")
    if kind in ("offer", "deferred", "ask"):
        import records_now
        on = records_now.next_of(i)
        if on or kind == "offer" and state == "open":
            out.append("  the next step of: " + (", ".join(f"{cut(_title(c, t), 70)} ({t})" for t in on[:4]) or "no thread"))
    n = c.execute("select count(*) from entries where placed!='item' and type!='published run' and names(line || ' ' || text, ?)", (i,)).fetchone()[0]
    return cap(out, f"{n} commits name it. More: open {i} full | links; why {i}")


def _mark_full(c, i) -> str:
    """The mark of a model's placement, with what it rested on and how to change it."""
    import records_sort
    x = c.execute("select rests, why from sorted where entry=?", (i,)).fetchone()
    return f" {records_sort.mark(i)}" + (f"\n    it rests on: \"{x[0]}\"" if x[0] else "") + (f"; {x[1]}" if x[1] else "") + f"\n    right? place {i} --on W-n --why \"...\" puts your name to it; wrong: --on none" if x else ""


def _open_entry(c, i, depth) -> int:
    at, th, typ, line, text, placed, agent, main, cs = c.execute(
        "select at, thread, type, line, text, placed, agent, on_main, commits from entries where id=?", (i,)).fetchone()
    fs = c.execute("select how, path from files where entry=?", (i,)).fetchall()
    out = [f"{typ} {i}, {at} UTC, by {agent or 'no agent named'}" + ("" if main else ", not on main"),
           f"  on {th or 'no thread'} ({_title(c, th)[:80]})" + {"files": "  [guessed from its files]", "subject": "  [from its subject]"}.get(placed, "") + _mark_full(c, i),
           "  " + line] + ([l for l in ("  " + text).split("\n")] if text else [])
    show = fs if depth == "full" else fs[:12]
    out += [f"  {h} {p}" for h, p in show] + ([f"  ... and {len(fs) - 12} more files"] if len(fs) > len(show) else [])
    for it, f, v in c.execute("select item, field, value from changes where entry=? limit 8", (i,)):
        out.append(f"  set {it} {f}: {cut(v, 160)}")
    return cap(out, f"The change itself: git show {json.loads(cs)[0]}")


# ---------------------------------------------------------------------- why
def cmd_why(x) -> int:
    c = db()
    m = re.fullmatch(r"(.+?):(\d+)", x)
    path = m.group(1) if m else x
    if os.path.isfile(os.path.join(R.ROOT, path)) and not ID.fullmatch(x):
        if m:
            return _why_line(c, path, int(m.group(2)))
        es = c.execute(f"select {ROW}, e.thread from entries e join files f on f.entry=e.id where f.path=? order by e.at", (path,)).fetchall()
        th = collections.Counter(e[5] for e in es if e[5])
        return cap([f"{path}: {len(es)} entries"] + [row(e[:5]) for e in es[:2]] + (["  ..."] if len(es) > 5 else []) + [row(e[:5]) for e in es[2:][-3:]]
                   + ["  threads: " + "; ".join(f"{cut(_title(c, t), 70)} ({t}, {n})" for t, n in th.most_common(4))], f"One line of it: why {path}:LINE")
    what, i = resolve(c, x)
    if what in ("item", "thread"):
        return _why_item(c, i)
    if what == "entry":
        return _why_entry(c, i, [])
    hits = [l.split(":", 2) for l in R.git("grep", "-n", "-I", "-w", "-F", "-e", x, "--", "cybertron2", "tools", "c2viz").split("\n") if l.count(":") >= 2]
    if not hits:
        print(f"{x}: not a file, an id, or words in the code")
        return 1
    first = next((h for h in hits if re.search(rf"(def |class |^\s*[\"']?){re.escape(x)}[\"']?\s*[(:=]", h[2])), hits[0])
    print(f"{len(hits)} lines hold it; this one is {first[0]}:{first[1]}" + ("" if first is hits[0] or len(hits) == 1 else " (where it is set)"))
    return _why_line(c, first[0], int(first[1]))


def _why_line(c, path, n) -> int:
    b = R.git("blame", "-w", "-M", "-C", "-L", f"{n},{n}", "--porcelain", "--", path)
    if not b:
        print(f"{path}:{n}: no such line")
        return 1
    h, code = b.split(" ", 1)[0], b.rstrip("\n").split("\n")[-1].strip()
    if not h.strip("0"):
        print(f"{path}:{n} is not committed yet")
        return 1
    r = c.execute("select id from entries where commits like ?", (f'%"{h[:8]}"%',)).fetchone()
    return _why_entry(c, r[0], [f"{path}:{n}  {cut(code, 120)}"]) if r else 1


def said(source) -> str:
    """Where a decision came from, without the wrapping some were given twice."""
    s = str(source or "")
    while s.startswith("conversation (") and s.endswith(")"):
        s = re.sub(r'^\d+ \w+: "(?=conversation \()(.*)"$', r"\1", s[14:-1], flags=re.S)
    return s


def _words(c, d) -> list:
    """A decision in two lines: the rule, and Zach's words for it."""
    f = json.loads(c.execute("select fields from items where id=?", (d,)).fetchone()[0])
    s = said(f.get("source"))
    return [f"  {d}  {cut(_title(c, d), 170)}"] + ([f"      {cut(s, 260)}"] if s else [])


def _why_entry(c, i, out) -> int:
    at, th, line, text, placed, main = c.execute("select at, thread, line, text, placed, on_main from entries where id=?", (i,)).fetchone()
    body = c.execute("select commits from entries where id=?", (i,)).fetchone()[0]
    out += [f"  written {at[:10]} by {i}" + ("" if main else " (not on main)") + f": {cut(line, 200)}"]
    if text:
        out.append("      " + cut(text, 300))
    if th:
        out.append(f"  for {cut(_title(c, th), 150)} ({th})" + ("  [guessed from its files]" if placed == "files" else "") + _mark_full(c, i))
    full = R.git("log", "-1", "--format=%B", json.loads(body)[0])
    near = [d for d in dict.fromkeys(ID.findall(full)) if _kind(c, d) == "decision"]
    far = [d for d, in c.execute("select x.id from links l join items x on x.id=l.src where l.edge='parent' and l.dst=? and x.kind='decision' and "
                                 "x.created<=? order by x.created desc limit 3", (th, at[:10])) if d not in near]
    for label, ds in (("decided, as the commit names it:", near[:3]), ("decided on the same thread before it (a looser link):", [] if near else far)):
        if ds:
            out.append("  " + label)
            for d in ds:
                out += ["  " + l for l in _words(c, d)]
    asks = [q for q in dict.fromkeys(ID.findall(full)) if _kind(c, q) in ("ask", "deferred")]
    out += [f"  also names: {cut(_title(c, q), 120)} ({q})" for q in asks[:3]]
    if not near and not far:
        out.append("  no decision found: the reason is not recorded beyond the commit" + ("" if text else ", which gives none"))
    return cap(out, f"More: open {i}" + (f"; open {th}" if th else ""))


def _kind(c, i) -> str:
    r = c.execute("select kind from items where id=?", (i,)).fetchone()
    return r[0] if r else ""


def _why_item(c, i) -> int:
    f = json.loads(c.execute("select fields from items where id=?", (i,)).fetchone()[0]) if _kind(c, i) else {}
    out = [f"{cut(_title(c, i), 250)} ({i})"]
    if f.get("source"):
        out.append("  " + cut(said(f["source"]), 500))
    elif f:
        out.append("  " + cut(R._body_md({"body": c.execute("select body from items where id=?", (i,)).fetchone()[0], "title": f.get("title", "")}), 500))
    for label, q in (("under", "select dst from links where src=? and edge='parent'"), ("answers", "select dst from links where src=? and edge='decides'"),
                     ("replaces", "select dst from links where src=? and edge='replaces'"), ("replaced by", "select src from links where dst=? and edge='replaces'"),
                     ("decided by", "select src from links where dst=? and edge='decides'")):
        out += [f"  {label}: {cut(_title(c, d), 130)} ({d})" for d, in c.execute(q, (i,))][:4]
    made = c.execute("select entry, at from changes where item=? order by at limit 1", (i,)).fetchone()
    if made:
        e = c.execute("select line, text from entries where id=?", (made[0],)).fetchone()
        out.append(f"  recorded {made[1][:10]} in {made[0]}: {cut(e[0] + '. ' + e[1], 260)}")
    b = c.execute(f"select {ROW} from entries e where e.type in ('build','fix','check') and names(e.line || ' ' || e.text, ?) order by e.at limit 4", (i,)).fetchall()
    if b:
        out += ["  built or used in:"] + [row(x) for x in b]
    return cap(out, f"More: open {i} full | links")


# ---------------------------------------------------------------------- since
def cmd_since(when="", thread="", everything=False) -> int:
    import records_agents
    c = db()
    me = records_agents.mine()
    try:
        looked = json.load(open(LOOKED))
    except (OSError, ValueError):
        looked = {}
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M")
    key = thread or ("all" if everything else "mine")
    if when and not re.fullmatch(r"\d{4}-\d\d-\d\d( \d\d:\d\d)?", when):
        raise SystemExit("since: a date is YYYY-MM-DD, or \"YYYY-MM-DD HH:MM\" (UTC)")
    start = when or looked.get(key) or str(R.TODAY - dt.timedelta(days=7))
    if thread:
        mine = _under(c, {thread})
    elif everything or not me:
        mine = None
    else:                                                     # the threads it has worked on, and those above and below them
        mine = {t for t, in c.execute("select distinct t.thread from entries e join entry_threads t on t.entry=e.id where e.agent=?", (me["name"],))}
        mine = _under(c, mine) | {p for t in mine for p, in c.execute("select dst from links where src=? and edge='parent'", (t,))}
    es = c.execute(f"select {ROW}, t.thread from entries e join entry_threads t on t.entry=e.id where e.at>=? and e.type!='upkeep' order by e.at desc",
                   (start,)).fetchall()
    by: dict = {}
    for e in es:
        if mine is None or e[5] in mine:
            by.setdefault(e[5], []).append(e[:5])
    dec = [(d, t) for d, t in c.execute("select id, title from items where kind='decision' and created>=? and branch='' order by created desc", (start[:10],))]
    st = [x for x in c.execute("select at, item, field, value from changes where at>=? and field='state' and value in ('done','closed','dropped','replaced')"
                               " order by at desc", (start,)) if mine is None or x[1] in mine or
          any(p in mine for p, in c.execute("select dst from links where src=? and edge='parent'", (x[1],)))]
    out = [f"Since {start}" + (" (when you last asked)" if not when and looked.get(key) else "") + ", "
           + (f"under {thread}" if thread else "everywhere" if mine is None else "on your threads") + f": {sum(map(len, by.values()))} entries on {len(by)} threads"]
    if dec:
        out.append(f"  decided anywhere ({len(dec)}): " + "; ".join(f"{cut(t, 70)} ({d})" for d, t in dec[:5]) + (" ..." if len(dec) > 5 else ""))
    if st:
        out.append(f"  closed or replaced ({len(st)}): " + "; ".join(f"{cut(_title(c, i), 60)} ({i})" for _, i, _, _ in st[:5]) + (" ..." if len(st) > 5 else ""))
    for t, xs in sorted(by.items(), key=lambda x: x[1][0][1], reverse=True):
        out.append(f"  {cut(_title(c, t), 90)} ({t}): {len(xs)}")
        out += ["  " + row(e, 90) for e in xs[:2]]
    if not when:
        looked[key] = now
        json.dump(looked, open(LOOKED, "w"))
    return cap(out, "More: since DATE; --thread W-n; --all; open <id>")


def _under(c, ts) -> set:
    want, stack = set(), list(ts)
    while stack:
        t = stack.pop()
        if t not in want:
            want.add(t)
            stack += [s for s, in c.execute("select l.src from links l join items i on i.id=l.src where l.edge='parent' and l.dst=? and i.kind='thread'", (t,))]
    return want


def cmd_sql(q="") -> int:
    c = db()
    if not q:
        print(re.sub(r"\n\s+", " ", SCHEMA.strip()) + "\n\n" + FIELDS + f"\n\nThe file, for a script of your own: {DB}")
        return 0
    try:
        cur = c.execute(q)
        rows = cur.fetchmany(400)
    except sqlite3.Error as e:
        print(f"sql: {e}. The tables: records sql")
        return 1
    if not cur.description:
        return 0
    return cap(["\t".join(d[0] for d in cur.description)] + ["\t".join(cut(v, 160) if isinstance(v, str) else str(v) for v in r) for r in rows],
               f"{len(rows)}{'+' if len(rows) == 400 else ''} rows")
