"""Build ~100 generated worlds (every named configuration at six seeds), load each into the engine, run two bot days, and keep a
summary of each: refusals, checks, the society's rounds and gaps, the people, what they know, and any error."""
import contextlib, copy, io, json, os, sys, tempfile, time, traceback
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

ROOT = "/home/user/Cybertron2"
OUT = "/tmp/claude-0/s/621884077516/scratchpad/sweep/out"
sys.path.insert(0, ROOT)


def summary(conf, seed, w, r):
    ag = w.get("agents") or {}
    stages = Counter(a.get("stage") for a in ag.values())
    hh = Counter(a.get("household") for a in ag.values())
    grown = [n for n, a in ag.items() if a.get("stage") in ("youth", "adult", "elder")]
    heads = Counter(a.get("household") for a in ag.values() if a.get("role") == "head")
    adults_by_hh = Counter(a.get("household") for a in ag.values() if a.get("stage") in ("adult", "elder"))
    living = r.get("living") or {}
    checks = {k: {"ok": v.get("ok"), "kind": v.get("kind"), "detail": json.dumps(v.get("detail"), default=str)[:600]}
              for k, v in (r.get("checks") or {}).items()}
    nodes = w.get("nodes") or {}
    b = w.get("buildings") or {}
    return {
        "conf": conf, "seed": seed, "refused": r.get("refused"),
        "checks": checks,
        "drew": living.get("drew"), "rounds": len(living.get("rounds") or []), "kept_round": living.get("kept_round"),
        "barred": [x.get("barred") for x in living.get("rounds") or [] if x.get("barred")],
        "gaps": (living.get("gaps") or [])[:40], "n_gaps": len(living.get("gaps") or []),
        "fill_refused": (living.get("fill") or {}).get("refused"), "fill_skipped": (living.get("fill") or {}).get("skipped"),
        "gate": living.get("gate"),
        "nodes": len(nodes), "villages": sum(1 for n in nodes.values() if any(x.get("household") for x in b.values()
                                                                             if x.get("parcel") in (n.get("parcels") or {}))),
        "unexplored": sum(1 for n in nodes.values() if n.get("unexplored")),
        "roads": len(w.get("roads") or []), "hidden_ends": sum(1 for rd in w.get("roads") or [] for e in rd[3].get("ends", {}).values() if e.get("hidden")),
        "households": len(hh), "people": len(ag), "stages": dict(stages), "hh_sizes": sorted(hh.values()),
        "hh_no_adult": [h for h in hh if not adults_by_hh.get(h)], "hh_heads": {h: heads.get(h, 0) for h in hh if heads.get(h, 0) != 1},
        "grown_no_knows": [n for n in grown if not a_knows(ag[n])], "knows": sum(len(a.get("knows") or {}) for a in ag.values()),
        "kept": sorted(len(ag[n].get("kept") or []) for n in grown), "grown_no_kept": [n for n in grown if not ag[n].get("kept")],
        "ways": sum(len(a.get("ways") or []) for a in ag.values()),
        "bands": dict(Counter(a.get("band") for a in ag.values() if a.get("band"))),
        "livelihood_rows": dict(Counter(lv for v in (living.get("drew") or {}).values() for lv in v)),
        "buildings": dict(Counter(x.get("kind") or x.get("monument") or ("house" if (x.get("fittings") or {}).get("beds") else "other") for x in b.values())),
        "herds": len(w.get("herds") or {}), "claims": len(w.get("claims") or []),
        "no_model": [n for n in grown if not ag[n].get("model")],
        "trade_empty": [n for n in grown if ag[n].get("stage") != "youth" and not ag[n].get("trade")],
        "livelihood_line_empty": [n for n in grown if not ag[n].get("livelihood")],
    }


def a_knows(a):
    return any(isinstance(v, dict) and v.get("level") in ("rough", "capable", "known") or v in ("rough", "capable", "known")
               for v in (a.get("knows") or {}).values())


def one(job):
    conf, seed = job
    path = os.path.join(OUT, f"{conf.replace(' ', '_')}__{seed}.json")
    if os.path.exists(path):
        return path
    spec = {"generate": {"seed": seed, "configuration": conf}, "agents": {}, "days": 32, "calendar": {"season_days": 8},
            "climate": {"era": "steady"}, "packs": ["wild", "water"]}
    rec = {"conf": conf, "seed": seed}
    t0 = time.time()
    try:
        from cybertron2.landgen import write as W
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            w, c, r = W.generate(copy.deepcopy(spec), None, people=True)
        rec["t_build"] = round(time.time() - t0, 1)
        rec.update(summary(conf, seed, w, r))
    except Exception as e:
        rec["error"] = f"{type(e).__name__}: {e}"[:800]
        rec["trace"] = traceback.format_exc()[-2500:]
        json.dump(rec, open(path, "w"), default=str)
        return path
    try:                                                                       # load into the engine
        from cybertron2.engine.world import World
        t1 = time.time()
        full = {**{k: v for k, v in spec.items() if k != "generate"}, **w}
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            built = World(copy.deepcopy(full))
        rec["t_load"] = round(time.time() - t1, 1)
        ppl = built.s["people"]
        rec["load_people"] = len(ppl)
        rec["load_know"] = sum(len(v) for v in built.s["know"].values())
        rec["load_kin"] = sum(len((built.s["mind"].get(n) or {}).get("kin") or {}) for n in ppl)
        rec["load_places"] = sum(len((built.s["mind"].get(n) or {}).get("places") or {}) for n in ppl)
        rec["load_familiar"] = sum(len((built.s["mind"].get(n) or {}).get("familiar") or {}) for n in ppl)
    except Exception as e:
        rec["load_error"] = f"{type(e).__name__}: {e}"[:800]
        rec["load_trace"] = traceback.format_exc()[-2500:]
        json.dump(rec, open(path, "w"), default=str)
        return path
    try:                                                                       # two bot days
        import yaml
        from cybertron2.engine import run as R
        t2 = time.time()
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "w.yaml")
            yaml.safe_dump({**full, "bot_travel": False}, open(p, "w"), sort_keys=False, allow_unicode=True)
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                R.run(p, os.path.join(d, "out"), days=2, bots=True, workers=1)
            st = json.load(open(os.path.join(d, "out", "state.json"))) if os.path.exists(os.path.join(d, "out", "state.json")) else None
            if st:
                pp = st.get("people") or {}
                rec["run_dead"] = [(n, x.get("cause")) for n, x in pp.items() if not x.get("alive", True)]
        rec["t_run"] = round(time.time() - t2, 1)
    except Exception as e:
        rec["run_error"] = f"{type(e).__name__}: {e}"[:800]
        rec["run_trace"] = traceback.format_exc()[-2500:]
    json.dump(rec, open(path, "w"), default=str)
    return path


if __name__ == "__main__":
    confs = [l.strip() for l in open("/tmp/claude-0/s/621884077516/scratchpad/liv18/confs.txt") if l.strip()]
    seeds = [11, 12, 13, 14, 15, 16]
    jobs = [(c, s) for s in seeds for c in confs]
    with ProcessPoolExecutor(4) as ex:
        for p in ex.map(one, jobs):
            print(p, flush=True)
