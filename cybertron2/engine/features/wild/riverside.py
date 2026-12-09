"""The river at night as the wild layer drives it: the runs cued and taken, the parcel and what lies upstream, the catch, and what robs it (moved from layer.py).
"""
from __future__ import annotations

from cybertron2.engine.owners import sets as SE
import math
from cybertron2.engine import gear as GE
from cybertron2.engine.features.wild import gear as GR
from cybertron2.engine.features.wild import methods as MT
from cybertron2.engine.features.wild import river as RV
from cybertron2.engine.features.wild import runs as RU
from cybertron2.engine.features.wild import water as WT
from cybertron2.engine.features.wild import water as WT_
from cybertron2.engine.features.wild.kinds import HUNT
from cybertron2.engine.features.wild.kinds import ROB_SETS
from cybertron2.engine.features.wild.kinds import RUN
from cybertron2.engine.features.wild.kinds import TAKEN
from cybertron2.engine.features.wild.kinds import WATER_ROBBERS
from cybertron2.engine.features.wild import layer as WL
from cybertron2.engine.features.wild import setgear as WSG
from cybertron2.engine.features.wild import mills as WMI


# ---------------------------------------------------------------------- the river: runs, weirs, the mill's gap (brief 5 §2, §3, §3a)
def _climate(w) -> bool:
    from cybertron2.engine import climate as CL
    return bool(CL.on(w))


def _runs_cued(w) -> bool:
    """Whether the runs start on their weather cue (with the climate on) or on their windows' set nights: a world may set
    `runs_set_nights` to keep the climate and still run them on set nights (D2-231: the cue by the river's level, D2-215, not built)."""
    return _climate(w) and not (getattr(w, "spec", None) or {}).get("runs_set_nights")


def _river_parcel(w, pid) -> bool:
    p = w.s["parcels"].get(pid) or {}
    return p.get("cover") == "water" and (p.get("land") or {}).get("river") not in (None, "none")


def _upstream(w, pid) -> int:
    """How far up its village's water a parcel lies: the steps along the parcels' `down` to where the water leaves (D2-210: weirs take
    in turn from upstream)."""
    n, q, seen = 0, pid, set()
    while q in w.s["parcels"] and q not in seen:
        seen.add(q)
        q = (w.s["parcels"][q].get("land") or {}).get("down")
        n += 1
    return n


def _catch_into(w, node, cid, kind, heads, why) -> None:
    from cybertron2.engine.data import RESOURCES
    c = w.s["containers"][cid]
    tk = (RESOURCES.get(kind) or {}).get("taken") or {}
    held = any(float(q) > 1e-9 for q in c["goods"].values())
    for item, q in sorted((tk.get("goods") or {}).items()):
        w.apply("create", node, dst=cid, item=item, qty=round(float(q) * heads, 4), why=why)
    had = list(c.get("catch") or []) if held else []
    SE.caught(w, node, cid, had + [{"kind": kind, "day": w.d, "n": int(heads)}], int(c.get("caught", 0) or 0) * held + int(heads))


