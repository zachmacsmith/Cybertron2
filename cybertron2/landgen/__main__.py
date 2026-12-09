"""python -m cybertron2.landgen <world with a generate: block> --out <world.yaml> [--people] [--describe] [--picture <png>]
    [--from <built world id or directory> --start <stage> [--layer <stage>=<file.json> ...]]

With --from and --start, the build starts at that stage (land, places, holdings, people, work, minds) from the built world's layers
before it (DV-7; landgen/layers.py); --layer puts an edited layer document in the place of that world's own."""
from __future__ import annotations

import argparse
import sys

import yaml

from cybertron2.landgen import layers as LY, settle as ST, write as W


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="cybertron2.landgen")
    ap.add_argument("spec")
    ap.add_argument("--out", required=True)
    ap.add_argument("--people", action="store_true", help="settle households and people with generate.py")
    ap.add_argument("--describe", nargs="?", const=True, default=False, metavar="MODEL",
                    help="descriptions written once by a model and frozen (D2-179): the model given, else the world's describe.model or "
                         "its cast's middle model")
    ap.add_argument("--picture", help="a picture of the land (png)")
    ap.add_argument("--from", dest="from_", metavar="WORLD", help="a built world (its id in the store, or its directory)")
    ap.add_argument("--start", choices=LY.STAGES[1:], help="the stage to start at, from --from's layers before it")
    ap.add_argument("--layer", action="append", default=[], metavar="STAGE=FILE", help="an edited layer document in place of --from's")
    args = ap.parse_args(argv)
    with open(args.spec) as f:
        spec = yaml.safe_load(f)
    before = None
    if args.start:
        if not args.from_:
            ap.error("--start needs --from")
        from pathlib import Path
        from cybertron2 import world_format as WF
        where = WF.find(args.from_) or Path(args.from_)
        before = WF.read_stages(where, upto=args.start)
        before["_from"] = where.name
        before["_edited"] = []
        for x in args.layer:
            name, _, path = x.partition("=")
            if name not in before:
                ap.error(f"--layer {name}: not a layer before {args.start}")
            arrays = LY.to_files(before[name])[1]
            with open(path) as f:
                before[name] = LY.from_files(LY.load(f.read()), arrays)
            before["_edited"].append(name)
    try:
        world, cells, report = W.generate(spec, args.spec, people=args.people, describe=args.describe, out_path=args.out,
                                          start=args.start, before=before)
    except ST.Refused as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    if report["refused"]:
        print(f"refused by checks: {', '.join(report['refused'])}", file=sys.stderr)
        for k in report["refused"]:
            print(f"  {k}: {report['checks'][k]['detail']}", file=sys.stderr)
        return 3
    W.write(world, cells, report, args.out, args.picture)
    warn = [k for k, v in report["checks"].items() if not v["ok"]]
    print(args.out, {k: v["name"] for k, v in report["nodes"].items()}, ("warnings: " + ", ".join(warn)) if warn else "")
    return 0


if __name__ == "__main__":
    sys.exit(main())
