"""What the page says against what is so, and what two people are told of one thing: from the wiki alone (W4-6)."""
from __future__ import annotations

import collections
import functools
import re

from checks.journal import WORD
from checks.rules import Break, NotRead, look, rule
from checks.rules.goods import Ledger

GOOD = re.compile(r"(\d+(?:\.\d+)?) ([a-z][a-z' -]*[a-z])")


def _flat(t) -> str:
    return " ".join(str(t).split())


@functools.lru_cache(maxsize=4)
def mornings(j) -> dict:
    """{day: {container: {good: how much}}} as the day's plans are asked for, and {(day, person): the least of each good they held that day}."""
    led, out, least, day = Ledger(j), {}, {}, None
    for c in j.changes:
        if c.day != day and not c.step.endswith("dawn"):                     # the first row after dawn: what was there when they were asked
            day = c.day
            out[day] = {k: {i: q for i, q in g.items() if q > 1e-6} for k, g in led.bal.items() if k.startswith(("hands:", "stock:"))}
            least[day] = {k: dict(g) for k, g in out[day].items()}
        led.apply(c)
        if day is not None:
            for k in (c.a.get("src"), c.a.get("dst"), c.a.get("container")):
                if isinstance(k, str) and k.startswith("hands:"):
                    low = least[day].setdefault(k, {})
                    for i in low:
                        low[i] = min(low[i], led.bal[k].get(i, 0.0))
    return out, least


def _differ(said, so, slack=0.011):
    return sorted((i for i in set(said) | set(so) if abs(said.get(i, 0) - so.get(i, 0)) > max(0.11, slack * abs(so.get(i, 0))) + (0.5 if so.get(i, 0) >= 100 else 0)),
                  key=lambda i: -abs(said.get(i, 0) - so.get(i, 0)))


@rule("carried told", "what a person is told they carry is what they carry", "what is in one's own hands needs no luck (wiki: what people notice)", state="trial")
def carried(j):
    if not j.data:
        raise NotRead("the journal keeps no tables")
    so, _ = mornings(j)
    for q in j.asked:
        if q.kind != "decision" or not q.step.endswith("decide") or q.day not in so:
            continue
        m = re.search(r"You carry: (.*?)(?: \(weight|\.\s*$|\n)", q.message, re.MULTILINE)
        said = {i: float(n) for n, i in GOOD.findall(m.group(1))} if m else {}
        have = so[q.day].get(f"hands:{q.who}", {})
        look()
        bad = _differ(said, have)
        if bad:
            i = bad[0]
            yield Break(q.day + 1, q.who, f"told they carry {said.get(i, 0):g} {i}; they had {have.get(i, 0):.3g}", i)


@rule("store told", "what a household's own store is said to hold is what it holds", "what is in one's own store needs no luck (wiki: what people notice)", state="trial")
def store(j):
    if not j.data:
        raise NotRead("the journal keeps no tables")
    so, _ = mornings(j)
    ids = collections.defaultdict(list)
    for i, (name, _) in j.buildings.items():
        ids[name].append(i)
    for q in j.asked:
        if q.kind != "decision" or not q.step.endswith("decide") or q.day not in so:
            continue
        for name, rest in re.findall(r"^- (?:the )?(.+?)'s store since you last looked: (.*)$", q.message, re.MULTILINE):
            i = (ids.get(name) or ids.get("the " + name) or [])
            if len(i) != 1:
                continue
            have = so[q.day].get(f"stock:{i[0]}", {})
            look()
            said = {g: float(n) for g, n in re.findall(r"([a-z][a-z' -]*?) [+-][\d.]+ \(now ([\d.]+)\)", rest)}
            bad = _differ(said, {g: have.get(g, 0) for g in said})
            if bad:
                g = bad[0]
                yield Break(q.day + 1, q.who, f"told {name} holds {said[g]:g} {g}; it held {have.get(g, 0):.3g}", g)


