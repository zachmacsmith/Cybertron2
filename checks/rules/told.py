"""What people read: no name only the engine uses, no other household's business, no rule held twice."""
from __future__ import annotations

import re

from checks.rules import Break, NotRead, look, rule
from checks.rules.asked import _at

INNER = re.compile(r"\b(?:set|remains|hands|stock|building|parcel|pile|person|herd|road):[\w-]+|\b[A-Z][a-z]+_\d+\b")
AGAINST = re.compile(r"Against the household's rule \d+[^:\n]*: ([A-Z][a-z]+)\b")


@rule("inner names", "nothing a person reads carries a name only the engine uses", "what people read is in the world's terms (D4-126)")
def inner(j):
    if not j.asked:
        raise NotRead("no messages in it")
    ids = {i for i, (name, _) in j.buildings.items() if "_" in i or re.fullmatch(r"b\d+", i)}
    word = re.compile(r"\b(" + "|".join(sorted(map(re.escape, ids), key=len, reverse=True)) + r")\b") if ids else None
    for q in j.asked:
        look()
        m = (word.search(q.message) if word else None) or INNER.search(q.message)
        if m:
            line = q.message[q.message.rfind("\n", 0, m.start()) + 1:][:110].split("\n")[0]
            yield Break(q.day + 1, q.who, f"read {m.group(0)!r}: {line}", "a building's" if word and word.fullmatch(m.group(0)) else m.group(0).split(":")[0] if ":" in m.group(0) else "a parcel's")


@rule("others' rules", "a breach of a household's rule is shown only to its members", "a household's book is its own (the book, u6)")
def others(j):
    if not j.asked:
        raise NotRead("no messages in it")
    last = {c.day: c.seq for c in j.changes}
    for q in j.asked:
        for n in AGAINST.findall(q.message):
            look()
            seq = last.get(q.day, 0)
            a, b = _at(j.households.get(n), seq), _at(j.households.get(q.who), seq)
            if a and b and a != b:
                yield Break(q.day + 1, q.who, f"({b}) was shown a breach by {n} ({a})", "another household's breach")


@rule("held twice", "a book holds no rule twice", "a plan given again replaces the one before (prompt.py, the talk)")
def twice(j):
    had = {}
    for c in j.changes:
        if c.primitive != "book" or not isinstance(c.a.get("value"), dict):
            continue
        look()
        words = [str(r.get("words") or "").strip().lower() for r in c.a["value"].get("rules") or [] if isinstance(r, dict)]
        dup = {w for w in words if w and words.count(w) > 1}
        for w in dup - had.get(c.a["key"], set()):
            yield Break(c.day + 1, str(c.a["key"]).split(":")[-1], f"holds twice: {w[:90]!r} ({c.step})", "a rule twice")
        had[c.a["key"]] = had.get(c.a["key"], set()) | dup
