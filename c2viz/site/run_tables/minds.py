"""What each person had in mind over the run (memory, beliefs, notes, skills, rules), told as spans of days and cut in pieces: piece 0 what is
short and holds for the whole run, then one each ten days."""
from __future__ import annotations

import json
import re
import types

from cybertron2.engine.data import TECHNIQUES
from cybertron2.engine.knowledge import skill_word


def take(w) -> dict:
    """What is kept of a night's world for this."""
    M = {}
    for p, x in w["people"].items():
        if not x["alive"] or p not in w["mind"]:
            continue
        m = w["mind"][p]
        kept = m.get("kept") or {}
        M[p] = {"m": m.get("memory") or None, "o": m.get("own") or [], "e": m.get("lasting") or [], "k": kept.get("lines") or [], "pl": kept.get("shown"),
                "b": {s: (v["day"], v["lines"]) for s, v in (m.get("beliefs") or {}).items() if v.get("lines")}, "n": x.get("notes") or {}, "pin": x.get("pinned"),
                "hs": x.get("home_seen"), "s": {c: (v.get("level"), v.get("skill"), v.get("source"), v.get("since")) for c, v in (w["know"].get(p) or {}).items() if isinstance(v, dict)},
                "a": {f: x.get(f) for f in ("born", "model", "partner", "livelihood", "trade")}}
    return {"M": M, "nm": {**{"parcel:" + i: (x["name"], x["node"]) for i, x in w["parcels"].items()}, **{"building:" + i: (x["name"], x["node"]) for i, x in w["buildings"].items()}},
            "bk": {i: v.get("rules") for i, v in (w.get("books") or {}).items() if v.get("rules")}, "i": {i: {"heir": v.get("heir"), "head": (v.get("offices") or {}).get("head")} for i, v in w["institutions"].items()}}


def slug(t) -> str:
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def rule(x) -> str:
    """A written rule in words: the writer's own where kept."""
    if x.get("words"):
        return x["words"]
    j = lambda v: ", ".join(map(str, v)) if isinstance(v, list) else str(v)
    k, acts, w = x.get("rule"), [a for a in (x.get("acts") or [x.get("act")]) if isinstance(a, dict)], x.get("who")
    w = "" if w in (None, "me") else j(w) + ": "
    if k == "do":
        said = "; ".join(f"{a.get('what') or a.get('do')}" + (f" at {a['at']}" if a.get("at") else "") for a in acts)
        return w + said + (" with units left over" if not x.get("when") and not x.get("unless") else f", when {json.dumps(x.get('when') or x.get('unless'))}")
    if k == "keep":
        return f"Keep {j(x.get('goods'))}" + (f" in {j(x['in'])}" if x.get("in") else "") + (f", at least {x['at least']:g}" if isinstance(x.get("at least"), (int, float)) else "")
    if k == "first":
        return f"Eat first: {j(x.get('goods'))}"
    if k == "share":
        return f"Share {j(x.get('goods') or 'food')}" + (f", first to {j(x['order'])}" if x.get("order") else "")
    return f"“{x.get('name')}” means {j(x.get('people') or x.get('goods') or x.get('places'))}" if k == "set" else str(k)


class Span:
    """What holds from one day to another."""

    def __init__(self):
        self.all, self.on = [], {}

    def day(self, d, now: dict):
        for k in [k for k in self.on if k not in now or self.on[k][0] != now[k]]:
            self.on.pop(k)[2] = d - 1
        for k, v in now.items():
            if k not in self.on:
                self.on[k] = [v, d, None]
                self.all.append(self.on[k])

    def out(self, last) -> list:
        return [[*(v if isinstance(v, (tuple, list)) else [v]), a, None if b is None or b >= last else b] for v, a, b in self.all]


