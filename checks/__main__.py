"""python3 -m checks rules RUN... [--only RULE ...] [--show N] [--json FILE]     what cannot rightly happen, in each run's journal
python3 -m checks worlds [--measure] [--days N]                                every world has one job; what each exercises"""
import argparse
import dataclasses
import json
import sys
import time


def rules(args) -> int:
    from checks import rules as R
    from checks.journal import Journal
    out = {}
    for path in args.runs:
        t = time.time()
        j = Journal(path)
        res = R.run(j, args.only)
        name = j.path.name
        out[name] = {k: v if isinstance(v, str) else [dataclasses.asdict(b) for b in v] for k, v in res.items()}
        print(f"\n## {name} ({time.time() - t:.0f} s)")
        for k, v in res.items():
            if isinstance(v, str):
                print(f"- {k}: NOT CHECKED: {v}")
                continue
            print(f"- {k}: {len(v) or 'none'}" + (f" ({len({b.who for b in v})} people or stores)" if v else ""))
            for g, n, b in R.groups(v)[:args.show]:
                print(f"    {n} x {g}: day {b.day}, {b.who}: {b.what}")
    if args.json:
        open(args.json, "w").write(json.dumps(out, indent=1, ensure_ascii=False))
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
    args = p.parse_args()
    if args.cmd == "rules":
        return rules(args)
    from checks import worlds
    return worlds.main(args)


if __name__ == "__main__":
    sys.exit(main())
