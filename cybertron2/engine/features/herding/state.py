"""The herds' owner (DA-20; with herding, DA-22): the one place a herd record changes. Every write to `s["herds"]` goes through an operation here, each
a thing that happens to a herd in the world; the rest of the engine reads herds and calls these. A leaf: it knows the store
(`w.s`, `w.apply`) and the data tables, nothing of the features that use herds, so any module may import it.

`at` is where the act happens (the place the primitive is applied at: the node, or the road); each operation applies the same
primitives, in the same order, the engine applied before it had an owner.
"""
from __future__ import annotations

from cybertron2.engine import tags as TG

ROLES = ("cows", "oxen", "bulls", "young")
ROLE_WORD = {"cows": ("cow", "cows"), "oxen": ("ox", "oxen"), "bulls": ("bull", "bulls"), "young": ("calf", "calves")}
ROLE_OF = {w: r for r, ws in ROLE_WORD.items() for w in ws} | {r: r for r in ROLES} | {"steer": "young", "heifer": "young"}

# A herd's fields, declared once (DA-24 rule C): every herd has these, seeded, split or new: {field: (type, unit, default)}. A
# default of REQUIRED has none: the world file or the herd it came from gives it. The rest a herd gains as it lives (herders,
# driven, lost, with, pack, ...) and is read with care where it is read.
REQUIRED = object()
_ID = (str, type(None))
FIELDS = {
    "node": (str, "a place's id: a node, or a road while on it", REQUIRED),
    "parcel": (_ID, "a parcel's id; None on a road", REQUIRED),
    "home": (_ID, "a parcel's id: the pasture it belongs on; None if it has none", REQUIRED),
    "name": (str, "words, with its tag", REQUIRED),
    "base_name": (str, "words, without its tag", REQUIRED),
    "tag": (str, "a tag (H1, H2, ...)", REQUIRED),
    "kind": (str, "a kind of beast", "cattle"),
    "cows": (int, "head", 0), "oxen": (int, "head", 0), "bulls": (int, "head", 0), "young": (int, "head", 0),
    "count": (int, "head", 0),
    "in_milk": (float, "cows (a share of a cow carries over)", 0.0),
    "milked": (dict, "{day, n}: the day it was last milked and how many cows then", {"day": -1, "n": 0}),
    "births": (float, "calves accrued toward the next birth", 0.0),
    "hungry": (int, "nights without enough to eat", 0),
    "watched": (int, "the day it was last watched; -1 never", -1),
}
DEFAULTS = {k: FIELDS[k][2] for k in ("in_milk", "milked", "births", "hungry", "watched")}
# A herd's entry in a world file: {field: type}; checked when the world loads (a bare count is cows; on a road: road, stretch).
SPEC = {"name": str, "kind": str, "parcel": str, "home": str, "holder": str, "road": list, "stretch": int, "count": int, "in_milk": int,
        "cows": int, "oxen": int, "bulls": int, "young": int}


def check_spec(spec) -> None:
    """A world file's herds, by the fields declared in SPEC: a wrong type is refused, naming the herd and the field."""
    for hid, h in (spec.get("herds") or {}).items():
        if not isinstance(h, dict):
            raise ValueError(f"herd {hid!r} in the world file: an entry of fields, not {h!r}")
        for f, t in SPEC.items():
            if f in h and not (isinstance(h[f], t) and not isinstance(h[f], bool)):
                raise ValueError(f"herd {hid!r} in the world file: field {f!r} must be {t.__name__}, not {h[f]!r}")
        if not h.get("parcel") and not h.get("road"):
            raise ValueError(f"herd {hid!r} in the world file: field 'parcel' (or 'road') is required")


def check(w) -> None:
    """Every herd's record has each field in FIELDS, of its type (after seeding): else refused, naming the herd and the field."""
    for hid, h in w.s["herds"].items():
        for f, (t, unit, _) in FIELDS.items():
            if f not in h:
                raise ValueError(f"herd {hid!r}: field {f!r} ({unit}) is missing")
            if not isinstance(h[f], t) or isinstance(h[f], bool):
                raise ValueError(f"herd {hid!r}: field {f!r} ({unit}) must be {getattr(t, '__name__', t)}, not {h[f]!r}")


# ---------------------------------------------------------------------- queries
def head(h) -> int:
    return int(sum(int(h.get(r, 0)) for r in ROLES))


