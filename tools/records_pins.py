"""What Zach wants in an engine version, pinned to it (DR-10, DR-11; WR-5; docs/cybertron2/proposals/version_lists.md). A pin is a row on a record there is already: the list
of a version is worked out from them, and so is how far each is. Planned versions are an order of names, and one gets its number when it is released.

  pin ID.. --for next|after|later|NAME --want fix|redesign|new --said "his words"   pins; if it is pinned already, moves it (then --why)
  pin --new "title" --parent W-n --for .. --want .. --said ".."                     opens it as a thing put off, and pins it
  pin drop ID.. --said ".." --why ".."       no longer wanted; the record stays as it is
  pin suggest ID.. --for .. --want .. --why ".."   an agent's: kept apart and never counted, until Zach says yes
  version                                    the planned versions, in order
  version NAME|next|after|later [--design]   its list; --design: only what still needs designing
  version new NAME --after NAME --about ".." [--takes fix,redesign]   one more, anywhere in the order
  version release NAME --number 0.2.0 [--move-open-to after --said ".."]"""
from __future__ import annotations

import json
import os
import re

import records as R
import records_register as G
import records_threads as T

STORE = os.path.join(R.C2, "planned_versions.json")            # not in engine_versions/: that folder is code's, by pull request, and starts the release job
CAN = ("bug", "deferred", "thread", "offer")
WANTS = ["fix", "redesign", "new"]
STAGES = ["wish", "designing", "designed", "building", "in"]
CLOSED = "closed, nothing changed"
LATER, DROPPED = "later", "dropped"
TAKEN = {"next", "after", "new", "release", LATER, DROPPED}
LINE = "next"                                                  # the line of changes the planned versions are made from; the other, frozen, only gets fixes
COLD = 14                                                      # days with no commit before code begun is said to lie still


# ---------------------------------------------------------------------- the versions
def planned() -> list:
    return json.load(open(STORE, encoding="utf-8")) if os.path.exists(STORE) else []


def _keep(vs) -> None:
    with open(STORE, "w", encoding="utf-8") as f:
        f.write(json.dumps(vs, ensure_ascii=False, indent=1) + "\n")
    R.note("paths", os.path.relpath(STORE, R.ROOT))


def ahead(vs) -> list:
    return [v for v in vs if not v.get("number")]


def find(word, vs) -> str:
    """The name of the version he means. next and after are worked out now, and stored as names."""
    if word == LATER:
        return LATER
    left = ahead(vs)
    if word in ("next", "after"):
        k = word == "after"
        if len(left) <= k:
            raise SystemExit(f"pin: no version is planned {'after the next' if k else 'next'}: version new NAME --about \"...\"")
        return left[k]["name"]
    if word in [v["name"] for v in left]:
        return word
    raise SystemExit(f"pin: {word} is {'released' if word in [v['name'] for v in vs] else 'no planned version'}. Planned: {', '.join(v['name'] for v in left) or 'none'}; or next, after, later")


def called(name, vs) -> str:
    left = [v["name"] for v in ahead(vs)]
    k = left.index(name) if name in left else 9
    return name + {0: ", the next version", 1: ", the one after the next"}.get(k, ", with no version yet" if name == LATER else "")


# ---------------------------------------------------------------------- the pins
def rows(it) -> list:
    return G.as_rows(it.get("pins"))


def held(it) -> dict:
    """The pin that holds: the last, unless it was dropped."""
    r = rows(it)
    return r[-1] if r and r[-1]["version"] != DROPPED else {}


def moves(it) -> int:
    r = [x["version"] for x in rows(it)]
    return sum(a != b and DROPPED not in (a, b) for a, b in zip(r, r[1:]))


