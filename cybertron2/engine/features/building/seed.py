"""Building's seed steps (DA-24 item 4, rule B: building carved whole; D2-9; review 02zh, D4-85): a building made from its record,
at the world's seeding or when a raise puts one up on a lot; the default free floor of seeded buildings fitted to the ground; and
shelter in levels. Moved from world.py (World._new_building, World._fit_seed_free, seed_buildings), which calls them through
building's api.
"""
from __future__ import annotations

from cybertron2.engine import packages as PKG
from cybertron2.engine.data import FITTING_ALIAS, MONUMENTS, SPACE
from cybertron2.engine.features.building import api as BL
from cybertron2.engine.features.building import buildings as BLD   # its own module: ground_used are not interface names (DA-25 R5)
from cybertron2.engine.features.building import state as BST   # its own module: check, given are not interface names (DA-25 R5)
from cybertron2.engine.owners import goods as GO


def made(w, bid, b) -> None:
    """A building from its record (a world file's, or a raise's): its stock, rooms, fittings, monument and packages' own fields."""
    s = w.s
    goods = GO.listed(b.get("stock"), f"building {bid}")
    cid = GO.stock(s, bid, goods)
    fittings = {FITTING_ALIAS.get(k, k): v for k, v in (b.get("fittings") or {}).items()}
    rooms = BL.seed_rooms(b, fittings, goods)                                  # floor enough for what is in it (02zh §1)
    BL.building(s, bid, w.node_of(b["parcel"]), b["parcel"], b.get("name", bid), b.get("structure", "wattle"), rooms, fittings,
                int(b.get("condition", 2)), b.get("door", "open"), cid, b.get("unfinished"), b.get("tier", "plain"))
    if b.get("monument"):
        if b["monument"] not in MONUMENTS:                                      # a package's monument with the package off
            raise ValueError(f"building {bid}: no monument {b['monument']!r} (its package is not installed: packages.INSTALLED)")
        BL.monument(s, bid, b["monument"])
    for f in PKG.hook("building.made"):                                         # a package's own fields (`building.made`): a weir's crew,
        BST.given(s, bid, f(b))                                                  # a weir's or a mill's gap, a weir's sections
    BL.seeded(s, bid, description=b.get("description"), by=b.get("household") or "", lines=b.get("lines"),
              fitting_work=b.get("fitting_work"), lasts_until=b.get("lasts_until"))


def _fit_free(w, specs) -> None:
    """The default free floor of seeded buildings (D4-85) only while each parcel keeps ground for a small room: where it would
    not, those buildings are seeded with none, last first."""
    s = w.s
    keep = int(SPACE["seed_keep_ground"])
    for pid, par in s["parcels"].items():
        total = BL.ground_total(par)
        if not total:
            continue
        mine = [bid for bid, x in specs.items() if x.get("parcel") == pid and "free" not in x and bid in s["buildings"]
                and not x.get("rooms") and x.get("structure") != "camp" and not x.get("monument")]
        for bid in reversed(mine):
            if BLD.ground_used(pid, par, s["buildings"]) <= total - keep:
                break
            x = specs[bid]
            b = s["buildings"][bid]
            BL.refloored(s, bid, BL.seed_rooms({**x, "free": 0}, b["fittings"], w.goods(b["stock"])))


def seed(w, spec) -> None:
    """A world file's buildings (their entries checked, DA-24 rule C), the free floor that fits, shelter in levels; every record
    checked."""
    s = w.s
    BL.check_spec(spec)
    for bid, b in (spec.get("buildings") or {}).items():
        made(w, bid, b)
    _fit_free(w, spec.get("buildings") or {})
    if BL.levels_on(w):                                                  # shelter in levels (brief 4 §3): from the coarse condition
        for bid, b in s["buildings"].items():
            BL.levelled(s, bid, (spec.get("buildings") or {}).get(bid, {}).get("level", BL.LEVEL_OF_COND.get(int(b["condition"]), 5)))
    BST.check(s)
