"""A run's analysis tables and its chart file, from the run as published (spec/record/exchange.md; proposals/run_data_interface.md).

    python -m cybertron2.engine tables                      every published run that has none yet, or was published again since
    python -m cybertron2.engine tables RUN... [--force]     these runs
    ... --out DIR                                           build only, into DIR (nothing is uploaded)
    python -m cybertron2.engine tables --versions [--out DIR]   only the catalogue's engine versions, for every run (infra/versions.py)

`publish --push` builds them for the runs it sends. Three layers, each made from the one before:

    runs/<run>/journal/          the record: replay, fork, continue (exchange.py)
    runs/<run>/tables/*.parquet  for questions: a table each for people, nights, meals, goods made and lost, acts, skills, ... (TABLES)
    charts/<run>.json            for the website: a number a day for each group of people; a few tens of KB, so many runs load at once
    charts/all.json              every run's chart file in one, for a page that draws many runs (without each household's own numbers)
    charts/catalog.json          every run: its world, seed, models by role, engine, how it ended, and which runs compare with it

Nothing here builds a world or reads the engine's own data: only the run's checkpoints, its change log and the food values frozen with it. So a
run of any engine version is read by the same code. The nightly log and the list of acts are kept whole in the world, so the first and
the last checkpoint are enough, not the gigabytes between them.
"""
from __future__ import annotations

import collections
import hashlib
import json
import re
import time
import zlib
from pathlib import Path

VERSION = 1                                    # of the tables' columns and the chart file: a field added keeps it, a changed meaning raises it
FOLDER, CHARTS = "runs", "charts"

TABLES = {
    "people": "one row a person: born, died, of what, parents, household and people, model, whether ever head of a household",
    "nights": "one row a living person a night: food eaten, meal missed or short, hunger (0, -1, -2), work done, where they slept, household, model",
    "meals": "one row a food a person ate a night: from which store, how much, in meals",
    "goods": "goods made and lost, a day: item, gain or loss, why (reap, eaten, spoilt...), source, by whom, quantity, in meals",
    "acts": "one row an act done: who, verb, craft, for whom, where",
    "skills": "one row a person a craft, at the end: level, where it came from, when learnt, tries",
    "households": "one row a household, at the end: members, head at the start and the end, heir",
    "rules": "the written rules of households and people, at the end: text, who set it, when",
    "trades": "one row an offer: who, to whom, what for what, what became of it",
    "happenings": "one row a social or life event a night: conceptions, births, losses, deaths, teaching, learning, thefts, fights, joining, leaving",
    "houses": "one row a slept-in house a night: sleepers, fire lit, warmth",
    "diaries": "one row a person a day: what they did, said, heard and saw, as they remember it",
}

HUNGER = ("starvation", "hunger")
FISHING = ("fish by hand", "angle", "the weir", "the mill race")
HUNTING = ("hunt the wild", "hunt", "stalk", "drive", "trapped", "left by the hunter", "den work")
WILD = ("gather wild food", "forage", "gathered on the way", "gathered at a stop", "found", "taken from the nests", "gather young")
SPOILT = ("spoilt", "went off", "it went off", "rot", "rotted", "rotted to the bones")
MADE = ("dry", "smoked", "dried", "dried on the rack", "smoke", "salt", "mill", "grind", "bread", "bake", "leach", "brew", "cheese", "butter", "churn",
        "press", "pickle", "render", "malt")


def source(gain: bool, why: str, item: str) -> str:
    """What a gain or a loss of food was, for a chart: the engine's reason for it, in one of a few groups. `made` is one food turned
    into another (its input is lost as `used`, which also holds seed sown)."""
    why = why or ""
    if gain:
        if why in ("reap", "pulled"):
            return "harvest"
        if why in FISHING:
            return "fishing"
        if why in HUNTING or why in ("caught in a set", "net"):               # a set or a net takes either
            return "fishing" if "fish" in item or item == "eel" else "hunting"
        if why == "slaughter" or why.startswith("a dead "):
            return "beasts killed or dead"
        if why in ("milk", "laid"):
            return "milk and eggs"
        if why in WILD:
            return "gathering"
        return "made" if any(why.startswith(m) or f" {m}" in why for m in MADE) else "other"
    if why == "eaten":
        return "eaten"
    if why in SPOILT:
        return "spoilt"
    if why in ("used", "dry", "smoked", "dried"):
        return "used"
    return "taken or lost" if why else "other"


