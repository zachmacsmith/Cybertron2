import sys, json, yaml, collections
sys.path.insert(0, "/tmp/claude-0/s/621884077516/scratchpad/schema")
TABLES = {"nodes", "parcels", "roads", "buildings", "herds", "agents", "households", "lines", "areas", "waters", "relations",
          "knows", "aware_of", "fittings", "stock", "holdings", "rooms", "goods", "children", "institutions", "things"}
def walk(v, p, out):
    if isinstance(v, dict):
        for k, x in v.items():
            q = p + "." + ("*" if p.split(".")[-1] in TABLES else str(k))
            out.add(q); walk(x, q, out)
    elif isinstance(v, list):
        for x in v: walk(x, p + "[]", out)
W = set()
for f in sys.argv[2:]:
    walk(yaml.safe_load(open(f)), "w", W)
R = set(json.load(open(sys.argv[1])))
def top(p): return p.split(".")[1] if p.count(".") else p
print("written", len(W), "read", len(R & W), "written not read", len(W - R), "read not written", len(R - W))
c = collections.Counter(top(p) for p in W - R)
print("written-not-read by top:", c.most_common())
for p in sorted(W - R):
    if p.count(".") <= 4: print("  W-R", p)