def _runs_night(w, m) -> dict:
    """The river's night (brief 5): the runs at each village are shared by its gear (engine/features/wild/gear.py, W-69): each weir takes its share of
    the runs into its traps, up to what they hold (D2-210), a trap set in a shut mill's race its share of a run going down, the traps
    set in the water what they met of it; gear in one parcel shares the run passing in proportion, and between parcels a run going
    down meets the upstream gear first, one going up the downstream first; the otters rob the unwatched traps in the
    water; the river's flow wears the weirs and a spate wrecks the traps; and the runs move on (with tomorrow's cue, and the dams shut
    tonight holding a run going up as it arrives)."""
    from cybertron2.engine.data import WATER_WORKS
    import copy
    st = w.s["wild"]["state"]
    if not RU.active(m):
        return {}
    st = copy.deepcopy(st)
    day = WL.eco_day(w)
    out = {}
    nt = RU.net(m)
    before = {nd: RV.passing(m, st, nd, day) for nd in sorted({p_["node"] for p_ in w.s["parcels"].values()}) if f"v:{nd}" in nt.members}
    wants = getattr(w, "_set_run_wants", None) or {}                     # the set things' draws on the run tonight (_set_night)
    w._set_run_wants = {}
    worth = {k: WSG._kg_of(k) for k in RU.runners_of(m)}                       # the holds in kg (D2-258)
    gear_at = {}                                                           # the river's gear by village: weirs, the race, set traps
    for node in sorted({b.get("node") for b in w.s["buildings"].values() if b.get("node") in w.s["nodes"]}):
        for bid, b in WMI.weirs(w, node):
            if not _river_parcel(w, b["parcel"]):
                continue
            cid = WMI._weir_trap_make(w, bid, b)
            gear_at.setdefault(node, []).append({"id": ("weir", bid), "parcel": b["parcel"], "pos": _upstream(w, b["parcel"]),
                                                 "share": WMI.weir_share(b), "dirs": ("down", "up"), "worth": worth,
                                                 "room": max(0.0, WMI.weir_hold(b) - WSG.held_kg(w.s["containers"][cid])), "cid": cid})
        for bid, b in WMI.mills(w, node):                                     # the race (§3a.2)
            if WMI.gap(b) != "shut":
                continue
            water = WMI.mill_water(w, b)
            trap = next((cid for cid, c in sorted(w.s["containers"].items()) if c.get("kind") == "set" and c.get("parcel") == water
                         and (c.get("set") or {}).get("method") == "trap in water" and not (c.get("set") or {}).get("weir")
                         and (c.get("set") or {}).get("sprung") is None), None)
            if trap is None:
                continue
            kept = sum(q * worth.get(k, WSG._kg_of(k)) for k, q in (wants.get(trap) or {}).items())   # its own draws' room kept
            gear_at.setdefault(node, []).append({"id": ("race", bid), "parcel": water, "pos": _upstream(w, water),
                                                 "share": float(WATER_WORKS["mill"]["race"]), "dirs": ("down",), "worth": worth,
                                                 "room": max(0.0, float(WATER_WORKS["trap"]["hold"]) - WSG.held_kg(w.s["containers"][trap]) - kept),
                                                 "cid": trap})   # a trap's hold in kg (D2-213, D2-258)
    for cid, want in sorted(wants.items()):                               # the set traps: their draws, as a share of the run
        c = w.s["containers"][cid]
        n0 = {}
        for p in RU.today(m, st, day):
            if p["g"] == f"v:{c['node']}":
                n0[p["k"]] = n0.get(p["k"], 0.0) + float(p["n"])
        sh = {k: min(1.0, q / n0[k]) for k, q in want.items() if n0.get(k, 0.0) > 1e-9}
        if sh:
            gear_at.setdefault(c["node"], []).append({"id": ("set", cid), "parcel": c.get("parcel"), "pos": _upstream(w, c.get("parcel")),
                                                      "share": sh, "dirs": ("down", "up"), "worth": worth, "room": None, "cid": cid})
    why = {"weir": "the weir", "race": "the mill race", "set": "caught in a set"}
    for node, gear in sorted(gear_at.items()):
        g = f"v:{node}"
        if g not in nt.members:
            continue
        ic = WT_.stretch_ice(w, node)                                     # under ice (u1 §4): at the edges only the weir's gap fishes,
        if ic == "edges":                                                  # for the fish going up under the ice; frozen over, nothing
            gear = [dict(x, dirs=("up",)) for x in gear if x["id"][0] == "weir"]
        elif ic == "over":
            gear = []
        if not gear:
            continue
        pulses = [p for p in RU.today(m, st, day) if p["g"] == g]          # (the state's own pulses: thinned in place)
        got = GR.share_run(pulses, gear)
        for x in gear:
            for k, q in sorted((got.get(x["id"]) or {}).items()):
                _catch_into(w, node, x["cid"], k, q, why[x["id"][0]])
                out.setdefault(x["id"][0] if x["id"][0] != "set" else "trap", {}).setdefault(x["id"][1], {})[k] = q
    out_ = _robbers(w, m, st)
    if out_:
        out["robbed"] = out_
    nodes = sorted(set(m.nodes))
    wx_today = WL.weather(w, nodes, w.d)                                     # the river's flow tonight (D2-210), from the catchment's rain
    mem = {nd: [float((wx_today.get(nd) or {}).get("rain", 0.0))] + list((st["runs"].get("rain") or {}).get(nd) or [])
           for nd in sorted(set(nodes) | set((st["runs"].get("rain") or {})))}
    flows = {}
    for node in sorted({b.get("node") for b in w.s["buildings"].values() if b.get("node") in w.s["nodes"]} |
                       {c.get("node") for c in w.s["containers"].values() if c.get("kind") == "set"}):
        g = f"v:{node}"
        if g in nt.members:
            flows[node] = RU.flow(nt, g, mem, WATER_WORKS["weir"]["wear"]["flow_at"])
    for node, fl in sorted(flows.items()):
        for bid, b in WMI.weirs(w, node):                                     # the river wears the weirs (D2-210)
            lost = WMI._weir_wear(w, m, bid, b, fl)
            if any(lost):
                out.setdefault("wear", {})[bid] = {"flow": fl, "lost": lost}
        wreck = float((WATER_WORKS["trap"]["wreck"]).get(fl, 0.0))
        if wreck > 0:                                                     # placed gear torn away piece by piece, its share of the
            for cid, c in sorted(w.s["containers"].items()):
                sp = c.get("set") or {}
                if c.get("kind") != "set" or c.get("node") != node or "gear" not in sp or sp.get("weir") \
                        or sp.get("state") in ("up", "spent", "idle") or sp.get("method") not in ("trap in water", "gill net", "set line"):
                    continue
                cover = (w.s["parcels"].get(c.get("parcel")) or {}).get("cover")
                rate = wreck if _river_parcel(w, c.get("parcel")) else (WT.fen_wreck(fl) if cover == "fen" and WT.run_reach(w, c["parcel"]) > 0 else 0.0)
                if sp.get("method") == "gill net":                         # a net fouls in a spate, is torn in a flood (u2 §4.4)
                    rate = 0.3 if fl == "flood" and rate > 0 else 0.0
                if rate <= 0:
                    continue
                n0 = sum(GE.laid(c).values())
                lost = GE.tear(w, cid, (rate, w.rng("trap-wreck", w.d, cid)), fl)
                if lost:
                    share = lost / max(1, n0)
                    for item, q in sorted(w.s["containers"][cid]["goods"].items()):
                        if float(q) > 1e-9:
                            w.apply("destroy", node, src=cid, item=item, qty=round(float(q) * share, 4), why=f"swept away in the {fl}")
                    out.setdefault("wrecked", []).append(cid)
            for cid, c in sorted(w.s["containers"].items()):
                sp = c.get("set") or {}
                if c.get("kind") != "set" or c.get("node") != node or "gear" in sp or sp.get("method") != "trap in water" or sp.get("weir") \
                        or sp.get("sprung") is not None or not _river_parcel(w, c.get("parcel")):
                    continue                                              # an older world's trap: all or nothing, as before
                if w.rng("trap-wreck", w.d, cid).random() < wreck:
                    for item, q in sorted(c["goods"].items()):
                        if float(q) > 1e-9:
                            w.apply("destroy", node, src=cid, item=item, qty=float(q), why="swept away in the spate")
                    SE.catch_gone(w, node, cid)
                    SE.sprung(w, node, cid, w.d, wrecked=fl)
                    out.setdefault("wrecked", []).append(cid)
    for cid, c in sorted(w.s["containers"].items()):
        sp = c.get("set") or {}
        if c.get("kind") != "set" or "gear" not in sp or sp.get("weir") or sp.get("state") in ("up", "spent") \
                or sp.get("method") not in ("trap in water", "gill net", "set line"):
            continue
        rate = WT.thaw_wreck(w, c.get("parcel"))
        if rate > 0 and GE.tear(w, cid, (rate, w.rng("thaw-wreck", w.d, cid)), "thaw"):
            out.setdefault("thaw", []).append(cid)
    if flows:
        out["flow"] = flows
    iced = {}                                                             # a run held at an iced stretch (u1 §4)
    for node in sorted({p_["node"] for p_ in w.s["parcels"].values()}):
        ic = WT.stretch_ice(w, node)
        if ic != "open":
            iced[f"v:{node}"] = ic
    if iced:
        out["iced"] = iced
    RV.record(w, m, st, day, before, flows, out)                          # the river's night record (u8 §1), before the runs move on
    eff = RU.advance(m, st, day, wx_today, WL.weather(w, nodes, w.d + 1), stops=WMI._dam_stops(w, m), weather=_runs_cued(w), iced=iced)
    if any(eff.values()):
        out["moved"] = eff
    held = {p["g"]: True for p in RU.today(m, st, day + 1) if p.get("held")}
    if held:
        out["held"] = sorted(held)
    w.apply("set_wild", m.nodes[0], path=["state", "runs"], value=st["runs"])
    before = w.s["wild"]["state"]["pop"]
    for k in sorted(st["pop"]):                                            # the runners that left their areas tonight
        if st["pop"][k] != before.get(k):
            w.apply("set_wild", m.nodes[0], path=["state", "pop", k], value=st["pop"][k])
    return out


