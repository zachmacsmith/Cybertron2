"""Flags (WR-5; docs/cybertron2/proposals/thread_flags.md): a line on a thread, from an agent or a check, that whoever works there settles.

Kept as events, one append-only file per agent (docs/cybertron2/flags/<CODE>.jsonl): raise, reply, settle, reject, ask, group. An agent
writes only its own file, so two never conflict, and a flag's state and who owes the next word are worked out from its events. Flags are
read from main as last fetched together with this checkout, so another agent's flag is seen without a merge.

  flag W-n --line "..." [--kind question|looks-like|concern|note] [--tier answer|compare|context] [--evidence "..."] [--about OLDER] [--to NAME] [--group G] [--file PATH]
  reply F "..." [--to NAME] | settle F.. --why "..." [--asked Q-n] | reject F.. --why "..." | group NAME F..
  flags [THREAD | F | --all | --sources]
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import subprocess
import sys
import time

import records as R
import records_agents as A

FLAGS = "docs/cybertron2/flags"
SEEN = os.path.join(R.GITDIR, "records-seen.json")
KINDS = ["question", "looks-like", "overrules", "concern", "note"]
# How seriously to take a flag, and what the agent who meets it is told to do. Only the first blocks closing a thread.
TIERS = {"answer": "answer it before the thread is done; ask Zach only if it is his to choose",
         "compare": "open the older one, compare it with this work, then settle or reject it with a line; do not put it to Zach unless it changes the work",
         "context": "possible background: look when you design here; no reply needed, and never a question for Zach"}
TIER_OF = {"question": "answer", "concern": "answer", "looks-like": "compare", "overrules": "compare", "note": "context"}
LINE = 30                                                     # words: a line that can be read out to Zach as it is
OVER = {"settled", "rejected"}


# ---------------------------------------------------------------------- the events
def events() -> list:
    """Every event on main as last fetched and in this checkout, once each, oldest first."""
    lines = {}
    for text in R.read_tree("origin/main", FLAGS, ".jsonl").values():
        lines.update(dict.fromkeys(text.split("\n")))
    d = os.path.join(R.ROOT, FLAGS)
    for n in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if n.endswith(".jsonl"):
            lines.update(dict.fromkeys(open(os.path.join(d, n), encoding="utf-8").read().split("\n")))
    return sorted((json.loads(x) for x in lines if x.strip()), key=lambda e: (e["at"], e["do"] != "raise"))


def load() -> dict:
    """Every flag as it now stands."""
    out = {}
    for e in events():
        if e["do"] == "raise":
            f = {k: e.get(k, "") for k in ("on", "kind", "line", "evidence", "about", "to", "group", "file", "source", "tier")}
            f["tier"] = f["tier"] or TIER_OF.get(f["kind"], "answer")
            out[e["flag"]] = {**f, "id": e["flag"], "at": e["at"], "by": e["by"], "state": "open", "why": "", "asked": "", "talk": [],
                              "owes": f["to"] or f"whoever is on {f['on']}", "events": 1}
            continue
        f = out.get(e.get("flag"))
        if not f:
            continue
        f["events"] += 1
        if e["do"] == "reply":
            f["talk"].append(e)
            other = f["by"] if e["by"] != f["by"] else next((x["by"] for x in reversed(f["talk"]) if x["by"] != f["by"]), "")
            if f["source"] and other == f["by"]:              # a check cannot answer
                other = ""
            f["owes"] = e.get("to") or other or f["to"] or f"whoever is on {f['on']}"
            if f["state"] in OVER:
                f["state"], f["why"] = "open", ""             # answered again: open again
        elif e["do"] == "group":
            f["group"] = e["group"]
        else:
            f["state"], f["why"], f["asked"] = {"settle": "settled", "reject": "rejected", "ask": "asked of Zach"}[e["do"]], e.get("why", ""), e.get("asked", "")
            f["owes"] = "Zach" if e["do"] == "ask" else ""
    return out


def write(rows):
    me = A.mine() or A.register()
    for r in rows:
        for v in r.values():
            if isinstance(v, str) and A._safe(v) != v:
                raise SystemExit("flag: the repository is public, and the privacy scan stops this text: take out the path, address or link in it")
    p = os.path.join(R.ROOT, FLAGS, f"{me['code']}.jsonl")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    with open(p, "a", encoding="utf-8") as f:
        f.writelines(json.dumps({"at": now, "by": me["code"], **{k: v for k, v in r.items() if v}}, ensure_ascii=False) + "\n" for r in rows)
    R.note("paths", os.path.relpath(p, R.ROOT))


def raised(on, about, flags=None):
    """The flag that already joins these two, whichever way round and whatever became of it: a rejected pair is not raised again."""
    return next((f for f in (flags if flags is not None else load()).values() if about and {f["on"], f["about"]} == {on, about}), None)


def raise_flags(rows, source="") -> list:
    """New flags, those joining a pair already raised left out; their ids."""
    code = (A.mine() or A.register())["code"]
    flags = load()
    n = max([R.num(i)[1] for i in flags if R.num(i)[0] == f"F{code}"] + [0])
    out = []
    for r in rows:
        if len(r["line"].split()) > LINE:
            raise SystemExit(f"flag: a line is under {LINE} words, fit to be read out to Zach; the rest goes in --evidence or --file")
        if r.get("kind", "question") not in KINDS:
            raise SystemExit(f"flag: kind is one of {', '.join(KINDS)}")
        if r.get("tier") and r["tier"] not in TIERS:
            raise SystemExit(f"flag: tier is one of {', '.join(TIERS)}")
        old = raised(r["on"], r.get("about", ""), flags)
        if old:
            print(f"not raised: {r['on']} and {r['about']} are joined by {old['id']} ({old['state']}{': ' + old['why'] if old['why'] else ''})")
            continue
        n += 1
        i = f"F{code}-{n}"
        out.append({"do": "raise", "flag": i, "kind": "question", "source": source, **r})
        flags[i] = {**{k: "" for k in ("about", "group")}, **r, "id": i, "state": "open", "why": ""}
    if out:
        write(out)
        R.note("threads", *{r["on"] for r in out if r["on"][:1] == "W"})
    return [r["flag"] for r in out]


# ---------------------------------------------------------------------- whose they are
def my_threads() -> set:
    """The threads this agent owns or has committed to."""
    me = A.mine()
    if not me:
        return set()
    own = {i for i, it in R.load_items().items() if it.get("kind") == "thread" and str(it.get("owner", "")).split(" ")[0].strip(",(") == me["name"]}
    log = R.git("log", "--all", "--no-merges", "--grep", f"^Agent: {re.escape(me['name'])}$", "--format=%(trailers:key=Thread,valueonly,separator=%x2c)")
    return own | {t for t in re.split(r"[,\s]+", log) if t}


def homes(f, items) -> set:
    """Where a flag shows: the thread or item it is on, and an ask's or a note's own thread."""
    return {f["on"], f["about"]} | (set(R.as_list(items.get(f["on"], {}).get("parent"))) if f["on"][:1] != "W" else set())


def for_me(flags) -> list:
    """The open flags on this agent's threads and those sent to it, its own left out unless the next word is its."""
    me = A.mine()
    if not me or not flags:
        return []
    names, on, items = {me["name"], me["code"]}, my_threads(), R.load_items()
    return [f for f in flags.values() if f["state"] not in OVER and f["owes"] != "Zach"
            and (f["owes"] in names or (on & (homes(f, items) - {f["about"]}) and not f["to"] and (f["by"] != me["code"] or f["source"])))]


