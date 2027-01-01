"""Bodies, births, hunger and houses: written from the wiki's pages alone, by readers who had not seen the engine (W4-6)."""
from __future__ import annotations

import collections

from checks.rules import Break, NotRead, look, rule


def _sets(j, kind, *fields):
    return [c for c in j.changes if c.primitive == "set" and c.a["ref"][0] == kind and c.a.get("field") in fields]


def born_on(j) -> dict:
    out = {n: a["born"] for n, a in (j.spec.get("agents") or {}).items() if isinstance(a.get("born"), (int, float))}
    out.update({c.result: c.day for c in j.changes if c.primitive == "born"})
    return out


@rule("age", "everyone comes to each stage of life at the same age", "a stage is an age (wiki: families)", state="trial")
def age(j):
    born, at = born_on(j), collections.defaultdict(list)
    for c in _sets(j, "person", "stage"):
        if c.a["ref"][1] in born:
            at[c.a["value"]].append((c.day - born[c.a["ref"][1]], c))
    for stage, rows in at.items():
        usual = collections.Counter(a for a, _ in rows).most_common(1)[0][0]
        for a, c in rows:
            look()
            if abs(a - usual) > 1:
                yield Break(c.day + 1, c.a["ref"][1], f"became {stage} at {a} days; others at {usual}", stage)


@rule("birth", "a child is born to a living mother who conceived it, the full time before, and not too soon after her last",
      "pregnancy has a length and a rest after it (wiki: families)", state="trial")
def birth(j):
    life = j.data.get("LIFE")
    if not life:
        raise NotRead("the journal keeps no life table")
    k = float(j.spec.get("lifespan") or life["lifespan"]) / float(life["lifespan"])
    term, due, last, dead = round(life["pregnancy"]["days"] * k), {}, {}, j.deaths
    started = {n for n, a in (j.spec.get("agents") or {}).items() if a.get("pregnant") is not None}
    for c in j.changes:
        if c.primitive == "set" and c.a.get("field") == "pregnant" and c.a["ref"][0] == "person" and c.a.get("value") is not None:
            due[c.a["ref"][1]] = c.day
        elif c.primitive == "born":
            m = c.a["mother"]
            look()
            if dead.get(m, c.seq) < c.seq:
                yield Break(c.day + 1, m, f"bore {c.result} after her death", "a dead mother")
            if m not in due and m not in started:
                yield Break(c.day + 1, m, f"bore {c.result}, having conceived no child", "no conception")
            elif m in due and abs(c.day - due[m] - term) > 1:
                yield Break(c.day + 1, m, f"bore {c.result} {c.day - due[m]} days after conceiving; a term is {term}", "term")
            if m in last and 0 < c.day - last[m] < term:
                yield Break(c.day + 1, m, f"bore two children {c.day - last[m]} days apart", "too soon")
            last[m] = c.day
            due.pop(m, None)


@rule("hunger count", "the run of missed meals goes up by one or back to nothing", "wiki: food, going hungry", state="trial")
def hunger_count(j):
    now = {}
    for c in _sets(j, "person", "missed"):
        who, v = c.a["ref"][1], c.a["value"] or 0
        look()
        if who in now and v not in (0, now[who], now[who] + 1):
            yield Break(c.day + 1, who, f"missed meals went from {now[who]} to {v}", "a jump")
        now[who] = v


@rule("cause of death", "nobody dies of what they were not exposed to", "wiki: illness, injury and death", state="trial")
def cause(j):
    born, missed, bore = born_on(j), {}, {}
    stage = {n: a.get("stage") for n, a in (j.spec.get("agents") or {}).items()}
    for c in j.changes:
        if c.primitive == "set" and c.a["ref"][0] == "person":
            if c.a["field"] == "missed":
                missed[c.a["ref"][1]] = c.a["value"] or 0
            elif c.a["field"] == "stage":
                stage[c.a["ref"][1]] = c.a["value"]
        elif c.primitive == "born":
            bore[c.a["mother"]] = bore[c.result] = c.day
        elif c.primitive == "die":
            who, why = c.a["person"], str(c.a.get("cause"))
            look()
            if "old age" in why and stage.get(who) != "elder":
                yield Break(c.day + 1, who, f"died of old age, being a{'n' if str(stage.get(who))[:1] in 'aei' else ''} {stage.get(who)} of {c.day - born.get(who, 0)} days", "old age")
            if ("starv" in why or "hunger" in why) and missed.get(who, 0) < (1 if stage.get(who, "infant") in ("infant", "child") else 2):   # a baby's hunger only raises its risk
                yield Break(c.day + 1, who, f"died of hunger after {missed.get(who, 0)} missed nights before this one", "hunger")
            if "birth" in why and c.day - bore.get(who, -9) > 1:
                yield Break(c.day + 1, who, f"died of '{why}' with no birth", "childbirth")


@rule("fire", "a hearth burns only on fuel", "a hearth burns 10 kg of firewood a night, 30 on a cold one (wiki: a day)", state="trial")
def fire(j):
    fuel = {(c.day, c.a["src"].split(":", 1)[1]) for c in j.changes if c.primitive == "destroy" and c.a.get("why") in ("fire", "smoke fire") and c.step.endswith("night")}
    piles = {(c.day, c.place) for c in j.changes if c.primitive == "destroy" and c.a.get("why") == "fire" and c.a["src"].startswith(("pile:", "hands:"))}   # the woodpile at the door
    for c in j.changes:
        if c.primitive == "set" and c.a["ref"][0] == "building" and c.a["field"] == "fire":
            look()
            if c.a["value"] and (c.day, c.place) not in piles and not any(d == c.day and c.a["ref"][1] in s for d, s in fuel):
                yield Break(c.day + 1, j.buildings.get(c.a["ref"][1], ("?",))[0], "its fire burned and no fuel was used", "no fuel")


