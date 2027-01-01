"""Records go to main only (WR-8; DR-2, DE-5): the git hooks that refuse a commit or a push carrying them anywhere else.

`records` installs this file in each clone (.git/records-guard.py) with two hooks that call it, so it stands alone, and works in a worktree on an old
branch. What is let through: a merge; a file as main has it, now or once; a commit `land` has taken to main; and, in a push, whatever the branch already
holds on GitHub, so an old branch can still push its code. What cannot be read is let through: the pull request's check (`records on-main`) sees it again."""
import re
import subprocess
import sys

ZERO = "0" * 40
SAY = """records: refused. {n} record file(s) in this {what} would go to {where}, and records go to main only (WR-8):
{files}
{do}"""
COMMIT = """To put them on main:   python3 tools/records.py commit -m "what changed" --thread W-n
It writes them on main itself and leaves the code to you. An older copy of the tool commits here: take main's first (git merge origin/main)."""
PUSH = """To put them on main:   python3 tools/records.py land
Then push again. This branch keeps its code."""


def git(*a) -> str:
    return subprocess.run(["git", *a], check=True, capture_output=True, text=True).stdout


def ever(ref="origin/main") -> set:
    """Every (path, blob) main's documents hold or have held."""
    out = {(p, m.split()[3]) for m, p in (x.split("\t", 1) for x in git("log", "--no-merges", "--raw", "--no-abbrev", "--no-renames", "--format=", ref, "--", "docs").split("\n") if x)}
    return out | {(p, m.split()[2]) for m, p in (x.split("\t", 1) for x in git("ls-tree", "-r", ref, "--", "docs").split("\n") if x)}


def off_main(rows, had) -> list:
    """Of (path, blob), those main has never held so; a file taken away counts while main still has it."""
    now = set(git("ls-tree", "-r", "--name-only", "origin/main", "--", "docs").split("\n"))
    return sorted({p for p, b in rows if ((p in now) if b == ZERO else (p, b) not in had)})


def refuse(files, what, where, do) -> int:
    shown = "\n".join(f"  {f}" for f in files[:8]) + (f"\n  and {len(files) - 8} more" if len(files) > 8 else "")
    print(SAY.format(n=len(files), what=what, where=where, files=shown, do=do), file=sys.stderr)
    return 1


def raw(text, mine) -> list:
    return [(p, m.split()[3]) for m, p in (x.split("\t", 1) for x in text.split("\n") if x.startswith(":")) if mine.match(p)]


def pre_commit(mine) -> int:
    branch = subprocess.run(["git", "symbolic-ref", "-q", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    if branch in ("", "main"):
        return 0
    if subprocess.run(["git", "rev-parse", "-q", "--verify", "MERGE_HEAD"], capture_output=True).returncode == 0:
        return 0
    rows = raw(git("diff", "--cached", "--raw", "--no-abbrev", "--no-renames"), mine)
    bad = off_main(rows, ever()) if rows else []
    return refuse(bad, "commit", branch, COMMIT) if bad else 0


def pushed(sha, mine) -> list:
    """The record files of the commits this push adds to GitHub."""
    new = git("log", "--no-merges", "--raw", "--no-abbrev", "--no-renames", "--format=@%H", sha, "--not", "--remotes=origin").split("\n")
    if not any(mine.match(x.split("\t", 1)[1]) for x in new if x.startswith(":")):
        return []
    subprocess.run(["git", "fetch", "-q", "origin", "main"], capture_output=True)                     # main may have them since
    landed = set(git("log", "origin/main", "--grep", "^Landed-From:", "--format=%(trailers:key=Landed-From,valueonly)").split())
    rows, c = [], ""
    for x in new:
        if x.startswith("@"):
            c = x[1:]
        elif c not in landed:
            rows += raw(x, mine)
    return off_main(rows, ever()) if rows else []


def pre_push(mine, lines) -> int:
    for line in lines:
        _, sha, to, _ = line.split()
        if sha == ZERO or not to.startswith("refs/heads/") or to == "refs/heads/main":
            continue
        bad = pushed(sha, mine)
        if bad:
            return refuse(bad, "push", to.removeprefix("refs/heads/"), PUSH)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(pre_commit(re.compile(sys.argv[2])) if sys.argv[1] == "pre-commit" else pre_push(re.compile(sys.argv[2]), sys.stdin.read().splitlines()))
    except (subprocess.CalledProcessError, ValueError, IndexError) as e:
        print(f"records: whether this carries records could not be read ({e}); let through", file=sys.stderr)
