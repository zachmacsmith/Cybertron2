"""The demographic ceiling of a starting population (Zach, 23 Dec: "a population upper bound measure that doesn't depend on the
world, but just the starting population ... pairs up models that could have children as efficiently as possible, assuming no deaths
and then gives 95% confidence intervals (because conception is random) for continued growth assuming food is not a limit and no
deaths").

A Monte Carlo run of the engine's own birth rules, nothing else, from each world's day-0 people (sex, days since birth):
- only two adults of opposite sex try (verbs._try); the stages by days since birth at the world's lifespan 64 (life.spans: infant 4,
  child 8, youth 12, adult 40, then elder, who cannot try);
- a woman can conceive unless pregnant or in the gap after a birth (life.may_conceive); conception a night with chance
  base * (1 - e^(-k * units)), units the fewer of the two spent (life.chance, life._conceive): v022 (Wealdmarch) base 0.9, k 1.0;
  the monocultures' engines (00c8cb9b, 008566eb) base 0.8, k 0.5;
- a pregnancy of 4 days (2 at lifespan 32, scaled), the birth on the night it ends; the gap after: gap_until = birth day + 1 + 2,
  so a woman conceives at most once in 7 days; the child's sex 50:50 (world.born);
- an adult's units a day by season (data: summer 7, autumn 6, winter 5, spring 6; 8-day seasons from spring day 1).
The best pairing each night: every adult man and woman tries; each woman tries with one man; with at least as many men as
fertile women, each woman spends a whole day's units with her own man; with fewer, the men's units are shared evenly (the chance is
concave in units, so an even split is best) and the woman matches her share. No one dies (no deaths of any cause, no loss on the
road), no hunger stops a conception, everyone can reach anyone. The ceiling does not depend on the models.

Wealdmarch: each people from its own 32 founders (a child is of its mother's people).

    python3 docs/review/39_monoculture/ceiling.py         (writes ceiling.json; needs the day-0 checkpoints in /home/user/mono1)
"""
import json
import math
import os
import sqlite3
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = "/home/user/mono1"
DAYS, N = 99, 4000
L, ADULT_FROM, ELDER_FROM = 64, 24, 64
PREG, GAP = 4, 2
UNITS = {"spring": 6, "summer": 7, "autumn": 6, "winter": 5}
SEASONS = ("spring", "summer", "autumn", "winter")
SOURCES = {"Fallowmere": ("m1b_opus56", (0.8, 0.5), None), "the Scattering": ("m5_opus56", (0.8, 0.5), None),
           "Ashfolk": ("wealdmarch_10_ash-heads-opus55_reed-heads-opus56", (0.9, 1.0), "Ashfolk"),
           "Reedfolk": ("wealdmarch_10_ash-heads-opus55_reed-heads-opus56", (0.9, 1.0), "Reedfolk")}


def founders(run, people):
    db = sqlite3.connect(f"file:{os.path.join(ROOT, run, 'run.db')}?mode=ro", uri=True)
    w = json.loads(zlib.decompress(db.execute("select z from checkpoints where step='d0.dawn'").fetchone()[0]))["world"]
    keep = None
    if people:
        hh = set(json.load(open(os.path.join(ROOT, run, "run.json")))["spec"]["peoples"][people])
        keep = lambda p: (p.get("household") or p.get("born_line")) in hh
    return [(p["sex"], w["day"] - p["born"]) for p in w["people"].values() if p["alive"] and (keep is None or keep(p))]


def p_old(age):
    """The engine's nightly death risk with no hunger, cold or wounds (life._young base risks, cared for; life._old_age at
    lifespan 64: adult 0.001, elder 0.01 doubling every 40 days of old age; vermin illness 1)."""
    if age < 4:
        return 0.02
    if age < 12:
        return 0.005
    if age < ADULT_FROM:
        return 0.0
    if age < ELDER_FROM:
        return 0.001
    return 0.01 * 2 ** ((age - ELDER_FROM) / 40)


def floor(start):
    """The no-children line: the founders, no births, only the deaths above; expected alive at each dawn."""
    return [round(sum(math.prod(1 - p_old(a + t) for t in range(d)) for _, a in start), 2) for d in range(DAYS + 1)]


def chance(u, base, k):
    return base * (1 - math.exp(-k * u))


def simulate(start, params, seed):
    base, k = params
    rng = np.random.default_rng(seed)
    alive = np.zeros((N, DAYS + 1), dtype=np.int32)
    for s in range(N):
        sex = [x for x, _ in start]
        born = [-a for _, a in start]
        preg = [None] * len(sex)        # conception day
        gap = [0] * len(sex)            # may conceive from this day
        for d in range(DAYS + 1):
            alive[s, d] = len(sex)      # at dawn
            age = [d - b for b in born]
            adult = [ADULT_FROM <= a < ELDER_FROM for a in age]
            men = sum(1 for i, x in enumerate(sex) if x == "m" and adult[i])
            fert = [i for i, x in enumerate(sex) if x == "f" and adult[i] and preg[i] is None and d >= gap[i]]
            U = UNITS[SEASONS[(d // 8) % 4]]
            if men and fert:
                if men >= len(fert):
                    p = [chance(U, base, k)] * len(fert)
                else:                   # each man shares his units among his women, as evenly as whole units allow
                    p = []
                    per, extra = divmod(len(fert), men)
                    for m in range(men):
                        n = per + (1 if m < extra else 0)
                        if n:
                            q, r = divmod(U, n)
                            p += [chance(max(1, q + (1 if j < r else 0)), base, k) for j in range(n)]
                    p = p[:len(fert)]
                for i, pi in zip(fert, p):
                    if rng.random() < pi:
                        preg[i] = d
            for i in range(len(sex)):   # the births, the night a pregnancy ends
                if preg[i] is not None and d - preg[i] >= PREG:
                    preg[i] = None
                    gap[i] = d + 1 + GAP
                    sex.append("m" if rng.random() < 0.5 else "f")
                    born.append(d)
                    preg.append(None)
                    gap.append(0)
    return alive


def main():
    out = {}
    for j, (panel, (run, params, people)) in enumerate(SOURCES.items()):
        start = founders(run, people)
        a = simulate(start, params, 1000 + j)
        pd = np.cumsum(a, axis=1)
        q = lambda x, p: np.percentile(x, p, axis=0).round(1).tolist()
        out[panel] = {"founders": len(start), "adult men": sum(1 for s, g in start if s == "m" and ADULT_FROM <= g < ELDER_FROM),
                      "adult women": sum(1 for s, g in start if s == "f" and ADULT_FROM <= g < ELDER_FROM), "params": params,
                      "alive": {"median": q(a, 50), "lo": q(a, 2.5), "hi": q(a, 97.5)},
                      "pdays": {"median": q(pd, 50), "lo": q(pd, 2.5), "hi": q(pd, 97.5)}}
        o = out[panel]
        fl = floor(start)
        o["floor"] = {"alive": fl, "pdays": np.cumsum(fl).round(1).tolist()}
        print(f"{panel}: {len(start)} founders, adults {o['adult men']} m / {o['adult women']} f; day 99 alive median "
              f"{o['alive']['median'][-1]:.0f} (95% {o['alive']['lo'][-1]:.0f} to {o['alive']['hi'][-1]:.0f}); person-days "
              f"{o['pdays']['median'][-1]:.0f} ({o['pdays']['lo'][-1]:.0f} to {o['pdays']['hi'][-1]:.0f})")
    json.dump(out, open(os.path.join(HERE, "ceiling.json"), "w"))


if __name__ == "__main__":
    main()