@rule("building", "a building is bettered only by work, and falls one step a night", "wiki: building, wear and repair", state="trial")
def building(j):
    now = {i: 5 for i in (j.spec.get("buildings") or {})}
    struck = {(c.a["ref"][1], c.day) for c in _sets(j, "building", "broke") if (c.a["value"] or {}).get("by")}      # a gale, a beast: named
    for c in _sets(j, "building", "level"):
        i, v = c.a["ref"][1], c.a["value"]
        was = now.get(i)
        look()
        if was is not None and isinstance(v, (int, float)):
            if v > was and not c.cause.get("actor"):
                yield Break(c.day + 1, j.buildings.get(i, (i,))[0], f"went from {was} to {v} with nobody at work on it ({c.step})", "bettered by nobody")
            if v < was - 1 and not c.cause.get("actor") and (i, c.day) not in struck:
                yield Break(c.day + 1, j.buildings.get(i, (i,))[0], f"fell from {was} to {v} in one night", "fell far")
        now[i] = v


KINDS = ("cows", "oxen", "bulls")


@rule("herds", "grown cattle are never more than there were", "calves do not grow into adults, and nobody can train an ox (wiki: animals)", state="trial")
def herds(j):
    now = {h: {k: x.get(k) or 0 for k in KINDS} for h, x in (j.spec.get("herds") or {}).items()}
    if not now:
        raise NotRead("no herds in this world")
    step, most = None, {k: sum(x[k] for x in now.values()) for k in KINDS}

    def judge(s):
        look()
        for k in KINDS:
            n = sum(x.get(k, 0) for x in now.values())
            if n > most[k]:
                yield Break(int(s.split(".")[0][1:]) + 1, "the world's herds", f"{k} went from {most[k]} to {n} ({s})", k)
            most[k] = n
    for c in j.changes:
        if c.step != step:
            if step:
                yield from judge(step)
            step = c.step
        if c.primitive == "set" and c.a["ref"][0] == "herd" and c.a["field"] in KINDS:
            now.setdefault(c.a["ref"][1], dict.fromkeys(KINDS, 0))[c.a["field"]] = c.a["value"] or 0
        elif c.primitive == "split_herd":
            new = now.setdefault(c.result, dict.fromkeys(KINDS, 0))
            for k, n in (c.a.get("take") or {}).items():
                if k in KINDS:
                    new[k] += n
                    now.setdefault(c.a["like"], dict.fromkeys(KINDS, 0))[k] -= n
    if step:
        yield from judge(step)


@rule("head", "a household with grown members has a living head within the days of its choosing", "the eldest leads, and two days to name another (wiki: death)", state="trial")
def head(j):
    head, gone, rows = {}, {}, []
    for n, a in (j.spec.get("agents") or {}).items():
        if a.get("role") == "head":
            head[a.get("household")] = n
    if not head:
        raise NotRead("the world names no heads")
    last = max((c.day for c in j.changes), default=0)
    dead = {n: next(c.day for c in j.changes if c.seq == s) for n, s in j.deaths.items()}
    for c in j.changes:
        if c.primitive == "office" and c.a["field"] == "head":
            rows.append((c.day, c.a["inst"], c.a["value"]))
    asked = {(q.who, q.day) for q in j.asked if q.kind == "decision"}
    stage = {n: a.get("stage") for n, a in (j.spec.get("agents") or {}).items()}
    grew = collections.defaultdict(list)
    for c in _sets(j, "person", "stage"):
        grew[c.day].append((c.a["ref"][1], c.a["value"]))
    first = {q.day: q for q in j.asked}
    for d in range(last + 1):
        for day, h, who in rows:
            if day == d:
                head[h] = who
        stage.update(grew.get(d, []))
        for h, who in head.items():
            look()
            if who is None or dead.get(who, 10**9) < d:
                def house(n, d=d):
                    hist = [x for s, x in j.households.get(n, []) if d in first]
                    return hist[-1] if hist else None
                grown = [n for n, st in stage.items() if st in ("adult", "elder") and dead.get(n, 10**9) >= d and (n, d) in asked and house(n) == h]
                gone[h] = gone.get(h, 0) + 1 if grown else 0
                if gone[h] == 4:
                    yield Break(d + 1, h, f"no living head for four days, though {', '.join(grown)} {'is' if len(grown) == 1 else 'are'} grown", "no head")
            else:
                gone[h] = 0


@rule("milk", "milk is gone by the next morning", "milk lasts only the day (wiki: food)", state="trial")
def milk(j):
    from checks.rules.goods import Ledger
    led, step = Ledger(j), None
    for c in j.changes:
        if c.step != step and step and step.endswith(".night"):
            for cid, g in led.bal.items():
                look("milk" in g)
                if g.get("milk", 0) > 0.05 and not cid.startswith("remains"):
                    yield Break(c.day + 1, cid, f"{g['milk']:.2g} milk still there in the morning", "kept")
        step = c.step
        led.apply(c)
