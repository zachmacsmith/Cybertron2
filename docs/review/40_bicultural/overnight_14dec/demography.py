"""Demography across the main runs (overnight 14 Dec, for the world redesign and the conception odds' recalibration): survival by
household and by people, fertility (births per fertile woman-day) in peoples that held or grew against peoples that fell, the founding
age structure of each world, and what emptied each household that died out.

    python3 docs/review/40_bicultural/overnight_14dec/demography.py [--root /home/user/mono1] [--cache DIR] [--fresh] [--jobs 3]

Reads each run's dawn checkpoints (run.db, the latest attempt of each day, as household_food.by_household does), days.jsonl (the
life record: conceptions, births, deaths; meals missed), turns.jsonl (each person-day's results: "You spent N units trying for a
child with X", and refused tries) and state.json (each person's death day and cause). Nothing is written to a run. Per-run extracts
are cached (default: a folder under the system temp dir); --fresh reads the runs again.

Writes demography.md, demography.json, demography_fertility.png, demography_founders.png, demography_couples.png and
demography_deaths.png next to this file.

Definitions (all counted at dawn, a day's state, with that night's conceptions and births):
- fertile woman-day: a living woman whose stage is adult that dawn (life._try needs both partners adult; elders cannot conceive);
- partnered: her partner field names a living person; able: not pregnant and not inside her gap after a birth (life.may_conceive);
- a try: a person-day whose results hold "You spent N units trying for a child with X" (refused tries are counted apart);
- a mutual try: she tried with him and he with her that day (life._conceive needs both); eligible: also she was able and neither
  missed a meal that night (days.jsonl "missed"); expected conceptions: the sum of LIFE's chance over eligible mutual tries, with
  the units _conceive uses (the alphabetically first partner's entries against the other's first entry, the best of them, since
  each draw on a pair-night is the same keyed random number). Sleeping apart is not checked (no record of beds), so eligible
  tries can still fail for that reason;
- a woman's people: her mother's people, back to a founder's founding household (D5-16); her household: the institution she is a
  member of that dawn; births and conceptions go to the mother's people and household that dawn;
- thriving: the people's living count at the run's last dawn is at least its count at day 0; falling otherwise.
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import os
import re
import sqlite3
import sys
import tempfile
import zlib
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, REPO)
from cybertron2.engine.data import ITEMS, LIFE  # noqa: E402

FOOD = {i: float(v.get("food") or 0) for i, v in ITEMS.items() if float(v.get("food") or 0) > 0}
PEOPLES = {
    "narrowdale": {"Ashfolk": ["Smith", "Hayward", "Miller"], "Reedfolk": ["Forester", "Fisher", "Farmer"]},
    "marchwater": {"Ashfolk": ["Smith", "Miller", "Hayward", "Strand"], "Reedfolk": ["Mason", "Forester", "Fisher", "Farmer"]},
}
WORLD_NAME = {"narrowdale": "Narrowdale", "marchwater": "Marchwater", "fallowmere": "Fallowmere", "scattering": "the Scattering",
              "fallowmere_old": "Fallowmere (earlier build)"}
# key, folder, world, setup (by people for the bicultural worlds), note
RUNS = [
    ("ND1", "narrowdale_1_ash-haiku55_reed-opus55", "narrowdale", {"Ashfolk": "Haiku", "Reedfolk": "Opus"}, "earlier engine (before the plough fix on day 10), to day 45"),
    ("ND2", "narrowdale_2_ash-opus55_reed-haiku55", "narrowdale", {"Ashfolk": "Opus", "Reedfolk": "Haiku"}, "earlier engine, to day 45"),
    ("ND3", "narrowdale_3_ash-haiku55_reed-haiku55", "narrowdale", {"Ashfolk": "Haiku", "Reedfolk": "Haiku"}, "earlier engine, to day 45"),
    ("ND7", "narrowdale_7_ash-heads-opus55_reed-haiku55", "narrowdale", {"Ashfolk": "Opus heads", "Reedfolk": "Haiku"}, ""),
    ("ND8", "narrowdale_8_ash-haiku55_reed-heads-opus55", "narrowdale", {"Ashfolk": "Haiku", "Reedfolk": "Opus heads"}, ""),
    ("ND9", "narrowdale_9_ash-heads-fable52_reed-heads-opus55", "narrowdale", {"Ashfolk": "Fable heads", "Reedfolk": "Opus heads"}, ""),
    ("ND10", "narrowdale_10_ash-heads-opus55_reed-heads-fable52", "narrowdale", {"Ashfolk": "Opus heads", "Reedfolk": "Fable heads"}, "still running when read"),
    ("MW1", "marchwater_1_ash-sonnet55_reed-haiku55", "marchwater", {"Ashfolk": "Sonnet 5.5", "Reedfolk": "Haiku"}, "stopped at day 8"),
    ("MW2", "marchwater_2_ash-haiku55_reed-sonnet55", "marchwater", {"Ashfolk": "Haiku", "Reedfolk": "Sonnet 5.5"}, "stopped at day 7"),
    ("F-haiku55", "m1b_haiku55", "fallowmere", "Haiku 5.5", "seed 2311"),
    ("F-haiku55-s2312", "m1b_haiku55_s2312", "fallowmere", "Haiku 5.5", "seed 2312"),
    ("F-haiku55-s2313", "m1b_haiku55_s2313", "fallowmere", "Haiku 5.5", "seed 2313"),
    ("F-haiku55-s2314", "m1b_haiku55_s2314", "fallowmere", "Haiku 5.5", "seed 2314"),
    ("F-haiku55-s2315", "m1b_haiku55_s2315", "fallowmere", "Haiku 5.5", "seed 2315"),
    ("F-haiku55-s2316", "m1b_haiku55_s2316", "fallowmere", "Haiku 5.5", "seed 2316"),
    ("F-opus55", "m1b_opus55", "fallowmere", "Opus 5.5", "seed 2311"),
    ("F-sonnet55", "m1b_sonnet55", "fallowmere", "Sonnet 5.5", "seed 2311"),
    ("F-sonnet55-s2312", "m1b_sonnet55_s2312", "fallowmere", "Sonnet 5.5", "seed 2312"),
    ("F-sonnet55-s2313", "m1b_sonnet55_s2313", "fallowmere", "Sonnet 5.5", "seed 2313"),
    ("F-heads-opus", "mono_m1_heads", "fallowmere", "Opus heads", "29 Nov engine (W-216)"),
    ("F-heads-opus-orig", "mono_m1_heads_orig", "fallowmere", "Opus heads", "on the 5.5 arms' code (W-218)"),
    ("F-heads-fable", "mono_m1_heads_fable", "fallowmere", "Fable heads", "W-219"),
    ("F-haiku55-e29", "mono_m1_haiku55_e29", "fallowmere", "Haiku 5.5", "control on the 29 Nov engine (W-217)"),
    ("S-haiku45", "m5_haiku45", "scattering", "Haiku 4.5", "seed 2311"),
    ("S-haiku55", "m5_haiku55", "scattering", "Haiku 5.5", "seed 2311"),
    ("S-haiku55-s2312", "m5_haiku55_s2312", "scattering", "Haiku 5.5", "seed 2312"),
    ("S-haiku55-s2313", "m5_haiku55_s2313", "scattering", "Haiku 5.5", "seed 2313"),
    ("S-haiku55-s2314", "m5_haiku55_s2314", "scattering", "Haiku 5.5", "seed 2314"),
    ("S-haiku55-s2315", "m5_haiku55_s2315", "scattering", "Haiku 5.5", "seed 2315"),
    ("S-haiku55-s2316", "m5_haiku55_s2316", "scattering", "Haiku 5.5", "seed 2316"),
    ("S-opus55", "m5_opus55", "scattering", "Opus 5.5", "seed 2311"),
    ("S-sonnet45", "m5_sonnet45", "scattering", "Sonnet 4.5", "seed 2311"),
    ("S-sonnet5", "m5_sonnet5", "scattering", "Sonnet 5", "seed 2311"),
    ("S-sonnet55", "m5_sonnet55", "scattering", "Sonnet 5.5", "seed 2311"),
    ("S-sonnet55-s2312", "m5_sonnet55_s2312", "scattering", "Sonnet 5.5", "seed 2312"),
    ("S-sonnet55-s2313", "m5_sonnet55_s2313", "scattering", "Sonnet 5.5", "seed 2313"),
    ("S-heads-opus", "mono_m5_heads", "scattering", "Opus heads", "29 Nov engine (W-216)"),
    ("S-heads-opus-orig", "mono_m5_heads_orig", "scattering", "Opus heads", "on the 5.5 arms' code (W-218)"),
    ("S-heads-fable", "mono_m5_heads_fable", "scattering", "Fable heads", "W-225"),
    ("S-haiku55-e29", "mono_m5_haiku55_e29", "scattering", "Haiku 5.5", "control on the 29 Nov engine (W-217)"),
    ("F0-haiku45", "m1_haiku45", "fallowmere_old", "Haiku 4.5", "older Fallowmere, 9 days"),
    ("F0-haiku55", "m1_haiku55", "fallowmere_old", "Haiku 5.5", "older Fallowmere, 9 days"),
    ("F0-sonnet45", "m1_sonnet45", "fallowmere_old", "Sonnet 4.5", "older Fallowmere, 9 days"),
    ("F0-sonnet5", "m1_sonnet5", "fallowmere_old", "Sonnet 5", "older Fallowmere, 9 days"),
    ("F0-sonnet55", "m1_sonnet55", "fallowmere_old", "Sonnet 5.5", "older Fallowmere, 9 days"),
]
TRY_RE = re.compile(r"You spent (\d+) units? trying for a child with (\w+)")
REFUSED_RE = re.compile(r"Refused: try: ([^\n\\.;]+)")


# ---------------------------------------------------------------------------------------------------------------- extraction
def jsonl(path):
    out = []
    if not os.path.exists(path):
        return out
    with open(path) as f:
        for line in f:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:                                  # a run still writing: its last line may be cut
                pass
    return out


def extract(path):
    """One run's demographic record, small enough to cache."""
    spec = json.load(open(os.path.join(path, "run.json")))["spec"]
    days = {}
    for d in jsonl(os.path.join(path, "days.jsonl")):
        days[d["day"]] = d                                                # a day written twice (a resume): the last stands
    last = max(days)
    db = sqlite3.connect(f"file:{path}/run.db?mode=ro", uri=True)
    dawns = {}
    for step, att in db.execute("select step, attempt from checkpoints where step like '%.dawn' order by rowid"):
        dawns[int(step[1:].split(".")[0])] = (step, att)
    states, food, people = {}, {}, {}
    for day in sorted(dawns):
        if day > last + 1:
            continue
        w = json.loads(zlib.decompress(db.execute("select z from checkpoints where step=? and attempt=?", dawns[day]).fetchone()[0]))["world"]
        hh_of = {m: iid for iid, i in w["institutions"].items() if i.get("kind") == "household" for m in i.get("members") or []}
        st = {}
        for n, x in w["people"].items():
            if x.get("alive"):
                gap = x.get("gap_until") is not None and day < int(x["gap_until"])
                st[n] = [x.get("stage"), x.get("partner"), hh_of.get(n), x.get("pregnant") is not None, gap, x.get("at")]
        states[day] = st
        bhh = {}                                                          # food held at dawn by household, as household_food
        for c in (w.get("claims") or {}).values():
            t = c.get("thing") or []
            if len(t) == 2 and t[0] == "building" and c.get("grounds") not in ("granted", "disputed") and c.get("claimant") in w["institutions"]:
                if c.get("until") is None or c["until"] >= w.get("day", 0):
                    bhh.setdefault(t[1], c["claimant"])
        fd = collections.Counter()
        for c in w["containers"].values():
            if c.get("kind") == "carcass":
                continue
            h = hh_of.get(c.get("of")) if c.get("kind") == "hands" else bhh.get(c.get("of"))
            if h:
                fd[h] += sum(FOOD.get(i, 0.0) * float(q or 0) for i, q in (c.get("goods") or {}).items())
        food[day] = {h: round(v, 1) for h, v in fd.items()}
        for n, x in w["people"].items():
            people[n] = {k: x.get(k) for k in ("sex", "born", "died", "cause", "parents", "born_line", "alive", "model")}
    try:                                                                  # the final state: deaths on the last night
        s = json.load(open(os.path.join(path, "state.json")))
        s = s.get("world", s)
        if int(s.get("day", 0)) >= max(states):
            for n, x in s["people"].items():
                people[n] = {k: x.get(k) for k in ("sex", "born", "died", "cause", "parents", "born_line", "alive", "model")}
    except (OSError, json.JSONDecodeError, KeyError, ValueError):
        pass
    turns = {}
    for t in jsonl(os.path.join(path, "turns.jsonl")):
        turns[(t["day"], t["agent"])] = t                                 # a person-day written twice: the last stands
    tries = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list)))
    refused = collections.Counter()
    for (day, agent), t in turns.items():
        for r in t.get("results") or []:
            r = str(r)
            for m in TRY_RE.finditer(r):
                tries[day][agent][m.group(2)].append(int(m.group(1)))
            for m in REFUSED_RE.finditer(r):
                refused[m.group(1).strip()] += 1
    founders = {n: {"household": a["household"], "sex": a.get("sex"), "born": a.get("born"), "stage": a.get("stage"),
                    "partner": a.get("partner")} for n, a in spec["agents"].items()}
    life = {d: {k: v for k, v in (days[d].get("life") or {}).items() if v} for d in sorted(days)}
    return {"path": path, "last": last, "lifespan": int(spec.get("lifespan") or LIFE["lifespan"]), "seed": spec.get("seed"),
            "founders": founders, "people": people, "states": {str(k): v for k, v in states.items()},
            "food": {str(k): v for k, v in food.items()}, "life": {str(k): v for k, v in life.items()},
            "missed": {str(d): list(days[d].get("missed") or []) for d in days},
            "tries": {str(d): {a: dict(v) for a, v in x.items()} for d, x in tries.items()}, "refused": dict(refused)}


