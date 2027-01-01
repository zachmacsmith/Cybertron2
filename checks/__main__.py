"""python3 -m checks rules RUN... [--only RULE ...] [--show N] [--json FILE]     what cannot rightly happen, in each run's journal
python3 -m checks worlds [--measure] [--days N]                                every world has one job; what each exercises
python3 -m checks trials [NAME ...] [--levels script told wants need] [--models M ...] [--times N] [--out DIR] [--json FILE]
                                                                               one mechanic each, and the level at which it fails
python3 -m checks leads [read RUN... | new | bug ID RUN...]                      what the rules found, grouped, and what waits for a verdict"""
import argparse
import dataclasses
import json
import sys
import time
from pathlib import Path


def rules(args) -> int:
    from checks import rules as R
    from checks.journal import Journal
    out, looked = {}, {}
    for path in args.runs:
        t = time.time()
        j = Journal(path)
        res = R.run(j, args.only)
        name = j.path.name
        looked[name] = dict(R.LOOKED)
        out[name] = {k: v if isinstance(v, str) else [dataclasses.asdict(b) for b in v] for k, v in res.items()}
        print(f"\n## {name} ({time.time() - t:.0f} s)")
        for k, v in res.items():
            if isinstance(v, str):
                print(f"- {k}: NOT CHECKED: {v}")
                continue
            print(f"- {k}{' (trial)' if R.STATE[k] == 'trial' else ''}: {len(v) or 'none'}"
                  + (f" of {R.LOOKED[k]} looked at" if k in R.LOOKED else "")
                  + (f" ({len({b.who for b in v})} people or stores)" if v else ""))
            for g, n, b in R.groups(v)[:args.show]:
                print(f"    {n} x {g}: day {b.day}, {b.who}: {b.what}")
    if args.json:
        Path(args.json).write_text(json.dumps({"breaks": out, "looked": looked}, indent=1, ensure_ascii=False))
    return 0


def main() -> int:
    p = argparse.ArgumentParser(prog="checks", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    a = s.add_parser("rules")
    a.add_argument("runs", nargs="+")
    a.add_argument("--only", nargs="*")
    a.add_argument("--show", type=int, default=6)
    a.add_argument("--json")
    a = s.add_parser("worlds")
    a.add_argument("--measure", action="store_true")
    a.add_argument("--days", type=int, default=2)
    a = s.add_parser("trials")
    a.add_argument("names", nargs="*")
    a.add_argument("--levels", nargs="+", default=["script"], help="script calls no model; the others play the people tested")
    a.add_argument("--models", nargs="+", default=["claude-haiku-5-5"])
    a.add_argument("--times", type=int, default=1)
    a.add_argument("--out")
    a.add_argument("--json")
    a = s.add_parser("leads")
    a.add_argument("what", nargs="?", choices=["read", "new", "bug"])
    a.add_argument("--most", type=int, default=20)
    a.add_argument("rest", nargs="*")
    a.add_argument("--dir")
    args = p.parse_args()
    if args.cmd == "leads":
        from checks import leads
        return leads.main(args)
    if args.cmd == "rules":
        return rules(args)
    if args.cmd == "trials":
        from checks.trials import run
        rows = run.main(args.names, args.levels, args.models, args.times, args.out, args.json)
        return int(any(r["level"] == "script" and not r["done"] for r in rows))   # the mechanic itself failed
    from checks import worlds
    return worlds.main(args)


if __name__ == "__main__":
    sys.exit(main())