class Look:
    """What is needed to say how far each is, read once."""
    def __init__(self, items=None):
        self.items = items or R.load_items()
        self.under, self.change, self._code, self._docs = {}, {}, None, None
        for i, it in self.items.items():
            for p in R.as_list(it.get("parent")) + (R.as_list(it.get("decides")) if it["kind"] == "decision" else []):
                self.under.setdefault(p, []).append(i)
            if it["kind"] == "change" and it.get("line") == LINE:
                for b in {*R.as_list(it.get("fixes")), *R.as_list(it.get("fulfils"))}:
                    self.change.setdefault(b, []).append(i)

    def code(self) -> dict:
        """{id: the day of the last commit of code main lacks that says, in its subject or trailers, it is for it}."""
        if self._code is None:
            import records_now as N
            c, at = T.db(), {}
            for when, commits in c.execute("select e.at, e.commits from entries e where e.on_main=0 and e.placed!='item' and exists (select 1 from files f where f.entry=e.id and ("
                                           + " or ".join(f"f.path like '{p}%'" for p in N.CODE) + "))"):
                at.update(dict.fromkeys(json.loads(commits), when))
            self._code = {}
            for rec in R.git("log", "--all", "--no-merges", "--format=%x1e%H%x1f%s%x1f%(trailers)", "--not", "origin/main").split("\x1e")[1:]:
                h, subject, tail = rec.split("\x1f")
                if h[:8] in at:
                    for i in set(T.ID.findall(f"{subject} {tail}")):
                        self._code[i] = max(self._code.get(i, ""), at[h[:8]])
        return self._code

    def proposals(self, i) -> list:
        """The states of the proposals that are its own: it names the file, or the file's head names it. One that only mentions it is not its design."""
        if self._docs is None:
            self._docs = [(os.path.basename(p), str(d.get("state") or ""), d["body"][:1200]) for p, d in R.load_docs().items() if d["kind"] == "proposal"]
        own = f"{self.items[i].get('title', '')} {self.items[i].get('body', '')}"
        return [s for n, s, head in self._docs if re.search(r"(?<![\w-])" + re.escape(n), own) or i in T.ID.findall(head)]

    def pieces(self, i, seen=None) -> list:
        """What comes along with it: what is open under it, or was built for it, unless it has a pin of its own."""
        out, seen = [], seen if seen is not None else {i}
        for x in self.under.get(i, []):
            it = self.items[x]
            if x in seen or it["kind"] not in CAN or rows(it):
                continue
            seen.add(x)
            if not over(it) or x in self.change:
                out.append(x)
            out += self.pieces(x, seen)
        return out

    def alone(self, i) -> str:
        """How far one record is by itself."""
        it, pin = self.items[i], held(self.items[i])
        if i in self.change:                                  # its entry is on main at once; the code it tells of may still be on a branch
            return "building" if self.code().get(i, "")[:10] >= max(str(self.items[c].get("created") or "") for c in self.change[i]) else "in"
        if over(it):
            return CLOSED
        if i in self.code():
            return "building"
        since = next((r["on"] for r in rows(it) if r.get("want") == "redesign"), "") if pin.get("want") == "redesign" else ""
        if any(self.items[d]["kind"] == "decision" and self.items[d].get("state") != "replaced" and str(self.items[d].get("created") or "") >= since for d in self.under.get(i, [])):
            return "designed"                                 # for a redesign, only what was decided since it was wanted: the old design has its decisions too
        states = self.proposals(i)
        if not since and any(re.match(r"(partly )?accepted|built|retrospective, accepted", s) for s in states):
            return "designed"
        return "designing" if any(re.match(r"discussion|draft|exploration", s) for s in states) else "wish"

    def stage(self, i) -> tuple:
        """(how far it is, a note). A cluster is in only when all of it is."""
        own, parts = self.alone(i), self.pieces(i)
        day = self.code().get(i, "") if own == "building" else ""
        note = [f"no commit for {T.days(day)} days"] if day and T.days(day) > COLD else []
        if parts:
            n = sum(self.alone(x) == "in" for x in parts)
            note.insert(0, f"{n} of {len(parts)} under it in")
            own = "in" if n == len(parts) and own in ("in", CLOSED) else "building" if n or own == "in" else own
        return own, "; ".join(note)


def over(it) -> bool:
    """Closed; but an offer that was taken up is not done with."""
    return R.is_closed(it) and it.get("state") != "accepted"


def on(name, items) -> list:
    return [i for i, it in items.items() if held(it).get("version") == name]


def wanted(i, items) -> str:
    """For its own page: the version it is wanted in, by its own pin or by what it sits under."""
    todo, seen = [i], set()
    while todo:
        x = todo.pop(0)
        if x in seen or x not in items:
            continue
        seen.add(x)
        p = held(items[x])
        if p:
            n = moves(items[x])
            return ("wanted later, in no version yet" if p["version"] == LATER else f"wanted in {called(p['version'], planned())}") + {"fix": ", as a fix", "redesign": ", as a redesign", "new": ", as something new"}[p["want"]] \
                + (f", with {R.short_title(items[x])[:60]} ({x})" if x != i else "") + (f"; moved {n} time{'s' * (n > 1)}" if n else "")
        if rows(items[x]):                                    # dropped: what it sits under no longer speaks for it
            return ""
        todo += R.as_list(items[x].get("parent"))
    return ""


