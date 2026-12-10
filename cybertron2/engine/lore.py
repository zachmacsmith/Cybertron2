"""Lore (D4-105): what families know from long practice, which the rules never tell anyone. Each LORE row is seeded at the start as
a line kept for good (memory.seed_line, D4-64) to those it fits; it passes on as any kept line does (a carer to a child, talk).
Those without it learn by trying, by being told, or by watching others.

- sowing: when each crop does best sown, and when it still does well, by halves of the seasons, read from the engine's own growth
  (farm.season_run, D4-106; D4-114), and that winter grain wants a winter. Sown at another time a crop grows as the season lets it, and nobody is told why.
"""
from __future__ import annotations

from cybertron2.engine.data import CROPS, LORE, SEASONS
from cybertron2.engine.features.farming import api as FM
from cybertron2.engine.rows.life import MINOR
from cybertron2.engine import packs as PK


def text(key) -> str:
    if key == "sowing":
        bits = []
        for fam, (best, well) in FM.sowing_times().items():
            bits.append(sow_line(fam, best, well))
        wants = [d["names"][0] for d in CROPS.values() if d.get("needs_winter") is not None]
        return ("; ".join(bits).capitalize() + (f"; {' and '.join(wants)} wants a winter" if wants else "")
                + "; sown at other times, crops come up poor or not at all.")
    raise KeyError(key)




def _when(halves) -> str:
    """Halves of seasons in words: both halves of a season are the season ('in spring'), one is 'early in summer'."""
    out = []
    for s in SEASONS:
        hs = [h for h, s_ in halves if s_ == s]
        if len(hs) == 2:
            out.append(f"in {s}")
        elif hs:
            out.append(f"{hs[0]} in {s}")
    return " or ".join(out) if len(out) <= 2 else ", ".join(out[:-1]) + " or " + out[-1]


def sow_line(fam, best, well) -> str:
    """'barley does best sown early spring, and well late spring'."""
    name = CROPS[fam]["names"][0]
    bit = f"{name} {'do' if name.endswith('s') else 'does'} best sown {_when(best)}"
    return bit + (f", and well {_when(well)}" if well else "")


def best_seasons(season_days=8) -> dict:
    """The seasons in which a crop's best sowing half falls (for callers that want seasons)."""
    return {fam: sorted({s for _, s in best}, key=SEASONS.index) for fam, (best, _) in FM.sowing_times(season_days).items()}


def farmers(w) -> set:
    """Who holds a field: households (their adult members) and people, by their claims."""
    out = set()
    for pid, p in w.s["parcels"].items():
        if p["cover"] != "field":
            continue
        for c in w.claims_on(("parcel", pid)):
            out.add(c["claimant"])
    return out


def fits(w, name, to, holders) -> bool:
    if to == "farmers":
        return name in holders or w.household_of(name) in holders
    return False


def seed(w, name) -> None:
    from cybertron2.engine import memory as MEM
    off = w.spec.get("lore")
    if off is False:
        return
    a = w.s["people"][name]
    if a.get("stage") in MINOR:
        return
    if w.spec.get("skills") and any(isinstance(x, dict) and x.get("source") in ("family lore", "a holding")
                                    for x in ((w.spec.get("agents") or {}).get(name) or {}).get("kept") or []):
        return                                                            # a filled founder: the farmer's FA1, FA2 carry it (W-105)
    holders = None
    for key, row in LORE.items():
        if isinstance(off, dict) and off.get(key) is False or not PK.on(row, PK.of(w)):   # turned off, or its pack is (W-69)
            continue
        holders = farmers(w) if holders is None else holders
        if fits(w, name, row["to"], holders):
            MEM.seed_line(w, name, text(key), "family lore")