def load_run(args):
    root, folder, cache, fresh = args
    path = os.path.join(root, folder)
    cp = os.path.join(cache, folder + ".json")
    last = max((d["day"] for d in jsonl(os.path.join(path, "days.jsonl"))), default=None)
    if last is None:
        return folder, None
    if not fresh and os.path.exists(cp):
        x = json.load(open(cp))
        if x.get("last") == last:
            return folder, x
    x = extract(path)
    json.dump(x, open(cp, "w"))
    return folder, x


# ---------------------------------------------------------------------------------------------------------------- the life rules
def spans(L):
    out = [(name, max(1, round(share * L))) for name, share in LIFE["shares"]]
    out[-1] = (out[-1][0], max(1, L - sum(d for _, d in out[:-1])))
    return out


def scaled(days, L):
    return max(1, round(float(days) * L / float(LIFE["lifespan"])))


RUN_CONCEIVE = {"base": 0.8, "k": 0.5}     # what every run here ran on (v0.1, v0.1.1); v0.1.2 (D5-33, 14 Dec) moved LIFE to 0.9, 1.0


def chance(units, c=None):
    c = c or RUN_CONCEIVE
    return float(c["base"]) * (1 - math.exp(-float(c["k"]) * float(units)))


def rules(L=64):
    """What the life rules allow and need, at lifespan L (engine/life.py, LIFE)."""
    sp = dict(spans(L))
    adult_at = sp["infant"] + sp["child"] + sp["youth"]
    elder_at = adult_at + sp["adult"]
    preg, gap = scaled(LIFE["pregnancy"]["days"], L), scaled(LIFE["gap"], L)
    cycle_min = preg + 1 + gap                       # conceived night d; birth night d+preg; gap_until d+preg+1+gap; next try that night
    birth = LIFE["birth"]["housed"]
    s_birth = 1 - birth["infant"] * LIFE["birth"]["helped"]                                       # housed, helped
    s_infant = (1 - LIFE["infant"]["dies"]["cared"]) ** sp["infant"]                              # cared each night
    s_child = (1 - LIFE["child"]["dies"]) ** sp["child"]                                          # low dial: no minding needed
    s_adult = s_birth * s_infant * s_child                                                        # youths have no age death
    out = {"lifespan": L, "spans": sp, "adult_at": adult_at, "elder_at": elder_at, "fertile_days": sp["adult"],
           "pregnancy": preg, "gap": gap, "cycle_min": cycle_min, "survive_to_adult": round(s_adult, 3), "max_births": {},
           "replacement": {}}
    out["conceive_runs"], out["conceive_now"] = RUN_CONCEIVE, dict(LIFE["conceive"])
    for u in (1, 2, 3, 6):
        row = {}
        for tag, c in (("", RUN_CONCEIVE), ("_v012", LIFE["conceive"])):
            p = chance(u, c)
            cyc = cycle_min - 1 + 1 / p
            row.update({"chance" + tag: round(p, 3), "cycle" + tag: round(cyc, 2), "per_40" + tag: round(40 / cyc, 2)})
        out["max_births"][str(u)] = row
    for f in (1.0, 2.0, 3.0):                       # the adult's sudden illness, times the rats' factor (stores.illness: 1 to 3)
        q = LIFE["old_age"]["adult"] * f
        lived = sum((1 - q) ** k for k in range(sp["adult"]))                                     # expected fertile days lived
        need = 1 / (0.5 * s_adult)                                                                # births a woman needs over a full span
        out["replacement"][str(f)] = {"fertile_days_lived": round(lived, 1), "births_per_fertile_life": round(need * sp["adult"] / lived, 2),
                                      "births_per_40_fwd": round(need * 40 / lived, 2)}
    h0, dbl = LIFE["old_age"]["elder"], LIFE["old_age"]["doubling"] * L / LIFE["lifespan"]
    t, H = 0, 0.0
    while H < math.log(2):                                                                        # an elder's median days left
        H += h0 * 2 ** (t / dbl)
        t += 1
    out["elder_median_days"] = t
    return out