# ---------------------------------------------------------------------- reading a published run
class Published:
    """A run's folder as published: here on disk (just exported), or in the dataset at one revision."""

    def __init__(self, base, fs=None):
        self.base, self.fs = str(base).rstrip("/"), fs
        self.name = self.base.split("/")[-1]

    def open(self, path):
        return self.fs.open(f"{self.base}/{path}", block_size=8 << 20) if self.fs else open(f"{self.base}/{path}", "rb")

    def has(self, path) -> bool:
        return self.fs.exists(f"{self.base}/{path}") if self.fs else Path(self.base, path).exists()

    def rows(self, path, columns=None, filters=None) -> list:
        import pyarrow.parquet as pq
        with self.open(path) as f:
            return pq.read_table(f, columns=columns, filters=filters).to_pylist()

    def stream(self, path, columns, only):
        """Rows for which only(row's first column) holds, a batch at a time: a big run's change log is not held whole."""
        import pyarrow.parquet as pq
        with self.open(path) as f:
            for b in pq.ParquetFile(f).iter_batches(batch_size=20000, columns=columns):
                keep = [i for i, v in enumerate(b.column(columns[0]).to_pylist()) if only(v)]
                if keep:                                                        # (an empty list has no type to take by)
                    yield from b.take(keep).to_pylist()

    def ends(self) -> tuple:
        """The first checkpoint's world and the last finished day's."""
        import pyarrow.parquet as pq

        from cybertron2.engine import journal as JN
        done = {(s["step"], s["attempt"]) for s in self.rows("journal/steps.parquet", ["step", "attempt", "status"]) if s["status"] == "committed"}
        parts = {r["sha"]: r["z"] for r in self.rows("journal/parts.parquet")} if self.has("journal/parts.parquet") else {}
        with self.open("journal/checkpoints.parquet") as f:
            pf = pq.ParquetFile(f)
            at, k = {}, 0
            keys = pf.read(columns=["step", "attempt"]).to_pylist()
            for g in range(pf.metadata.num_row_groups):
                for i in range(pf.metadata.row_group(g).num_rows):
                    if (keys[k]["step"], keys[k]["attempt"]) in done:
                        at[keys[k]["step"]] = (g, i)
                    k += 1
            nights = [s for s in at if s.endswith(".memory")]
            if not nights:
                raise ValueError(f"{self.name}: no finished day")
            last = max(nights, key=lambda s: int(s.split(".")[0][1:]))
            zs = {}
            for s in ("d0.dawn", last):                                      # a few rows at a time: a group of them can be hundreds of megabytes
                (g, i), k = at[s], 0
                for b in pf.iter_batches(batch_size=4, row_groups=[g], columns=["z"]):
                    if k <= i < k + len(b):
                        zs[s] = b.column(0)[i - k].as_py()
                        break
                    k += len(b)
        load = lambda s: json.loads(JN.unpack(zlib.decompress(zs[s]).decode(), lambda h: zlib.decompress(parts[h]).decode()))["world"]
        return load("d0.dawn"), load(last)


def _js(x):
    return json.dumps(x, separators=(",", ":"), default=str) if x is not None else None


def peoples_of(spec, world) -> dict:
    """{person: their people}, where the world has peoples: by the household they began in, and for those born since their mother's. The
    world file lists them, or (the earlier two-people worlds) only each person's own first lines say it: "You are of the Ashfolk"."""
    of = {h: p for p, hs in (spec.get("peoples") or {}).items() for h in hs}
    for a in (spec.get("agents") or {}).values() if not of else ():
        said = re.search(r"\bYou are of the ([A-Z]\w+)\b", " ".join(str(k.get("text") if isinstance(k, dict) else k) for k in a.get("kept") or []))
        if said and a.get("household"):
            of.setdefault(a["household"], said.group(1))
    if len(set(of.values())) < 2:
        return {}
    out = {n: of.get(a.get("household")) for n, a in (spec.get("agents") or {}).items()}
    people = world["people"]
    for n in sorted((n for n in people if n not in out), key=lambda n: people[n].get("born") or 0):
        parents = people[n].get("parents") or []
        mother = next((p for p in parents if (people.get(p) or {}).get("sex") == "f"), None)
        out[n] = out.get(mother) or of.get(people[n].get("born_line"))
    return out


