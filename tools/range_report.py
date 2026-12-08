"""The range report (DV-5; WV-8 step 4): one statement built over many seeds, its checks and measures as a table, so a world is
judged by the range it is drawn from, not by one draw. Each build is a line of the attempts log (series `range/<statement>`).

    python3 tools/range_report.py cybertron2/specs/ladder/ladder_b13_gen.yaml --seeds 1-20 [--people] [--jobs 4] [--out report.md]
                                  [--resume]

A seed that fails a check is a finding about the generator, not bad luck (DV-4): the table says how often each check fails.
"""
from __future__ import annotations

import argparse
import contextlib
import copy
import io
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("PYTHONHASHSEED", "0")

import yaml  # noqa: E402


def seeds_of(text: str) -> list[int]:
    out = []
    for part in text.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


def build(args) -> dict:
    """One seed: its checks and headline measures (a worker)."""
    path, seed, people = args
    from cybertron2.landgen import settle as ST, write as W
    with open(path) as f:
        s = yaml.safe_load(f)
    s = copy.deepcopy(s)
    s["generate"]["seed"] = seed
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            world, cells, report = W.generate(s, path, people=people)
    except ST.Refused as e:
        return {"seed": seed, "statement": s, "outcome": "refused", "reason": f"settle: {e}", "checks": {}, "measures": {}}
    except Exception as e:  # noqa: BLE001 (reported, not raised)
        return {"seed": seed, "statement": s, "outcome": "error", "reason": f"{type(e).__name__}: {e}", "checks": {}, "measures": {}}
    checks = {k: bool(v["ok"]) for k, v in report["checks"].items()}
    cap = (report["checks"].get("capacity") or {}).get("detail") or {}
    measures = {"settlements": sum(1 for v in report["nodes"].values() if v["kind"] in ("village", "vacant")),
                "nodes": len(report["nodes"]), "roads": len(world.get("roads") or []),
                "capacity": {k: v for k, v in cap.items() if isinstance(v, (int, float))},
                "lakes": next((e.get("lakes") for e in report.get("_creation") or [] if e["event"] == "land made"), None),
                "people": len(world.get("agents") or {})}
    return {"seed": seed, "statement": s, "outcome": "refused" if report["refused"] else "passed",
            "reason": {"checks": report["refused"]} if report["refused"] else None, "checks": checks, "measures": measures}


def table(rows: list[dict], name: str) -> str:
    keys = sorted({k for r in rows for k in r["checks"]})
    n = len(rows)
    out = [f"# Range report: {name}, {n} seeds", "",
           f"Passed {sum(r['outcome'] == 'passed' for r in rows)}, refused {sum(r['outcome'] == 'refused' for r in rows)}, "
           f"error {sum(r['outcome'] == 'error' for r in rows)}.", "", "| Check | Fails | Seeds failing |", "|---|---|---|"]
    for k in keys:
        bad = [r["seed"] for r in rows if k in r["checks"] and not r["checks"][k]]
        out.append(f"| {k} | {len(bad)} of {sum(k in r['checks'] for r in rows)} | {', '.join(map(str, bad)) or ''} |")
    out += ["", "| Seed | Outcome | Settlements | Nodes | Roads | Lakes | People | Capacity (people / what the land keeps) | Reason |",
            "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        m = r["measures"]
        cap = ", ".join(f"{k} {v:g}" for k, v in (m.get("capacity") or {}).items())
        out.append(f"| {r['seed']} | {r['outcome']} | {m.get('settlements', '')} | {m.get('nodes', '')} | {m.get('roads', '')} | "
                   f"{m.get('lakes', '')} | {m.get('people', '') or ''} | {cap} | {json.dumps(r['reason']) if r['reason'] else ''} |")
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("statement")
    ap.add_argument("--seeds", default="1-10")
    ap.add_argument("--people", action="store_true")
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--out")
    ap.add_argument("--resume", action="store_true", help="skip seeds this statement already has in the attempts log, built by the "
                    "same code with the same --people (an interrupted sweep picks up where it stopped; errors are built again)")
    a = ap.parse_args(argv)
    from cybertron2 import world_format as WF
    from cybertron2.world_format import attempts as AT
    name = Path(a.statement).stem
    log = AT.Attempts(f"range/{name}")
    with open(a.statement) as f:
        fam = WF.family_hash(yaml.safe_load(f))
    done = {}
    if a.resume:
        code = WF.code()["code_sha"]
        for x in AT.read(log.series):                                       # the last line for a seed wins
            m = dict(x["measures"])
            if x["family"] == fam and x.get("code_sha") == code and m.pop("with_people", None) == a.people and x["outcome"] != "error":
                done[x["seed"]] = {"seed": x["seed"], "outcome": x["outcome"], "reason": x["reason"], "checks": m.pop("checks", {}),
                                   "measures": m}
    work = [(a.statement, s, a.people) for s in seeds_of(a.seeds) if s not in done]
    rows = [done[s] for s in seeds_of(a.seeds) if s in done]
    if done:
        print(f"resumed: {len(rows)} seeds from the attempts log, {len(work)} to build", file=sys.stderr)

    def keep(r):                                                            # logged as each seed finishes, so an interrupted
        log.add(r["statement"], r["seed"], r["outcome"], reason=r["reason"],   # sweep keeps what it built
                measures={"checks": r["checks"], "with_people": a.people, **r["measures"]})
        rows.append(r)
    if a.jobs > 1:
        with ProcessPoolExecutor(a.jobs) as ex:
            for fut in as_completed([ex.submit(build, w) for w in work]):
                keep(fut.result())
    else:
        for w in work:
            keep(build(w))
    rows.sort(key=lambda r: r["seed"])
    text = table(rows, name)
    if a.out:
        Path(a.out).write_text(text)
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
