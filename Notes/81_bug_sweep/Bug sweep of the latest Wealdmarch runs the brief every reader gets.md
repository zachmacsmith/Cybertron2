---
id: docs/review/38_space_engine/81_bug_sweep/BRIEF.md
kind: note
updated: "2026-12-27"
---
# Bug sweep of the latest Wealdmarch runs: the brief every reader gets

*note · `docs/review/38_space_engine/81_bug_sweep/BRIEF.md`*


You are reading the journals of five runs of a multi-agent society simulator (cybertron2) to find **things that look like bugs,
weird behaviour, a confusing interface, or physical nonsense**. You are not fixing anything. Your output is a findings file that
a later reader checks against the code before anything is written into the project's bug register.

## The runs

Five runs of the world Wealdmarch: 64 people in two peoples (the Ashfolk and the Reedfolk) in several villages joined by roads,
100 days each, same seed (3984), same engine (v0.2.2). They differ only in which model plays the household heads:

| Run folder | Heads | Everyone else |
|---|---|---|
| wealdmarch_10_ash-heads-opus55_reed-heads-opus56 | Opus 5.5 (Ashfolk), Opus 5.6 (Reedfolk) | Haiku 5.5 |
| wealdmarch_11_ash-heads-sonnet56_reed-heads-sonnet55 | Sonnet 5.6, Sonnet 5.5 | Haiku 5.5 |
| wealdmarch_12_ash-heads-opus56_reed-heads-opus55 | Opus 5.6, Opus 5.5 | Haiku 5.5 |
| wealdmarch_13_ash-heads-sonnet55_reed-heads-sonnet56 | Sonnet 5.5, Sonnet 5.6 | Haiku 5.5 |
| wealdmarch_14_ash-haiku55_reed-heads-sonnet55 | Haiku 5.5 (all Ashfolk), Sonnet 5.5 (Reedfolk heads) | Haiku 5.5 |

Each day a person gets a message (what happened, what they see, what they carry), replies in JSON (`why`, `actions`, `tell`
private words, `say` aloud, `offers`, `memory`), and the engine carries the actions out, refusing what it will not do with a
"Refused: act: reason" line that the person reads the next time. Steps in a day: dawn, decide, talk waves, work, evening, night,
memory. Keys look like `d7.decide.Ranulf.1`: engine day 7 (shown to people as day 8), step, person, attempt.

## The files

For each run, in `/home/user/sweep/digests/<run>/`:

- `README.txt`: counts and what each file is.
- `refusal_patterns.txt`: every refusal grouped by its reason with numbers and names blanked, most common first, with 3 examples
  and their keys. **Counts are mentions, not distinct acts**: one refusal is reported in several later messages (decide, evening,
  memory), so read the "people" count and the examples, not the raw count.
- `refusals.tsv`: every refusal: day shown, person, model, key, act, reason.
- `confusion.jsonl`: replies whose words suggest the person is puzzled, contradicted, or working around something (a broad word
  match: most are harmless; you are looking for the ones that are not), with the reply's why, tell, say, memory excerpt and the
  results lines its message reported.
- `persondays.jsonl`: every request: key, day, person, model, kind, the results lines reported, and the reply (why, actions, tell,
  say, memory). Large; use `grep`, `jq` or Python on it.

The raw journal for each run is in `/home/user/sweep/data/runs/<run>/journal/` (Parquet): `events.parquet` (what happened, as
witnessed: day, step, place, kind, actor, text), `changes.parquet` (every state change: day, step, primitive, place, arguments,
result), `requests.parquet` and `responses.parquet` (each model call and its parsed reply), `blobs.parquet` (the full message and
system texts, zlib-compressed, by sha: a request's `message_sha` and `system_sha`). To read a person's full message for a key:

```python
import pandas as pd, pyarrow.parquet as pq, pyarrow as pa, pyarrow.compute as pc, zlib
J = "/home/user/sweep/data/runs/<run>/journal"
rq = pd.read_parquet(f"{J}/requests.parquet"); sha = rq[rq.key == "d82.decide.Jory.1"].message_sha.iloc[0]
t = pq.read_table(f"{J}/blobs.parquet"); t = t.filter(pc.equal(t["sha"], sha))
print(zlib.decompress(t["z"][0].as_py()).decode())
```

The engine's code, exactly as these runs ran it, is checked out read-only at `/home/user/eng/wm/cybertron2/engine/` (`run.py` the
day loop and night lines, `verbs.py` the acts, `night.py` sleeping, eating, fires, cold, `needs.py` food need, `view.py` and
`prompt.py` the messages, `agreements.py` offers, `data.py` the tables). Read the code to see whether a suspicion holds.

## Already known (do not report these again)

1. A father is told in the night of a birth he was not there for (`run.py`, `night_lines`).
2. A fire in the open is accepted on a dry night's fuel and silently fails when rain needs more; "You lit a fire (1.5 heat)" always
   prints the dry amount.
3. A fire in the open does not warm someone with no tent or bedroll (`needs.food`, the `if gear:` branch).
4. "Here today" names at most 10 people (household and kin first), so people one is dealing with can be hidden in "and N others".
5. Not a bug: "Your offer ... is already open" after offering the same thing twice in one day.

## What counts as a finding

- **Engine:** the rules do something wrong or inconsistent: two checks of the same thing disagree; an act accepted then silently not
  done; an outcome that contradicts the engine's own data table or message; goods created or lost from nothing; someone in two
  places; a quantity that cannot be (negative, more than a container holds, food eaten that was not there).
- **Interface:** the rules are right but what people are told leads them wrong: many people make the same mistake (the same refused
  act, the same misread); a refusal whose reason is unclear or wrong; a message that contradicts another; something a person
  needs to know that the message does not say; a name or wording that misleads (a building taken for a place, a plural household
  name, a word with two meanings).
- **Physical nonsense:** something that could not happen as told (a birth to an elder, a meal at a fire that was not lit, a cart on
  a footpath, a harvest before sowing, a dead person acting).
- **Weird behaviour worth a look:** a pattern of play that suggests the world is not working as meant (everyone ignores a craft;
  people repeat a refused act for days; a store emptied overnight with no taker).

Not findings: a person's own poor choices, plain hunger, a model being verbose, or anything you cannot point at with keys.

## How to work

1. Start from the files for your angle (your task says which). Pick candidates, then **check each one**: read the person's full
   message and reply for the keys involved, the events and changes around them, and the code that does it. Keep a candidate only if
   it survives that.
2. Stay within roughly 2 to 3 hours of work and about 12 findings; quality over count. Stop early if you have run out of real
   candidates.
3. Do not edit any file outside `/home/user/sweep/findings/`, do not use git, do not fetch anything from the network, and do not
   run the engine.

## Your output

Write `/home/user/sweep/findings/<your angle>.md`, one section per finding, most important first, each with:

- **Title:** one line in plain words.
- **Kind:** engine, interface, report, physical, or behaviour. **Confidence:** confirmed (seen in the journal and read in the code),
  likely (seen in the journal, code read but not conclusive), or suspected (seen, code not read).
- **What happens:** two to five sentences, in the world's words.
- **Evidence:** run, day shown, person, and the keys (and event or change lines) that show it; how many people or times.
- **Code:** file and line in `/home/user/eng/wm/`, and what it does, if you read it.
- **Why it is a fault and not a design choice**, and what it costs in a run.

End with a short list of candidates you checked and dropped, one line each with why, so they are not checked again.
