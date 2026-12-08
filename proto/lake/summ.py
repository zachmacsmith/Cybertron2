import json, sys, statistics as st, collections
rows = [r for f in sys.argv[1:] for r in json.load(open(f))]
rows = [r for r in rows if "want" in r]
worlds = {(r["config"], r["seed"]) for r in rows}
print("worlds", len(worlds), "cases", len(rows))
def q(xs, p): xs = sorted(xs); return xs[min(len(xs)-1, int(p*len(xs)))] if xs else None
for mode in ("anchor", "free"):
    for A in (1.0, 3.0, 10.0):
        rs = [r for r in rows if r["mode"] == mode and r["want"] == A]
        ok = [r for r in rs if r.get("ok")]
        print(mode, A, "n", len(rs), "planned", len(ok))
        if not ok: continue
        ratios = [r["area"]/A for r in ok]
        inb = [r for r in ok if 0.75 <= r["area"]/A <= 1.33]
        clean = [r for r in inb if r["sill_is_outlet"] and abs(r["level_off"]) < 0.3]
        for lim in (1, 3, 6, 12):
            print("   relief_max<=%d: %d" % (lim, sum(1 for r in clean if r["relief_max"] <= lim)), end="")
        print()
        print("   in band", len(inb), "clean", len(clean), "ratio q10/50/90", [round(q(ratios, p), 2) for p in (.1, .5, .9)],
              "relief_max q50/90", round(q([r["relief_max"] for r in ok], .5), 1), round(q([r["relief_max"] for r in ok], .9), 1),
              "relief_mean q50", round(q([r["relief_mean"] for r in ok], .5), 2),
              "rim_low q50", round(q([r["rim_low_share"] for r in ok], .5), 2), "hollow_share q50", round(q([r["hollow_share"] for r in ok], .5), 2),
              "extra q90", q([r["extra_cells"] for r in ok], .9), "accratio q10/q90", round(q([r["acc_down_ratio"] for r in ok], .1), 3), round(q([r["acc_down_ratio"] for r in ok], .9), 3))
        why = collections.Counter(r.get("why") for r in rs if not r.get("ok")); print("   fails", dict(why))
