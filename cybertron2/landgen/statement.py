"""The statement checked before anything is built (DV-5): a key or a word the generator does not read is refused by name, never
dropped in silence (a pin `is: [on the river]` placed nothing and said nothing; `_conf` kept only the keys it knew).

What is read, and where:
- `generate:` keys: vocab.DEFAULTS (write._conf), and those write._generate reads itself (GENERATE_OWN);
- a place's pin: settle._pin_mask, choose_sites, settle, allocate_vacant, parcels (PLACE);
- the words a pin may use: `on`, `is`, `has`, `soil`, `land`, `terrain`, `resources`, `short_of`, `plenty_of` (WORDS).

Run settings (days, the cast, the view, prompts, memory, bot policies, a script) are kept apart from the world: a built world is
named by its world part only (world_format.RUN_SETTINGS), so the same world run for 12 days or 40, or under another cast, is one
world.
"""
from __future__ import annotations

from cybertron2.landgen import physical as P, vocab as V

GENERATE_OWN = {"seed", "places", "features", "configuration_params", "roads", "require", "warn_only", "allow", "coast_side", "minds"}
CUSTOM = {"text", "households", "nodes", "fixed"}                            # a custom, as the engine reads it (perceive.seed_knowledge)
PLACE = {"at", "within", "terrain", "on", "lake_km2", "resources", "soil", "land", "is", "has", "kind", "days_out", "households",
         "room", "vacant", "mix", "cells", "fish", "food_share", "heat_share", "short_of", "plenty_of", "livelihoods",
         "wet", "dry", "sheltered", "exposed", "remote", "at a crossroads"}
LAKE = {"kind", "name", "area_km2", "near", "at_km", "within_km", "depth_m"}   # a stated lake (lakes.py)
WORDS = {
    "on": {"river", "big river", "sea", "lake"},
    "is": {"wet", "dry", "sheltered", "exposed", "remote", "at a crossroads", "by the sea", "in the hills", "on an island"},
    "has": {"ford", "mill site", "brine spring"},
    "soil": set(V.WORDS["soil"]),
    "terrain": set(P.TERRAIN_NAMES),
    "resources": {"copper", "stone"},
    "short_of": {"food", "wood"},
    "plenty_of": {"food", "wood"},
}


class StatementError(ValueError):
    """A statement the generator would misread: every fault named."""


def _land_words() -> set:
    from cybertron2.landgen import settle as ST
    return set(V.WORDS["land"]) | set(ST.VACANT_MIX)


def check(spec: dict) -> list[str]:
    """Every fault in a statement's `generate:` block, in words; empty if none."""
    gen = spec.get("generate")
    if gen is None:
        return []
    if not isinstance(gen, dict):
        return [f"generate: a mapping, not {type(gen).__name__}"]
    out = []
    known = set(V.DEFAULTS) | GENERATE_OWN
    out += [f"generate.{k}: not a setting the generator reads" for k in gen if str(k) not in known]
    out += _minds(spec, gen.get("minds"))
    conf = gen.get("configuration")
    if conf is not None and conf not in V.CONFIGS:
        out.append(f"generate.configuration: {conf!r} is not a named configuration ({', '.join(sorted(V.CONFIGS))})")
    for i, f in enumerate(gen.get("features") or []):
        if isinstance(f, dict) and f.get("kind") == "lake" and f.get("area_km2") is None:
            out.append(f"generate.features[{i}]: a lake is stated by its area (area_km2, and near or at_km), not laid as a bowl (at, r)")
        if isinstance(f, dict) and f.get("kind") == "lake" and f.get("area_km2") is not None:
            out += [f"generate.features[{i}].{k}: not a setting of a stated lake ({', '.join(sorted(LAKE))})" for k in f if str(k) not in LAKE]
            near = f.get("near")
            pin = (gen.get("places") or {}).get(near) if near is not None else None
            if near is not None and not isinstance(near, str):
                out.append(f"generate.features[{i}].near: a place or an anchor's name")
            elif isinstance(pin, dict) and pin.get("at") is None and pin.get("on") != "lake":
                out.append(f"generate.features[{i}].near: {near} has no position, so the lake is made anywhere and {near} must be "
                           f"sited on it: give {near} `on: lake` (or an `at`)")
    words = dict(WORDS, land=_land_words())
    for name, pin in (gen.get("places") or {}).items():
        if pin is None:
            continue
        if not isinstance(pin, dict):
            out.append(f"generate.places.{name}: a mapping, not {type(pin).__name__}")
            continue
        for k, v in pin.items():
            k = str(k)
            if k not in PLACE:
                out.append(f"generate.places.{name}.{k}: not a pin the generator reads")
                continue
            allowed = words.get(k)
            if allowed is None:
                continue
            vals = v if isinstance(v, list) else [v]
            bad = [x for x in vals if x is not None and str(x) not in allowed]
            if bad:
                out.append(f"generate.places.{name}.{k}: {', '.join(map(repr, bad))} not understood ({', '.join(sorted(allowed))})")
    return out


def _minds(spec: dict, m) -> list[str]:
    """The minds stage's words (DV-15): `lines` and `ways` on or off, `lore` on, off or a lore line off, `customs` a list. A
    generated world's customs and lore are said here, never beside the generate: block, where the load would add them again."""
    from cybertron2.engine.lore import LORE
    from cybertron2.landgen.write import MINDS
    out = [f"{k}: a generated world's {k} are said under generate.minds.{k} (DV-15)" for k in ("customs", "lore") if k in spec]
    if m is None:
        return out
    if not isinstance(m, dict):
        return out + [f"generate.minds: a mapping, not {type(m).__name__}"]
    out += [f"generate.minds.{k}: not a word the minds stage reads ({', '.join(sorted(MINDS))})" for k in m if str(k) not in MINDS]
    out += [f"generate.minds.{k}: true or false" for k in ("lines", "ways") if k in m and not isinstance(m[k], bool)]
    lore = m.get("lore", True)
    if isinstance(lore, dict):
        out += [f"generate.minds.lore.{k}: not a lore line ({', '.join(sorted(LORE))})" for k in lore if k not in LORE]
        out += [f"generate.minds.lore.{k}: false to turn it off" for k, v in lore.items() if v is not False]
    elif not isinstance(lore, bool):
        out.append("generate.minds.lore: true, false, or {a lore line: false}")
    customs = m.get("customs", [])
    if not isinstance(customs, list):
        return out + ["generate.minds.customs: a list of customs"]
    for i, c in enumerate(customs):
        if not isinstance(c, dict) or not str(c.get("text") or "").strip():
            out.append(f"generate.minds.customs[{i}]: a mapping with its text")
            continue
        out += [f"generate.minds.customs[{i}].{k}: not a word of a custom ({', '.join(sorted(CUSTOM))})" for k in c if str(k) not in CUSTOM]
    return out


def validate(spec: dict) -> None:
    faults = check(spec)
    if faults:
        raise StatementError("the statement has faults the generator would not see:\n  " + "\n  ".join(faults))
