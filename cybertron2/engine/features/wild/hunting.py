"""Hunting the wild: what is wanted and where, taking and its chance, carrying, gear, practice, and the words a hunter hears (moved from layer.py).
"""
from __future__ import annotations

from cybertron2.engine.owners import parcels as PA
import math
import numpy as np
from cybertron2.engine.features.wild import switches as SW
from cybertron2.engine.features.wild import methods as MT
from cybertron2.engine.features.wild import runs as RU
from cybertron2.engine.features.wild.kinds import FAT_WORDS
from cybertron2.engine.features.wild.kinds import HUNGER_WORDS
from cybertron2.engine.features.wild.kinds import HUNT
from cybertron2.engine.features.wild.kinds import HUNTED
from cybertron2.engine.features.wild.kinds import HUNT_NOTICES
from cybertron2.engine.features.wild.kinds import LEAD
from cybertron2.engine.features.wild.kinds import LEADERS
from cybertron2.engine.features.wild.kinds import LEGENDS
from cybertron2.engine.features.wild.kinds import WARY
from cybertron2.engine.features.wild.kinds import WARY_WORDS
from cybertron2.engine.features.wild import layer as WL
from cybertron2.engine.features.wild import riverside as WRS


RANGE_AREAS = ("near", "the wood around", "far")


def _wanted(target, kinds) -> set:
    """The kinds a hunter's words name: a kind, or a family it is known by ("deer", "small game"); none for anything."""
    from cybertron2.engine.data import RESOURCES
    t = str(target or "").strip().lower()
    if not t or t in ("anything", "whatever comes", "game", "any"):
        return set()
    return {k for k in kinds if t == k or t in ((RESOURCES.get(k) or {}).get("taken") or {}).get("family", [])
            or t.rstrip("s") == k.rstrip("s")}


def _ground(m, land, node, areas, rng_word, km2) -> dict:
    """The ground a search covers, by area (brief 4 §2.2): all of it in the farthest areas the range reaches (home for near, the
    ring for the wood around, the bordering wild areas for far, shared), the areas crossed on the way at a fifth; none above an
    area's own size."""
    kind = {i: land["areas"][m.ids[i]]["kind"] for i in areas}
    far = {"near": "home", "the wood around": "ring", "far": "wild"}[rng_word]
    ends = [i for i in areas if kind[i] == far] or list(areas)
    out = {}
    for i in areas:
        g = km2 / len(ends) if i in ends else km2 * float(HUNT["cross"])
        out[i] = min(float(m.km2[i]), g)
    return out


WARY_SEEN = 0.3      # the learned wariness at which an ordinary hunter sees the game is shy ("a little wary", kinds.WARY_WORDS)


def carry_of(here, ox=None) -> float:
    """What one hunter can bring home (brief 4 §2.4; brief 4b §3.2): on foot, a pack's more, and a led beast's."""
    from cybertron2.engine.data import HERDS, ITEMS, PHYSICS
    cap = float(PHYSICS["carry"]["foot"]) + float((ITEMS.get("pack") or {}).get("carry", 0.0)) * (1 if here.carried().get("pack", 0) >= 1 else 0)
    return cap + (float(HERDS["pack_ox"]["carry"]) if ox else 0.0)


def member(here, mind, out, m_skill, t, ox=None) -> dict:
    """One hunter of a hunt: who, where what they take goes, their skill at the method, the units they search, and their carry."""
    return {"name": here.name, "here": here, "mind": mind, "out": out, "skill": float(m_skill), "t": float(t), "ox": ox,
            "cap": carry_of(here, ox)}


def take(here, mind, tech, key, place_name, out, m_skill, y, a) -> tuple:
    """A hunt by one hunter alone (brief 4 §2): `hunt` with a party of one. Returns (food taken, a line for the hunter, what they
    noticed on the way)."""
    from cybertron2.engine.data import TECHNIQUES
    ox = (a.get("_mods") or {}).get("_ox")
    ms = [member(here, mind, out, m_skill, float(TECHNIQUES[tech]["units"]), ox)]
    r = hunt(here, ms, tech, key, place_name, y, a)
    practise(ms, tech, r)
    return r["food"][here.name], r["lines"][here.name], r["tails"][here.name]