def herd_words(h) -> str:
    bits = [f"{int(h[r])} {ROLE_WORD[r][0 if int(h[r]) == 1 else 1]}" for r in ROLES if int(h.get(r, 0)) > 0]
    milk = int(round(h.get("in_milk", 0.0)))
    return ", ".join(bits) + (f" ({milk} in milk)" if milk else "") if bits else "no beasts"


# ---------------------------------------------------------------------- named queries: what the rest of the engine asks of herds (DA-24)
# Answers, not records: outside herding nothing reads a herd's record; these give the ids, names and places it asks for, in the
# world's order. `living` is a herd with a beast in it (head > 0).
def at(w, node) -> dict:
    """The herds at a place, {id: record}: for herding's own modules (and Here.herds, which they use)."""
    return {hid: h for hid, h in w.s["herds"].items() if h["node"] == node}


def names_at(w, node, living=False, parcel=None) -> dict:
    """{id: name} of the herds at a place (on this parcel, if one is given); with a beast in them, if living."""
    return {hid: h["name"] for hid, h in w.s["herds"].items()
            if h["node"] == node and (parcel is None or h["parcel"] == parcel) and (not living or head(h) > 0)}


def exists(w, hid) -> bool:
    return hid in w.s["herds"]


def name_of(w, hid) -> str:
    return w.s["herds"][hid]["name"]


def tag_of(w, hid):
    return w.s["herds"][hid].get("tag")


def place(w, hid):
    """Where a herd is: (place, parcel, home pasture), or None if there is no such herd."""
    h = w.s["herds"].get(hid)
    return (h["node"], h.get("parcel"), h["home"]) if h else None


def out_at(w, node) -> list:
    """The herds out at a place, [(id, parcel)] by id: on a parcel, not led, with a beast in them (what a raiding group could come
    for: the wild's groups, DA-25 3c)."""
    return [(hid, h["parcel"]) for hid, h in sorted(w.s["herds"].items()) if h.get("node") == node and h.get("parcel")
            and not h.get("with") and head(h) > 0]


PREY = ("young", "cows", "oxen", "bulls")                                    # the beast a raider takes first


def prey(w, hid):
    """The beast a raider takes from a herd, and the herd's name: (role, name), or None with no beast in it (DA-25 3c)."""
    h = w.s["herds"][hid]
    role = next((r for r in PREY if int(h.get(r, 0)) > 0), None)
    return (role, h["name"]) if role else None


def watched(w, hid):
    """The day someone last kept watch over a herd, or None (D2-128)."""
    return w.s["herds"][hid].get("watched")


def by_tag(w, tag) -> str | None:
    return next((hid for hid, h in w.s["herds"].items() if h["tag"] == tag), None)


def counted_at(w, node) -> list:
    """The herds at a place with a beast counted in them: [(kind, words)], for a place's line (perceive.describe)."""
    return [(h["kind"], herd_words(h)) for h in w.s["herds"].values() if h["node"] == node and h["count"] > 0]


def grazing_at(w, node=None) -> list:
    """The herds at a place (at every place, if none is given) on a parcel with a beast counted: [(count, kind, parcel)], for a
    place's overview (layout) and the young growth beasts keep down (the woods)."""
    return [(int(h["count"]), h["kind"], h["parcel"]) for h in w.s["herds"].values()
            if (node is None or h["node"] == node) and h["parcel"] and int(h["count"]) > 0]


def held_by(w, holders) -> list:
    """The ids of the herds on a parcel that any of these holders has a claim on."""
    return [hid for hid, h in w.s["herds"].items()
            if holders & {c["claimant"] for c in w.claims_on(("herd", hid))} and h["parcel"] in w.s["parcels"]]


def held_on(w, holders, pid) -> list:
    """The ids of the herds on this parcel that any of these holders has a claim on."""
    return [hid for hid, h in w.s["herds"].items() if h["parcel"] == pid and holders & {c["claimant"] for c in w.claims_on(("herd", hid))}]


def find(w, name, node, x=None):
    """The herd at a place one means by a word: a tag or a name one knows (D4-68), else its name, kind or a herd word; a living one
    first."""
    hs = at(w, node)
    t = TG.resolve(w, name, x)                                                  # a tag, or a name one knows (D4-68)
    if t:
        return next((hid for hid, h in hs.items() if h["tag"] == t), None)
    x = TG.strip(str(x or "")).strip().lower()
    hit = [hid for hid, h in hs.items() if not x or x in (hid.lower(), h["name"].lower(), TG.strip(h["name"]).lower(), h["kind"],
                                                          "cattle", "the herd", "herd", str(h["base_name"] or "").lower())
           or TG.strip(h["name"]).lower().startswith(x)]
    return next((hid for hid in hit if head(hs[hid]) > 0), hit[0] if hit else None)


