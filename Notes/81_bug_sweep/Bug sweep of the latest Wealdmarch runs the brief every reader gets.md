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

## How to approach this

This is an investigation, not a labelling task. You are trying to understand how this world actually behaves, compared with how
its people are told it behaves and how they think it behaves. The useful outputs are the places where those three come apart, and
an explanation of why.

- **Follow what surprises you.** A refusal nobody should have got, a person who believes something false about the world, a
  quantity that drifts, a habit everyone falls into, a line that reads oddly. Treat each as a lead. Ask why it happened, and keep
  asking until you reach the mechanism: what the person was told, what they did, what the engine recorded (events, changes), and
  the code that decided it.
- **Expect the first explanation to be wrong.** Something that looks like an engine bug often turns out to be a misleading
  message. Something that looks like a model's mistake often turns out to have been a reasonable reading of what it was told.
  Try to prove your own suspicion false before you keep it: ask what you would see if it were false, and look for that.
- **Go deep on a few things rather than wide on many.** One lead traced to its cause is worth more than twenty patterns noted.
  Counts and digests help you find leads and say how widespread a cause is. They are not the result.
- **Watch the people as well as the rules.** What they believe, plan, remember and get wrong tells you what the interface teaches
  them. A false belief shared by many people points at the message, not at the models.
- **Unexplained is a fine answer.** If you trace something and cannot find its cause, write down what you checked and what is
  still open. An honest puzzle is more useful than a confident label.

Things worth knowing about, as examples and not as a checklist: the rules doing something inconsistent (two checks of one thing
disagreeing, an act accepted and then silently not done, goods appearing or vanishing, someone in two places); the interface
misleading people (the same mistake made by many, a refusal whose reason is wrong or unhelpful, a message contradicting another,
something people need to know that they are never told, a wording read two ways); physical nonsense (a meal cooked on a fire that
was never lit, a harvest before the sowing, a dead person acting); and patterns of play that suggest the world is not working as
meant (a craft no one ever finds, a refused act repeated for days, a store emptied overnight with no taker). A person's own poor
choices, plain hunger, or verbosity are not interesting in themselves, unless something in the world led them to it.

## Finding out why someone was confused

When a person is confused, or acts on something false, the question is **why**. Rebuild what they saw: read their messages over
the days before (blobs, by message_sha), what others told them (the talk and evening lines, `tell` and `say` in replies), what
their own memory note said, and what had actually happened (events, changes). Compare their reasoning with that record. Then
decide which of these it is:

1. **The interface:** what they were shown misled them, left out something they needed, or contradicted itself.
2. **The world's state does not make sense:** the state or the rules produced something that could not be so.
3. **Honest confusion from false information in the world:** the person reasoned well from something untrue that reached them
   inside the world, such as another person's mistaken report, a rumour, an old sighting, or their own memory note gone stale.
   That can happen in a working world and is not a fault in itself. It becomes one if the engine gave them no way to find out.
4. **The model:** the information was there and clear, and the person misread it or ignored it.

Say which one it is, with the evidence from what they saw, or say it is mixed or still open.

## How to work

1. Read around before settling on anything. Skim the digests for your angle, then read a few people's full messages and replies
   across several days, so you know what a normal day looks like before you judge an odd one.
2. Pick leads and trace them through messages, replies, events, changes and code. Use Python freely on the Parquet files.
3. Spend roughly 2 to 3 hours. Stop when you run out of leads that are worth tracing.
4. Do not edit any file outside `/home/user/sweep/findings/`, do not use git, do not fetch anything from the network, and do not
   run the engine.

## Your output

Write `/home/user/sweep/findings/<your angle>.md`. For each thing you investigated, most important first, write a short account:

- **What you noticed:** in the world's words, with the run, the day shown, the person and the keys.
- **What you checked, and what you found:** the trail through the message, the journal and the code (file and line in
  `/home/user/eng/wm/`), including the explanations you ruled out.
- **Where you landed:** the cause as far as you could establish it, how sure you are and why, how widespread it is (how many
  people, how many runs, under which models), and what it costs in a run. Say which of the four causes above it is, with
  the evidence from what the person saw; say "open" if you could not tell.
- **What is still unexplained,** if anything.

End with the leads you followed and dropped, one line each with why, so no one traces them again.