# ---------------------------------------------------------------------------------------------------------------- analysis
def death_kind(cause):
    c = (cause or "").lower()
    if "starv" in c or "hunger" in c:
        return "hunger"
    if "old age" in c:
        return "old age"
    if "illness" in c or "fever" in c:
        return "illness"
    if "killed" in c or "wound" in c or "fight" in c or "bear" in c or "wolf" in c:
        return "violence"
    if "childbirth" in c or "too weak" in c:
        return "birth"
    if "neglect" in c:
        return "neglect"
    if "cold" in c or "exposure" in c or "froze" in c:
        return "cold"
    return c or "unknown"


def analyse(key, world, setup, note, x):
    L = x["lifespan"]
    R = rules(L)
    adult_at, elder_at = R["adult_at"], R["elder_at"]
    states = {int(k): v for k, v in x["states"].items()}
    last = x["last"]
    days = [d for d in sorted(states) if d <= last]
    end = days[-1]
    founders, P = x["founders"], x["people"]
    hh_people = {h: p for p, hs in PEOPLES.get(world, {}).items() for h in hs}
    mono = world not in PEOPLES
    label = WORLD_NAME[world]

    def people_of(n, seen=()):
        if mono:
            return label
        if n in founders:
            return hh_people.get(founders[n]["household"])
        p = P.get(n) or {}
        mum = next((q for q in p.get("parents") or [] if (P.get(q) or {}).get("sex") == "f"), None)
        if mum and mum not in seen:
            return people_of(mum, seen + (n,))
        return hh_people.get(p.get("born_line"))

    peoples = [label] if mono else list(PEOPLES[world])
    households = sorted({f["household"] for f in founders.values()}, key=lambda h: (peoples.index(people_of(next(
        n for n, f in founders.items() if f["household"] == h))), h))
    pof = {n: people_of(n) for n in P}

    # survival by people and by household
    checkpoints = [d for d in (0, 20, 40, 60) if d <= end] + [end]
    alive_p = {p: {} for p in peoples}
    alive_h = collections.defaultdict(dict)
    for d in days:
        cnt_p, cnt_h = collections.Counter(), collections.Counter()
        for n, s in states[d].items():
            cnt_p[pof.get(n)] += 1
            cnt_h[s[2]] += 1
        for p in peoples:
            alive_p[p][d] = cnt_p[p]
        for h in set(households) | set(cnt_h):
            if h:
                alive_h[h][d] = cnt_h[h]
    start_p = {p: sum(1 for n in founders if pof.get(n) == p) for p in peoples}
    status = {p: ("thriving" if alive_p[p][end] >= start_p[p] else "falling") for p in peoples}
    hh_rows = []
    for h in households:
        s = alive_h[h]
        ext = next((d for d in days if d > 0 and s.get(d, 0) == 0), None)
        size = sum(1 for f in founders.values() if f["household"] == h)
        hh_rows.append({"household": h, "people": hh_people.get(h, label), "start": size,
                        **{f"day{d}": s.get(d, 0) for d in checkpoints}, "end_day": end, "end": s.get(end, 0), "extinct_day": ext,
                        "status": "extinct" if ext is not None and s.get(end, 0) == 0 else (
                            "held or grew" if s.get(end, 0) >= size else "fell")})
    new_hh = sorted(h for h in alive_h if h not in households)
    people_rows = [{"people": p, "setup": setup[p] if isinstance(setup, dict) else setup, "start": start_p[p],
                    **{f"day{d}": alive_p[p].get(d, 0) for d in checkpoints}, "end_day": end, "end": alive_p[p][end], "status": status[p]}
                   for p in peoples]

    # fertility
    def blank():
        return collections.Counter()
    fert = {"people": collections.defaultdict(blank), "household": collections.defaultdict(blank)}
    missed = {int(k): set(v) for k, v in x["missed"].items()}
    tries = {int(k): v for k, v in x["tries"].items()}
    life = {int(k): v for k, v in x["life"].items()}
    by_woman = collections.defaultdict(blank)
    for d in days:
        st, tr = states[d], tries.get(d, {})
        for n, s in st.items():
            if (P.get(n) or {}).get("sex") != "f" or s[0] != "adult":
                continue
            keys = [("people", pof.get(n)), ("household", s[2] or "none")]
            partner = s[1] if s[1] in st else None
            able = not s[3] and not s[4]
            mine = tr.get(n, {})
            backs = {m: tr.get(m, {}).get(n) for m in mine if tr.get(m, {}).get(n)}
            his = {m for m, v in tr.items() if n in v}
            c = collections.Counter({"fwd": 1, "partnered_fwd": bool(partner), "able_fwd": able, "able_partnered_fwd": able and bool(partner),
                                     "woman_tried": bool(mine), "man_tried": bool(his), "one_sided": bool(mine or his) and not backs,
                                     "mutual": bool(backs), "mutual_partner": bool(partner) and partner in backs,
                                     "mutual_other": bool(backs) and (partner not in backs)})
            if backs and able:
                c["mutual_able"] += 1
                hungry = n in missed.get(d, set()) or any(m in missed.get(d, set()) for m in backs)
                if hungry:
                    c["mutual_hungry"] += 1
                else:
                    c["eligible"] += 1
                    best = 0.0
                    for m, back in backs.items():
                        a_units, b_first = (mine[m], back[0]) if n < m else (back, mine[m][0])
                        best = max(best, max(chance(min(u, b_first)) for u in a_units))
                    c["expected"] += best
                    c["units_sum"] += max(max(v) for v in mine.values())
            elif backs and not able:
                c["mutual_unable"] += 1
            for k in keys:
                fert[k[0]][k[1]].update(c)
            by_woman[n].update(c)
        for mum in life.get(d, {}).get("conceived") or []:
            s = st.get(mum)
            for kind, k in (("people", pof.get(mum)), ("household", (s[2] if s else None) or "none")):
                fert[kind][k]["conceived"] += 1
            by_woman[mum]["conceived"] += 1
            if d in tries and mum in tries[d]:
                pass
        for b in life.get(d, {}).get("births") or []:
            mum = b["mother"]
            s = st.get(mum)
            for kind, k in (("people", pof.get(mum)), ("household", (s[2] if s else None) or "none")):
                fert[kind][k]["births"] += 1
            by_woman[mum]["births"] += 1
    # conceptions with no eligible mutual try on record (a check on the reading of tries)
    unmatched = 0
    for d in days:
        for mum in life.get(d, {}).get("conceived") or []:
            mine = tries.get(d, {}).get(mum, {})
            if not any(mum in tries.get(d, {}).get(m, {}) for m in mine):
                unmatched += 1

    KEYS = ("fwd", "partnered_fwd", "able_fwd", "able_partnered_fwd", "woman_tried", "man_tried", "one_sided", "mutual", "mutual_partner",
            "mutual_other", "mutual_able", "mutual_hungry", "mutual_unable", "eligible", "expected", "units_sum", "conceived", "births")

    def rates(c):
        c = collections.Counter({k: 0 for k in KEYS}) + c
        c = {k: c.get(k, 0) for k in KEYS}
        f = c["fwd"]
        return {**{k: round(v, 2) if isinstance(v, float) else v for k, v in c.items()},
                "births_per_40_fwd": round(40 * c["births"] / f, 2) if f else None,
                "conceived_per_40_fwd": round(40 * c["conceived"] / f, 2) if f else None,
                "partnered_share": round(c["partnered_fwd"] / f, 2) if f else None,
                "mutual_per_able_partnered_day": round(c["mutual_partner"] / c["able_partnered_fwd"], 2) if c["able_partnered_fwd"] else None,
                "conceived_per_eligible": round(c["conceived"] / c["eligible"], 2) if c["eligible"] else None,
                "expected_per_eligible": round(c["expected"] / c["eligible"], 2) if c["eligible"] else None,
                "mean_units": round(c["units_sum"] / c["eligible"], 2) if c["eligible"] else None}

    fert_out = {kind: {k: rates(v) for k, v in g.items()} for kind, g in fert.items()}

    # deaths and household exits
    deaths = []
    for n, p in P.items():
        if p.get("alive") is False and p.get("died") is not None and int(p["died"]) <= last:
            d = int(p["died"])
            prev = max((dd for dd in days if dd <= d and n in states[dd]), default=None)
            hh = states[prev][n][2] if prev is not None else None
            age = d - int(p["born"]) if p.get("born") is not None else None
            stage = states[prev][n][0] if prev is not None else None
            deaths.append({"name": n, "day": d, "cause": p.get("cause"), "kind": death_kind(p.get("cause")), "household": hh,
                           "people": pof.get(n), "age": age, "stage": stage, "sex": p.get("sex"), "founder": n in founders})
    deaths.sort(key=lambda r: (r["day"], r["name"]))
    exits = collections.defaultdict(list)
    for i, d in enumerate(days[:-1]):
        nxt = days[i + 1]
        for n, s in states[d].items():
            h = s[2]
            if not h or h not in households:
                continue
            t = states[nxt].get(n)
            if t is None:
                dr = next((r for r in deaths if r["name"] == n), None)
                exits[h].append({"day": d, "name": n, "how": "died", "kind": dr["kind"] if dr else "unknown",
                                 "cause": dr["cause"] if dr else None, "age": dr["age"] if dr else None, "stage": s[0]})
            elif t[2] != h:
                exits[h].append({"day": d, "name": n, "how": "moved", "to": t[2], "stage": s[0], "kind": "moved"})
    hh_fail = []
    for row in hh_rows:
        h = row["household"]
        ex = exits[h]
        kinds = collections.Counter(e["kind"] for e in ex)
        f = fert["household"].get(h, collections.Counter())
        ext = row["extinct_day"] if row["status"] == "extinct" else None
        # demographic state shortly before the end (10 days before extinction, or at the last dawn)
        ref = max(0, (ext if ext is not None else end) - 10)
        ref = max(d for d in days if d <= ref)
        mem = {n: s for n, s in states[ref].items() if s[2] == h}
        fert_w = [n for n, s in mem.items() if s[0] == "adult" and (P.get(n) or {}).get("sex") == "f"]
        fert_m = [n for n, s in mem.items() if s[0] == "adult" and (P.get(n) or {}).get("sex") == "m"]
        couples = [n for n in fert_w if mem[n][1] in states[ref] and states[ref][mem[n][1]][0] == "adult"]
        hungry = sum(1 for d in days if ref <= d <= (ext if ext is not None else end) for n in missed.get(d, set())
                     if states[d].get(n, [None, None, None])[2] == h)
        food = [x["food"].get(str(d), {}).get(h, 0.0) for d in days if ref <= d <= (ext if ext is not None else end)]
        hh_fail.append({"household": h, "people": row["people"], "status": row["status"], "extinct_day": ext, "exits": ex,
                        "exit_kinds": dict(kinds), "births": f["births"], "fwd": f["fwd"], "partnered_fwd": f["partnered_fwd"],
                        "ref_day": ref, "members_at_ref": len(mem), "fertile_women_at_ref": len(fert_w), "adult_men_at_ref": len(fert_m),
                        "fertile_couples_at_ref": len(couples), "elders_at_ref": sum(1 for s in mem.values() if s[0] == "elder"),
                        "children_at_ref": sum(1 for s in mem.values() if s[0] in ("infant", "child", "youth")),
                        "hungry_nights_last10": hungry, "food_held_last10": [round(v, 1) for v in food]})
    return {"key": key, "folder": os.path.basename(x["path"]), "world": world, "setup": setup, "note": note, "last": last, "end": end,
            "lifespan": L, "people": people_rows, "households": hh_rows, "new_households": {h: alive_h[h].get(end, 0) for h in new_hh},
            "fertility": fert_out, "deaths": deaths, "household_failure": hh_fail, "refused_tries": x["refused"],
            "conceptions_without_mutual_try": unmatched,
            "alive_series": {p: [alive_p[p][d] for d in days] for p in peoples},
            "household_series": {h: [alive_h[h].get(d, 0) for d in days] for h in households}, "days": days,
            "fertile_women_series": [sum(1 for n, s in states[d].items() if s[0] == "adult" and (P.get(n) or {}).get("sex") == "f") for d in days],
            "partnered_fertile_series": [sum(1 for n, s in states[d].items() if s[0] == "adult" and (P.get(n) or {}).get("sex") == "f"
                                             and s[1] in states[d] and states[d][s[1]][0] == "adult") for d in days],
            "by_woman": {n: dict(c) for n, c in by_woman.items()}}