# ---------------------------------------------------------------------- the world file's herds, and their names
def seed(w, spec) -> None:
    """Herds by role (D2-63; a bare count is cows), on a parcel or lost on a road ({road: [a, b], stretch, home}), and their tags."""
    s = w.s
    check_spec(spec)
    for hid, h in (spec.get("herds") or {}).items():
        roles = {r: int(h.get(r, 0)) for r in ROLES}
        if not any(roles.values()):
            roles["cows"] = int(h.get("count", 6))
        if h.get("road"):
            a, b = h["road"]
            rid = f"road:{a}-{b}" if f"road:{a}-{b}" in s["roads"] else f"road:{b}-{a}"
            s["herds"][hid] = {"node": rid, "parcel": None, "home": h.get("home"), "pos": int(h.get("stretch", 1)),
                               "lost": {"day": -1, "from": a, "road": rid}, "name": h.get("name", hid), "kind": h.get("kind", "cattle"),
                               **roles, "count": sum(roles.values()), "in_milk": float(min(roles["cows"], int(h.get("in_milk", 0)))),
                               "milked": dict(DEFAULTS["milked"]), "births": DEFAULTS["births"], "hungry": DEFAULTS["hungry"],
                               "watched": DEFAULTS["watched"]}
            continue
        s["herds"][hid] = {"node": w.node_of(h["parcel"]), "parcel": h["parcel"], "home": h["parcel"], "name": h.get("name", hid),
                           "kind": h.get("kind", "cattle"), **roles, "count": sum(roles.values()),
                           "in_milk": float(min(roles["cows"], int(h.get("in_milk", 0)))), "milked": dict(DEFAULTS["milked"]),
                           "births": DEFAULTS["births"], "hungry": DEFAULTS["hungry"], "watched": DEFAULTS["watched"]}
    tags_at_start(w)
    check(w)


def tags_at_start(w) -> None:
    """Tags for the herds a world starts with, in a fixed order; each herd's name carries its tag (D4-68: H1, H2, ...)."""
    for hid in sorted(w.s["herds"]):
        h = w.s["herds"][hid]
        if h.get("tag"):
            continue
        h["tag"] = TG.give(w, "H")
        h["base_name"] = h.get("base_name") or h["name"]
        h["name"] = TG.label(h["name"], h["tag"])


def tag_new(w, hid: str) -> None:
    """A herd that has just come to be (split off, driven apart, an ox led away): its own tag and its name with it."""
    h = w.s["herds"][hid]
    h["tag"] = TG.give(w, "H")
    h["name"] = TG.label(TG.strip(h["name"]), h["tag"])


# ---------------------------------------------------------------------- the primitives that make a herd (world.PRIMITIVES)
def _kept(h) -> dict:
    """What a new herd keeps of the one it came from: all but its beasts, their milk and their count."""
    return {x: v for x, v in h.items() if x not in (*ROLES, "in_milk", "count", "births")}


def p_new_herd(w, like, parcel):
    """A herd split off another (beasts driven apart: D4-44), at a parcel of the same node, with no beasts yet."""
    h = w.s["herds"][like]
    k = 2
    while f"{like}-{k}" in w.s["herds"]:
        k += 1
    hid = f"{like}-{k}"
    pname = w.s["parcels"][parcel]["name"]
    w.s["herds"][hid] = {**_kept(h), "parcel": parcel, "home": parcel, "name": f"{h.get('base_name') or h['name']} on {pname}",
                         **dict.fromkeys(ROLES, 0), "in_milk": DEFAULTS["in_milk"], "count": 0, "births": DEFAULTS["births"],
                         "milked": dict(DEFAULTS["milked"]), "hungry": DEFAULTS["hungry"], "watched": DEFAULTS["watched"]}
    tag_new(w, hid)
    return hid


