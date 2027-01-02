"""The Cybertron 2 site as static files, for a host with no server (Netlify).

    python3 c2viz/site/static.py OUT                       # the site, reading the runs' viewer files from the Hub
    python3 c2viz/site/static.py OUT --data VIEWER_BUILD   # ... or from a local build of them (viewer_publish.py --local), copied in

The pages are the server's own (web/ and run.html) plus the renderer (c2pixel.js). Without a server behind them, the runs page and
the run explorer read the viewer files published beside each run's journal (c2viz/site/viewer_publish.py). The new site (society/,
Society Eval) is built under new/ until it takes the old one's place; its wiki pages are made by tools/wiki.py, which needs PyYAML.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WEB, JS = HERE / "web", HERE.parent / "js"


def bundle() -> str:
    """c2pixel.js, as the server makes it (c2viz.build.bundle), without importing the engine's model."""
    names = [n.strip() for n in (JS / "MANIFEST").read_text().split() if n.strip()]
    return "var C2X = {};\n" + "\n".join((JS / f"{n}.js").read_text() for n in names)


def society(out: Path, wiki: Path | None) -> None:
    """The new site: its pages, the renderer, and the wiki of each version (made from the engine at that version)."""
    shutil.copytree(HERE / "society", out, ignore=shutil.ignore_patterns(".DS_Store"))
    (out / "c2pixel.js").write_text(bundle())
    if wiki:
        shutil.copytree(wiki, out / "data" / "wiki")
    else:
        subprocess.run([sys.executable, HERE.parents[1] / "tools" / "wiki.py", "make", "--out", (out / "data" / "wiki").resolve()], check=True)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("out", nargs="?", default="_site")
    ap.add_argument("--data", help="a local build of the viewer files to serve with the site instead of the Hub's")
    ap.add_argument("--wiki", type=Path, help="wiki files already made (tools/wiki.py make), instead of making them")
    a = ap.parse_args(argv)
    out = Path(a.out)
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(WEB, out, ignore=shutil.ignore_patterns(".DS_Store"))
    shutil.copy(HERE / "run.html", out / "run.html")
    (out / "c2pixel.js").write_text(bundle())
    society(out / "new", a.wiki)
    if a.data:                                                              # served from the site itself, under hub/
        shutil.copytree(a.data, out / "hub")
        for page in ("runs.html", "run.html"):
            f = out / page
            f.write_text(f.read_text().replace("<head>", '<head>\n<script>self.C2_DATA = "hub";</script>', 1))
    print(f"static site in {out}")


if __name__ == "__main__":
    main()
