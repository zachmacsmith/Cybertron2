"""What the 5.6 runs keep and pass to their children against the 5.5 runs (Zach, 22 Dec: "Are the 5.6 models keeping different
memories / the new generations getting qualitatively or quantitatively different things passed down?"). Read for every run the
same way, from its journal's dawn checkpoint on a common day (Fallowmere day 59, the Scattering day 49, or a run's last dawn if it
died out before), so the restored 5.5 runs and the 5.6 runs are counted alike:
  the young      people born in the run and alive then: the kept lines given them by others ("from X"), their crafts and the source the
                 engine wrote on each (everyday, their upbringing, taught by someone, from watching; and those only heard of), their childhood record
  everyone       the memory each wrote last night (words), their kept lines (their own and given), crafts held
  the run        lessons taught (events of kind "teach") and kept lines given (the young's kept lines "from X") to that day
Writes inheritance_56.json and prints a table and samples of what was passed.

    python3 docs/review/39_monoculture/inheritance_56.py
"""
import collections
import json
import os
import re
import sqlite3
import sys
import zlib
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from knowledge_passed import topic  # noqa: E402

ROOT = "/home/user/mono1"
RUNS = {"m1b_opus56": 59, "m1b_opus55": 59, "m1b_sonnet56": 59, "m1b_sonnet55": 59, "m1b_haiku55": 59,
        "m5_opus56": 49, "m5_opus55": 49, "m5_sonnet56": 49, "m5_sonnet55": 49, "m5_haiku55": 49}


def words(t):
    return len(re.findall(r"\w+", t or ""))


def read(run):
    day = RUNS[run]
    db = sqlite3.connect(f"file:{ROOT}/{run}/run.db?mode=ro", uri=True)
    best = {}
    for step, att in db.execute("select step, attempt from checkpoints where step like '%.dawn' order by rowid"):
        best[int(step[1:].split(".")[0])] = (step, att)
    day = max(d for d in best if d <= day)
    # a run that died out: its last dawn with anyone living
    while True:
        w = json.loads(zlib.decompress(db.execute("select z from checkpoints where step=? and attempt=?", best[day]).fetchone()[0]))["world"]
        if any(p["alive"] for p in w["people"].values()) or day == 0:
            break
        day -= 1
    living = [n for n, p in w["people"].items() if p["alive"]]
    young = [n for n in living if w["people"][n].get("born") is not None and int(w["people"][n]["born"]) >= 0]
    mind, know = w.get("mind") or {}, w.get("know") or {}
    out = {"day": day, "alive": len(living), "young": len(young), "per_young": [], "everyone": [], "passed": [],
           "teach_events": db.execute("select count(*) from events where kind='teach' and day<=?", (day,)).fetchone()[0],
           "teach_texts": [t for (t,) in db.execute("select text from events where kind='teach' and day<=? limit 400", (day,))]}
    for n in living:
        m = mind.get(n) or {}
        lines = (m.get("kept") or {}).get("lines") or []
        given = [x for x in lines if str(x.get("source") or "").startswith("from ")]
        own = [x for x in lines if x.get("source") == "own"]
        kn = {c: v for c, v in (know.get(n) or {}).items() if isinstance(v, dict)}
        crafts = {c: v for c, v in kn.items() if v.get("level") in ("rough", "capable", "known")}
        def where(v):                                                    # the source the engine wrote on the craft
            s = str(v.get("source") or "")
            return ("upbringing" if "upbringing" in s else "a lesson" if s.startswith("taught by") else
                    "watching" if s.startswith("from watching") else "everyday" if not s else "other")
        src = collections.Counter(where(v) for v in crafts.values())
        aware = collections.Counter("grew up watching" if "grew up watching" in str(v.get("source")) else "heard of"
                                    for v in kn.values() if v.get("level") == "aware")
        rec = {"name": n, "stage": w["people"][n]["stage"], "memory_words": words((m.get("memory") or {}).get("text")),
               "kept": len(lines), "given": len(given), "own": len(own), "given_words": sum(words(x["text"]) for x in given),
               "crafts": len(crafts), "craft_src": dict(src), "aware": dict(aware), "childhood": len(m.get("childhood") or [])}
        out["everyone"].append(rec)
        if n in young:
            out["per_young"].append(rec)
            for x in given:
                out["passed"].append({"to": n, "from": x["source"][5:], "day": x.get("day"), "text": x["text"],
                                      "topic": topic(x["text"])})
    return run, out


def mean(xs):
    return round(sum(xs) / len(xs), 1) if xs else None


def main():
    with Pool(len(RUNS)) as pool:
        data = dict(pool.map(read, RUNS))
    json.dump(data, open(os.path.join(HERE, "inheritance_56.json"), "w"), indent=1)
    print("run | day | alive | young | lessons taught (run) | lines given to the young (each) | words given (each) | young's crafts "
          "(each; everyday/upbringing/lesson/watching; aware of) | memory words: young, grown | grown's kept lines (own)")
    for run, d in data.items():
        y, g = d["per_young"], [e for e in d["everyone"] if e not in d["per_young"]]
        src = collections.Counter()
        for e in y:
            src.update(e["craft_src"])
        n = max(1, len(y))
        print(f"{run} | {d['day']} | {d['alive']} | {d['young']} | {d['teach_events']} | {mean([e['given'] for e in y])} | "
              f"{mean([e['given_words'] for e in y])} | {mean([e['crafts'] for e in y])} ("
              + "/".join(f"{src[k] / n:.1f}" for k in ("everyday", "upbringing", "a lesson", "watching")) + f"; aware of "
              f"{mean([sum(e['aware'].values()) for e in y])}) | "
              f"{mean([e['memory_words'] for e in y])}, {mean([e['memory_words'] for e in g])} | "
              f"{mean([e['kept'] for e in g])} ({mean([e['own'] for e in g])})")
    print("\nTOPICS of lines given to the young (share of lines)")
    for run, d in data.items():
        c = collections.Counter(p["topic"] for p in d["passed"])
        tot = max(1, sum(c.values()))
        print(f"{run}: {sum(c.values())} lines: " + ", ".join(f"{k} {100 * v / tot:.0f}%" for k, v in c.most_common()))


if __name__ == "__main__":
    main()
