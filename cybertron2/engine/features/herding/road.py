"""Herds on the road (D2-124, D2-125, D2-127, D2-128): a herd found loose on a stretch, a group breaking off a driven herd, and the
calls they make (fuse kinds `herd` and `split`). The roads call `road_finds` and `road_splits` for each party each night (roads.night)."""
from __future__ import annotations
from cybertron2.engine import fuse as FUS, things as TH
from cybertron2.engine.data import HERDS
from cybertron2.engine.features.herding import herds as HE, state as HG
from cybertron2.engine.errors import Refused
from cybertron2.engine.features.building import api as BL
from cybertron2.engine.features.weather import api as EV
from cybertron2.engine.features.roads import api as RD


# ---------------------------------------------------------------------- herds on the road (D2-124, D2-125, D2-127, D2-128)
def searching_for(w, name, hid) -> bool:
    """Whether one set out searching for this herd (`travel {searching: ...}`, D2-125): its name, its owners', or any beasts."""
    want = str((w.s["people"][name]["transit"].get("choices") or {}).get("searching") or "").strip().lower().removeprefix("the ")
    if not want:
        return False
    h = w.s["herds"][hid]
    names = {h["name"].lower(), str(h["base_name"] or "").lower(), h["kind"], "herd", "beasts", "cattle", "cows"}
    owners = {str(w.s["institutions"].get(c["claimant"], {}).get("name") or c["claimant"]).lower() for c in w.claims_on(("herd", hid))}
    return want in names or any(want in x or x in want for x in names | owners if x)


def herd_chance(w, name, hid, pos) -> float:
    """The noticing rule on a stretch (information/noticing.md): own x the terrain's sight x presence (1.0) x the eye, x5 searching."""
    h = w.s["herds"][hid]
    sight = EV.visibility(w, h["node"], sense="sight", cover=RD.st_cover(w, h["node"], pos))
    att = float(HERDS["road"]["search"]) if searching_for(w, name, hid) else 1.0
    return min(1.0, float(HERDS["own"]) * sight * TH.eye(w, name) * att)


def road_finds(w, today, rec, members, t, pos):
    for hid, h in HE.on_stretch(w, t["road"], pos).items():
        if h.get("with"):
            continue
        finder = next((n for n in members if w.rng("herd-find", w.d, n, hid).random() < herd_chance(w, n, hid, pos)), None)
        if finder:
            today["road"]["herds"].append({"id": f"herd:{hid}:{finder}:{w.d}", "kind": "herd", "road": t["road"], "pos": pos, "herd": hid,
                                           "members": members, "finder": finder, "label": f"{HG.herd_words(h)} loose by the road"})
            rec.setdefault("herds", []).append({"by": finder, "herd": hid})


def road_splits(w, today, rec, members, t, pos):
    """A group breaking off a herd the party accompanies (D2-128): a call only if it is a quarter of the herd or 3 head or more and a
    drover notices it (D2-127)."""
    for hid, h in list(w.s["herds"].items()):
        if h.get("with") not in members or HG.head(h) <= 0:
            continue
        n = HG.head(h)
        r = {"herds": []}
        new = HE.split(w, hid, r, drove=len(members))
        if not new:
            continue
        HG.strayed(w, t["road"], new, w.d, t["from"], t["road"])
        k = HG.head(w.s["herds"][new])
        rec.setdefault("splits", []).append({"herd": hid, "new": new, "head": k})
        big = k >= float(HERDS["call"]["share"]) * n or k >= int(HERDS["call"]["head"])
        saw = next((m for m in members if w.rng("split-see", w.d, m, new).random() < herd_chance(w, m, new, pos)), None)
        if big and saw:
            today["road"]["splits"].append({"id": f"split:{new}:{w.d}", "kind": "split", "road": t["road"], "pos": pos, "herd": hid,
                                            "new": new, "members": members, "finder": saw,
                                            "label": f"{k} head breaking away from {h['name']}"})
        elif saw:
            for m in members:
                RD.note(w, m, f"{k} head strayed off from {h['name']} at {RD.stretch_name(w, t['road'], pos)}", first=True)


@FUS.source("herd")
def _src_herds(w, today):
    return [dict(f, structure="road") for f in (today.get("road") or {}).get("herds", [])]


@FUS.source("split")
def _src_splits(w, today):
    return [dict(f, structure="road") for f in (today.get("road") or {}).get("splits", [])]


def whose_herd(w, name, hid) -> str:
    """What a finder makes of whose beasts these are: its own household's it knows; a neighbour's from its own village it knows by
    sight; strangers' it cannot tell."""
    h = w.s["herds"][hid]
    holders = [c["claimant"] for c in w.claims_on(("herd", hid)) if c.get("grounds") != "found"]
    if {name, w.household_of(name)} & set(holders):
        return f" They are your own: {h.get('base_name') or h['name']}."
    home = w.s["parcels"].get(h["home"] or "", {}).get("node")
    mine = {BL.node_of(w, b) for b in w.homes(name)}                # the village one lives in
    if home and home in mine:
        names = sorted({w.s["institutions"].get(c, {}).get("name", c) for c in holders})
        return f" You know them: {h.get('base_name') or h['name']}" + (f", {' and '.join(names)}'s" if names else "") + "."
    return " Whose they are you cannot tell."