def founders_table(world, x):
    """The founding population's ages and fertile spans, in run days (a world's founders are the same in every seed)."""
    R = rules(x["lifespan"])
    rows = []
    for n, f in x["founders"].items():
        age = -int(f["born"])
        start = max(0, R["adult_at"] - age)
        stop = max(0, R["elder_at"] - age)
        rows.append({"name": n, "household": f["household"], "sex": f["sex"], "age": age, "stage": f["stage"], "partner": f["partner"],
                     "fertile_from": start, "fertile_to": stop, "fertile_days_left": stop - start, "elder_on_day": R["elder_at"] - age})
    women = [r for r in rows if r["sex"] == "f"]
    men = [r for r in rows if r["sex"] == "m"]
    couples = [r for r in women if r["partner"]]
    return {"world": world, "lifespan": x["lifespan"], "founders": len(rows), "women": len(women), "men": len(men),
            "couples": len(couples), "couples_fertile_at_start": sum(1 for r in couples if r["fertile_from"] == 0 and r["fertile_days_left"] > 0
                                                                     and next(m for m in men if m["name"] == r["partner"])["fertile_days_left"] > 0),
            "women_fertile_at_start": sum(1 for r in women if r["fertile_from"] == 0 and r["fertile_days_left"] > 0),
            "women_fertile_within_20": sum(1 for r in women if r["fertile_from"] <= 20 and r["fertile_days_left"] > 0),
            "woman_fertile_days": sum(r["fertile_days_left"] for r in women),
            "couple_woman_fertile_days": sum(r["fertile_days_left"] for r in couples),
            "woman_fertile_days_by_window": {str(h): sum(max(0, min(r["fertile_to"], h) - r["fertile_from"]) for r in women) for h in (20, 40, 60, 100)},
            "last_founder_fertile_day": max((r["fertile_to"] for r in women), default=0),
            "max_births_at_2_units": round(sum(r["fertile_days_left"] for r in women) / R["max_births"]["2"]["cycle"], 1),
            "rows": sorted(rows, key=lambda r: (r["household"], -r["age"]))}