def build(run: Published) -> tuple:
    """The run's tables {name: rows}, and its facts for the chart file."""
    spec = json.loads(run.open("run.json").read())["spec"]
    meta = {r["key"]: r["value"] for r in run.rows("journal/meta.parquet")}
    items = json.loads(run.rows("journal/data.parquet", filters=[("name", "=", "ITEMS")])[0]["content"])
    food = {i: float(v.get("food") or 0) for i, v in items.items()}
    first, w = run.ends()
    days = {(r["day"], r["name"]): r for r in run.rows("views/people_days.parquet")}
    log, folk, last = w["log"], w["people"], int(w["log"][-1]["day"])
    kin = peoples_of(spec, w)
    head0 = {h: (i.get("offices") or {}).get("head") for h, i in first["institutions"].items()}
    head1 = {h: (i.get("offices") or {}).get("head") for h, i in w["institutions"].items()}
    heads = {x for x in (*head0.values(), *head1.values()) if x}

    def is_head(d, n, h):
        """Whether n heads household h that day: its first head while they live there, then the head it ended with. (A head who came and went
        between the two is not seen.)"""
        if not h:
            return False
        was = days.get((d, head0.get(h)))
        return n == (head0[h] if was and was["alive"] and was["household"] == h else head1.get(h))
    homes = {}                                                              # the household each person was last in
    for (_, n), r in sorted(days.items(), key=lambda x: x[0][0]):
        if r["household"]:
            homes[n] = r["household"]
    T = {k: [] for k in TABLES}

    for n, a in folk.items():
        T["people"].append({"name": n, "sex": a.get("sex"), "stage": a.get("stage"), "alive": bool(a.get("alive")), "born": a.get("born"),
                            "died": a.get("died"), "cause": a.get("cause"), "arrived": a.get("arrived"), "parents": _js(a.get("parents") or []),
                            "partner": a.get("partner"), "household": homes.get(n), "people": kin.get(n), "model": a.get("model"),
                            "head": n in heads, "livelihood": a.get("livelihood"), "born_in_run": n not in first["people"]})
    for rec in log:
        d = rec["day"]
        missed, short, slept = set(rec.get("missed") or []), set(rec.get("short") or []), rec.get("slept") or {}
        talked, work, ate = set(rec.get("talked") or []), rec.get("work") or {}, rec.get("ate") or {}
        for n in folk:
            r = days.get((d, n))
            if r is None or not (r["alive"] or n in missed or n in ate):     # those who lived to the evening, and who died in the night
                continue
            T["nights"].append({"day": d, "name": n, "alive": bool(r["alive"]), "household": r["household"], "people": kin.get(n), "model": r["model"],
                                "head": is_head(d, n, r["household"]), "stage": r["stage"], "at": r["at"], "ate": ate.get(n), "missed": n in missed, "short": n in short,
                                "hunger": r["hunger"], "units": (work.get(n) or {}).get("units"), "need": (work.get(n) or {}).get("need"),
                                "slept": slept.get(n) if isinstance(slept, dict) else None, "talked": n in talked, "pregnant": r["pregnant"]})
        for n, m in (rec.get("meal") or {}).items():
            for store, item, q in m.get("ate") or []:
                T["meals"].append({"day": d, "name": n, "store": store, "item": item, "qty": float(q), "meals": round(float(q) * food.get(item, 0), 4),
                                   "how": m.get("how"), "why": m.get("why") or None})
        for b, h in (rec.get("hearth") or {}).items():
            T["houses"].append({"day": d, "building": b, "sleepers": h.get("sleepers"), "lit": h.get("lit"), "warm": float(h.get("warm") or 0)})
        life = rec.get("life") or {}
        put = lambda kind, who, other=None, detail=None: T["happenings"].append({"day": d, "kind": kind, "who": who, "other": other, "detail": _js(detail)})
        name = lambda x, *ks: next((x[k] for k in ks if x.get(k)), None) if isinstance(x, dict) else x if isinstance(x, str) else None
        for x in life.get("conceived") or []:
            put("conceived", name(x, "mother"))
        for x in life.get("lost") or []:
            put("pregnancy lost", name(x, "mother"), detail=x)
        for x in life.get("births") or []:
            put("born", name(x, "child"), name(x, "mother"), x)
        for kind, key, who, other in (("taught", "teaching", ("by",), ("to",)), ("learnt", "learning", ("by",), ("from",)), ("theft", "thefts", ("by",), ("from", "of")),
                                      ("fight", "fights", ("by", "a"), ("on", "b", "of")), ("joined", "joins", ("agent", "by", "who"), ("inst", "to")),
                                      ("admitted", "admits", ("person", "agent", "who"), ("inst", "by")), ("set out", "departed", ("agent",), ("to",))):
            for x in rec.get(key) or []:
                put(kind, name(x, *who), name(x, *other) if isinstance(x, dict) else None, x)
    for n, a in folk.items():
        if a.get("died") is not None:
            T["happenings"].append({"day": a["died"], "kind": "died", "who": n, "other": None, "detail": _js(a.get("cause"))})

    goods = collections.Counter()
    committed = {(s["step"], s["attempt"]) for s in run.rows("journal/steps.parquet", ["step", "attempt", "status"]) if s["status"] == "committed"}
    for c in run.stream("journal/changes.parquet", ["primitive", "day", "step", "attempt", "arguments", "cause", "result"], ("create", "destroy").__contains__):
        if (c["step"], c["attempt"]) not in committed:                      # a step begun again: what came of its first try never was
            continue
        a, gain = json.loads(c["arguments"]), c["primitive"] == "create"
        q = json.loads(c["result"] or "null")
        q = float(q if isinstance(q, (int, float)) and not isinstance(q, bool) else a.get("qty") or 0)
        if q > 0:
            goods[(c["day"], a["item"], gain, a.get("why") or "", (json.loads(c["cause"] or "null") or {}).get("actor"), a.get("dst") or a.get("src"))] += q
    for (d, item, gain, why, actor, store), q in goods.items():
        T["goods"].append({"day": d, "item": item, "gain": gain, "why": why, "source": source(gain, why, item) if food.get(item) else None,
                           "actor": actor, "store": store, "qty": round(q, 4), "meals": round(q * food.get(item, 0), 4)})
    for a in w.get("acts") or []:
        T["acts"].append({"day": a["day"], "actor": a["actor"], "verb": a.get("verb"), "craft": a.get("tech"), "for": a.get("for"), "node": a.get("node"),
                          "site": a.get("site"), "to": a.get("to"), "item": a.get("item"), "qty": float(a["qty"]) if a.get("qty") is not None else None})
    for n, ks in (w.get("know") or {}).items():
        for craft, k in (ks or {}).items():
            if isinstance(k, dict):
                tries = k.get("tries") or {}
                T["skills"].append({"name": n, "craft": craft, "level": k.get("level"), "skill": k.get("skill"), "source": k.get("source"), "since": k.get("since"),
                                    "peak": k.get("peak"), "done": tries.get("ok"), "failed": tries.get("failed")})
    for h, i in w["institutions"].items():
        T["households"].append({"id": h, "name": i.get("name"), "kind": i.get("kind"), "people": next((kin[m] for m in i.get("members") or [] if kin.get(m)), None)
                                or next((kin[x] for x, y in homes.items() if y == h and kin.get(x)), None), "members": _js(i.get("members") or []),
                                "head_first": head0.get(h), "head_last": head1.get(h), "heir": i.get("heir"), "order": _js(i.get("order")), "founded_in_run": h not in head0})
    for owner, b in (w.get("books") or {}).items():
        for r in b.get("rules") or []:
            T["rules"].append({"owner": owner, "n": r.get("n"), "rule": r.get("rule"), "words": r.get("words"), "set_by": r.get("set_by"), "set_day": r.get("set_day"), "all": _js(r)})
    offer_day = {o: r["day"] for r in reversed(log) for o in (r.get("offers") or {})}
    took = collections.defaultdict(list)
    for a in (w.get("agreements") or {}).values():
        took[a.get("offer")].append(a)
    for o, x in (w.get("offers") or {}).items():
        made = took.get(o) or []
        other = next((p for a in made for p in a.get("made_by") or [] if p != x.get("by")), None)
        T["trades"].append({"id": o, "day": offer_day.get(o), "node": x.get("node"), "by": x.get("by"), "to": x.get("to"), "taken_by": other, "give": _js(x.get("give")),
                            "get": _js(x.get("get")), "ended": "open" if x.get("open") else x.get("closed"), "taken": x.get("taken"),
                            "agreements": _js([a.get("status") for a in made]), "by_people": kin.get(x.get("by")), "taker_people": kin.get(other)})
    for n, m in (w.get("mind") or {}).items():
        for r in m.get("days") or []:
            T["diaries"].append({"day": r.get("day"), "name": n, **{k: _js(r.get(k) or []) for k in ("did", "said", "heard", "saw")}})
    facts = {"spec": spec, "meta": meta, "food": food, "last": last, "kin": kin, "log": log, "claims": {**(first.get("claims") or {}), **(w.get("claims") or {})},
             "first": first}
    return T, facts


