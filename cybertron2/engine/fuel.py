"""Fuel, counted in heat (economy/goods.md "Fuel, in heat", economy/lodging.md "Shelter and fire": D2-157, D2-159; D2-288, D2-290):
timber 1.25, firewood 0.5, charcoal 2; a fire draws by the household's order. Moved out of forests.py, which holds the woods (QA-68):
the fire's, the smoke's and the open fire's fuel is the core's."""
from __future__ import annotations

from cybertron2.engine.data import ITEMS, PHYSICS
from cybertron2.engine.owners import goods as GO

def heat_of(goods: dict, order=None) -> float:
    return sum(float(goods.get(i, 0.0)) * float(ITEMS[i]["heat"]) for i in (order or fuel_order()) if i in ITEMS)


def fuel_order() -> list:
    return list(PHYSICS["heat"]["order"])


def burn(w, place, stores, heat, why="fire", order=None) -> float:
    """Burn fuel for `heat` from containers in order, each by the fuel order (firewood, then timber, then charcoal: D2-157), all or
    nothing: used up through the goods' owner (LR-1). Returns the heat got (0 if there was not enough)."""
    order = order or fuel_order()
    if sum(heat_of(w.goods(cid), order) for cid in stores) + 1e-9 < heat:
        return 0.0
    GO.use_up(w, place, stores, order, heat, worth=lambda i: float(ITEMS[i]["heat"]), why=why)
    return heat


def fuel_words(heat) -> str:
    """'2 firewood or 0.5 timber': what a heat takes, in the cheap fuels."""
    return " or ".join(f"{float(heat) / float(ITEMS[i]['heat']):g} {i}" for i in ("firewood", "timber"))
