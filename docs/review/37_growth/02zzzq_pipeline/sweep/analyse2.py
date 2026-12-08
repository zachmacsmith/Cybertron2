import glob, json, re
from collections import Counter, defaultdict

R = [json.load(open(f)) for f in sorted(glob.glob("/tmp/claude-0/s/621884077516/scratchpad/sweep/out2/*.json"))]
print("worlds", len(R))
err = [r for r in R if r.get("error")]
print("\n== build stopped:", len(err), Counter(r.get("error_kind") for r in err))
pk = Counter()
for r in err:
    m = re.search(r"pins (\{.*\}) at least", r["error"])
    if m:
        for k in re.findall(r"'(\w[\w ]*)':", m.group(1)):
            pk[k] += 1
    else:
        print("   other:", r["error"][:200])
print("   pins named in 'no site meets its pins':", pk.most_common())
places = Counter()
for r in R:
    for nm, p in (r["spec"]["generate"].get("places") or {}).items():
        for k in p:
            places[k] += 1
print("   pins drawn (all worlds):", places.most_common())
for k in ("load_error", "run_error"):
    bad = [r for r in R if r.get(k)]
    print(f"\n== {k}: {len(bad)}")
    for m, n in Counter(re.sub(r"\d+", "N", r[k])[:200] for r in bad).most_common(10):
        print(f"  {n:3d}  {m}")
ok = [r for r in R if not r.get("error")]
print("\n== built", len(ok), "refused by checks:", sum(1 for r in ok if r.get("refused")), Counter(x for r in ok for x in r.get("refused") or []))
fails = Counter(k for r in ok for k, v in (r.get("checks") or {}).items() if not v["ok"])
print("== checks failing:", fails.most_common())
print("== run gate refusing", Counter(c for r in ok for c in ((r.get("gate") or {}).get("refuse") or {})).most_common())
print("   refuse texts", Counter(re.sub(r"[A-Z][a-z]+", "X", re.sub(r"\d+", "N", t))[:110] for r in ok for t in re.findall(r'"([A-Z]+\d+ [^"]*)', r["checks"].get("run gate", {}).get("detail") or "")).most_common(14))
# pins
pins = [(r["i"], *p) for r in ok for p in r.get("pins") or []]
print("\n== pins checked:", len(pins))
by = defaultdict(Counter)
for i, place, k, v, hon, ev in pins:
    key = k if k not in ("has", "resources", "on") else f"{k}:{v if isinstance(v, str) else ','.join(v)}"
    by[key][hon] += 1
for k, c in sorted(by.items()):
    print(f"  {k:34s} honoured {c[True]:3d}  not {c[False]:3d}  unchecked {c[None]:3d}")
print("\n== pins not honoured (examples)")
seen = Counter()
for i, place, k, v, hon, ev in pins:
    if hon is False and seen[k] < 6:
        seen[k] += 1
        print(f"  p{i:03d} {place}: {k}={v} -> {ev[:200]}")
# livelihoods (drawn and stated)
for r in ok:
    r["drew"] = {**(r.get("drew") or {}), **{h: p["livelihoods"] for h, p in ((r["spec"].get("skills") or {}).get("households") or {}).items()}}
print("\n== core livings drawn", Counter(v[0] for r in ok for v in (r.get("drew") or {}).values()).most_common())
print("   distinct core livings a world", Counter(len({v[0] for v in (r.get("drew") or {}).values()}) for r in ok).most_common())
print("   miller drawn in", sum(1 for r in ok if any(v[0] == "miller" for v in (r.get("drew") or {}).values())), "worlds; salter", sum(1 for r in ok if any(v[0] == "salter" for v in (r.get("drew") or {}).values())))
print("   affords miller", sum(1 for r in ok if any("miller" in a for a in (r.get("affords") or {}).values())), "salter", sum(1 for r in ok if any("salter" in a for a in (r.get("affords") or {}).values())))
print("   gap needs", Counter(g["need"] for r in ok for g in r.get("gaps") or []).most_common(12))
print("   households", Counter(r["households"] for r in ok).most_common(10), "people", sorted(r["people"] for r in ok)[::10])
t = Counter()
for r in ok:
    t.update(r["stages"])
print("   stages", dict(t), "elder share", round(t["elder"] / max(1, t["elder"] + t["adult"] + t["youth"]), 3))
print("   hh without adult:", sum(len(r["hh_no_adult"]) for r in ok), "heads != 1:", sum(len(r["hh_heads"]) for r in ok))
print("   fill refused", Counter(re.sub(r"[A-Z][a-z]+", "X", x)[:110] for r in ok for x in r.get("fill_refused") or []).most_common(10))
print("   fill skipped", Counter(re.sub(r"herd:\S+|[A-Z][a-z]+", "X", x)[:90] for r in ok for x in r.get("fill_skipped") or []).most_common(8))
print("   deaths in 2 days", Counter(c for r in ok for _, c in r.get("run_dead") or []).most_common())
