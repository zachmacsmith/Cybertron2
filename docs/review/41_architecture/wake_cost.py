"""Per-call cost of model calls by kind, from a run's journal on the Hugging Face dataset (target.md section 23).
Usage: download run.json, journal/requests.parquet and journal/responses.parquet of a run into DIR, then python3 wake_cost.py DIR.
Costs are recomputed at list prices, not taken from cc_equiv_usd."""
import json, sys, statistics as st, collections, pyarrow.parquet as pq
d = sys.argv[1]
models = json.load(open(f"{d}/run.json"))["models"]
req = {x["key"]: x for x in pq.read_table(f"{d}/requests.parquet").to_pylist()}
res = pq.read_table(f"{d}/responses.parquet", columns=["key", "usage"]).to_pylist()
# list prices per million tokens (claude-api skill, cached 2026-11-03): input, output, cache read; 1h write = 2x input, 5m = 1.25x
P = {"claude-opus-5-5": (4, 20, 0.20), "claude-sonnet-5-5": (2, 10, 0.10), "claude-fable-5-2": (8, 40, 0.20)}
rows = collections.defaultdict(list)
for r in res:
    q = req.get(r["key"]); u = json.loads(r["usage"] or "{}")
    m = models.get(q["agent"]) if q else None
    if m not in P or not u: continue
    i, o, rd = P[m]
    w1, w5 = u.get("cache_write_1h", 0), u.get("cache_write_5m", 0)
    if not (w1 or w5): w1 = u.get("cache_write", 0)
    cost = (u.get("input", 0) * i + u.get("output", 0) * o + u.get("cache_read", 0) * rd + w1 * 2 * i + w5 * 1.25 * i) / 1e6
    out_cost = u.get("output", 0) * o / 1e6
    rows[(m, q["kind"], u.get("turn", "?"))].append((u.get("cache_read", 0), w1 + w5, u.get("output", 0), cost, out_cost))
print(f"{'model':18} {'kind':9} {'turn':9} {'n':>4} {'read':>7} {'write':>7} {'out':>6} {'$med':>7} {'$mean':>7} {'out%':>5}")
for k in sorted(rows):
    v = rows[k]
    if len(v) < 5: continue
    med = lambda j: st.median(x[j] for x in v)
    tot = sum(x[3] for x in v); outs = sum(x[4] for x in v)
    print(f"{k[0]:18} {k[1]:9} {k[2]:9} {len(v):>4} {med(0):>7.0f} {med(1):>7.0f} {med(2):>6.0f} {med(3):>7.4f} {tot/len(v):>7.4f} {(100*outs/tot if tot else 0):>5.0f}")
print()
days = collections.defaultdict(set)
for q in req.values(): days[models.get(q["agent"])].add((q["agent"], q["step"].split(".")[0]))
for m in P:
    allv = [x for k, v in rows.items() if k[0] == m for x in v]
    st_ = [x for k, v in rows.items() if k[0] == m and k[2] == "start" for x in v]
    talk = [x for k, v in rows.items() if k[0] == m and k[1] == "talk" and k[2] == "continued" for x in v]
    tot = sum(x[3] for x in allv); n = len(days[m])
    if talk:
        rd = st.median(x[0] for x in talk) * P[m][2] / 1e6; wr = st.median(x[1] for x in talk) * 2 * P[m][0] / 1e6; ou = st.median(x[2] for x in talk) * P[m][1] / 1e6
        parts = f"talk median parts: read {rd:.4f} write {wr:.4f} output {ou:.4f}"
    else: parts = ""
    print(f"{m}: {n} agent-days, ${tot:.2f}, ${tot/n:.3f}/agent-day, starts {100*sum(x[3] for x in st_)/tot:.0f}% of cost; {parts}")
