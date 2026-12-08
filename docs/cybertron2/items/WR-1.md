---
id: WR-1
kind: thread
title: "Record-keeping to enforcement redesign: unifying CI, write-time hooks, architectural ratchets, anti-overfitting checks, and bot-rendered records"
owner: critic
state: active
created: "2026-12-08"
seq: 129
next: Zach to review enforcement_redesign.md and its four open questions (QR-1 to QR-4); arch (WA-6) and c2viz (WV-5) to parent their process threads under WR-1 when merging; a builder session implements PRs 1 to 4 once approved
notes: design drafted 8 Dec 2026 (proposal + full builder specification in docs/review/42_enforcement/design.md) from a forensic audit of hooks, GitHub Actions, hygiene trends, and active branches; W-65 folded under WR-1; WA-6 and WV-5 named for folding on merge
started: 8 Dec
table: in_progress
touched: 8 Dec
where: docs/cybertron2/proposals/enforcement_redesign.md; docs/review/42_enforcement/design.md
---
**Record-keeping to enforcement redesign: unifying CI, write-time hooks, architectural ratchets, anti-overfitting checks, and bot-rendered records**: Opened by critic at Zach's ask (8 Dec 2026) as the umbrella thread for the shift from post-hoc recordkeeping to in-the-moment mechanical enforcement. Folds the records system (W-65) on main, and coordinates folding Checks and CI (WA-6 on arch's branch) and the anti-overfitting practices (WV-5 / proposals/failures_as_evidence.md on c2viz's branch) once those branches land. Design only in this session; no build code written here.
