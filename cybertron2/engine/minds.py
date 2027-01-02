"""A person's mind, behind one interface (DG-1, QA-38). w.s["mind"][who] is opened here and nowhere else in the engine but by the minds' own
modules (perceive, memory, the prompt's writers and a person's own view of themselves, here.Mind): tests/test_arch_mind.py.

In:
  takes_in    something reached one: seen, heard, read, felt, done, or always known. `about` names what it is knowledge of (KINDS)
  hears       words spoken to one or near one; answers how they read now, for one who is asked to answer at once
  reads       what is written on a building, and what was changed there
  lived       what a child was there for; `came_of_age` makes memories of it
  born_to     a newborn's first knowledge, its mother's
  writes      one's own notes: kept, pinned and let go
  plans, saw_home, showed    a plan made for tomorrow; one's house at leaving; what one has been shown already, so it is not said twice
Out:
  knows       what one knows of a kind of thing, or of one of them; a missing one is None
  planned, home_seen, shown, noticed_lately

The world's rules never ask a mind how practised one is: knowledge.used_to answers that. What one's own acts came to is taken in
when the day closes (perceive.close_day), as results with their facts (results.py), never as sentences to be read back.

A new kind of knowledge is a row in KINDS. A leaf: it imports nothing of the engine, so any module may use it."""
from __future__ import annotations

WAYS = ("saw", "heard", "read", "felt", "did", "always knew")

# Each kind of knowledge a mind holds one record per thing of: the key it is kept under, and what it is.
KINDS = {
    "beasts": ("beasts", "one's household's beasts as one last knew of them (herding)"),
    "beast kind": ("familiar", "how well one knows a kind of wild beast, 0 to 1 (the wild); the world asks knowledge.used_to"),
    "crossing": ("landmarks", "the landmarks one has crossed, and their words (roads)"),
    "land": ("land", "how bare or good a place was for something, and how one knows (D4-50)"),
    "kin": ("kin", "who one's people are, where they live, whether alive as one knows"),
    "name": ("names", "the names one has heard given to things (tags)"),
    "place": ("places", "the places one knows, as last seen or told of"),
    "thing": ("things", "the things one knows of, where they lie (things)"),
    "way": ("ways", "the ways out of a place one knows (layout)"),
}
LISTS = {"find": "found"}                                                     # kinds with nothing held but that it happened

# Words spoken: how they read to one asked to answer at once, and how they are kept. {by}, {words}, {where}.
DIRECT = "(to you) "                                                          # said to one alone: answered at the time
SPOKEN = {
    "aloud": ("{by} said ({where}): {words}", "{by} said ({where}): {words}"),
    "told": ("{by}: {words}", DIRECT + "{by} told you: {words}"),
    "explained": ("{by} explained {words} to you: you now have a rough idea of it.", "{by} explained {words} to you."),
    "at the hearth": ("{by} (at the hearth): {words}", "{by} said in the evening: {words}"),
    "told at the hearth": ("{by} (to you alone): {words}", DIRECT + "{by} told you in the evening: {words}"),
    "at a meeting": ("{by}: {words}", "{by} said at the meeting: {words}"),
}


def of(w, who) -> dict:
    """A person's whole record, for the minds' own modules (KeyError if they have none)."""
    return w.s["mind"][who]


def has(w, who) -> bool:
    return who in w.s["mind"]


def new(w, who, record) -> None:
    """A person's record begun (perceive.seed)."""
    w.s["mind"][who] = record


# ---------------------------------------------------------------------------------------------------------------------- in
def takes_in(w, who, way, about=None, fact=None, words="") -> None:
    """Something reached one. `about`: (kind, which), with its `fact`, the record one now holds of it; or `words`, kept among the day's."""
    if way not in WAYS:
        raise KeyError(f"minds: no way '{way}' into a mind (minds.WAYS)")
    m = of(w, who)
    if words:
        m["today"]["heard"].append(words)
    if about is None:
        return
    kind, which = about
    if kind in LISTS:
        m.setdefault(LISTS[kind], []).append(which)
    elif kind in KINDS:
        m.setdefault(KINDS[kind][0], {})[which] = fact
    else:
        raise KeyError(f"minds: no kind of knowledge '{kind}' (minds.KINDS)")


