"""Gear's records, their fields declared once (DA-24 rule C) and checked when a world is loaded from a checkpoint (run.py). A leaf:
it reads only gear's rows.

Gear keeps no table of its own. Its records are fields of a container (engine/owners/goods.py's): `pieces`, the pieces of each
pieced good it holds; and of a set thing's `set` (engine/owners/sets.py writes them): `gear`, what is laid in it, and `pieces`, the
laid pieces. Pieces are made in play (a seeded world's gear has none: it is at full life until it is used), so a world file never
gives them and there is nothing of them to check at seeding.
"""
from __future__ import annotations

from cybertron2.engine.rows.layers.gear import PIECED

_NONE = type(None)
_NUM = (int, float)

# A piece (basis §6 "A piece of gear"; u3 §3): {field: (type, unit)}.
PIECE = {
    "life": (_NUM + (_NONE,), "uses left: nights set or acts (D2-310); None for a good with no count of use; 0 broken"),
    "rot": (_NUM, "share of its rot life used, 0 to 1: at 1 it is gone (D2-276)"),
    "of": ((str, _NONE), "what it was made of; None where it is not said"),
    "barked": (_NUM + (_NONE,), "barking (D2-329): None until tanning comes"),
    "torn": (bool, "torn from a set thing in the night"),
}

# Gear's fields on other records: {(record, field): (type, unit)}.
FIELDS = {
    ("container", "pieces"): (dict, "{item: [piece]}: a pieced good's pieces, no more than its whole units (the rest at full life)"),
    ("set", "gear"): (dict, "{item: n}: the gear laid in a set thing, n whole pieces (snares a count)"),
    ("set", "pieces"): (dict, "{item: [piece]}: the laid pieces of each pieced good, as many as are laid"),
}


def _is(v, t) -> bool:
    """Of type t; a bool counts as one only where t names bool."""
    ts = t if isinstance(t, tuple) else (t,)
    return isinstance(v, ts) and (not isinstance(v, bool) or bool in ts)


def _name(t) -> str:
    return " or ".join(x.__name__ for x in t) if isinstance(t, tuple) else t.__name__


def _check_pieces(where, pcs) -> None:
    for item, ps in pcs.items():
        if item not in PIECED:
            raise ValueError(f"{where}: {item!r} has pieces but is not a pieced good (rows LIVES)")
        if not isinstance(ps, list):
            raise ValueError(f"{where}: the pieces of {item!r} must be a list, not {ps!r}")
        for p in ps:
            if not isinstance(p, dict):
                raise ValueError(f"{where}: a piece of {item!r} must be a dict, not {p!r}")
            for f, (t, unit) in PIECE.items():
                if f not in p:
                    raise ValueError(f"{where}: a piece of {item!r} has no {f!r} ({unit})")
                if not _is(p[f], t):
                    raise ValueError(f"{where}: a piece of {item!r}: {f!r} ({unit}) must be {_name(t)}, not {p[f]!r}")
            extra = sorted(set(p) - set(PIECE))
            if extra:
                raise ValueError(f"{where}: a piece of {item!r} has fields not declared (state.PIECE): {extra}")


def check(s) -> None:
    """Every container's pieces and every set thing's laid gear have the declared fields and types, and a set thing's laid pieces
    are as many as its laid gear: else refused, naming the container and the field."""
    for cid, c in sorted((s.get("containers") or {}).items()):
        if "pieces" in c:
            t, unit = FIELDS[("container", "pieces")]
            if not _is(c["pieces"], t):
                raise ValueError(f"container {cid!r}: field 'pieces' ({unit}) must be {_name(t)}, not {c['pieces']!r}")
            _check_pieces(f"container {cid!r}", c["pieces"])
        sp = c.get("set")
        if not isinstance(sp, dict) or "gear" not in sp:
            continue
        for f in ("gear", "pieces"):
            t, unit = FIELDS[("set", f)]
            if not _is(sp.get(f), t):
                raise ValueError(f"set thing {cid!r}: field {f!r} of its set ({unit}) must be {_name(t)}, not {sp.get(f)!r}")
        for item, n in sp["gear"].items():
            if not _is(n, int) or n < 1:
                raise ValueError(f"set thing {cid!r}: {item!r} laid must be a whole count of at least 1, not {n!r}")
        _check_pieces(f"set thing {cid!r}", sp["pieces"])
        for item, ps in sp["pieces"].items():
            if item not in sp["gear"] and ps:
                raise ValueError(f"set thing {cid!r}: pieces of {item!r} laid, but no {item!r} in its laid gear")
            if item in sp["gear"] and len(ps) != sp["gear"][item]:
                raise ValueError(f"set thing {cid!r}: {len(ps)} pieces of {item!r} for {sp['gear'][item]} laid")
        for item, n in sp["gear"].items():
            if item in PIECED and len(sp["pieces"].get(item) or []) != n:
                raise ValueError(f"set thing {cid!r}: {len(sp['pieces'].get(item) or [])} pieces of {item!r} for {n} laid")