def take_chance(tech, skill, gear_x, flee, fam_x, n_out=1) -> float:
    """A beast met is taken (brief 4c §3.1): the method's baseline (a bare-handed novice's, `take_base`) times the multipliers, gear,
    skill and familiarity, and the kind's (1 - flee), as 1 - e^(-x); for a crew's method x (1 + `crew` a member past the first) of
    those out (brief 4c §5)."""
    from cybertron2.engine.data import TECHNIQUES
    crew_x = (1.0 + float(HUNT["crew"]) * (int(n_out) - 1)) if TECHNIQUES[tech].get("crew") else 1.0
    base = float(TECHNIQUES[tech].get("take_base", HUNT["take_k"]))
    return WL.chance(base * float(skill) * float(gear_x) * (1.0 - float(flee)) * float(fam_x) * crew_x)


def find_x(tech, skill) -> float:
    """How much more game the best hunter out comes on (brief 4c §3.2): for the hunt's methods, (skill / the capable's)^find_hard
    above the capable, 1 at or below it; other methods 1."""
    from cybertron2.engine.data import SKILL, TECHNIQUES
    if TECHNIQUES[tech].get("curve") != "hard":
        return 1.0
    return max(1.0, float(skill) / float(SKILL["capable_hard"])) ** float(SKILL.get("find_hard", 0.0))


def gear(tech, carried) -> float:
    """What one carries multiplies a method's take (brief 4c §3.1; the method's `gear` row, by item): the best weapon in hand, one
    at a time, times each other piece of gear the method names."""
    from cybertron2.engine.data import ITEMS, TECHNIQUES
    have = [(it, float(x)) for it, x in sorted((TECHNIQUES[tech].get("gear") or {}).items()) if float(carried.get(it, 0) or 0) >= 1]
    weapons = [x for it, x in have if (ITEMS.get(it) or {}).get("weapon")]
    out = max(weapons, default=1.0)
    for it, x in have:
        if not (ITEMS.get(it) or {}).get("weapon"):
            out *= x
    return out


