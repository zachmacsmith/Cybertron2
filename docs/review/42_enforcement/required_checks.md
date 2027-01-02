# A failed check stops a merge: which check, and what turning it on would take (27 Dec 2026)

**Thread:** WB-1. **Asked by Zach** (27 Dec: a failed check should stop a merge). Prepared only: no setting on GitHub was changed.

## Which check

**One: `all-checks`.** A new last job in `ci.yml`. It fails if any job failed or was cancelled, and passes when jobs were rightly left out.

- **The others cannot be required by name.** Since 27 Dec the engine's tests are left out when no engine code changed. A group of tests left out never reports under its own name,
  so a rule waiting for "tests (shard 0 of 4)" would block every records change for ever.
- **It holds:** the tests, the load check on the held-out worlds, the records' tests. The bot comparison, hygiene, the guard on checks and the question about change entries
  only report: they never fail, so they never block.
- **Is it steady enough?** Of the last 60 runs on pull requests, 54 passed, 5 were cancelled by a newer push, one was still running. None failed.

## The difficulty: records go straight to `main`

GitHub's rule "require status checks" covers **every** push to a branch, not only merges. Every session, and Zach, push as one account. So a rule on `main` would also refuse
each records commit (197 commits went straight to `main` on 27 Dec, against 3 merges), each agent's registration and each flag that is pushed directly (DE-5), and an exemption for that account would exempt every merge too.

| | How | Stops a bad merge? | Cost |
|---|---|---|---|
| A | The rule, for everyone. Records go by pull requests that merge themselves (`land --pr` exists) | yes, wholly | each record reaches `main` after 1 to 3 minutes, not at once; the automatic merge must learn to wait for the check; registering needs another way |
| B | **One command merges, `records merge N`:** it refuses unless `all-checks` passed on the newest commit. Agents are told to merge no other way | yes, unless an agent goes round it | almost none; nothing to set on GitHub |
| C | The rule, with one exemption: a deploy key that only the records tool uses | yes, unless an agent uses the key on purpose | the key is stored in each cloud environment; whether sessions can reach GitHub by key is **not tested** |

**Recommended: B now, C tried next.** B covers what happens today, which is agents merging on Zach's word. A gives up what DE-5 was for.

## If Zach wants the rule (A or C): the steps on GitHub

1. Merge the pull request that adds `all-checks`, and let it run once, so that GitHub knows the name.
2. Repository **Settings → Rules → Rulesets → New branch ruleset**.
3. Name it `main`; enforcement **Active**; target: **Include default branch**.
4. Tick **Require status checks to pass**, add `all-checks`. Leave "Require branches to be up to date" off: with several sessions pushing, nothing would ever be up to date.
5. Tick **Block force pushes** and **Restrict deletions**: both are safe today.
6. For C only: under **Bypass list**, add **Deploy keys**.

Steps 2, 3 and 5 alone, without 4, are worth doing now: they cost nothing and stop `main` being rewritten or deleted.