# ---------------------------------------------------------------------------------------------------------------- charts
BLUE, ORANGE, GREY, INK, INK2 = "#257de0", "#f47230", "#9c9c9c", "#191919", "#666666"


def charts(res, worlds, R):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch

    # 1. births per 40 fertile woman-days, a bar for each run's people
    rows = []
    for r in res:
        if r["world"] == "fallowmere_old":
            continue
        for p in r["people"]:
            f = r["fertility"]["people"].get(p["people"]) or {}
            if not f.get("fwd"):
                continue
            who = p["setup"]
            rows.append((f"{r['key']} {p['people'] if r['world'] in PEOPLES else ''} ({who}, d{r['end']})".replace("  ", " "),
                         f["births_per_40_fwd"], p["status"], f["fwd"], WORLD_NAME[r["world"]]))
    fig, ax = plt.subplots(figsize=(11, 0.26 * len(rows) + 1.6))
    y = list(range(len(rows)))[::-1]
    for yi, (lab, v, stt, fwd, wn) in zip(y, rows):
        ax.barh(yi, v, color=BLUE if stt == "thriving" else ORANGE, height=0.72, edgecolor="white", lw=1)
        ax.annotate(f"{v:.2f}  ({fwd} fwd)", (v, yi), xytext=(3, 0), textcoords="offset points", fontsize=7, color=INK2, va="center")
    rep = R["replacement"]["2.0"]["births_per_40_fwd"]
    mx = R["max_births"]["2"]["per_40"]
    ax.axvline(rep, color=INK, lw=1, ls=(0, (4, 2)))
    ax.axvline(mx, color=GREY, lw=1, ls=":")
    ax.annotate(f"replacement {rep}", (rep, y[0] + 0.9), fontsize=7.5, color=INK, ha="center")
    ax.annotate(f"rules' ceiling, 2 units a try: {mx}", (mx, y[0] + 0.9), fontsize=7.5, color=INK2, ha="right")
    ax.set_yticks(y)
    ax.set_yticklabels([r[0] for r in rows], fontsize=7)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(labelsize=7.5, colors=INK2)
    ax.set_ylim(-1, len(rows) + 0.6)
    ax.set_xlabel("births per 40 fertile woman-days (a woman's whole fertile span at lifespan 64)", fontsize=8)
    ax.legend([Patch(color=BLUE), Patch(color=ORANGE)], ["people held or grew (end alive >= start)", "people fell"], fontsize=7.5,
              frameon=False, loc="lower right")
    ax.set_title("Births per 40 fertile woman-days, each run's people (fwd: fertile woman-days counted)", fontsize=10, loc="left")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "demography_fertility.png"), dpi=140)
    plt.close(fig)

    # 2. the founders' fertile spans by world, in run days
    ws = [w for w in ("narrowdale", "marchwater", "fallowmere", "scattering") if w in worlds]
    fig, axes = plt.subplots(len(ws), 1, figsize=(11, sum(0.2 * len(worlds[w]["rows"]) + 0.9 for w in ws)),
                             gridspec_kw={"height_ratios": [len(worlds[w]["rows"]) + 3 for w in ws]})
    for ax, w in zip(axes, ws):
        rows = worlds[w]["rows"]
        y = list(range(len(rows)))[::-1]
        for yi, r in zip(y, rows):
            col = ORANGE if r["sex"] == "f" else BLUE
            if r["fertile_days_left"] > 0:
                ax.barh(yi, r["fertile_to"] - r["fertile_from"], left=r["fertile_from"], color=col, height=0.7,
                        alpha=1.0 if r["partner"] else 0.45, edgecolor="white", lw=1)
            tag = f"{r['name']} ({r['household']}), {r['age']}d" + (f", with {r['partner']}" if r["partner"] else "")
            ax.annotate(tag, (max(r["fertile_to"], 0), yi), xytext=(3, 0), textcoords="offset points", fontsize=6.5, color=INK2, va="center")
        ax.set_yticks([])
        ax.set_xlim(0, 110)
        ax.set_ylim(-1, len(rows))
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
        ax.tick_params(labelsize=7.5, colors=INK2)
        info = worlds[w]
        ax.set_title(f"{WORLD_NAME[w]}: {info['founders']} founders, {info['women']} women, {info['couples']} couples; "
                     f"{info['woman_fertile_days']} woman fertile-days left at day 0, the last ends on day {info['last_founder_fertile_day']}",
                     fontsize=9, loc="left")
    axes[-1].set_xlabel("run day (bars: the days each founder is an adult, so may try for a child; adult at 24 days old, elder at 64)",
                        fontsize=8)
    fig.legend([Patch(color=ORANGE), Patch(color=BLUE), Patch(color=GREY, alpha=0.45)],
               ["woman", "man", "paler: unpartnered at the start"], loc="upper right", ncol=3, frameon=False, fontsize=7.5)
    fig.suptitle("Founders' fertile spans in run days, by world", fontsize=10.5, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(os.path.join(HERE, "demography_founders.png"), dpi=140)
    plt.close(fig)

    # 4. women who can bear and have a grown partner, over the run, by world
    ws4 = ["narrowdale", "fallowmere", "scattering"]
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.4), sharey=True)
    for ax, w in zip(axes, ws4):
        rr = [r for r in res if r["world"] == w]
        for r in rr:
            ax.plot(r["days"], r["fertile_women_series"], color=GREY, lw=1, alpha=0.6)
            ax.plot(r["days"], r["partnered_fertile_series"], color=ORANGE, lw=1.4, alpha=0.75)
        for x0 in range(24, 110, 32):                                   # winters: days 24-31 of each 32-day year
            ax.axvspan(x0, x0 + 8, color="#e6eef9", zorder=0)
        ax.set_title(f"{WORLD_NAME[w]} ({len(rr)} runs)", fontsize=9.5, loc="left")
        ax.grid(axis="y", color="#e6e6e6", lw=0.8)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.tick_params(labelsize=7.5, colors=INK2)
        ax.set_xlabel("day (shaded: winter)", fontsize=8)
        ax.set_xlim(0, max(r["days"][-1] for r in rr) + 2)
    axes[0].set_ylabel("women", fontsize=8)
    fig.legend([plt.Line2D([0], [0], color=GREY, lw=1.5), plt.Line2D([0], [0], color=ORANGE, lw=1.8)],
               ["adult women alive (may bear)", "of them with a living adult partner"], loc="upper right", ncol=2, frameon=False,
               fontsize=8)
    fig.suptitle("Women who may bear, and those with a partner who may father, each dawn (a line a run)", fontsize=10.5, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(os.path.join(HERE, "demography_couples.png"), dpi=140)
    plt.close(fig)

    # 3. deaths by kind, pooled by world and people status
    kinds = ["hunger", "old age", "illness", "violence", "birth", "neglect", "cold"]
    cols = {"hunger": "#f47230", "old age": "#6a4ce2", "illness": "#00b894", "violence": "#ec4647", "birth": "#ee7fac",
            "neglect": "#f2a600", "cold": "#257de0", "other": GREY}
    groups = collections.OrderedDict()
    for r in res:
        if r["world"] == "fallowmere_old":
            continue
        for d in r["deaths"]:
            st = next((p["status"] for p in r["people"] if p["people"] == d["people"]), "?")
            g = f"{WORLD_NAME[r['world']]}, {st} peoples"
            groups.setdefault(g, collections.Counter())[d["kind"] if d["kind"] in kinds else "other"] += 1
    fig, ax = plt.subplots(figsize=(11, 0.45 * len(groups) + 1.4))
    y = list(range(len(groups)))[::-1]
    for yi, (g, c) in zip(y, groups.items()):
        left = 0
        tot = sum(c.values())
        for k in kinds + ["other"]:
            if c[k]:
                ax.barh(yi, c[k] / tot, left=left, color=cols[k], height=0.7, edgecolor="white", lw=1.5,
                        label=k if k not in ax.get_legend_handles_labels()[1] else None)
                if c[k] / tot > 0.06:
                    ax.annotate(str(c[k]), (left + c[k] / tot / 2, yi), ha="center", va="center", fontsize=7, color="white")
                left += c[k] / tot
        ax.annotate(f"{tot} deaths", (1.0, yi), xytext=(4, 0), textcoords="offset points", fontsize=7.5, color=INK2, va="center")
    ax.set_yticks(y)
    ax.set_yticklabels(list(groups), fontsize=8)
    ax.set_xlim(0, 1.12)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(labelsize=7.5, colors=INK2)
    ax.set_xlabel("share of deaths (counts in the bars)", fontsize=8)
    ax.legend(fontsize=7.5, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=8)
    ax.set_title("What people died of, every run pooled by world and by whether their people held or fell", fontsize=10, loc="left")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "demography_deaths.png"), dpi=140)
    plt.close(fig)


