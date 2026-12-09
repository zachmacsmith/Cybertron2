"""Herd husbandry (DA-24: herding carved whole; economy/livestock.md): how many head the people with a herd hold, which herd an act
on beasts is done to, the acts on a herd (herding it, milking, slaughter, driving it to another parcel), and the herds' feeding in
the night (grass, what they ate in a crop, fodder from the holders' stores; hunger, calving, milk, dung, grazed stubble). Moved
from farming's farm.py, where it lived beside the crops.
"""
from __future__ import annotations

from cybertron2.engine.data import FITTINGS, ITEMS, TECHNIQUES
from cybertron2.engine.features.farming.farm import base, grow_days                # item 2 (the pair uncoupled): grazed stubble
from cybertron2.engine.features.farming.state import plots_of, records, soil_now   # reads and writes farming's holdings
from cybertron2.engine.features.herding import state as HG                          # the herds' records, inside the folder
from cybertron2.engine.features.herding.state import ROLE_OF, ROLE_WORD, ROLES, head, herd_words
from cybertron2.engine.here import Refused
from cybertron2.engine.owners import goods as GO
from cybertron2.engine.owners import parcels as PA
from cybertron2.engine import tags as TG
from cybertron2.engine.world import and_list

KINDS = ("herd", "milk", "slaughter")          # the yields of the acts on a herd (data.TECHNIQUES)


def act(here, mind, tech, key, place_name, out, m, tm, a) -> tuple:
    """The cattle yields. Returns (got, gives, word, thing)."""
    t = TECHNIQUES[tech]
    y = t["yield"]
    k = y["kind"]
    if k == "herd":
        hid = _herd_on(here, key, a)
        here.do(HG.watch, hid, here.day)
        here.do(HG.tend, hid, here.day, here.name)                # herders today: each holds about 30 head (D2-128)
        return 0.0, None, f"You watched {here.herds()[hid]['name']} on {place_name} today.", ("herd", hid)
    if k == "milk":
        hid = _herd_on(here, key, a, role="cows")
        h = here.herds()[hid]
        mk = h["milked"] if h["milked"]["day"] == here.day else {"day": here.day, "n": 0}
        n = min(int(y["cows"]), int(round(h.get("in_milk", 0.0))) - mk["n"])
        here.do(HG.milk, hid, here.day, n, here.name)
        return round(n * float(y["each"]) * m, 2), "milk", "", ("herd", hid)
    if k == "slaughter":
        return _slaughter(here, key, out, a, y)
    raise Refused(f"{tech} cannot be done that way")


def herd_capacity(p, h, day, drovers=0) -> int:
    """How many head the people with a herd hold together (D2-128): 10 a drover on a road, 30 a herder on pasture, about 6 unherded."""
    from cybertron2.engine.data import HERDS
    cap = HERDS["capacity"]
    if drovers:
        return int(cap["drover"]) * drovers
    hd = h.get("herders") or {}
    n = int(hd.get("n", 0)) if hd.get("day") == day else 0
    return int(cap["herder"]) * n if n else int(cap["unherded"])


def own_or_free(here, hid) -> bool:
    return "access" in here.rights(("herd", hid)) or not here.claims(("herd", hid))


def _herd_on(here, key, a, role=None, consume=False):
    """The herd an act on beasts is done to (D2-304, D2-305): named ("thing": its tag or name), any herd here, another's too, and
    called what it is; unnamed, a kill (slaughter) is refused, listing the herds and tags, since it uses a beast up (D2-304);
    unnamed, herding and milking touch only one's own or one's household's, never another's (D2-305). W-202: the fallback to
    anyone's herd killed a neighbour's calf in World 0b."""
    hs = [hid for hid, h in here.herds().items() if h["parcel"] == key and head(h) > 0 and (role is None or int(h.get(role, 0)) > 0)]
    want = str(a.get("thing") or "").strip().lower()
    named = TG.resolve(here._w, here.name, want) if want else None             # by its tag, or a name one gave it (D4-68)
    plain = TG.strip(want).strip()                                             # or by its name, with or without the tag
    pick = next((hid for hid in hs if want and (want == hid.lower() or plain in (TG.strip(here.herds()[hid]["name"]).lower(),
                                                                               str(here.herds()[hid].get("base_name") or "").lower())
                                                or (named and named == here.herds()[hid].get("tag")))), None)
    if not hs:
        raise Refused("there are no beasts there")
    if pick:
        return pick
    def listed(ids):
        out = []
        for x in ids:
            nm, tg = here.herds()[x]["name"], here.herds()[x].get("tag")
            out.append(nm if not tg or f"({tg})" in nm else f"{nm} ({tg})")
        return ", ".join(out)
    mine = here.household()
    own = [hid for hid in hs if any(c["claimant"] in (here.name, mine) for c in here.claims(("herd", hid)))
           or not here.claims(("herd", hid))]                              # one's own, or nobody's: never another's (D2-305)
    if consume:                                                            # a kill names its target (D2-304, Zach: "Killing herds
        beast = ROLE_OF.get(str(a.get("item") or "").lower().strip()) or ROLE_OF.get(want)   # ... should need target"): the herd,
        if not beast:                                                      # or the beast (cow, ox, bull, calf) from one's own herd
            raise Refused("say which beast (\"item\": cow, ox, bull or calf) or which herd (\"thing\"): " + listed(hs))
        if len(own) > 1:
            raise Refused("you have more than one herd here: say which (\"thing\"): " + listed(own))
    if not own:
        raise Refused("none of the beasts here are yours: " + listed(hs) + "; name the herd (\"thing\") if you mean another's")
    return own[0]


