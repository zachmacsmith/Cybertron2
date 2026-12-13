"""Narrowdale, runs 9 and 10 (Fable heads against Opus heads) with runs 7 and 8 (Opus heads against Haiku) for reference, to a common
last day (Zach, 13 Dec: "compare where they are getting food from. Then, examine the dependencies the world was designed for and if
they are taking place. Also, look into which new couples are getting formed"):

1. food taken in by each people, by source (food_sources.ledger), days 0 to the common day;
2. the design's dependencies (proposals/bicultural_world_2.md §5): every exchange that crosses the peoples (trade, gift, hosting, a
   grant of a building, theft, taking from another's house, working another's beasts), by the good, and the chains each people ran
   (who milled, baked, smelted, burned charcoal, smoked);
3. couples: every partnership made or ended (household events), and each birth's father and mother, by people.

    python3 docs/review/40_bicultural/links.py [/home/user/mono1]

Writes narrowdale_links.md and .json.
"""
import collections
import json
import os
import re
import sqlite3
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import food_sources as F  # noqa: E402
import marchwater_charts as M  # noqa: E402

ROOT = sys.argv[1] if len(sys.argv) > 1 else "/home/user/mono1"
_, PEOPLES = M.WORLDS["narrowdale"]
RUNS = {"run 9": ("narrowdale_9_ash-heads-fable52_reed-heads-opus55", {"Ashfolk": "Fable heads", "Reedfolk": "Opus heads"}),
        "run 10": ("narrowdale_10_ash-heads-opus55_reed-heads-fable52", {"Ashfolk": "Opus heads", "Reedfolk": "Fable heads"}),
        "run 7": ("narrowdale_7_ash-heads-opus55_reed-haiku55", {"Ashfolk": "Opus heads", "Reedfolk": "Haiku"}),
        "run 8": ("narrowdale_8_ash-haiku55_reed-heads-opus55", {"Ashfolk": "Haiku", "Reedfolk": "Opus heads"})}
PEOPLE_OF = {h: p for p, hs in PEOPLES.items() for h in hs}
GOODS = [("copper", r"copper|hook|pan\b"), ("charcoal", r"charcoal"), ("flour, bread", r"flour|bread"), ("grain, beans", r"grain|beans"),
         ("milk, cheese", r"milk|cheese|butter"), ("salt", r"salt\b"), ("fish", r"fish|eel|salmon"),
         ("withies, traps, nets, lines", r"withies|trap|net|line|rod"), ("meat, hides, weapons", r"meat|hide|weapon"),
         ("oxen, plough", r"oxen|plough"), ("firewood, timber", r"firewood|timber|wood")]
CHAINS = [("milling", r"milling"), ("baking", r"baking"), ("smelting copper", r"smelting"), ("copper tools", r"copper hand tool|copper"),
          ("charcoal", r"charcoal"), ("smoking, drying fish", r"fish over|hanging fish"), ("smoking, drying meat", r"meat over"),
          ("salt", r"salt|brine"), ("cheese", r"cheese|curd"), ("traps, nets, lines", r"trap|net|line|rod")]


def good_of(text):
    return next((g for g, pat in GOODS if re.search(pat, text)), "other")


def world_at_last(db):
    s, a = db.execute("select step, attempt from checkpoints where step like '%.dawn' order by rowid desc limit 1").fetchone()
    return json.loads(zlib.decompress(db.execute("select z from checkpoints where step=? and attempt=?", (s, a)).fetchone()[0]))["world"]


