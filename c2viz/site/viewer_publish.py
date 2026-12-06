"""Build the website's files for published runs and put them on the Hub, beside each run's journal.

    python -m c2viz.site.viewer_publish                 # the published runs with no viewer files yet, or published again since
    python -m c2viz.site.viewer_publish --refresh       # ... and those built by an older c2viz (after the viewer's code changed)
    python -m c2viz.site.viewer_publish --only p1_brookend --force
    python -m c2viz.site.viewer_publish --no-upload --out /tmp/viewer   # build only, to look at
    python -m c2viz.site.viewer_publish --local         # build from runs already on this machine, no network ...
    python -m c2viz.site.viewer_publish --upload-only   # ... and upload that build later

The journal (run.db, published as `<folder>/<run>/journal/`) is the record of a run: every model call and change, enough to
replay, fork or continue it. The website needs each day as it was (who was where, every parcel and building), which only replaying
the engine gives; so that is done once here, from the journal, by the same code the site's server uses (c2viz.model.RunModel), and
saved as plain JSON the browser reads directly:

    <folder>/<run>/viewer/index.json     what was built, from which revision of the journal, by which c2viz code (code_key)
    <folder>/<run>/viewer/head.json      the world: places, parcels, roads, every building it ever had
    <folder>/<run>/viewer/day/<d>.json   day d (from 0), with `words`: what people said that day (each reply's say and tell), and
                                         `minds`: each person's plan, evening and diary that day
    <folder>/<run>/viewer/thumb.jpg      the runs page's small map of day 1, when one has been drawn (by the site, in a browser)
    viewer/catalog.json                  every run with viewer files: its summary and its days in brief (the runs page's list)

These files are derived: when c2viz's code changes (a new code_key), `--refresh` rebuilds them from the journals, with no run played
again; a plain run builds only the runs that have none. Nothing here reads or changes the engine.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path

from c2viz.site.server import Builder, Catalog, cast_of, code_key, day_minds, day_talk, played


SUMMARY = ("name", "title", "planned_days", "seed", "people", "places", "generated", "models", "exported")


def dump(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, separators=(",", ":"), default=str))


def published_index(repo: str, folder: str, name: str, sha: str) -> dict | None:
    """The viewer files' index as published at this revision, if there is one."""
    from huggingface_hub import hf_hub_download
    try:
        return json.loads(Path(hf_hub_download(repo_id=repo, filename=f"{folder}/{name}/viewer/index.json", repo_type="dataset", revision=sha)).read_text())
    except Exception:                                                       # noqa: BLE001 (not built yet)
        return None


def local_runs(cache: Path) -> dict:
    """The published runs already fetched and imported on this machine (the site's cache), newest import of each: no network."""
    out = {}
    for db in sorted((cache / "hub").glob("*/*/run/run.db"), key=lambda f: f.stat().st_mtime):
        run, name = db.parent, db.parent.parent.name
        if not imported_ok(run):
            continue
        meta = {}
        for fn in ("run.json", "manifest.json"):
            f = run.parent / fn
            if f.exists():
                meta[fn] = json.loads(f.read_text())
        spec = (meta.get("run.json") or {}).get("spec") or {}
        out["hub:" + name] = {"id": "hub:" + name, "name": name, "path": run, "revision": None, "title": spec.get("name") or name,
                              "planned_days": spec.get("days"), "seed": spec.get("seed"), "people": len(spec.get("agents") or {}),
                              "places": len(spec.get("nodes") or {}), "generated": bool((spec.get("generated") or {}).get("by")),
                              "models": sorted({a.get("model") for a in (spec.get("agents") or {}).values() if a.get("model")}),
                              "exported": (meta.get("manifest.json") or {}).get("exported")}
        sha = run.parent.parent.name                                         # the revision it was fetched at (its first 12 characters)
        out["hub:" + name]["revision"] = sha
    return out


def imported_ok(run: Path) -> bool:
    from c2viz.site.server import imported
    return imported(run)


