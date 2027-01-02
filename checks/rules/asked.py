"""What a person asks for is done, or they are told why not (D4-126)."""
from __future__ import annotations

import re

from checks.journal import WORD, names
from checks.rules import Break, NotRead, look, rule

MEANT = re.compile(r"You mean to sleep[^.]*\.")                                   # the plan repeated back, no reason
NO_BED = re.compile(r"\b(no bed|no free bed|beds? (was|were|is|are)|every bed|no room|on the floor|would not let|barred|could not (sleep|lie))\b", re.IGNORECASE)


def _at(hist, seq):
    return next((h for s, h in reversed(hist or []) if s <= seq), None)


def need_answers(j):
    if not any(q.kind in ("decision", "evening") and j.results(q.who, q.day) for q in j.asked):
        raise NotRead("no message in it tells people what came of their day")


@rule("bed asked", "one who chose where to sleep and slept outdoors is told why", "D4-126; a member with no bed has the home's floor (D2-165)")
def bed(j):
    need_answers(j)
    want = {}
    for q in j.asked:
        for a in q.reply.get("actions") or []:
            if isinstance(a, dict) and a.get("do") == "sleep" and isinstance(a.get("at"), str):
                want[(q.who, q.day)] = a["at"].strip()
    house = {}
    for i, (name, hh) in j.buildings.items():
        house[str(name).lower()] = house[i.lower()] = hh
    for c in j.changes:
        if c.primitive != "set" or c.a.get("field") != "slept_out" or not c.a.get("value"):
            continue
        who = c.a["ref"][1]
        place = want.get((who, c.day))
        if not place or place.lower() not in house:
            continue
        look()
        told = MEANT.sub("", j.results(who, c.day))
        if not told or NO_BED.search(told):
            continue
        own = house[place.lower()] is not None and house[place.lower()] == _at(j.households.get(who), c.seq)
        yield Break(c.day + 1, who, f"chose {place}, slept outdoors, and was not told why", "their own home" if own else "another's house")


AS = {"weir": "|build: ", "net": "|gather: .*net"}                            # what a refusal calls the act, where not by its own name


@rule("company asked", "one who names a companion for an act has them, or is told", "D4-126")
def company(j):
    need_answers(j)
    for (who, day), acts in j.plans.items():
        told = None
        for a in acts:
            by = [n for n in names(a.get("with")) if n in j.people and n != who]
            if not by:
                continue
            if told is None:
                told = j.results(who, day)
            look()
            do = str(a.get("do"))
            if not told or re.search(r"(Refused|Not done): (" + re.escape(do.split()[0]) + AS.get(do, "") + ")", told):
                continue
            if not any(WORD(n).search(told) for n in by):
                yield Break(day + 1, who, f"asked to {do} with {', '.join(by)}; nothing told them what came of the company", do)
                break
