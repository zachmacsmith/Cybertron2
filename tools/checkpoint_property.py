#!/usr/bin/env python3
"""The checkpoint property (the overhaul's build plan, wave 0 step 0.2; thread WA-8): a checkpoint plus the changes the journal
logged after it gives the next checkpoint.

Every physical change goes through `World.apply` and is journalled with its arguments (spec/core/architecture.md, D4-34, D1-4), so
replaying a step's logged changes on the checkpoint before it must give the checkpoint after it. Where it does not, something was
written outside `apply`, or the journal filed a change under the wrong step. Each difference is classed:
  - designed: stores written outside `apply` by design (perception's `mind` and `know`, D1-4; the logs, the id counter, the clock);
  - known: leaks already found, each with the step of the build plan that closes it;
  - unexpected: anything else, named by its path. The check fails on these.

Replay notes. Changes made inside another primitive are marked `within` and not replayed (the outer one makes them). A primitive
that makes a new id draws it from `seq`, which events also advance outside `apply` (a known leak), so the replay gives it the id
the journal logged. Water bodies are re-linked after each checkpoint is loaded (D2-229).

  python3 tools/checkpoint_property.py RUN_DIR      prints the check of a run's directory as JSON
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
import zlib
from pathlib import Path

DESIGNED = {
    "/mind": "the mind: perception, notes and memory write it (D1-4)",
    "/know": "knowledge: perception and learning write it (D1-4)",
    "/events": "the event log (the journal keeps events in its own table)",
    "/acts": "the action record (D2-39)",
    "/log": "the day log",
    "/day": "the clock",
}
KNOWN = {
    "/seq": "the id counter: events and records advance it outside apply, so replay takes a new thing's id from the journal "
            "(wave 2.1, state fragments)",
    "/today": "the day's scratch: its keys get owners in wave 2.1",
    "/fuse_calls": "the urgent calls' log, written directly (wave 2.1)",
    "/transit": "journeys under way, written directly (wave 2.1)",
    "/tags": "tags, written directly (wave 2.1)",
    "/life": "the dawn's growing-up record, appended directly by run.py (wave 2.1)",
    "/people/*/walked": "set through apply at the evening's close after the evening step committed: filed under the evening, seen "
                        "at the next checkpoint (wave 2.3, the body)",
    "/people/*/tired": "as walked (wave 2.3, the body)",
    "/claims/*": "claims written directly (world.py's claim and its ending; wave 8.1, society)",
    "/parcels/*/crop": "a crop's area left written directly by farm.py and strips.py (wave 2.4, fields with several writers)",
}
TABLES = ("people", "containers", "parcels", "herds", "buildings", "claims", "institutions", "offers", "agreements", "nodes", "roads")
NEW_ID = re.compile(r"(\d+)$")


def pattern(path: str) -> str:
    """A difference's path with record ids as *: /people/Alard/walked -> /people/*/walked; logs and lists by their key."""
    parts = re.sub(r"\[\d+\]", "", path.split(" (")[0]).split("/")
    if len(parts) > 1 and parts[1] in TABLES:
        return "/".join(parts[:2] + ["*"] + parts[3:4]) if len(parts) > 3 else "/".join(parts[:2] + ["*"])
    return "/".join(parts[:2])


def classify(pat: str) -> tuple:
    for table in (DESIGNED, KNOWN):
        for k, why in table.items():
            if pat == k or pat.startswith(k.rstrip("*").rstrip("/") + "/") and k.endswith("*"):
                return ("designed" if table is DESIGNED else "known"), why
    return "unexpected", ""


def check(run_dir) -> dict:
    """{"steps": checked, "differences": {pattern: {"class", "why", "count", "first": [step, path]}}, "errors": [...]}."""
    from cybertron2.engine import journal as JN
    from cybertron2.engine.features.waters import api as WA
    from cybertron2.engine.world import PRIMITIVES, World
    run_dir = Path(run_dir)
    con = sqlite3.connect(str(run_dir / "run.db"))
    w = World(json.loads((run_dir / "run.json").read_text())["spec"])
    cks = list(con.execute("SELECT s.step, s.attempt, c.z FROM steps s JOIN checkpoints c ON c.step = s.step AND c.attempt = "
                           "s.attempt WHERE s.status = 'committed' ORDER BY s.rowid"))
    diffs, errors = {}, []
    for (_, _, z0), (s1, a1, z1) in zip(cks, cks[1:], strict=False):
        w.s = json.loads(zlib.decompress(z0))["world"]
        WA.link(w)
        try:
            for prim, kw, cause, result in con.execute("SELECT primitive, arguments, cause, result FROM changes WHERE step = ? "
                                                       "AND attempt = ? ORDER BY rowid", (s1, a1)):
                if (json.loads(cause) or {}).get("within") if cause else False:
                    continue
                out = json.loads(result) if result else None
                if isinstance(out, str) and NEW_ID.search(out) and "seq" in w.s:
                    w.s["seq"] = int(NEW_ID.search(out).group(1)) - 1     # the id the journal logged (seq is a known leak)
                PRIMITIVES[prim][0](w, **json.loads(kw))
        except Exception as e:  # noqa: BLE001 -- a change that cannot be replayed is a finding, named by its step
            errors.append(f"{s1}: {prim}: {type(e).__name__}: {e}")
            continue
        want = json.loads(zlib.decompress(z1))["world"]
        for p in JN.differences(json.loads(json.dumps(w.s)), want):
            k = pattern(p)
            d = diffs.setdefault(k, {"count": 0, "first": [s1, p]})
            d["count"] += 1
    con.close()
    for k, d in diffs.items():
        d["class"], d["why"] = classify(k)
    return {"steps": len(cks) - 1, "differences": dict(sorted(diffs.items())), "errors": errors}


def unexpected(result: dict) -> list:
    return [f"{k} ({d['count']}, first at {d['first'][0]}: {d['first'][1]})" for k, d in result.get("differences", {}).items()
            if d["class"] == "unexpected"] + [f"replay error {e}" for e in result.get("errors", [])]


def main() -> int:
    out = check(sys.argv[1])
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return 1 if unexpected(out) else 0


if __name__ == "__main__":
    sys.exit(main())