def fetch(every=600):
    """Main, if it was last fetched some minutes ago: another agent's flag comes from there."""
    p = os.path.join(R.GITDIR, "FETCH_HEAD")
    if not os.path.exists(p) or time.time() - os.path.getmtime(p) > every:
        try:
            subprocess.run(["git", "fetch", "-q", "origin", "main"], cwd=R.ROOT, capture_output=True, timeout=10)
        except (OSError, subprocess.TimeoutExpired):
            pass


def news():
    """One line after any records command, for flags not yet shown to this agent."""
    fetch()
    mine = for_me(load())
    try:
        seen = json.load(open(SEEN))
    except (OSError, ValueError):
        seen = {}
    new = [f for f in mine if f["tier"] != "context" and seen.get(f["id"], 0) < f["events"]]
    if new:
        on = sorted({f["on"] for f in new}, key=R.num)
        print(f"{len(new)} new flag{'s' if len(new) > 1 else ''} on {', '.join(on[:4])}{' and others' if len(on) > 4 else ''}: records flags", file=sys.stderr)


def shown(fs):
    try:
        seen = json.load(open(SEEN))
    except (OSError, ValueError):
        seen = {}
    seen.update({f["id"]: f["events"] for f in fs})
    json.dump(seen, open(SEEN, "w"))


