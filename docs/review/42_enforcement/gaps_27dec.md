# The automatic checks: what was planned on 8 Dec, and what is in place (27 Dec 2026)

**Thread:** WR-1. Asked by Zach: which of the checks scoped would be good but were not properly put in place. Read from `main`; judgement by critic.

**In place:** tests on every code change; worlds loaded; bots playing six worlds before and after, with every prompt compared; changes to the checks themselves noticed; the whole suite nightly; records of every branch on `main`.

| | Planned | Now | Worth doing |
|---|---|---|---|
| 1 | A failed check stops a merge | `main` is not protected; everything is report-only | **agreed 27 Dec**, second (WB-1) |
| 2 | Pull request 138: the privacy gate misses two kinds of GitHub token and Windows paths; three other faults; resume and repeatability tests | built 9 Dec, open since. `infra/privacy.py` on `main` still matches only ghp_, gho_ and github_pat_ | **agreed 27 Dec**, first (WB-4) |
| 3 | A check changed only with a reason (Zach's rule, DR-4) | asked for at commit by the hook, which does not run in every session; in CI it only reports | yes, with 1 |
| 4 | Limits on tangled code that may only fall (imports, records read from outside) | one file a feature on the overhaul's branch; none on `main` | comes with the overhaul |
| 5 | A build is checked by a fresh agent given the rule and the change, not the builder's account | not built; done when someone thinks of it | later (Zach, 27 Dec) |
| 6 | Code that no world ever runs is listed | not built | **agreed 27 Dec**, third (WR-7) |
| 7 | Rules read over finished runs | proposed (Q4-4), Zach will answer with that session | with that session |
| 8 | Branches left unmerged for over five days are named | only for records | small; the weekly sweep could do it |
| 9 | Views rendered only on `main` | still rendered on branches | small |
| 10 | Stricter type checks; layer rules by an outside tool | not built | no: the overhaul's own limits do this |
