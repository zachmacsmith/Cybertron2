"""Exchanges between different households, within each people and across (Zach, 14 Dec: "Is there much coordination / trade
etc between households of the same ppl? Or couples forming?"). Runs as links.RUNS, to day 51. Work on a field another household holds or
also claims is counted apart (mostly East Field, which a Smith and a Forester claim in part each). Prints; nothing written.

    python3 docs/review/40_bicultural/between_households.py
"""
import sys, json, sqlite3, re, collections
sys.path.insert(0, "/home/user/Cybertron2/docs/review/40_bicultural")
import links as L
END = 51
for k, (run, setup) in L.RUNS.items():
    run = "/home/user/mono1/" + run
    hh = {}
    for line in open(run + "/turns.jsonl"):
        t = json.loads(line); hh[t["agent"]] = t.get("household")
    db = sqlite3.connect(f"file:{run}/run.db?mode=ro", uri=True)
    ex = collections.Counter(); work = collections.Counter(); goods = collections.defaultdict(collections.Counter)
    for day, kind, actor, target, text in db.execute("select day,kind,actor,target,text from events where day<=? and kind in ('trade','give','host','grant','theft','take','use','work')", (END,)):
        ha = hh.get(actor)
        if not ha: continue
        if kind == "work":
            m = re.search(r"which the (\w+)s? (?:hold|also claim)", text or "")
            if m:
                hb = m.group(1).rstrip("s")
                hb = next((h for h in L.PEOPLE_OF if h.startswith(hb)), None)
                if hb and hb != ha: work[(L.PEOPLE_OF[ha], L.PEOPLE_OF[ha] == L.PEOPLE_OF.get(hb))] += 1
            continue
        if kind == "grant":
            m = re.search(r"let (\w+) use", text); x = m.group(1) if m else None
            hb = x if x in L.PEOPLE_OF else hh.get(x)
        elif kind in ("take", "theft", "use"):
            m = re.search(r"(\w+) (?:House|Byre)|the (\w+) (?:oxen|cattle)", text)
            hb = (m.group(1) or m.group(2)) if m else hh.get(target)
        else:
            hb = hh.get(target)
        if not hb or hb == ha or hb not in L.PEOPLE_OF: continue
        same = L.PEOPLE_OF[ha] == L.PEOPLE_OF[hb]
        ex[(L.PEOPLE_OF[ha], same, kind)] += 1
        goods[(L.PEOPLE_OF[ha], same)][("shelter" if kind in ("host", "grant") else L.good_of(text))] += 1
    print(f"== {k} (Ash {setup['Ashfolk']}, Reed {setup['Reedfolk']})")
    for p in ("Ashfolk", "Reedfolk"):
        for same in (True, False):
            kinds = {kd: n for (pp, s, kd), n in ex.items() if pp == p and s == same}
            print(f"  {p:8} {'own people, other household' if same else 'other people':28} total {sum(kinds.values()):3} {kinds}  goods {dict(goods[(p, same)].most_common(5))}  work on their fields {work[(p, same)]}")
    ag = sum(len(json.loads(l).get("agreements_made") or []) for l in open(run + "/days.jsonl") if json.loads(l)["day"] <= END)
    print("  agreements made", ag)
