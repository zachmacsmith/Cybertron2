"""What knowledge passed on in the runs and what seeded knowledge did not (Zach, 29 Nov): crafts taught (lessons), lines passed to
children in care, kept lines kept, dropped and added by the end, and seeded crafts never used.

    python3 docs/review/39_monoculture/knowledge_passed.py [/home/user/mono1]
"""
import collections
import json
import os
import re
import sqlite3
import sys
import zlib

RUNS = ["m1b_opus55", "m1b_sonnet55", "m1b_haiku55", "m5_opus55", "m5_sonnet55", "m5_haiku55", "m5_sonnet5", "m5_sonnet45", "m5_haiku45",
        "marchwater_1_ash-sonnet55_reed-haiku55", "marchwater_2_ash-haiku55_reed-sonnet55", "narrowdale_1_ash-haiku55_reed-opus55",
        "narrowdale_2_ash-opus55_reed-haiku55", "craftcmp_old", "craftcmp_new"]
TOPIC = [("winter and stores", r"winter|store|hungry time|by autumn|lay in|keep back|seed"),
         ("care of the young", r"child|baby|mind|feed (him|her)|care"),
         ("fishing and traps", r"fish|eel|trap|weir|net|line|rod|angle"),
         ("hunting and snares", r"snare|hunt|deer|hare|boar|stalk"),
         ("farming", r"sow|reap|plough|barley|rye|field|hoe|weed"),
         ("herd and dairy", r"cow|milk|cheese|herd|calf|cattle|hay"),
         ("keeping food", r"smoke|dry|dried|salt|spoil|rot|cure"),
         ("danger and the house", r"wolf|wolves|fox|rat|door|bar |fire|hearth|cold"),
         ("people and the goal", r"partner|score|ashfolk|reedfolk|people|household|family")]


def topic(t):
    low = t.lower()
    return next((name for name, pat in TOPIC if re.search(pat, low)), "other")


def last_world(run):
    db = sqlite3.connect(os.path.join(run, "run.db"))
    z = db.execute("select z from checkpoints where step like '%.dawn' order by rowid desc").fetchone()[0]
    return json.loads(zlib.decompress(z))["world"]


def main(root="/home/user/mono1"):
    lessons, passed, ptopic, kept_src, crafts_seed, crafts_used = (collections.Counter() for _ in range(6))
    passed_kept = passed_n = 0
    own_topic = collections.Counter()
    examples = collections.defaultdict(list)
    for r in RUNS:
        run = os.path.join(root, r)
        if not os.path.exists(os.path.join(run, "days.jsonl")):
            continue
        spec = json.load(open(os.path.join(run, "run.json")))["spec"]
        for d in map(json.loads, open(os.path.join(run, "days.jsonl"))):
            teach = {(x["by"], x["to"], x["tech"]) for x in d.get("teaching") or []}
            for x in d.get("learning") or []:
                if (x["from"], x["by"], x["tech"]) in teach:
                    lessons[x["tech"]] += 1
            for p in (d.get("care") or {}).get("passed") or []:
                passed_n += 1
                passed_kept += bool(p.get("kept"))
                ptopic[topic(p["text"])] += 1
                if len(examples[topic(p["text"])]) < 2:
                    examples[topic(p["text"])].append(p["text"][:150])
        w = last_world(run)
        for n, a in (spec.get("agents") or {}).items():
            seeded = {(k.get("text") if isinstance(k, dict) else k): (k.get("source") if isinstance(k, dict) else "seeded")
                      for k in a.get("kept") or []}
            for c, v in (a.get("knows") or {}).items():
                if isinstance(v, dict) and v.get("level") in ("rough", "capable", "known"):
                    crafts_seed[c] += 1
            m = (w.get("mind") or {}).get(n)
            if not m or not w["people"].get(n, {}).get("alive"):
                continue
            now = [x["text"] for x in (m.get("kept") or {}).get("lines") or []]
            for text, src in seeded.items():
                kept_src[(src or "seeded", "kept" if any(text and text[:60] in t for t in now) else "dropped")] += 1
            for x in (m.get("kept") or {}).get("lines") or []:
                if x.get("source") == "own":
                    own_topic[topic(x["text"])] += 1
        for x in open(os.path.join(run, "turns.jsonl")):
            t = json.loads(x)
            for a in t.get("plan") or []:
                for c in {a.get("what") if a.get("do") in ("make", "work", "gather", "build", "fit") else a.get("do"),
                          a.get("method"), a.get("fitting"), a.get("what")} - {None, ""}:
                    crafts_used[str(c)] += 1                                   # a set's method, a fitting, a building's kind too
            for res in t.get("results") or []:                                  # and what the results say was made or set
                for c in crafts_seed:
                    if res.startswith(("You made", "You set", "You built", "You fitted")) and c in res:
                        crafts_used[c] += 1
    print("LESSONS (a craft taught and learned the same day), by craft:", dict(lessons.most_common()))
    print(f"\nLINES PASSED TO CHILDREN: {passed_n}, kept by the child {passed_kept}")
    for k, v in ptopic.most_common():
        print(f"   {v:4} {k}: e.g. {examples[k][:1]}")
    print("\nSEEDED KEPT LINES at the end (living founders), by source: kept / dropped")
    for src in sorted({s for s, _ in kept_src}):
        k, d = kept_src[(src, "kept")], kept_src[(src, "dropped")]
        print(f"   {src:24} kept {k:4}  dropped {d:4}  ({100 * d / max(1, k + d):.0f}% dropped)")
    print("\nLINES PEOPLE WROTE THEMSELVES, by topic:", dict(own_topic.most_common()))
    never = sorted(c for c in crafts_seed if crafts_used.get(c, 0) == 0)
    print(f"\nSEEDED CRAFTS (held at rough or better by someone): {len(crafts_seed)}; never once used: {len(never)}")
    print("   never used:", never)
    print("   most used:", [(c, crafts_used[c]) for c in sorted(crafts_seed, key=lambda c: -crafts_used.get(c, 0))[:15]])


if __name__ == "__main__":
    main(*sys.argv[1:2])
