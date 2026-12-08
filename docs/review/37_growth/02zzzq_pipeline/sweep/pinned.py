"""The pinned sweep (WV-9, Zach 8 Dec: "make the world try to have diverse environments, diverse types of livelihoods, weird mixes
etc. Explore pinning EVERYTHING"): 100 statements drawn from the whole pin vocabulary (statement.py: generate settings, places and
their words, a stated lake, the population's forms and sizes, households' stated livelihoods, the minds words), each built, loaded
and run two bot days as in sweep.py, then every pin checked against the world it made: honoured, not honoured, or not checkable."""
import contextlib, copy, io, json, os, random, sys, time, traceback
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, "/home/user/Cybertron2")
sys.path.insert(0, "/tmp/claude-0/s/621884077516/scratchpad/sweep")
OUT = "/tmp/claude-0/s/621884077516/scratchpad/sweep/out2"

CONFS = ['plain', 'coast', 'twin bays split by a spur', 'gated valley', 'two valleys over a pass', 'river through a range',
         'scarp and vale', 'plateau with few ascents', 'fen with islands', 'estuary and fens', 'sand country', 'upland and moor',
         'confluence plain', 'isthmus', 'coastal strip under mountains', 'basin in a ring of hills', 'watershed divide',
         'settled lowland and frontier']
NAMES = ["Northby", "Saltcote", "Millham", "Copperdale", "Stonecross", "Eelmere", "Fernhold", "Wethercote", "Ashford", "Kilnby"]
TERRAINS = ['river floodplain', 'river terrace', 'clay vale', 'lowland loam', 'sandy ground', 'chalk down', 'hills', 'upland pasture',
            'moor', 'fen', 'coast', 'saltmarsh']
IS = ["wet", "dry", "sheltered", "exposed", "remote", "at a crossroads", "by the sea", "in the hills", "on an island"]
LIVINGS = ['fisher', 'salter', 'farmer', 'herder', 'hunter', 'smith', 'miller', 'builder', 'woodsman', 'basket maker',
           'cord and nets', 'trader', 'cottager']
FORMS = ("couple_children", "couple_old", "widow_alone", "widower_children", "three_generations", "stem", "single_man", "siblings")
CUSTOMS = ["At midsummer every household brings a loaf to the green and the heads eat together.",
           "A stranger who asks at the door is given a night's bed and one meal, and asked nothing until morning.",
           "No one fishes the river on the day after a death in the village.",
           "The first lamb of the year is the eldest's to name, and to eat or keep as they choose.",
           "A debt not paid by the first frost is forgiven, and the debtor owes a day's work instead."]


def lines_of(seed):
    from cybertron2.landgen import keyed, write as W
    s = list(W.SURNAMES)
    keyed.rng(seed, "lines").shuffle(s)
    return s


