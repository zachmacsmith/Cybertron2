"""The world record's shape and its version (spec/core/world_schema.md, D4-100).

WORLD_SCHEMA is the version of the shape of World.s: its top-level keys, and the fields each record in its tables may hold. It is
stored in every world (s["world_schema"]) and so in every checkpoint of the journal, and in the journal's meta ("world_schema").
Runs from before 4 Nov 2026 have none: version 0, read by their code version (the journal's provenance).

The rule: any change to the shape (a field added, renamed, removed, or changed in meaning or units) adds a line to
spec/core/world_schema.md and bumps WORLD_SCHEMA, and FINGERPRINTS gains the new version's fingerprint. test_cybertron2_schema fails
if a world holds a field not listed here, or if the lists change without the version moving.

`mind` and `know` (each person's
stores) are versioned with the memory and knowledge code, not here; `today` is the day's working record, listed by key."""

import hashlib
import json

WORLD_SCHEMA = 18

TOP = ["acts", "agreements", "books", "buildings", "claims", "containers", "day", "events", "farming", "fuse_calls", "herds", "institutions", "know", "left", "life", "log", "mind", "nodes", "offers", "parcels", "people", "roads", "seq", "tag_seq", "today", "traces", "waters", "wild", "world_schema"]

TODAY = ["_departed", "_floor", "admits", "awake", "book", "care", "care_by", "care_gift", "children_work", "day_seen", "day_watch", "drawn", "fights", "fire", "fled", "fuse", "green_cut", "guards", "heard", "joins", "learn", "left", "memory_done", "night_watch", "partner", "partners", "parties", "party_acts", "road", "route", "skipped_morning", "sleep", "soaked", "teach", "thefts", "travel", "travel_choices", "travel_morning", "try", "turned", "units", "watch", "worked"]

FIELDS = {
    "nodes": ["name", "text", "unexplored", "xy"],
    "roads": ["a", "b", "days", "ends", "stretches", "terrain", "track", "way"],
    "parcels": ["adj", "clearing", "clearing_built", "cover", "ecosystem", "fence", "fight", "grazed", "ground", "height", "hunted", "land", "meeting", "name", "node", "res", "side", "size", "slaughter", "text", "was"],
    "buildings": ["boiled", "broke", "built_day", "changes", "condition", "description", "door", "fire", "fire_hit", "fire_out", "fitting_work", "fittings", "keeper", "lasts_until", "level", "level_since", "lines", "mending", "monument", "name", "node", "parcel", "raided", "rooms", "size", "smoke", "spoilt", "stock", "structure", "theft", "tier", "unfinished", "vermin", "warm", "works", "worn"],
    "herds": ["ate", "base_name", "births", "bulls", "count", "cows", "driven", "gone", "herders", "home", "hungry", "in_milk", "kind", "last_calf", "lost", "milked", "name", "node", "oxen", "pack", "parcel", "pos", "split_day", "split_of", "strayed_in", "tag", "watched", "with", "young"],
    "containers": ["beast", "birds", "body", "buried", "burnt", "by", "cached", "cairn", "cairn_by", "cairn_day", "catch", "caught", "cause", "crew", "day", "depth", "died", "door", "dug", "eaten", "goods", "grave", "hidden", "holders", "household", "in", "kind", "mass0", "node", "of", "on_road", "parcel", "pieces", "lot", "robbed", "robbed_by", "rot", "set", "stretch", "tag", "thing", "untaught", "wear"],
    "people": ["aim", "alive", "arrived", "arrived_by", "at", "ate_raw", "attack", "born", "born_line", "came_from", "cared", "chore_carry", "cause", "concerns", "crafts_first", "defence", "died", "father", "frailty", "gap_until", "guarded", "hands", "home_seen", "hunger", "interests", "livelihood", "messages", "missed", "model", "notes", "order", "parents", "partner", "pinned", "plan_next", "pregnant", "relations", "role", "sex", "slept_out", "stage", "tired", "trade", "transit", "walked", "widowed_of", "wounded"],
    "institutions": ["heir", "kind", "members", "model", "name", "offices", "order", "rules", "succession"],
    "claims": ["by", "claimant", "grounds", "joint", "of", "over", "plots", "rights", "since", "thing", "until"],
    "offers": ["by", "closed", "for", "get", "give", "lots", "node", "open", "taken", "to", "until"],
    "agreements": ["day", "legs", "made_by", "node", "offer", "parties", "seeded", "status", "witnesses"],
}

# Tables kept inside a feature's own top-level record: {(key, table): fields} (farming's record of each parcel, DA-24 item 3;
# their types are declared in farming/state.py FIELDS and LATER).
NESTED = {
    ("farming", "crops"): ["broken", "crop", "dead", "fallow_since", "fertility", "held_whole", "last_crop", "last_kind", "shares",
                           "strip_dug", "strips", "works"],
}


def fingerprint() -> str:
    """A short hash of the declared shape: it changes whenever TOP, TODAY, FIELDS or NESTED change."""
    text = json.dumps({"top": TOP, "today": TODAY, "fields": FIELDS, "nested": {".".join(k): v for k, v in NESTED.items()}},
                      sort_keys=True)
    return hashlib.sha256(text.encode()).hexdigest()[:16]


FINGERPRINTS = {1: "e1d55a118a64e158", 2: "a421982d8386594d", 3: "c601af88f077aa24", 4: "b08305180595888d", 5: "9c6e6d410f57a40c", 6: "6597e0afc9349ad3", 7: "7fefb87aabce2038", 8: "aba44cca82e7403d", 9: "bf685e5d5b3959ea", 10: "04526b5802ec003f", 11: "e6cef8cc799bf08e", 12: "0b3aabf5c07811fc", 13: "c4765748a2239f23", 14: "28089d8ec7a1cbf0", 15: "ff7414a7d71df0ee", 16: "a7f08639154c1c8e", 17: "aff2ca634c6b790a", 18: "e2e768556b477440"}                                                    # the declared shape of each version


def unknown(s) -> list:
    """Fields a world holds that the declared shape does not list: [(table, field)]."""
    out = [("top", k) for k in s if k not in TOP]
    out += [("today", k) for k in (s.get("today") or {}) if k not in TODAY]
    for t, allowed in FIELDS.items():
        for rec in (s.get(t) or {}).values():
            if isinstance(rec, dict):
                out += [(t, k) for k in rec if k not in allowed]
    for (top, t), allowed in NESTED.items():
        for rec in ((s.get(top) or {}).get(t) or {}).values():
            out += [(f"{top}.{t}", k) for k in rec if k not in allowed]
    return sorted(set(out))


def version(s) -> int:
    """The shape version of a saved world: 0 if it predates the number."""
    return int(s.get("world_schema", 0))
