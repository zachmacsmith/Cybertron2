"""Water bodies (D2-229): a lake's resident fish are one stock, and a river's one stock a reach, fished from every water parcel on it.

The generator lists the bodies in the land summary (`wild.land.waters`: {body id: {kind, km2 | river_km, areas, parcels}}) and names
each water parcel's body (`land.water_body`). The world holds each body's stocks once, in s["waters"][body] = {"kind", "parcels",
"fish": {S, K, r, renewal, ...}}, and every parcel on the body holds that same record as its own `res["fish"]`: one object, so every
reader and every primitive (draw, set_res, add_res) that goes through the parcel changes the body's stock. A saved world (JSON)
keeps the values on both; `link` makes them one object again when a world is restored.

The wild layer's fish in the body's areas follow the body (`to_wild`, default taken, OPEN L-116): before each night's food web, each
area on a body holds fish at its cap times the body's fullness (S/K), so what people take from the lake thins the fish the otters,
herons and eels find there. The food web's own take of fish is not written back to the body (its fish-eaters that rob or draw on
the parcels, the heronry and the otter, already take from the body's record).

Two rules keep the shared stock counted once: the night renews a stock once (night._grow skips a record it has renewed), and
anything that sums or scales stocks over parcels takes a body's stock at its lead parcel only (`lead`): the capacity model, a site's
share of the village's stock, a beaver dam's raise.

A world without a waters list (every world before D2-229) holds no s["waters"] and is unchanged, so its replays stay exact."""
from __future__ import annotations

from cybertron2.engine.owners import parcels as PA
SHARED = ("fish",)                       # the stocks a body holds (D2-229: its resident fish)

# A body's record, s["waters"][body id] (rule C, DA-24): {field: (type, unit)}, declared once and checked when the world is seeded.
# A shared stock (SHARED) is the parcels' own stock record ({S, K, r, renewal, ...}), present when the body's parcels hold it.
FIELDS = {
    "kind": (str, "lake or river, as the land summary names it"),
    "parcels": (list, "the water parcels on it, sorted: the first stands for its stocks (lead)"),
    "areas": (dict, "the wild layer's areas on it: {area: share}"),
}
STOCK = {"S": (int, float), "K": (int, float)}


def check(bid, rec) -> None:
    """A body's record has each field in FIELDS, of its type, and each shared stock its S and K as numbers: else refused, naming
    the body and the field."""
    for f, (t, unit) in FIELDS.items():
        if not isinstance(rec.get(f), t):
            raise ValueError(f"water body {bid!r}: field {f!r} ({unit}) must be {t.__name__}, not {rec.get(f)!r}")
    if not rec["parcels"]:
        raise ValueError(f"water body {bid!r}: no water parcels")
    for key in SHARED:
        if key in rec:
            for f, t in STOCK.items():
                if not isinstance(rec[key].get(f), t) or isinstance(rec[key].get(f), bool):
                    raise ValueError(f"water body {bid!r}: its {key} stock's {f!r} must be a number, not {rec[key].get(f)!r}")


def seed(w, spec) -> None:
    """At a world's making: each body with water parcels in this world gets one record a stock, seeded from its parcels' own: K and
    S summed, r the rates of the parcels under the largest one's rule weighted by K (QA-95), the rest (renewal, response, ...) from the parcel with the largest K. Then every parcel on it shares that record."""
    waters = (((spec.get("wild") or {}).get("land") or {}).get("waters")) or {}
    if not waters:
        return
    bodies = {}
    for bid, b in sorted(waters.items()):
        pids = sorted(p for p in (b.get("parcels") or []) if p in w.s["parcels"])
        pids += sorted(p for p, par in w.s["parcels"].items() if (par.get("land") or {}).get("water_body") == bid and p not in pids)
        if not pids:
            continue
        rec = {"kind": b.get("kind", ""), "parcels": sorted(pids), "areas": dict(b.get("areas") or {})}
        for key in SHARED:
            own = [(p, w.s["parcels"][p]["res"][key]) for p in rec["parcels"] if key in w.s["parcels"][p]["res"]]
            if not own:
                continue
            top = max(own, key=lambda pr: (float(pr[1]["K"]), pr[0]))[1]
            r = {k: v for k, v in top.items() if k not in ("S", "K")}
            r["S"] = round(sum(float(x["S"]) for _, x in own), 4)
            r["K"] = round(sum(float(x["K"]) for _, x in own), 4)
            same = [x for _, x in own if x.get("renewal") == top.get("renewal")]           # a rate means one thing under one rule
            rates = [(float(x["r"]), float(x["K"])) for x in same if isinstance(x.get("r"), (int, float))]
            if len(rates) == len(same) and len({a for a, _ in rates}) > 1 and sum(k for _, k in rates) > 0:   # by size (QA-95)
                r["r"] = round(sum(a * k for a, k in rates) / sum(k for _, k in rates), 6)
            rec[key] = r
        check(bid, rec)
        bodies[bid] = rec
    if bodies:
        w.s["waters"] = bodies
        link(w)


def link(w) -> None:
    """Every parcel on a body holds the body's own record for its shared stocks (after making, or after a world is restored)."""
    for bid, b in (w.s.get("waters") or {}).items():
        for key in SHARED:
            if key in b:
                for p in b["parcels"]:
                    if p in w.s["parcels"]:
                        PA.stock_made(w.s, p, key, b[key])


def body_of(w, pid) -> str | None:
    """The body a parcel's shared stocks belong to, if the world holds bodies."""
    for bid, b in (w.s.get("waters") or {}).items():
        if pid in b["parcels"]:
            return bid
    return None


def body(w, bid) -> dict:
    """A body's record (kind, parcels, areas, its shared stocks), or {} if the world holds no such body."""
    return (w.s.get("waters") or {}).get(bid) or {}


def lead(w, pid, key) -> bool:
    """True if this parcel stands for its stock `key` where stocks are summed or scaled over parcels: always, unless the stock is a
    body's and another parcel on it comes first."""
    if key not in SHARED or not w.s.get("waters"):
        return True
    bid = body_of(w, pid)
    return bid is None or key not in w.s["waters"][bid] or w.s["waters"][bid]["parcels"][0] == pid


def to_wild(w, m, st) -> None:
    """The wild layer's fish in each body's areas set to the body's fullness, before the night's food web (D2-229; default taken)."""
    fish = (st.get("stock") or {}).get("fish")
    if fish is None or not w.s.get("waters"):
        return
    cap = m.cap("fish")
    idx = {a: i for i, a in enumerate(m.ids)}
    for bid, b in sorted(w.s["waters"].items()):
        r = b.get("fish")
        if not r or float(r["K"]) <= 0:
            continue
        f = max(0.0, min(1.0, float(r["S"]) / float(r["K"])))
        for a in sorted(b.get("areas") or {}):
            if a in idx:
                fish[idx[a]] = round(float(cap[idx[a]]) * f, 2)
