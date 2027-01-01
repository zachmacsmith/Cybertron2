"""Goods: nothing is used that is not there, and nobody sets off with more than they can carry."""
from __future__ import annotations

import collections

from checks.rules import Break, NotRead, look, rule

USED_UP = 1e-9
PIECED = ("wicker trap", "gill net", "set line", "hand line", "fishing rod", "dip net", "creel", "basket", "pack", "keep box", "hurdle", "sack",
          "salting tub", "barrel")                                                 # these break but are kept, to mend (engine/gear.py, PIECED)


class Ledger:
    """Every container's goods, replayed from the world's file and the change rows. `step(c)` returns what the row took that the
    ledger does not hold: [(container, good, short)]. Judged at the end of a step, since a step's rows may pass through nought."""

    def __init__(self, j):
        self.bal = collections.defaultdict(lambda: collections.defaultdict(float))
        for n, a in (j.spec.get("agents") or {}).items():
            for i, q in (a.get("holdings") or {}).items():
                self.bal[f"hands:{n}"][i] += float(q)
        for b, x in (j.spec.get("buildings") or {}).items():
            for i, q in (x.get("stock") or {}).items():
                self.bal[f"stock:{b}"][i] += float(q)
            if (x.get("fittings") or {}).get("beds") and "hen" not in self.bal[f"stock:{b}"]:       # the wild layer's own start: 6 hens
                self.bal[f"stock:{b}"]["hen"] = 6.0
        self.items = j.data.get("ITEMS") or {}

    def apply(self, c) -> list:
        a, p, res, took = c.a, c.primitive, c.result, []

        def take(cid, item, q):
            self.bal[cid][item] -= q
            took.append((cid, item))
        if p == "create":
            self.bal[a["dst"]][a["item"]] += a["qty"]
        elif p == "destroy":
            take(a["src"], a["item"], res if isinstance(res, (int, float)) and not isinstance(res, bool) else a["qty"])
        elif p == "transfer":
            take(a["src"], a["item"], a["qty"])
            self.bal[a["dst"]][a["item"]] += a["qty"]
        elif p == "lay":
            take(a["src"], a["item"], float(res or 0))
        elif p == "unlay":
            self.bal[a["dst"]][a["item"]] += res or 0
        elif p == "rot":
            for i, n in (res or {}).items():
                self.bal[a["container"]][i] -= n
        elif p == "wear" and res is True and a["item"] not in PIECED:                       # worn out: gone
            take(a["container"], a["item"], 1.0)
        elif p == "die":
            h = f"hands:{a['person']}"
            dst = f"hands:{a['to']}" if a.get("to") else f"remains:of:{a['person']}"
            for i, q in self.bal.pop(h, {}).items():
                self.bal[dst][i] += q
        return took


@rule("goods", "nothing is taken, used or given that was not there", "goods are made and used up only by declared processes (process_model.md; D4-35)")
def goods(j):
    if not j.data:
        raise NotRead("the journal keeps no tables")
    led, touched, step = Ledger(j), {}, None

    def judge():
        for (cid, item), c in touched.items():
            look()
            short = -led.bal[cid][item]
            if short > 2e-3 and not cid.startswith("remains"):
                yield Break(c.day + 1, c.cause.get("actor") or cid, f"{short:.3g} more {item} left {cid} than was there ({c.primitive}, {c.step})",
                            f"{c.primitive} {item} from {cid.split(':')[0]}")
                led.bal[cid][item] = 0.0
        touched.clear()
    for c in j.changes:
        if c.step != step:
            yield from judge()
            step = c.step
        for k in led.apply(c):
            touched[k] = c
    yield from judge()


@rule("load", "nobody sets off carrying more than they can travel with", "the weight limit is refused when a journey is chosen (D4-32)")
def load(j):
    items, carry = j.data.get("ITEMS"), (j.data.get("PHYSICS") or {}).get("carry")
    if not items or not carry or "foot" not in carry:
        raise NotRead("the journal keeps no weights or no limit")
    track = {f"road:{e[0]}-{e[1]}": "track" in e[3:] for e in (j.spec.get("roads") or j.spec.get("edges") or [])}
    led, rows, born = Ledger(j), j.changes, {c.result for c in j.changes if c.primitive == "born"}
    for k, c in enumerate(rows):
        led.apply(c)
        if c.primitive != "depart" or c.a["person"] in born:                                        # a child is carried, or carries little
            continue
        look()
        who = c.a["person"]
        have = {i: q for i, q in led.bal[f"hands:{who}"].items() if q > USED_UP and i in items}
        w = sum(q * float(items[i].get("weight") or 0) for i, q in have.items())
        cap = float(carry["foot"]) + max((float(items[i]["carry"]) for i, q in have.items() if q >= 1 and items[i].get("carry")
                                          and (track.get(c.a["road"]) or not items[i].get("track"))), default=0.0)
        leads = any(x.primitive == "transit" and x.a.get("person") == who and ((x.a.get("fields") or {}).get("choices") or {}).get("lead")
                    for x in rows[k:k + 40])                                                            # a pack ox bears the load
        if not leads and w > cap * 1.05 + 0.1:
            top = sorted(have, key=lambda i: -have[i] * float(items[i].get("weight") or 0))[:3]
            yield Break(c.day + 1, who, f"set off with {w:.1f} of the {cap:g} they can carry ({', '.join(f'{have[i]:.1f} {i}' for i in top)}; {c.step})", "over the limit")


@rule("store in a monument", "a weir, a cairn or a post holds no goods", "a monument has no room (buildings.py; Zach, 1 Jan: 'it is, you know, a weir')")
def monument(j):
    kind = {i: b["monument"] for i, b in (j.spec.get("buildings") or {}).items() if b.get("monument")}
    for c in j.changes:
        if c.primitive == "raise" and (c.a.get("rec") or {}).get("monument"):
            kind[c.result] = c.a["rec"]["monument"]
        if c.primitive not in ("create", "transfer") or not str(c.a.get("dst")).startswith("stock:"):
            continue
        look()
        i = c.a["dst"][6:]
        if i in kind and c.a["qty"] > USED_UP:
            yield Break(c.day + 1, c.cause.get("actor") or i, f"put {c.a['qty']:.3g} {c.a['item']} into the store of {j.buildings.get(i, (i,))[0]} ({c.step})", kind[i])