def unlearns(w, who, kind, which) -> None:
    """One no longer holds that there is such a thing (a herd rejoined, seen gone)."""
    of(w, who)[KINDS[kind][0]].pop(which, None)


def hears(w, who, by, words, how, where="") -> str:
    """Words spoken where one can hear. Kept word for word; answers how they read now."""
    now, kept = (x.format(by=by, words=words, where=where) for x in SPOKEN[how])
    takes_in(w, who, "heard", words=kept)
    return now


def reads(w, who, bid, how, lines, changes=()) -> None:
    """What is written on a building, each line once a day, with the building's `changes` [(key, text)] one has not read of."""
    m = of(w, who)
    if changes is not None:
        done = list(m.get("read_changes") or [])
        new_ = [(k, t) for k, t in changes if k not in set(done)]
        m["read_changes"] = (done + [k for k, _ in new_])[-40:]
        lines = [t for _, t in new_] + list(lines)
    if not lines:
        return
    log = [x for x in m.get("read") or [] if int(x["day"]) >= w.d - 1]
    have = {(x["day"], x["text"]) for x in log}
    for t in lines:
        if (w.d, t) not in have:
            log.append({"day": w.d, "building": bid, "how": how, "text": t})
            have.add((w.d, t))
    m["read"] = log


def witnessed(w, who, line) -> None:
    """Marked to last (the engine's own list, for those whose memory is not rewritten)."""
    m = of(w, who)
    m["lasting"] = ((m.get("lasting") or []) + [line])[-14:]


def lived(w, who, lines) -> None:
    """What a child was there for today (D2-144)."""
    m = of(w, who)
    m["childhood"] = (m.get("childhood", []) + list(lines))[-12:]


def came_of_age(w, who) -> None:
    """A youth keeps the last of what it lived through as a child (D4-20)."""
    m = of(w, who)
    lines = list(dict.fromkeys(m.get("childhood") or []))[-6:]
    if lines:
        m.setdefault("lasting", []).extend(f"From when you were small: {x}" for x in lines)


def born_to(w, child, mother) -> None:
    """A child grows up knowing the places its mother knows."""
    import copy
    of(w, child)["places"] = copy.deepcopy(of(w, mother)["places"])


def plans(w, at, who, plan) -> None:
    """The plan one made at the hearth for tomorrow (D4-77)."""
    w.apply("set", at, ref=("person", who), field="plan_next", value=plan)


def saw_home(w, at, who, seen) -> None:
    """One's house as last seen at leaving (D4-35: not watched from afar): day, building, stock, condition, door."""
    w.apply("set", at, ref=("person", who), field="home_seen", value=seen)


def showed(w, who, what, lines) -> None:
    """One has been shown this already: `evening_shown`, `saw_day` (perceive.close_day takes them up)."""
    of(w, who)[what] = lines


# ---------------------------------------------------------------------------------------------------------------------- out
def knows(w, who, kind, which=None):
    """What one knows: of one thing its record or None; with no `which`, all of the kind {which: record}, to read."""
    had = (w.s["mind"].get(who) or {}).get(LISTS.get(kind) or KINDS[kind][0])
    if kind in LISTS:
        return list(had or []) if which is None else which in (had or [])
    return (had or {}) if which is None else (had or {}).get(which)


def planned(w, who) -> dict:
    return w.s["people"][who].get("plan_next") or {}


def home_seen(w, who):
    return w.s["people"][who].get("home_seen")


def shown(w, who, what):
    return of(w, who).get(what)


def today(w, who, what) -> list:
    """What reached one today of a sort: dawn, concerned, notice, glimpse, felt, learned, heard."""
    return of(w, who)["today"].get(what) or []


def noticed_lately(w, who) -> list:
    """The lines one noticed today or the day before, in words (a household's rule on a sign: book.seen)."""
    m = w.s["mind"].get(who) or {}
    t, days = m.get("today") or {}, m.get("days") or []
    out = [x for k in ("dawn", "concerned", "notice", "glimpse", "felt", "learned") for x in (t.get(k) or [])]
    if days and int(days[-1].get("day", -9)) >= w.d - 1:
        out += list(days[-1].get("saw") or [])
    return out