def analyse(run, end):
    db = sqlite3.connect(f"file:{run}/run.db?mode=ro", uri=True)
    w = world_at_last(db)
    hh_of_turn = {}
    for line in open(os.path.join(run, "turns.jsonl")):
        t = json.loads(line)
        hh_of_turn[t["agent"]] = t.get("household")

    def people(n, seen=()):
        x = w["people"].get(n) or {}
        mum = next((q for q in x.get("parents") or [] if (w["people"].get(q) or {}).get("sex") == "f"), None)
        if mum and mum not in seen:
            return people(mum, seen + (n,))
        return PEOPLE_OF.get(x.get("born_line")) or PEOPLE_OF.get(hh_of_turn.get(n))

    def house_people(text):
        m = re.search(r"(\w+) (?:House|Byre|Mill|Forge|Smokehouse|Cellar)", text)
        return PEOPLE_OF.get(m.group(1)) if m else None

    # 1. food
    inc, _, out, pn, _, last = F.ledger(run, PEOPLES)
    seasons = (end + 1) // 8                                             # whole seasons only, the same days in every run
    food = {}
    for p in PEOPLES:
        tot = collections.Counter()
        for s in range(seasons):
            for src, v in inc[p][s].items():
                tot[src] += v
        nights = sum(pn[p][s] for s in range(seasons))
        eaten = sum(out[p][s].get("eaten", 0) for s in range(seasons))
        hungry = sum(out[p][s].get("hungry nights", 0) for s in range(seasons))
        food[p] = {"by_source": {k: round(v) for k, v in tot.items()}, "taken_in": round(sum(tot.values())), "person_nights": nights,
                   "eaten": round(eaten), "hungry_nights": hungry}

    # 2. exchanges across the peoples, and the chains each people ran
    cross, within, chains, examples = collections.Counter(), collections.Counter(), collections.Counter(), collections.defaultdict(list)
    partners, births = [], []
    for day, kind, actor, target, text in db.execute(
            "select day, kind, actor, target, text from events where day<=? and kind in "
            "('trade','give','host','grant','theft','take','use','make','household','claim') order by id", (end,)):
        text = text or ""
        pa = people(actor) if actor else None
        if kind == "make":
            for c, pat in CHAINS:
                if re.search(pat, text) and "went wrong" not in text and pa:
                    chains[(pa, c)] += 1
                    break
            continue
        if kind == "household":
            m = re.match(r"(\w+) and (\w+) (are partners now|have parted)", text)
            if m:
                a, b = m.group(1), m.group(2)
                partners.append({"day": day, "a": a, "a_people": people(a), "b": b, "b_people": people(b),
                                 "a_household": hh_of_turn.get(a), "b_household": hh_of_turn.get(b),
                                 "event": "partners" if "partners" in m.group(3) else "parted"})
            continue
        if kind == "grant":
            m = re.search(r"let (\w+) use", text)
            pb = PEOPLE_OF.get(m.group(1)) or people(m.group(1)) if m else None
        elif kind in ("take", "theft", "use"):
            pb = house_people(text) or (PEOPLE_OF.get(re.search(r"the (\w+) (?:oxen|cattle|sheep|pigs|goats)", text).group(1))
                                        if re.search(r"the (\w+) (?:oxen|cattle|sheep|pigs|goats)", text) else None)
            pb = pb or (people(target) if target else None)
        else:
            pb = people(target) if target else None
        if not pa or not pb:
            continue
        g = "shelter" if kind in ("host", "grant") else good_of(text)
        key = (kind, g, pa, pb)
        (cross if pa != pb else within)[key] += 1
        if pa != pb and len(examples[(kind, g)]) < 3:
            examples[(kind, g)].append(f"day {day}: {text[:140]}")
    for d in (json.loads(x) for x in open(os.path.join(run, "days.jsonl"))):
        if d["day"] > end:
            break
        for b in (d.get("life") or {}).get("births") or []:
            kid = w["people"].get(b["child"]) or {}
            dad = next((q for q in kid.get("parents") or [] if q != b["mother"]), None)
            births.append({"day": d["day"], "child": b["child"], "mother": b["mother"], "mother_people": people(b["mother"]),
                           "mother_household": hh_of_turn.get(b["mother"]), "father": dad,
                           "father_people": people(dad) if dad else None, "father_household": hh_of_turn.get(dad)})
    return {"food": food, "cross": cross, "within": within, "chains": chains, "examples": examples, "partners": partners,
            "births": births, "last": last}


