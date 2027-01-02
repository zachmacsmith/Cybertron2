"""proposals/cats_and_dogs.md: catching a grown wild animal with food in an open pen, and keeping it. First guesses, to see whether
the rules can work. Same steps as winning_over_model.py: ease with a place, then with a person, up to nature + 0.25 for one raised wild."""
import random, statistics as st

def catch(seed, mean, sd=.15, n=8, feed_first=True, shy=1.0, limit=32):
    """bait in a pen with its gate open; someone drops the gate by a cord. Returns (day caught or None, its nature)"""
    R = random.Random(seed); pool = [max(0, R.gauss(mean, sd)) for _ in range(n)]
    who = max(pool, key=lambda a: a + R.gauss(0, sd * .5)); place = 0.0        # the boldest finds the food first
    for d in range(1, limit + 1):
        if R.random() < 0.25 + 0.6 * place: place += 0.2 * (1 - place)         # eats near or at the gate
        inside = max(0, place - 0.35 * shy * (1 - who))                       # goes right in only once at ease there
        if (not feed_first or place > 0.6) and R.random() < inside:
            if R.random() < 0.7: return d, who                                 # the gate falls in time
            place *= 0.3                                                       # missed: it has learned the gate
    return None, who

def keep(seed, nature, good=True, days=64):
    """shut in and fed each day by one person. good: a strong pen with a dark corner to hide in, nobody staring"""
    R = random.Random(seed); calm = man = 0.0; most = min(1, nature + .25); out = {}
    for d in range(1, days + 1):
        if R.random() < (0.02 if good else 0.10) * (1 - calm): out["lost"] = d; break   # digs out, climbs, or hurts itself
        calm += (0.06 if good else 0.03) * (1 - calm)
        if calm > 0.4: man += 0.08 * (most - man)
        if calm > 0.3: out.setdefault("eats", d)
        if calm > 0.6: out.setdefault("breeds", d)
        if man > 0.25: out.setdefault("near", d)
        if man > 0.5: out.setdefault("touched", d)
    return out

if __name__ == "__main__":
    N = 2000
    for name, mean in (("wolf", .10), ("wildcat", .25), ("stray dog", .8)):
        for lab, ff in (("fed there first", True), ("gate dropped at the first chance", False)):
            Q = [catch(s, mean, feed_first=ff) for s in range(N)]; got = [q for q in Q if q[0]]
            print(f"{name:10} {lab:34} caught {100*len(got)/N:.0f}% in 32 days, median day {st.median(q[0] for q in got):.0f}, mean nature {st.mean(q[1] for q in got):.2f}")
        C = [catch(s, mean) for s in range(N)]; C = [c for c in C if c[0]]
        for lab, good in (("good pen", True), ("poor pen", False)):
            K = [keep(s, c[1], good) for s, c in enumerate(C)]
            f = lambda k: (lambda v: f"{st.median(v):.0f} ({100*len(v)/len(K):.0f}%)" if v else "never")([x[k] for x in K if k in x])
            print(f"    {lab}: eats {f('eats')}  eats with you there {f('near')}  could breed {f('breeds')}  touched {f('touched')}  lost {f('lost')}")
    print("one animal alone about, not the boldest of eight:")
    for name, mean in (("lone wolf", .10), ("wildcat", .25)):
        C = [c for c in (catch(s, mean, n=1) for s in range(N)) if c[0]]; K = [keep(s, c[1], True) for s, c in enumerate(C)]
        print(f"{name:10} caught {100*len(C)/N:.0f}%, median day {st.median(c[0] for c in C):.0f}, nature {st.mean(c[1] for c in C):.2f}; in a good pen: " + ", ".join(f"{k} {100*sum(k in x for x in K)/len(K):.0f}%" for k in ("near", "breeds", "touched", "lost")))
