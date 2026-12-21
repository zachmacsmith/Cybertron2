"""Where the 5.6 runs' gains come from (W-232): each 5.6 run against its 5.5 counterpart, cut at the same day.

Measures, per 10 person-days so that a larger population does not inflate them:
  - time spent, by activity (work and make events, one per person per activity per day);
  - food held in stores, by source, averaged over the days;
  - births: tries for a child, births, and births per try;
  - movement: setting off on the road, distinct places a person was at, and days away from the household's home settlement;
  - building: camps, rooms and fittings begun or finished, and repairs;
  - exchange: gifts (and to another household), use of a house granted, teaching, taking someone in for the night, taking from
    and putting into stores, messages (and private ones to another household), theft.
5.6 from the local runs (run.db read-only, exchange.view_tables); 5.5 from the published parquets in /home/user/mono1/analysis/hf55.
Writes gains_56.json and prints one table per world. Usage: python3 gains_56.py
"""
import json, re, sqlite3, collections, sys, time
import pandas as pd

sys.path.insert(0, "/home/user/Cybertron2")
from cybertron2.engine import exchange

M, HF = "/home/user/mono1", "/home/user/mono1/analysis/hf55/runs"
PAIRS = [  # world, setup, 5.6 run, 5.5 run
    ("Fallowmere", "all Opus", "m1b_opus56", "m1b_opus55"),
    ("Fallowmere", "all Sonnet", "m1b_sonnet56", "m1b_sonnet55"),
    ("Fallowmere", "Opus heads", "mono_m1_heads_opus56", "mono_m1_heads_orig"),
    ("The Scattering", "all Opus", "m5_opus56", "m5_opus55"),
    ("The Scattering", "all Sonnet", "m5_sonnet56", "m5_sonnet55"),
    ("The Scattering", "Opus heads", "mono_m5_heads_opus56", "mono_m5_heads_orig"),
]
ACT = [  # activity, pattern on the event text (first match wins)
    ("fishing", r"fishing|angl|wicker trap|gill net|\beel"),
    ("hunting and snaring", r"snare|stalking|hunting|digging out a den|slaughter"),
    ("gathering wild food", r"gathering wild food|nuts|berries"),
    ("farming", r"reaping|weeding|sowing|breaking the soil|plough|manuring|clearing|guarding a field|pests|green crop|fencing"),
    ("herding and dairy", r"milking|herding|drove|cutting hay|shutting the hens|dung"),
    ("wood and withies", r"firewood|withies|felling|young growth|charcoal"),
    ("preserving food", r"smoking|drying fish|drying meat|hanging fish|salting|making salt"),
    ("making tools and gear", r"making|twisting cord|mending"),
    ("repairing buildings", r"repairing"),
]
FOOD = {
    "grain and beans": {"grain", "green grain", "beans", "flour", "bread"},
    "fish": {"fish", "smoked fish", "dried fish", "hot-smoked fish", "salt fish", "drying fish", "eels"},
    "meat": {"meat", "dried meat", "hot-smoked meat", "smoked meat", "drying meat", "offal"},
    "milk, cheese, eggs": {"cheese", "milk", "egg", "eggs"},
    "wild food": {"greens", "roots", "berries", "watercress", "hedge fruit", "hazel nuts", "acorns", "samphire", "mushrooms", "nuts"},
}


def load(run, five):
    t = time.time()
    if five:
        b = f"{HF}/{run}"
        P, Mg, H, B = (pd.read_parquet(f"{b}/views/{x}.parquet") for x in ("people_days", "messages", "holdings", "buildings"))
        E = pd.read_parquet(f"{b}/journal/events.parquet", columns=["day", "kind", "actor", "target", "text", "place"])
        R = pd.read_parquet(f"{b}/journal/responses.parquet", columns=["key", "parsed"])
    else:
        V = exchange.view_tables(f"{M}/{run}")
        P, Mg, H, B = (pd.DataFrame(V[x]) for x in ("people_days", "messages", "holdings", "buildings"))
        c = sqlite3.connect(f"file:{M}/{run}/run.db?mode=ro", uri=True)
        E = pd.read_sql("select day,kind,actor,target,text,place from events", c)
        R = pd.read_sql("select key,parsed from responses", c)
    print(f"read {run}: {time.time() - t:.0f} s", file=sys.stderr)
    return P, Mg.rename(columns={"from": "frm"}), E, H, B, R