def main():
    lasts = {}
    for k, (run, _) in RUNS.items():
        lasts[k] = json.loads(open(os.path.join(ROOT, run, "days.jsonl")).readlines()[-1])["day"]
    end = min(lasts[k] for k in ("run 9", "run 10"))
    res = {k: analyse(os.path.join(ROOT, run), end) for k, (run, _) in RUNS.items()}
    md = [f"# Narrowdale: food, the designed dependencies, and couples (runs 9, 10; runs 7, 8 for reference), days 0-{end}\n",
          "Written by links.py. Each people's setup: the model of its heads; everyone else is Haiku 5.5.\n",
          f"## 1. Food taken in, by source, days 0-{8 * ((end + 1) // 8) - 1} (whole seasons; nights' meals; per person-night in brackets)\n",
          "| Run | People | Setup | " + " | ".join(F.SOURCES) + " | taken in | eaten | hungry nights |",
          "|---" * (len(F.SOURCES) + 6) + "|"]
    for k, r in res.items():
        for p in PEOPLES:
            f, n = r["food"][p], max(1, r["food"][p]["person_nights"])
            md.append(f"| {k} | {p} | {RUNS[k][1][p]} | " + " | ".join(
                f"{f['by_source'].get(s, 0)}" for s in F.SOURCES) + f" | {f['taken_in']} ({f['taken_in'] / n:.2f}) | {f['eaten']} | "
                f"{f['hungry_nights']} |")
    md.append("\n## 2. Exchanges across the peoples, by kind and good (giver's people to receiver's)\n")
    md.append("| Run | Kind | Good | Ash to Reed | Reed to Ash |\n|---|---|---|---|---|")
    for k, r in res.items():
        keys = sorted({(kd, g) for kd, g, _, _ in r["cross"]})
        if not keys:
            md.append(f"| {k} | none | | | |")
        for kd, g in keys:
            md.append(f"| {k} | {kd} | {g} | {r['cross'].get((kd, g, 'Ashfolk', 'Reedfolk'), 0)} | "
                      f"{r['cross'].get((kd, g, 'Reedfolk', 'Ashfolk'), 0)} |")
    md.append("\nExamples:\n")
    for k, r in res.items():
        for (kd, g), ex in sorted(r["examples"].items()):
            md.append(f"- {k}, {kd}, {g}: " + "; ".join(ex))
    md.append("\n## 3. Chains each people ran (acts that succeeded)\n")
    cs = [c for c, _ in CHAINS]
    md.append("| Run | People | Setup | " + " | ".join(cs) + " |\n" + "|---" * (len(cs) + 3) + "|")
    for k, r in res.items():
        for p in PEOPLES:
            md.append(f"| {k} | {p} | {RUNS[k][1][p]} | " + " | ".join(str(r["chains"].get((p, c), 0)) for c in cs) + " |")
    md.append("\n## 4. Couples formed and parted\n")
    for k, r in res.items():
        md.append(f"**{k}** ({RUNS[k][1]['Ashfolk']} Ashfolk, {RUNS[k][1]['Reedfolk']} Reedfolk):\n")
        for e in r["partners"]:
            md.append(f"- day {e['day']}: {e['a']} ({e['a_household']}, {e['a_people']}) and {e['b']} ({e['b_household']}, "
                      f"{e['b_people']}) {'became partners' if e['event'] == 'partners' else 'parted'}"
                      + (" (across the peoples)" if e["a_people"] != e["b_people"] else ""))
        if not r["partners"]:
            md.append("- none")
        md.append("")
    md.append("## 5. Births by parents\n")
    for k, r in res.items():
        pairs = collections.Counter((b["mother"], b["mother_household"], b["father"], b["father_household"],
                                     b["mother_people"] != b["father_people"]) for b in r["births"])
        md.append(f"**{k}**: {len(r['births'])} births, {sum(1 for b in r['births'] if b['mother_people'] != b['father_people'])} "
                  "with parents of different peoples\n")
        for (m, mh, f, fh, x), n in sorted(pairs.items(), key=lambda z: -z[1]):
            md.append(f"- {m} ({mh}) and {f} ({fh}): {n}" + (" (across the peoples)" if x else ""))
        md.append("")
    open(os.path.join(HERE, "narrowdale_links.md"), "w").write("\n".join(md) + "\n")
    js = {k: {"food": r["food"], "partners": r["partners"], "births": r["births"],
              "cross": [[*key, v] for key, v in r["cross"].items()], "within": [[*key, v] for key, v in r["within"].items()],
              "chains": [[*key, v] for key, v in r["chains"].items()]} for k, r in res.items()}
    json.dump({"end": end, "runs": js}, open(os.path.join(HERE, "narrowdale_links.json"), "w"), indent=1)
    print("\n".join(md))


if __name__ == "__main__":
    main()
