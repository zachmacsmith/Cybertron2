"""People: the dead do nothing, a death is told where it happened, and everyone acts where they are."""
from __future__ import annotations

from checks.rules import Break, look, rule


@rule("dead", "the dead do nothing, and die once", "plain fact")
def dead(j):
    at = {}
    look(sum(1 for c in j.changes if c.cause.get("actor")) + len(j.asked))
    for c in j.changes:
        who = c.cause.get("actor")
        if who in at:
            yield Break(c.day + 1, who, f"{c.primitive} by {who}, dead since day {at[who] + 1} ({c.cause.get('verb')}, {c.step})", f"acts: {c.cause.get('verb')}")
        if c.primitive == "die":
            p = c.a["person"]
            if p in at:
                yield Break(c.day + 1, p, f"died of {c.a.get('cause')}, already dead since day {at[p] + 1}", "dies twice")
            at.setdefault(p, c.day)
        elif c.primitive == "born" and c.a.get("mother") in at and at[c.a["mother"]] < c.day:
            yield Break(c.day + 1, c.result, f"born to {c.a['mother']}, dead since day {at[c.a['mother']] + 1}", "born to the dead")
    for q in j.asked:
        if q.who in at and q.day > at[q.who]:
            yield Break(q.day + 1, q.who, f"asked for a {q.kind}, dead since day {at[q.who] + 1}", "asked what to do")


@rule("death told", "every death leaves an event, where it happened", "one event from one happening (principles: news travels by what people sense)")
def death_told(j):
    told = {}
    for e in j.events:
        if e.kind == "death":
            told.setdefault(e.target or e.actor, []).append(e)
    for c in j.changes:
        if c.primitive != "die":
            continue
        look()
        ev = [e for e in told.get(c.a["person"], []) if abs(e.day - c.day) <= 1]
        if not ev:
            yield Break(c.day + 1, c.a["person"], f"died of {c.a.get('cause')} at {c.result or c.place}, and no event says so", f"no event: {c.a.get('cause')}")
        elif c.result and all(e.place != c.result for e in ev):
            yield Break(c.day + 1, c.a["person"], f"died at {c.result}; the event is at {ev[0].place}", "told elsewhere")


@rule("one place", "everyone acts where they are", "only travel moves anything between places (D4-35)")
def one_place(j):
    where = {}                                                                    # learnt from their first act, then from their journeys
    for c in j.changes:
        if c.primitive == "depart":
            where[c.a["person"]] = None
        elif c.primitive == "arrive":
            where[c.a["person"]] = c.place
        who, node = c.cause.get("actor"), c.cause.get("node")
        if not who or not node or c.primitive in ("depart", "arrive", "transit") or c.cause.get("verb") == "travel":
            continue
        look()
        if where.setdefault(who, node) not in (node, None):
            yield Break(c.day + 1, who, f"{c.cause.get('verb')} at {node} while at {where[who]} ({c.primitive}, {c.step})", f"{c.cause.get('verb')}")
            where[who] = node