def _slaughter(here, key, out, a, y):
    hid = _herd_on(here, key, a, consume=True)
    h = here.herds()[hid]
    want = ROLE_OF.get(str(a.get("item") or "").lower().strip()) or ROLE_OF.get(str(a.get("thing") or "").lower().strip())
    role = want or next(r for r in ("young", "cows", "oxen", "bulls") if int(h.get(r, 0)) > 0)
    if int(h.get(role, 0)) <= 0:
        raise Refused(f"there is no {ROLE_WORD[role][0]} in {h['name']} ({herd_words(h)})")
    here.do(HG.lose, hid, role)
    gives = y["gives"][role]
    for item, q in gives.items():
        here.apply("create", dst=out, item=item, qty=q, why="slaughter")
    here.do(PA.slaughtered, key, {"beast": ROLE_WORD[role][0], "herd": h["name"], "by": here.name})   # for its signs (D4-71)
    word =f"You slaughtered a {ROLE_WORD[role][0]} of {h['name']}: " + ", ".join(f"{q:g} {i}" for i, q in gives.items()) + "."
    return 0.0, None, word, ("herd", hid)


def drive(here, a, party) -> str:
    """Move beasts to another parcel here (D4-44: a bull kept apart does not breed). Moving part of a herd makes a herd of its own,
    held as the first was; beasts brought to a herd held the same way join it."""
    hid = here.herd(a.get("thing") or a.get("what") or "")
    if hid is None:
        raise Refused("there is no herd here by that name")
    h = here.herds()[hid]
    to = here.parcel(a.get("to") or a.get("at") or "")
    if to is None:
        raise Refused(f"there is no place called {a.get('to')!r} here to drive them to")
    if here.parcels()[to]["cover"] not in ("pasture", "meadow", "field", "scrub", "forest", "built", "heath", "moor", "fen", "saltmarsh"):
        raise Refused(f"beasts cannot be kept on {here.parcels()[to]['name']}")
    if here.calendar()["season"] == "winter":                                  # housed in stalls: not driven off without coming in
        from cybertron2.engine.features.building import buildings as BL
        mine = {c["claimant"] for c in here.claims(("herd", hid))}
        held = {bid: b for bid, b in here.buildings().items() if mine & {c["claimant"] for c in here.claims(("building", bid))}}
        share, bid = BL.stall_share(h, held, head(h))
        if share > 0 and not here.can_enter(bid):
            raise Refused(f"{h['name']} are in the stalls of {here.buildings()[bid]['name']}, behind its barred door")
    word = str(a.get("item") or "").lower().strip()
    roles = list(ROLES) if word in ("", "all", "the herd", "herd", "them") else [ROLE_OF.get(word)]
    if roles == [None]:
        raise Refused(f"{word!r} is not a kind of beast in a herd (cow, ox, bull, calf, or all)")
    qty = a.get("qty")
    moving = {r: int(h.get(r, 0)) if qty is None or len(roles) > 1 else min(int(h.get(r, 0)), int(qty)) for r in roles}
    if sum(moving.values()) <= 0:
        raise Refused(f"{h['name']} has none of those ({herd_words(h)})")
    claims = [(c["claimant"], c["rights"], c["grounds"]) for c in here.claims(("herd", hid))]
    whole = all(moving.get(r, 0) == int(h.get(r, 0)) for r in ROLES)
    dest = next((x for x, g in here.herds().items() if x != hid and g["parcel"] == to and g["kind"] == h["kind"]
                 and sorted((c["claimant"], tuple(c["rights"])) for c in here.claims(("herd", x)))
                 == sorted((c[0], tuple(c[1])) for c in claims)), None)
    milk = min(float(h.get("in_milk", 0.0)), float(moving.get("cows", 0)))
    if whole and dest is None:
        here.do(HG.settle, hid, to)
        if h.get("with"):                                                    # a led beast turned out: let go there (D2-136)
            here.do(HG.unled, hid)
        moved_to = hid
    else:
        if dest is None:
            dest = here.do(HG.apart, hid, to)
            for claimant, rights, grounds in claims:
                here.apply("claim", thing=("herd", dest), claimant=claimant, rights=rights, grounds=grounds)
        here.do(HG.part, hid, dest, moving, milk)
        moved_to = dest
    what = ", ".join(f"{n} {ROLE_WORD[r][0 if n == 1 else 1]}" for r, n in moving.items() if n)
    here.do(HG.driven, moved_to, here.day, h["parcel"], to, here.name)
    pname = here.parcels()[to]["name"]
    here.event("work", f"{here.name} drove {what} of {h['name']} to {pname}", actor=here.name, about=[f"herd:{moved_to}", f"parcel:{to}"],
               salience=0.3, tags=["animals"])
    here.record("drive", None, party, site=to)
    return f"You drove {what} to {pname}."


