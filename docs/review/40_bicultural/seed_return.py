"""Why a sowing returns less than the nominal three times its seed (O-230, Q-251).

Replays every crop record in each run's journal (run.db `changes`: set_share field "crop" snapshots and draws with key "crop")
and follows each sowing from its seed to the food reaped, booking every change in what the crop would give ("left", in seed
units) to one cause:
  nominal        3 x seed (PHYSICS farming ratio)
  at sowing      the base set at sowing minus 3 x seed: fertility, ground, skill, crop yield (legumes 0.6), turf (0.1 off a field),
                 the broken-ground bonus
  weeding        the gain from weeding
  lying          seed lying in cold ground (lie_loss a night)
  frost          a tender crop thinned by cold (frost_loss a night on area_left)
  ripening       the quality factor at ripeness (slow-season growth)
  rot            reaped late, past the window (rot a night)
  blight         a failed sowing
  turned under   ploughed or hoed under while standing
  night draws    eaten or trampled at night (wild kinds, straying herds)
  green          reaped before ripe: what is drawn minus the green food it gives (got x (0.3 + 0.7 x progress))
  left           still in the ground when the record was cleared
  standing       still standing on the run's last day (not counted as lost; excluded from the return)
  reaped         ripe reaps plus the food value of green reaps
The books close per sowing: nominal + every change = reaped + standing (checked).
Usage: python3 seed_return.py [runs root]"""
import json, math, os, sqlite3, sys, collections

ROOT = sys.argv[1] if len(sys.argv) > 1 else "/home/user/mono1"
HERE = os.path.dirname(os.path.abspath(__file__))
RATIO, G0, G1 = 3.0, 0.3, 0.7
RUNS = [("Fallowmere", "Opus", "m1b_opus55"), ("Fallowmere", "Sonnet", "m1b_sonnet55"),
        ("Fallowmere", "Sonnet", "m1b_sonnet55_s2312"), ("Fallowmere", "Sonnet", "m1b_sonnet55_s2313"),
        ("Fallowmere", "Haiku", "m1b_haiku55")] + [("Fallowmere", "Haiku", f"m1b_haiku55_s{s}") for s in range(2312, 2317)] + \
       [("Scattering", "Opus", "m5_opus55"), ("Scattering", "Sonnet", "m5_sonnet55"),
        ("Scattering", "Sonnet", "m5_sonnet55_s2312"), ("Scattering", "Sonnet", "m5_sonnet55_s2313"),
        ("Scattering", "Haiku", "m5_haiku55")] + [("Scattering", "Haiku", f"m5_haiku55_s{s}") for s in range(2312, 2317)] + \
       [("Narrowdale", "arm 1", "narrowdale_1_ash-haiku55_reed-opus55"), ("Narrowdale", "arm 2", "narrowdale_2_ash-opus55_reed-haiku55")]
CAUSES = ["at sowing", "weeding", "lying", "frost", "ripening", "rot", "blight", "turned under", "night draws", "green",
          "left", "standing"]
UPTO = 40                                                               # sowings made on days 0..UPTO-1, for a common window


def weed(c):
    a = max(1e-9, c["area"])
    return 0.5 * (1 - math.exp(-c.get("weeded", 0.0) / a / 8.0))


def covers(db):
    import zlib
    z = db.execute("select z from checkpoints where step='d0.dawn' order by attempt limit 1").fetchone()[0]
    w = json.loads(zlib.decompress(z))["world"]
    return {pid: par.get("cover") for pid, par in w["parcels"].items()}


