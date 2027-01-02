"""The register of bugs and changes (WR-5; DR-3, DR-5): what follows from the entries, and the commands on a scratch clone. No network."""
import os
import subprocess
import sys

import pytest
from test_records_agents import ROOT, clones, env, rec, sh  # noqa: F401
from test_records_threads import commit, item

sys.path.insert(0, os.path.join(ROOT, "tools"))
import records as R  # noqa: E402
import records_register as G  # noqa: E402

ME = env("s1")


def world(*fixed, seen=(), yes=("0.1.1",), no=()):
    b = {"id": "BZ-1", "kind": "bug", "title": "b", "seen": [{"run": "r", "version": v} for v in seen],
         "checked": [{"version": v, "has": h, "where": "x:1"} for h, vs in (("yes", yes), ("no", no)) for v in vs]}
    cs = {f"EZ-{k}": {"id": f"EZ-{k}", "kind": "change", "title": "c", "line": "frozen", "version": v, "fixes": ["BZ-1"]} for k, v in enumerate(fixed)}
    return {"BZ-1": b, **cs}


@pytest.mark.parametrize("items, v, want", [
    (world(), "0.1.1", G.HAS), (world(), "0.1.2", G.PROBABLY), (world(), "0.1.0", G.UNKNOWN), (world(), "0.2.0", G.UNKNOWN),
    (world("0.1.3"), "0.1.2", G.PROBABLY), (world("0.1.3"), "0.1.3", G.FIXED), (world("0.1.3"), "0.1.10", G.FIXED),
    (world("0.2.0"), "0.1.2", G.PROBABLY), (world("0.2.0"), "0.2.1", G.FIXED),                 # fixed on one line, not the other
    (world("0.1.2", seen=["0.1.3"]), "0.1.3", G.BACK), (world("0.1.2", seen=["0.1.3"]), "0.1.4", G.PROBABLY),
    (world("0.1.2", seen=["0.1.3"]), "0.1.2", G.FIXED), (world(""), "0.1.2", G.PROBABLY),      # a fix not yet released is in no version
    (world(no=["0.1.0"]), "0.1.0", G.NOT)])
def test_whether_a_version_has_a_bug_is_worked_out(items, v, want):
    assert G.standing("BZ-1", v, items)[0] == want


def test_an_entry_says_what_it_lacks():
    items = world()
    fix = {"kind": "change", "line": "next", "type": "fix", "part": "fire", "size": "detail", "title": "t"}
    assert len(G.problems(fix, items)) == 2                                                    # which bug, and a guard
    assert any("guard" in p for p in G.problems({**fix, "fixes": ["BZ-1"], "guard": "none"}, items))
    assert G.problems({**fix, "fixes": ["BZ-1"], "guard": "none: a wording"}, items) == []
    assert G.problems({**fix, "type": "number", "from": "1", "to": "2"}, items) == ["a number has --from, --to and --touches (the table it is in)"]
    assert any("not a bug" in p for p in G.problems({**fix, "guard": "t", "fixes": ["W-1"]}, items))


def test_the_forty_moved_in_are_whole():
    items = R.load_items()
    bs = [i for i in G.bugs_of(items) if i.startswith("BC-") and R.num(i)[1] <= 40]
    assert len(bs) == 40 and all(items[i].get("reader_title") for i in bs)
    assert len(G.faults("0.1.0")) == 40 and len(G.faults("0.1.1")) >= 33


def test_the_website_is_told_what_a_suspicion_rests_on():
    b = {"sure": "suspected", "seen": [{"run": "r", "version": "0.1.1"}]}
    read = {"checked": [{"version": "0.1.1", "has": "yes", "where": "x:1"}]}
    assert G.read_as(b) == "likely" and G.read_as({**b, **read}) == G.read_as({"sure": "suspected", **read}) == "read in the code only"
    assert G.read_as({**b, **read, "sure": "confirmed"}) == "confirmed"


@pytest.fixture
def one(clones):  # noqa: F811
    w = clones[0]
    item(w, "W4-4", state="active", created="2026-11-20")
    (w / "docs/cybertron2/items/_views/BUGS.md").write_text("# Bugs\n\nSome prose.\n\n<!-- records:bugs -->\n\n## After\n")
    rec(w, ME, "render")
    commit(w, "record WR-5: items")
    sh(w, "git", "push", "-q", "origin", "HEAD:main")
    return w