def _fodder_stores(w, hid) -> list:
    """The stores at the herd's node of whoever holds it (the holders' houses and buildings)."""
    h = w.s["herds"][hid]
    holders = {c["claimant"] for c in w.s["claims"].values() if tuple(c["thing"]) == ("herd", hid) and not c.get("ended")}
    out = []
    for bid, b in w.s["buildings"].items():
        if b["node"] != h["node"]:
            continue
        bh = {c["claimant"] for c in w.s["claims"].values() if tuple(c["thing"]) == ("building", bid) and not c.get("ended")}
        if bh & holders:
            out.append(b["stock"])
    return out


def feed(w, rec):
    """The herds' night (after herds.night and the hidden ways regrowing): grass, what they ate in a crop, then fodder from the
    holders' stores; hunger, starving, calving, milk, dung where they stand, and grazed stubble and fallow."""
    cp = w.p["cattle"]
    f = w.p["farming"]
    year = w.year_days()
    winter = w.calendar()["season"] == "winter"
    slot = grow_days(year, "grain")
    for hid, h in sorted(w.s["herds"].items()):
        n = head(h)
        if n <= 0:
            continue
        node, pid = h["node"], h["parcel"]
        if node not in w.s["nodes"] or pid is None:                            # on a road (herds.py)
            continue
        par = w.s["parcels"][pid]
        need = float(n)
        got = 0.0
        stalled = 0.0
        if winter:                                                             # housed in stalls in winter (D2-45; 02zh §4)
            from cybertron2.engine.features.building import buildings as BL
            mine = {c["claimant"] for c in w.claims_on(("herd", hid))}
            held = {bid: b for bid, b in w.s["buildings"].items() if b["node"] == node
                    and mine & {c["claimant"] for c in w.claims_on(("building", bid))}}
            stalled, _ = BL.stall_share(h, held, n)
            need *= 1 - stalled * (1 - float(FITTINGS["stalls"]["fodder"]))
        ate = h.get("ate") or {}
        if ate.get("day") == w.d:                                              # what it ate and trampled in a crop (herds.trample)
            got += min(need, float(ate["q"]))
        g = par["res"].get("grass")
        if g and got < need:
            got += w.apply("draw", node, parcel=pid, key="grass", qty=round(min(need - got, max(0.0, g["S"] - 0.05 * g["K"])), 4))
        if got + 1e-9 < need:                                                  # then fodder from the holders' stores (D4-42),
            fodder = sorted((i for i, d in ITEMS.items() if d.get("fodder")), key=lambda i: (-float(ITEMS[i].get("spoil", 0)), i))
            got += GO.use_up(w, node, _fodder_stores(w, hid), fodder, need - got, worth=lambda i: float(ITEMS[i]["fodder"]),   # the
                             why="fodder")[0]                                                                                   # perishable first
        fed = got + 1e-6 >= 0.9 * need
        hungry = 0 if fed else int(h.get("hungry", 0)) + 1
        HG.hunger(w, node, hid, hungry)
        milk = float(h.get("in_milk", 0.0))
        milk -= milk / max(1.0, float(cp["in_milk_share"]) * year)              # a cow is in milk 0.6 of the year after calving
        if hungry >= 2:
            milk *= float(cp["hungry_milk"])
            w.event(node, "herd", f"{h['name']} are hungry: ribs showing, lowing at the gate", about=[f"herd:{hid}"], salience=0.4,
                    tags=["animals", "food"])
        if hungry >= int(cp["starve_nights"]):
            role = next(r for r in ("young", "cows", "oxen", "bulls") if int(h.get(r, 0)) > 0)
            HG.lose(w, node, hid, role, recount_=False)
            from cybertron2.engine import things as TH                         # it lies where it fell (D4-52)
            TH.leave_carcass(w, node, ROLE_WORD[role][0], h["name"], [c["claimant"] for c in w.claims_on(("herd", hid))], "starved",
                             TECHNIQUES["slaughter"]["yield"]["gives"][role], parcel=pid)
            milk = min(milk, float(w.s["herds"][hid]["cows"]))
            w.event(node, "herd", f"a {ROLE_WORD[role][0]} of {h['name']} died of hunger in the night", about=[f"herd:{hid}"],
                    salience=0.6, tags=["animals", "death"])
            rec["herds"].append((hid, "starved", role))
        if fed and int(h.get("bulls", 0)) > 0 and int(h.get("cows", 0)) > 0:  # breeding where a bull is with the cows (D4-44)
            acc = float(h.get("births", 0.0)) + int(h["cows"]) * float(cp["births"]) * float(cp["survive"]) / year
            while acc >= 1.0:
                acc -= 1.0
                HG.calve(w, node, hid, w.d)
                milk = min(float(w.s["herds"][hid]["cows"]), milk + 1.0)
                w.event(node, "herd", f"a calf was born to {h['name']} on {par['name']}", about=[f"herd:{hid}"], salience=0.4,
                        tags=["animals"])
                rec["herds"].append((hid, "calf"))
            HG.gestate(w, node, hid, round(acc, 4))
        HG.lactate(w, node, hid, round(max(0.0, milk), 4))
        dS = (par["res"].get("dung") or {}).get("S", 0.0)                       # dung where they stand
        kept = 1 + stalled * (float(FITTINGS["stalls"]["dung"]) - 1)             # dung kept in the stalls (D2-45)
        PA.dunged(w, node, pid, round(dS + n * float(cp["dung"]) * kept / year, 4))
        if par["cover"] == "field":                                            # grazed stubble and fallow (D4-39), holding by holding
            r, level = f["grazed"]
            dd = 1 - (1 - float(r)) ** (1 / slot)
            for hd, rc in records(par):
                if not rc.get("crop") and plots_of(par, hd) > 0:
                    soil_now(w, node, pid, hd, round(rc["fertility"] + dd * max(0.0, float(level) * base(par) - rc["fertility"]), 4))
        HG.recount(w, node, hid)