def replay(db):
    cov = covers(db)
    lives, cur = [], {}                                                 # (parcel, holder) -> life
    q = ("select seq, day, step, primitive, arguments from changes where (primitive='draw' and arguments like '%\"key\":\"crop\"%')"
         " or (primitive='set_share' and arguments like '%\"field\":\"crop\"%')"
         " or (primitive='set' and arguments like '%\"field\":\"cover\"%') order by seq")
    last_day = 0
    for seq, day, step, prim, args in db.execute(q):
        a = json.loads(args)
        if prim == "set":                                               # a cover changed (a clearing made a field)
            if a["ref"][0] == "parcel":
                cov[a["ref"][1]] = a["value"]
            continue
        last_day = max(last_day, day)
        k = (a["parcel"], a.get("holder"))
        night = step.endswith("night")
        if prim == "draw":
            L = cur.get(k)
            if L is None:
                continue
            got = min(a["qty"], L["L"])
            L["L"] -= got
            p = L["P"]
            if p.get("left", 1) > 1e-9 and "area_left" in p:            # the draw takes its ground (world.p_draw)
                p["area_left"] = p["area_left"] * (1 - got / max(1e-9, p["left"]))
            p["left"] = p.get("left", 0) - got
            if night:
                L["b"]["night draws"] -= got
            elif p.get("progress", 1.0) < 1.0:
                food = got * (G0 + G1 * p.get("progress", 0.0))
                L["green_food"] += food
                L["b"]["green"] -= got - food
            else:
                L["ripe"] += got
            continue
        v = a["value"]
        L = cur.get(k)
        if v is None:
            if L is not None:
                L["b"]["turned under" if not night and L["P"].get("seed", 0) > 0 and L.get("tu_pending") else "left"] -= L["L"]
                L["L"] = 0.0
                L["end"] = day
                lives.append(cur.pop(k))
            continue
        if L is None or v.get("sown") != L["sown"] or v.get("kind") != L["kind"]:
            if L is not None:
                L["b"]["left"] -= L["L"]; L["L"] = 0.0; L["end"] = day
                lives.append(cur.pop(k))
            L = cur[k] = {"parcel": a["parcel"], "holder": a.get("holder"), "sown": v.get("sown"), "kind": v.get("kind"),
                          "crop": v.get("crop"), "seed": 0.0, "L": 0.0, "ripe": 0.0, "green_food": 0.0, "end": None,
                          "b": collections.Counter(), "P": {"seed": 0.0, "base": 0.0, "area": 0.0, "area_left": 0.0, "left": 0.0,
                                                             "rot": 1.0, "weeded": 0.0, "progress": 0.0}}
        P = L["P"]
        new_left = float(v.get("left", 0.0))
        delta = new_left - L["L"]
        dseed = v.get("seed", 0) - P.get("seed", 0)
        L["tu_pending"] = False
        if dseed > 1e-6:                                                 # a sowing (or more seed on the same crop)
            L["seed"] += dseed
            L["b"]["at sowing"] += delta - RATIO * dseed
            L["nominal"] = L.get("nominal", 0.0) + RATIO * dseed
            kind = ("turf" if cov.get(a["parcel"]) != "field" else "field") + " " + ("grain" if L["crop"] == "grain" else "other")
            L.setdefault("sow", collections.Counter())
            L["sow"][kind + " seed"] += dseed
            L["sow"][kind + " base"] += delta
        elif dseed < -1e-6 and not night:                                # turned under
            L["b"]["turned under"] += delta
            L["tu_pending"] = True
        elif abs(delta) > 1e-9:
            if v.get("failed") and v.get("shown_failed") or (v.get("failed") and new_left == 0):
                L["b"]["blight"] += delta
            else:
                logs = {}
                if P.get("base", 0) > 1e-9 and v.get("base", 0) > 1e-9 and abs(v["base"] - P["base"]) > 1e-9:
                    logs["lying" if P.get("lying") else "ripening"] = math.log(v["base"] / P["base"])
                fa0 = P.get("area_left", 0) / max(1e-9, P.get("area", 1e-9))
                fa1 = v.get("area_left", 0) / max(1e-9, v.get("area", 1e-9))
                if fa0 > 1e-9 and fa1 > 1e-9 and abs(fa1 - fa0) > 1e-9:
                    logs["frost" if night else "turned under"] = math.log(fa1 / fa0)
                if abs(v.get("rot", 1) - P.get("rot", 1)) > 1e-9:
                    logs["rot"] = math.log(v.get("rot", 1) / max(1e-9, P.get("rot", 1)))
                w0, w1 = weed(P) if P.get("area") else 0.0, weed(v)
                if abs(w1 - w0) > 1e-9:
                    logs["weeding"] = math.log((1 + w1) / (1 + w0))
                tot = sum(logs.values())
                if not logs or abs(tot) < 1e-12:
                    L["b"]["left" if new_left < L["L"] else "weeding"] += delta   # rounding, or a residual
                else:
                    for c, x in logs.items():
                        L["b"][c] += delta * x / tot
        L["L"] = new_left
        L["P"] = dict(v)
    for k, L in cur.items():
        L["b"]["standing"] -= L["L"]
        L["end"] = None
        lives.append(L)
    return lives, last_day