@rule("hunger told", "a person is told the hunger they are in", "the morning message gives their hunger (wiki: a day)", state="trial")
def hunger(j):
    now, rows, k = {}, j.changes, 0
    said = {"fed": 0, "hungry": -1, "starving": -2}
    first = {}
    for c in rows:
        first.setdefault(c.step, c.seq)
    for q in j.asked:
        if q.kind != "decision" or not q.step.endswith("decide"):
            continue
        end = next((first[s] for s in (q.step, f"d{q.day}.talk.0", f"d{q.day}.work", f"d{q.day}.evening", f"d{q.day}.night") if s in first), None)
        if end is None:
            continue
        while k < len(rows) and rows[k].seq < end:
            if rows[k].primitive == "harm" and "hunger" in rows[k].a:
                now[rows[k].a["person"]] = rows[k].a["hunger"]
            k += 1
        m = re.search(r"^You are (fed|hungry|starving)\b", q.message, re.MULTILINE)
        look(bool(m))
        if m and q.who in now and said[m.group(1)] != max(-2, now[q.who]):
            yield Break(q.day + 1, q.who, f"told they are {m.group(1)}; their hunger stood at {now[q.who]}", m.group(1))


@rule("company told", "two people in one place are each told the other is there", "who is in the village needs no luck (wiki: what people notice)", state="trial")
def company(j):
    at, dead = collections.defaultdict(dict), {n: next(c.day for c in j.changes if c.seq == s) for n, s in j.deaths.items()}
    for q in j.asked:
        if q.kind == "decision" and q.step.endswith("decide"):
            m = re.search(r"^You are at ([A-Z]\w+)\.(?: Here today: (.*?)\.$)?", q.message, re.MULTILINE)
            if m:
                at[q.day][q.who] = (m.group(1), re.sub(r"\([^)]*\)", "", m.group(2) or ""))
    for d, rows in at.items():
        for a, (pa, la) in rows.items():
            for b, (pb, _) in rows.items():
                look(a != b and pa == pb)
                if a != b and pa == pb and not WORD(b).search(la) and not re.search(r"and \d+ others", la):
                    yield Break(d + 1, a, f"at {pa} with {b}, and not told {b} is there", "left out")
            for b, at in dead.items():
                if at < d and re.search(rf"(?<![\w-]){re.escape(b)}(?![\w'’-])", la):
                    yield Break(d + 1, a, f"told {b} is at {pa}; {b} died on day {at + 1}", "the dead")


@rule("private word", "a private word reaches the one it is for, whole, and nobody else", "only that person hears (wiki: talking and trading)", state="trial")
def private(j):
    seen = collections.defaultdict(list)                                     # (day) -> [(who, step, flat message)]
    for q in j.asked:
        seen[q.day].append((q.who, q.kind, _flat(q.message)))
    asked = {(q.who, q.day) for q in j.asked}
    sent = {(q.who, str(t.get("to")), _flat(t.get("text"))[:60]) for q in j.asked for t in (q.reply.get("tell") or []) if isinstance(t, dict)}   # one text to several
    same = collections.Counter((q.who, str(t.get("to")), _flat(t.get("text"))[:60]) for q in j.asked for t in (q.reply.get("tell") or []) if isinstance(t, dict))
    aloud = {(q.who, _flat(t.get("text"))[:60]) for q in j.asked for t in (q.reply.get("say") or []) if isinstance(t, dict)}
    for q in j.asked:
        if "tell" not in q.reply or q.kind not in ("decision", "talk", "evening"):
            continue
        res = j.results(q.who, q.day)
        if "Refused: tell" in res or "Not done: tell" in res:
            continue                                                         # some were not sent, and which is not said
        for k, t in enumerate(q.reply.get("tell") or []):
            if not isinstance(t, dict) or not isinstance(t.get("text"), str) or len(t["text"]) < 40:
                continue
            to, text = str(t.get("to")), _flat(t["text"])
            head, later = text[:60], seen[q.day] + seen.get(q.day + 1, [])
            got = [m for w, _, m in later if w == to and head in m]
            if to in j.people and (to, q.day) in asked and (to, q.day + 1) in asked:
                look()
                if not got:
                    g = "past the third word of one reply" if k >= 3 else f"never heard ({q.kind})"
                    yield Break(q.day + 1, q.who, f"told {to} privately ({q.kind}, word {k + 1} of {len(q.reply['tell'])}): \"{head}...\"; {to} was never shown it", g)
                elif not any(text in m for m in got) and same[(q.who, to, head)] == 1:
                    yield Break(q.day + 1, q.who, f"told {to} privately: \"{head}...\"; {to} was shown part of it", "cut short")
            for w, _, m in later:
                if w not in (to, q.who) and head in m and (q.who, w, head) not in sent and (q.who, head) not in aloud and re.search(rf"\b{re.escape(q.who)}\b[^:]{{0,40}}: {re.escape(head)}", m):
                    yield Break(q.day + 1, w, f"shown what {q.who} told {to} privately: \"{head}...\"", "overheard")
                    break