def not_ready(here, y, key, p) -> str:
    """Why one cannot herd, milk or slaughter on this parcel now (farm.ready), or "" if one can."""
    hs = [h for h in here.herds().values() if h["parcel"] == key and head(h) > 0]
    if not hs:
        return f"there are no beasts on {p['name']}"
    if y == "milk":
        n = sum(int(round(h.get("in_milk", 0.0))) - (h["milked"]["n"] if h["milked"]["day"] == here.day else 0) for h in hs)
        if n <= 0:
            by = sorted({x for h in hs if h["milked"]["day"] == here.day for x in h["milked"].get("by") or []})
            return "no cow there is in milk" if not any(h.get("in_milk", 0) >= 0.5 for h in hs) else \
                "the cows in milk are milked today" + (f": {and_list(by)} milked them" if by else "")
    if y == "herd" and all(h.get("watched") == here.day and head(h) <= herd_capacity(here.p, h, here.day) for h in hs):
        by = sorted({x for h in hs if (h.get("herders") or {}).get("day") == here.day for x in (h["herders"].get("by") or [])})
        return "the beasts there are watched today" + (f": {and_list(by)} {'is' if len(by) == 1 else 'are'} watching them" if by else "")
    return ""


def unready(here, y, key, p) -> str:
    """Why the beasts on this parcel are not ready for this work (knowledge.ready), or "" if they are."""
    hs = [h for h in here.herds().values() if h["parcel"] == key]
    if not hs:
        return f"there are no beasts on {p['name']}"
    if y == "milk":
        h = hs[0]
        if int(h.get("in_milk", 0)) <= 0:
            return "no cow there is in milk"
        if h["milked"]["day"] == here.day and h["milked"]["n"] >= int(h["in_milk"]):
            by = h["milked"].get("by") or []
            return f"the cows in milk have all been milked today ({h['in_milk']} of them)" + (f", by {', '.join(by)}" if by else "")
    if y == "slaughter" and hs[0]["count"] <= 0:
        return "there are no beasts left"
    return ""

