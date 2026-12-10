"""A lot's record and a container's fields, declared once (DA-24 rule C) and checked when each is made; the lots read from the
containers. A leaf: it reads only the processes' rows (rows/layers/process.py).

A **lot** is one loading: a thing of kind `pile` in a container's building (`in`), at its door (`door`, a fire ring outside), or on a
parcel (retting), with its record in the thing's `lot` (LOT): checked when it is hung or laid (`check`). A **container** is a fitting
with the fields in FITTING (`process`, `holds_kg`: smoke racks, a hearth's or a fire ring's rack), checked when the fittings' table is
read by processing (`check_fitting`, at process.py's load).
"""
from __future__ import annotations

from cybertron2.engine.rows.layers.process import PROCESSES

_OR_NONE = type(None)
_NUM = (int, float)

# A lot's record (s["containers"][cid]["lot"]): {field: (type, unit)}.
LOT = {
    "process": (str, "the row of PROCESSES it is in"),
    "item": (str, "the good that went in"),
    "wait": (str, "the good while it waits"),
    "into": (str, "the good it becomes"),
    "ratio": (_NUM, "kg of output a kg waiting"),
    "by": ((str, _OR_NONE), "who hung or laid it"),
    "household": ((str, _OR_NONE), "their household, whose it is"),
    "day": (int, "the day it was hung or laid"),
    "kg": (_NUM, "kg loaded: what it holds of the room while it waits"),
    "nights": (int, "nights it needs"),
    "had": (int, "nights counted"),
    "out": ((int, _OR_NONE), "the last night that failed, or None"),
    "done": ((int, _OR_NONE), "the night it was done, or None"),
    "got": ((int, float, _OR_NONE), "kg of its output when done, or None"),
}
LOT_OPTIONAL = {"ground": (str, "retting: in the water (`water`) or on the grass (`dew`)")}

# A container's fields on a fitting's row (FITTINGS).
FITTING = {
    "process": (list, "the rows of PROCESSES its racks run"),
    "holds_kg": (_NUM, "kg a fitting of it holds"),
}


def _name(t) -> str:
    return " or ".join(x.__name__ for x in t) if isinstance(t, tuple) else t.__name__


def _is(v, t) -> bool:
    """Of type t; a bool never counts as a number."""
    return isinstance(v, t) and not isinstance(v, bool)


def check(cid, lot) -> None:
    """A lot's record has each field in LOT, of its type, and its process is a row that makes a lot: else refused, naming the thing and
    the field."""
    for f, (t, unit) in LOT.items():
        if f not in lot:
            raise ValueError(f"lot {cid!r}: field {f!r} ({unit}) is missing")
        if not _is(lot[f], t):
            raise ValueError(f"lot {cid!r}: field {f!r} ({unit}) must be {_name(t)}, not {lot[f]!r}")
    for f, (t, unit) in LOT_OPTIONAL.items():
        if f in lot and not _is(lot[f], t):
            raise ValueError(f"lot {cid!r}: field {f!r} ({unit}) must be {_name(t)}, not {lot[f]!r}")
    if not (PROCESSES.get(lot["process"]) or {}).get("lot"):
        raise ValueError(f"lot {cid!r}: {lot['process']!r} is not a process that makes a lot")


def check_fitting(name, row) -> None:
    """A container's row has both fields in FITTING, of their types, and runs only processes that are rows: else refused."""
    for f, (t, unit) in FITTING.items():
        if not _is(row.get(f), t):
            raise ValueError(f"fitting {name!r}: field {f!r} ({unit}) must be {_name(t)}, not {row.get(f)!r}")
    unknown = [p for p in row["process"] if p not in PROCESSES]
    if unknown:
        raise ValueError(f"fitting {name!r}: no process {unknown[0]!r}")


# ---------------------------------------------------------------------------------------------------------------------- reads
def row(proc) -> dict:
    return PROCESSES[proc]


def nights_of(proc, kind=None) -> int:
    n = PROCESSES[proc]["nights"]
    return int(n[kind] if isinstance(n, dict) else n)


def waiting(item) -> bool:
    """Whether a good is one that only waits in a container (smoking fish, drying meat, retting flax)."""
    return any(x[0] == item for r in PROCESSES.values() for x in r["in"].values())


def lots(cs, bid=None, pid=None, done=None) -> dict:
    """The lots among some containers (the world's, or a building's here) in or at a building (or on a parcel), not hidden:
    {thing id: thing}; `done` True or False to choose."""
    out = {}
    for cid, c in cs.items():
        lt = c.get("lot")
        if not lt or c.get("hidden") or c.get("kind") != "pile":
            continue
        if bid is not None and not (c.get("in") == bid or c.get("door") == bid):
            continue
        if pid is not None and (c.get("in") or c.get("door") or c.get("parcel") != pid):
            continue
        if done is not None and bool(lt.get("done") is not None) != done:
            continue
        out[cid] = c
    return dict(sorted(out.items()))


def waiting_kg(c) -> float:
    lt = c["lot"]
    return float(c["goods"].get(lt["wait"], 0.0))


def done_kg(c) -> float:
    lt = c["lot"]
    return float(c["goods"].get(lt["into"], 0.0)) if lt.get("done") is not None else 0.0


def held_kg(c) -> float:
    """What a lot holds of its room: the kg loaded while it waits; once done, that kg in the share of its output still on it."""
    lt = c["lot"]
    if lt.get("done") is None:
        return float(lt["kg"])
    got = float(lt.get("got") or 0.0)
    return float(lt["kg"]) * (min(1.0, done_kg(c) / got) if got > 1e-9 else 0.0)


def what_of(cs) -> str:
    """What waits in some lots, as people say it ('fish', 'fish and meat')."""
    return " and ".join(sorted({c["lot"]["item"] for c in cs})) or "nothing"


# ---------------------------------------------------------------------------------------------------------------------- named queries
# What code outside the folder asks of a thing that may hold a lot (DA-24 rule E.2), answered without the record's fields.
def is_lot(c) -> bool:
    """Whether a thing holds a lot (a loading in a container, or flax laid to ret)."""
    return bool(c.get("lot"))


def lot_into(c) -> str | None:
    """The good a thing's lot becomes, or None: not a lot."""
    return (c.get("lot") or {}).get("into")


def done_on(cs, proc, day) -> float:
    """kg of output the lots of a process among some containers gave on the night of `day`."""
    return sum(float(c["lot"].get("got") or 0.0) for c in cs.values()
               if (c.get("lot") or {}).get("process") == proc and c["lot"].get("done") == day)


def lot_words(c, where, g) -> str | None:
    """A lot as one sees the thing (u4; brief 4c §6.2): flax laid to ret, what hangs on the smoke racks or on a hearth's or a fire's
    rack, with `g` its goods in words, at `where`; None for a thing that is no lot, or a hidden one."""
    if not c.get("lot") or c.get("hidden"):
        return None
    lt = c["lot"]
    if lt["process"] == "retting":
        return f"flax {'laid in the water' if lt.get('ground') == 'water' else 'spread on the grass'} to ret at {where}" + (f": {g}" if g else "")
    if lt["process"] in ("keeping smoke", "hard cure"):
        return f"{g or 'nothing'} hanging on the smoke racks in {where}"
    return (f"a rack of {g or 'nothing'} hanging in the smoke of the hearth in {where}" if c.get("in") else
            f"a rack of {g or 'nothing'} drying by the fire at {where}")
