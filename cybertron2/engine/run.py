"""A run (spec/record, execution.md): started from a world file, or resumed, continued or replayed from its journal; the day's events
(day.DAY) put on the scheduler (DA-16) and played in order, each journal step opened at its first event and committed after its
last. What a day is lives in day.py.

Logs in the run directory: run.json, turns.jsonl, days.jsonl, perception.jsonl, memory.jsonl, state.json; and the journal, run.db
(spec/record: every request and answer by key, every event and change, a checkpoint at each committed step).
"""
from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

from cybertron2.engine import branch as BR, day as DY, journal as JN, prompt as PR, scheduler as SCH
from cybertron2.engine.converse import Conversations
from cybertron2.engine.day import Abandoned, HumanTurn, UsageStop
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.features.bots import api as BLV
from cybertron2.engine import exchange as EX
from cybertron2.engine import views as VW
from cybertron2.engine.features.waters import api as WA
from cybertron2.engine.features.gear import api as GE


def _runner(J, cost, conv, d) -> dict:
    """The runner's own state at a commit (journal.md, Checkpoints): each agent's running conversation, the cost so far, and what the
    day's steps carry between them. Long texts are stored once as blobs and referred to by sha."""
    def slim(x):
        if isinstance(x, str) and len(x) > 200:
            return {"$blob": J.blob(x)}
        if isinstance(x, dict):
            return {str(k): slim(v) for k, v in x.items()}
        if isinstance(x, (list, tuple, set)):
            return [slim(v) for v in x]
        return x
    convs = {n: {**{k: v for k, v in c.items() if k not in ("messages", "session")}, "messages": slim(c["messages"])}
             for n, c in conv.c.items()}
    return {"cost": cost, "conversations": convs, "carry": slim(d.carried())}