# ---------------------------------------------------------------------------------------------------------------- the tables
MARK = "<!-- tables: written by demography.py below this line; the findings above are kept on a rerun -->"


def pooled(res, pick):
    c = collections.Counter()
    for r in res:
        for p in r["people"]:
            if pick(r, p):
                f = r["fertility"]["people"].get(p["people"]) or {}
                c.update({k: v for k, v in f.items() if isinstance(v, (int, float)) and k in (
                    "fwd", "partnered_fwd", "able_fwd", "able_partnered_fwd", "woman_tried", "man_tried", "one_sided", "mutual",
                    "mutual_partner", "mutual_other", "mutual_able", "mutual_hungry", "mutual_unable", "eligible", "expected",
                    "units_sum", "conceived", "births")})
    return c


def fmt(v, nd=2):
    if v is None:
        return ""
    return f"{v:.{nd}f}" if isinstance(v, float) else str(v)


def write_md(res, worlds, R):
    out = [MARK, "", "## Tables", ""]
    out += ["### The life rules at lifespan 64 (engine/life.py, LIFE in engine/data.py)", "",
            f"- Stages: infant {R['spans']['infant']} days, child {R['spans']['child']}, youth {R['spans']['youth']}, adult "
            f"{R['spans']['adult']}; adult (may try) from {R['adult_at']} days old, elder (no more children) from {R['elder_at']}.",
            f"- Pregnancy {R['pregnancy']} days, gap after a birth {R['gap']}: the shortest cycle from one conception to the next is "
            f"{R['cycle_min']} nights. An elder's median days left: {R['elder_median_days']}.",
            f"- Born child reaching adulthood with care, housed and helped at birth, fed: {R['survive_to_adult']} (birth 0.015, infant 0.02 "
            "a night for 4 nights, child 0.005 a night for 8; youths have no age death).", "",
            f"Conception odds a mutual try-night: the runs' {R['conceive_runs']} (0.8 x (1 - e^(-0.5 x units))); v0.1.2 (D5-33, built 14 Dec "
            f"after every run here) {R['conceive_now']}.", "",
            "| units a try | chance a night (runs) | mean cycle, nights (runs) | births in a 40-day span at most (runs) | chance (v0.1.2) | "
            "births in 40 days at most (v0.1.2) |", "|---|---|---|---|---|---|"]
    for u, m in R["max_births"].items():
        out.append(f"| {u} | {m['chance']} | {m['cycle']} | {m['per_40']} | {m['chance_v012']} | {m['per_40_v012']} |")
    out += ["", "| adult illness factor (rats, 1 to 3) | fertile days lived of 40 | births per woman's span for replacement |", "|---|---|---|"]
    for f, m in R["replacement"].items():
        out.append(f"| x{f} | {m['fertile_days_lived']} | {m['births_per_fertile_life']} |")
    out += ["", "### 1. Survival by people", "",
            "| run | world | people | setup | note | start | d20 | d40 | d60 | end (day) | status |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in res:
        for p in r["people"]:
            out.append(f"| {r['key']} | {WORLD_NAME[r['world']]} | {p['people']} | {p['setup']} | {r['note']} | {p['start']} | "
                       f"{p.get('day20', '')} | {p.get('day40', '')} | {p.get('day60', '')} | {p['end']} ({p['end_day']}) | {p['status']} |")
    out += ["", "### 1b. Survival by founding household (members of the household that dawn; a child counts in its mother's)", "",
            "| run | household | people | start | d20 | d40 | d60 | end (day) | extinct on | status |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in res:
        for h in r["households"]:
            out.append(f"| {r['key']} | {h['household']} | {h['people']} | {h['start']} | {h.get('day20', '')} | {h.get('day40', '')} | "
                       f"{h.get('day60', '')} | {h['end']} ({h['end_day']}) | {h['extinct_day'] if h['status'] == 'extinct' else ''} | {h['status']} |")
        if r["new_households"]:
            out.append(f"| {r['key']} | households founded in the run: " + ", ".join(f"{k} {v}" for k, v in r["new_households"].items())
                       + " | | | | | | | | |")
    out += ["", "### 2. Fertility by people", "",
            "fwd: fertile woman-days (a living adult woman, a dawn); p: partnered; mutual: both tried with each other that day; "
            "eligible: mutual, she was able (not pregnant, not in her gap) and neither missed a meal; expected: LIFE's chance summed over "
            "eligible tries.", "",
            "| run | people | setup | status | fwd | partnered share | able partnered fwd | mutual (with partner / other) | mutual per able partnered day "
            "| mutual blocked by hunger | eligible | conceived | expected | conceived per eligible | mean units | births | births per 40 fwd |",
            "|---" * 17 + "|"]
    for r in res:
        for p in r["people"]:
            f = r["fertility"]["people"].get(p["people"]) or {}
            if not f:
                continue
            out.append(f"| {r['key']} | {p['people']} | {p['setup']} | {p['status']} | {f['fwd']} | {fmt(f['partnered_share'])} | "
                       f"{f['able_partnered_fwd']} | {f['mutual']} ({f['mutual_partner']} / {f['mutual_other']}) | "
                       f"{fmt(f['mutual_per_able_partnered_day'])} | {f.get('mutual_hungry', 0)} | {f['eligible']} | {f['conceived']} | "
                       f"{fmt(f['expected'], 1)} | {fmt(f['conceived_per_eligible'])} | {fmt(f['mean_units'])} | {f['births']} | "
                       f"{fmt(f['births_per_40_fwd'])} |")
    out += ["", "### 2b. Pooled by world and status (every run of the world, runs 1 to 3 of Narrowdale on the earlier engine included; "
            "the 9-day older Fallowmere runs left out)", "",
            "| world | status | runs' peoples | fwd | partnered share | mutual per able partnered day | share of mutual blocked by hunger | "
            "conceived per eligible | expected per eligible | births per 40 fwd |", "|---" * 10 + "|"]
    for w in ("narrowdale", "marchwater", "fallowmere", "scattering", None):
        for st in ("thriving", "falling", None):
            sel = lambda r, p, w=w, st=st: r["world"] != "fallowmere_old" and (w is None or r["world"] == w) and (st is None or p["status"] == st)
            n = sum(1 for r in res for p in r["people"] if sel(r, p))
            if not n:
                continue
            c = pooled(res, sel)
            fw = c["fwd"] or 1
            out.append(f"| {WORLD_NAME[w] if w else 'all worlds'} | {st or 'all'} | {n} | {c['fwd']} | {c['partnered_fwd'] / fw:.2f} | "
                       f"{c['mutual_partner'] / max(1, c['able_partnered_fwd']):.2f} | {c['mutual_hungry'] / max(1, c['mutual_able']):.2f} | "
                       f"{c['conceived'] / max(1, c['eligible']):.2f} | {c['expected'] / max(1, c['eligible']):.2f} | "
                       f"{40 * c['births'] / fw:.2f} |")
    out += ["", "### 2c. Fertility by founding household (the woman's household that dawn)", "",
            "| run | household | fwd | partnered share | mutual | eligible | conceived | births | births per 40 fwd |", "|---" * 9 + "|"]
    for r in res:
        if r["world"] == "fallowmere_old":
            continue
        for h in r["households"]:
            f = r["fertility"]["household"].get(h["household"]) or {}
            if not f:
                out.append(f"| {r['key']} | {h['household']} | 0 | | | | | | |")
                continue
            out.append(f"| {r['key']} | {h['household']} | {f['fwd']} | {fmt(f['partnered_share'])} | {f['mutual']} | {f['eligible']} | "
                       f"{f['conceived']} | {f['births']} | {fmt(f['births_per_40_fwd'])} |")
    out += ["", "### 3. Founders by world (ages in days at day 0; a founder may try from 24 days old to 64)", ""]
    for w, info in worlds.items():
        out += [f"**{WORLD_NAME[w]}** (lifespan {info['lifespan']}): {info['founders']} founders, {info['women']} women, {info['men']} men, "
                f"{info['couples']} couples ({info['couples_fertile_at_start']} with both able to try on day 0); {info['women_fertile_at_start']} "
                f"women adult at day 0, {info['women_fertile_within_20']} by day 20; {info['woman_fertile_days']} woman fertile-days left in "
                f"the founders ({info['couple_woman_fertile_days']} in the partnered women); by day 20/40/60/100: "
                f"{', '.join(str(v) for v in info['woman_fertile_days_by_window'].values())}; the last founder woman turns elder on day "
                f"{info['last_founder_fertile_day']}; at most about {info['max_births_at_2_units']} births from the founding women at 2 units a try.", "",
                "| household | name | sex | age | stage | partner | adult from day | elder on day | fertile days left |", "|---" * 9 + "|"]
        for x in info["rows"]:
            out.append(f"| {x['household']} | {x['name']} | {x['sex']} | {x['age']} | {x['stage']} | {x['partner'] or ''} | {x['fertile_from']} | "
                       f"{x['elder_on_day']} | {x['fertile_days_left']} |")
        out.append("")
    out += ["### 4. Households that died out: how each member left", "",
            "Ref: the dawn 10 days before the household emptied; members, fertile women and couples (both adult) then; hungry nights: "
            "members' missed meals from ref to the end; food held: at dawn from ref to the end (person-day rations).", "",
            "| run | household | people | emptied on | exits (day: name, stage, how) | births in it | fwd in it | members / fertile women / couples / elders at ref | "
            "hungry nights in last 10 days | food held in last 10 days |", "|---" * 10 + "|"]
    for r in res:
        for h in r["household_failure"]:
            if h["status"] != "extinct":
                continue
            ex = "; ".join(f"{e['day']}: {e['name']} ({e['stage']}, " + (f"to {e['to']}" if e["how"] == "moved" else e["cause"] or e["kind"]) + ")"
                           for e in h["exits"])
            fh = h["food_held_last10"]
            out.append(f"| {r['key']} | {h['household']} | {h['people']} | {h['extinct_day']} | {ex} | {h['births']} | {h['fwd']} | "
                       f"{h['members_at_ref']} / {h['fertile_women_at_ref']} / {h['fertile_couples_at_ref']} / {h['elders_at_ref']} | "
                       f"{h['hungry_nights_last10']} | {fh[0] if fh else ''} to {fh[-1] if fh else ''} |")
    out += ["", "### 4b. Deaths by kind, each run and people", "", "| run | people | hunger | old age | illness | violence | birth | neglect | other | founders among them |",
            "|---" * 10 + "|"]
    for r in res:
        for p in r["people"]:
            ds = [d for d in r["deaths"] if d["people"] == p["people"]]
            c = collections.Counter(d["kind"] for d in ds)
            other = sum(v for k, v in c.items() if k not in ("hunger", "old age", "illness", "violence", "birth", "neglect"))
            out.append(f"| {r['key']} | {p['people']} | {c['hunger']} | {c['old age']} | {c['illness']} | {c['violence']} | {c['birth']} | "
                       f"{c['neglect']} | {other} | {sum(1 for d in ds if d['founder'])} |")
    out += ["", "### 5. Checks", "",
            "Conceptions with no mutual try on record (a check on reading tries from turns.jsonl; should be 0): " +
            ", ".join(f"{r['key']} {r['conceptions_without_mutual_try']}" for r in res if r["conceptions_without_mutual_try"]) + ".",
            "", "Refused tries, by reason, all runs: " + "; ".join(f"{k}: {v}" for k, v in sum(
                (collections.Counter(r["refused_tries"]) for r in res), collections.Counter()).most_common(12)) + "."]
    path = os.path.join(HERE, "demography.md")
    head = ""
    if os.path.exists(path):
        txt = open(path).read()
        if MARK in txt:
            head = txt.split(MARK)[0]
    if not head:
        head = "# Demography across the main runs (overnight 14 Dec)\n\nFindings to be written above the tables.\n\n"
    open(path, "w").write(head + "\n".join(out) + "\n")


# ---------------------------------------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="/home/user/mono1")
    ap.add_argument("--cache", default=os.path.join(tempfile.gettempdir(), "c2_demography_cache"))
    ap.add_argument("--fresh", action="store_true")
    ap.add_argument("--jobs", type=int, default=3)
    a = ap.parse_args()
    os.makedirs(a.cache, exist_ok=True)
    todo = [(a.root, folder, a.cache, a.fresh) for _, folder, *_ in RUNS if os.path.exists(os.path.join(a.root, folder, "run.db"))]
    with Pool(a.jobs) as pool:
        got = dict(pool.map(load_run, todo, chunksize=1))
    res, worlds = [], {}
    for key, folder, world, setup, note in RUNS:
        x = got.get(folder)
        if not x:
            print("skipped (no record):", folder)
            continue
        res.append(analyse(key, world, setup, note, x))
        if world not in worlds:
            worlds[world] = founders_table(world, x)
    R = rules(64)
    json.dump({"rules": R, "worlds": worlds, "runs": res}, open(os.path.join(HERE, "demography.json"), "w"), indent=1)
    charts(res, worlds, R)
    write_md(res, worlds, R)
    print("runs", len(res))


if __name__ == "__main__":
    main()
