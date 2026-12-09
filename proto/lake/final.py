import json, collections, glob
rows = [r for f in sorted(glob.glob("r_*.json")) for r in json.load(open(f))]
def q(xs, p): xs = sorted(xs); return round(xs[min(len(xs)-1, int(p*len(xs)))], 2) if xs else None
worlds = {}
for r in rows: worlds.setdefault((r["config"], r["seed"]), r)
print("lands", len(worlds), "errors", sum(1 for r in rows if "error" in r))
tl = [w["today_lakes"] for w in worlds.values()]
print("today: lands with a lake", sum(1 for t in tl if t), "at cap(>=10 lakes)", sum(1 for t in tl if len(t) >= 10), "largest q50/q90/max over lands with lakes", q([t[0] for t in tl if t], .5), q([t[0] for t in tl if t], .9), max(t[0] for t in tl if t))
print("  all lake sizes n", sum(len(t) for t in tl), "q10/50/90", [q([x for t in tl for x in t], p) for p in (.1, .5, .9)])
st = [w["today_lake_stands"] for w in worlds.values() if w["today_lake_stands"] is not None]; print("  stands share mean", sum(st)/len(st), "max", max(st))
hs = [w["hollow_share_land"] for w in worlds.values()]; print("hollow share of land q10/50/90", [q(hs, p) for p in (.1, .5, .9)])
def good(r): return r.get("ok") and 0.75 <= r["area"]/r["want"] <= 1.33 and r["sill_is_outlet"] and abs(r["level_off"]) < 0.3 and r["extra_cells"] == 0
def nocap(r): return abs(r["acc_down_ratio"] - 1) <= 0.1
for name, seeds in (("dev 1-2", (1, 2)), ("held-out 3-8", (3, 4, 5, 6, 7, 8))):
    print("==", name)
    for mode in ("anchor", "free"):
        for A in (1.0, 3.0, 10.0):
            rs = [r for r in rows if r.get("mode") == mode and r.get("want") == A and r["seed"] in seeds]
            pl = [r for r in rs if r.get("ok")]; g = [r for r in pl if good(r)]; gc = [r for r in g if nocap(r)]
            why = collections.Counter((r.get("why") or "")[:22] for r in rs if not r.get("ok"))
            print(mode, A, "n", len(rs), "planned", len(pl), "check ok", len(g), "and no capture", len(gc),
                  "| relief<=1/3/6/12:", [sum(1 for r in gc if r["relief_max"] <= L) for L in (1, 3, 6, 12)],
                  "| relief_max q50/q90", q([r["relief_max"] for r in pl], .5), q([r["relief_max"] for r in pl], .9),
                  "| kept(hollow_share>=.9)", sum(1 for r in pl if r["hollow_share"] >= 0.9), "| open shore q50/q90", q([r["rim_low_share"] for r in pl], .5), q([r["rim_low_share"] for r in pl], .9),
                  "| depth mean q50", q([r["depth_mean"] for r in pl], .5), "| notch q50/max", q([r["notch_cells"] for r in pl], .5), max([r["notch_cells"] for r in pl] or [0]),
                  "| shore km q50", q([r["shore_km"] for r in pl if r["shore_km"] is not None], .5), "| river cells lost q50", q([r["river_cells_lost"] for r in pl], .5),
                  "| fails", dict(why), "| plan s q50", q([r["plan_s"] for r in rs], .5))
    # per land: at least one of its sites at <= 6 m, 3 km2
    for A in (1.0, 3.0, 10.0):
        by = collections.defaultdict(list)
        for r in rows:
            if r.get("mode") == "anchor" and r.get("want") == A and r["seed"] in seeds: by[(r["config"], r["seed"])].append(good(r) and nocap(r) and r["relief_max"] <= 6)
        print("  lands with >=1 site ok at 6 m, area", A, sum(1 for v in by.values() if any(v)), "of", len(by), "; all sites", sum(1 for v in by.values() if all(v)))
    byc = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        if r.get("mode") == "anchor" and r["seed"] in seeds:
            byc[r["config"]][1] += 1; byc[r["config"]][0] += bool(good(r) and nocap(r) and r["relief_max"] <= 6)
    print("  by configuration (anchor, all areas, ok at 6 m):", {k[:18]: f"{a}/{b}" for k, (a, b) in byc.items()})