def build_run(r: dict, path: Path, cache: Path, folder: str, out: Path) -> tuple[dict, list]:
    """One run's viewer files, written under `out` at their path in the dataset; and its days in brief, from the days built."""
    from c2viz.model import RunModel
    dest = out / folder / r["name"] / "viewer"
    if dest.exists():
        shutil.rmtree(dest)
    RM = RunModel(path)
    head = RM.head()
    head["meta"]["days"] = len(RM.days)
    head["meta"]["cast"] = cast_of(path)
    dump(dest / "head.json", head)
    strip, alive0 = [], None
    for d in RM.days:
        day = RM.day(d)
        day["words"] = day_talk(path, d)
        day["minds"] = day_minds(path, d)
        dump(dest / "day" / f"{d}.json", day)
        alive = sum(1 for p in (day.get("people") or {}).values() if p.get("alive", True))
        strip.append({"alive": alive, "season": (day.get("calendar") or {}).get("season"), "died": max(0, (alive0 if alive0 is not None else alive) - alive)})
        alive0 = alive
    thumbs = Builder(r["id"], path, cache).dir                              # a map the site has already drawn, if any
    for n in ("thumb.jpg", "thumb.json"):
        if (thumbs / n).exists():
            shutil.copy(thumbs / n, dest / n)
    index = {"run": r["name"], "journal_revision": r["revision"], "code_key": code_key(), "built": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
             "days": len(RM.days), "thumb": (dest / "thumb.jpg").exists(), "played": played(path)}
    dump(dest / "index.json", index)
    return index, strip


