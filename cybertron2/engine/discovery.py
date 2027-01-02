"""Coming up with new things (proposals/new_ideas.md; DD-25 to DD-30; thread WD-6): the feature unit of discovery. A trial, behind the
pack `discovery`: a world without it is untouched.

- **A finding** is one thing a person may come to know: an aim ("copper could be got out of stone"), a piece ("this green stone holds
  metal") or a knack. It says what brings it (`triggers`), what it strictly needs (`always`, and any one set of `one_of`), what helps,
  and the leads it may give. **A craft** is the findings that make it up; when a person holds its aim, its pieces and its knack they
  have a rough idea of it, and learning.py takes over.
- **Chances** (all first guesses): a finding's rarity sets one total for its broad triggers, shared among them, so more triggers
  change where it comes from and hardly how often. Niche triggers state their own chance: they are rare and strong. Repeats count one
  of three ways: same, grows, fades.
- **Two acts:** consider (a unit) and experiment (two units, and a little of what is tried). What a person means by their words is
  judged by one language model, the same for everyone, that only names the findings their words come near and how near
  (`match`); chance, needs and things at hand are the engine's. Its answers are in the journal.
- **Each night** (`settle`): at most one finding and one lead a person comes unasked; the aim of a craft dawns on those who hold
  its pieces.

State, per person, in their mind's store (`ideas`): found {id: {day, how}}, n {trigger: times}, tried [..], leads [..], log [..].
The data: rows/discoveries.py. Every chance is a keyed draw, so a run replays."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field

PACK = "discovery"
RARITY = ("plain", "usual", "rare", "very rare")
DAILY = {"plain": 0.5, "usual": 0.2, "rare": 0.08, "very rare": 0.03}            # all broad triggers together, each met once a day
TRY = {"plain": 0.7, "usual": 0.45, "rare": 0.25, "very rare": 0.12}             # a fitting experiment
THINK = {"plain": 0.7, "usual": 0.4, "rare": 0.2, "very rare": 0.08}             # considering just that
SEE = {"plain": 0.4, "usual": 0.25, "rare": 0.12, "very rare": 0.05}             # a finished thing before one's eyes
NEAR = {"exactly": 1.0, "closely": 0.7, "loosely": 0.25}
DAWN = {"all": 0.2, "all but one": 0.02, "some": 0.003}                          # DD-30
UNASKED = 0.2                                                                     # the most a night brings of itself, all findings together
HELP_MOST = 5.0
FOLLOWED = 1.5                                                                   # an experiment that follows a lead one had
UNITS = {"consider": 1, "experiment": 2}
KINDS = {"heat": "heat or burn it", "wet": "wet, soak or boil it", "leave": "leave it a while and look again",
         "break": "break, grind or take it apart", "join": "join or mix it with another thing",
         "shape": "cut, bend, twist, weave or beat it", "try": "try it on a beast, the land or the water"}
BACK = 3                                                                         # days two things may lie apart and still be joined
MATCHER = "claude-sonnet-5-6"


@dataclass(frozen=True)
class Trigger:
    """What may bring a finding. `of`: any of these (act:<craft>, do:<act>, item:<good>, a try's kind). `when`: all of these tags too
    (season:, cover:). `sense`: words in what one noticed today. `near`: and any of these within the last BACK days."""
    kind: str                                    # act | stopped | sense | try | see | held
    of: tuple = ()
    when: tuple = ()
    sense: str = ""
    near: tuple = ()
    chance: float | None = None                  # None: its share of the rarity's total (broad); a number: niche
    repeat: str = "same"                         # same | grows | fades
    words: str = ""                              # "As you ...": how it came


@dataclass(frozen=True)
class Lead:
    """A wondering of what to try next: never the answer."""
    words: str
    kind: str                                    # one of KINDS
    chance: float = 0.3


@dataclass(frozen=True)
class Finding:
    id: str
    kind: str                                    # aim | piece | knack
    name: str                                    # how one refers to it
    says: str                                    # what one now knows, or sees could be done
    about: str                                   # for the matcher only: what it is in full, and how people might come at it
    rarity: str
    triggers: tuple = ()
    always: tuple = ()                           # findings, or craft:<name>
    one_of: tuple = ()                           # sets of the same; any one of them
    helps: tuple = ()                            # ((finding or craft:<name>, times), ...)
    leads: tuple = ()


@dataclass(frozen=True)
class Craft:
    """What makes up a craft: its aim, the pieces always needed, sets of which any one will do, and a knack."""
    tech: str
    aim: str
    always: tuple = ()
    one_of: tuple = ()
    knack: str | None = None
    lands: str = "rough"                         # the level it gives; "capable" where there is nothing to it but the idea


FINDINGS: dict = {}
CRAFTS: dict = {}
# The use of a thing comes with the thing (Zach, 2 Jan): {craft of using it: (craft of making it, the thing)}. Whoever can make one, or
# has one in hand, can use it: there is nothing more to discover.
USES = {"trap in water": ("wicker trap", "wicker trap"), "gill net": ("gill nets", "gill net"), "set line": ("set lines", "set line"),
        "plough": ("wooden plough", "wooden plough")}


class DiscoveryError(ValueError):
    """A finding or a craft that cannot be reached, or names what is not there (checked at load)."""


def check(findings=None, crafts=None, techniques=None) -> list:
    """Raises for what is broken; returns the rows whose number of routes does not fit their rarity, for a person to look at (DD-28)."""
    from cybertron2.engine.data import TECHNIQUES
    F, C, T = findings or FINDINGS, crafts or CRAFTS, techniques or TECHNIQUES
    def known(x, where):
        if x.startswith("craft:"):
            if x[6:] not in T:
                raise DiscoveryError(f"{where}: no craft {x[6:]!r}")
        elif x not in F:
            raise DiscoveryError(f"{where}: no finding {x!r}")
    for i, f in F.items():
        if f.rarity not in RARITY or f.kind not in ("aim", "piece", "knack"):
            raise DiscoveryError(f"{i}: rarity {f.rarity!r}, kind {f.kind!r}")
        for x in f.always + tuple(y for s in f.one_of for y in s) + tuple(h for h, _ in f.helps):
            known(x, i)
        for t in f.triggers:
            if t.repeat not in ("same", "grows", "fades"):
                raise DiscoveryError(f"{i}: repeat {t.repeat!r}")
            for o in t.of + t.near:
                if o.startswith("act:") and o[4:] not in T:
                    raise DiscoveryError(f"{i}: a trigger names no craft {o[4:]!r}")
                if t.kind == "try" and o.split(":")[0] not in KINDS:
                    raise DiscoveryError(f"{i}: no kind of experiment {o!r}")
        if not f.triggers:
            raise DiscoveryError(f"{i}: nothing brings it")
        for ld in f.leads:
            if ld.kind not in KINDS:
                raise DiscoveryError(f"{i}: a lead to no kind of experiment ({ld.kind!r})")
    for t, c in C.items():
        if t not in T:
            raise DiscoveryError(f"craft {t!r} is not in the engine")
        for x in (c.aim,) + c.always + tuple(y for s in c.one_of for y in s) + ((c.knack,) if c.knack else ()):
            known(x, t)
    have, more = {f"craft:{t}" for t in T if t not in C and t not in USES}, True                     # can everything be reached from what all know
    while more:
        more = False
        ok = lambda al, one: all(x in have for x in al) and (not one or any(all(x in have for x in s) for s in one))
        for i, f in F.items():
            acts = [t for t in f.triggers if t.kind in ("try", "sense", "see", "stopped", "held")
                    or any(not o.startswith("act:") or f"craft:{o[4:]}" in have for o in t.of)]
            if i not in have and ok(f.always, f.one_of) and acts:
                have.add(i)
                more = True
        for t, (m, _) in USES.items():
            if f"craft:{t}" not in have and f"craft:{m}" in have:
                have.add(f"craft:{t}")
                more = True
        for t, c in C.items():
            if f"craft:{t}" not in have and ok((c.aim,) + c.always + ((c.knack,) if c.knack else ()), c.one_of):
                have.add(f"craft:{t}")
                more = True
    lost = [i for i in F if i not in have] + [t for t, (m, _) in USES.items() if f"craft:{m}" not in have and m not in C] + [t for t in C if f"craft:{t}" not in have]
    if lost:
        raise DiscoveryError(f"never reached: {', '.join(lost)}")
    band = {"plain": (3, 99), "usual": (3, 10), "rare": (2, 8), "very rare": (1, 5)}
    n = {i: sum(max(1, len(t.of)) if t.kind == "act" else 1 for t in f.triggers) for i, f in F.items()}
    return [f"{i}: {n[i]} routes for a {f.rarity} finding" for i, f in F.items() if f.kind != "knack" and not band[f.rarity][0] <= n[i] <= band[f.rarity][1]]


# ---------------------------------------------------------------------- the person's own
def on(packs) -> bool:
    return PACK in (packs or ())


def store(w, name) -> dict:
    return w.s["mind"][name].setdefault("ideas", {"found": {}, "n": {}, "tried": [], "leads": [], "log": [], "recent": []})


def setting(w, key, default):
    return ((w.spec.get("discovery") or {}) if isinstance(w.spec.get("discovery"), dict) else {}).get(key, default)


def holds(w, name, x) -> bool:
    if x.startswith("craft:"):
        from cybertron2.engine import knowledge as KN
        return KN.basic(x[6:], w.packs) or (w.s["know"].get(name) or {}).get(x[6:], {}).get("level") in ("rough", "capable", "known")
    return x in store(w, name)["found"]


def met(w, name, always, one_of) -> bool:
    return all(holds(w, name, x) for x in always) and (not one_of or any(all(holds(w, name, x) for x in s) for s in one_of))


def pieces(c: Craft) -> tuple:
    return c.always


def have_all(w, name, c: Craft) -> bool:
    return met(w, name, c.always, c.one_of)


def crafts_live(w) -> dict:
    from cybertron2.engine import packs as PK
    from cybertron2.engine.data import TECHNIQUES
    return {t: c for t, c in CRAFTS.items() if PK.on(TECHNIQUES[t], w.packs) and grounded(w, t)}


def grounded(w, tech) -> bool:
    """Whether this world holds what a craft rests on: its ground, its seam or spring, the beasts' sites, and the fitting it is done at.
    What cannot be done anywhere is not there to be found."""
    from cybertron2.engine.data import FITTINGS, TECHNIQUES
    t, ps = TECHNIQUES[tech], w.s["parcels"].values()
    at, draws = t.get("at") or {}, t.get("draws")
    if at.get("covers") and not any(p["cover"] in at["covers"] for p in ps):
        return False
    if draws in ("seam", "quarry") and not any(draws in p["res"] for p in ps):
        return False
    if (FITTINGS.get(tech) or {}).get("spring") and not any(FITTINGS[tech]["spring"] in p["res"] for p in ps):
        return False
    if draws == "site" and not (w.s.get("wild") or {}).get("sites"):
        return False
    if draws == "herd" and not any(h["count"] > 0 for h in w.s["herds"].values()):
        return False
    if any(f in CRAFTS and not grounded(w, f) for f in at.get("fittings") or []):
        return False
    return all(grounded(w, x[6:]) for x in CRAFTS[tech].always if x.startswith("craft:") and x[6:] in CRAFTS)


def _done(w, name, tech) -> bool:
    return (w.s["know"].get(name) or {}).get(tech, {}).get("level") in ("rough", "capable", "known")


def live(w) -> dict:
    """The findings of this world: those some craft of it uses, or that lead to one."""
    keep, more = set(), [x for c in crafts_live(w).values() for x in (c.aim,) + c.always + tuple(y for s in c.one_of for y in s)
                         + ((c.knack,) if c.knack else ())]
    while more:
        x = more.pop()
        if x in keep or x.startswith("craft:"):
            continue
        keep.add(x)
        more += list(FINDINGS[x].always) + [y for s in FINDINGS[x].one_of for y in s]
    return {i: f for i, f in FINDINGS.items() if i in keep}


def give(w, name, fid, how) -> list:
    """A finding now held, and any craft it completes. Returns the lines to tell."""
    s, f = store(w, name), FINDINGS[fid]
    if fid in s["found"]:
        return []
    s["found"][fid] = {"day": w.d, "how": how}
    s["n"] = {k: v for k, v in s["n"].items() if "fades" not in k}                   # something changed: a stale thought is fresh again
    s["log"].append({"day": w.d, "what": "found", "id": fid, "how": how})
    return [f"{f.says}" + (f' (You think of this as "{f.name}".)' if f.kind == "aim" else "")] + complete(w, name)


def complete(w, name) -> list:
    """Each craft whose aim, pieces and knack are all held becomes one the person has a rough idea of."""
    from cybertron2.engine import knowledge as KN
    out = []
    for t, c in crafts_live(w).items():
        if _done(w, name, t) or not holds(w, name, c.aim) or not have_all(w, name, c) or (c.knack and not holds(w, name, c.knack)):
            continue
        KN._set(w, name, t, c.lands, "you worked it out")
        store(w, name)["log"].append({"day": w.d, "what": "craft", "id": t})
        out.append(f"You see now how it could be done, and can try it: {KN.label(t)}.")
    return out + uses(w, name)


def uses(w, name) -> list:
    """What one can make, or has in hand, one can use."""
    from cybertron2.engine import knowledge as KN, packs as PK
    from cybertron2.engine.data import TECHNIQUES
    from cybertron2.engine.here import Here
    out, hands = [], Here(w, name).carried() if w.at(name) is not None else {}
    for t, (maker, item) in USES.items():
        if _done(w, name, t) or not PK.on(TECHNIQUES[t], w.packs) or not (holds(w, name, f"craft:{maker}") or hands.get(item, 0) > 0):
            continue
        KN._set(w, name, t, "capable", "it is plain from the thing itself")
        out.append(f"You can see how it is used: {KN.label(t)}.")
    return out


# ---------------------------------------------------------------------- chances
def _shape(repeat, k) -> float:
    return 1.0 if repeat == "same" else max(0.125, 0.5 ** k) if repeat == "fades" else min(3.0, 1 / 3 + k * (8 / 3) / 20)


def _helped(w, name, f) -> float:
    x = 1.0
    for h, v in f.helps:
        x *= v if holds(w, name, h) else 1.0
    if f.kind == "piece" and any(f.id in c.always + tuple(y for s in c.one_of for y in s) and c.aim in store(w, name)["found"] for c in CRAFTS.values()):
        x *= 3.0                                                                   # one knows what one is after
    return min(HELP_MOST, x)


def _draw(w, name, *key) -> float:
    return w.rng("discovery", w.d, name, *key).random()


def _count(s, key) -> int:
    k = s["n"].get(key, 0)
    s["n"][key] = k + 1
    return k


# ---------------------------------------------------------------------- what happened to one today
def tags(w, name, a, res) -> set:
    """What an act done was: its craft, its verb, the goods it names or gives, the ground and the season."""
    from cybertron2.engine import shapes as SH
    from cybertron2.engine.data import ITEMS, TECHNIQUES
    from cybertron2.engine.here import Mind
    mind = Mind(w, name)
    do, what = str(a.get("do") or "").lower(), str(a.get("what") or "")
    t = SH.craft_in(mind, what) if what else None
    t = t or SH.craft_in(mind, do)
    out = {f"do:{do}", f"season:{w.calendar()['season']}"}
    if t and t in TECHNIQUES:
        out |= {f"act:{t}", f"do:{TECHNIQUES[t].get('verb')}"}
        g = TECHNIQUES[t].get("gives")
        out |= {f"item:{g}"} if isinstance(g, str) else {f"item:{x}" for x in (g or {})}
    low = f" {res} {a.get('item') or ''} {a.get('thing') or ''} ".lower()
    out |= {f"item:{i}" for i in ITEMS if re.search(rf"\b{re.escape(i)}\b", low)}
    at = str(a.get("at") or "").lower()
    for p in w.s["parcels"].values():
        if at and p.get("name", "").lower().removeprefix("the ") in at:
            out.add(f"cover:{p['cover']}")
    return out


def did(w, name, a, res) -> None:
    """After each act: what it was, kept for the night and for the days after it."""
    if not on(w.packs) or str(a.get("do") or "").lower() in UNITS:
        return
    s = store(w, name)
    if res.startswith("Refused") or res.startswith("Not done"):
        if re.search(r"too heavy|cannot carry|more than you can carry|it needs \d|you have .* to hand", res):    # the world's no, never the form's
            s["recent"].append([w.d, "stopped", sorted({f"do:{str(a.get('do') or '').lower()}"}), res[:200]])
        return
    s["recent"].append([w.d, "act", sorted(tags(w, name, a, res)), ""])


def _noticed(w, name) -> str:
    t = w.s["mind"][name]["today"]
    out = []
    for k in ("dawn", "notice", "concerned", "glimpse", "felt", "attended"):
        v = t.get(k)
        for x in (v if isinstance(v, list) else [v] if v else []):
            out.append(x if isinstance(x, str) else json.dumps(x))
    return " ".join(out).lower()


def _seen_goods(w, name) -> set:
    from cybertron2.engine.here import Here
    here = Here(w, name)
    return {i for i, q in here.carried().items() if q > 0} | {i for c in here.takeable() for i, q in here.contents(c).items() if q > 0}


def _happened(w, name, s, f, t: Trigger, seen, goods) -> int:
    """How many times this trigger was met today."""
    now = [r for r in s["recent"] if r[0] == w.d]
    tagged = {x for r in s["recent"] for x in r[2]}
    if t.near and not any(x in tagged for x in t.near):
        return 0
    if t.sense and not re.search(t.sense, seen):
        return 0
    if t.kind == "sense":
        return int(all(x == f"season:{w.calendar()['season']}" for x in t.when))
    if t.kind == "see":
        return int(any(x.removeprefix("item:") in goods for x in t.of))
    if t.kind == "held":
        return int(all(holds(w, name, x) for x in t.of))
    if t.kind == "stopped":
        return sum(1 for r in now if r[1] == "stopped" and (not t.of or set(t.of) & set(r[2])))
    if t.kind == "act":
        return sum(1 for r in now if r[1] == "act" and set(t.of) & set(r[2]) and set(t.when) <= set(r[2]))
    return 0


def settle(w, today) -> dict:
    """The night's reckoning: for each person at most one finding, and one lead. {name: [lines]}."""
    if not on(w.packs):
        return {}
    out, F = {}, live(w)
    dial = float(setting(w, "dial", 1.0))
    for name in w.agents_acting():
        if not w.s["people"][name]["alive"] or w.at(name) is None:
            continue
        s, lines = store(w, name), uses(w, name)
        s["recent"] = [r for r in s["recent"] if r[0] > w.d - BACK]
        from cybertron2.engine import knowledge as KN
        for t, c in crafts_live(w).items():                                        # a craft seen done or heard of: one knows it can be
            lv = (w.s["know"].get(name) or {}).get(t, {}).get("level")
            if lv == "aware" and c.aim not in s["found"]:
                lines += give(w, name, c.aim, str(w.s["know"][name][t].get("source") or "heard of it"))
        seen, goods = _noticed(w, name), _seen_goods(w, name)
        odds = {}                                                                 # finding: (its chance tonight, how it came)
        for i, f in F.items():
            if i in s["found"] or f.kind == "knack" or not met(w, name, f.always, f.one_of):
                continue
            broad = sum(1 for t in f.triggers for _ in range(max(1, len(t.of)) if t.kind == "act" else 1) if t.chance is None and t.kind != "try")
            for k, t in enumerate(f.triggers):
                if t.kind == "try":
                    continue
                for _ in range(min(3, _happened(w, name, s, f, t, seen, goods))):
                    base = t.chance if t.chance is not None else SEE[f.rarity] if t.kind == "see" else DAILY[f.rarity] / max(1, broad)
                    p = min(0.9, base * _shape(t.repeat, _count(s, f"{i}|{k}|{t.repeat}")) * _helped(w, name, f))
                    was, how, most = odds.get(i, (0.0, "", 0.0))
                    odds[i] = (was + p - was * p, (t.words or "It came to you") if p > most else how, max(p, most))
        come = None
        for t, c in crafts_live(w).items():                                        # the aim dawns (DD-30)
            if c.aim in s["found"] or not met(w, name, FINDINGS[c.aim].always, FINDINGS[c.aim].one_of):
                continue
            need = [x for x in c.always if not x.startswith("craft:")]
            got = sum(holds(w, name, x) for x in need)
            if not got:
                continue
            p = DAWN["all"] if have_all(w, name, c) else DAWN["all but one"] if got >= len(need) - 1 and len(need) > 1 else DAWN["some"]
            if come is None and _draw(w, name, "dawn", t) < dial * p:
                come = (c.aim, "It came together in your mind")
        total = sum(x[0] for x in odds.values())                                  # unasked, something comes about one night in five at
        if come is None and odds and _draw(w, name, "tonight") < dial * min(UNASKED, total):        # most, however many could
            r = _draw(w, name, "which") * total
            for i, (p, how, _) in odds.items():
                r -= p
                if r <= 0:
                    break
            come = (i, how)
        if come:
            got = give(w, name, *come)
            lines += [f"{come[1]}: {got[0]}"] + got[1:] if got else []
        ld = _lead(w, name, F, "night", 0.15)
        if ld and not come:
            lines.append(ld)
        if lines:
            out[name] = lines
    return out


def _lead(w, name, F, why, times=1.0) -> str:
    """A wondering toward a piece not yet held of something one is working on."""
    s = store(w, name)
    for c in crafts_live(w).values():
        if c.aim not in s["found"] or have_all(w, name, c) and (not c.knack or holds(w, name, c.knack)):
            continue
        for x in c.always + tuple(y for o in c.one_of[:1] for y in o) + ((c.knack,) if c.knack else ()):
            if x.startswith("craft:") or x in s["found"]:
                continue
            for k, ld in enumerate(FINDINGS[x].leads):
                if ld.words in [y["words"] for y in s["leads"]]:
                    continue
                if _draw(w, name, "lead", why, x, k) < ld.chance * times:
                    s["leads"].append({"day": w.d, "toward": c.aim, "for": x, "words": ld.words, "kind": ld.kind})
                    return f"You find yourself wondering: {ld.words}"
    return ""


# ---------------------------------------------------------------------- what a person means: the one language model
SYSTEM = """You sort thoughts. People in a small farming village think about things, or try things out, in their own words. Below is a list of things that could be realised, each with an id. For each numbered thought, say which of them it comes near, and how near:
- exactly: the thought says this very thing, or asks just this question;
- closely: it is plainly reaching for this, though not in so many words;
- loosely: it touches the same matter, and this might come of it.
Judge only what is meant, never how well it is put: a plain or clumsy thought that means the same counts the same. A bare name of a thing ("copper", "the river") is loosely near at most. Do not reward knowledge of how a thing is done beyond what the words mean. List only real matches, at most 4, nearest first; an empty list is a good answer.

"""
MATCH_SCHEMA = {"type": "object", "properties": {"thoughts": {"type": "array", "items": {"type": "object", "properties": {
    "n": {"type": "integer"}, "near": {"type": "array", "items": {"type": "object", "properties": {
        "id": {"type": "string"}, "how": {"type": "string", "enum": ["exactly", "closely", "loosely"]}}, "required": ["id", "how"]}}},
    "required": ["n", "near"]}}}, "required": ["thoughts"]}


def system_text(w) -> str:
    return SYSTEM + "\n".join(f"- {i}: {f.about}" for i, f in sorted(live(w).items()))


def words_of(a) -> str:
    """An act of thought or trial, as the matcher reads it: what was said, and nothing of who said it."""
    bits = []
    if str(a.get("do")).lower() == "experiment":
        k = str(a.get("kind") or "try")
        bits.append(f"tries something out ({KINDS.get(k, k)}): {a.get('thing') or 'something'}" + (f", with {a['with']}" if a.get("with") else ""))
    else:
        bits.append(f"thinks about: {a.get('thing') or a.get('idea') or a.get('what') or ''}")
    if a.get("idea"):
        f = next((x for x in FINDINGS.values() if x.name.lower() == str(a["idea"]).lower()), None)
        bits.append(f"toward: {f.says if f else a['idea']}")
    if a.get("thought") or a.get("text"):
        bits.append(f"thinking: {a.get('thought') or a.get('text')}")
    return "; ".join(bits)[:600]


def match(w, thoughts, backend) -> list:
    """[[(id, how)]] for each thought, from the one model; recorded in the journal, so never asked twice."""
    from cybertron2.infra import llm
    if not thoughts:
        return []
    J, out = w.journal, []
    key = J.request_key("(matcher)") if J else None
    rec = J.answer(key) if J else None
    F = live(w)
    if rec is not None:
        parsed = rec["parsed"]
    elif backend == "none" or not any(a.get("model") not in (None, "bot", "human") for a in w.s["people"].values()):
        parsed = {"thoughts": []}                                                  # a bots' run asks no model
    else:
        text = "\n".join(f"{i + 1}. Someone {t}" for i, t in enumerate(thoughts))
        sysm, tries, model = system_text(w), [], setting(w, "matcher", MATCHER)
        if J:
            J.request(key, "(matcher)", "match", None, None, sysm, MATCH_SCHEMA, text, f"model:{model}")
        parsed, think, usage = llm.call(backend, model, sysm, text, MATCH_SCHEMA, attempts=tries)
        if J:
            J.response(key, tries, parsed, think, usage, "match")
        w.discovery_cost = getattr(w, "discovery_cost", 0.0) + float((usage or {}).get("cc_equiv_usd") or 0.0)
    got = {int(x.get("n", 0)): x.get("near") or [] for x in (parsed or {}).get("thoughts") or [] if isinstance(x, dict)}
    for i in range(len(thoughts)):
        out.append([(x["id"], x["how"]) for x in got.get(i + 1, []) if isinstance(x, dict) and x.get("id") in F and x.get("how") in NEAR][:4])
    return out


def prepare(w, plans, backend) -> None:
    """Before the day's work: every thought and trial in the day's plans matched in one call, kept on the act."""
    if not on(w.packs):
        return
    acts = [a for n in sorted(plans) for a in plans[n] if str(a.get("do") or "").lower().strip() in UNITS]
    for a, near in zip(acts, match(w, [words_of(a) for a in acts], backend)):
        a["_near"] = near


# ---------------------------------------------------------------------- the acts
def own(w, name, x) -> str | None:
    """A finding of one's own by its name, or words of it."""
    q = str(x or "").strip().lower()
    F = store(w, name)["found"]
    return next((i for i in F if FINDINGS[i].name.lower() == q or i.replace("_", " ") == q), None) or \
        next((i for i in F if len(q) > 3 and (q in FINDINGS[i].name.lower() or FINDINGS[i].name.lower() in q)), None)


def consider(here, mind, a, party=None) -> str:
    """Think about a thing, a need or an idea of one's own."""
    w, name = here._w, here.name
    s, F, dial = store(w, name), live(w), float(setting(w, "dial", 1.0))
    subject = str(a.get("thing") or a.get("idea") or a.get("thought") or "").strip()
    if not subject:
        from cybertron2.engine.here import Refused
        raise Refused('say what you think about in "thing" or "idea"')
    mine = own(w, name, a.get("idea") or a.get("thing"))
    back = recall(w, name, mine) if mine else ""
    best, got, blocked = None, [], False
    for i, how in a.get("_near") or []:
        f = F[i]
        if i in s["found"]:
            continue
        cs = [c for c in crafts_live(w).values() if c.aim == i and any(not x.startswith("craft:") for x in c.always) and have_all(w, name, c)]
        if f.kind == "knack" or not met(w, name, f.always, f.one_of):
            blocked = True
            continue
        p = 1.0 if cs and how != "loosely" else min(0.95, dial * NEAR[how] * THINK[f.rarity] * _helped(w, name, f)
                                                    * _shape("fades", _count(s, f"{i}|think|fades")))
        if best is None and _draw(w, name, "think", i, len(s["log"])) < p:
            best = i
    s["log"].append({"day": w.d, "what": "consider", "of": words_of(a), "near": a.get("_near") or [], "got": best})
    if best:
        got = give(w, name, best, "you thought it out")
    ld = "" if got else _lead(w, name, F, f"think{len(s['log'])}", 1.0)
    line = f"You thought about {subject}." + (f" What you know of it: {back}" if back else "")
    if got:
        return line + " It came to you: " + " ".join(got)
    if ld:
        return line + " " + ld
    return line + (" You feel there is something in it, but something is missing that you do not yet know." if blocked else " Nothing new came of it.")


def _at_hand(here, x) -> bool | None:
    """Whether a named good is here to try with; None when it is no good of the world's (mud, bark, the river), which is free to use."""
    from cybertron2.engine import knowledge as KN
    from cybertron2.engine.data import ITEMS
    q = str(x or "").strip().lower()
    its = [i for i in ITEMS if re.search(rf"\b{re.escape(i)}s?\b", q)]
    return None if not its else any(KN.available(here, i) > 1e-6 for i in its)      # "withies bent like a basket": the withies are here


def experiment(here, mind, a, party=None) -> str:
    """Try something out: of a kind, on a thing, perhaps with another, toward an idea or none."""
    from cybertron2.engine import knowledge as KN
    from cybertron2.engine.data import ITEMS
    from cybertron2.engine.here import Refused
    w, name = here._w, here.name
    s, F, dial = store(w, name), live(w), float(setting(w, "dial", 1.0))
    kind, thing, wth = str(a.get("kind") or "").lower().strip(), str(a.get("thing") or "").strip(), str(a.get("with") or "").strip()
    if kind not in KINDS:
        raise Refused('say the kind of experiment in "kind": ' + ", ".join(KINDS))
    if not thing:
        raise Refused('say what you try it on in "thing"')
    for x in (thing, wth):
        if x and _at_hand(here, x) is False:
            raise Refused(f"you have no {x} to hand to try it with")
    used = []
    for x in (thing, wth):                                                         # a little of each good is spent
        q = x.lower()
        it = next((i for i in sorted(ITEMS, key=len, reverse=True) if re.search(rf"\b{re.escape(i)}s?\b", q)
                   and KN.available(here, i) > 1e-6), None) if x else None
        if it and not ITEMS[it].get("tool") and it not in ("crude tool", "copper tool"):
            q2 = min(0.5, KN.available(here, it))
            if q2 > 1e-6:
                from cybertron2.engine.verbs import _consume
                _consume(here, {it: q2})
                used.append(f"{q2:g} {it}")
    best = None
    follow = [y for y in s["leads"] if y["kind"] == kind]
    for i, how in a.get("_near") or []:
        f = F[i]
        if i in s["found"] or not met(w, name, f.always, f.one_of):
            continue
        ways = [o for t in f.triggers if t.kind == "try" for o in t.of]
        if not any(o.split(":")[0] == kind for o in ways) and how != "exactly":
            continue
        if f.kind == "knack" and not any(c.knack == i and c.aim in s["found"] and have_all(w, name, c) for c in crafts_live(w).values()):
            continue
        x = FOLLOWED if any(y["for"] == i for y in follow) else 1.0
        p = min(0.95, dial * NEAR[how] * TRY[f.rarity] * x * _helped(w, name, f)
                * _shape("same" if f.kind == "knack" else "fades", _count(s, f"{i}|try|fades")))
        if best is None and _draw(w, name, "try", i, len(s["log"])) < p:
            best = i
    words = f"{kind} {thing}" + (f" with {wth}" if wth else "")
    s["log"].append({"day": w.d, "what": "experiment", "of": words_of(a), "near": a.get("_near") or [], "got": best})
    got = give(w, name, best, f"you tried it ({words})") if best else []
    s["tried"] = (s["tried"] + [{"day": w.d, "what": words, "toward": own(w, name, a.get("idea")), "came": best}])[-20:]
    here.event("make", f"{name} was trying something out: {words}", actor=name, about=[], salience=0.35, tags=["craft"])
    line = f"You tried it out ({words}" + (f"; it used {', '.join(used)}" if used else "") + "). "
    if got:
        return line + "You saw something: " + " ".join(got)
    return line + (_lead(w, name, F, f"try{len(s['log'])}", 1.5) or "Nothing you could make use of came of it.")


# ---------------------------------------------------------------------- what nobody has told one of
def unheard(w, name) -> set:
    """The goods and fittings that only an undiscovered craft gives, and that are not before one's eyes: never named to one."""
    from cybertron2.engine.data import TECHNIQUES
    if not on(w.packs):
        return set()
    by = {}
    for t, d in TECHNIQUES.items():
        g = d.get("gives")
        for x in ([g] if isinstance(g, str) else list(g or {})) + ([t] if d.get("verb") == "build" else []):
            if x:
                by.setdefault(x, []).append(t)
    know, here = w.s["know"].get(name) or {}, _seen_goods(w, name) if w.at(name) is not None else set()
    built = {f for b in w.s["buildings"].values() for f, q in (b.get("fittings") or {}).items() if q}
    return {x for x, ts in by.items() if all((t in CRAFTS or t in USES) and not know.get(t) for t in ts)} - here - built


EXTRA = {"millstones": ("dressed millstones", "millstone"), "oven": ("stone oven",), "water wheel": ("water wheel and leat", "water mill", "leat", "mill you manage"),
         "wicker trap": ("traps",), "copper tool": ("metal tool",), "weir": ("fish weir",)}


def need_unheard(tech, un) -> bool:
    """Whether a craft everyone knows cannot be done without a thing nobody has: it is left out, for its name would tell."""
    from cybertron2.engine.data import TECHNIQUES
    t = TECHNIQUES[tech]
    at, ins = (t.get("at") or {}).get("fittings") or [], t.get("inputs") or {}
    return bool(at) and all(f in un for f in at) or any(all(y in un for y in q) if isinstance(q, dict) else i in un for i, q in ins.items()) \
        or any(x in un for x in ([t["gives"]] if isinstance(t.get("gives"), str) else t.get("gives") or {}))


def hush(text: str, un) -> str:
    """A line of the interface without the things in `un`: each falls out of the list or the choice it stands in."""
    for x in sorted({y for x in un for y in (x, *EXTRA.get(x, ()))}, key=len, reverse=True):
        if x not in text:
            continue
        w0 = rf"(?:\d[\d.]* )?(?:with )?(?:an? )?(?:the )?{re.escape(x)}(?:s|es)?\b(?: x[\d.]+)?"
        text = re.sub(rf"(?:, | or | \| |; ){w0}(?=[,;)|.]| or |$)", "", text)
        text = re.sub(rf"(?<=[(:] ){w0}(?:, | or | \| |; )|(?<=\(){w0}(?:, | or | \| |; )|(?<=from ){w0} or ", "", text)
        text = re.sub(rf"{w0}(?:, | or )", "", text)
    return text


# ---------------------------------------------------------------------- telling, and what one sees of one's own
def tell(w, teller, to, what) -> tuple:
    """A finding of the teller's passed on, by its name ("explain"): (line for the teller, line for the hearer), or (None, None)."""
    if not on(w.packs):
        return None, None
    from cybertron2.engine import knowledge as KN
    tech = KN.resolve(what, packs=w.packs)
    tech = USES[tech][0] if tech in USES else tech
    c = CRAFTS.get(tech)
    i = own(w, teller, what)
    if c and any(holds(w, teller, x) for x in (c.aim, *all_of(c)) if not x.startswith("craft:")):     # a craft by its name: all one has of it
        ids, label = [x for x in (c.aim, *all_of(c)) if not x.startswith("craft:") and holds(w, teller, x)], KN.label(tech)
    elif i is not None:
        ids, label = [i], FINDINGS[i].name
    else:
        return None, None
    new = [x for x in ids if x not in store(w, to)["found"]]
    if not new:
        return f"{to} knew all you could say of it already: {label}.", None
    lines = [y for x in new for y in give(w, to, x, f"{teller} told you")]
    return f"You explained to {to} what you know of it: {label}.", f"{teller} explained something to you. " + " ".join(lines)


def all_of(c: Craft) -> tuple:
    return c.always + tuple(y for s in c.one_of for y in s)


def _name(i) -> str:
    return f"how {i[6:]} is done" if i.startswith("craft:") else FINDINGS[i].name


def recall(w, name, i) -> str:
    s, f = store(w, name), FINDINGS[i]
    c = next((c for c in crafts_live(w).values() if c.aim == i), None)
    bits = [f.says]
    if c:
        mine = [x for x in c.always + tuple(y for o in c.one_of for y in o) if not x.startswith("craft:") and x in s["found"]]
        bits += [f"{FINDINGS[x].name} ({s['found'][x]['how']})" for x in mine]
    bits += [f"tried on day {t['day'] + 1}: {t['what']}, and " + (f"learnt {FINDINGS[t['came']].name}" if t["came"] else "nothing came")
             for t in s["tried"] if t["toward"] == i][-5:]
    bits += [f"you wondered: {y['words']}" for y in s["leads"] if y["toward"] == i][-2:]
    return "; ".join(bits)


def lines(w, name) -> str:
    """The morning's block: what one is working out, and odd things one has noticed (proposals/new_ideas.md)."""
    if not on(w.packs):
        return ""
    s, live_c = store(w, name), crafts_live(w)
    work, used, done = [], set(), set()
    for t, c in live_c.items():
        mine = c.always + tuple(y for o in c.one_of for y in o)
        if _done(w, name, t):
            done |= set(mine) | {c.aim, c.knack}
            continue
        if c.aim not in s["found"]:
            continue
        held = [x for x in mine if not x.startswith("craft:") and x in s["found"]]
        used |= set(held) | {c.aim}
        ready = have_all(w, name, c)
        ld = [y["words"] for y in s["leads"] if y["toward"] == c.aim and y["for"] not in s["found"]][-1:]
        tried = [t2["what"] for t2 in s["tried"] if t2["toward"] == c.aim and not t2["came"]][-3:]
        work.append(f"- {FINDINGS[c.aim].name}: {FINDINGS[c.aim].says} You have: " + (" + ".join(FINDINGS[x].name for x in held) + (" + ?" if not ready else "") if held else "?")
                    + (", all you can think it needs; but you have not got the way of it yet" if ready else "")
                    + (f". You wonder: {ld[0]}" if ld else "") + (f". Tried, and nothing came: {'; '.join(tried)}" if tried else ""))
    odd = [i for i in s["found"] if i not in used and i not in done and FINDINGS[i].kind == "piece"]
    out = []
    if work:
        out.append("## Ideas you are working on\n" + "\n".join(work))
    if odd:
        out.append("## Odd things you have noticed\n" + "\n".join(f"- {FINDINGS[i].name}: {FINDINGS[i].says}" for i in odd))
    return "\n\n".join(out)


def seed(w) -> None:
    """A world's own start (`discovery.start`: {person: [finding, ...]}): the aim told apart from how."""
    for name, xs in (setting(w, "start", {}) or {}).items():
        for i in xs:
            if i not in FINDINGS:
                raise DiscoveryError(f"discovery.start: no finding {i!r}")
            store(w, name)["found"][i] = {"day": -1, "how": "you have long had it in mind"}
    for name in w.s["people"]:
        uses(w, name)


from cybertron2.engine.rows import discoveries as _ROWS  # noqa: E402

_ROWS.fill(FINDINGS, CRAFTS, Finding, Craft, Trigger, Lead)
