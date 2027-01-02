"""Trial (27 Dec): a thread's history rebuilt from git and the items, with nothing written by hand except its groups.json.

  python3 docs/review/43_threads/thread.py <name> build          <name>/entries.jsonl and <name>/thread.md
  python3 docs/review/43_threads/thread.py <name> ls [group]     the groups, one line each; or one group's entries
  python3 docs/review/43_threads/thread.py <name> show <n>       one entry in full: its text, files, commits, links
  python3 docs/review/43_threads/thread.py <name> find <words>   entries whose line, text or files hold every word
  python3 docs/review/43_threads/thread.py <name> type <type>    entries of a type (build, fix, talk, decision, ask, offer, later, ...)

<name> is a key of threads.json (website, hunting, overhaul, benchmark): the thread ids it gathers, the paths that place a commit
with no thread, and `not`, words that mark a commit as another thread's although it carries one of these ids (ids once clashed).
notes.json holds reasons given later, each with the date it is about and the date it was said.
What happened (entries) is kept apart from how it is grouped (groups.json, by a model, so it can be redone).
"""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CFG = json.load(open(os.path.join(HERE, "threads.json")))
NAME = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in CFG else None
C = CFG.get(NAME, {})
DIR = os.path.join(HERE, NAME or "")
OUT = os.path.join(DIR, "entries.jsonl")
IDS = C.get("ids", "")
ITEM = f"docs/cybertron2/items/{IDS}.md"                      # a thread of one id: what its next step gained is part of the entry
sys.path.insert(0, os.path.join(ROOT, "tools"))
FMT = "%x1e%H%x1f%ad%x1f%an%x1f%s%x1f%(trailers:key=Thread,valueonly,separator=%x2c)%x1f%b%x1f"


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, env={**os.environ, "TZ": "UTC"}).stdout


def commits(*sel):
    out = git("log", "--all", "--no-merges", "--date=format-local:%Y-%m-%d %H:%M", f"--format={FMT}", "--name-status", *sel)
    for rec in out.split("\x1e")[1:]:
        h, when, who, subj, thr, body, files = rec.split("\x1f")
        yield dict(h=h[:8], when=when, who=who, subj=subj, thr=thr.strip(), body=body,
                   files=[l.split("\t") for l in files.strip().split("\n") if "\t" in l])


def sentences(h):
    m = re.search(r"^next: (.*)$", git("show", f"{h}:{ITEM}"), re.M)
    return re.split(r"(?<=[.;:])\s+", m.group(1).strip('"')) if m else []


def kind(c):
    s = c["subj"].lower()
    m = re.match(r"(build|fix|check|decide|design|run|upkeep) ", s)
    if m:
        return {"decide": "decision"}.get(m.group(1), m.group(1))
    if s.startswith("record"):
        return "offer/ask" if re.search(r"\boffer|\bask\b|put to zach", s) else "talk"
    return "build"


