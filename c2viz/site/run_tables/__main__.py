"""python -m c2viz.site.run_tables RUN... (see the package)"""
from __future__ import annotations

import argparse
import json
import shutil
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


def up(repo: str, out: Path, names: list, private: list) -> None:
    """These runs' files to the dataset in one commit, after the search for this machine's private ids. Nothing else there changes."""
    from huggingface_hub import HfApi

    from cybertron2.engine import exchange as EX
    hits = [h for n in names for h in EX.scan(Path(out) / "runs" / n / "site", [*private, "/Users/", "/home/"])]
    if hits:
        raise RuntimeError(f"privacy gate: private strings found in {hits[:5]}: no page files uploaded")
    HfApi().upload_folder(repo_id=repo, repo_type="dataset", folder_path=str(out), allow_patterns=[f"runs/{n}/site/**" for n in names],
                          commit_message=f"page files for {', '.join(names) if len(names) < 6 else f'{len(names)} runs'}")


def after_publish(runs, root: Path, private: list, repo: str, push: bool = True) -> list:
    """The page files of runs just published from this machine, from what was staged for them: the exported journal (`root`/<run>, private ids
    already taken out), the tables and, where they were built, the viewer's days; then up. Every run gets them, a stopped one too."""
    from c2viz.site import viewer_publish as VP
    staged, names = Path(root).parent, []
    for run in map(Path, runs):
        exp = (Path(root) / run.name).resolve()
        if not (exp / "manifest.json").exists():                               # from before the journal: no page of its own
            continue
        at = staged / "pages" / "from" / run.name
        shutil.rmtree(at, ignore_errors=True)
        at.mkdir(parents=True)
        for f in exp.iterdir():
            (at / f.name).symlink_to(f)
        (at / "tables").symlink_to((staged / "tables" / "runs" / run.name / "tables").resolve())
        days = staged / "viewers" / "runs" / run.name / "viewer"
        if not days.exists():
            days = staged / "pages" / "days" / "runs" / run.name / "viewer"
            spec = json.loads((exp / "run.json").read_text())["spec"]
            VP.build_run(VP.about(run.name, spec) | {"revision": None}, run, Path.home() / ".cache" / "c2viz-site", "runs", staged / "pages" / "days")
            for f in days.rglob("*.json"):
                text = f.read_text()
                for p in private:
                    text = text.replace(p, "<redacted>")
                f.write_text(text)
        (at / "viewer").symlink_to(days.resolve())
        build(source.Run(at), staged / "pages" / "out")
        names.append(run.name)
        print(f"  {run.name}: page files", flush=True)
    if names and push:
        up(repo, staged / "pages" / "out", names, private)
    return names


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--cache", type=Path)
    ap.add_argument("--jobs", type=int, default=4, help="processes reading the checkpoints")
    ap.add_argument("--push", action="store_true", help="put them on the dataset, once every run named is built")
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
    if a.push:
        from cybertron2.engine import exchange as EX
        up(repo, a.out or tmp / "out", a.runs, EX._private())


if __name__ == "__main__":
    main()