# ---------------------------------------------------------------------- printing
def who(x) -> str:
    a = A.all_agents().get(x)
    return f"{a['name']} ({x})" if a else x


def one_line(f) -> str:
    frm = f"the {f['source']} check" if f["source"] else who(f["by"])
    talk = f", {len(f['talk'])} repl{'ies' if len(f['talk']) > 1 else 'y'}" if f["talk"] else ""
    st = f"next word: {who(f['owes'])}" if f["state"] == "open" else f["state"] + (f" ({f['asked']})" if f["asked"] else "") + (f": {f['why']}" if f["why"] else "")
    if f["state"] == "open" and f["tier"] == "context" and not f["talk"]:
        st = "no reply needed"
    return f"{f['kind']}: {f['line']} ({f['id']}, from {frm}{talk}; {st})"


def pooled(fs) -> list:
    """One line for each flag, and one for each group of several."""
    groups = {}
    for f in fs:
        groups.setdefault(f["group"] or f["id"], []).append(f)
    out = []
    for g, xs in groups.items():
        out.append("  " + one_line(xs[0]) if len(xs) == 1 else
                   f"  group {g}, {len(xs)} flags on {', '.join(sorted({x['on'] for x in xs}, key=R.num))}: {xs[0]['line']} ({', '.join(x['id'] for x in xs)})")
    return out


def on_thread(t) -> list:
    """The lines a thread opens with."""
    items = R.load_items()
    fs = [f for f in load().values() if t in homes(f, items) and f["state"] not in OVER]
    shown(fs)
    out = []
    for tier, xs in tiered(fs):
        ls = pooled(xs)
        out += [f"  FLAGS {'for' if tier == 'context' else 'to'} {tier}, {len(xs)}: {TIERS[tier]}"] + ["  " + x for x in ls[:4]] + ([f"    ... and {len(ls) - 4} more: records flags {t}"] if len(ls) > 4 else [])
    return out


def tiered(fs) -> list:
    return [(t, xs) for t in TIERS if (xs := [f for f in fs if f["tier"] == t])]


def blocking(t) -> list:
    """The open flags that stop a thread from being marked done: those to answer, not those to compare or for context, nor those now with Zach."""
    return [f["id"] for f in load().values() if f["on"] == t and f["state"] == "open" and f["tier"] == "answer"]


