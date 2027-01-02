"""Run a trial at a level: python -m checks trials [NAME...] [--levels script,told] [--models claude-sonnet-5-6] [--times N] [--out DIR] [--json FILE]

Only the people the trial is about are played by the model; the rest are the engine's scripted bots, so a trial costs a few calls.
The script level calls no model."""
from __future__ import annotations

import contextlib
import io
import json
import shutil
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from checks.journal import Journal
from checks.trials import LEVELS, world
from checks.trials import levels as has

LOOK = {"script": "the mechanic", "told": "the acts as written, or the page around them", "wants": "how the page shows the way to do it",
        "need": "the reason to do it, or whether the model sees it"}


class Played(Journal):
    """A trial's journal, with the two things only a local run keeps: the night's record and the day's ledger."""
    def night(self, day) -> dict:
        rows = [json.loads(x) for x in (self.path / "days.jsonl").read_text().splitlines()]
        return next((r for r in rows if r.get("day") == day), {})

    def today(self, day) -> dict:
        from cybertron2.engine import journal as JN
        return JN.checkpoint(self.path / "run.db", f"d{day}.settle")["world"].get("today") or {}


def every() -> list:
    from checks.trials.chains import CHAINS
    from checks.trials.village import TRIALS
    return TRIALS + CHAINS


def one(name, level, model, out, n=0) -> dict:
    from cybertron2.engine import day as DY, run as R
    t = next(x for x in every() if x.name == name)
    spec = world(t, level)
    spec["seed"] = 5 + n
    actors = list(t.acts)
    for who, a in spec["agents"].items():
        if a.get("model"):
            a["model"] = model if who in actors and level != "script" else "bot"
    d = Path(out) / f"{name}.{level}.{model if level != 'script' else 'bot'}.{n}"
    shutil.rmtree(d, ignore_errors=True)
    d.parent.mkdir(parents=True, exist_ok=True)
    f = d.parent / (d.name + ".json")
    f.write_text(json.dumps(spec))
    if level == "script" and t.offers:                                    # an offer is not an act: the scripted bot makes it as it plans
        plan = DY.bot_plan

        def with_offers(w, who, *a, **k):
            out = plan(w, who, *a, **k)
            talk = a[0] if a else k.get("talk")
            mine = [{k: v for k, v in o.items() if k != "day"} for o in t.offers.get(who) or [] if o.get("day", 1) == w.d + 1]
            return {**out, "offers": mine} if mine and not talk else out
        DY.bot_plan = with_offers
    row = {"trial": name, "level": level, "model": model if level != "script" else "script", "n": n, "dir": str(d)}
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            R.run(str(f), str(d), ungated=True, workers=4)
        j = Played(d)
        row["done"] = bool(t.done(j))
        if t.steps:
            row["steps"] = t.steps(j)
        row["acts"] = {w: [a for (who, day), p in j.plans.items() if who == w and day == 0 for a in p] for w in actors}
        row["offers"] = {w: [o for q in j.asked if q.who == w for o in q.reply.get("offers") or []] for w in actors}
        row["told"] = {w: j.results(w, 0)[:1500] for w in actors}
        errs = [q for q in j.asked if q.who in actors]
        row["calls"] = len(errs) if level != "script" else 0
    except Exception as e:                                                # noqa: BLE001 (a trial that cannot run is a result)
        row["done"], row["error"] = None, f"{type(e).__name__}: {e}"[:400]
    return row


def verdict(rows) -> list:
    """For each trial and model: the first level that fails, and where to look."""
    out = []
    for name in dict.fromkeys(r["trial"] for r in rows):
        for model in dict.fromkeys(r["model"] for r in rows if r["model"] != "script") or ["script"]:
            got = {}
            for lv in LEVELS:
                rs = [r for r in rows if r["trial"] == name and r["level"] == lv and r["model"] in (model, "script") and r["done"] is not None]
                if rs:
                    got[lv] = (sum(r["done"] for r in rs), len(rs))
            first = next((lv for lv in LEVELS if lv in got and got[lv][0] * 2 <= got[lv][1]), None)
            out.append({"trial": name, "model": model, "levels": got, "fails_at": first, "look_at": LOOK.get(first)})
    return out


def main(names, levels, models, times, out=None, js=None, jobs=4) -> list:
    out = out or tempfile.mkdtemp(prefix="trials_")
    todo = [(t.name, lv, m, n) for t in every() if not names or t.name in names for lv in levels if lv in has(t)
            for m in (models if lv != "script" else models[:1]) for n in range(times)]
    with ProcessPoolExecutor(jobs) as ex:
        rows = [f.result() for f in [ex.submit(one, a, b, c, out, n) for a, b, c, n in todo]]
    if js:
        Path(js).write_text(json.dumps(rows, indent=1))
    for r in rows:
        if r.get("error"):
            print(f"{r['trial']} {r['level']} could not run: {r['error']}")
    for r in rows:
        if r.get("steps"):
            print(f"{r['trial']} {r['level']} {r['model']} {r['n']}: " + ", ".join(f"{k} {'day ' + str(d) if d else 'never'}" for k, d in r["steps"]))
    for v in verdict(rows):
        print(f"{v['trial']:<9} {v['model']:<20} " + "  ".join(f"{k} {a}/{b}" for k, (a, b) in v["levels"].items())
              + (f"   fails at {v['fails_at']}: look at {v['look_at']}" if v["fails_at"] else "   passes"))
    return rows