def build_job(rid: str, r: dict, repo: str, folder: str, cache: str, out: str, local: bool, lean: bool = False) -> tuple:
    """One run, in a process of its own: its journal fetched and imported (cached), then its viewer files built."""
    t = time.time()
    if local:
        path = r["path"]
    else:
        c = Catalog([], repo, folder, "main", True, Path(cache))
        c.sha, c.hub_runs, c.hub_at = r["revision"], {rid: r}, time.time()   # this run only, as listed already
        if lean:                                                            # downloaded to a folder of its own, shared with no other run
            dl = Path(cache) / "downloads" / r["name"]
            c.hf_cache = str(dl)
        path = c.path_of(rid)
    idx, strip = build_run(r, path, Path(cache), folder, Path(out))
    if lean and not local:                                                  # the run's journal is not kept: its import and its download
        shutil.rmtree(path, ignore_errors=True)
        shutil.rmtree(dl, ignore_errors=True)
    return idx, strip, time.time() - t


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", default=None, help="the dataset of published runs (default: the project's)")
    ap.add_argument("--folder", default=None, help="the folder in the dataset that holds the runs (default: the engine's)")
    ap.add_argument("--only", nargs="*", help="these runs only (their names)")
    ap.add_argument("--force", action="store_true", help="rebuild every run, even those built by this code")
    ap.add_argument("--refresh", action="store_true", help="also rebuild runs whose files an older c2viz built (by default only runs with none are built)")
    ap.add_argument("--out", default=None, help="where to build (default: a folder in the cache)")
    ap.add_argument("--no-upload", action="store_true", help="build only")
    ap.add_argument("--local", action="store_true", help="build from the runs already imported on this machine, with no network; then upload with --upload-only")
    ap.add_argument("--upload-only", action="store_true", help="upload what an earlier build left in --out, building nothing")
    ap.add_argument("--cache", default=str(Path.home() / ".cache" / "c2viz-site"))
    ap.add_argument("--jobs", type=int, default=5, help="runs built at once (default 5)")
    ap.add_argument("--stale-before", default=None, help="also rebuild runs whose viewer files were built before this time (ISO, UTC)")
    ap.add_argument("--lean", action="store_true", help="delete each run's downloaded and imported journal once it is built (saves disk on a big rebuild)")
    a = ap.parse_args(argv)
    from c2viz import touch as E
    repo, folder, cache = a.repo or E.default_repo(), a.folder or E.published_folder(), Path(a.cache)
    out = Path(a.out or cache / "viewer-publish")
    if a.upload_only:
        return upload(repo, folder, out, "viewer files (c2viz " + code_key() + ")")
    if out.exists():
        shutil.rmtree(out)
    if a.local:                                                             # only what is on this machine already
        cat, runs = None, local_runs(cache)
    else:
        cat = Catalog([], repo, folder, "main", True, cache)
        runs = cat.hub_list()
        if cat.hub_error:
            sys.exit(f"could not list the published runs: {cat.hub_error}")
    key = code_key()
    built, catalog = [], {}
    mine = local_runs(cache)
    if not a.local:                                                         # the published list: kept for the runs not rebuilt now
        from huggingface_hub import hf_hub_download
        try:
            old = json.loads(Path(hf_hub_download(repo_id=repo, filename="viewer/catalog.json", repo_type="dataset", revision=cat.sha)).read_text())
            catalog = {x["name"]: x for x in old.get("runs", []) if "hub:" + x["name"] in runs}
        except Exception:                                                   # noqa: BLE001 (none yet)
            pass
    todo = []
    for rid, r in sorted(runs.items()):
        if a.only and r["name"] not in a.only:
            continue
        if not a.local and not a.force:
            old = published_index(repo, folder, r["name"], cat.sha)
            republished = bool(r.get("exported") and old and old.get("built") and r["exported"] > old["built"])   # run replaced since
            stale = bool(a.stale_before and (old or {}).get("built", "") < a.stale_before)   # built before a given time: rebuilt
            if old and not republished and not stale and (old.get("code_key") == key or not a.refresh):  # built already (by this code, or an older one unless --refresh)
                print(f"  {r['name']}: up to date" if old.get("code_key") == key else f"  {r['name']}: built (older c2viz {old.get('code_key')}; --refresh rebuilds)", flush=True)
                if r["name"] in catalog:                                    # its summary and dates, fresh; the journal's own date
                    have = mine.get(rid)                                    # if it is on this machine
                    catalog[r["name"]] |= {k: r.get(k) for k in SUMMARY} | {"played": old.get("played") or (played(have["path"]) if have else None)}
                continue
        todo.append((rid, r))
    # several runs built at once, each in its own process (replaying a run's days is one core's work); each uploaded, with the run
    # list, by this process as soon as it is done
    from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
    print(f"building {len(todo)} run(s), {min(a.jobs, len(todo) or 1)} at a time", flush=True)
    with ProcessPoolExecutor(max_workers=max(1, a.jobs)) as ex:
        jobs = {ex.submit(build_job, rid, r, repo, folder, str(cache), str(out), a.local, a.lean): (rid, r) for rid, r in todo}
        for f in as_completed(jobs):
            rid, r = jobs[f]
            try:
                idx, strip, secs = f.result()
            except Exception as e:                                          # noqa: BLE001 (one run's failure does not stop the rest)
                print(f"  {r['name']}: FAILED {type(e).__name__}: {e}", flush=True)
                continue
            built.append(r["name"])
            print(f"  {r['name']}: {idx['days']} days in {secs:.0f}s", flush=True)
            catalog[r["name"]] = ({k: r.get(k) for k in SUMMARY} | {"id": rid, "days": idx["days"], "thumb": idx["thumb"], "strip": strip, "played": idx["played"]})
            if not (a.no_upload or a.local):                                # up as soon as it is built, with the list
                write_catalog(out, repo, folder, key, catalog)
                # on a thread with a time limit: a hung connection must not hold up every run built after it (it is sent again at the end)
                up = ThreadPoolExecutor(1)
                fut = up.submit(upload, repo, folder, out, f"viewer files for {r['name']} (c2viz {key})", [f"{folder}/{r['name']}/viewer/**", "viewer/catalog.json"])
                try:
                    fut.result(timeout=300)
                except Exception as e:                                      # noqa: BLE001 (a failure or a hang: tried again at the end)
                    print(f"  {r['name']}: upload failed or hung, left for the end: {type(e).__name__} {e}", flush=True)
                up.shutdown(wait=False)
    if built or not a.only:
        write_catalog(out, repo, folder, key, catalog)
    print(f"built {len(built)} run(s) in {out}", flush=True)   # each uploaded as it was built; the end sends anything that failed
    if a.no_upload or a.local or (a.only and not built):
        return
    upload(repo, folder, out, f"viewer files for {len(built)} run(s) (c2viz {key})")


def write_catalog(out: Path, repo: str, folder: str, key: str, catalog: dict) -> None:
    dump(out / "viewer" / "catalog.json", {"repo": repo, "folder": folder, "code_key": key, "built": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                           "runs": sorted(catalog.values(), key=lambda x: x["name"])})


def upload(repo: str, folder: str, out: Path, message: str, patterns: list | None = None) -> None:
    """Viewer files under `out` to the dataset, in one commit: every one, or those matching `patterns`."""
    from huggingface_hub import HfApi
    HfApi().upload_folder(repo_id=repo, repo_type="dataset", folder_path=str(out), allow_patterns=patterns or [f"{folder}/*/viewer/**", "viewer/**"],
                          commit_message=message)
    print(f"uploaded to {repo}", flush=True)

if __name__ == "__main__":
    main()