def p_split_herd(w, like, take):
    """A group broken off a herd (D2-128, D2-131), where the herd is (a parcel, or a stretch of road): the owner's still."""
    h = w.s["herds"][like]
    base = h["base_name"] or h["name"]
    k = 2
    while f"{like}-{k}" in w.s["herds"]:
        k += 1
    hid = f"{like}-{k}"
    n = sum(int(v) for v in take.values())
    milk = min(float(h["in_milk"]), float(take.get("cows", 0)))
    w.s["herds"][hid] = {**_kept(h), "name": f"{base}: {n} strays", "base_name": base, "split_of": like, "split_day": w.d,
                         **dict.fromkeys(ROLES, 0), "in_milk": milk, "births": DEFAULTS["births"], "milked": dict(DEFAULTS["milked"]),
                         "watched": DEFAULTS["watched"], "with": None}
    for r, q in take.items():
        w.s["herds"][hid][r] = int(q)
        h[r] = int(h.get(r, 0)) - int(q)
    h["in_milk"] = round(float(h["in_milk"]) - milk, 4)
    h["count"] = head(h)
    w.s["herds"][hid]["count"] = n
    tag_new(w, hid)
    return hid



# The primitives that make a herd, as the store's table holds them: {name: (primitive, the records it touches)}.
PRIMITIVES = {"new_herd": (p_new_herd, lambda kw: [("herd", kw["like"]), ("parcel", kw["parcel"])]),
              "split_herd": (p_split_herd, lambda kw: [("herd", kw["like"])])}

# ---------------------------------------------------------------------- what happens to a herd
def _set(w, at, hid, field, value):
    w.apply("set", at, ref=("herd", hid), field=field, value=value)


def recount(w, at, hid) -> None:
    """Its head counted again, after beasts came or went."""
    _set(w, at, hid, "count", head(w.s["herds"][hid]))


def watch(w, at, hid, day) -> None:
    """Someone kept watch over it (by day or by night: D2-128, D4-95)."""
    _set(w, at, hid, "watched", day)


def tend(w, at, hid, day, by) -> None:
    """A herder with it today (each holds about 30 head: D2-128), and who, for the next one's refusal (D4-95)."""
    hd = w.s["herds"][hid].get("herders") or {}
    n = int(hd.get("n", 0)) + 1 if hd.get("day") == day else 1
    who = (list(hd.get("by") or []) if hd.get("day") == day else []) + [by]
    _set(w, at, hid, "herders", {"day": day, "n": n, "by": who})


def milk(w, at, hid, day, n, by) -> None:
    """n more of its cows milked today, by someone."""
    h = w.s["herds"][hid]
    mk = h["milked"] if h["milked"]["day"] == day else {"day": day, "n": 0}
    _set(w, at, hid, "milked", {"day": day, "n": mk["n"] + n, "by": list(mk.get("by") or []) + [by]})


def lose(w, at, hid, role, n=1, recount_=True) -> None:
    """n beasts of a role gone (slaughtered, killed, starved, dead of sickness or on the road). A dead cow's milk goes with her:
    never more cows in milk than cows left. `recount_`: its head counted at once (the night counts its herds after all else)."""
    h = w.s["herds"][hid]
    left = int(h[role]) - n
    _set(w, at, hid, role, left)
    if role == "cows" and h["in_milk"] > left:
        _set(w, at, hid, "in_milk", float(max(0, left)))
    if recount_:
        recount(w, at, hid)


def hunger(w, at, hid, nights) -> None:
    """The nights in a row it has gone without enough (0: fed)."""
    _set(w, at, hid, "hungry", nights)


def calve(w, at, hid, day) -> None:
    """A calf born to it (D4-44)."""
    _set(w, at, hid, "young", int(w.s["herds"][hid].get("young", 0)) + 1)
    _set(w, at, hid, "last_calf", day + 1)


def gestate(w, at, hid, acc) -> None:
    """How far its cows are toward the next calf (D4-44)."""
    _set(w, at, hid, "births", acc)


def lactate(w, at, hid, cows) -> None:
    """How many of its cows are in milk."""
    _set(w, at, hid, "in_milk", cows)


def sicken(w, at, hid, ill) -> None:
    """Its sicknesses: each disease's record (u5)."""
    _set(w, at, hid, "ill", ill)


def ate(w, at, hid, day, q) -> None:
    """What it ate of a standing crop today (herds.trample; farm reads it at night)."""
    _set(w, at, hid, "ate", {"day": day, "q": q})


def move(w, at, hid, pid) -> None:
    """It went onto another parcel of the place (wandered, came home at dusk, strayed)."""
    _set(w, at, hid, "parcel", pid)


def settle(w, at, hid, pid) -> None:
    """Driven to a parcel and kept there: its parcel and its home."""
    _set(w, at, hid, "parcel", pid)
    _set(w, at, hid, "home", pid)


