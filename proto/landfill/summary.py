"""Summary of the prototype's sweep (results/battery.json) and of the default-world baseline (results/baseline.json), as markdown.

    python3 -m proto.landfill.summary > proto/landfill/results/summary.md
"""
from __future__ import annotations

import collections
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def pct(a, b):
    return f"{a} of {b} ({100 * a / b:.0f}%)" if b else "0"


def battery(rows):
    print("## Stated worlds: today's pins against fill (18 configurations x 3 seeds each)\n")
    print("| Statement | Today: refused | Today: sited but a fact unmet | Today: all met | Fill: met by siting alone | "
          "Fill: met with land repair | Fill: refused by name | Errors |")
    print("|---|---|---|---|---|---|---|---|")
    for name in dict.fromkeys(r["set"] for r in rows):
        rs = [r for r in rows if r["set"] == name]
        n = len(rs)
        t_ref = sum(1 for r in rs if r["today"].get("refused"))
        t_met = sum(1 for r in rs if r["today"].get("all_met"))
        t_miss = sum(1 for r in rs if not r["today"].get("refused") and not r["today"].get("all_met") and "error" not in r["today"])
        f_sit = sum(1 for r in rs if r["fill"].get("ok") and not any(e.get("lever") in ("land", "region") for e in r["fill"]["log"]))
        f_rep = sum(1 for r in rs if r["fill"].get("ok") and any(e.get("lever") in ("land", "region") for e in r["fill"]["log"]))
        f_ref = sum(1 for r in rs if r["fill"].get("ok") is False)
        err = sum(1 for r in rs if "error" in r["fill"] or "error" in r["today"])
        print(f"| {name} | {t_ref} | {t_miss} | {t_met} | {f_sit} | {f_rep} | {f_ref} | {err} |")
    print()
    unsaid = collections.Counter(f for r in rows for f in r["today"].get("unsaid", []))
    print("Facts today's pins cannot say (dropped before siting): " + ", ".join(f"{k} ({v})" for k, v in unsaid.most_common()) + ".\n")
    print("### Repairs by fact\n")
    print("| Fact | Repairs | Took (fact met at the end) | Refused after repair | Lever |")
    print("|---|---|---|---|---|")
    by = collections.defaultdict(lambda: [0, 0, 0, set()])
    for r in rows:
        f = r["fill"]
        for e in f.get("log", []):
            if e.get("lever") in ("land", "region"):
                k = e["fact"]
                by[k][0] += 1
                by[k][3].add(e["lever"])
                if f.get("ok"):
                    by[k][1] += 1
                elif "refused" in (f.get("why") or {}):
                    by[k][2] += 1
    for k, (a, b, c, lv) in sorted(by.items(), key=lambda kv: -kv[1][0]):
        print(f"| {k} | {a} | {b} | {c} | {', '.join(sorted(lv))} |")
    print()
    print("### Locality of the repairs (worlds met with a local land repair, no coast)\n")
    bands = collections.defaultdict(list)
    glob = []
    for r in rows:
        f = r["fill"]
        loc = f.get("locality")
        if not (f.get("ok") and loc):
            continue
        if loc.get("global"):
            glob.append(loc["changed_all"])
            continue
        for b, v in loc.items():
            if isinstance(v, dict):
                bands[b].append((v["changed"], v["moved"]))
    print("| Distance from the control point | Cells changed (terrain or river class), median / 90th pct | Heights moved > 2 m, median / 90th pct |")
    print("|---|---|---|")
    for b in ("0-3km", "3-6km", "6-12km", "12-99km"):
        if bands[b]:
            ch = np.array([x for x, _ in bands[b]]) * 100
            mv = np.array([y for _, y in bands[b]]) * 100
            print(f"| {b} | {np.median(ch):.1f}% / {np.percentile(ch, 90):.1f}% | {np.median(mv):.1f}% / {np.percentile(mv, 90):.1f}% |")
    if glob:
        print(f"\nWith a coast added (the region's lever): {len(glob)} worlds, cells changed over the whole window median "
              f"{100 * np.median(glob):.0f}%.")
    print()
    refused = [(r["configuration"], r["seed"], r["set"], (r["fill"].get("why") or {})) for r in rows if r["fill"].get("ok") is False]
    if refused:
        print("### Fill's refusals\n")
        for c, s, n, w in refused:
            print(f"- {c} seed {s}, {n}: {w.get('refused') or w}")
        print()


def baseline(rows):
    print("## Default worlds with people (no statement), today's generator\n")
    n = len(rows)
    ref = [r for r in rows if r["refused"]]
    print(f"Refused: {pct(len(ref), n)}.\n")
    for r in ref:
        print(f"- {r['conf']} seed {r['seed']}: {', '.join(r['refused'])}: {str(r['detail'])[:200]}")
    warn = collections.Counter(w for r in rows for w in r.get("warn", []))
    print("\nWarnings (worlds): " + ", ".join(f"{k} ({v})" for k, v in warn.most_common()) + ".")
    print(f"\nSeconds a world (two passes with people): median {np.median([r['s'] for r in rows]):.0f}.\n")


if __name__ == "__main__":
    p = os.path.join(HERE, "results", "baseline.json")
    if os.path.exists(p):
        baseline(json.load(open(p)))
    p = os.path.join(HERE, "results", "battery.json")
    if os.path.exists(p):
        battery(json.load(open(p)))
