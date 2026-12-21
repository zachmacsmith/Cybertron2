"""Tables for W-231 from the per-run caches heads_direction.py writes (no rescanning). Pools the turns of every run with the same
world, people and setup, and compares heads with heads and members with members. Writes heads_direction_report.json and prints
markdown tables.

Usage: python3 heads_direction_report.py
"""
import collections, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import heads_direction as H  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def load():
    out = {}
    for run in H.RUNS:
        p = os.path.join(H.CACHE, run + ".json")
        if os.path.exists(p):
            out[run] = json.load(open(p))
    return out


def setup(rs):
    hm, mm = H.setup_of(rs)
    return f"all {hm}" if hm == mm else f"{hm} heads"


def main():
    data = load()
    groups = collections.defaultdict(list)          # (world, people, setup) -> [(run, recs)]
    for run, d in data.items():
        by_pp = collections.defaultdict(list)
        for x in d["rec"]:
            by_pp[x["pp"]].append(x)
        for pp, rs in by_pp.items():
            groups[(H.RUNS[run], pp, setup(rs))].append((run, rs))
    rows = []
    for (world, pp, su), runs in sorted(groups.items()):
        for cut in (None, 29):
            rs = [x for _, r in runs for x in r if cut is None or x["d"] <= cut]
            row = {"world": world, "people": pp, "setup": su, "runs": [r for r, _ in runs], "cut": cut}
            for role in ("head", "member"):
                s = H.stats([x for x in rs if x["role"] == role])
                row[role] = s
            mem = [x for x in rs if x["role"] == "member"]
            row["placebo"] = H.placebo(mem)
            tot = sum(x["food"] for x in rs)
            row["head_food_share"] = sum(x["food"] for x in rs if x["role"] == "head") / tot if tot else None
            row["head_turn_share"] = sum(1 for x in rs if x["role"] == "head") / len(rs) if rs else None
            rows.append(row)
    json.dump(rows, open(os.path.join(HERE, "heads_direction_report.json"), "w"), indent=1)

    f = lambda v, n=2: "" if v is None else (f"{v:.{n}f}" if isinstance(v, float) else str(v))
    for cut in (None, 29):
        print(f"\n## {'whole run' if cut is None else 'days 0 to 29'}\n")
        print("| world | people | setup | runs | head food/turn | member food/turn | head share of food | head tells/turn | "
              "head words/turn | member told | follow | chance | first→final match if told | revise if told / not | why names head |")
        print("|" + "---|" * 15)
        for r in rows:
            if r["cut"] != cut:
                continue
            h, m = r["head"] or {}, r["member"] or {}
            print(f"| {r['world']} | {r['people']} | {r['setup']} | {len(r['runs'])} | {f(h.get('food_per_turn'))} | "
                  f"{f(m.get('food_per_turn'))} | {f(r['head_food_share'])} | {f(h.get('tells_per_turn'))} | "
                  f"{f(h.get('tell_words_per_turn'), 0)} | {f(m.get('told_share'))} | {f(m.get('follow_share'))} | {f(r['placebo'])} | "
                  f"{f(m.get('first_match_if_told'))}→{f(m.get('final_match_if_told'))} | "
                  f"{f(m.get('revised_if_told'))} / {f(m.get('revised_if_not_told'))} | {f(m.get('why_names_head'))} |")


if __name__ == "__main__":
    main()