MINORS = ("infant", "child")                   # unplayed: no model decides for them


# ---------------------------------------------------------------------- the chart file
def series(run: Published, T: dict, F: dict) -> dict:
    """A run in numbers a day (index 0 is day 0): for each group of one people, seat (head, other, child) and model, and for the world."""
    n = F["last"] + 1
    zero = lambda: [0] * n
    group_of, groups, spot, people = {}, {}, {}, {}                         # people: whose household it is, in a world of two peoples

    def group(day, name):
        g = group_of.get((day, name)) or group_of.get(name)
        return groups.setdefault(g, collections.defaultdict(zero)) if g else None
    for p in T["people"]:                                                   # one with no night at all: born and lost in one
        group_of[p["name"]] = (p["people"], "child" if p["stage"] in MINORS else "other", None if p["stage"] in MINORS else p["model"])
    for r in T["nights"]:
        g = (r["people"], "child", None) if r["stage"] in MINORS else (r["people"], "head" if r["head"] else "other", r["model"])
        group_of[(r["day"], r["name"])] = group_of[r["name"]] = g
        x = group(r["day"], r["name"])
        x["alive"][r["day"]] += r["alive"]
        x["missed"][r["day"]] += r["missed"]
        x["short"][r["day"]] += r["short"]
        if r["alive"]:
            h = spot.setdefault(r["household"] or "none", zero())
            h[r["day"]] += 1
            people.setdefault(r["household"] or "none", r["people"])
    for r in T["happenings"]:
        x = group(r["day"], r["who"]) if 0 <= (r["day"] if r["day"] is not None else -1) < n else None
        if x is None:
            continue
        key = {"born": "births", "died": "deaths", "conceived": "conceived", "pregnancy lost": "lost", "taught": "taught", "theft": "thefts", "learnt": "learnt"}.get(r["kind"])
        if key:
            x[key][r["day"]] += 1
        if r["kind"] == "died" and json.loads(r["detail"] or "null") in HUNGER:
            x["hunger_deaths"][r["day"]] += 1
    for a in T["acts"]:
        x = group(a["day"], a["actor"])
        if x is not None and 0 <= a["day"] < n:
            x["acts"][a["day"]] += 1
            x[f"act:{a['verb']}"][a["day"]] += 1
    home = {(r["day"], r["name"]): r["household"] for r in T["nights"]}
    own = {}                                                                # a store's household: who claims its building
    for c in F["claims"].values():
        thing = c.get("thing") or []
        if len(thing) == 2 and thing[0] == "building":
            own[thing[1]] = c.get("claimant")
    food, fuel, held = zero(), zero(), {}
    last_home = {}
    for r in sorted(T["nights"], key=lambda r: r["day"]):
        last_home[r["name"]] = r["household"]
    for r in run.rows("views/holdings.parquet"):
        d, m = r["day"], r["qty"] * F["food"].get(r["item"], 0)
        if not 0 <= d < n:
            continue
        if r["item"] == "firewood":
            fuel[d] += r["qty"]
        if m:
            food[d] += m
            kind, _, who = r["container"].partition(":")
            hh = (home.get((d, who)) or last_home.get(who)) if kind == "hands" else own.get(who)
            held.setdefault(hh if hh in spot else "none", zero())[d] += m
    flow = {}
    for r in T["goods"]:
        if r["meals"] and 0 <= r["day"] < n:
            flow.setdefault(("+" if r["gain"] else "-") + r["source"], zero())[r["day"]] += r["meals"]
    contact = {}                                                            # between two peoples: words, gifts, teaching, trades
    kin = F["kin"]

    def meet(kind, day, a, b):
        if kin.get(a) and kin.get(b) and kin[a] != kin[b] and day is not None and 0 <= day < n:
            contact.setdefault(kind, zero())[day] += 1
    if kin:
        for m in run.rows("views/messages.parquet") if run.has("views/messages.parquet") else []:
            if m.get("to"):
                meet("told", m["day"], m["from"], m["to"])
        for a in T["acts"]:
            if a["verb"] == "give":
                meet("gave", a["day"], a["actor"], a["to"])
        for t in T["trades"]:
            meet("traded", t["day"], t["by"], t["taken_by"])
        for h in T["happenings"]:
            if h["kind"] == "taught":
                meet("taught", h["day"], h["who"], h["other"])
    cost = [None] * n
    for r in F["log"]:
        cost[r["day"]] = r.get("cost_usd")
    rnd = lambda xs: [round(x, 2) if isinstance(x, float) else x for x in xs]
    return {"version": VERSION, "run": run.name, "days": n, "calendar": F["spec"].get("calendar"),
            "groups": [{"people": g[0], "seat": g[1], "model": g[2], **{k: rnd(v) for k, v in x.items()}} for g, x in sorted(groups.items(), key=str)],
            "food": rnd(food), "firewood": rnd(fuel), "food_flow": {k: rnd(v) for k, v in sorted(flow.items())}, "cost_usd": cost,
            "households": {h: {"people": people.get(h), "alive": v, "food": rnd(held.get(h, zero()))} for h, v in sorted(spot.items())}, "contact": contact}


