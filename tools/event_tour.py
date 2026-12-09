#!/usr/bin/env python3
"""The event tour (thread WA-12; the core events design, LA-13): a death, a birth, plots changing hands and a building raised, each
forced once on a lived-in world, so a change to what one of them does shows.

The behaviour check's six worlds, played six days by bots, hold none of these four events (counted 9 Dec), so a change to any of
them passed it unseen. The tour closes that: from the state of a bot run just before its last day's work (the act tour's state), it
applies each event once on a fresh copy of that state, to the one it fits best, and records what changed: for each of the world's
records (people, claims, institutions, containers ...) the entries the event added, removed or changed.

It lives in tools/, not in the engine, so one instrument tours both trees, as the act tour does.

- **a death:** a household's head with a partner, a grown child and a claim on a field, else the best of those found; and the same
  death with a claim of a field at their place given them first, so the inheritance runs (a world's claims are mostly its
  households');
- **a birth:** a woman with a living partner, at a place;
- **plots changing hands:** one plot of a field claimed whole, to another household;
- **a building raised:** a camp on the ground where a person stands.

  python3 tools/event_tour.py RUN_DIR     prints the tour of a bot run's directory as JSON
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import act_tour as AT  # noqa: E402  the same lived-in state, loaded the same way


def _delta(before: dict, after: dict) -> dict:
    """What changed, by record: {key: {entry: value after, or None when removed}}; a record not a mapping, whole."""
    out = {}
    for k in sorted(set(before) | set(after), key=str):
        a, b = before.get(k), after.get(k)
        if AT.canonical(a) == AT.canonical(b):
            continue
        if isinstance(a, dict) and isinstance(b, dict):
            out[k] = {e: b.get(e) for e in sorted(set(a) | set(b), key=str) if AT.canonical(a.get(e)) != AT.canonical(b.get(e))}
        else:
            out[k] = b
    return out


def _alive_adults(w) -> list:
    return sorted(n for n, p in w.s["people"].items() if p.get("alive", True) and p.get("stage") in ("adult", "elder")
                  and w.place_of(("person", n)) is not None)


def _field_claim(w, who) -> bool:
    return any(c["claimant"] in (who, w.household_of(who)) and tuple(c["thing"])[0] == "parcel"
               and (w.s["parcels"].get(c["thing"][1]) or {}).get("cover") == "field" for c in w.s["claims"].values()
               if c.get("until") is None or c["until"] >= w.d)


def _dying(w):
    def score(n):
        p = w.s["people"][n]
        hh = w.household_of(n)
        head = bool(hh) and (w.s["institutions"].get(hh) or {}).get("offices", {}).get("head") == n
        kids = any(n in (q.get("parents") or []) and q.get("alive", True) for q in w.s["people"].values())
        return (head, p.get("partner") in w.s["people"], kids, _field_claim(w, n))
    people = _alive_adults(w)
    return max(people, key=lambda n: (score(n), n)) if people else None


def _mother(w):
    return next((n for n in _alive_adults(w) if w.s["people"][n].get("sex") == "f" and w.s["people"][n].get("stage") == "adult"
                 and (w.s["people"].get(w.s["people"][n].get("partner")) or {}).get("alive")), None)


def _plots(w):
    for cid, c in sorted(w.s["claims"].items()):
        thing = tuple(c["thing"])
        par = w.s["parcels"].get(thing[1]) if thing[0] == "parcel" else None
        if not par or par.get("cover") != "field" or int(par["size"]) < 2 or c.get("plots") is not None or c.get("grounds") == "granted":
            continue
        if c.get("until") is not None and c["until"] < w.d:
            continue
        to = next((h for h, x in sorted(w.s["institutions"].items()) if x.get("kind") == "household" and h != c["claimant"]), None)
        if to:
            return thing[1], c["claimant"], to
    return None


def events(w):
    """[(name, who, primitive, place, arguments, first)] for the events that fit this world; `first`: primitives applied before."""
    out = []
    n = _dying(w)
    if n:
        out.append(("die", n, "die", w.place_of(("person", n)), {"person": n, "cause": "the event tour"}, ()))
        node = w.s["people"][n]["at"]
        field = next((pid for pid, par in sorted(w.s["parcels"].items()) if par.get("node") == node and par.get("cover") == "field"),
                     None)
        if field:                                                       # a person's own claim, so the inheritance runs (a world's
            out.append(("die holding a field", f"{n}, {field}", "die", w.place_of(("person", n)),   # claims are mostly its households')
                        {"person": n, "cause": "the event tour"},
                        (("claim", node, {"thing": ("parcel", field), "claimant": n, "rights": "all", "grounds": "the event tour"}),)))
    m = _mother(w)
    if m:
        out.append(("born", m, "born", w.place_of(("person", m)), {"mother": m, "father": w.s["people"][m]["partner"]}, ()))
    p = _plots(w)
    if p:
        pid, frm, to = p
        out.append(("plots", f"{pid} {frm} -> {to}", "plots", w.s["parcels"][pid]["node"],
                    {"parcel": pid, "frm": frm, "to": to, "n": 1, "why": "sold"}, ()))
    if n:
        from cybertron2.engine import things as TH
        node = w.s["people"][n]["at"]
        pid = TH.spot_of(w, n) if node is not None else None
        if pid is not None:
            out.append(("raise", f"{pid}", "raise", node, {"node": node, "parcel": pid, "rec": {
                "name": "the event tour's camp", "structure": "camp", "fittings": {},
                "unfinished": {"blueprint": "camp", "units_left": 1}}}, ()))
    return out


def tour(run_dir) -> dict:
    """The tour of a bot run: {"step", "results": {event: {"who", "out", "delta"} or {"who", "error"}}, "missing": [events]}."""
    run_dir = Path(run_dir)
    state, step = AT.ready_state(run_dir)
    spec = json.loads((run_dir / "run.json").read_text())["spec"]
    state_json = json.dumps(state)
    w = AT.world_for(spec, state_json)
    results = {}
    for name, who, prim, place, kw, first in events(w):
        AT.reset(w, state_json)
        try:
            for p, at, k in first:
                w.apply(p, at, **k)
            before = json.loads(json.dumps(w.s))
            out = w.apply(prim, place, **kw)
            results[name] = {"who": who, "out": AT.canonical(out), "delta": _delta(before, w.s)}
        except Exception as e:  # noqa: BLE001 -- an event that cannot be applied says so
            results[name] = {"who": who, "error": f"{type(e).__name__}: {e}"}
    return {"step": step, "results": results, "missing": sorted({"die", "die holding a field", "born", "plots", "raise"} - set(results))}


def compare(base: dict, here: dict) -> dict:
    """Two tours of one world: the events whose result or changes differ, with the first fields that do."""
    b, h = base.get("results") or {}, here.get("results") or {}
    changed = sorted(k for k in set(b) | set(h) if AT.canonical(b.get(k)) != AT.canonical(h.get(k)))
    return {"changed": changed, "shown": [(k, b.get(k) or {}, h.get(k) or {}) for k in changed]}


def main() -> int:
    print(json.dumps(tour(sys.argv[1]), indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
