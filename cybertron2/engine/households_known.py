"""Every household, and the people each is of, known to everyone from the start (D5-32, replacing D5-17's line for one's own village).

A unit of its own, kept to its seam (D2-244, L-133): its data is the world's households, their homes and the world's `peoples`; it has
one seeding step (`seed_person`, called by perceive.seed_knowledge for each person at the start) and one inheritance step (`inherit`,
called by world.p_born for a child born in the run).

What a person knows at the start:
- every founder of every other household, as a person known to them ("of the Forester household, of the Reedfolk"), unless they are
  already known as kin; a world may limit this to each household's head and the head's partner (`households_known: {people: heads}`);
- one pinned line a people naming its households and where they live, one's own people first ("Of the Ashfolk, your own people: the
  Smiths at Highcairn, ..."); a world without `peoples` gives one line naming all its households;
- each household's home place, even where it is unexplored (D4-47): one knows where they live.

The world's `peoples` is {people: [household ids]}. A child born in the run grows up knowing what its mother knew of them. A world
turns all this off with `households_known: false`.
"""
from __future__ import annotations

TAG = "households"
SOURCE = "you have always known"


def on(w) -> bool:
    return w.spec.get("households_known", True) is not False


def _settings(w) -> dict:
    s = w.spec.get("households_known")
    return s if isinstance(s, dict) else {}


def people_of(w) -> dict:
    """{household id: people} from the world's `peoples` ({people: [household ids]}); empty when the world names none."""
    out = {}
    for ppl, hhs in (w.spec.get("peoples") or {}).items():
        for hh in hhs or []:
            out[hh] = ppl
    return out


def _home_node(w, hh):
    for m in w.members(hh):
        for bid in w.homes(m):
            return w.s["buildings"][bid]["node"]
    return None


def households(w) -> list:
    """[(household id, its name, its home node or None, its people or None)] for every household with a living member."""
    ppl = people_of(w)
    out = []
    for iid, h in sorted(w.s["institutions"].items()):
        if h.get("kind") != "household" or not w.members(iid):
            continue
        out.append((iid, h.get("name") or f"the {iid}s", _home_node(w, iid), ppl.get(iid)))
    return out


def home_nodes(w) -> set:
    """Every household's home place: known to all from the start (D5-32)."""
    if not on(w):
        return set()
    return {node for _, _, node, _ in households(w) if node}


def _rel(hh, people) -> str:
    return f"of the {hh} household" + (f", of the {people}" if people else "")


def _listing(w, rows) -> str:
    parts = []
    for _, name, node, _ in rows:
        at = w.s["nodes"][node]["name"] if node in w.s["nodes"] else None
        parts.append(f"{name} at {at}" if at else name)
    if len(parts) > 1:
        return ", ".join(parts[:-1]) + " and " + parts[-1]
    return parts[0] if parts else ""


def lines_for(w, name) -> list:
    """The pinned lines naming the households: one a people, one's own first; or one line when the world names no peoples."""
    rows = households(w)
    if not rows:
        return []
    mine = people_of(w).get(w.household_of(name) or w.s["people"][name].get("born_line"))
    peoples = sorted({p for *_, p in rows if p}, key=lambda p: (p != mine, p))
    if not peoples:
        return [f"The households of this land, all of one people: {_listing(w, rows)}."]
    out = []
    for p in peoples:
        theirs = [r for r in rows if r[3] == p]
        head = f"Of the {p}, your own people" if p == mine else f"Of the {p}"
        out.append(f"{head}: {_listing(w, theirs)}.")
    rest = [r for r in rows if not r[3]]
    if rest:
        out.append(f"Of no people named: {_listing(w, rest)}.")
    return out


def _lives(w, x) -> str:
    homes = w.homes(x)
    if not homes:
        return "no house"
    b = w.s["buildings"][homes[0]]
    return f"{b['name']}, {w.s['nodes'][b['node']]['name']}"


def seed_person(w, name) -> None:
    """At the start, for one person: every other household's founders known by name, household and people, and the pinned lines
    naming every household (D5-32). Called by perceive.seed_knowledge before one's places are counted, so the lines are part of the
    start (memory.come_of_age)."""
    if not on(w):
        return
    from cybertron2.engine import memory as MEM
    ppl = people_of(w)
    heads_only = _settings(w).get("people") == "heads"
    mine = w.household_of(name)
    kin = w.s["mind"][name]["kin"]
    for x, k in kin.items():                                                   # those known already: their people named
        hh = k.get("household")
        if hh and hh != mine and str(k.get("rel", "")).startswith("of the ") and ppl.get(hh):
            k["rel"] = _rel(hh, ppl[hh])
    for iid, _, _, _ in households(w):
        if iid == mine:
            continue
        who = w.members(iid)
        if heads_only:
            head = w.head(iid) or (who[0] if who else None)
            partner = w.s["people"].get(head, {}).get("partner") if head else None
            who = [m for m in who if m in (head, partner)]
        for x in who:
            if x == name or x in kin:
                continue
            kin[x] = {"rel": _rel(iid, ppl.get(iid)), "lives": _lives(w, x), "household": iid, "alive": True, "seen": None}
    for t in lines_for(w, name):
        MEM.seed_line(w, name, t, SOURCE, True, TAG)


def inherit(w, child, mother) -> None:
    """A child born in the run grows up knowing the households its mother knew of: her pinned lines naming them and the people of
    other households she knew (D5-32)."""
    if not on(w) or mother not in w.s["mind"] or child not in w.s["mind"]:
        return
    from cybertron2.engine import memory as MEM
    for x in MEM.kept(w, mother)["lines"]:
        if x.get("tag") == TAG:
            MEM.seed_line(w, child, x["text"], SOURCE, True, TAG)
    kin = w.s["mind"][child]["kin"]
    for x, k in w.s["mind"][mother]["kin"].items():
        if x != child and x not in kin and str(k.get("rel", "")).startswith("of the ") and k.get("household") != w.household_of(child):
            kin[x] = {**k, "seen": None}