# ---------------------------------------------------------------------- the catalogue
def _sha(x) -> str:
    return hashlib.sha256(json.dumps(x, sort_keys=True, default=str).encode()).hexdigest()[:12]


# what may differ between runs of one world: who plays, how long, the dice, and names
NOT_SETTINGS = {"name", "world", "seed", "days", "agents", "nodes", "roads", "buildings", "herds", "wild", "claims", "tree", "history", "made_by_maker", "skills", "peoples", "generated",
                "household_models", "child_model", "cast", "seat_models", "llm", "bots", "parcels", "containers", "land", "stores"}


def said(model) -> str:
    """claude-opus-5-6 -> Opus 5.6"""
    m = re.match(r"claude-([a-z]+)-(\d+)(?:-(\d{1,2}))?(?:-\d{6,})?$", str(model))
    return f"{m.group(1).title()} {m.group(2)}{'.' + m.group(3) if m.group(3) else ''}" if m else {"bot": "bots"}.get(model, str(model))


def cast(roles: dict) -> str:
    """Who plays, in words, for a title: "Ashfolk heads Fable 5.2, Reedfolk heads Opus 5.5, others Haiku 5.5"."""
    names = lambda ms: " and ".join(", ".join(said(m) for m in ms).rsplit(", ", 1))
    every = {m for x in roles.values() for ms in x.values() for m in ms}
    if len(every) == 1:
        return f"all {names(every)}"
    if len(every) > 3:
        return f"{len(every)} models"
    rest = {tuple(sorted(x.get("other") or ())) for x in roles.values() if x.get("other")}
    heads = {p: tuple(sorted(x.get("head") or ())) for p, x in roles.items()}
    if len(rest) == 1 and set(heads.values()) == rest:
        return f"a mix of {names(sorted(every))}"
    if len(rest) == 1:                                                      # the same models under every people's heads
        lead = [f"heads {names(next(iter(heads.values())))}"] if len(set(heads.values())) == 1 else [f"{p} heads {names(h)}" for p, h in heads.items() if h and h not in rest]
        return ", ".join([*lead, f"others {names(next(iter(rest)))}"])
    return ", ".join(f"{p} {names(sorted({m for ms in x.values() for m in ms}))}" for p, x in roles.items())