@rule("memory kept", "what a person wrote to remember comes back to them whole", "the new text replaces the old (wiki: memory and learning)", state="trial")
def memory(j):
    wrote, switched = {}, collections.defaultdict(list)
    for c in j.changes:
        if c.primitive == "set" and c.a["ref"][0] == "person" and c.a["field"] == "model":
            switched[c.a["ref"][1]].append(c.day)
    for q in j.asked:
        if q.kind == "memory" and isinstance(q.reply.get("memory"), str) and q.reply["memory"].strip():
            wrote[q.who] = (q.day, _flat(q.reply["memory"]))
        elif q.kind == "decision" and q.who in wrote:
            day, text = wrote.pop(q.who)
            m = _flat(q.message)
            look()
            if text in m:
                continue
            n = next((k for k in range(len(text), 0, -20) if text[:k] in m), 0)
            new = any(d in (day, day + 1) or day < d <= q.day for d in switched.get(q.who, []))
            yield Break(q.day + 1, q.who, f"wrote {len(text.split())} words on day {day + 1}; " + (f"the first {len(text[:n].split())} came back" if n > 40 else "none of them came back"),
                        "cut short" if n > 40 else "lost when another model took over" if new else "lost")


@rule("no goods in hand", "nobody is refused for want of what they held all day", "an impossible act is refused, with the reason (wiki: a day)", state="trial")
def refused(j):
    if not j.data:
        raise NotRead("the journal keeps no tables")
    _, least = mornings(j)
    for (who, day) in {(q.who, q.day) for q in j.asked if q.kind == "evening"}:
        for g in set(re.findall(r"there is no ([a-z][a-z' -]*?) in your hands", j.results(who, day))):
            look()
            low = least.get(day, {}).get(f"hands:{who}", {}).get(g, 0)
            if low > 0.06:
                yield Break(day + 1, who, f"refused for having no {g} in hand; held at least {low:.3g} all day", g)


WHY_HUNGRY = re.compile(r"^Last night[^\n]*(kept back|keeps[^\n]* for others|(keeps?|held|holds) (it|that|this|the food|some|them)? ?back|not to be eaten)|With no lit fire", re.MULTILINE)