def hunt(here, members, tech, key, place_name, y, a) -> dict:
    """A hunt as a search over time (brief 4 §2), by one hunter or a declared party (brief 4b §3.1), the first member leading: the
    method's units search ground (its `sweep` a unit a hunter) in the areas the range reaches; what is met there is a number drawn by
    the kinds' densities, how easy each is to find, what this way of hunting takes, the hunters' focus and familiarity, how hunted the
    ground is and how wary its game has grown. Each meeting falls at a time in the search, a keyed draw: only the members still out
    then count (a member with fewer units turns back for home when they are spent). Each in turn may hurt one in front (D2-193; the
    danger spread across those out), flee, or be taken by the best hunter out, until those out can carry no more; a kill is dressed
    where it fell and shared across their hands up to each one's carry. What cannot be carried is cut and left, and the offal with it.
    Looking for one thing makes it likelier and the rest less likely, never impossible. Returns {"food": {name: food}, "lines":
    {name: the hunt's events in order, as that member knows them}, "tails": {name: what they noticed on the way}}."""
    from cybertron2.engine.data import ITEMS, RESOURCES, TECHNIQUES, THINGS
    w = here._w
    names = [mb["name"] for mb in members]
    if not WL.on(w) or not (w.s.get("wild") or {}).get("state"):
        return {"food": {n: 0.0 for n in names}, "lines": {n: f"You found nothing to take at {place_name}." for n in names},
                "tails": {n: "" for n in names}, "kills": {n: 0 for n in names}, "t": {mb["name"]: float(mb["t"]) for mb in members}}
    m = WL.model(w)
    land = w.s["wild"]["land"]
    st = w.s["wild"]["state"]
    mods = a.get("_mods") or {}
    rng_word = (mods.get("range") if isinstance(mods.get("range"), str) else None) or "near"
    areas = WL._reach(m, land, here.node, rng_word)
    takes = dict(y["takes"])
    if a.get("looking for") and str(a.get("looking for")).strip().lower() not in ("anything", "whatever comes", "game", "any") \
            and not _wanted(a.get("looking for"), [k for k, r in RESOURCES.items() if r.get("taken")]):
        from cybertron2.engine.here import Refused
        raise Refused(f"you know of no beast called {a.get('looking for')!r}")      # a target resolves whether or not it is here (D2-207)
    want = _wanted(a.get("looking for"), takes)
    rng = here.rng("wild-take", here.day, here.name, tech)
    ring_i = next((i for i in areas if land["areas"][m.ids[i]]["kind"] == "ring"), areas[0] if areas else None)
    efx = {k: WL.effects(w, here.node, k, m, st, ring_i) for k in sorted(takes)}
    run = WRS.run_density(w, m, st)
    runs = None
    when_rows = [row for row in (y.get("when") or []) if WL.cond(w, here.node, row.get("if"), None, m, st, ring_i)]

    def when_for(k):                                                      # a way of taking that pays on its nights, for the kinds that
        tr = ((RESOURCES.get(k) or {}).get("taken") or {}).get("traits") or {}     # move on that cue (an eel night: D2-204)
        x = 1.0
        for row in when_rows:
            if all(tr.get(t) == v for t, v in (row.get("for") or {}).items()):
                x *= float(row.get("x", 1.0))
        return x
    crew = len(members)
    T = float(TECHNIQUES[tech]["units"])                                  # the method's units search; the range's are travel (§2.1)
    ts = [max(0.0, min(T, float(mb["t"]))) for mb in members]
    led = any(mb.get("ox") for mb in members)
    sweep = float(TECHNIQUES[tech].get("sweep", HUNT["sweep"]))
    ground = _ground(m, land, here.node, areas, rng_word, sweep * sum(ts))
    pressure = {k: [float(x) for x in ((st.get("pressure") or {}).get(k) or [0.0] * m.n)] for k in takes if k in st["pop"]}
    pressure0 = {k: list(v) for k, v in pressure.items()}
    wary = {k: [float(x) for x in ((st.get("wary") or {}).get(k) or [0.0] * m.n)] for k in takes if k in st["pop"]}
    wary0 = {k: list(v) for k, v in wary.items()}
    parts = {(k, i): (float(st["pop"][k][i]) * WL.pushed(w, m, here.node, key, k, i) * SW.resident(w.spec, k),   # resident heads, and
                      run[k][i] if k in run else 0.0) for k in pressure for i in areas}                      # a run passing (W-69)

    def resident_share(k, i):                                             # wariness and pressure are the residents' only (u1 §7a)
        rd, rr = parts.get((k, i), (0.0, 0.0))
        return 1.0 if rr <= 0 else (rd / (rd + rr) if rd + rr > 0 else 0.0)
    for kk in pressure:                                                   # the hunt disturbs the ground it covers (§2.8), and the
        for ii in areas:                                                  # game there learns it (brief 4b §2.1)
            share = min(1.0, ground[ii] / float(m.km2[ii])) * resident_share(kk, ii)
            pressure[kk][ii] = round(pressure[kk][ii] + float(HUNTED["hunt"]) * share * (1 + float(HUNTED["crew"]) * (crew - 1)), 4)
            wary[kk][ii] = round(wary[kk][ii] + float(WARY["hunt"]) * share, 4)
    fam = lambda mb, k: MT.factor(mb["mind"], k)
    finds = find_x(tech, max(mb["skill"] for mb in members))           # above the capable, the party's best finds more (4c §3.2)
    cand = []
    for k, tw in sorted(takes.items()):
        if k not in st["pop"]:
            continue
        tk = (RESOURCES.get(k) or {}).get("taken") or {}
        focus = (3.0 if k in want else 0.4) if want else 1.0
        x = when_for(k) * max(fam(mb, k) for mb in members) * focus * float(tw) * finds   # familiarity with the kind (D2-204 §5): the party's best
        for i in areas:
            rd, rr = parts[(k, i)]               # the cold's push onto open water (brief 5 §4); a run passing today (§2.4); W-69
            dens = rd + rr
            shy = 1.0 + float(WARY["detect"]) * WL.learned(wary0[k][i])        # game that has learned people is harder to come on (4b §2.1)
            press = 1.0 + 0.5 * min(4.0, pressure0[k][i])                  # on the resident share only: a run's fish learn nothing (u1 §7a)
            lam = (rd / (press * shy) + rr) * float(tk.get("detect", 0.2)) * efx[k]["detect"] * x \
                * ground[i] * float(HUNT["meet"]) * (float(LEAD["seen"]) if led else 1.0)   # a beast led: the game knows them sooner
            if lam > 0 and dens * float(m.km2[i]) >= 1.0:                  # one met is a whole one
                cand.append((k, i, lam))
    total = sum(c[2] for c in cand)
    looked = f" looking for {a.get('looking for')}" if want else ""
    where = {"near": place_name, "the wood around": f"the woods and wastes around {place_name}", "far": "the wild land far beyond"}[rng_word]
    tails = {}
    for mb, t_ in zip(members, ts):                                       # what each noticed while out (their own eyes)
        seen = _notices(mb["here"], mb["mind"], m, st, areas, key, max(0.5, t_ / 2.0))
        tails[mb["name"]] = (" On the way you saw " + "; and ".join(seen) + ".") if seen else ""
    n_met = WL._poisson(rng, total, int(HUNT["most"]) * crew)                # at most `most` a hunter
    times = sorted(rng.random() * t_ for t_ in [rng.choices(ts, weights=ts)[0] if sum(ts) > 0 else 0.0 for _ in range(n_met)])
    ev = []                                                               # the hunt's events in order: (time, text by whom, who)
    load = {mb["name"]: 0.0 for mb in members}
    food = {mb["name"]: 0.0 for mb in members}
    held = {mb["name"]: {} for mb in members}
    left, left_kind, pops, extra = {}, None, {}, ""
    hurt = set()
    dead = set()
    kills = {mb["name"]: 0 for mb in members}                             # the kills each saw made while out (brief 4c §3.3)
    out_at = lambda tau: [mb for mb, t_ in zip(members, ts) if t_ > tau + 1e-9 and mb["name"] not in hurt | dead]
    for n, tau in enumerate(times):
        here_out = out_at(tau)
        if not here_out:
            break
        if all(load[mb["name"]] >= mb["cap"] - 1e-9 for mb in here_out):
            break
        u, acc = rng.random() * total, 0.0
        for k, i, lam in cand:
            acc += lam
            if u < acc:
                break
        tk = dict((RESOURCES.get(k) or {}).get("taken") or {})
        lg = (w.s["wild"].get("legends") or {}).get(k)
        legend = None
        if lg and lg.get("alive") and lg["area"] == m.ids[i]:
            cnt = max(1.0, float(st["pop"][k][i]) * float(m.km2[i]))
            if rng.random() < min(0.5, 3.0 / cnt):
                legend = LEGENDS[k]
                tk["flee"] = min(0.97, float(tk.get("flee", 0.5)) * float(legend["flee"]))
                if tk.get("danger"):
                    tk["danger"] = {kk: float(v) * float(legend["danger"]) for kk, v in tk["danger"].items()}
                tk["goods"] = {it: round(float(q) * float(legend["goods"]), 2) for it, q in (tk.get("goods") or {}).items()}
        n_out = len(here_out)
        best = max(here_out, key=lambda mb: (mb["skill"] * gear(tech, mb["here"].carried()) * fam(mb, k), -names.index(mb["name"])))
        armed = best["here"].weapon()                                       # the leader, of equals
        wpn = gear(tech, best["here"].carried())
        surprise = bool(want) and k not in want
        what = legend["name"] + " itself" if legend else WL._a(k)
        found = "{subj} came on " + what + (f" instead of the {a.get('looking for')} you were after" if surprise and not legend else "")
        danger = tk.get("danger")
        dmul = efx[k]["danger"]
        if danger and rng.random() < min(0.95, float(danger["wound"]) * dmul / n_out):   # the danger spread across those out
            if rng.random() < min(0.5, float(danger.get("kill", 0.0)) * dmul / n_out):
                ev.append((tau, found + "; it turned on {subj}, and {subj} {was} killed", best["name"], True))
                best["here"].apply("die", person=best["name"], cause=f"killed by {WL._a(k)} while hunting")
                dead.add(best["name"])
                continue
            best["here"].apply("harm", person=best["name"], wounded=True)
            ev.append((tau, found + "; it turned on {subj}, and {subj} {was} hurt before it broke away, and came home", best["name"], True))
            hurt.add(best["name"])
            continue
        pop = pops.setdefault(k, [float(v) for v in st["pop"][k]])
        r_ = run[k][i] if k in run else 0.0
        of_run = False
        if r_ > 0:                                                          # one of the run's, drawn before its flight (u1 §7a; W-69)
            rd = pop[i] * SW.resident(w.spec, k) / ((1.0 + 0.5 * min(4.0, pressure0[k][i])) * (1.0 + float(WARY["detect"]) * WL.learned(wary0[k][i])))
            of_run = rng.random() < r_ / (r_ + rd)
        flee = min(0.95, float(tk.get("flee", 0.5)) * efx[k]["flee"])
        if not of_run:                                                      # a run's fish flee at the kind's own rate
            flee = 1.0 - (1.0 - flee) / (1.0 + float(WARY["flee"]) * WL.learned(wary0[k][i]))   # and quicker to flee
        if led:
            flee = 1.0 - (1.0 - flee) * (1.0 - float(LEAD["flee"]))
        p_take = take_chance(tech, best["skill"], wpn, flee, fam(best, k), n_out)
        if rng.random() >= p_take:
            if armed and tk.get("danger") and rng.random() < 0.3:          # hit but not down: a wounded beast lying up
                here.apply("set_wild", path=["state", "wounded", f"{k}@{i}"], value=here.day)
                ev.append((tau, found + "; {subj} hit it, but it broke away into the thicket, bleeding", best["name"], False))
            else:
                ev.append((tau, found + ", but it got away", best["name"], False))
            continue
        if not of_run:                                                      # only a resident head taken teaches the rest (u1 §7a)
            pressure[k][i] = round(pressure[k][i] + float(HUNTED["kill"]) * min(1.0, ground[i] / float(m.km2[i])), 4)   # on the ground hunted
            wary[k][i] = round(wary[k][i] + float(WARY["take"]) / max(1.0, pop[i] * float(m.km2[i])), 4)   # the share of them taken
        if of_run:                                                          # one of the run's (brief 5 §2.4; W-69)
            import copy
            runs = runs if runs is not None else {"runs": copy.deepcopy(st["runs"])}
            if RU.take_one(m, runs, WL.eco_day(w), k, i):
                run[k][i] = max(0.0, r_ - 1.0 / float(m.km2[i]))
        else:
            pop[i] = max(0.0, pop[i] - 1.0 / float(m.km2[i]))              # one head off its area's count
        lit = tk.get("litter")                                             # young taken with it (cubs at the earth in spring): the kind's
        home_need = (TECHNIQUES[tech].get("needs") or {}).get("home")       # own row, by a method that works its home (D2-204)
        if lit and home_need and lit.get("home") in (home_need if isinstance(home_need, list) else [home_need]) \
                and WL.cond(w, here.node, lit.get("if"), k, m, st, ring_i):
            pop[i] = max(0.0, pop[i] - float(lit["n"]) / float(m.km2[i]))
        MT.raise_familiar(best["here"], best["mind"], k, MT.FAMILIAR["take"], tech)   # the one whose shot took it learns the kind (§5)
        for mb in here_out:                                                 # and those out with them see it done (brief 4c §3.3)
            kills[mb["name"]] += 1
            if mb is not best:
                MT.raise_familiar(mb["here"], mb["mind"], k, float(MT.FAMILIAR["take"]) * float(MT.FAMILIAR["party"]), tech)
        gid, g = WL.group_at(w, k, here.node)                                 # its group, or the ranging one that works here (4c §7.2)
        if legend:
            here.apply("set_wild", path=["legends", k], value=dict(lg, alive=False, died=here.day, by=best["name"]))
            here.event("hunt", f"{best['name']} killed {legend['name']}", salience=0.9, tags=["hunting", "danger"])
            extra += f" It was {legend['name']} the old ones tell of."
        if g:                                                               # its group is one fewer, and wary of the village
            np_ = WL._near(k) or {}
            g2 = dict(g, n=max(0, int(g["n"]) - 1), habit={}, wary=here.day + int(np_.get("wary_after_harm", 5)))
            ld = LEADERS.get(k)
            if ld and (g.get("leader") or {}).get("alive") and rng.random() < min(1.0, float(ld["kill_odds"]) / max(1, int(g["n"]))):
                g2["leader"] = dict(g["leader"], alive=False, died=here.day)  # the leader herself: the group scatters
                extra += f" It was {ld['name']} that led them."
            here.apply("set_wild", path=["groups", gid], value=g2)
        got = {}                                                            # dressed where it fell; shared across the hands out (4b §3.1)
        meat_here = 0.0
        for item, q in sorted((tk.get("goods") or {}).items()):
            wt = float((ITEMS.get(item) or {}).get("weight", 1)) or 1.0
            need = float(q)
            order = sorted(here_out, key=lambda mb: (mb["name"] != best["name"], mb["name"]))
            rooms = {mb["name"]: max(0.0, mb["cap"] - load[mb["name"]]) / wt for mb in order}
            space = sum(rooms.values())
            given = 0.0
            for j, mb in enumerate(order):                                  # by each one's room; the last takes what is over
                fair = need * rooms[mb["name"]] / space if space > 1e-12 else 0.0
                share = round(min(rooms[mb["name"]], fair if j < len(order) - 1 else min(need, space) - given), 2)
                given += share
                if share > 1e-9:
                    mb["here"].apply("create", dst=mb["out"], item=item, qty=share, why=tech)
                    held[mb["name"]][item] = round(held[mb["name"]].get(item, 0.0) + share, 2)
                    load[mb["name"]] += share * wt
                    food[mb["name"]] += share if item in ("meat", "fish") else 0.0   # eels and salmon are fish (D2-216)
                    got[item] = round(got.get(item, 0.0) + share, 2)
            if need - got.get(item, 0.0) > 1e-9:
                left[item] = round(left.get(item, 0.0) + need - got.get(item, 0.0), 2)
                left_kind = k
            if item == "meat":
                meat_here = need
        if meat_here > 0:                                                   # the offal is left where it was gutted (§3.4)
            left["offal"] = round(left.get("offal", 0.0) + meat_here * float(THINGS["carcass_offal"]), 2)
            left_kind = left_kind or k
        ev.append((tau, found + " and took it: " + (", ".join(f"{q:g} {it}" for it, q in sorted(got.items())) or "nothing that could be carried"),
                   best["name"], False))
        if rng_word == "near" and key in here.parcels():                    # the kill's signs (signs.HUNTED)
            here.do(PA.hunted, key, {"by": best["name"], "meat": got.get("meat", 0.0), "hide": "hide" in got, "kind": k})
    for k, pop in sorted(pops.items()):
        here.apply("set_wild", path=["state", "pop", k], value=pop)
    if runs is not None:
        here.apply("set_wild", path=["state", "runs", "pulses"], value=runs["runs"]["pulses"])
    _put_pressure(here, pressure, wary)
    passed = sorted(k for k, v in wary.items() for i, x in enumerate(v)                 # game grown wary today (signs pass, 17 Nov):
                    if WL.learned(wary0.get(k, v)[i]) < WARY_SEEN <= WL.learned(x))        # for the hunter on this ground, the day it passes
    if passed:
        here.apply("set_wild", path=["wary_seen", key], value={"day": here.day, "kinds": passed})
    flesh_left = float(left.get("meat", 0.0))
    if left and (flesh_left > 0 or left.get("offal")):                     # what could not be carried is cut and left (§2.4)
        if rng_word == "near" and key in here.parcels():
            if flesh_left > 0:
                cid = here.apply("new_thing", node=here.node, parcel=key, kind="carcass", beast=left_kind, of=f"what was left of {WL._a(left_kind)}",
                                 holders=[], cause="killed", died=here.day, by=here.name, mass0=round(flesh_left + left.get("offal", 0.0), 2))
                here.apply("create", dst=cid, item="meat", qty=round(flesh_left, 2), why="left by the hunter")
                if left.get("offal"):
                    here.apply("create", dst=cid, item="offal", qty=round(left["offal"], 2), why="left by the hunter")
        else:
            far_i = max(areas, key=lambda j: ground[j])
            pool = [float(v) for v in st["carrion"]]
            pool[far_i] = round(pool[far_i] + (flesh_left + float(left.get("offal", 0.0))) * float(THINGS["carcass_kg"]) / float(m.km2[far_i]), 2)
            here.apply("set_wild", path=["state", "carrion"], value=pool)
    r = _hunt_lines(members, ts, ev, held, flesh_left, where, looked, food, tails, extra, dead, hurt, tech=tech)
    r.update(kills=kills, t={mb["name"]: t_ for mb, t_ in zip(members, ts)}, dead=sorted(dead))
    return r


