"""Why conversations restarted in a run, and what each cause cost (W-112, review_8dec.md part 2).

Usage: python3 restart_cause.py DIR   (DIR holds run.json, requests.parquet, responses.parquet, segments.parquet)

Each call that started a new conversation is put in one class:
  first call        the agent's first call of the run
  stretch boundary  a new day that begins the agent's stretch (D4-27, chunk 3, offset crc32(name) % 3): by design
  harness           a resumed segment (a stopped run started again, often under new code), or a schema change on a day
                    a segment begins
  schema            the schema changed on a day with no segment start: what the person knows changed (people met,
                    places learned, a death), so the enums in the reply schema changed (prompt.py, schema_for)
  other             none of these
Costs at list prices (claude-api skill, cached 3 Nov), 1h cache writes at 2x input. "net" is the saving if the start had
been a continued call instead, which costs about 0.18 of a start (Opus 5.5 medians: $0.045 against $0.25).
"""
import collections
import json
import sys
import zlib

import pyarrow.parquet as pq

d = sys.argv[1]
CHUNK = 3
models = json.load(open(f"{d}/run.json"))["models"]
P = {"claude-opus-5-5": (4, 20, 0.20), "claude-sonnet-5-5": (2, 10, 0.10), "claude-fable-5-2": (8, 40, 0.20)}
req = pq.read_table(f"{d}/requests.parquet").to_pylist()
use = {r["key"]: json.loads(r["usage"] or "{}") for r in pq.read_table(f"{d}/responses.parquet", columns=["key", "usage"]).to_pylist()}
segs = pq.read_table(f"{d}/segments.parquet").to_pylist()


def day(step):
    return int(step.split(".")[0].lstrip("d"))


seg_steps = {s["first_step"] for s in segs if s["first_step"]}
seg_days = {day(s) for s in seg_steps}


def cost(m, u):
    i, o, rd = P[m]
    w1, w5 = u.get("cache_write_1h", 0), u.get("cache_write_5m", 0)
    if not (w1 or w5):
        w1 = u.get("cache_write", 0)
    return (u.get("input", 0) * i + u.get("output", 0) * o + u.get("cache_read", 0) * rd + w1 * 2 * i + w5 * 1.25 * i) / 1e6


by = collections.defaultdict(list)
for q in req:
    if models.get(q["agent"]) in P:
        by[q["agent"]].append(q)
n, c, total = collections.Counter(), collections.Counter(), collections.Counter()
for a, qs in by.items():
    m, off, prev = models[a], zlib.crc32(a.encode()) % CHUNK, None
    for q in qs:
        u = use.get(q["key"])
        if not u:
            continue
        x = cost(m, u)
        total[m] += x
        if u.get("turn") == "start":
            dd = day(q["step"])
            newday = prev is None or day(prev["step"]) != dd
            if prev is None:
                k = "first call"
            elif newday and (dd - off) % CHUNK == 0:
                k = "stretch boundary"
            elif q["step"] in seg_steps or (newday and dd in seg_days):
                k = "harness"
            elif prev["schema_sha"] != q["schema_sha"]:
                k = "harness" if (dd in seg_days or day(prev["step"]) in seg_days) else "schema"
            else:
                k = "other"
            n[(m, k)] += 1
            c[(m, k)] += x
        prev = q
for m in P:
    if not total[m]:
        continue
    print(f"{m}: ${total[m]:.2f}")
    for k in ("first call", "stretch boundary", "harness", "schema", "other"):
        if n[(m, k)]:
            print(f"  {k:17} {n[(m, k)]:4} starts  ${c[(m, k)]:6.2f}  {100 * c[(m, k)] / total[m]:3.0f}% of cost"
                  f"  net {100 * 0.82 * c[(m, k)] / total[m]:3.0f}%")