def statement(i):
    r = random.Random(7000 + i)
    seed = 200 + i
    gen = {"seed": seed}
    conf = r.choice(CONFS + [None, None])
    if conf:
        gen["configuration"] = conf
    n = r.choice([2, 3, 3, 4, 4, 5, 6, 7])
    gen["settlements"] = n
    lo = r.choice([1, 1, 2, 2, 3, 4])
    gen["households"] = [lo, lo + r.choice([0, 1, 2, 3])]
    for k, vals, p in (("spacing_km", [11, 13, 15, 20], 0.4), ("temperature_c", [4.5, 6.0, 9.0, 12.0, 14.0], 0.5),
                       ("rain_mm", [450, 650, 900, 1300, 1800], 0.5), ("relief_m", [30, 100, 220, 380], 0.4),
                       ("settled", ["frontier", "settled", "long settled", 0.05, 0.5], 0.6), ("wind", ["west", "east", "north", "south"], 0.3),
                       ("ore_belt", [0.82, 0.74, 0.66], 0.5), ("wild_shore", [True, False], 0.3),
                       ("capacity", [[0.4, 0.5], [0.6, 0.7], [0.85, 0.95]], 0.4), ("household_size", [3, 5, 7], 0.3),
                       ("sea_level", [0.0, 15.0, 40.0], 0.2)):
        if r.random() < p:
            gen[k] = r.choice(vals)
    places, features = {}, []
    names = r.sample(NAMES, k=min(len(NAMES), r.randint(1, n)))
    for j, nm in enumerate(names):
        pin = {}
        kinds = r.sample(["on", "is", "has", "soil", "terrain", "resources", "short_of", "plenty_of", "land", "households",
                          "food_share", "fish", "livelihoods", "vacant", "days_out", "lake", "wild"], k=r.randint(1, 4))
        if "wild" in kinds and r.random() < 0.5:
            pin = {"kind": "wild", "terrain": r.choice(["hills", "moor", "fen", "rock"])}
            if r.random() < 0.5:
                pin["resources"] = ["copper"]
            places[nm] = pin
            continue
        if "vacant" in kinds and r.random() < 0.5:
            pin = {"vacant": True, "room": r.choice([1, 2, 3]), "land": r.choice(["open", "wood", "waste", "rock"])}
            places[nm] = pin
            continue
        for k in kinds:
            if k == "on":
                pin["on"] = r.choice(["river", "big river", "sea", "lake"])
            elif k == "is":
                pin["is"] = r.sample(IS, k=r.choice([1, 1, 2]))
            elif k == "has":
                pin["has"] = r.sample(["ford", "mill site", "brine spring"], k=r.choice([1, 1, 2, 3]))
            elif k == "soil":
                pin["soil"] = r.choice(["rich", "fair", "poor"])
            elif k == "terrain":
                pin["terrain"] = r.choice(TERRAINS)
            elif k == "resources":
                pin["resources"] = r.sample(["copper", "stone"], k=r.choice([1, 2]))
            elif k in ("short_of", "plenty_of"):
                pin[k] = [r.choice(["food", "wood"])]
            elif k == "land":
                pin["land"] = r.choice(["land-pressed", "land-rich"])
            elif k == "households":
                pin["households"] = r.choice([1, 2, 4, 6])
            elif k == "food_share":
                pin["food_share"] = r.choice([0.5, 0.8, 1.0, 1.3])
            elif k == "fish":
                pin["fish"] = True
            elif k == "livelihoods":
                pin["livelihoods"] = r.sample(LIVINGS, k=r.choice([1, 2]))
            elif k == "days_out" and j > 0:
                pin["days_out"] = {"from": names[0], "days": r.choice([1, 2, 3])}
            elif k == "lake":
                pin["on"] = "lake"
                features.append({"kind": "lake", "area_km2": r.choice([0.8, 2.0, 6.0]), "near": nm})
        if any(f.get("near") == nm for f in features):
            pin["on"] = "lake"
        if "short_of" in pin and "plenty_of" in pin and pin["short_of"] == pin["plenty_of"]:
            pin["plenty_of"] = ["wood" if pin["short_of"] == ["food"] else "food"]
        places[nm] = pin
    if places:
        gen["places"] = places
    if features:
        gen["features"] = features
    spec = {"generate": gen, "agents": {}, "days": 32, "calendar": {"season_days": 8}, "climate": {"era": "steady"},
            "packs": ["wild", "water"]}
    pop = {}
    if r.random() < 0.6:
        if r.random() < 0.5:
            fs = r.sample(FORMS, k=r.randint(1, 4))
            pop["forms"] = {f: round(1.0 / len(fs), 3) for f in fs}
        else:
            pop["forms"] = {f: r.choice([1, 2]) for f in r.sample(FORMS, k=r.randint(1, 3))} | {"couple_children": 0.7, "three_generations": 0.3}
    if r.random() < 0.3:
        pop["size"] = r.choice([[2, 4], [3, 7], [5, 10]])
    if r.random() < 0.3:
        pop["span"] = r.choice([40, 120, 200])
    if pop:
        spec["population"] = pop
    first = lines_of(seed)[:r.choice([0, 0, 1, 2, 4])]
    if first:
        spec["skills"] = {"households": {h: {"livelihoods": r.sample(LIVINGS, k=r.choice([1, 1, 2]))} for h in first}}
    m = {}
    if r.random() < 0.15:
        m["lines"] = False
    if r.random() < 0.15:
        m["ways"] = False
    if r.random() < 0.2:
        m["lore"] = r.choice([False, {"sowing": False}])
    if r.random() < 0.4:
        cs = r.sample(CUSTOMS, k=r.choice([1, 2]))
        lines = lines_of(seed)[:3]
        m["customs"] = [{"text": c, **({"households": [r.choice(lines)]} if r.random() < 0.4 else {}), "fixed": True} for c in cs]
    if m:
        gen["minds"] = m
    return spec


