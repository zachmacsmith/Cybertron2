"""Can a society that starts with only the basic crafts reach every other one? For each craft that is not basic: the fewest other
non-basic crafts that must be known first (through its inputs, tools, place and fittings), and what those are. Run from the repo root.
Goods that come straight from basic work on the land are given below (RAW); trade is left out, so this is a society alone."""
import sys; sys.path.insert(0, ".")
import cybertron2.engine.world  # noqa: F401 (fills the tables)
from cybertron2.engine.data import TECHNIQUES as T, FITTINGS as F
RAW = {"timber", "firewood", "stone", "withies", "hide", "bone", "antler", "meat", "tallow", "fish", "grain", "flax", "straw", "acorns",
       "salt", "cord", "dung", "green grain", "green rye", "green beans", "green crop", "hay"}     # salt: pans by the sea; cord: twisted bast
MADE = {"retting flax": "retted flax", "smoking fish": "smoked fish", "drying fish": "dried fish"}
ALSO = {"plough": ["wooden plough"], "boil salt": [], "gill net": ["gill nets"], "trap in water": ["wicker trap"], "cheese": ["milk"]}
nb = [t for t, d in T.items() if not d.get("basic") and d["verb"] != "modifier"]
def makers(item): return ["milk"] if item == "milk" else [t for t, d in T.items() if isinstance(d.get("gives"), dict) and (item in d["gives"] or any(MADE.get(g) == item for g in d["gives"]))]
def fitting(f): return [t for t in T if t == f and T[t]["verb"] == "build"]
def closure(t, seen=()):
    """the non-basic crafts t stands on, the smallest set found (greedy by size)"""
    if t in seen: return None
    d, out = T[t], set()
    def add(opts):
        best = None
        for o in opts:
            c = closure(o, seen + (t,))
            if c is not None:
                c = c | ({o} if not T[o].get("basic") else set())
                if best is None or len(c) < len(best): best = c
        return best
    for i in (d.get("inputs") or {}):
        alts = list(d["inputs"][i]) if isinstance(d["inputs"][i], dict) else [i]
        if any(a in RAW for a in alts): continue
        if "copper ore" in alts: b = add(["mine"])
        else: b = add([m for a in alts for m in makers(a)])
        if b is None: return None
        out |= b
    row = F.get(t) or {}
    for i in (row.get("materials") or {}):
        if i in RAW: continue
        b = add(makers(i))
        if b is None: return None
        out |= b
    for f in [row["needs"]] if row.get("needs") else []:
        b = add(fitting(f)); out |= b or set()
        if b is None: return None
    fs = (d.get("at") or {}).get("fittings")
    if fs:
        b = add([x for f in fs for x in fitting(f)])
        if b is None: return None
        out |= b
    for x in ALSO.get(t, []):
        b = add([x])
        if b is None: return None
        out |= b
    return out
if __name__ == "__main__":
    R = {t: closure(t) for t in nb}
    print(len([t for t in T if T[t]["verb"] != "modifier"]), "crafts and works;", len(nb), "not basic;", sum(v is None for v in R.values()), "cannot be reached:", [t for t, v in R.items() if v is None])
    for n in range(0, 12):
        x = [(t, sorted(v)) for t, v in R.items() if v is not None and len(v) == n]
        if x: print(n, "first:", "; ".join(t + (f" ({', '.join(v)})" if v else "") for t, v in x))
    for t, d in T.items():                                   # basic in name, standing on what is not
        if d.get("basic") and d["verb"] != "modifier":
            c = closure(t)
            if c is None or c: print("basic but needs:", t, sorted(c) if c else c)
