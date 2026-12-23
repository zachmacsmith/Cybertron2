"""Wealdmarch runs 10 to 13: did any people take in more land, or only work the same land better, and did any household go to live
somewhere new (Zach, 23 Dec: "But are they expanding the land etc or just working the sane land better? Has any family considered or
tried to explore new place and set up residence?").

For each run and people, from the dawn checkpoints at day 1 and the last common day: the field land each people holds (parcels
claimed by its households, field cover, their size), how much of it is sown or was cropped, land newly claimed since day 1; the
places where its households hold a building, and where its people slept; from the run.db events: claims, buildings begun, new
households; from turns.jsonl: clearing, ploughing and claiming acts, journeys to places no household of the people lives in, and
how often the heads' words speak of settling or moving somewhere new.

    python3 docs/review/40_bicultural/weald56_land.py      (prints; writes weald56_land.json)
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
sys.argv = sys.argv[:1]
import weald56_paused as W  # noqa: E402

ROOT = "/home/user/mono1"
SETTLE = re.compile(r"(?i)\b(settle (?:at|in|there|on|by|a new)|new home|new village|new settlement|move (?:our|the) (?:house|household)|"
                    r"found a (?:new )?household|set up (?:house|home)|build a (?:new )?house (?:at|in)|go and live|move there|"
                    r"live (?:at|in) (?:eastvale|westvale|oakholt|fowlmere|[A-Z][a-z]+vale))")


def world(path, day):
    db = sqlite3.connect(f"file:{os.path.join(path, 'run.db')}?mode=ro", uri=True)
    row = db.execute("select z from checkpoints where step=? order by rowid desc limit 1", (f"d{day}.dawn",)).fetchone()
    return json.loads(zlib.decompress(row[0]))["world"]


def land(w, people_of):
    out = {p: {"field parcels": 0, "field size": 0.0, "sown parcels": 0, "cropped before": 0, "parcels held": set(),
               "building places": set(), "households": 0} for p in ("Ashfolk", "Reedfolk")}
    held = collections.defaultdict(set)
    for c in (w.get("claims") or {}).values():
        t = c.get("thing") or []
        if c.get("until") is not None and c["until"] < w.get("day", 0):
            continue
        p = people_of.get(c.get("claimant"))
        if not p or len(t) != 2:
            continue
        if t[0] == "parcel":
            held[p].add(t[1])
        if t[0] == "building" and c.get("grounds") not in ("granted", "disputed"):
            b = w["buildings"].get(t[1]) or {}
            if b.get("node"):
                out[p]["building places"].add(b["node"])
    for p in out:
        out[p]["parcels held"] = held[p]
        for pid in held[p]:
            x = w["parcels"].get(pid) or {}
            if x.get("cover") == "field":
                out[p]["field parcels"] += 1
                out[p]["field size"] += float(x.get("size") or 0)
                out[p]["sown parcels"] += bool(x.get("crop"))
                out[p]["cropped before"] += bool(x.get("last_crop") or x.get("crop"))
    for iid, inst in w["institutions"].items():
        if inst.get("kind") == "household" and people_of.get(iid):
            out[people_of[iid]]["households"] += 1
    return out


def main():
    upto = min(json.loads(open(os.path.join(ROOT, r, "days.jsonl")).readlines()[-1])["day"] for r in W.RUNS)
    res = {}
    for run, (short, _, heads) in W.RUNS.items():
        path = os.path.join(ROOT, run)
        spec = json.load(open(os.path.join(path, "run.json")))["spec"]
        people_of = {h: p for p in ("Ashfolk", "Reedfolk") for h in spec["peoples"][p]}
        w1, wn = world(path, 1), world(path, upto)
        for iid in wn["institutions"]:                                        # a household founded in the run: its founders' people
            if iid not in people_of and wn["institutions"][iid].get("kind") == "household":
                mem = wn["institutions"][iid].get("members") or []
                ps = [people_of.get(next((h for h, i in wn["institutions"].items() if m in (i.get("members") or []) and h in people_of), None)) for m in mem]
                people_of[iid] = next((x for x in ps if x), None)
        L1, Ln = land(w1, people_of), land(wn, people_of)
        homes = {p: L1[p]["building places"] for p in L1}
        db = sqlite3.connect(f"file:{os.path.join(path, 'run.db')}?mode=ro", uri=True)
        hh_of = {}
        trips = {p: collections.Counter() for p in L1}
        acts = {p: collections.Counter() for p in L1}
        talk = {p: [0, 0] for p in L1}
        examples = {p: [] for p in L1}
        for line in open(os.path.join(path, "turns.jsonl")):
            try:
                t = json.loads(line)
            except ValueError:
                continue
            if t["day"] > upto:
                continue
            p = people_of.get(t["household"])
            if not p:
                continue
            hh_of[t["agent"]] = t["household"]
            if t.get("at") and t["at"] not in homes[p]:
                trips[p][t["at"]] += 1
            seq = list(t.get("plan") or []) + [a for w in t.get("talk") or [] if isinstance(w.get("reply"), dict)
                                               for a in (w["reply"].get("actions") or [])]
            for a in seq:
                do = (a.get("do") or "") if isinstance(a, dict) else ""
                if do in ("clear", "plough", "claim", "found", "build", "fence", "travel", "go"):
                    acts[p][do] += 1
            if "haiku" not in t["model"]:
                txt = " ".join(json.dumps(w.get("reply")) for w in t.get("talk") or [])
                talk[p][0] += 1
                hits = SETTLE.findall(txt)
                talk[p][1] += len(hits)
                if hits and len(examples[p]) < 2:
                    m = SETTLE.search(txt)
                    examples[p].append(f"day {t['day']} {t['agent']}: ...{txt[max(0, m.start() - 160):m.end() + 160]}...")
        ev = {p: collections.Counter() for p in L1}
        claims_text = {p: [] for p in L1}
        for day, kind, actor, text in db.execute("select day, kind, actor, text from events where kind in ('claim','household','build') and day>0 and day<=?", (upto,)):
            p = people_of.get(hh_of.get(actor))
            if p:
                ev[p][kind] += 1
                if kind == "claim" and len(claims_text[p]) < 4:
                    claims_text[p].append(f"day {day}: {text}")
        res[run] = {}
        print(f"\n===== {short} (to day {upto})")
        for p in ("Ashfolk", "Reedfolk"):
            a, b = L1[p], Ln[p]
            new = sorted(b["parcels held"] - a["parcels held"])
            row = {"heads": heads[p], "field parcels d1": a["field parcels"], f"field parcels d{upto}": b["field parcels"],
                   "field size d1": a["field size"], f"field size d{upto}": b["field size"], f"sown parcels d{upto}": b["sown parcels"],
                   f"fields ever cropped d{upto}": b["cropped before"], "parcels newly held": len(new),
                   "building places d1": sorted(a["building places"]), f"building places d{upto}": sorted(b["building places"]),
                   "households d1": a["households"], f"households d{upto}": b["households"], "acts": dict(acts[p]),
                   "events": dict(ev[p]), "claims": claims_text[p], "turns away from home places": dict(trips[p].most_common(6)),
                   "head turns": talk[p][0], "head words of settling/moving": talk[p][1], "examples": examples[p]}
            res[run][p] = row
            print(f"-- {p}, {heads[p]} heads")
            for k, v in row.items():
                if k != "heads":
                    print(f"   {k}: {v}")
    json.dump(res, open(os.path.join(HERE, "weald56_land.json"), "w"), indent=1, default=list)


if __name__ == "__main__":
    main()