def node_of(w, name):
    return next((k for k, v in (w.get("nodes") or {}).items() if v.get("name") == name), None)


def check_pins(spec, w, r):
    """Each pin against the world: [place, pin, value, honoured (True/False/None), evidence]."""
    out = []
    nodes = w.get("nodes") or {}
    b = w.get("buildings") or {}
    pmap = {pid: nid for nid, n in nodes.items() for pid in (n.get("parcels") or {})}
    hh_at = {}
    for x in b.values():
        if x.get("household") and x.get("parcel") in pmap:
            hh_at.setdefault(pmap[x["parcel"]], set()).add(x["household"])
    drew = (r.get("living") or {}).get("drew") or {}
    aff = (r.get("living") or {}).get("affords") or {}
    lv_of = {}
    for n, a in (w.get("agents") or {}).items():
        if a.get("role") == "head":
            lv_of[a.get("household")] = a.get("livelihoods") or []
    gen = spec["generate"]
    for nm, pin in (gen.get("places") or {}).items():
        nid = node_of(w, nm)
        if nid is None:
            out.append([nm, "placed", True, False, "no node of that name"])
            continue
        ps = list(nodes[nid]["parcels"].values())
        here = sorted(hh_at.get(nid, ()))
        livs_here = sorted({lv for h in here for lv in lv_of.get(h, [])[:1]})
        covers = Counter(p["cover"] for p in ps)
        rivers = Counter((p.get("land") or {}).get("river") for p in ps)
        sea_km = min(float((p.get("land") or {}).get("sea_km", 99)) for p in ps)
        terr = Counter(p.get("terrain") for p in ps)
        for k, v in pin.items():
            ok, ev = None, ""
            if k == "kind" and v == "wild":
                ok, ev = nodes[nid].get("kind", "?") != "village" and not here, f"households {here}"
            elif k == "vacant":
                ok, ev = not here, f"households {here}"
            elif k == "households":
                ok, ev = len(here) == int(v), f"{len(here)}: {here}"
            elif k == "on":
                if v in ("river", "big river"):
                    ok, ev = any(x in ("river", "large", "medium", "big river") for x in rivers) or (v == "river" and "brook" in rivers), dict(rivers)
                elif v == "sea":
                    ok, ev = sea_km <= 2.0, f"sea_km {sea_km}"
                elif v == "lake":
                    ok, ev = None, f"water parcels {covers.get('water', 0)}; " + str([(p.get('land') or {}).get('lake') for p in ps if p['cover'] == 'water'])
            elif k == "has":
                bits = []
                for h in v:
                    if h == "brine spring":
                        bits.append(("brine", any(p.get("spring") == "brine" for p in ps)))
                    elif h == "mill site":
                        bits.append(("mill in affords", "miller" in (aff.get(nid) or [])))
                        bits.append(("miller drawn here", "miller" in livs_here))
                    elif h == "ford":
                        f = any(lm == "ford" for rd in w.get("roads") or [] if nid in rd[:2]
                                for st in (rd[3].get("stretches") or {}).values() for lm in st.get("landmarks", []))
                        bits.append(("ford on a road here", f))
                ok, ev = all(x[1] for x in bits if x[0] != "miller drawn here"), bits
            elif k == "resources":
                bits = []
                for x in v:
                    if x == "copper":
                        bits.append(("seam here", any("seam" in (p.get("state") or {}) for p in ps)))
                    else:
                        bits.append(("rock here", covers.get("rock", 0) > 0))
                ok, ev = all(x[1] for x in bits), bits
            elif k == "terrain":
                ok, ev = terr.most_common(1)[0][0] == v if terr else False, dict(terr)
            elif k == "fish":
                ok, ev = covers.get("water", 0) > 0 or sea_km <= 2.0, f"water {covers.get('water', 0)}, sea_km {sea_km}"
            elif k == "livelihoods":
                ok, ev = any(lv in livs_here for lv in v), f"drawn here {livs_here}; affords {aff.get(nid)}"
            elif k == "food_share":
                ok, ev = None, (r.get("targets") or {}).get(nm)
            elif k == "is":
                ok, ev = None, f"terrain {dict(terr)}, sea_km {sea_km}, rivers {dict(rivers)}"
            elif k == "soil":
                fert = [float((p.get("land") or {}).get("base_fertility", 0)) for p in ps if p["cover"] == "field"]
                ok, ev = None, f"field fertility {[round(x, 2) for x in fert]}"
            else:
                ev = "not checked"
            out.append([nm, k, v, ok, ev if isinstance(ev, str) else json.dumps(ev, default=str)[:300]])
    for h, p in ((spec.get("skills") or {}).get("households") or {}).items():
        got = lv_of.get(h)
        out.append([h, "stated livelihoods", p["livelihoods"], None if got is None else got[:len(p["livelihoods"])] == p["livelihoods"],
                    f"head has {got}" if got is not None else "no such household in the world"])
    m = gen.get("minds") or {}
    for c in m.get("customs") or []:
        holders = [n for n, a in (w.get("agents") or {}).items() if any(x.get("tag") == "custom" and c["text"][:40] in x["text"] for x in a.get("kept") or [])]
        out.append(["minds", "custom", c["text"][:40], bool(holders) or bool(m.get("lines") is False), f"{len(holders)} hold it"])
    return out


