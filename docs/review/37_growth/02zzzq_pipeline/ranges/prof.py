import cProfile, pstats, sys, io, contextlib, copy, time, os
sys.path.insert(0, "/home/user/Cybertron2")
os.environ.setdefault("PYTHONHASHSEED", "0")
from cybertron2.landgen import write as W
conf = sys.argv[1]; seed = int(sys.argv[2])
spec = {"generate": {"seed": seed, "configuration": conf}, "agents": {}, "days": 32, "calendar": {"season_days": 8},
        "climate": {"era": "steady"}, "packs": ["wild", "water"]}
pr = cProfile.Profile(); t = time.time()
pr.enable()
with contextlib.redirect_stdout(io.StringIO()):
    w, c, r = W.generate(copy.deepcopy(spec), None, people=True)
pr.disable()
print("wall", round(time.time()-t, 1), "people", len(w.get("agents") or {}))
pr.dump_stats(sys.argv[3])
