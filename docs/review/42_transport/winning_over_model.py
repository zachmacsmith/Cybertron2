"""Two small models for proposals/cats_and_dogs.md: winning over a wild animal with food, and nature over generations.
All numbers are first guesses, to see whether the rules can work, not measurements."""
import random, statistics as st

def win(nature, raised, food, seed, fright=0.0, days=64):
    """ease with the place, then with the person who sits by. Returns the day of each step (None: never)."""
    R = random.Random(seed); most = min(1.0, nature + (0.5 if raised else 0.25)); place = man = 0.0; out = [None] * 3
    for d in range(1, days + 1):
        if R.random() < fright: place *= 0.5; man *= 0.5; continue            # a dog, a chase, a stone
        if R.random() < (0.25 + 0.6 * place) * (1.0 if R.random() < food else 0.15):   # finds the food and eats
            place += 0.2 * (1 - place)
            if place > 0.5: man += 0.12 * (most - man)                          # only once at ease here do people sit in sight
        if out[0] is None and place > 0.5: out[0] = d                           # comes most nights
        if out[1] is None and man > 0.25: out[1] = d                            # eats with its person in sight
        if out[2] is None and man > 0.5: out[2] = d                             # can be touched, follows
    return out

def line(start, sd, boldest, choose, wild_sires, years=12, seed=0, n=20, pups=5, h2=0.5):
    """mean nature of the kept pair each year; wild_sires: the share of litters got by a wild male"""
    R = random.Random(seed); wild = [start + R.gauss(0, sd) for _ in range(n)]
    pair = sorted(wild, key=lambda a: -(a + R.gauss(0, sd * .5)))[:2] if boldest else R.sample(wild, 2); out = []
    for _ in range(years):
        mother, sire = pair if R.random() >= wild_sires else (pair[0], R.gauss(start, sd)); L = []
        for _ in range(pups):
            a = (mother + sire) / 2 + R.gauss(0, sd * h2 ** .5); L.append((a, a + R.gauss(0, sd * (1 - h2) ** .5)))
        L.sort(key=lambda x: -x[1]); pair = [x[0] for x in (L[:2] if choose else R.sample(L, 2))]; out.append(sum(pair) / 2)
    return out

if __name__ == "__main__":
    for name, nat, raised in (("wildcat", .25, 0), ("bold wildcat", .45, 0), ("barn cat", .5, 0), ("stray dog, born out", .8, 0), ("lost dog, raised", .8, 1), ("grown wolf", .1, 0)):
        for label, food, fr in (("food every night", 1, 0), ("half the nights", .5, 0), ("every night, a fright 1 in 10", 1, .1)):
            Q = [win(nat, raised, food, s, fr) for s in range(500)]
            f = lambda i: (lambda v: f"{st.median(v):.0f} ({len(v)/5:.0f}%)" if v else "never")([q[i] for q in Q if q[i]])
            print(f"{name:20} {label:30} comes {f(0):10} eats near {f(1):10} touched {f(2)}")
    for name, start, sd in (("wolf", .10, .15), ("wildcat", .25, .15)):
        for lab, b, c, w in (("any pair, gentlest kept, shut in", 0, 1, 0), ("boldest come, gentlest kept, shut in", 1, 1, 0), ("the same, loose: half by wild males", 1, 1, .5), ("boldest come, no choosing", 1, 0, 0), ("no choosing, loose", 1, 0, .5)):
            Q = [line(start, sd, b, c, w, seed=s) for s in range(1500)]
            print(f"{name:8} {lab:38} after 1, 3, 6, 10 years", [round(st.mean(q[i] for q in Q), 2) for i in (0, 2, 5, 9)])
