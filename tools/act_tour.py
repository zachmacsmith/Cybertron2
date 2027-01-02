#!/usr/bin/env python3
"""The act tour (the overhaul's build plan, wave 0 step 0.1; thread WA-8): every registered act, alias and technique tried on a
lived-in world, so a change to any act's result or refusal shows.

Bots reach about a third of `verbs.py`, so a change to an act they never take passes the behaviour check unseen (pull request 59
changed two acts and every world read unchanged). The tour closes that: from the state of a bot run just before its last day's
work, it tries every act it can name for a few people, each on a fresh copy of that state, as the work loop does (the act read by
the shapes, its cost, then `verbs.do`), and records what the person would read, the units it costs and a hash of the state after.

It lives in tools/, not in the engine, so one instrument tours both trees: the behaviour check runs this file with the other tree's
engine on the path. Arguments come from what is at hand where the person stands (people, households, buildings, places, roads,
goods, things, offers, the verb's techniques) or from a face's own options; nothing is stocked or taught, so most attempts on a
technique are refusals, and the gaps (an argument with no candidate, a face with no attempt) are reported, not hidden.

Each person is toured twice: on the state as play left it, and stocked (every craft of the world known, two of every good in
hand, through the primitives), so acts that can be done are done and what they change is compared too.

  python3 tools/act_tour.py RUN_DIR [--people 3] [--per-face 6]     prints the tour of a bot run's directory as JSON
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from results_reader import result  # noqa: E402 -- a comparison tours an older engine too

NUMBER_KEYS = ("qty", "units", "days")
WORD_KEYS = ("name", "line", "text", "description", "about")


def canonical(x) -> str:
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)


def ready_state(run_dir: Path):
    """The state just before the last day's work step, and that step's name: the last committed checkpoint before a `dN.work`."""
    con = sqlite3.connect(str(run_dir / "run.db"))
    rows = list(con.execute("SELECT step, attempt FROM steps WHERE status = 'committed' ORDER BY rowid"))
    con.close()
    before = None
    for i, (step, _) in enumerate(rows):
        if step.endswith(".work") and i:
            before = i - 1
    if before is None:
        raise SystemExit(f"{run_dir}: no committed work step to tour before")
    step, attempt = rows[before]
    from cybertron2.engine import journal as JN
    return JN.checkpoint(run_dir / "run.db", step, attempt)["world"], step


def world_for(spec: dict, state_json: str):
    from cybertron2.engine.world import World
    return reset(World(spec), state_json)                          # built once (about 6 s): only its state is replaced after


def reset(w, state_json: str):
    """The world's state back to the toured one. What else a World holds is fixed by its spec (the climate's state and the wild's
    model are rebuilt from the spec and the land, not from the day)."""
    from cybertron2.engine.features.waters import api as WA
    w.s = json.loads(state_json)
    w._cause, w._depth = [], 0
    WA.link(w)                                                       # a body's stock one record again (D2-229)
    return w


def chosen_people(w, k: int) -> list:
    """Up to k people acting today, sorted by name, preferring a new place, then a new household."""
    names = sorted(w.agents_acting())
    out, places, houses = [], set(), set()
    for rank in (0, 1, 2):
        for n in names:
            if n in out or len(out) >= k:
                continue
            at, hh = w.at(n), w.household_of(n)
            if rank == 0 and at in places or rank == 1 and hh in houses:
                continue
            out.append(n)
            places.add(at)
            houses.add(hh)
    return out


def pools(w, here) -> dict:
    """What is at hand where the person stands, each list sorted."""
    from cybertron2.engine.verbs import Refused
    goods = set()
    for cid in sorted(w.s["containers"]):
        try:
            goods |= {g for g, q in here.contents(cid).items() if q}
        except Refused:
            continue
    names = lambda d: sorted({str(v.get("name")) for v in d.values() if isinstance(v, dict) and v.get("name")})  # noqa: E731
    try:
        things = sorted({str(r[1].get("name") or r[1].get("of") or c) if isinstance(r, tuple) and isinstance(r[1], dict) else str(c)
                         for c, r in here.known_things().items()})
    except Exception:  # noqa: BLE001 -- a world without things
        things = []
    houses = sorted({str(h) for h in (here.households() or [])})
    return {"people": sorted(here.people(me=False)), "households": houses, "buildings": names(here.buildings()),
            "places": names(here.parcels()), "roads": sorted({str(r[0]) for r in here.roads()}), "goods": sorted(goods),
            "things": things, "offers": sorted(here.offers())}


def arg_values(arg: dict, verb: str, pool: dict, techs: dict) -> list:
    """Candidates for one argument of a face: its options, else by its key."""
    opts = arg.get("opts")
    if opts:
        return sorted(str(x) for x in opts)
    key = arg["key"]
    if key in NUMBER_KEYS:
        return [1]
    if key in WORD_KEYS:
        return ["the tour"]
    by_key = {
        "to": pool["people"] + pool["households"] + pool["buildings"] + pool["places"] + pool["roads"],
        "at": pool["places"] + pool["buildings"], "from": pool["places"] + pool["buildings"] + pool["people"],
        "with": pool["people"] + pool["goods"], "target": pool["people"] + pool["things"],
        "person": pool["people"], "heir": pool["people"], "head": pool["people"], "as": pool["people"],
        "for": pool["households"], "household": pool["households"],
        "item": pool["goods"], "thing": pool["things"] + pool["goods"], "what": techs.get(verb, []) + pool["goods"],
        "offer": pool["offers"], "agreement": [], "lots": pool["places"], "plots": pool["places"],
    }
    return list(by_key.get(key, []))


def acts_for(verb: str, face: dict, pool: dict, techs: dict, per_face: int, gaps: list) -> list:
    """Up to per_face acts for one face: the required arguments filled by walking each candidate list in step, then one act with
    the optional arguments too."""
    args = face.get("args") or []
    vals = {a["key"]: arg_values(a, verb, pool, techs) for a in args}
    for a in args:
        if not vals[a["key"]]:
            gaps.append(f"{face['word']}: no candidate for {a['key']!r}" + (" (required)" if a.get("req") else ""))
    req = [a["key"] for a in args if a.get("req")]
    widest = max([len(vals[k]) for k in req if vals[k]] or [1])
    out = []
    for i in range(min(widest, per_face)):
        out.append({"do": face["word"], **{k: vals[k][i % len(vals[k])] for k in req if vals[k]}})
    opt = {a["key"]: vals[a["key"]][0] for a in args if not a.get("req") and vals[a["key"]]}
    if opt and out:
        out.append({**out[0], **opt})
    return out


def catalogue(w, here, mind, per_face: int):
    """Every act the tour tries for this person, and the gaps: faces and their arguments, the alias words, every technique."""
    from cybertron2.engine import verbs as V
    from cybertron2.engine.data import TECHNIQUES
    techs = {}
    for t in sorted(TECHNIQUES):
        if not TECHNIQUES[t].get("modifies"):
            techs.setdefault(TECHNIQUES[t]["verb"], []).append(t)
    pool = pools(w, here)
    acts, gaps = [], []
    for v in sorted(V.VERBS):
        faces = [f for f in (V.VERB.get(v) or {}).get("iface") or [] if f.get("word") and not f.get("via") and not f.get("retired")]
        if not faces:
            acts.append({"do": v})
            gaps.append(f"{v}: no face in the registry")
        for f in faces:
            acts += acts_for(v, f, pool, techs, per_face, gaps)
    gaps = [g for g in gaps if not (g.endswith("no face in the registry") and g.split(":")[0] in techs)]   # done by its crafts
    gives = [a for a in acts if a["do"] == "give"][:2] or [{"do": "give"}]
    for word in sorted(V.ALIASES):                                     # leaving, putting down, hiding: giving (D2-111)
        acts += [{**a, "do": word} for a in gives]
    for word in sorted(getattr(V, "LIFT", ())):                       # lift, check, empty, walk, collect: tend (D2-294)
        acts += [{"do": word}] + [{"do": word, "what": x} for x in pool["things"][:2]]
    for t in sorted(TECHNIQUES):
        if not TECHNIQUES[t].get("modifies"):                          # a modifier is not an act of its own
            acts.append({"do": TECHNIQUES[t]["verb"], "what": t})
    seen, out = set(), []
    for a in acts:
        k = canonical(a)
        if k not in seen:
            seen.add(k)
            out.append(a)
    return out, sorted(set(gaps))


def attempt(w, state_json: str, name: str, act: dict) -> dict:
    """One act on a fresh copy of the state, as the work loop does it."""
    from cybertron2.engine import shapes as SH
    from cybertron2.engine import verbs as V
    from cybertron2.engine.here import Here, Mind
    reset(w, state_json)
    here, mind = Here(w, name), Mind(w, name)
    try:
        a = SH.quiet(here, dict(act))
        c = V.cost(here, a)
        res = result(V.do(here, mind, a))
    except Exception as e:  # noqa: BLE001 -- a crash is a finding, recorded as the act's result
        return {"r": f"ERROR {type(e).__name__}: {e}", "ok": None, "c": None, "h": None}
    return {"r": res.text, "ok": res.ok, "code": res.code, "c": c, "h": hashlib.sha256(canonical(w.s).encode()).hexdigest()[:12]}


def stocked(w, state_json: str, name: str, qty: float = 2.0) -> str:
    """The toured state with this person stocked, through the primitives (labelled "act tour: stocked"): every craft of this
    world's packs known, and `qty` of every good in their hands. An instrument's setup, not a state play reaches: it lets the tour
    reach what an act does when it can be done, where the plain state reaches mostly refusals."""
    from cybertron2.engine import packs as PK
    from cybertron2.engine.data import ITEMS, TECHNIQUES
    reset(w, state_json)
    hands = w.hands(name)
    place = w.place_of(("container", hands))
    for item in sorted(ITEMS):
        w.apply("create", place, dst=hands, item=item, qty=qty, why="act tour: stocked")
    for t in sorted(TECHNIQUES):
        if PK.on(TECHNIQUES[t], PK.of(w)):
            w.apply("learn", w.place_of(("person", name)), person=name, tech=t, level="known", source="act tour: stocked")
    return json.dumps(w.s)


def tour(run_dir, people: int = 3, per_face: int = 6) -> dict:
    """The tour of a bot run: {"step", "people", "gaps", "results": {"person | act": {"r", "c", "h"}}, "counts"}."""
    from cybertron2.engine.here import Here, Mind
    run_dir = Path(run_dir)
    state, step = ready_state(run_dir)
    spec = json.loads((run_dir / "run.json").read_text())["spec"]
    state_json = json.dumps(state)
    w = world_for(spec, state_json)
    who = chosen_people(w, people)
    results, gaps = {}, set()
    for n in who:
        reset(w, state_json)
        acts, g = catalogue(w, Here(w, n), Mind(w, n), per_face)
        gaps |= set(g)
        for a in acts:
            results[f"{n} | {canonical(a)}"] = attempt(w, state_json, n, a)
        rich = stocked(w, state_json, n)
        acts, g = catalogue(w, Here(w, n), Mind(w, n), per_face)
        gaps |= set(g)
        for a in acts:
            results[f"stocked {n} | {canonical(a)}"] = attempt(w, rich, n, a)
    counts = {"attempts": len(results),
              "refused": sum(1 for r in results.values() if r.get("ok") is False),
              "errors": sum(1 for r in results.values() if r.get("ok") is None),
              "state changed": sum(1 for r in results.values() if r["h"] and r["h"] != _base_hash(state))}
    return {"step": step, "people": who, "gaps": sorted(gaps), "results": results, "counts": counts}


_BASE = {}


def _base_hash(state) -> str:
    k = id(state)
    if k not in _BASE:
        _BASE[k] = hashlib.sha256(canonical(state).encode()).hexdigest()[:12]
    return _BASE[k]


def compare(base: dict, here: dict, limit: int = 12) -> dict:
    """Two tours of one world: results added, removed and changed (the result text, its cost or the state after; not its
    code, which an engine from before codes does not give)."""
    b, h = base.get("results") or {}, here.get("results") or {}
    added, removed = sorted(set(h) - set(b)), sorted(set(b) - set(h))
    changed = sorted(k for k in set(b) & set(h) if any(b[k].get(f) != h[k].get(f) for f in ("r", "c", "h")))
    return {"added": added, "removed": removed, "changed": changed,
            "shown": [(k, b[k], h[k]) for k in changed[:limit]]}


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("run_dir")
    p.add_argument("--people", type=int, default=3)
    p.add_argument("--per-face", type=int, default=6)
    a = p.parse_args()
    print(canonical(tour(a.run_dir, a.people, a.per_face)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