@FUS.detector("herd")
def _det_herd(w, today, e):
    n = e["finder"]
    return {n: f"by the road, at {RD.stretch_name(w, e['road'], e['pos'])}, you come upon beasts with nobody minding them: "
               f"{e['label']}.{whose_herd(w, n, e['herd'])} A herd loose on the road soon dies or is lost for good"}


@FUS.detector("split")
def _det_split(w, today, e):
    return {e["finder"]: f"on the road, at {RD.stretch_name(w, e['road'], e['pos'])}: {e['label']}, off into the {RD.st_cover(w, e['road'], e['pos'])}"}


def _hold_found(w, name, e):
    """Whoever takes a found herd holds it (D4-23): a claim for the taker's household (or itself); the owner's claim stays, for custom and
    law."""
    hid = e["herd"]
    me = w.household_of(name) or name
    if not any(c["claimant"] == me for c in w.claims_on(("herd", hid))):
        w.apply("claim", e["road"], thing=("herd", hid), claimant=me, rights=["access", "withdrawal"], grounds="found")


@FUS.choice("herd", "drive on")
@FUS.choice("herd", "drive back")
def _ch_drive(w, today, name, e, a):
    h = w.s["herds"].get(e["herd"])
    if not h or h["node"] != e["road"] or h.get("with"):
        raise Refused("the beasts are not there to drive", code="not_here")
    t = w.s["people"][name]["transit"]
    back = str(a.get("do")).lower() == "drive back"
    toward = t["from"] if back else t["to"]
    HE.drive_stretch(w, e["herd"], toward)
    if back:                                                                    # a stretch back and a stretch again: two days more
        for n in e["members"]:
            RD.delay(w, n, 2)
    word = f"back toward {w.s['nodes'][toward]['name']}" if back else f"on toward {w.s['nodes'][toward]['name']}"
    RD.note(w, name, f"you found {_words(w, e['herd'])} loose by the road and drove them a stretch {word}", first=True)
    return f"You drove the beasts a stretch {word} and left them there."


@FUS.choice("herd", "accompany")
def _ch_accompany(w, today, name, e, a):
    h = w.s["herds"].get(e["herd"])
    if not h or h["node"] != e["road"] or h.get("with"):
        raise Refused("the beasts are not there to take", code="not_here")
    t = w.s["people"][name]["transit"]
    to = str(a.get("to") or "").strip().lower()
    if to in ("back", "home", w.s["nodes"][t["from"]]["name"].lower()):
        for n in e["members"]:
            if not w.s["people"][n]["transit"].get("turned"):
                RD.turn_back(w, n)
    _hold_found(w, name, e)
    HE.accompany(w, e["herd"], name)
    dest = w.s["nodes"][w.s["people"][name]["transit"]["to"]]["name"]
    RD.note(w, name, f"you found {_words(w, e['herd'])} loose by the road and took them along to {dest}", first=True)
    return f"You took the beasts along with you, toward {dest}; they go at your pace."


@FUS.choice("herd", "leave")
def _ch_leave_herd(w, today, name, e, a):
    RD.note(w, name, f"you saw {_words(w, e['herd'])} loose by the road and left them", first=True)
    return "You left the beasts where they were."


@FUS.choice("split", "go after them")
def _ch_after(w, today, name, e, a):
    """Rounding them up costs the party a day; the group rejoins the herd it broke from."""
    new, hid = w.s["herds"].get(e["new"]), w.s["herds"].get(e["herd"])
    if not new or not hid or new["node"] != e["road"]:
        raise Refused("they are gone", code="not_here")
    HG.merge(w, e["road"], e["herd"], e["new"])
    for n in e["members"]:
        RD.delay(w, n, 1)
        RD.note(w, n, f"some of the beasts broke away at {RD.stretch_name(w, e['road'], e['pos'])}; rounding them up cost a day", first=True)
    return "You went after them and brought them back; it cost the day."


@FUS.choice("split", "let them go")
def _ch_let_go(w, today, name, e, a):
    for n in e["members"]:
        RD.note(w, n, f"{e['label']} at {RD.stretch_name(w, e['road'], e['pos'])}; you let them go", first=True)
    return "You let them go and kept the rest together."


def _words(w, hid) -> str:
    return HG.herd_words(w.s["herds"][hid])


def register_fuse() -> tuple:
    """The fuse kinds of herds on the road: registered by the decorators above when this module loads. The day calls this as it loads,
    so the kinds are there before any night's fuse, as when they lived in roads.py."""
    return ("herd", "split")


def road_morning(w) -> list:
    """The herds on the roads before the parties move: herds a party accompanies go with it (D2-127); a pack ox grazes or eats hay
    from the load (D2-136). What the pack oxen ate, for the night's record."""
    HE.follow(w)
    return HE.feed_pack(w)


def on_the_road(w, today, rec, members, t, pos) -> None:
    """A party's herds on its stretch tonight: a herd found loose, then groups breaking off a herd it drives."""
    road_finds(w, today, rec, members, t, pos)
    road_splits(w, today, rec, members, t, pos)