@rule("hungry beside food", "nobody misses a meal beside food of their own house, unless told what kept it back", "the message names the rule (wiki: food, going hungry)", state="trial")
def beside(j):
    if not j.data:
        raise NotRead("the journal keeps no tables")
    items, so = j.data.get("ITEMS") or {}, mornings(j)[0]
    missed = {(c.a["ref"][1], c.day) for c in j.changes if c.primitive == "set" and c.a["ref"][0] == "person" and c.a["field"] == "missed" and c.a["value"]}
    missed -= {(c.a["ref"][1], c.day) for c in j.changes if c.primitive == "set" and c.a.get("field") == "slept_out" and c.a.get("value")}   # no fire there
    eve = {(q.who, q.day): q.message for q in reversed(j.asked) if q.kind == "evening"}
    for q in j.asked:
        if q.kind != "decision" or not q.step.endswith("decide") or (q.who, q.day - 1) not in missed or q.day not in so:
            continue
        there = eve.get((q.who, q.day - 1), "")                          # who came in at nightfall, or was elsewhere, could not eat from it
        home = [(i, n) for i, (n, h) in j.buildings.items() if f"You are at {n} for the evening." in there and h and h == (j.households.get(q.who) or [(0, None)])[-1][1] and f"{n} this morning" in q.message]
        for i, n in home:
            look()
            lit = re.search(re.escape(n) + r" this morning:[^\n]*the fire lit last night", q.message)
            value = {g: float(x.get("food") or 0) if lit or not x.get("cook") else float(x.get("raw") or 0) for g, x in items.items()}
            food = {g: amt for g, amt in so[q.day].get(f"stock:{i}", {}).items() if value.get(g)}
            worth = sum(amt * value[g] for g, amt in food.items())
            if worth > 2 and not WHY_HUNGRY.search(q.message):
                top = sorted(food, key=lambda g: -food[g] * value[g])[:3]
                yield Break(q.day, q.who, f"missed a meal at {n}, which held {worth:.1f} meals in the morning ({', '.join(f'{food[g]:.1f} {g}' for g in top)}); no reason given", "told there was not enough" if "not enough for everyone" in q.message else "told there was nothing more")


@rule("gift told", "one who is given goods is told of it, and by whom", "two people told of one event are told the same (first principles)", state="trial")
def gift(j):
    said = collections.defaultdict(str)
    for q in j.asked:
        said[(q.who, q.day)] += q.message
    for c in j.changes:
        if c.primitive == "transfer" and c.cause.get("verb") == "give" and str(c.a["src"]).startswith("hands:") and str(c.a["dst"]).startswith("hands:"):
            a, b = c.cause.get("actor"), c.a["dst"][6:]
            if a == b or (c.a["qty"] or 0) < 0.1 or (b, c.day) not in said or (b, c.day + 1) not in said:
                continue
            look()
            text = said[(b, c.day)] + said[(b, c.day + 1)]
            if not re.search(rf"\b{re.escape(str(a))} (gave|handed|has given|left|put)\b[^\n]*{re.escape(c.a['item'])}", text):
                yield Break(c.day + 1, b, f"{a} gave {b} {c.a['qty']:g} {c.a['item']} ({c.step}); {b}'s messages do not say so", c.step.split(".")[1])


@rule("debt told", "both sides of an open agreement are shown it every morning", "shown each morning to those who made it (wiki: talking and trading)", state="trial")
def debt(j):
    start, end, who = {}, {}, {}
    for c in j.changes:
        if c.primitive == "agree" and c.a["rec"].get("status") != "done":
            start[c.result], who[c.result] = c.day, c.a["rec"].get("made_by") or []
        elif c.primitive == "close_agreement":
            end[c.a["agreement"]] = c.day
    for q in j.asked:
        if q.kind != "decision" or not q.step.endswith("decide"):
            continue
        for a, d in start.items():
            if q.who in who[a]:
                look(d < q.day <= end.get(a, 10**9))
                shown = re.search(rf"\b{a}\b", q.message)
                if d < q.day <= end.get(a, 10**9) and not shown:
                    yield Break(q.day + 1, q.who, f"agreement {a}, made on day {d + 1} and open, is not shown", "not shown")


@rule("trade", "a bargain's two sides change hands together", "whatever is due at once changes hands on both sides, or nothing does (wiki)", state="trial")
def trade(j):
    moved = collections.defaultdict(float)
    for c in j.changes:
        if c.primitive == "transfer":
            moved[(c.step, c.cause.get("actor"), c.a["item"])] += c.a["qty"]
    for c in j.changes:
        if c.primitive == "agree":
            for leg in c.a["rec"].get("legs") or []:
                if (leg.get("when") or {}).get("now") and leg.get("item") in (j.data.get("ITEMS") or {}):
                    look()
                    got = moved.get((c.step, c.cause.get("actor"), leg["item"]), 0)
                    if got < leg["qty"] * 0.98 - 0.01:
                        yield Break(c.day + 1, c.cause.get("actor"), f"{c.result}: {leg['from']} was to hand {leg['to']} {leg['qty']:g} {leg['item']}; {got:g} moved", "one-sided")