def fails(w, *a):
    r = subprocess.run([sys.executable, "tools/records.py", *a], cwd=w, env=ME, capture_output=True, text=True)
    assert r.returncode, r.stdout
    return r.stdout + r.stderr


NEW = ("bug", "new", "An open fire does not warm someone without a tent", "--type", "engine", "--part", "fire")


def test_a_bugs_life(one):
    assert "seen in no run" in fails(one, *NEW)
    b = rec(one, ME, *NEW, "--version", "0.1.0", "--where", "needs.py:33")
    assert b == "BD-1"
    assert "BD-1" in fails(one, "bug", "new", "Someone without a tent is not warmed by an open fire", "--type", "engine", "--part", "fire",
                           "--version", "0.1.0", "--where", "x:1")                             # found alike first
    assert "a run shows it" in fails(one, "bug", "confirm", b, "--why", "read")
    rec(one, ME, "bug", "seen", b, "--run", "r1", "--day", "8", "--version", "0.1.0", "--commit", "abc")
    rec(one, ME, "bug", "confirm", b, "--why", "read and seen")
    page = (one / "docs/cybertron2/bugs.md").read_text()
    assert "(BD-1; engine, confirmed; has it: 0.1.0)" in page and "Some prose." in page and "## After" in page
    e = rec(one, ME, "change", "new", "An open fire warms anyone beside it", "--line", "frozen", "--type", "fix", "--part", "fire", "--fixes", b,
            "--guard", "tests/test_fire.py")
    assert "fixed by ED-1 on the frozen line, not yet released" in rec(one, ME, "open", b)
    rec(one, ME, "change", "release", "0.1.1", "--line", "frozen")
    assert "fixed: 0.1.1" in rec(one, ME, "open", b) and "Gone from the newest version" in (one / "docs/cybertron2/bugs.md").read_text()
    assert "0 bugs" in rec(one, ME, "bugs", "--version", "0.1.1") and "fixes BD-1" in rec(one, ME, "changes", "--version", "0.1.1")
    out = rec(one, ME, "bug", "seen", b, "--run", "r9", "--version", "0.1.1", "--commit", "def")
    assert "came back" in out and "came back in 0.1.1" in rec(one, ME, "flags", b)              # told, on the bug and its thread
    assert e == "ED-1" and "0 errors" in rec(one, ME, "check")


def test_the_page_is_never_written_over_a_hand_edit(one):
    rec(one, ME, *NEW, "--version", "0.1.0", "--where", "needs.py:33")
    p = one / "docs/cybertron2/bugs.md"
    p.write_text(p.read_text().replace("Some prose.", "Some prose. A bug typed in by hand."))
    rec(one, ME, "bug", "check", "BD-1", "--version", "0.1.1", "--no", "needs.py:33")
    assert "typed in by hand" in p.read_text() and "differs from its items" in fails(one, "check")


def test_a_versions_changes_are_taken_in_by_their_readers_titles(one):
    pytest.importorskip("yaml")
    rec(one, ME, *NEW, "--version", "0.1.0", "--where", "needs.py:33")
    f = one / "c.yaml"
    f.write_text("- {kind: number, part: births, size: headline, label: Chance, from: 31%, to: 57%, what: Chance, touches: [engine/data.LIFE]}\n"
                 "- {kind: fix, part: fire, size: headline, what: It warms, fixes: [An open fire does not warm someone without a tent]}\n")
    assert "2 changes in 0.1.1: ED-1 to ED-2" in rec(one, ME, "change", "import", "c.yaml", "--version", "0.1.1")
    assert "fixed: 0.1.1" in rec(one, ME, "open", "BD-1") and "31% to 57%" in rec(one, ME, "changes")
    assert "already has changes" in fails(one, "change", "import", "c.yaml", "--version", "0.1.1")


def test_an_engine_change_says_what_it_changed(one, tmp_path):
    check = ("change-check", "--base", "origin/main")
    assert "no engine file changed" in rec(one, ME, *check)
    commit(one, "build WR-5: x", **{"cybertron2__engine__a.py": "X = 1\n"})
    assert "MISSING" in fails(one, *check)
    (tmp_path / "body").write_text("Moves code about: no change to the rules.")
    assert "said to be none" in rec(one, ME, *check, "--body", str(tmp_path / "body"))
    item(one, "W-1", state="active", created="2026-11-20")
    os.rename(one / "docs/cybertron2/items/W-1.md", one / "docs/cybertron2/items/ED-9.md")
    commit(one, "record WR-5: entry")
    assert "described by ED-9" in rec(one, ME, *check)
