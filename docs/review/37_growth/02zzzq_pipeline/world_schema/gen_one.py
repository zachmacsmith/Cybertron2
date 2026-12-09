import sys, io, contextlib, copy, yaml
sys.path.insert(0, "/home/user/Cybertron2")
from cybertron2.landgen import write as W
spec = {"generate": {"seed": 12, "configuration": sys.argv[1]}, "agents": {}, "days": 32,
        "calendar": {"season_days": 8}, "climate": {"era": "steady"}, "packs": ["wild", "water"]}
with contextlib.redirect_stdout(io.StringIO()):
    world, cells, rep = W.generate(copy.deepcopy(spec), None, people=True)
full = {**{k: v for k, v in spec.items() if k != "generate"}, **world}
yaml.safe_dump(full, open(sys.argv[2], "w"), sort_keys=False, allow_unicode=True)
print("ok")