def one(i):
    from sweep import summary
    path = os.path.join(OUT, f"p{i:03d}.json")
    if os.path.exists(path):
        return path
    spec = statement(i)
    rec = {"i": i, "spec": spec, "conf": spec["generate"].get("configuration") or "(none)", "seed": spec["generate"]["seed"]}
    t0 = time.time()
    try:
        from cybertron2.landgen import write as W
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            w, c, r = W.generate(copy.deepcopy(spec), None, people=True)
        rec["t_build"] = round(time.time() - t0, 1)
        rec.update(summary(rec["conf"], rec["seed"], w, r))
        rec["pins"] = check_pins(spec, w, r)
        rec["affords"] = (r.get("living") or {}).get("affords")
        rec["targets"] = r.get("targets")
    except Exception as e:
        rec["error"] = f"{type(e).__name__}: {e}"[:1200]
        rec["error_kind"] = type(e).__name__
        rec["trace"] = traceback.format_exc()[-2500:]
        json.dump(rec, open(path, "w"), default=str)
        return path
    try:
        from cybertron2.engine.world import World
        full = {**{k: v for k, v in spec.items() if k not in ("generate",)}, **w}
        t1 = time.time()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            built = World(copy.deepcopy(full))
        rec["t_load"] = round(time.time() - t1, 1)
        rec["load_people"] = len(built.s["people"])
    except Exception as e:
        rec["load_error"] = f"{type(e).__name__}: {e}"[:800]
        rec["load_trace"] = traceback.format_exc()[-2500:]
        json.dump(rec, open(path, "w"), default=str)
        return path
    try:
        import tempfile, yaml
        from cybertron2.engine import run as R
        t2 = time.time()
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "w.yaml")
            yaml.safe_dump({**full, "bot_travel": False}, open(p, "w"), sort_keys=False, allow_unicode=True)
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                R.run(p, os.path.join(d, "out"), days=2, bots=True, workers=1)
            sp = os.path.join(d, "out", "state.json")
            if os.path.exists(sp):
                pp = json.load(open(sp)).get("people") or {}
                rec["run_dead"] = [(n, x.get("cause")) for n, x in pp.items() if not x.get("alive", True)]
        rec["t_run"] = round(time.time() - t2, 1)
    except Exception as e:
        rec["run_error"] = f"{type(e).__name__}: {e}"[:800]
        rec["run_trace"] = traceback.format_exc()[-2500:]
    json.dump(rec, open(path, "w"), default=str)
    return path


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    idx = [int(a) for a in sys.argv[1:]] or list(range(100))
    with ProcessPoolExecutor(4) as ex:
        for p in ex.map(one, idx):
            print(p, flush=True)