def build():
    import records as r
    by = {}
    for how, sel in (("trailer", ["-E", rf"--grep=({IDS})\b"]), ("files", ["--", *C["paths"]])):
        for c in commits(*sel):
            if how == "files" and re.search(rf"({IDS})\b", c["thr"]):
                continue
            if how == "trailer":
                if not re.search(rf"^({IDS})$", c["thr"]):        # named in the subject only, or not this thread's at all
                    if c["thr"] or not re.search(rf"\b({IDS})\b", c["subj"]):
                        continue
            if c["when"] >= C.get("until", "9") or re.search(C.get("not", "$^"), c["subj"]) or c["subj"].startswith("wip"):
                continue
            e = by.setdefault(c["subj"], {**c, "placed": how, "copies": []})   # a rebased copy has the same subject
            e["copies"].append(c["h"])
            if c["when"] < e["when"]:
                e.update({k: c[k] for k in ("h", "when", "files", "body")})
    ents, prev = [], set()
    for c in sorted(by.values(), key=lambda c: c["when"]):
        text = re.split(r"\n(?=[A-Z][A-Za-z-]+: )", "\n" + c["body"])[0].strip()
        if any(f[-1] == ITEM for f in c["files"]):
            cur = sentences(c["h"])
            text = (text + " " + " ".join(s for s in cur if s not in prev)).strip()
            prev = set(cur)
        line = re.sub(rf"^\w+ (?:{IDS}): (?:(?:{IDS}): )?|^c2viz(?: site)?: ", "", c["subj"])
        ents.append(dict(when=c["when"], type=kind(c), line=line, placed=c["placed"], other_thread=c["thr"] if not re.search(rf"^({IDS})$", c["thr"]) else "",
                         commits=sorted(set(c["copies"])), text=text,
                         files=[f"{f[0][0]} {f[-1]}" for f in c["files"] if not re.search(r"/(OPEN|WORK|DECISIONS)\.md$", f[-1])]))
    items = r.load_items()
    names = {"decision": "decision", "ask": "ask", "offer": "offer", "deferred": "later"}
    for i in items.values():
        if i["kind"] in names and i.get("created") and any(re.search(rf"^({IDS})$", p) for p in r.as_list(i.get("parent")) + (r.as_list(i.get("bears_on")) if NAME == "website" else [])):
            links = [f"{e} {o}" for e in r.EDGES for o in r.as_list(i.get(e)) if not re.search(rf"^({IDS})$", o)]
            ents.append(dict(when=i["created"], type=names[i["kind"]], line=f"{r.short_title(i)} ({i['id']}, {i.get('state')})", placed="item",
                             other_thread="", commits=[], text=i.get("body", "").strip(), files=[f"I docs/cybertron2/items/{i['id']}.md"], links=links))
    at = lambda e: e["when"] if len(e["when"]) > 10 else e["when"] + " 23:59"   # an item has only its day
    notes = os.path.join(DIR, "notes.json")                     # looking back: said later, kept beside what it explains, never instead of it
    for x in json.load(open(notes)) if os.path.exists(notes) else []:
        ents.append(dict(when=x["about"], type="looking back", line=x["note"], placed="note", other_thread="", commits=[], files=[],
                         text=f"{x['by']}, {x['said']}, looking back"))
    ents.sort(key=at)
    groups = json.load(open(os.path.join(DIR, "groups.json")))
    for n, e in enumerate(ents, 1):
        e["n"] = n
        g = [g for g in groups if any(re.search(p, e["line"]) for p in g.get("match", []))] or \
            [g for g in groups if "from" in g and g["from"] <= at(e) < g["to"]]
        e["group"] = g[0]["id"] if g else "ungrouped"
    with open(OUT, "w") as f:
        f.writelines(json.dumps(e, ensure_ascii=False) + "\n" for e in ents)
    md = [f"# {C['title']}, rebuilt from git", "", f"Generated by `thread.py {NAME} build`; do not edit. Entries marked `~` named no thread and were placed by "
          "the files they touched. Group titles and summaries are a model's (groups.json); everything else is copied from git or the items.", ""]
    for g in groups + [dict(id="ungrouped", title="Ungrouped", summary="")]:
        es = [e for e in ents if e["group"] == g["id"]]
        if es:
            md += [f"## {g['title']} ({es[0]['when'][:10]} to {es[-1]['when'][:10]}, {len(es)} entries)", "", g["summary"], ""]
            md += [row(e) for e in es] + [""]
    open(os.path.join(DIR, "thread.md"), "w").write("\n".join(md))
    print(len(ents), "entries;", sum(e["placed"] == "trailer" for e in ents), "by trailer,", sum(e["placed"] == "files" for e in ents), "by files,",
          sum(e["placed"] == "item" for e in ents), "items;", sum(len(e["commits"]) for e in ents), "commits;",
          sum(e["group"] == "ungrouped" for e in ents), "ungrouped")


def row(e):
    return f"- {e['n']}. {e['when'][5:]} {'~' if e['placed'] == 'files' else ''}**{e['type']}** {e['line'][:170] if e['placed'] != 'note' else e['line'] + ' (' + e['text'] + ')'}" + (f" [{e['other_thread']}]" if e["other_thread"] else "")


def main(a):
    if a[:1] == ["build"]:
        return build()
    ents = [json.loads(l) for l in open(OUT)]
    if a[:1] == ["ls"]:
        groups = json.load(open(os.path.join(DIR, "groups.json")))
        for g in groups:
            es = [e for e in ents if e["group"] == g["id"]]
            if len(a) == 1 and es:
                print(f"{g['id']:<12}{es[0]['when'][5:10]} to {es[-1]['when'][5:10]}  {len(es):>3}  {g['title']}: {g['summary']}")
            elif a[1:] == [g["id"]]:
                print(g["summary"], *map(row, es), sep="\n")
    elif a[:1] == ["show"]:
        print(json.dumps(ents[int(a[1]) - 1], ensure_ascii=False, indent=1))
    elif a[:1] == ["find"]:
        ws = [w.lower() for w in a[1:]]
        print(*[row(e) for e in ents if all(w in json.dumps(e, ensure_ascii=False).lower() for w in ws)], sep="\n")
    elif a[:1] == ["type"]:
        print(*[row(e) for e in ents if e["type"] == a[1]], sep="\n")
    else:
        print(__doc__)


main(sys.argv[2:]) if NAME else print(__doc__)