def unled(w, at, hid) -> None:
    """No longer led: an ordinary herd where it stands (D2-136)."""
    for f in ("with", "pack"):
        _set(w, at, hid, f, None)


def led(w, at, hid, lead) -> None:
    """Going with a party (D2-127), or no longer (None)."""
    _set(w, at, hid, "with", lead)


def along(w, at, hid, pos) -> None:
    """Where it is on its road: the stretch."""
    _set(w, at, hid, "pos", pos)


def driven(w, at, hid, day, frm, to, by) -> None:
    """The record of its last drive (D4-44)."""
    _set(w, at, hid, "driven", {"day": day, "from": frm, "to": to, "by": by})


def part(w, at, hid, dest, moving, milk_) -> None:
    """Beasts driven from one herd into another (D4-44): by role, with the cows' milk, both counted again."""
    h, g = w.s["herds"][hid], w.s["herds"][dest]
    for r, n in moving.items():
        _set(w, at, hid, r, int(h.get(r, 0)) - n)
        _set(w, at, dest, r, int(g.get(r, 0)) + n)
    _set(w, at, hid, "in_milk", round(float(h["in_milk"]) - milk_, 4))
    _set(w, at, dest, "in_milk", round(float(g["in_milk"]) + milk_, 4))
    for x in (hid, dest):
        recount(w, at, x)


def apart(w, at, hid, to) -> str:
    """A new herd at a parcel, apart from the one it came from, with no beasts yet (the primitive new_herd)."""
    return w.apply("new_herd", at, like=hid, parcel=to)


def break_off(w, at, hid, take) -> str:
    """A group broken off it (the primitive split_herd)."""
    return w.apply("split_herd", at, like=hid, take=take)


def merge(w, at, into, hid) -> None:
    """A group that split off back in its herd (on the same parcel, held the same way; or strays rounded up on the road: D2-128):
    its beasts and their milk."""
    g, h = w.s["herds"][into], w.s["herds"][hid]
    for role in ROLES:
        _set(w, at, into, role, int(g.get(role, 0)) + int(h.get(role, 0)))
        _set(w, at, hid, role, 0)
    _set(w, at, into, "in_milk", round(float(g["in_milk"]) + float(h["in_milk"]), 4))
    _set(w, at, hid, "in_milk", 0.0)
    recount(w, at, into)
    _set(w, at, hid, "count", 0)


def strayed(w, at, hid, day, frm, road) -> None:
    """Lost: it broke away on a road (D2-124, D2-128)."""
    _set(w, at, hid, "lost", {"day": day, "from": frm, "road": road})


def onto_road(w, at, hid, rid, pos, day) -> None:
    """It took a road from a road-end parcel (D2-124): lost, on the first or last stretch."""
    _set(w, at, hid, "parcel", None)
    strayed(w, at, hid, day, at, rid)
    _set(w, at, hid, "pos", pos)
    _set(w, at, hid, "node", rid)


def off_road(w, rid, node, hid, pid, day, stray) -> None:
    """Off the end of its road onto a node's parcel: home, or a stray there (it came in that day)."""
    _set(w, rid, hid, "node", node)
    _set(w, node, hid, "parcel", pid)
    for f in ("pos", "with", "lost"):
        _set(w, node, hid, f, None)
    if stray:
        _set(w, node, hid, "strayed_in", day)


def in_with(w, rid, node, hid, pid) -> None:
    """A led ox in off the road with its leader, still led (D2-136)."""
    _set(w, rid, hid, "node", node)
    _set(w, node, hid, "parcel", pid)
    _set(w, node, hid, "pos", None)


def gone(w, at, hid, day) -> None:
    """Wandered beyond finding (D2-124): no beasts left, and the day."""
    for role in ROLES:
        _set(w, at, hid, role, 0)
    _set(w, at, hid, "count", 0)
    _set(w, at, hid, "gone", day)


def on_road_again(w, at, hid, rid, pos) -> None:
    """A led ox that goes on with its party as it is (D2-136)."""
    for f, v in (("parcel", None), ("pos", pos), ("node", rid)):
        _set(w, at, hid, f, v)


def pack(w, at, hid, name, lead, rid, pos) -> None:
    """An ox newly led as a pack beast (D2-136): its name, packed, its leader, on the road."""
    for f, v in (("name", name), ("pack", True), ("with", lead), ("parcel", None), ("pos", pos), ("node", rid)):
        _set(w, at, hid, f, v)
