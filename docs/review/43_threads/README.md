# 43: threads as running histories, the trial (27 Dec 2026)

**Thread:** WR-3. **Proposal:** [threads_as_history.md](../../cybertron2/proposals/threads_as_history.md).

- [website_thread.md](website_thread.md): the website thread (W-28) rebuilt from git, generated.
- `thread.py`: builds it and reads it (`ls`, `ls <group>`, `show <n>`, `find`, `type`). `groups.json`: the grouping, by a model.
- [ideas_that_came_back.md](ideas_that_came_back.md): seven ideas that were noted, returned from other work, and became something.

## What the rebuild gave

237 commits and the thread's items became 158 entries in 15 groups: 107 entries placed by a `Thread:` trailer, 33 by the site
files they touched (all but one named no thread), 18 from items. Rebased copies of a commit are one entry.

## The handover test

Two new agents (the same cheaper model) got the same six questions about taking over the website. One could read only the rebuilt
thread and files it named, the other only today's records tool and files it named.

| Question | Rebuilt thread | Records tool |
|---|---|---|
| Why comparisons have three layers | found | partly |
| Why the compare page gave way to a mock | **found** | **not found** |
| What is for later, and what it waits on | found, after opening item files | found |
| What is in hand and waits on Zach | mostly; found offers with no answer | mostly |
| How it first worked without a server | **found, with the date** | how, but not when or why |
| Where the mock's source is | found that it was only in a session's temporary folder | only the page's address |

One run of each, so this shows what each source holds, not a measured difference. The group summaries helped the first agent.

Both agents also reported the model page's offer as open though a commit had closed it: the checkout they read was a few minutes
behind, not the records.

**Where the rebuilt thread failed:** what is true now. Offers awaiting an answer sit inside "talk" entries with no mark when answered;
one question appears two or three times (its commit, its item, its later rewording); older entries read as current.

## Gaps nothing can rebuild

- The mock's earlier versions, and its source unless it still exists outside the repository: no branch holds it.
- Why the November changes were made: those commits say what changed, seldom why.