def summarise(lives):
    s = collections.Counter()
    for L in lives:
        if L["sown"] is None or L["sown"] >= UPTO or L["seed"] <= 0:
            continue
        s["seed"] += L["seed"]
        s["nominal"] += L.get("nominal", 0.0)
        s["reaped"] += L["ripe"] + L["green_food"]
        s["ripe"] += L["ripe"]
        s["green food"] += L["green_food"]
        s["sowings"] += 1
        for k, x in (L.get("sow") or {}).items():
            s["sow " + k] += x
        tu = L["b"].get("turned under", 0.0)
        s["seed turned under"] += L["seed"] if tu < -0.01 * L["seed"] else 0.0
        for c, x in L["b"].items():
            s[c] += x
        s["check"] += L.get("nominal", 0.0) + sum(L["b"].values()) - (L["ripe"] + L["green_food"])
        if L["end"] is not None:
            s["seed done"] += L["seed"]
            s["reaped done"] += L["ripe"] + L["green_food"]
    return s


def main():
    out, rows = {}, []
    for world, model, run in RUNS:
        p = os.path.join(ROOT, run, "run.db")
        if not os.path.exists(p):
            continue
        lives, last = replay(sqlite3.connect(p))
        s = summarise(lives)
        out[run] = {"world": world, "model": model, "last_day": last, **{k: round(v, 2) for k, v in s.items()},
                    "sowings": [{k: (round(v, 3) if isinstance(v, float) else v) for k, v in L.items() if k not in ("P", "tu_pending", "sow")}
                                | {"b": {c: round(x, 3) for c, x in L["b"].items()}} for L in lives if L["seed"] > 0]}
        rows.append((world, model, run, last, s))
    json.dump(out, open(os.path.join(HERE, "seed_return.json"), "w"), indent=1)
    lines = ["# Why a sowing returns less than three times its seed (O-230)", "",
             f"Sowings made on days 0 to {UPTO - 1}, every crop record replayed from the run journal. Each column is per unit of seed"
             " sown: nominal 3.0, then each cause's change, then what was reaped. Standing = still in the ground on the run's last"
             " day (not lost; the return is on the rest). Generated by `seed_return.py`.", "",
             "| Run | Model | Seed | " + " | ".join(CAUSES) + " | Reaped / seed | Reaped / seed, finished sowings |",
             "|---|---|---|" + "---|" * len(CAUSES) + "---|---|"]
    for world, model, run, last, s in rows:
        sd = max(1e-9, s["seed"])
        cells = " | ".join(f"{s[c] / sd:+.2f}" for c in CAUSES)
        lines.append(f"| {run} (to d{last}) | {model} | {s['seed']:.0f} | {cells} | {s['reaped'] / sd:.2f} | "
                     f"{s['reaped done'] / max(1e-9, s['seed done']):.2f} |")
        assert abs(s["check"]) < 0.01 * max(1, s["nominal"]), (run, s["check"])
    pooled = collections.OrderedDict()
    for world, model, run, last, s in rows:
        key = f"{world}, {model}" if world == "Narrowdale" else f"{world}, {model} ({(n := sum(1 for r in rows if r[0] == world and r[1] == model))} run{'s' if n > 1 else ''})"
        pooled.setdefault(key, collections.Counter()).update(s)
    lines += ["", "## Pooled by world and model", "",
              "Per unit of seed. Base = what the crop would give at sowing (3 x seed x fertility x ground x skill x crop yield x turf,"
              " with the broken-ground bonus). Turned under = the share of seed in sowings later ploughed or hoed under (any part).", "",
              "| World, model | Seed | Base / seed | Weeding | Turned under | Eaten at night | Rot | Blight | Frost | Green, ripening, lying, left | Standing | Reaped / seed | Seed in sowings turned under |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for key, s in pooled.items():
        sd = s["seed"]
        other = s["green"] + s["ripening"] + s["lying"] + s["left"]
        lines.append(f"| {key} | {sd:.0f} | {(s['nominal'] + s['at sowing']) / sd:.2f} | {s['weeding'] / sd:+.2f} | "
                     f"{s['turned under'] / sd:+.2f} | {s['night draws'] / sd:+.2f} | {s['rot'] / sd:+.2f} | {s['blight'] / sd:+.2f} | "
                     f"{s['frost'] / sd:+.2f} | {other / sd:+.2f} | {s['standing'] / sd:+.2f} | {s['reaped'] / sd:.2f} | "
                     f"{s['seed turned under'] / sd:.0%} |")
    tot = collections.Counter()
    for s in pooled.values():
        tot.update(s)
    lines += ["", "## What the sowing itself sets (all runs)", "", "| Sown on | Crop | Seed | Base / seed |", "|---|---|---|---|"]
    for cov in ("field", "turf"):
        for crop in ("grain", "other"):
            sd = tot[f"sow {cov} {crop} seed"]
            if sd > 0:
                lines.append(f"| {'a field' if cov == 'field' else 'turf (not a field: x0.1)'} | {'grain' if crop == 'grain' else 'legumes and others'}"
                             f" | {sd:.0f} | {(RATIO * sd + tot[f'sow {cov} {crop} base'] - RATIO * sd) / sd:.2f} |")
    agg = collections.defaultdict(collections.Counter)
    for run, r in out.items():
        for L in r["sowings"]:
            if L["sown"] is None or L["sown"] >= UPTO or L["end"] is None:
                continue
            b = L["b"]
            alone = b.get("turned under", 0) > -0.01 * L["seed"]
            for key in ((r["model"] if r["world"] != "Narrowdale" else "Narrowdale (both arms)"), "all runs"):
                a = agg[(key, alone)]
                a["n"] += 1; a["seed"] += L["seed"]; a["reaped"] += L["ripe"] + L["green_food"]
                a["base"] += L["nominal"] + b.get("at sowing", 0) + b.get("weeding", 0)
                for c in ("turned under", "night draws", "rot", "blight", "frost", "green", "left", "ripening", "lying"):
                    a[c] += b.get(c, 0)
    lines += ["", "## Sowings never turned under, against those turned under (finished sowings)", "",
              "| Who | Sowings | n | Seed | Base + weeding / seed | Turned under | Eaten at night | Rot | Blight | Frost | Green | Left, ripening, lying | Reaped / seed |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for key in ("Opus", "Sonnet", "Haiku", "Narrowdale (both arms)", "all runs"):
        for alone in (True, False):
            a = agg[(key, alone)]
            if not a["n"]:
                continue
            sd = a["seed"]
            lines.append(f"| {key} | {'never turned under' if alone else 'turned under, all or part'} | {a['n']} | {sd:.0f} | "
                         f"{a['base'] / sd:.2f} | {a['turned under'] / sd:+.2f} | {a['night draws'] / sd:+.2f} | {a['rot'] / sd:+.2f} | "
                         f"{a['blight'] / sd:+.2f} | {a['frost'] / sd:+.2f} | {a['green'] / sd:+.2f} | "
                         f"{(a['left'] + a['ripening'] + a['lying']) / sd:+.2f} | {a['reaped'] / sd:.2f} |")
    open(os.path.join(HERE, "seed_return.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    chart(pooled)


def chart(pooled):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    segs = [("reaped", "Reaped", "#257de0"), ("turned under", "Ploughed or hoed under", "#f47230"),
            ("night draws", "Eaten or trampled at night", "#00b894"), ("rot", "Rotted, reaped late", "#f2a600"),
            ("blight", "Blight", "#ee7fac"), ("frost", "Frost", "#6a4ce2"), ("other", "Green, ripening, lying, left", "#999999"),
            ("standing", "Still standing at the end", "#d9d9d9")]
    keys = list(pooled)[::-1]
    fig, ax = plt.subplots(figsize=(11, 0.55 * len(keys) + 1.8))
    for i, k in enumerate(keys):
        s = pooled[k]
        sd = s["seed"]
        vals = {"reaped": s["reaped"], "turned under": -s["turned under"], "night draws": -s["night draws"], "rot": -s["rot"],
                "blight": -s["blight"], "frost": -s["frost"], "other": -(s["green"] + s["ripening"] + s["lying"] + s["left"]),
                "standing": -s["standing"]}
        x = 0.0
        for key, lab, col in segs:
            v = max(0.0, vals[key] / sd)
            if v > 0:
                ax.barh(i, v, left=x, color=col, height=0.62, edgecolor="white", linewidth=1.5)
            x += v
        ax.text(x + 0.05, i, f"{s['reaped'] / sd:.2f} reaped", va="center", fontsize=8.5, color="#191919")
    ax.axvline(3.0, color="#191919", lw=1, ls="--")
    ax.text(3.02, len(keys) - 0.45, "nominal: 3 x seed", fontsize=8.5, color="#191919")
    ax.set_yticks(range(len(keys)), keys, fontsize=9)
    ax.set_xlabel("per unit of seed sown (sowings of days 0 to 39, followed to the run's end)")
    ax.set_title("Where a sowing's yield went: the bar is the base set at sowing plus weeding", fontsize=11, loc="left")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.grid(axis="x", color="#e6e6e6", lw=0.8)
    ax.set_axisbelow(True)
    from matplotlib.patches import Patch
    ax.legend([Patch(color=c) for _, _, c in segs], [lab for _, lab, _ in segs], loc="upper center", bbox_to_anchor=(0.5, -0.12 - 0.02 * (8 / len(keys))), ncol=4, frameon=False, fontsize=8.5)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "seed_return.png"), dpi=150)


if __name__ == "__main__":
    main()
