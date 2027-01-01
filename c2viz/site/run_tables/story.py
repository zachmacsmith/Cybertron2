"""The run told a day at a time: who was where and how they fared, what happened and why, what passed between people, the food held, and what
everyone said and thought. `core` is read with the page; the words, a ten days at a time."""
from __future__ import annotations

import collections as C
import json
import re

CAUSE = {"starvation": "hunger"}
GOT = {"gathering", "fishing", "harvest", "hunting", "milk and eggs", "beasts killed or dead"}       # the sources of food (tables.source) that bring some in
LOST = {"spoilt": "spoilt", "went off": "spoilt", "eaten in store by wild kinds": "vermin", "eaten": "eaten"}
WEATHER = {"gale", "frost", "snow", "flood", "rain", "wet"}
STEPS = {"decide": 0, "talk": 1, "evening": 2, "night": 3}
J = json.loads


def heads(w) -> dict:
    """{household: its head} that night, from the night's world."""
    return {h: (x.get("offices") or {}).get("head") for h, x in w["institutions"].items()}


def model_name(m) -> str:
    """claude-opus-5-6 -> Opus 5.6; anything else as it is."""
    x = re.match(r"claude-([a-z]+)-(\d+)(?:-(\d{1,2}))?(?:-|$)", m)
    return f"{x[1].capitalize()} {x[2]}" + (f".{x[3]}" if x[3] else "") if x else m


def act(a) -> str:
    """An act as a model asked for it, in words."""
    if not isinstance(a, dict):
        return str(a)
    a = dict(a)
    s, q, it = str(a.pop("do", "?")), a.pop("qty", None), a.pop("item", None)
    if it:
        s += f" {q:g} {it}" if isinstance(q, (int, float)) else f" {it}"
    elif q is not None:
        s += f" {q}"
    for k, p in (("what", ""), ("of", " of"), ("for", " for"), ("from", " from"), ("to", " to"), ("at", " at"), ("with", " with")):
        if a.get(k) is not None and not isinstance(a[k], (dict, list)):
            s += f"{p} {a[k]}"
    u = a.get("units")
    s += f", {u:g} unit{'s' if u != 1 else ''}" if u and isinstance(u, (int, float)) else ""
    return " ".join(s.split())


def times(L) -> list:
    """A list with repeats running on put together: "fish ×3"."""
    o = []
    for s in L:
        if o and o[-1][0] == s:
            o[-1][1] += 1
        else:
            o.append([s, 1])
    return [s if n == 1 else f"{s} ×{n}" for s, n in o]


def cap(t) -> str:
    return t[:1].upper() + t[1:]


def herd_name(t) -> str:
    return re.sub(r" \(?H\d+\)?", "", t)


