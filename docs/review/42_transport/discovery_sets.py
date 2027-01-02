"""Smelting again (see discovery_rows.py), asking three things for proposals/new_ideas.md. First guesses throughout.
1 How the aim arrives: only by its own triggers; much likelier the more pieces one holds ("dawns"); or given at once with the last piece.
2 Needs as all-of with an any-of inside: the draught from bellows, or from a windy hill.
3 Many triggers or few, with the SAME total chance shared out between them."""
import random
from multiprocessing import Pool
P = ["stone", "fuel", "air"]; DAWN = {1: .003, 2: .02, 3: .2}                         # chance a day that the aim comes by itself, by pieces held
NARROW = {"stone": {"miner": .012}, "fuel": {"burner": .012}, "air": {"baker": .012}, "wind": {"herder": .006}}
WIDE = {"stone": {"miner": .006, "builder": .003, "baker": .002, "herder": .001}, "fuel": {"burner": .006, "baker": .003, "miner": .002, "builder": .001},
        "air": {"baker": .006, "burner": .003, "builder": .002, "herder": .001}, "wind": {"herder": .003, "burner": .002, "builder": .001}}
ALL = ["miner", "burner", "baker", "builder", "herder"]
def run(seed, aim="dawns", either=False, rows=NARROW, crew=ALL, share=.1, n=20, days=400, life=48, tries=.006):
    R = random.Random(seed); job = [crew[i] if i < len(crew) else "farmer" for i in range(n)]; has = [set() for _ in range(n)]
    dies = [R.randrange(8, life) for _ in range(n)]; full = None
    def whole(h): return {"stone", "fuel"} <= h and ("air" in h or (either and "wind" in h))
    for d in range(1, days + 1):
        for i in range(n):
            h = has[i]; k = ("stone" in h) + ("fuel" in h) + ("air" in h or (either and "wind" in h))
            for c in P + (["wind"] if either else []):
                p = rows[c].get(job[i], 0) + (tries if "aim" in h else 0)                       # with the aim one goes looking
                if c not in h and R.random() < p * (3 if "aim" in h else 1): h.add(c); break
            if "aim" not in h:
                p = .004 if job[i] == "miner" else .0002
                if aim == "dawns" and k: p = max(p, DAWN[k])
                if (aim == "given" and k == 3) or R.random() < p: h.add("aim")
            if whole(h) and full is None: full = d
            if whole(h) and "aim" in h and R.random() < .04: return d, full                     # the knack, by trying
            if h and R.random() < share: has[R.randrange(n)].add(R.choice(sorted(h)))
        for i in range(n):
            if d >= dies[i]: has[i] = {c for c in sorted(has[i]) if R.random() < .5}; dies[i] = d + life
    return None, full
def one(a):
    lab, kw = a; N = 400; Q = [run(s, **kw) for s in range(N)]; f = lambda t: f"{100*sum(q[0] is not None and q[0] <= t for q in Q)/N:.0f}%"
    return f"{lab:52} by day 100 {f(100):4} 200 {f(200):4} 400 {f(400):4}"
few = ["miner", "burner", "herder"]
J = [("aim only by its own triggers", dict(aim="own")), ("aim dawns, likelier with each piece", dict()), ("aim given with the last piece", dict(aim="given")),
     ("draught by bellows or a windy hill", dict(either=True)), ("few triggers, all five trades", dict()), ("many triggers, same total, all five trades", dict(rows=WIDE)),
     ("few triggers, no baker or builder", dict(crew=few)), ("many triggers, same total, no baker or builder", dict(rows=WIDE, crew=few)),
     ("no baker or builder, bellows or hill, few triggers", dict(crew=few, either=True))]
if __name__ == "__main__":
    with Pool(4) as p:
        for l in p.imap(one, J): print(l, flush=True)