def problems(items) -> list:
    """For `records check`."""
    known = {v["name"] for v in planned()} | {LATER, DROPPED}
    return [f"{i}: pinned to {r.get('version')}, which is no planned version" for i, it in items.items() for r in rows(it) + G.as_rows(it.get("suggested")) if r.get("version") not in known]


# ---------------------------------------------------------------------- pinning
def _write(it) -> None:
    R.write_item(it)
    R.note("threads", *([it["id"]] if it["kind"] == "thread" else R.as_list(it.get("parent"))[:1]))


def _row(version, want, said, why) -> dict:
    return {k: v for k, v in (("version", version), ("want", want), ("said", said), ("why", why), ("on", str(R.TODAY)), ("by", R.agent_name())) if v}


def cmd_pin(a) -> int:
    verb, ids = (a.ids[0], a.ids[1:]) if a.ids and a.ids[0] in ("drop", "suggest") else ("pin", a.ids)
    items, vs = R.load_items(), planned()
    if verb == "suggest":
        if not a.why:
            raise SystemExit("pin: a suggestion says why (--why)")
    elif not a.said:
        raise SystemExit("pin: only Zach's word pins, moves or drops: give it (--said \"his words\"). Without it: pin suggest")
    to = "" if verb == "drop" else find(a.to, vs) if a.to else ""
    if verb != "drop" and not to:
        raise SystemExit("pin: say for which version: --for next, after, later or its name")
    if not ids and not a.new:
        raise SystemExit("pin: name what to pin, or --new \"title\" for a wish with no record")
    for i in ids:                                             # all are looked at before any is written
        it = items.get(i)
        if not it:
            raise SystemExit(f"{i}: not found")
        if it["kind"] not in CAN:
            raise SystemExit(f"{i} is a {it['kind']}: a bug, a thing put off, a thread or an offer can be pinned")
        if verb == "drop" and not (held(it) or it.get("suggested")):
            raise SystemExit(f"{i} is not pinned")
        if verb == "drop" and not a.why:
            raise SystemExit("pin: dropping it needs the reason too (--why)")
        if verb != "drop" and over(it):
            raise SystemExit(f"{i} is closed: open it again first, or pin what is left of it as new")
        if verb != "drop" and not (a.want or held(it).get("want") or it["kind"] == "bug"):
            raise SystemExit(f"{i}: --want fix, redesign or new")
        if verb == "pin" and held(it) and held(it)["version"] != to and not a.why:
            raise SystemExit(f"{i} is pinned to {held(it)['version']}: moving it needs the reason (--why)")
    if a.new:
        if verb != "pin" or not a.want:
            raise SystemExit("pin: --new goes with --want and Zach's words, not with drop or suggest")
        ids = [*ids, R.cmd_new("L", a.new, "", a.parent, "", [])]
        items = R.load_items()
    for i in ids:
        it, was = items[i], held(items[i])
        want = a.want or was.get("want") or ("fix" if it["kind"] == "bug" else "")
        name = f"{T.cut(R.title_of(it), 90)} ({i})"
        if verb == "suggest":
            it["suggested"] = [*G.as_rows(it.get("suggested")), _row(to, want, "", a.why)]
            print(f"{name}: suggested for {called(to, vs)}; not on the list until Zach says so")
        elif verb == "drop":
            if was:
                it["pins"] = [*rows(it), _row(DROPPED, was["want"], a.said, a.why)]
            it.pop("suggested", None)
            print(f"{name}: no longer wanted in {was['version']}" if was else f"{name}: the suggestion is dropped")
        else:
            if was.get("version") == to and was.get("want") == want:
                print(f"{name}: is pinned to {called(to, vs)} already")
                continue
            it["pins"] = [*rows(it), _row(to, want, a.said, a.why)]
            it.pop("suggested", None)
            n = moves(it)
            print(f"{name}: " + (f"moved from {was['version']} to" if was and was["version"] != to else "pinned to") + f" {called(to, vs)}" + (f". Moved {n} times now: is it still wanted?" if n > 1 else ""))
        _write(it)
    goal = next((v for v in vs if v["name"] == to), {})
    if goal and verb != "drop":
        print(f"  {to} is for: {goal['about']}")
        out = [i for i in ids if (G.as_rows(items[i].get("suggested" if verb == "suggest" else "pins")) or [{}])[-1].get("want") not in goal.get("takes", WANTS)]
        if out:
            print(f"  ! It takes only {' and '.join(goal['takes'])}, and {', '.join(out)} is something else. Tell Zach; to move it: pin {out[0]} --for after")
    R.render()
    return 0


