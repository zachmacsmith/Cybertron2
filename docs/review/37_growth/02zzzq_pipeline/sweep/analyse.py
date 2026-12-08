import glob, json, re
from collections import Counter, defaultdict

R = [json.load(open(f)) for f in sorted(glob.glob("/tmp/claude-0/s/621884077516/scratchpad/sweep/out/*.json"))]
print("worlds", len(R))
for k in ("error", "load_error", "run_error"):
    bad = [r for r in R if r.get(k)]
    print(f"\n== {k}: {len(bad)}")
    for m, n in Counter(re.sub(r"\d+", "N", r[k])[:160] for r in bad).most_common(8):
        print(f"  {n:3d}  {m}")
ok = [r for r in R if not r.get("error")]
print("\n== refused (the world refused):", sum(1 for r in ok if r.get("refused")), Counter(x for r in ok for x in r.get("refused") or []).most_common(8))
fails = Counter(k for r in ok for k, v in (r.get("checks") or {}).items() if not v["ok"])
print("\n== checks failing (of", len(ok), "):")
for k, n in fails.most_common():
    kinds = Counter(r["checks"][k]["kind"] for r in ok if k in r["checks"] and not r["checks"][k]["ok"])
    print(f"  {n:3d}  {k}  {dict(kinds)}")
print("\n== run gate: refusing codes", Counter(c for r in ok for c in ((r.get("gate") or {}).get("refuse") or {})).most_common())
print("   warning codes", Counter(c for r in ok for c in ((r.get("gate") or {}).get("warn") or {})).most_common())
print("   refuse texts", Counter(re.sub(r"[A-Z][a-z]+", "X", re.sub(r"\d+", "N", t))[:120] for r in ok for t in (r.get("gate") or {}).get("refuse_text") or []).most_common(10))
print("\n== society: rounds", Counter(r["rounds"] for r in ok), "kept round", Counter(r["kept_round"] for r in ok))
print("   barred", Counter(k for r in ok for b in r["barred"] for k in b).most_common(10))
print("   gaps a world", Counter(r["n_gaps"] for r in ok).most_common())
print("   gap needs", Counter(g["need"] for r in ok for g in r["gaps"]).most_common(15))
print("   gap levers", Counter(re.sub(r"s\d+(, s\d+)*", "S", g["lever"]) for r in ok for g in r["gaps"]).most_common(8))
print("   fill refused", Counter(re.sub(r"[A-Z][a-z]+", "X", x)[:100] for r in ok for x in r.get("fill_refused") or []).most_common(8))
print("   fill skipped", Counter(re.sub(r"herd:\S+|[A-Z][a-z]+", "X", x)[:90] for r in ok for x in r.get("fill_skipped") or []).most_common(10))
print("\n== livings drawn (households)", Counter(lv for r in ok for v in (r["drew"] or {}).values() for lv in v[:1]).most_common())
print("   second livings", Counter(v[1] for r in ok for v in (r["drew"] or {}).values() if len(v) > 1).most_common())
print("   households living by farming alone", sum(1 for r in ok for v in (r["drew"] or {}).values() if v == ["farmer"]), "of", sum(len(r["drew"] or {}) for r in ok))
print("\n== people: households", Counter(r["households"] for r in ok), "people", Counter(r["people"] for r in ok).most_common(8))
print("   distinct populations (sizes and stages) a seed:", {s: len({json.dumps([r["hh_sizes"], r["stages"]], sort_keys=True) for r in ok if r["seed"] == s}) for s in sorted({r["seed"] for r in ok})})
tot = Counter()
for r in ok:
    tot.update(r["stages"])
print("   stages over all", dict(tot), "elder share of grown", round(tot["elder"] / max(1, tot["elder"] + tot["adult"] + tot["youth"]), 3))
print("   worlds with no elder", sum(1 for r in ok if not r["stages"].get("elder")))
for k in ("hh_no_adult", "hh_heads", "grown_no_knows", "grown_no_kept", "no_model", "trade_empty", "livelihood_line_empty"):
    print(f"   {k}: worlds {sum(1 for r in ok if r.get(k))}, items {sum(len(r.get(k) or []) for r in ok)}")
print("   kept lines max a person", Counter(max(r["kept"] or [0]) for r in ok).most_common(), "over 20:", sum(1 for r in ok for x in r["kept"] if x > 20))
print("\n== knowledge: ways", Counter(r["ways"] for r in ok).most_common(8), "hidden ends", Counter(r["hidden_ends"] for r in ok).most_common(6), "unexplored", Counter(r["unexplored"] for r in ok).most_common(6))
print("   worlds with hidden ends but no ways:", sum(1 for r in ok if r["hidden_ends"] and not r["ways"]))
print("   load know - file knows", Counter((r.get("load_know") or 0) - r["knows"] for r in ok).most_common(6))
print("   familiar at load", Counter(bool(r.get("load_familiar")) for r in ok))
print("\n== bands", sum((Counter(r["bands"]) for r in ok), Counter()))
print("   buildings", sum((Counter(r["buildings"]) for r in ok), Counter()).most_common(15))
print("   herds a world", Counter(r["herds"] for r in ok).most_common(8))
print("   villages", Counter(r["villages"] for r in ok), "nodes", Counter(r["nodes"] for r in ok).most_common(6))
print("\n== run (2 bot days): deaths", Counter(c for r in ok for _, c in r.get("run_dead") or []).most_common(), "worlds with deaths", sum(1 for r in ok if r.get("run_dead")))
print("   times build", sorted(r.get("t_build", 0) for r in ok)[::12], "load", sorted(r.get("t_load", 0) for r in ok if r.get("t_load"))[::12])
by = defaultdict(list)
for r in ok:
    by[r["conf"]].append(r)
print("\n== by configuration: checks failing (count of 6)")
for c, rs in sorted(by.items()):
    f = Counter(k for r in rs for k, v in r["checks"].items() if not v["ok"])
    print(f"  {c[:32]:32s} gaps {sum(r['n_gaps'] for r in rs)/len(rs):4.1f}  " + ", ".join(f"{k} {n}" for k, n in f.most_common()))