def practise(members, tech, r) -> None:
    """Practice from a hunt (brief 4c §3.3), for each member who came home: the units they searched, a trip on which a kill was made
    while they were out counting `kill_hard` times; in a party led by a better hunter, x (1 + the leader's lead over them as a share
    of the leader's skill), at most `lead_hard`. The pace by lifespan and a youth's are knowledge.tried's."""
    from cybertron2.engine import knowledge as KN
    from cybertron2.engine.data import SKILL
    lead = KN.skill(members[0]["mind"], tech)
    for mb in members:
        if mb["name"] in (r.get("dead") or []):
            continue
        u = float((r.get("t") or {}).get(mb["name"], mb["t"]))
        if (r.get("kills") or {}).get(mb["name"]):
            u *= float(SKILL["kill_hard"])
        if mb is not members[0] and lead > 0:
            u *= min(float(SKILL["lead_hard"]), 1.0 + max(0.0, lead - KN.skill(mb["mind"], tech)) / lead)
        KN.tried(mb["here"], mb["mind"], tech, True, units=u)


HUNT_WORDS = {"net": ("You spread your nets", "Netting")}   # the net's own words, not "You hunted" (u2 §6 fault 11)


def _hunt_lines(members, ts, ev, held, flesh_left, where, looked, food, tails, extra, dead, hurt, tech=None) -> dict:
    """Each member's account of the hunt (brief 4b §3.1): the events in order up to when they turned back (those who stayed learn all
    of it), worded from where they stood; who turned back and when; and what each carried home."""
    did, doing = HUNT_WORDS.get(tech, ("You hunted", "Hunting"))
    solo = len(members) == 1
    others = lambda me: [mb["name"] for mb in members if mb["name"] != me]
    lines = {}
    for mb, t_ in zip(members, ts):
        me = mb["name"]
        story = []
        marks = sorted([(t2, "turn", mb2["name"]) for mb2, t2 in zip(members, ts) if t2 < max(ts) - 1e-9] +
                       [(tau, "ev", (txt, who, ends)) for tau, txt, who, ends in ev])
        for tau, kind, x in marks:
            if tau > t_ + 1e-9:
                break
            if kind == "turn":
                story.append("you turned back for home, your day spent" if x == me else f"{x} turned back for home")
                if x == me:
                    break
                continue
            txt, who, ends = x
            story.append(txt.format(subj="you" if who == me else who, was="were" if who == me else "was"))
            if who == me and ends:                                          # hurt or killed: the hunt ended there for them
                break
        if not ev and solo:
            lines[me] = f"{did} {where}{looked} and came on nothing."
            continue
        if not story:
            story = ["nothing was met"]
        story = [s if j == 0 else "then " + (s.removeprefix("you ") if solo else s) for j, s in enumerate(story)]
        party = "" if solo else " with " + ", ".join(others(me))
        carried = held[me]
        tail_ = ""
        if not solo:
            tail_ = "; you carried home " + (", ".join(f"{q:g} {it}" for it, q in sorted(carried.items())) or "nothing")
        if flesh_left > 0 and (me not in dead) and (t_ >= max(ts) - 1e-9 or solo):
            tail_ += f"; {'you' if solo else 'the party'} could carry no more, and left {flesh_left:g} meat"
        lines[me] = f"{doing} {where}{party}{looked if not solo else ''}, " + "; ".join(story) + tail_ + "." + extra
    return {"food": food, "lines": lines, "tails": tails}