def _abandon(J, out, day, days, tally, why) -> str:
    """Drop the day (cybertron 1's fail-stop): its steps are marked aborted and its failed calls set aside, so that a resume plays it
    again, reusing the answers that came and asking the failed ones again; STOPPED.md says why."""
    J.abandon_day(day)
    kept = "the start of the run" if day == 0 else f"the end of day {day}"
    samples, seen = [], set()
    for who, err in tally.errors:
        if str(err)[:120] not in seen:
            seen.add(str(err)[:120])
            samples.append(f"- {who}: {str(err)[:400]}")
    (out / "STOPPED.md").write_text("\n".join([
        "# Run stopped", "", f"- When: {time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"- Day {day + 1} of {days} was abandoned: {why} (the stop is at {tally.frac:.0%} of max({tally.planned} planned decisions, "
        "calls made)).",
        f"- The run is kept as of {kept}; the day's answers that came are kept and reused, the failed calls are set aside (journal "
        "table `abandoned`) and will be asked again.",
        f"- Continue with `python -m cybertron2.engine resume {out}` once the cause is fixed (a usage limit: after it resets).", "",
        "## Sample errors", ""] + samples[:5]) + "\n")
    return f"day {day + 1}: {why}; the day was abandoned and the run kept as of {kept}. Resume to play day {day + 1} again."


def day0_capacity(spec, checks=None) -> dict:
    """The world's carrying capacity at its start, by this engine's own rules (cybertron2/capacity, D4-102), from the start checks
    the caller passed (cybertron2/start_checks.py): stored in the journal so a run's baseline is its own, whatever the engine
    becomes. Never stops a run; a run started without the checks stores that it was not measured."""
    if checks is None:
        return {"error": "not measured: the run was started without its start checks (cybertron2/start_checks.py)"}
    try:
        rep = checks.capacity(spec)
        keep = {}
        for nid, r in rep["nodes"].items():
            keep[nid] = {"people": r["people"], "buffer_days": r["buffer_days"], "first_harvest": r["first_harvest"]["first"],
                         "lost_to_frost": len(r["first_harvest"]["lost_to_frost"]),
                         "levels": {l: {"supported": v["supported"], "ratio": v["ratio"]} for l, v in r["levels"].items()},
                         "fuel": {l: v["supported"] for l, v in r["fuel"]["levels"].items()}}
        return {"year": rep["year"], "nodes": keep}
    except Exception as e:                                                 # a world the model cannot read: say so, run on
        return {"error": f"{type(e).__name__}: {str(e)[:200]}"}


STANDARD = {"ages": True}                                                           # what every current world sets (38.70b)


def settings_line(spec) -> str:
    """The world's settings at the start of a run, and a warning for any standard one that is off."""
    keys = ("evening", "ages", "lifespan", "packs", "children", "memory", "memory_at_evening", "llm")
    line = "settings: " + "; ".join(f"{k}={spec.get(k)!r}" for k in keys)
    dev = [k for k in ("runs_set_nights", "household_models", "child_model", "seat_models", "packs_off") if spec.get(k)]   # deviations a world declares (D2-231,
    if dev:                                                                              # D4-115); farming switched off (W-69)
        line += "; " + "; ".join(f"{k}={spec.get(k)!r}" for k in dev)
    sw = {k: v for k, v in (spec.get("wild") or {}).items() if k in ("kinds_off", "runs_off", "resident_fish")}
    if sw:                                                                              # the wild's food sources switched (W-69)
        line += "; " + "; ".join(f"wild.{k}={v!r}" for k, v in sw.items())
    off = [k for k, v in STANDARD.items() if spec.get(k) != v]
    return line + (f"\nWARNING: standard settings off in this world: {', '.join(off)}" if off else "")


NOT_CHECKED = "gate: not checked (the run was started without its start checks)"


def start_gate(spec, ungated=False, checks=None) -> dict:
    """The gate check before a new run in which anyone acts by a model (Q-100, W-111 §4): a world it refuses is not run, unless the
    world waives the check with a reason (`gate.waive`) or the run is started --ungated; either way the run's first lines and its
    run.json say so. A run with no model calls (bots, people at the keyboard) is not checked, and says that. The check is the
    caller's (`checks`: cybertron2/start_checks.py, which the program's entry passes); a run started without it says so."""
    paid = any(a.get("model") not in (None, "bot", "human") for a in (spec.get("agents") or {}).values())
    rep = checks.gate(spec) if paid and checks is not None else None
    line = checks.gate_line(rep, ungated) if checks is not None else NOT_CHECKED
    print(line, flush=True)
    if rep and rep["verdict"] == "refuse" and not ungated:
        for x in rep["refuse"]:
            print(f"  refuse {x['check']:6} {x['text']}", flush=True)
        raise SystemExit("the gate check refuses this world (above): fix it, waive a check in the world file with its reason "
                         "(gate: {waive: {P20: \"why\"}}), or start the run --ungated")
    return {"line": line, "verdict": rep["verdict"] if rep else "not checked", "ungated": bool(ungated and rep and rep["verdict"] == "refuse"),
            "refuse": [x["text"] for x in rep["refuse"]] if rep else [],
            "waived": [{"check": x["check"], "reason": x["reason"], "text": x["text"]} for x in rep["waived"]] if rep else []}


def run(spec_path, out_dir=None, backend=None, days=None, workers=12, bots=False, seed=None, until=None, mode="start", responders=None,
        ungated=False, under=None, declared=None, checks=None):
    """mode "start": a new run from a world file; "resume": go on with the run in out_dir from its journal (every answered request
    reused, the first step not committed run again live); "replay": play the run in out_dir again from its record alone, in a
    scratch copy, checking every committed step's state against its checkpoint, and return what was found. `until`: pause after
    that step's commit (execution.md). A new run with no `out_dir` is named by the engine and goes in the folder `under` (naming.py).
    `declared`: {"experiment", "arm"}, what the run is for (experiments.py). `checks`: what a new run checks at its start (cybertron2/start_checks.py:
    the gate check and the capacity baseline), passed by the program's entry; the engine imports no tool (DA-24 item 6)."""
    out = Path(out_dir) if out_dir else None
    gate = None
    if mode == "start":
        if out and (out / "run.db").exists():
            raise SystemExit(f"{out} holds a run already: resume it, or start the new one in another folder")   # never over another run (DE-3)
        spec = load_spec(spec_path)
        if seed is not None:
            spec["seed"] = int(seed)
        if days:
            spec["days"] = int(days)
        print(settings_line(spec), flush=True)
        if bots:
            spec["bots"] = True                                             # those who come of age are bots too
            if isinstance(bots, str):                                       # --bots POLICY: a livelihood's bots (W-69)
                spec["bot_livelihood"] = BLV.check(bots)
            for a in spec["agents"].values():
                if a.get("model"):
                    a["model"] = "bot"
        for name, who in (responders or {}).items():                        # --as NAME=human|bot|model:<id>
            spec["agents"][name]["model"] = who.split(":", 1)[1] if who.startswith("model:") else who
        gate = start_gate(spec, ungated, checks=checks)
    else:
        src = Path(out_dir) / "run.db"
        if not src.exists():
            raise SystemExit(f"{src}: no journal to {mode} from")
        spec = json.loads(dict(JN.read(src, "SELECT key, value FROM meta"))["spec"])
        backend = backend or json.loads((Path(out_dir) / "run.json").read_text()).get("backend")
        gate = json.loads((Path(out_dir) / "run.json").read_text()).get("gate")             # the gate as it stood at the start
        if mode == "continue":
            at = json.loads(dict(JN.read(src, "SELECT key, value FROM meta"))["continue"])["at"]
            restored = JN.checkpoint(src, at)
        if mode == "resume_last":                                           # from the end of the last day done (D4-124)
            done = [s for (s,) in JN.read(src, "SELECT step FROM steps WHERE status = 'committed' AND step LIKE '%.memory'")]
            if not done:
                raise SystemExit(f"{src}: no finished day to go on from")
            at = max(done, key=lambda s: int(s.split(".")[0][1:]))
            restored = JN.checkpoint(src, at)
            if days:                                                        # played on past the world's own length
                spec["days"] = int(days)
        if mode == "replay":                                                # never touch the run itself
            import shutil
            import tempfile
            out = Path(tempfile.mkdtemp(prefix="replay_"))
            import sqlite3
            db = sqlite3.connect(str(src))
            db.execute("PRAGMA wal_checkpoint(FULL)")                       # fold the WAL in before copying
            db.close()
            shutil.copy(src, out / "run.db")
    w = World(spec)
    start_day = 0
    if mode in ("continue", "resume_last"):                                 # the world as it was at the end of that day
        w.s = restored["world"]
        WA.link(w)                                                          # a body's stock one record again (D2-229)
        GE.check(w.s)                                                       # its pieces and laid gear as declared (DA-24 rule C)
        start_day = int(at.split(".")[0][1:]) + 1
    backend = backend or os.environ.get("LLM_BACKEND") or "claude_code"
    if out is None:
        from cybertron2.engine import naming as NM
        out = NM.new_dir(w, under or NM.RUNS)
        print(f"run: {out}", flush=True)                                    # said first: a run is resumed, watched and published by it
    out.mkdir(parents=True, exist_ok=True)
    systems = {n: PR.system_prompt(Here(w, n), Mind(w, n)) for n in w.agents_acting()}
    (out / "run.json").write_text(json.dumps({"spec": spec, "backend": backend, "systems": systems, "gate": gate,
                                              "models": {n: a["model"] for n, a in w.s["people"].items()}}, indent=1))
    files = {k: open(out / f"{k}.jsonl", "a" if mode == "resume_last" else "w") for k in ("turns", "days", "perception", "memory")}
    conv = Conversations(out, chunk=int((spec.get("memory") or {}).get("chunk", 3)), backend=backend)
    J = w.journal = JN.Journal(out / "run.db")
    if mode == "start":
        J.start(spec, w.seed, {n: (a["model"] if a.get("model") in (None, "bot") else f"model:{a['model']}") for n, a in w.s["people"].items()})
        J.until = until
        J.meta("capacity", day0_capacity(spec, checks))                            # the run's own baseline (D4-103; economic_calibration G)
        J.meta("gate", gate)                                               # what the gate found at the start (W-111 §4)
        if declared:
            J.meta("experiment", declared)
    elif mode in ("continue", "resume_last"):
        J.until = until
        if mode == "resume_last":                                           # the steps committed after that day replayed from the record
            J.resume(strict=False, until=until, kind="resume_last")
        if days:
            J.meta("spec", spec)                                            # a later resume plays to the new length
    else:
        J.resume(strict=mode == "replay", until=until)
    J.after_commit = lambda step: BR.after_commit(w, J, step)
    if mode == "resume_last":                                               # interventions after that day: never in its checkpoint
        BR.after_commit(w, J, at)
    stopped = None
    if mode in ("resume", "resume_last") and (out / "STOPPED.md").exists():               # a resumed run shows only a current stop
        with open(out / "stop_history.md", "a") as h:
            h.write((out / "STOPPED.md").read_text() + "\n")
        (out / "STOPPED.md").unlink()
    cost = 0.0
    last_system = dict(systems)
    extra_cost = [0.0]
    if mode in ("continue", "resume_last"):                                 # the runner as it was: conversations, cost, systems
        r = JN.unslim(restored["runner"], out / "run.db")
        cost = float(r["cost"])
        conv.c = {n: {**c, "session": None} for n, c in r["conversations"].items()}
        last_system.update(r["carry"].get("last_system") or {})
    d = DY.Day(systems=systems, last_system=last_system, extra_cost=extra_cost)   # what the day's steps hand on
    rr = DY.Run(w=w, J=J, conv=conv, backend=backend, workers=workers, files=files, spec=spec, mode=mode, cost=cost)
    finished = False
    day = start_day
    step = None                                                             # the journal step open, if any
    try:
        sched = SCH.Scheduler()                                              # the day as recurring events (DA-16)
        sched.daily(start_day, [(name, t, s) for name, t, s, _ in DY.DAY])
        for ev in sched.run(w.days):
            day = ev.day
            if step is not None and (ev.step, ev.day) != step:              # the step's last event done: its checkpoint
                J.commit(w.s, _runner(J, rr.cost, conv, d))
                step = None
            if ev.step is not None and step is None:
                J.open_step(day, ev.step)
                step = (ev.step, ev.day)
            if DY.EVENTS[ev.name](rr, d, day):
                break
        if step is not None:
            J.commit(w.s, _runner(J, rr.cost, conv, d))
        finished = True
    except JN.Paused as e:
        print(str(e), flush=True)
    except Abandoned as e:
        stopped = _abandon(J, out, day, w.days, d.tally, str(e))
        print(stopped, flush=True)
    except HumanTurn as e:
        stopped = f"waiting for {e}: answer with `play {out} --as NAME` (or the api), then the run goes on"
        print(stopped, flush=True)
    except UsageStop as e:
        stopped = f"stopped before day {day}: {e}. Resume with `python -m cybertron2.engine resume {out}`."
        (out / "STOPPED.md").write_text(f"# Run stopped\n\n- {stopped}\n")
        print(stopped, flush=True)
    if stopped is None:
        w.save(out / "state.json")
    if mode != "replay" and finished:
        J.meta("ended", {"day": w.d, "alive": len(w.living()), "cost_usd": round(rr.cost, 4)})
    report = {"checked": J.checked, "mismatches": J.mismatches, "at": J.step}
    J.close()
    w.journal = None
    conv.close()
    for f in files.values():
        f.close()
    return report if mode == "replay" else out


def main(argv=None, checks=None):
    ap = argparse.ArgumentParser(prog="cybertron2.engine")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("spec")
    r.add_argument("--dir", help="the folder the run's own folder is made in (default: runs); the engine names the run (naming.py)")
    r.add_argument("--experiment", help="the experiment it is for: an id in docs/cybertron2/experiments.yaml")
    r.add_argument("--arm", help="which arm of it")
    r.add_argument("--days", type=int)
    r.add_argument("--backend")
    r.add_argument("--workers", type=int, default=12)
    r.add_argument("--bots", nargs="?", const=True, default=False, metavar="POLICY",
                   help="everyone scripted; with a livelihood's POLICY (e.g. runs), its competent bots (engine/features/bots/)")
    r.add_argument("--seed", type=int)
    r.add_argument("--until", help="pause after this step's commit, e.g. d10.memory")
    r.add_argument("--as", dest="as_", action="append", default=[], help="NAME=human|bot|model:<id>")
    r.add_argument("--ungated", action="store_true", help="run a world the gate check refuses (said in the run's first lines and "
                   "its record)")
    g = sub.add_parser("resume")
    g.add_argument("run")
    g.add_argument("--until")
    g.add_argument("--backend")
    g.add_argument("--workers", type=int, default=12)
    g.add_argument("--from-last", action="store_true", help="go on from the end of the last finished day, without replaying the "
                   "days before it (interventions put in after that day are applied)")
    p = sub.add_parser("replay")
    p.add_argument("run")
    p.add_argument("--to", help="stop after this step")
    x = sub.add_parser("rewind")
    x.add_argument("run")
    x.add_argument("--to", required=True)
    x.add_argument("--dir", help="default: beside RUN; the engine names it")
    f = sub.add_parser("fork")
    f.add_argument("run")
    f.add_argument("--at", required=True)
    f.add_argument("--dir", help="default: beside RUN; the engine names each")
    f.add_argument("--apply", help="a YAML list of interventions: {after, op, place, args, note}")
    f.add_argument("--replicates", type=int)
    f.add_argument("--as", dest="as_", action="append", default=[], help="NAME=model:<id>|bot|human")
    f.add_argument("--backend")
    f.add_argument("--workers", type=int, default=12)
    f.add_argument("--no-play", action="store_true", help="make the fork without playing it on")
    c = sub.add_parser("continue")
    c.add_argument("run")
    c.add_argument("--at", required=True)
    c.add_argument("--dir", help="default: beside RUN; the engine names it")
    c.add_argument("--backend")
    c.add_argument("--workers", type=int, default=12)
    c.add_argument("--days", type=int, help="play on to this many days in all (past the world's own length)")
    b = sub.add_parser("branches")
    b.add_argument("run")
    e = sub.add_parser("export")
    e.add_argument("runs", nargs="+")
    e.add_argument("--out", required=True)
    i = sub.add_parser("import")
    i.add_argument("src")
    i.add_argument("--out", required=True)
    pb = sub.add_parser("publish")
    pb.add_argument("runs", nargs="+")
    pb.add_argument("--staging")
    pb.add_argument("--repo")
    pb.add_argument("--push", action="store_true")
    pb.add_argument("--viewer", action=argparse.BooleanOptionalAction, default=None,
                    help="the website's files for each run too (default: for runs that have played their planned days)")
    tb = sub.add_parser("tables", help="analysis tables and chart files for published runs (default: those with none yet)")
    tb.add_argument("runs", nargs="*")
    tb.add_argument("--force", action="store_true", help="build again those already built")
    tb.add_argument("--out", help="build here only, uploading nothing")
    tb.add_argument("--versions", action="store_true", help="only work out each published run's engine version again, in the catalogue")
    tb.add_argument("--repo")
    tb.add_argument("--jobs", type=int, default=3)
    cd = sub.add_parser("card", help="the dataset's front page, worked out from what is published")
    cd.add_argument("--push", action="store_true", help="put it up")
    cd.add_argument("--repo")
    xp = sub.add_parser("experiments", help="check docs/cybertron2/experiments.yaml against the published runs, and list those in none")
    xp.add_argument("--push", action="store_true", help="publish it for the website")
    xp.add_argument("--repo")
    ft = sub.add_parser("fetch")
    ft.add_argument("run_id")
    ft.add_argument("--revision")
    ft.add_argument("--repo")
    ft.add_argument("--out", required=True)
    cx = sub.add_parser("context")
    cx.add_argument("run")
    cx.add_argument("key", nargs="?", help="a request key; without it, the agent's latest")
    cx.add_argument("--agent")
    fr = sub.add_parser("frames")
    fr.add_argument("run")
    fr.add_argument("--out", required=True)
    pl = sub.add_parser("play")
    pl.add_argument("run")
    pl.add_argument("--as", dest="agent", required=True)
    pl.add_argument("--backend")
    sv = sub.add_parser("serve")
    sv.add_argument("run")
    sv.add_argument("--port", type=int, default=8765)
    sv.add_argument("--backend")
    sv.add_argument("--new", help="a world file: start a new run in RUN first, with --as played by a person")
    sv.add_argument("--as", dest="agent", help="the person you play (with --new; the page shows only their turns)")
    sv.add_argument("--days", type=int)
    sv.add_argument("--bots", action="store_true", help="with --new: everyone else scripted (no model calls), to try it out")
    dp = sub.add_parser("dump")
    dp.add_argument("run")
    dp.add_argument("--table", default="events")
    args = ap.parse_args(argv)
    from cybertron2.engine import naming as NM
    if args.cmd == "run":
        from cybertron2.engine import experiments as XP
        if args.arm and not args.experiment:
            raise SystemExit("--arm needs --experiment")
        print(run(args.spec, None, args.backend, args.days, args.workers, args.bots, args.seed, until=args.until,
                  responders=dict(a.split("=", 1) for a in args.as_), ungated=args.ungated, under=args.dir,
                  declared={"experiment": XP.check_id(args.experiment), "arm": args.arm} if args.experiment else None, checks=checks))
    elif args.cmd == "resume":
        print(run(None, args.run, args.backend, workers=args.workers, until=args.until,
                  mode="resume_last" if args.from_last else "resume"))
    elif args.cmd == "rewind":
        print(BR.rewind(args.run, args.to, NM.branch_dir(args.run, under=args.dir)))
    elif args.cmd == "fork":
        import yaml
        ivs = yaml.safe_load(open(args.apply)) if args.apply else None
        who = dict(a.split("=", 1) for a in args.as_)
        outs = (BR.replicates(args.run, args.at, args.dir, args.replicates, ivs, who) if args.replicates
                else [BR.fork(args.run, args.at, NM.branch_dir(args.run, who, args.dir), ivs, who)])
        for o in outs:
            print(o if args.no_play else run(None, o, args.backend, workers=args.workers, mode="resume"))
    elif args.cmd == "continue":
        out = BR.continue_(args.run, args.at, NM.branch_dir(args.run, under=args.dir))
        print(run(None, out, args.backend, days=args.days, workers=args.workers, mode="continue"))
    elif args.cmd == "branches":
        print(json.dumps(BR.branches(args.run), indent=1))
    elif args.cmd in ("export", "import", "publish", "fetch"):
        if args.cmd == "export":
            for r in args.runs:
                print(EX.export(r, args.out))
        elif args.cmd == "import":
            print(EX.import_(args.src, args.out))
        elif args.cmd == "publish":
            root = EX.publish(args.runs, args.staging, args.push, args.repo, args.viewer)
            print(f"{'uploaded' if args.push else 'staged (dry run: add --push to upload)'}: {root}")
        else:
            print(EX.fetch(args.run_id, args.out, args.revision, args.repo))
    elif args.cmd == "tables":
        from cybertron2.engine import tables as TB
        if args.versions:
            TB.versions(args.out, args.repo)
        else:
            TB.backfill(args.runs or None, args.out, args.force, args.repo, args.jobs)
    elif args.cmd == "card":
        from cybertron2.engine import card as CD
        CD.main(args.push, args.repo)
    elif args.cmd == "experiments":
        from cybertron2.engine import experiments as XP
        return XP.main(args.push, args.repo)
    elif args.cmd == "context":
        key = args.key or [r for r in VW.requests(args.run, agent=args.agent)][-1]["key"]
        print(json.dumps(VW.context(args.run, key), indent=1))
    elif args.cmd == "frames":
        Path(args.out).mkdir(parents=True, exist_ok=True)
        (Path(args.out) / "layout.json").write_text(json.dumps(VW.layout(args.run)))
        (Path(args.out) / "frames.json").write_text(json.dumps(VW.frames(args.run)))
        print(args.out)
    elif args.cmd == "play":
        from cybertron2.engine import api as API
        API.play(args.run, args.agent, args.backend)
    elif args.cmd == "serve":
        from cybertron2.engine import api as API
        API.serve(args.run, args.port, args.backend, new=args.new, agent=args.agent, days=args.days, bots=args.bots, checks=checks)
    elif args.cmd == "dump":
        rows = {"events": VW.events, "changes": VW.changes, "calls": VW.calls, "steps": VW.steps}[args.table](args.run)
        for r in rows:
            print(json.dumps(r))
    elif args.cmd == "replay":
        rep = run(None, args.run, until=args.to, mode="replay")
        print(json.dumps(rep, indent=1))
        if rep["mismatches"]:
            raise SystemExit(1)
