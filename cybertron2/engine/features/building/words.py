"""Building in the prompt's words (DA-24 item 4, rule B: building carved whole): a parcel's ground in spaces, used and free (D2-164,
D2-154), and a building as anyone there sees it (02zh §9). Moved from prompt.py, which calls them through building's api.
"""
from __future__ import annotations

from cybertron2.engine import packages as PKG
from cybertron2.engine.data import MONUMENTS, TIERS
from cybertron2.engine.features.building import api as BL
from cybertron2.engine.features.building import buildings as BLD, state as BD   # its own module: ground_used, space_words are not interface names (DA-25 R5)


def ground_words(here, pid, p) -> str:
    """A parcel's ground as anyone there sees it (D2-164, D2-154): on built ground and scrub, its buildings and its ground in spaces,
    used and free; on fields, pasture and meadow, its size in plots."""
    total = BL.ground_total(p)
    if total > 0:
        n = sum(1 for b in here.buildings().values() if b["parcel"] == pid)
        used = BLD.ground_used(pid, p, here.buildings())
        word = "built ground" if p["cover"] == "built" else p["cover"]
        room = f"room for {total - used} more spaces" if used < total else "no room left"
        return f"{word}; {n} building{'s' if n != 1 else ''}, {used} of {total} spaces used, {room}"
    if p["cover"] in ("field", "pasture", "meadow"):
        return f"{p['cover']}; {p['size']:g} plot{'s' if p['size'] != 1 else ''}"
    return p["cover"]


def building_line(here, bid, held) -> str:
    """A building as anyone here sees it (02zh §9): what it is, its rooms and storeys, its floor used and free, its tier, who holds
    it (`held`, the holders' words), and its description, quoted as its builders' words."""
    b = here.buildings()[bid]
    tw = TIERS[BL.tier(b)]["words"]
    if b.get("monument"):
        what = MONUMENTS[b["monument"]]["label"]
        what = (f"a grand {what[2:]}" if BL.tier(b) == "grand" else f"{what}, {tw}") if tw else what
        head = f"- {b['name']}: {what}"
    else:
        tier = ("grand" if BL.tier(b) == "grand" else tw)
        rooms = BL.room_words(b) if b["structure"] != "camp" else ""
        storeys = BL.storeys(b)
        head = (f"- {b['name']}: {b['structure']}" + (f", {tier}" if tier else "") + (f", {rooms}" if rooms else "")
                + (f" in {storeys} storeys" if storeys > 1 else "") + f"; {BLD.space_words(b, here.stock(bid))}")
        wk = b.get("works")
        if wk:
            head += f"; {BL.works_words(wk)} under way"
    head += "".join(f(here, bid) for f in PKG.hook("building.line"))      # a package's own: a weir's gap and sections
    desc = (b.get("description") or {}).get("text")
    return head + (f"; held by {held}" if held else "") + (f"; its builders' words: \u201c{BL.cap_text(desc, 'description')}\u201d" if desc else "")


def tier_words(x, bid) -> str:
    """A rich or grand building or monument, as it is named on arrival and in the village (D2-171): "" for plain and fine."""
    b = BD._rec(x, bid)
    t = b.get("tier") or "plain"
    if t not in ("rich", "grand"):
        return ""
    what = MONUMENTS[b["monument"]]["label"][2:] if b.get("monument") else ("house" if (b.get("fittings") or {}).get("beds") else "building")
    return f"{b['name']}, a grand {b['structure'] if not b.get('monument') else ''} {what}".replace("  ", " ") if t == "grand" \
        else f"{b['name']}, a richly built {what}"