def _robbers(w, m, st) -> dict:
    """An otter at the set things in the water at night (brief 5 §4): at a village with otters about (in its home area and ring), each
    set thing in water holding a catch, unwatched tonight, is robbed at 1 - e^(-rob x otters) of `share` of its heads (at most `most`),
    leaving its sign."""
    land = w.s["wild"]["land"]
    robbers = [k for k in WATER_ROBBERS if k in st["pop"]]
    if not robbers:
        return {}
    out = {}
    watch = {pid for pid, v in (w.s["wild"].get("watch") or {}).items() if int(v.get("day", -9)) == w.d}
    for cid, c in sorted(w.s["containers"].items()):
        sp = c.get("set")
        if c.get("kind") != "set" or not sp or sp.get("method") != "trap in water" or c.get("parcel") in watch \
                or sp.get("state") in ("idle", "up", "spent"):                    # nothing robs gear frozen in (u1 §4)
            continue
        caught = [x for x in (c.get("catch") or []) if any(float(q) > 1e-9 for q in c["goods"].values())]
        if not caught:
            continue
        node = c["node"]
        areas = [i for i, a in enumerate(m.ids) if land.get("home", {}).get(node) == a
                 or (land["areas"][a]["kind"] == "ring" and land["areas"][a].get("node") == node)]
        n_ot = sum(float(st["pop"][k][i]) * float(m.km2[i]) for k in robbers if k in st["pop"] for i in areas)
        if n_ot < float(ROB_SETS["least"]):
            continue
        r = w.rng("wild-rob-set", w.d, cid)
        if r.random() >= 1.0 - math.exp(-float(ROB_SETS["rob"]) * n_ot):
            continue
        heads = sum(int(x.get("n", 1)) for x in caught)
        k_ = min(int(ROB_SETS["most"]), max(1, int(round(heads * float(ROB_SETS["share"])))))
        left, gone = [], 0
        for x in caught:                                                  # the freshest first, a head at a time
            n = int(x.get("n", 1))
            t = min(n, k_ - gone)
            gone += t
            for item, q in sorted(((TAKEN.get(x["kind"]) or {}).get("goods") or {}).items()):
                have = float(w.s["containers"][cid]["goods"].get(item, 0.0))
                if have > 1e-9 and t > 0:
                    w.apply("destroy", node, src=cid, item=item, qty=round(min(have, float(q) * t), 4), why="robbed in the night")
            if n - t > 0:
                left.append(dict(x, n=n - t))
        SE.robbed_in_the_night(w, node, cid, left, w.d, gone, robbers[0])
        out[cid] = gone
    return out