# ---------------------------------------------------------------------- reading
def _count(ids, look) -> str:
    n = {}
    for i in ids:
        s = look.stage(i)[0]
        n[s] = n.get(s, 0) + 1
    return ", ".join(f"{n[s]} {s}" for s in [*STAGES, CLOSED] if s in n) or "nothing pinned"


def cmd_versions() -> int:
    vs, look = planned(), Look()
    if not vs:
        print("no version is planned: version new NAME --about \"what it is for\"")
        return 0
    out = []
    for v in vs:
        if v.get("number"):
            out.append(f"{v['name']}: released as {v['number']}, {v['on']}")
            continue
        out.append(f"{called(v['name'], vs)}" + (f" ({v['expected']} expected)" if v.get("expected") else "") + f": {v['about']}\n    {_count(on(v['name'], look.items), look)}")
    out.append(f"later, with no version yet: {_count(on(LATER, look.items), look)}")
    tips = sum(bool(it.get("suggested")) for it in look.items.values())
    return T.cap(out + ([f"{tips} suggested by agents, not counted"] if tips else []), "One: version NAME, or version NAME --design")


def line(i, look) -> str:
    it = look.items[i]
    s, note = look.stage(i)
    s = "not begun" if s == "wish" and held(it)["want"] == "fix" else s
    n = moves(it)
    return f"- {T.cut(R.title_of(it), 120)} ({i}): {s}" + (f"; {note}" if note else "") + (f"; moved {n} time{'s' * (n > 1)}{': still wanted?' if n > 1 else ''}" if n else "")


def cmd_version(name, design=False) -> int:
    vs, look = planned(), Look()
    if name not in [v["name"] for v in vs]:
        name = find(name, vs)
    v = next((x for x in vs if x["name"] == name), {})
    ids = on(name, look.items)
    if design:                                                # a fix needs none
        ids = [i for i in ids if held(look.items[i])["want"] != "fix" and look.stage(i)[0] in ("wish", "designing")]
    out = [f"{called(name, vs)}" + (f", released as {v['number']}" if v.get("number") else "") + (f": {v['about']}" if v.get("about") else ""), f"{_count(ids, look)}" + (" (still to design)" if design else "")]
    for w in WANTS:
        mine = sorted((i for i in ids if held(look.items[i])["want"] == w), key=lambda i: ([*STAGES, CLOSED].index(look.stage(i)[0]), R.num(i)))
        if mine:
            out += ["", {"fix": "To fix", "redesign": "To redesign", "new": "New"}[w] + f" ({len(mine)}):"] + [line(i, look) for i in mine]
    tips = [] if design else [(i, r) for i, it in look.items.items() for r in G.as_rows(it.get("suggested"))[-1:] if r["version"] == name]
    if tips:
        out += ["", f"Suggested by agents, waiting for Zach's yes ({len(tips)}):"] + [f"- {T.cut(R.title_of(look.items[i]), 110)} ({i}), {r['want']}: {r['why']}" for i, r in tips]
    return T.cap(out, "One: open ID. To move it: pin ID --for after --said \"...\" --why \"...\"", 1500)


# ---------------------------------------------------------------------- a version made, and released
def cmd_new(name, after, about, expected, takes) -> int:
    vs = planned()
    if not re.fullmatch(r"[a-z][a-z0-9-]{1,30}", name) or name in TAKEN or name in [v["name"] for v in vs]:
        raise SystemExit("version: a new, short name of small letters and hyphens, and none of: " + ", ".join(sorted(TAKEN)))
    if not about:
        raise SystemExit("version: say in one sentence what it is for (--about)")
    takes = R.as_list(takes)
    if set(takes) - set(WANTS):
        raise SystemExit(f"version: --takes is some of {', '.join(WANTS)}; left out, it takes all")
    at = len(vs)
    if after:
        if after not in [v["name"] for v in vs]:
            after = find(after, vs)
        at = [v["name"] for v in vs].index(after) + 1
    if at < len(vs) and vs[at].get("number"):
        raise SystemExit(f"version: {vs[at]['name']} is released, so nothing can come before it")
    vs.insert(at, {k: x for k, x in (("name", name), ("about", about), ("expected", expected), ("takes", takes)) if x})
    _keep(vs)
    print("In order: " + ", ".join(v["name"] for v in ahead(vs)) + ", later. Nothing pinned has moved")
    return 0


