"""A craft's ideas and pieces as declared rows, run through the lives of a village: proposals/new_ideas.md, "The mechanism". All numbers are
first guesses. A node: needs (all held, or nothing), triggers (what may bring it, chance each time, how repeats count), helps (x chance).
Repeat shapes: same (each time alike), grows (long at it: from a third to three times over 20), fades (half as much each time)."""
import random, statistics as st
ROWS = {
  "goal: copper out of stone": {"needs": [], "on": {"mine": (.004, "grows"), "fire with green stone": (.15, "fades"), "see copper thing": (.03, "fades")}, "helps": {"stone: holds metal": 3}},
  "stone: holds metal": {"needs": [], "on": {"mine": (.015, "grows"), "fire with green stone": (.3, "fades")}, "helps": {"goal: copper out of stone": 3}},
  "fuel: charcoal is hotter": {"needs": [], "on": {"burn charcoal": (.03, "grows"), "experiment": (.15, "fades")}, "helps": {"goal: copper out of stone": 3}},
  "air: blowing whitens fire": {"needs": [], "on": {"tend oven": (.01, "grows"), "experiment": (.15, "fades")}, "helps": {"goal: copper out of stone": 3, "fuel: charcoal is hotter": 1.5}},
  "knack: when to draw it": {"needs": ["goal: copper out of stone", "stone: holds metal", "fuel: charcoal is hotter", "air: blowing whitens fire"], "on": {"experiment": (.25, "same")}, "helps": {}},
}
WORK = {"miner": {"mine": .6, "fire with green stone": .004}, "burner": {"burn charcoal": .4}, "baker": {"tend oven": .6}, "farmer": {}}
def factor(shape, k): return 1.0 if shape == "same" else .5 ** k if shape == "fades" else min(3.0, 1/3 + k * (8/3) / 20)
def run(seed, share, n=20, days=400, life=48, shape=None, seeded=None, dial=1.0, effort=.15, crew=("miner", "burner", "baker")):
    R = random.Random(seed); job = [crew[i] if i < len(crew) else "farmer" for i in range(n)]; has = [set() for _ in range(n)]; cnt = {}; when = {}
    if seeded: has[n - 1].add(seeded)
    dies = [R.randrange(8, life) for _ in range(n)]; C = list(ROWS)
    for d in range(1, days + 1):
        for i in range(n):
            ev = [e for e, p in WORK[job[i]].items() if R.random() < p]
            if C[0] in has[i] and R.random() < effort: ev.append("experiment")                # only one with the aim sets out to try
            for c, row in ROWS.items():
                if c in has[i] or any(x not in has[i] for x in row["needs"]): continue
                for e in ev:
                    if e not in row["on"]: continue
                    p, sh = row["on"][e]; k = cnt.get((i, c, e), 0); cnt[i, c, e] = k + 1
                    x = 1.0
                    for h, v in row["helps"].items(): x *= v if h in has[i] else 1
                    if R.random() < min(.9, dial * p * factor(shape or sh, k) * min(x, 5)): has[i].add(c); when.setdefault(c, d); break
        if share:
            for i in range(n):
                if has[i] and R.random() < share: has[R.randrange(n)].add(R.choice([c for c in has[i]]))
        if any(len(h) == len(C) for h in has): return d, when
        for i in range(n):
            if d >= dies[i]:
                has[i] = {c for c in has[i] if R.random() < .5}; dies[i] = d + life
                for k in [k for k in cnt if k[0] == i]: del cnt[k]
    return None, when
def show(lab, N=300, **a):
    Q = [run(s, **a) for s in range(N)]; f = lambda t: f"{100*sum(q[0] is not None and q[0] <= t for q in Q)/N:.0f}%"
    first = {c.split(':')[0]: f"{100*sum(w.get(c, 999) <= 100 for _, w in Q)/N:.0f}%" for c in ROWS}
    g = list(ROWS)[0]; o = [w for _, w in Q if g in w]; before = 100 * sum(all(w.get(c, 999) > w[g] for c in list(ROWS)[1:4]) for w in o) / max(1, len(o))
    print(f"{lab:46} smelting by day 100 {f(100):4} 200 {f(200):4} 400 {f(400):4} | found by day 100: {first} | aim came before any piece {before:.0f}%")
if __name__ == "__main__":
    show("nobody tells", share=0); show("some telling (one in ten a day)", share=.1); show("much telling (a third a day)", share=.33)
    show("some telling, all told the aim alone at first", share=.1, seeded=list(ROWS)[0])
    for s in ("same", "grows", "fades"): show(f"some telling, every repeat: {s}", share=.1, shape=s)
    show("some telling, chances halved", share=.1, dial=.5); show("some telling, chances doubled", share=.1, dial=2)
    show("some telling, no baker", share=.1, crew=("miner", "burner"))