def run_density(w, m=None, st=None) -> dict:
    """{kind: [heads a km2 by area]} of the runs at their stretches today, thickened in the water people fish (RUN `dense`)."""
    m = m if m is not None else WL.model(w)
    st = st if st is not None else w.s["wild"]["state"]
    if not st.get("runs"):
        return {}
    return {k: [x * float(RUN["dense"]) for x in v] for k, v in RU.density(m, st, WL.eco_day(w)).items()}


def run_here(w, node, pid) -> bool:
    """A run passes this village's water at this river parcel today (Q-79 bug 1: the edge reaches a run where no resident fish live)."""
    if not WL.on(w) or not (w.s.get("wild") or {}).get("state") or not _river_parcel(w, pid):
        return False
    st = w.s["wild"]["state"]
    if not st.get("runs"):
        return False
    m = WL.model(w)
    i = RU.net(m).area.get(f"v:{node}")
    return i is not None and any(v[i] > 0 for v in run_density(w, m, st).values())


def run_kinds(w, node, pid) -> list:
    """The kinds of a run passing this village's water at a river parcel today (u2 §4.1's water axis)."""
    if not WL.on(w) or not (w.s.get("wild") or {}).get("state") or not _river_parcel(w, pid):
        return []
    st = w.s["wild"]["state"]
    if not st.get("runs"):
        return []
    m = WL.model(w)
    i = RU.net(m).area.get(f"v:{node}")
    return sorted(k for k, v in run_density(w, m, st).items() if i is not None and v[i] > 0)