class Story:
    def __init__(self, run, nights: dict):
        """`nights`: {day: what was kept of its night (__main__.take)}"""
        self.run, self.V = run, [run.day(d) for d in range(run.days())]
        self.N, self.seats = len(self.V), {d: h["heads"] for d, h in nights.items()}
        self.held, self.meals = {d: h["held"] for d, h in nights.items()}, run.meals()
        self.T = {k: run.rows(k) for k in ("people", "nights", "goods", "acts", "happenings", "households", "trades", "diaries", "events", "messages")}
        self.T["events"] = [x for x in self.T["events"] if x.get("attempt") is None or (x["step"], x["attempt"]) in run.done]
        self.names = sorted(p["name"] for p in self.T["people"])
        self.who = {p["name"]: p for p in self.T["people"]}
        self.pd = {n: [None] * self.N for n in self.names}
        self.replies = [(int(k[0][1:]), k[1], k[-2], J(r["parsed"]), (r["thinking"] or "").strip()) for r in run.rows("responses", ["key", "parsed", "thinking"]) if r["parsed"]
                        for k in [r["key"].split(".")]]

    def at(self, n, d):
        x = (self.pd.get(n) or [None] * self.N)[d] if 0 <= d < self.N else None
        return x and x["at"]

    def house_of(self, x):
        return self.who[x]["household"] if x in self.who else x

    # ------------------------------------------------------------------ each person's days
    def people_days(self) -> list:
        T, N, pd = self.T, self.N, self.pd
        led = {(d, n) for d, hs in self.seats.items() for n in hs.values() if n}
        plays = C.Counter(x["model"] for x in T["nights"] if x["model"] and (x["day"], x["name"]) in led)
        models = sorted({x["model"] for x in T["nights"] if x["model"]}, key=lambda m: (-plays[m], m))
        for x in T["nights"]:
            d, n = x["day"], x["name"]
            if d >= N:
                continue
            pd[n][d] = {"at": x["at"], "st": x["stage"], "h": -(x["hunger"] or 0), "m": int(bool(x["missed"])), "e": x["ate"], "u": x["units"], "sl": x["slept"], "hh": x["household"],
                        **({"md": models.index(x["model"])} if x["model"] else {}), **({"hd": 1} if (d, n) in led else {}), **({"preg": 1} if x["pregnant"] else {}),
                        **({} if x["alive"] else {"dead": 1})}
        total, gain, made = [C.Counter() for _ in range(N)], C.defaultdict(C.Counter), C.defaultdict(C.Counter)
        for x in T["goods"]:
            d, m = x["day"], x["meals"] or 0
            if d >= N:
                continue
            food = x["source"] in GOT
            if x["gain"]:
                if food:
                    total[d]["got"] += m
                if x["actor"] in pd:
                    (gain if food else made)[x["actor"], d][x["item"], x["source"] or x["why"]] += m if food else x["qty"]
                    if food:
                        gain[x["actor"], d]["qty", x["item"]] += x["qty"]
            elif x["why"] in LOST:
                total[d][LOST[x["why"]]] += m
        for (n, d), m in gain.items():
            if pd[n][d]:
                pd[n][d]["g"] = [[k[0], k[1], round(v, 2), round(m["qty", k[0]], 1)] for k, v in sorted(m.items(), key=lambda t: -t[1]) if k[0] != "qty" and v > .005]
        for (n, d), m in made.items():
            if pd[n][d]:
                pd[n][d]["mk"] = [[k[0], round(v, 1)] for k, v in m.items() if v > .05]
        did, plain = C.defaultdict(C.Counter), {"tend": "tend set gear", "drive": "drive beasts", "take": "take from a store"}
        for a in sorted(T["acts"], key=lambda a: not a["craft"]):                # those with a craft first
            if a["actor"] in pd and a["day"] < N:
                if a["craft"]:
                    did[a["actor"], a["day"]][a["craft"].replace("care", "caring") + (f" for {a['for']}" if a["for"] in pd and a["for"] != a["actor"] else "")] += 1
                elif a["verb"] in plain:
                    did[a["actor"], a["day"]][plain[a["verb"]]] += 1
        for (n, d), c in did.items():
            if pd[n][d]:
                pd[n][d]["ac"] = [k if v == 1 else f"{k} ×{v}" for k, v in c.items()]
        self.total = [{k: round(v, 1) for k, v in t.items()} for t in total]
        return [model_name(m) for m in models]

    # ------------------------------------------------------------------ what happened
    def events(self) -> list:
        """k kind, l lane, t text, c the physical cause the journal records, who the people in it."""
        N, pd, out = self.N, self.pd, []
        house = {k: (b["name"], b["node"]) for v in self.V for k, b in v["buildings"].items()}

        def ev(d, lane, k, t, at=None, who=(), c=None, **a):
            if d < N:
                out.append({"d": d, "l": lane, "k": k, "t": t, "at": at, "who": [w for w in who if w in pd], **({"c": c} if c else {}), **a})
        for h in self.T["happenings"]:
            d, w, x = h["day"], h["who"], J(h["detail"]) if h["detail"] else None
            if h["kind"] == "died":
                ev(d, "death", "death", f"{w} died in the night", self.at(w, d), [w], CAUSE.get(x, x) if isinstance(x, str) else None)
            elif not isinstance(x, dict):
                continue
            elif h["kind"] == "theft" and x.get("item"):
                ev(d, "act", "theft", f"{w} took {x['qty']:.1f} {x['item']} that was not theirs", self.at(w, d), [w])
            elif h["kind"] == "set out" and x.get("to"):
                ev(d, "act", "journey", f"{w} set out from {x.get('from')} for {x['to']}", x.get("from"), [w])
            elif h["kind"] == "joined" and x.get("household"):
                ev(d, "act", "household", f"{w} joined the {x['household']} household", self.at(w, d), [w])
        for x in self.T["events"]:
            d, t, at = x["day"], x["text"] or "", x["place"]
            if x["kind"] == "birth":
                m = re.match(r"(\w+) gave birth to a child, (\w+)", t)
                ev(d, "birth", "birth", t, at, m.groups() if m else [x["actor"]])
            elif x["kind"] == "teach":
                ev(d, "act", "teaching", t, at, [w for w in self.names if re.search(rf"\b{w}\b", t)])
            elif x["kind"] == "crop":
                ev(d, "nature", "crop", cap(t), at, key="barley|blight")
            elif x["kind"] == "herd" and "calf" in t:
                ev(d, "nature", "calf", herd_name(cap(t)), at, key="calf|calves|calved")
            elif x["kind"] == "cat":
                ev(d, "nature", "cat", cap(t), at, key="cat|cats")
            elif x["kind"] == "fence":
                ev(d, "act", "fence", cap(t), at, key="fence|fenced|gap")
        for x in self.run.changes(("set", "new_thing")):
            d = x["day"]
            if d >= N or not ('"broke"' in x["arguments"] or "carcass" in x["arguments"]):
                continue
            a = J(x["arguments"])
            if a.get("field") == "broke" and a.get("value"):
                nm, _ = house.get(a["ref"][1], (a["ref"][1], x["place"]))
                fell = a["value"].get("level", a["value"].get("to", 1)) <= 0          # (worlds before levels: its condition, 0 down)
                ev(d, "build", "fell" if fell else "damage", f"{cap(nm)} {'came down' if fell else 'was damaged'} in the night", x["place"],
                   [n for n in self.names if pd[n][d] and pd[n][d]["sl"] == nm], " and ".join(a["value"].get("by") or []) or None, b=nm)
            elif a.get("kind") == "carcass" and a.get("cause") == "killed":
                watch = next((h["watched"] for h in self.V[d]["herds"].values() if h["name"] in a["of"]), None)
                ev(d, "nature", "killed", f"{'An' if a['beast'][0] in 'aeiou' else 'A'} {a['beast']} of {herd_name(a['of'].split(' of ', 1)[-1])} was killed in the night", x["place"], [], f"a {a['by']}",
                   n=None if watch is None else "Someone was watching the animals that day." if watch else "No one was watching the animals that day.",
                   key={"ox": "ox|oxen|wolf|wolves", "cow": "cow|cattle|herd|wolf|wolves"}.get(a["beast"], a["beast"]))
        out.sort(key=lambda e: (e["d"], ["death", "birth", "act", "nature", "build"].index(e["l"])))
        for i, e in enumerate(out):
            e["i"] = i
        return out

    # ------------------------------------------------------------------ food held, by household (meals)
    def stock(self, d, building) -> float:
        """The meals in a building's store that night, from the goods themselves."""
        w = self.held[d]
        return sum(n * self.meals.get(i, 0) for i, n in (w["c"].get((w["b"].get(building) or {}).get("stock")) or {"g": {}})["g"].items())

    def food(self) -> dict:
        rate = self.meals
        made = {str(x["result"]).strip('"'): J(x["arguments"] or "{}") for x in self.run.changes(("new_thing",))}

        def owner(t, x, v):
            """Whose a thing is that lies outside buildings and hands, by the engine's own record (D4-89)."""
            a = made.get(t, {})
            b = v["buildings"].get(x.get("in") or x.get("door") or a.get("in") or a.get("door") or "") or {}
            if a.get("holders"):
                return a["holders"], "Carcass of " + (x.get("of") or "a beast").split(":")[0]
            if x["kind"] == "set":
                return [a.get("household") or a.get("by")], "Traps and nets"
            if b.get("holders"):
                return b["holders"], b["name"] + ": racks and door"
            if (a.get("lot") or {}).get("household"):
                return [a["lot"]["household"]], "Drying racks"
            return [], "Left in the open"
        held, loose, out = [], [], []
        for d, v in enumerate(self.V):
            o, lines, none = C.defaultdict(lambda: [0, 0, 0]), C.Counter(), 0
            for i, b in v["buildings"].items():
                f, hs = self.stock(d, i), b.get("holders") or []
                none += 0 if hs else f
                for h in hs:
                    o[self.house_of(h)][0] += f / len(hs)
            for p in v["people"].values():
                for i, n in (p.get("carried") or {}).items() if p.get("alive") else ():
                    o[p["household"]][1] += n * rate.get(i, 0)
            for t, x in (v.get("things") or {}).items():
                m = sum(rate.get(i, 0) * n for i, n in (x.get("goods") or {}).items())
                if m <= 0:
                    continue
                hs, label = owner(t, x, v)
                hs, at = list(dict.fromkeys(self.house_of(h) for h in hs if h)), x.get("node") or ""
                at = at.replace("road:", "the road, ").replace("-", " to ") if at.startswith("road:") else at
                none += 0 if hs else m
                for h in hs or [""]:
                    lines[label, at, h] += m / max(1, len(hs))
                    if h:
                        o[h][2] += m / len(hs)
            held.append({h: [round(q, 1) for q in a] for h, a in o.items() if sum(a) > .05})
            loose.append(round(none, 1))
            out.append([[*k, round(m, 1)] for k, m in lines.most_common() if m > .05])
        return {"hf": held, "uf": loose, "ff": out}

    def places(self) -> list:
        out = []
        for d, v in enumerate(self.V):
            o = {}
            for h in v["herds"].values():
                o.setdefault(h["node"].replace("road:", "on the road "), {}).setdefault("herd", []).append([herd_name(h["name"]), h["cows"] + h["oxen"] + h["bulls"] + h["young"], h["watched"]])
            for i, b in v["buildings"].items():
                f, hs = self.stock(d, i), b.get("holders") or []
                if f > .05:
                    o.setdefault(b["node"], {}).setdefault("st", []).append([b["name"], round(f, 1), *([self.house_of(hs[0])] if hs else [])])
            out.append(o)
        return out

    # ------------------------------------------------------------------ what passed between people
    def passed(self) -> list:
        """[day, gift | trade | lesson | theft, from, to (a household where no person is known), what]"""
        N, who, out, gifts = self.N, self.who, [], C.defaultdict(list)
        for a in self.T["acts"]:
            if a["verb"] == "give" and a["actor"] in who and a["to"] in who and a["day"] < N:
                gifts[a["day"], a["actor"], a["to"]].append(f"{a['qty'] or 0:g} {a['item']}")
        out += [[d, "gift", a, b, ", ".join(x)] for (d, a, b), x in gifts.items()]
        goods = lambda t: ", ".join(f"{x['qty']:g} {x['item']}" if x.get("item") and x.get("qty") else str(x.get("what") or x.get("item") or x.get("do") or "a promise") for x in J(t or "[]") if isinstance(x, dict))
        out += [[t["day"], "trade", t["by"], t["taken_by"], f"{goods(t['give'])} for {goods(t['get'])}"] for t in self.T["trades"] if t["taken_by"] in who and t["by"] in who and t["day"] is not None and t["day"] < N]
        for h in self.T["happenings"]:
            x = J(h["detail"]) if h["detail"] else None
            if not isinstance(x, dict) or h["day"] >= N:
                continue
            if h["kind"] == "taught" and h["other"] in who and h["who"] in who and x.get("tech"):
                out.append([h["day"], "lesson", h["who"], h["other"], x["tech"]])
            if h["kind"] == "theft" and x.get("item"):
                b = self.V[h["day"]]["buildings"].get(x.get("building")) or {}
                out.append([h["day"], "theft", h["who"], self.house_of((b.get("holders") or [None])[0]), f"{x['qty']:.1f} {x['item']}"])
        return sorted(out, key=lambda x: x[0])

    def dealings(self) -> list:
        """Offers, trades, gifts, shelter, claims, heirs, partners, comings and goings, debts let go, goods left and picked up, and the rare acts:
        [day, kind, by, to, taken by, place, what, a note]"""
        N, who, D, T = self.N, self.who, [], self.T["trades"]
        names = {h["id"]: h["name"] for h in self.T["households"]}
        things = lambda t: [x.get("item") or ("work" if x.get("work") else "plots") for x in J(t["give"] or "[]") + J(t["get"] or "[]")]

        def leg(x):
            if x.get("work"):
                return f"{x['work']:g} day{'s' if x['work'] != 1 else ''} of work"
            if x.get("plots"):
                return f"{x['plots']} plot{'s' if x['plots'] != 1 else ''} of {x.get('of')}"
            w = x.get("when") or {}
            return f"{x.get('qty') or 0:g} {x.get('item') or x.get('what') or 'of something'}" + (f" by day {w['by'] + 1}" if w.get("by") is not None else f" every {w['every']} days, {w.get('times')} times" if w.get("every") else "")
        legs = lambda t: ", ".join(map(leg, J(t or "[]"))) or "nothing"
        took, self.unmatched = C.defaultdict(list), 0
        for e in (e for e in self.T["events"] if e["kind"] == "trade" and "offer: " in e["text"]):    # an acceptance names the people and the goods, not the offer
            said = [s.strip() for s in e["text"].split("offer: ", 1)[1].split(";")]
            num = [re.match(r"(?:work )?([\d.e+]+)", s) for s in said]
            got = [re.sub(r"^[\d.e+]+ ", "", s).split(" by day")[0].split(" every")[0] for s in said]
            got = ["work" if s.startswith("work") else "plots" if re.match(r"plots? of", s) else s for s in got]

            def lots(t):
                """How many lots of the offer these goods are (work is not multiplied); None if they are not."""
                r = [float(m[1]) / x["qty"] for m, x in zip(num, J(t["give"] or "[]") + J(t["get"] or "[]")) if m and x.get("qty")]    # noqa: B023
                return round(r[0]) if r and max(r) - min(r) < .02 and abs(r[0] - round(r[0])) < .02 and round(r[0]) >= 1 else None
            fit = [t for t in T if t["by"] == e["target"] and t["to"] in (None, e["actor"]) and t["taken"] and t["day"] is not None and t["day"] <= e["day"] and things(t) == got and lots(t)
                   and len(took[t["id"]]) < max(1, int(t["taken"]))]
            if fit:
                took[max(fit, key=lambda t: (t["day"], t["to"] == e["actor"], lots(t) == 1))["id"]].append(e)      # noqa: B023
            else:
                self.unmatched += 1
        for t in T:
            if t["day"] is None or t["day"] >= N or t["by"] not in who:
                continue
            k, what = took[t["id"]], f"{legs(t['give'])} for {legs(t['get'])}"
            later = [e for e in k if e["day"] != t["day"]]
            end = {"lapsed": "Not taken up", "withdrawn": "Withdrawn", "open": "Still open when the run stopped", "taken": "Taken"}.get(t["ended"], str(t["ended"] or "Not taken up"))
            if k:
                end = "Taken by " + " and ".join(dict.fromkeys(e["actor"] for e in k)) + (f" on day {later[0]['day'] + 1}" if later else " the same day")
            D.append([t["day"], "offer", t["by"], t["to"], k[0]["actor"] if k else None, t["node"], what, (f"Made to {t['to']} alone" if t["to"] else f"Open to anyone at {t['node']}") + ". " + end])
            D += [[e["day"], "trade", e["actor"], t["by"], None, e["place"], what, f"Offered on day {t['day'] + 1}"] for e in later]
        gifts = C.defaultdict(list)
        for a in self.T["acts"]:
            if a["verb"] == "give" and a["actor"] in who and a["to"] in who and a["day"] < N:
                gifts[a["day"], a["actor"], a["to"], a["node"]].append(f"{a['qty'] or 0:g} {a['item']}")
        D += [[d, "gift", a, b, None, at, ", ".join(x), ""] for (d, a, b, at), x in gifts.items()]
        fam = lambda h: "the " + (h if h.endswith("s") else h + "s")
        for x in self.run.changes(("office",)):
            a = J(x["arguments"])
            if a.get("field") == "heir" and a.get("value") in who and a.get("by") in who and x["day"] < N:
                D.append([x["day"], "house", a["by"], a["value"], None, None, f"{a['by']} named {a['value']} to head {fam(re.sub('^the ', '', names.get(a['inst']) or a['inst']))} next", ""])
        for x in self.T["diaries"]:
            for line in J(x["did"] or "[]") if x["name"] in who and x["day"] < N else ():
                if m := re.match(r"You chose (.+?) as your partner;", line):
                    D.append([x["day"], "house", x["name"], m[1] if m[1] in who else None, None, None, f"{x['name']} chose {m[1]} as a partner", "Counts only if both choose each other the same day"])
        kinds = {"host": "host", "grant": "grant", "claim": "claim", "depart": "go", "arrive": "go", "left": "lie", "put": "lie", "take": "lie", "release": "debt", "meeting": "rare", "write": "rare", "gate": "rare"}
        seen = C.Counter()
        for e in self.T["events"]:
            k = kinds.get(e["kind"]) or ("house" if e["kind"] == "household" and "partners" in e["text"] else None)
            if not k or e["day"] >= N or e["actor"] not in who:
                continue
            others = [x for x in [e["target"], *J(e["concerns"] or "[]")] if x in who and x != e["actor"]]
            t = re.sub(r" (owed )?on A\d+", lambda m: " owed" if m[1] else "", e["text"])
            if k == "lie":
                seen[e["day"], e["actor"], t, e["place"]] += 1
                if seen[e["day"], e["actor"], t, e["place"]] > 1:
                    continue
            D.append([e["day"], k, e["actor"], others[0] if others and k != "claim" else None, None, e["place"], t, ""])
        for x in D:
            n = seen[x[0], x[2], x[6], x[5]]
            if x[1] == "lie" and n > 1:
                x[7] = f"{n} times"
        return sorted(D, key=lambda x: x[0])

    # ------------------------------------------------------------------ what was said and thought
    def words(self) -> tuple:
        """(messages in order: [day, step, from, to, text, private, place], {(person, day): their replies}, {(person, day): their thinking})"""
        N, pd, R, thought = self.N, self.pd, C.defaultdict(dict), {}
        for d, s, n, j, th in self.replies:
            if d >= N or n not in pd or not isinstance(j, dict):
                continue
            o = R[n, d]
            if s == "decide":
                o.update(w=j.get("why"), a=times(map(act, j.get("actions") or [])))
                if th:
                    o["th"], thought[n, d] = 1, re.sub(r"\n{3,}", "\n\n", th)
            elif s == "talk" and j.get("why"):
                o.setdefault("tk", []).append([j["why"], times(map(act, j.get("actions") or []))])
            elif s == "evening" and j.get("why"):
                o.setdefault("ev", j["why"])
            elif s == "memory" and j.get("why"):
                o["mem"] = j["why"]
        M, ix, seen = [], C.defaultdict(list), set()
        flat = lambda t: re.sub(r" \(That was your last [^()]*\)$", "", " ".join(str(t or "").split()))      # the engine's own note after the words
        for d, v in enumerate(self.V):
            for w in v["words"]:
                if (d, w["from"], w["text"], str(w["to"])) in seen:
                    continue
                seen.add((d, w["from"], w["text"], str(w["to"])))
                ix[d, w["from"], flat(w["text"])].append(1)
                M.append([d, STEPS.get(w["phase"], 1), w["from"], w["to"], w["text"], int(bool(w["private"])), self.at(w["from"], d)])
        # a step that was resumed keeps part of its replies under the attempt before it, so the day's file misses them: they are read from the replies
        known = C.defaultdict(set)
        for m in self.T["messages"]:
            known[m["day"], m["from"]].add(flat(m["text"]))
        for d, s, n, j, _ in self.replies:
            if d >= N or s not in STEPS or not isinstance(j, dict):
                continue
            for k in ("say", "tell"):                                            # said beside the acts, or as one of them
                for m in [*(j.get(k) or []), *(a for a in j.get("actions") or [] if isinstance(a, dict) and a.get("do") == k)]:
                    t = flat(m.get("text")) if isinstance(m, dict) else ""
                    if t and (d, n, t) not in ix and (t in known[d, n] or any(len(q) > 200 and t.startswith(q) for q in known[d, n])):     # (one too long went out cut)
                        ix[d, n, t].append(1)
                        M.append([d, STEPS[s], n, m.get("to"), m["text"], int(k == "tell"), self.at(n, d)])
        M.sort(key=lambda m: m[:2])
        ix, of_day, of_who = C.defaultdict(list), C.defaultdict(list), C.defaultdict(list)
        for i, m in enumerate(M):
            ix[m[0], m[2], flat(m[4])].append(i)
            of_day[m[0]].append(i)
            of_who[m[0], m[2]].append(i)
            if isinstance(m[3], (list, dict)):
                m[3] = ", ".join(map(str, m[3]))
        self.unheard = 0
        for x in self.T["diaries"]:
            d, n = x["day"], x["name"]
            if d is None or d >= N:
                continue
            did, stow, heard = [], {}, set()
            for line in J(x["did"] or "[]"):
                if line.startswith("You mean to sleep") or line in did or "took damage in the night" in line:
                    continue
                if m := re.match(r"You (put|left) ([\d.]+ .+?) (?:into|at) (.+?)(?: \(it holds.*)?\.$", line):
                    stow.setdefault((m[1], m[3]), []).append(m[2])
                else:
                    did.append(line)
            R[n, d]["did"] = [f"{'Put into' if k == 'put' else 'Left at'} {w}: {', '.join(q)}" for (k, w), q in stow.items()] + did
            for line in J(x["heard"] or "[]"):
                m = re.match(r"(?:\(to you\) )?([A-Z][\w' ]*?) (?:told you|told [\w ]+|said[^:]*?|asked[^:]*?): (.*)", line, re.S)
                t = flat(m[2]) if m else ""
                c = ix.get((d, m[1], t)) or [i for i in of_who[d, m[1]] if len(t) > 200 and flat(M[i][4]).startswith(t)] if m else None      # a long one is heard only so far
                heard.update(c or ())
                self.unheard += bool(m) and not c
            R[n, d]["he"] = [i for i in heard if M[i][2] != n]
        for (n, d), o in R.items():
            o["he"] = sorted({*o.get("he", ()), *(i for i in of_day[d] if M[i][3] == n)})
        return M, R, thought

    # ------------------------------------------------------------------ all of it but the words
    def core(self) -> dict:
        models, days = self.people_days(), []
        for v in self.V:
            c, P = v["calendar"], v.get("places") or {}
            kinds = C.Counter(x["weather"] for x in P.values()).most_common(1)
            days.append({"s": c["season"], "sd": c["day"], "w": {k: x["words"] for k, x in P.items()}, "k": kinds[0][0] if kinds else v.get("weather") or "clear",
                         "snow": sum(bool(x["snow"]) for x in P.values()) > len(P) / 2, "gale": sorted(k for k, x in P.items() if "gale" in x["weather"] or "storm" in x["weather"])})
        parents = lambda p: J(p["parents"]) if (p["parents"] or "").startswith("[") else []
        core = {"run": self.run.name, "models": models, "n": self.N, "names": self.names,
                "people": {p["name"]: {"hh": p["household"], "sex": p["sex"], "born": p["born"] if p["born_in_run"] else None, "died": p["died"], **({"g": p["people"]} if p["people"] else {}),
                                       "cause": CAUSE.get(p["cause"], p["cause"]), "par": parents(p), "mate": p["partner"]} for p in self.T["people"]},
                "hh": {h["id"]: h["name"] for h in self.T["households"]}, "days": days, "pd": self.pd, "tot": self.total, "ev": self.events(), "place": self.places()}
        of = {h["id"]: h["people"] for h in self.T["households"] if h["people"]}
        if len(set(of.values())) > 1:
            core["gp"], core["hg"] = sorted(set(of.values())), of
            core["home"] = {h: C.Counter(x[0]["at"] for x in self.pd.values() if x[0] and x[0]["hh"] == h).most_common(1) for h in of}
            core["home"] = {h: c[0][0] for h, c in core["home"].items() if c}
        return core | {"xd": self.passed(), "dl": self.dealings()} | self.food()
