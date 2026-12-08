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

GENERATE_OWN = {"seed", "places", "features", "configuration_params", "roads", "require", "warn_only", "allow", "sim", "bounds",
                "coast_side", "_people", "_names"}
PLACE = {"at", "within", "terrain", "on", "lake_km2", "resources", "soil", "land", "is", "has", "kind", "days_out", "households",
         "room", "vacant", "mix", "cells", "fish", "food_share", "heat_share", "short_of", "plenty_of", "livelihoods",
         "wet", "dry", "sheltered", "exposed", "remote", "at a crossroads"}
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
    conf = gen.get("configuration")
    if conf is not None and conf not in V.CONFIGS:
        out.append(f"generate.configuration: {conf!r} is not a named configuration ({', '.join(sorted(V.CONFIGS))})")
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


def validate(spec: dict) -> None:
    faults = check(spec)
    if faults:
        raise StatementError("the statement has faults the generator would not see:\n  " + "\n  ".join(faults))