def entry(run: Published, T: dict, F: dict, C: dict) -> dict:
    """The run's line in the catalogue: what it was, how it went, and what makes it comparable (compare() adds which runs are)."""
    spec = F["spec"]
    who = {n: {k: a.get(k) for k in ("household", "born", "stage", "sex", "partner")} for n, a in (spec.get("agents") or {}).items()}
    world = _sha([spec.get("nodes"), spec.get("roads"), spec.get("buildings"), spec.get("herds"), who])
    settings = {k: v for k, v in spec.items() if k not in NOT_SETTINGS}
    roles = {}                                                              # who played whom at the start: {people: {head, other: [models]}}
    for n, a in F["first"]["people"].items():
        if a.get("model") and a.get("stage") not in MINORS:
            seat = "head" if any((i.get("offices") or {}).get("head") == n for i in F["first"]["institutions"].values()) else "other"
            roles.setdefault(F["kin"].get(n) or "all", {}).setdefault(seat, collections.Counter())[a["model"]] += 1
    prov = json.loads(F["meta"].get("provenance") or "{}")
    total = lambda k: sum(sum(g.get(k, [])) for g in C["groups"])
    days, person_days = C["days"], sum(sum(g["alive"]) for g in C["groups"])
    roles = {p: {s: [m for m, _ in c.most_common()] for s, c in x.items()} for p, x in sorted(roles.items())}
    started = min(r["started"] for r in run.rows("journal/steps.parquet", ["started"]))
    from cybertron2.engine import naming as NM
    from cybertron2.engine import branch as BR
    from cybertron2.infra import versions as VN
    segments = [BR.parent_of(s["kind"], s["parent"]) for s in run.rows("journal/segments.parquet", ["kind", "parent"])]
    parent = next((p for p in reversed(segments) if p), None)
    return {"name": run.name, "run_id": NM._identity(F["meta"], started), "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(started)), "cast": cast(roles),
            "declared": json.loads(F["meta"].get("experiment") or "null"),
            "parent": {"run": Path(parent["run"]).name, "id": parent.get("id"), "step": parent.get("step")} if parent else None, "world_name": spec.get("name"), "world": world, "place": next(iter(spec.get("nodes") or {}), None), "seed": spec.get("seed"),
            "generated_seed": (spec.get("generated") or {}).get("seed"), "settings": _sha(settings), "packs": spec.get("packs"),
            "craft_lines": bool(spec.get("craft_lines")), "planned_days": spec.get("days"), "days": days, "finished": days >= int(spec.get("days") or 0),
            "peoples": sorted({p for p in F["kin"].values() if p}), "roles": roles,
            "engine": {"git": prov.get("git"), "tag": prov.get("tag"), "dirty": prov.get("dirty"), "code": prov.get("code_sha"),
                       "files": VN.mark(prov.get("modules"))},                       # its numbered version is worked out from this (write_catalog)
            "world_schema": json.loads(F["meta"].get("world_schema") or "0"),
            "people_first": len(F["first"]["people"]), "alive_last": sum(g["alive"][-1] for g in C["groups"]), "births": total("births"), "deaths": total("deaths"),
            "hunger_deaths": total("hunger_deaths"), "conceived": total("conceived"), "person_days": person_days, "missed": total("missed"),
            "missed_per_10": round(10 * total("missed") / person_days, 3) if person_days else None, "cost_usd": next((c for c in reversed(C["cost_usd"]) if c is not None), None)}


def compare(runs: list) -> list:
    """Which runs compare with which, worked out from what each was: in one world (the same places, people and stock), `repeats` are the
    same models and settings (another seed, or run again), `swaps` give two peoples each other's models, and `references` are those
    played wholly by Haiku, the null arm. The engine may differ: each entry's `engine` and `settings` say so, and a chart should."""
    by = collections.defaultdict(list)
    for r in runs:
        by[r["world"]].append(r)
    models = lambda r: {m for p in r["roles"].values() for ms in p.values() for m in ms}
    for r in runs:
        same = [x for x in by[r["world"]] if x["name"] != r["name"]]
        kinds = list(r["roles"].values())
        flipped = dict(zip(r["roles"], reversed(kinds), strict=True)) if len(kinds) == 2 and kinds[0] != kinds[1] else None
        r["repeats"] = sorted(x["name"] for x in same if x["roles"] == r["roles"] and x["settings"] == r["settings"])
        r["swaps"] = sorted(x["name"] for x in same if flipped and x["roles"] == flipped)
        r["references"] = sorted(x["name"] for x in same if models(x) and all("haiku" in m for m in models(x)))
    return sorted(runs, key=lambda r: r["name"])