def cmd_release(name, number, to, said) -> int:
    vs, look = planned(), Look()
    left = ahead(vs)
    if not left or find(name, vs) != left[0]["name"]:
        raise SystemExit(f"version: {left[0]['name'] if left else 'none'} is the next one: only that can be released")
    v = left[0]
    known = sorted({*G.versions(look.items), *(x["number"] for x in vs if x.get("number"))}, key=G.order)
    if not re.fullmatch(r"\d+\.\d+\.\d+", number) or any(G.order(number) <= G.order(x) for x in known):
        raise SystemExit(f"version: --number is a new one, above {known[-1] if known else '0.0.0'} (DE-6: a change in how hard a world is starts a new 0.x)")
    open_ = [i for i in on(v["name"], look.items) if look.stage(i)[0] != "in"]
    if open_ and not to:
        print(f"{v['name']} is not released: {len(open_)} pinned to it are not in. Each is built, moved or dropped first:")
        print("\n".join(line(i, look) for i in open_))
        print(f"All at once: version release {v['name']} --number {number} --move-open-to after --said \"his words\"")
        return 1
    if open_:
        if not said:
            raise SystemExit("version: moving them is Zach's word: --said \"...\"")
        goal = find(to, vs)
        if goal == v["name"]:
            raise SystemExit(f"version: {to} is the one being released; say after, later or a name")
        for i in open_:
            it = look.items[i]
            it["pins"] = [*rows(it), _row(goal, held(it)["want"], said, f"not in {v['name']} when it was released")]
            _write(it)
        print(f"{len(open_)} moved to {goal}: " + ", ".join(open_))
    rest = [x["name"] for x in left[1:]] + [LATER]
    for it in look.items.values():                            # a suggestion for it is one for the version that follows
        tips = G.as_rows(it.get("suggested"))
        if any(r["version"] == v["name"] for r in tips):
            it["suggested"] = [{**r, "version": rest[0]} if r["version"] == v["name"] else r for r in tips]
            _write(it)
    v.update(number=number, on=str(R.TODAY))
    _keep(vs)
    made = [c for c in G.changes_of(look.items).values() if c.get("line") == LINE and not c.get("version")]
    G.change_release(number, LINE)
    if not made:
        print(f"! No change is logged for it, so its changelog is empty. Log what was done (change new ... --line {LINE}), then: change release {number} --line {LINE}")
    print(f"{v['name']} is {number}. Its file in the registry: python3 tools/engine_versions.py release {number} --commit <sha>, by a pull request (docs/cybertron2/engine_versions/README.md)")
    return 0


# ---------------------------------------------------------------------- the command line
def add_parsers(sub):
    s = sub.add_parser("pin", help="what Zach wants in an engine version: pin, move, drop, suggest")
    s.add_argument("ids", nargs="*", help="records; or drop ID.., suggest ID..")
    s.add_argument("--for", dest="to", default="", help="next, after, later or a planned version's name")
    s.add_argument("--want", default="", choices=["", *WANTS])
    for f in ("said", "why", "new", "parent"):
        s.add_argument("--" + f, default="")
    s = sub.add_parser("version", help="the planned engine versions and what is wanted in each")
    s.add_argument("name", nargs="*", help="a version; or new NAME, release NAME")
    s.add_argument("--design", action="store_true", help="only what still needs designing")
    for f in ("after", "about", "expected", "takes", "number", "move-open-to", "said"):
        s.add_argument("--" + f, default="")


def run(a) -> int:
    if a.cmd == "pin":
        return cmd_pin(a)
    if not a.name:
        return cmd_versions()
    if a.name[0] in ("new", "release"):
        if len(a.name) != 2:
            raise SystemExit(f"version: {a.name[0]} NAME")
        return cmd_new(a.name[1], a.after, a.about, a.expected, a.takes) if a.name[0] == "new" else cmd_release(a.name[1], a.number, a.move_open_to, a.said)
    return cmd_version(a.name[0], a.design)
