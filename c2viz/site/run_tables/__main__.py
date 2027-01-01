"""python -m c2viz.site.run_tables RUN... (see the package)"""
from __future__ import annotations

import argparse
import json
import tempfile
import time
from pathlib import Path

from . import holdings, minds, senses, source, story, write


def take(w) -> dict:
    return {"held": holdings.take(w), "mind": minds.take(w), "heads": story.heads(w)}


def build(run: source.Run, out: Path, jobs=4) -> dict:
    """One run's files, under `out` at their path in the dataset; what was made of it, for a look."""
    t = time.time()
    H, kept = run.nights(take, senses.take, jobs)
    days = run.days()
    if sorted(H) != list(range(len(H))) or len(H) != days:
        raise RuntimeError(f"{run.name}: {len(H)} nights in the journal, {days} days drawn")
    read = time.time() - t
    S = story.Story(run, H)
    core = S.core()
    M, R, thought = S.words()
    sensed = senses.build(kept, senses.shown(run))
    rows, counts, ground = holdings.build({d: h["held"] for d, h in H.items()})
    mind, houses = minds.build({d: h["mind"] for d, h in H.items()}, sensed, run.spec)
    size = write.write(run, out, core, {"held": counts, "ground": ground, "households": houses}, M, R, thought, sensed, rows, mind)
    return {"run": run.name, "days": days, "people": len(S.names), "models": core["models"], "messages": len(M), "unheard": S.unheard, "trades unmatched": S.unmatched,
            "events": len(core["ev"]), "KB": {k: round(v / 1000) for k, v in size.items()}, "seconds": {"nights": round(read), "rest": round(time.time() - t - read)}}


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--cache", type=Path)
    ap.add_argument("--jobs", type=int, default=4, help="processes reading the checkpoints")
    a = ap.parse_args(argv)
    from huggingface_hub import HfApi

    from cybertron2.infra import publish as P
    repo, tmp = P.default_repo(), Path(tempfile.mkdtemp(prefix="run_tables_"))
    sha = HfApi().dataset_info(repo).sha
    for n in a.runs:
        t = time.time()
        run = source.fetch(n, a.cache or tmp, repo, sha)
        got = time.time() - t
        said = build(run, a.out or tmp / "out", a.jobs)
        said["seconds"]["fetch"] = round(got)
        print(json.dumps(said, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