def flow_tonight(w, node) -> str:
    """The river's flow tonight at a village (normal, high, spate, flood), from the catchment's rain today and before (as
    `_runs_night` reads it); normal where no river runs."""
    from cybertron2.engine.data import WATER_WORKS
    try:
        if not WL.on(w) or not (w.s.get("wild") or {}).get("state"):
            return "normal"
        m = WL.model(w)
        if not RU.active(m):
            return "normal"
        st = w.s["wild"]["state"]
        nodes = sorted(set(m.nodes))
        wx = WL.weather(w, nodes, w.d)
        rain = (st.get("runs") or {}).get("rain") or {}
        mem = {nd: [float((wx.get(nd) or {}).get("rain", 0.0))] + list(rain.get(nd) or []) for nd in sorted(set(nodes) | set(rain))}
        nt = RU.net(m)
        g = f"v:{node}"
        return RU.flow(nt, g, mem, WATER_WORKS["weir"]["wear"]["flow_at"]) if g in nt.members else "normal"
    except Exception:
        return "normal"


def run_take(here, mind, tech, key, units, x=1.0) -> tuple:
    """Fishing by hand where a run is (brief 5 §3a.2: the fish held below a dam, or a run passing): the take's rule at the run's
    density on the village's water (meetings over `units`, a fifth of a km2 a unit; each taken at the method's chance). Returns
    (food, words)."""
    from cybertron2.engine.data import ITEMS, RESOURCES
    w = here._w
    if not WL.on(w) or not (w.s.get("wild") or {}).get("state") or not _river_parcel(w, key):
        return 0.0, ""
    m = WL.model(w)
    st = w.s["wild"]["state"]
    if not st.get("runs"):
        return 0.0, ""
    i = RU.net(m).area.get(f"v:{here.node}")
    rd = run_density(w, m, st)
    if i is None or not any(v[i] > 0 for v in rd.values()):
        return 0.0, ""
    import copy
    st2 = {"runs": copy.deepcopy(st["runs"])}
    rng = here.rng("wild-run-take", here.day, here.name, tech)
    ground = min(float(m.km2[i]), 0.2 * float(units))
    skill = float(((w.s["know"].get(here.name) or {}).get(tech) or {}).get("skill", 1.0))
    got = {}
    for k in sorted(rd):
        tk = (RESOURCES.get(k) or {}).get("taken") or {}
        lam = rd[k][i] * float(tk.get("detect", 0.2)) * ground * float(HUNT["meet"]) * MT.factor(mind, k) * float(x)   # the pinch (u1 §5)
        for _ in range(WL._poisson(rng, lam, int(HUNT["most"]))):
            if rng.random() >= WL.chance(float(HUNT["take_k"]) * skill * (1 - float(tk.get("flee", 0.5))) * MT.factor(mind, k)):
                continue
            if not RU.take_one(m, st2, WL.eco_day(w), k, i):
                break
            got[k] = got.get(k, 0) + 1
    if not got:
        return 0.0, ""
    food = 0.0
    for k, n in sorted(got.items()):
        for item, q in sorted((((RESOURCES.get(k) or {}).get("taken") or {}).get("goods") or {}).items()):
            here.apply("create", dst=here.hands, item=item, qty=round(float(q) * n, 4), why=tech)
            food += float(q) * n * float((ITEMS.get(item) or {}).get("food", 0.0))
        MT.raise_familiar(here, mind, k, MT.FAMILIAR["take"], tech)
    here.apply("set_wild", path=["state", "runs", "pulses"], value=st2["runs"]["pulses"])
    from cybertron2.engine import things as TH
    words = " and ".join(f"{n} {k if n == 1 else TH._plural(k)}" for k, n in sorted(got.items()))
    return food, f" From the run in the water you took {words}."