def build(H: dict, senses: dict, spec: dict) -> tuple:
    """(rows of the minds table, each household's rules, heads and heirs)."""
    N, world = len(H), types.SimpleNamespace(packs=spec.get("packs") or [])

    def level(c, v):
        word = {"aware": "heard of", "rough": "rough", "capable": "can do"}.get(v[0])
        return word or (skill_word(float(v[1] or 0), c, world) if c in TECHNIQUES else str(v[0]))
    kept = lambda x: (rule(x), x.get("set_day"), x.get("set_by"))
    rows = []
    for n in dict.fromkeys(n for d in range(N) for n in H[d]["M"]):
        days = [d for d in range(N) if n in H[d]["M"]]
        last, wrote, own, plans = days[-1], [], {}, []
        K, NT, B, S, R, E, HS, PN, MT = (Span() for _ in range(9))
        for d in days:
            m, nm = H[d]["M"][n], H[d]["nm"]
            if m["m"] and m["m"].get("text") and (not wrote or wrote[-1][0] != m["m"]["day"]):
                wrote.append([m["m"]["day"], len(m["m"]["text"].split()), m["m"].get("budget"), m["m"]["text"], m["m"].get("span")])
            for x in m["o"]:
                own[x["day"], x["text"]] = [x["day"], x["text"], x.get("span")]
            K.day(d, {q["text"]: (q["text"], q.get("source"), q.get("day"), 1 if q.get("fixed") else 0) for q in m["k"]})
            if m["pl"] is not None and (not plans or plans[-1][1] != m["pl"]):
                plans.append([d, m["pl"]])
            NT.day(d, {t: (t, x) for t, x in m["n"].items()})
            PN.day(d, {"p": m["pin"]} if m["pin"] else {})
            E.day(d, {t: t for t in m["e"] if isinstance(t, str)})
            MT.day(d, {"p": m["a"]["partner"]} if m["a"]["partner"] else {})

            def what(s):
                k, _, i = s.partition(":")
                return (k, *nm[s]) if s in nm else (k, i if k == "person" else "", None)          # noqa: B023 (used within its day)
            B.day(d, {s: (*what(s), v[0], v[1][-6:]) for s, v in m["b"].items()})
            h = m["hs"]
            if h:                                                           # (a day with nothing seen leaves what they last saw)
                HS.day(d, {"h": (h["day"], nm.get("building:" + h["building"], [h["building"]])[0], {i: round(q, 1) for i, q in h["stock"].items() if q >= .05})})
            S.day(d, {c: ((TECHNIQUES.get(c) or {}).get("label", c), level(c, v), v[2], v[3]) for c, v in m["s"].items()})
            R.day(d, {str(x["n"]): kept(x) for x in H[d]["bk"].get("person:" + n) or []})
        a, own = H[last]["M"][n]["a"], sorted(own.values(), key=lambda q: q[:2])
        whole = {"n": n, "from": days[0], "to": last, "born": a["born"], "liv": a["livelihood"], "trade": a["trade"], "model": a["model"], "mates": [x[:3] for x in MT.out(last)],
                 "k": K.out(last), "pl": plans, "wd": [[q[0], q[1], q[2]] for q in wrote], "od": [[q[0], None, q[2]] for q in own]}
        rows.append([n, 0, whole])
        spans = {"nt": (NT, 2), "pin": (PN, 1), "e": (E if own else Span(), 1), "b": (B, 5), "hs": (HS, 3), "s": (S, 4), "r": (R, 3)}       # which place in the row is the first day
        spans = {k: (s.out(last), at) for k, (s, at) in spans.items()}
        for p in range((N + 9) // 10):
            lo, hi = p * 10, p * 10 + 9
            if hi < days[0] or lo > last + 1:
                continue
            old, older = [q for q in wrote if q[0] < lo][-2:], [q for q in own if q[0] < lo][-6:]
            rows.append([n, p + 1, {"sn": {str(d): g for d, g in senses.get(n, {}).items() if lo <= d <= hi}, "w": {str(q[0]): q[3] for q in old + [q for q in wrote if lo <= q[0] <= hi]},
                                    "o": [q[:2] for q in older + [q for q in own if lo <= q[0] <= hi]],
                                    **{k: [q for q in L if q[at] <= hi and (q[at + 1] is None or q[at + 1] >= lo)] for k, (L, at) in spans.items()}}])
    houses = {}
    for d in range(N):
        for k, v in H[d]["i"].items():
            b = houses.setdefault(k, {"r": Span(), "head": Span(), "heir": Span()})
            b["r"].day(d, {str(x["n"]): kept(x) for x in H[d]["bk"].get("household:" + k) or []})
            for f in ("head", "heir"):
                b[f].day(d, {"h": v[f]} if v[f] else {})
    return rows, {k: {a: s.out(N - 1) for a, s in v.items()} for k, v in houses.items()}