# ---------------------------------------------------------------------- writing and publishing
def write(run: Published, out, exported=None) -> dict:
    """The run's tables and chart file, under `out` at their paths in the dataset; its catalogue line."""
    import pyarrow as pa
    import pyarrow.parquet as pq
    T, F = build(run)
    C = series(run, T, F)
    dest = Path(out) / FOLDER / run.name / "tables"
    dest.mkdir(parents=True, exist_ok=True)
    index = {"version": VERSION, "run": run.name, "of": exported, "built": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "tables": {}}
    for name, rows in T.items():
        t = pa.Table.from_pylist(rows) if rows else pa.table({})
        pq.write_table(t, dest / f"{name}.parquet", compression="zstd")
        index["tables"][name] = {"rows": len(rows), "columns": t.schema.names, "about": TABLES[name]}
    (dest / "index.json").write_text(json.dumps(index, indent=1))
    f = Path(out) / CHARTS / f"{run.name}.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(C, separators=(",", ":")))
    return entry(run, T, F, C) | {"of": exported}


def put_up(repo: str, out: Path, entries, names: list, message=None) -> None:
    """These runs' tables and chart files, with the catalogue, in one commit. The catalogue is the one there at that moment with these runs put
    in, and the commit is refused (and done again) if the dataset moved meanwhile: two machines publishing at once lose nothing. `entries` may
    instead be a function from the lines there to all the lines."""
    from huggingface_hub import HfApi, hf_hub_download
    from huggingface_hub.errors import EntryNotFoundError, HfHubHTTPError

    from cybertron2.engine import card as CD
    api = HfApi()
    for i in range(8):
        sha = api.dataset_info(repo).sha
        try:
            old = json.loads(Path(hf_hub_download(repo_id=repo, filename=f"{CHARTS}/catalog.json", repo_type="dataset", revision=sha)).read_text())["runs"]
        except EntryNotFoundError:                                          # none yet (any other failure stops: never an emptied catalogue)
            old = []
        there = {x["name"]: x for x in old}
        write_catalog(out, entries(there) if callable(entries) else there | entries)
        together(repo, sha, out, [x["name"] for x in json.loads((out / CHARTS / "catalog.json").read_text())["runs"]])
        front = []
        try:
            (out / "README.md").write_text(CD.now(repo, sha, json.loads((out / CHARTS / "catalog.json").read_text())["runs"]))
            front = ["README.md"]
        except Exception as e:                                              # noqa: BLE001 (the front page never holds back a run's data)
            print(f"the dataset's front page was not written: {type(e).__name__}: {e}\n  try again: python -m cybertron2.engine card --push", flush=True)
        try:
            api.upload_folder(repo_id=repo, repo_type="dataset", folder_path=str(out), parent_commit=sha, commit_message=message or f"tables and charts ({len(names)} runs: {', '.join(names)[:120]})",
                              allow_patterns=[f"{FOLDER}/{n}/tables/*" for n in names] + [f"{CHARTS}/{n}.json" for n in names] + [f"{CHARTS}/catalog.json", f"{CHARTS}/all.json", *front])
            return
        except HfHubHTTPError as e:
            if getattr(e.response, "status_code", None) not in (409, 412) or i == 7:
                raise
            time.sleep(1 + 2 * i)


APART = ("households", "contact")              # of a chart file, what only a run's own page draws: half its size


def together(repo: str, sha: str, out: Path, names: list) -> None:
    """Every run's chart file in one (charts/all.json): the one there, with the files in `out` put in, and read from the dataset the files of
    runs it lacks (all of them the first time)."""
    from concurrent.futures import ThreadPoolExecutor

    from huggingface_hub import hf_hub_download
    from huggingface_hub.errors import EntryNotFoundError

    def there(f):
        try:
            return json.loads(Path(hf_hub_download(repo_id=repo, filename=f"{CHARTS}/{f}.json", repo_type="dataset", revision=sha)).read_text())
        except EntryNotFoundError:                                          # (a run may have tables and no chart)
            return None
    old = there("all") or {}

    def one(n):
        f = Path(out) / CHARTS / f"{n}.json"
        c = json.loads(f.read_text()) if f.exists() else old[n] if n in old else there(n)
        return c and {k: v for k, v in c.items() if k not in APART}
    with ThreadPoolExecutor(4) as ex:
        got = dict(zip(names, ex.map(one, names), strict=True))
    (Path(out) / CHARTS / "all.json").write_text(json.dumps({n: c for n, c in sorted(got.items()) if c}, separators=(",", ":"), ensure_ascii=False))


def write_catalog(out, entries: dict) -> None:
    from cybertron2.infra import versions as VN
    VN.number(entries.values())
    f = Path(out) / CHARTS / "catalog.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({"version": VERSION, "built": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "runs": compare(list(entries.values()))}, separators=(",", ":")))