def cmd_flags(x="", everything=False, sources=False) -> int:
    import records_threads as T
    fetch()
    flags = load()
    if x in flags:
        f = flags[x]
        shown([f])
        out = [one_line(f), f"  tier {f['tier']}: {TIERS[f['tier']]}", f"  on {f['on']}: {T.cut(R.title_of(R.load_items().get(f['on'], {'title': 'an agent'})), 100)}"]
        out += [f"  {k}: {f[k]}" for k in ("about", "evidence", "group", "file") if f[k]]
        out += [f"  {e['at'][5:16].replace('T', ' ')} {who(e['by'])}: {e['text']}" for e in f["talk"]]
        return T.cap(out, f"reply {x} \"...\" | settle {x} --why \"...\" | reject {x} --why \"...\"")
    if sources:
        by = {}
        for f in flags.values():
            by.setdefault(f"the {f['source']} check" if f["source"] else who(f["by"]), []).append(f["state"])
        for s, st in sorted(by.items(), key=lambda kv: -len(kv[1])):
            n = {k: st.count(k) for k in ("open", "asked of Zach", "settled", "rejected")}
            print(f"  {s}: {len(st)} raised; " + ", ".join(f"{v} {k}" for k, v in n.items() if v))
        return 0
    items = R.load_items()
    fs = [f for f in flags.values() if x in homes(f, items) | {f["group"], f["to"]}] if x else \
        [f for f in flags.values() if f["state"] not in OVER] if everything else for_me(flags)
    shown(fs)
    live = [f for f in fs if f["state"] not in OVER]
    old = [f for f in fs if f["state"] in OVER]
    head = f"{len(live)} open flag{'' if len(live) == 1 else 's'} " + (f"on {x}" if x else "in all" if everything else "for you")
    return T.cap([head] + [x for t, xs in tiered(live) for x in [f"  {'for' if t == 'context' else 'to'} {t}: {TIERS[t]}"] + pooled(xs)] + (["  settled or rejected:"] + ["  " + one_line(f) for f in old] if old else []),
                 "One in full: flags F-n. Everyone's: --all. What each source raised, and what became of it: --sources")


# ---------------------------------------------------------------------- the verbs
def _ids(xs) -> list:
    """Flag ids, a group's name standing for all its open flags."""
    flags = load()
    out = []
    for x in xs:
        got = [x] if x in flags else [f["id"] for f in flags.values() if f["group"] == x and f["state"] not in OVER]
        if not got:
            raise SystemExit(f"{x}: no such flag or group")
        out += got
    R.note("threads", *{flags[i]["on"] for i in out if flags[i]["on"][:1] == "W"})
    return out


def cmd_flag(a) -> int:
    items, names = R.load_items(), {v for x in A.all_agents().values() for v in (x["name"], x["code"])}
    if a.on not in items and a.on not in names:
        raise SystemExit(f"flag: {a.on} is not a thread, an item or an agent")
    if a.to and a.to not in names:
        raise SystemExit(f"flag: no agent is named {a.to} (records agents)")
    if a.about and a.about not in items:
        raise SystemExit(f"flag: --about {a.about} is not an item")
    ids = raise_flags([{"on": a.on, "kind": a.kind, "line": a.line, "evidence": a.evidence, "about": a.about, "group": a.group, "file": a.file,
                        "tier": a.tier, "to": a.to or (a.on if a.on not in items else "")}], a.source)
    print("\n".join(ids))
    return 0 if ids else 1


def cmd_reply(i, text, to) -> int:
    write([{"do": "reply", "flag": _ids([i])[0], "text": text, "to": to}])
    print(one_line(load()[i]))
    return 0


def cmd_end(do, xs, why, asked="") -> int:
    ids = _ids(xs)
    write([{"do": "ask" if asked else do, "flag": i, "why": why, "asked": asked} for i in ids])
    items = R.load_items()
    for f in (load()[i] for i in ids if do == "settle" and not asked):
        if f["kind"] == "looks-like" and f["on"] in items and f["about"] in items:     # a likeness confirmed is a link; the older one shows it
            R.cmd_link(f["on"], "relates", f["about"], f"{why} ({f['id']})")
        if f["kind"] == "overrules" and f["on"] in items and f["about"] in items:
            import records_overruled
            records_overruled.mark(f["about"], f["on"], f["evidence"].split("): ", 1)[1].split(". Then:")[0] if "holds (part" in f["evidence"] else "")
    return 0


def cmd_group(name, xs) -> int:
    write([{"do": "group", "flag": i, "group": name} for i in _ids(xs)])
    return 0
