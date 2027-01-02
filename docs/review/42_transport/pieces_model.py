"""Pieces of one craft found by different people: does sharing matter, or only luck and numbers? First guesses, for new_ideas.md.
A craft has k pieces. Each person's work brings them near some pieces (rate `near` a day) and hardly the rest (`far`). A craft is
found when one living person holds every piece. Ways of sharing: none; chance talk (now and then a piece passes to someone met);
asking (the one who holds most asks for what they lack, a day for each piece got); steering too (people are sent to the missing one)."""
import random, statistics as st

def run(seed, way, n=20, k=4, near=.02, far=.0005, life=48, days=400, talk=.05, alike=False, heirs=True):
    R = random.Random(seed); job = [0 if alike else R.randrange(k) for _ in range(n)]; has = [set() for _ in range(n)]
    dies = [R.randrange(1, life) for _ in range(n)]; peak = 0
    for d in range(1, days + 1):
        held = set().union(*has)
        for i in range(n):
            for p in range(k):
                j = job[i]
                if way == "steer" and held and len(held) < k and i % 5 == 0: j = min(set(range(k)) - held)     # one in five sent to what is missing
                if p not in has[i] and R.random() < (near if j == p else far): has[i].add(p)
        if way == "talk":
            for i in range(n):
                if has[i] and R.random() < talk: has[R.randrange(n)].add(R.choice(sorted(has[i])))
        if way in ("ask", "steer"):
            b = max(range(n), key=lambda i: len(has[i])); miss = [p for p in range(k) if p not in has[b] and any(p in h for h in has)]
            if miss and R.random() < .5: has[b].add(R.choice(miss))
        if any(len(h) == k for h in has): return d
        for i in range(n):
            if d >= dies[i]:                                                # dies; a child takes the work, and what was passed on
                keep = has[i] if (heirs and R.random() < .5) else set(); has[i] = set(keep); dies[i] = d + life
                job[i] = job[i] if R.random() < .7 else (0 if alike else R.randrange(k))
    return None

def show(lab, **a):
    o = []
    for way in ("none", "talk", "ask", "steer"):
        Q = [run(s, way, **a) for s in range(300)]; g = [q if q else 401 for q in Q]; m = st.median(g)
        o.append(f"{way}: {'over 400' if m > 400 else int(m)} ({sum(q is not None and q <= 100 for q in Q)/3:.0f}% by day 100)")
    print(f"{lab:38}", " | ".join(o))

if __name__ == "__main__":
    show("20 people, different work"); show("60 people, different work", n=60); show("20 people, all the same work", alike=True)
    show("20, nothing passed to children", heirs=False); show("20 people, 2 pieces", k=2); show("20 people, 7 pieces", k=7)