def after_publish(root: Path, names: list, private: list, repo: str, push: bool = True) -> dict:
    """The tables and charts of runs just exported under `root` (already redacted), scanned again, and up."""
    from cybertron2.engine import exchange as EX
    out, entries = Path(root).parent / "tables", {}
    for n in names:
        if (Path(root) / n / "manifest.json").exists():                    # (a run from before the journal has none)
            entries[n] = write(Published(Path(root) / n), out, json.loads((Path(root) / n / "manifest.json").read_text())["exported"])
    hits = EX.scan(out, private) if private and entries else []
    if hits:
        raise RuntimeError(f"privacy gate: private strings found in {hits[:5]}: no tables uploaded")
    if entries and push:
        put_up(repo, out, entries, list(entries))
    elif entries:
        write_catalog(out, entries)
    return entries


def versions(out=None, repo=None) -> dict:
    """The engine version on every line of the published catalogue, lines from before the mark was kept included. Nothing else changes; a run
    whose version was numbered after it was published gets it here, or with the next run published."""
    import tempfile
    import urllib.request

    from cybertron2.infra import publish as P
    from cybertron2.infra import versions as VN
    repo = repo or P.default_repo()
    if not VN.versions():
        raise SystemExit("the versions (docs/cybertron2/engine_versions) are not here")
    base, now = f"https://huggingface.co/datasets/{repo}/resolve/main", {}

    def lines(there):
        now.clear()
        now.update(there)
        VN.fill(there.values(), base)
        return there
    if out:
        write_catalog(out, lines({x["name"]: x for x in json.loads(urllib.request.urlopen(f"{base}/{CHARTS}/catalog.json", timeout=60).read())["runs"]}))
    else:
        put_up(repo, Path(tempfile.mkdtemp(prefix="versions_")), lines, [], "each run's engine version in the catalogue")
    count = collections.Counter(r["engine"].get("version") or "no numbered version" for r in now.values())
    print(", ".join(f"{v}: {n}" for v, n in sorted(count.items())))
    return now


def _job(base: str, revision_fs: bool, out: str, exported) -> dict:
    from huggingface_hub import HfFileSystem
    return write(Published(base, HfFileSystem() if revision_fs else None), out, exported)


HEAVY = 4e8                                    # bytes in one group of checkpoints: reading it takes about five times as much memory


def _largest_group(fs, base) -> int:
    import pyarrow.parquet as pq
    with fs.open(f"{base}/journal/checkpoints.parquet", block_size=1 << 18) as f:
        m = pq.ParquetFile(f).metadata
        return max((m.row_group(i).total_byte_size for i in range(m.num_row_groups)), default=0)


def backfill(names=None, out=None, force=False, repo=None, jobs=3, batch=20) -> None:
    """Tables and charts for runs already published, read from the dataset; uploaded in batches unless `out` is given."""
    import tempfile
    from concurrent.futures import ProcessPoolExecutor, as_completed

    from huggingface_hub import HfApi, HfFileSystem

    from cybertron2.engine import exchange as EX
    from cybertron2.infra import publish as P
    repo, push = repo or P.default_repo(), out is None
    out = Path(out or tempfile.mkdtemp(prefix="tables_"))
    sha = HfApi().dataset_info(repo).sha
    fs, base = HfFileSystem(), f"datasets/{repo}@{sha}"
    mans = [p for p in fs.glob(f"{base}/{FOLDER}/*/manifest.json")]
    exported = {p.split("/")[-2]: json.loads(x)["exported"] for p, x in zip(mans, [fs.cat(p) for p in mans], strict=True)}
    try:
        have = {x["name"]: x.get("of") for x in json.loads(fs.cat(f"{base}/{CHARTS}/catalog.json"))["runs"]}
    except FileNotFoundError:
        have = {}
    todo = [n for n in (names or sorted(exported)) if force or have.get(n) != exported[n]]
    print(f"{len(todo)} of {len(exported)} runs to build", flush=True)
    done, failed = {}, []

    def send():
        if done and push:
            hits = EX.scan(out, EX._private())
            if hits:
                raise SystemExit(f"privacy gate: private strings found in {hits[:5]}: nothing uploaded")
            put_up(repo, out, done, list(done))
            print(f"  uploaded {len(done)}", flush=True)
            done.clear()
    everything = {}
    big = {n for n in todo if _largest_group(fs, f"{base}/{FOLDER}/{n}") > HEAVY}    # these need gigabytes of memory each: one at a time, last
    for some, k in ((set(todo) - big, jobs), (big, 1)):
        with ProcessPoolExecutor(max_workers=k, max_tasks_per_child=1) as ex:
            fut = {ex.submit(_job, f"{base}/{FOLDER}/{n}", True, str(out), exported[n]): n for n in sorted(some)}
            for f in as_completed(fut):
                try:
                    everything[fut[f]] = done[fut[f]] = f.result()
                    print(f"  {fut[f]}", flush=True)
                except Exception as e:                                      # noqa: BLE001 (one run's failure does not stop the rest)
                    failed.append(fut[f])
                    print(f"  {fut[f]}: FAILED {type(e).__name__}: {e}", flush=True)
                if len(done) >= batch:
                    send()
    send()
    if not push:
        write_catalog(out, everything)
    print(f"built {len(everything)}, failed {len(failed)}{': ' + ', '.join(failed) if failed else ''}", flush=True)