def measure(run, five, D):
    P, Mg, E, H, B, R = load(run, five)
    P, Mg, E, H, B = (x[x.day <= D] for x in (P, Mg, E, H, B))
    P = P[P.alive.astype(bool)]
    pd_ = len(P)
    per = lambda n: round(10 * n / pd_, 2)
    hh = {(r.day, r.name): r.household for r in P.itertuples()}
    H_ = lambda d, n: hh.get((d, n))
    out = {"day": D, "person-days": pd_}
    # activities
    acts = collections.Counter()
    for t in E[E.kind.isin(["work", "make"])].text.astype(str):
        acts[next((a for a, p in ACT if re.search(p, t)), "other")] += 1
    out["activity"] = {a: per(acts[a]) for a, _ in ACT + [("other", "")]}
    out["activity, all"] = per(sum(acts.values()))
    # food in stores, mean over days
    f = H[H.item.isin(set().union(*FOOD.values()))].copy()
    f["src"] = f.item.map({i: s for s, items in FOOD.items() for i in items})
    days = max(1, f.day.nunique())
    out["food held"] = {s: round(f[f.src == s].qty.sum() / days) for s in FOOD}
    # births
    tries = 0
    for k, p in R.itertuples(index=False):
        m = re.match(r"d(\d+)\.", str(k))
        if not m or int(m.group(1)) > D or not p:
            continue
        try:
            acts_ = (json.loads(p) or {}).get("actions") or []
        except Exception:
            continue
        tries += sum(1 for a in acts_ if isinstance(a, dict) and a.get("do") == "try")
    births = int((E.kind == "birth").sum())
    out["births"] = {"tries": tries, "births": births, "births per 10 tries": round(10 * births / tries, 2) if tries else None,
                     "tries per 10 person-days": per(tries)}
    # movement
    home = P[P.day == P.day.min()].groupby("household")["at"].agg(lambda s: s.dropna().mode().iat[0] if s.notna().any() else None)
    away = sum(1 for r in P.itertuples() if isinstance(r.at, str) and home.get(r.household) and r.at != home.get(r.household))
    out["movement"] = {"set off on the road": per((E.kind == "depart").sum()),
                       "places per person": round(P.dropna(subset=["at"]).groupby("name")["at"].nunique().mean(), 2),
                       "% of days away from home settlement": round(100 * away / pd_, 1)}
    # building
    bt = E[E.kind == "build"].text.astype(str)
    out["building"] = {"begun": int(bt.str.contains(" began building").sum()), "finished": int(bt.str.contains(" finished ").sum()),
                       "fittings put in": int(bt.str.contains(r" put \d").sum()), "blown down": int(bt.str.contains("blown").sum()),
                       "buildings at the end": int(B[B.day == B.day.max()].id.nunique()), "at the start": int(B[B.day == B.day.min()].id.nunique()),
                       "repairs per 10 person-days": out["activity"]["repairing buildings"]}
    # exchange
    g = E[E.kind == "give"]
    gx = sum(1 for r in g.itertuples() if H_(r.day, r.actor) and H_(r.day, r.target) and H_(r.day, r.actor) != H_(r.day, r.target))
    st = E[E.kind == "store"].text.astype(str)
    pm = Mg[Mg["to"].notna() & (Mg["to"] != "")]
    px = sum(1 for r in pm.itertuples() if H_(r.day, r.frm) and H_(r.day, r.to) and H_(r.day, r.frm) != H_(r.day, r.to))
    out["exchange"] = {"gifts": per(len(g)), "gifts to another household": gx, "use granted": int((E.kind == "grant").sum()),
                       "teaching days": int((E.kind == "teach").sum()), "taken in for the night": int((E.kind == "host").sum()),
                       "took from a store": per(st.str.contains(" took ").sum()), "put into a store": per(st.str.contains(" put ").sum()),
                       "messages": per(len(Mg)), "private messages to another household": px, "thefts": int((E.kind == "theft").sum())}
    return out


def lastday(run, five):
    if five:
        return int(pd.read_parquet(f"{HF}/{run}/views/people_days.parquet", columns=["day"]).day.max())
    return sum(1 for _ in open(f"{M}/{run}/days.jsonl")) - 1


def main():
    res = []
    for w, s, a, b in PAIRS:
        D = min(lastday(a, 0), lastday(b, 1))
        res.append({"world": w, "setup": s, "run56": a, "run55": b, "day": D, "56": measure(a, 0, D), "55": measure(b, 1, D)})
    json.dump(res, open("/home/user/Cybertron2/docs/review/39_monoculture/gains_56.json", "w"), indent=1)
    for w in ("Fallowmere", "The Scattering"):
        rs = [r for r in res if r["world"] == w]
        print(f"\n## {w}\n\n| measure | " + " | ".join(f"{r['setup']} (to day {r['day']}) 5.6 / 5.5" for r in rs) + " |")
        print("|---" * (len(rs) + 1) + "|")
        for sec in ("activity", "food held", "births", "movement", "building", "exchange"):
            for k in rs[0]["56"][sec]:
                print(f"| {sec}: {k} | " + " | ".join(f"{r['56'][sec][k]} / {r['55'][sec][k]}" for r in rs) + " |")
        print("| person-days | " + " | ".join(f"{r['56']['person-days']} / {r['55']['person-days']}" for r in rs) + " |")


if __name__ == "__main__":
    main()