NOTICE_MOST = 2


def _word(table, x) -> str:
    return next(w_ for t, w_ in table if x >= t)


def _state_words(m, st, k, areas, count) -> dict:
    """What an expert reads of a kind in the areas hunted: about how many, its condition, its wariness, its hunger (kinds' words)."""
    import numpy as np
    w8 = [float(st["pop"][k][i]) * float(m.km2[i]) for i in areas]
    tot = sum(w8) or 1.0
    cond_ = sum(float(np.asarray(st["cond"][k])[i]) * w_ for i, w_ in zip(areas, w8)) / tot
    pres = sum(float(((st.get("pressure") or {}).get(k) or [0.0] * m.n)[i]) * w_ for i, w_ in zip(areas, w8)) / tot
    n = int(round(count)) if count < 20 else int(round(count, -1))
    return {"n": n, "fat": _word(FAT_WORDS, cond_), "wary": _word(WARY_WORDS, pres), "hunger": _word(HUNGER_WORDS, 1.0 - cond_)}


def _notices(here, mind, m, st, areas, key, effort) -> list:
    """What a hunter notices of the kinds in the range they hunt, met or not (kinds.HUNT_NOTICES): a process of its own, as a
    traveller's notices on the road. Each row by the one rule (D4-75): its own plainness x how likely the kind's sign is there (its
    numbers and how easily found) x the place's visibility for the sense x the eye; read by the practised or the rest (`knows`/`lay`).
    What was seen is remembered of the place (perceive.remember_land)."""
    from cybertron2.engine import environment as EV, perceive as PC, signs as SG, things as TH
    from cybertron2.engine.data import NOTICING, RESOURCES
    from types import SimpleNamespace
    rng = here.rng("wild-notice", here.day, here.name)
    eye = TH.eye(here._w, here.name)
    par = here.parcels().get(key) or {}
    rows, pres = [], {}
    for k, rs in sorted(HUNT_NOTICES.items()):
        if k not in st["pop"]:
            continue
        count = sum(float(st["pop"][k][i]) * float(m.km2[i]) for i in areas)
        if count < 1.0:
            continue
        detect = float(((RESOURCES.get(k) or {}).get("taken") or {}).get("detect", 0.2))
        pres[k] = 1.0 - math.exp(-0.15 * count * detect * effort)
        fmt = _state_words(m, st, k, areas, count)
        for r in rs:
            row = dict(when=lambda x: True, own=float(r["own"]) * pres[k], sense=r["sense"], text=lambda x, t=r["text"].format(**fmt): t, kind=k)
            if r["read"] in ("lay", "knows"):
                row[r["read"]] = "hunt"
            elif r["read"] == "expert":
                row["knows"] = f"familiar:{k}"                                    # one who knows this kind well (D2-204 §5)
            rows.append(row)

    for k, lg in sorted((here._w.s["wild"].get("legends") or {}).items()):
        if lg.get("alive") and lg["area"] in [m.ids[i] for i in areas]:
            for r in LEGENDS[k]["rows"]:
                rows.append(dict(when=lambda x: True, own=float(r["own"]), sense=r["sense"], text=lambda x, t=r["text"]: t, kind=k,
                                 knows=f"familiar:{k}"))

    def rule(row):
        sense = row.get("sense", "sight")
        vis = EV.visibility(here._w, here.node, parcel=key, sense=sense, cover=par.get("cover"))
        return float(row["own"]) * vis * (eye if sense in NOTICING["eye_senses"] else 1.0)
    got = SG.roll(rows, SimpleNamespace(), rng, know=PC.practised(mind), rule=rule)[:NOTICE_MOST]
    for k in sorted({r["kind"] for r in rows if r["text"](None) in got}):  # a sign noticed while working teaches a little (§5)
        MT.raise_familiar(here, mind, k, MT.FAMILIAR["notice"])
    if got and key in here.parcels():
        PC.remember_land(mind, here.day, key, "the wild", "; ".join(got), "hunted")
    return got


def _put_pressure(here, pressure, wary=None) -> None:
    w = here._w
    for name, tbl in (("pressure", pressure), ("wary", wary or {})):
        old = (w.s["wild"]["state"].get(name) or {})
        for k, v in sorted(tbl.items()):
            if v != old.get(k):
                here.apply("set_wild", path=["state", name, k], value=v)
