---
id: docs/cybertron2/proposals/precedents.md
kind: proposal
updated: "2026-12-27"
---
# Precedents: how Zach has ruled before, for agents that cannot ask

*proposal · discussion · `docs/cybertron2/proposals/precedents.md`*

> how Zach has ruled before, with words, reason and weight, for agents that cannot ask; triage of open questions


**Status:** discussion (nothing built)
**Owner:** critic · **Thread:** [[WR-4 Agents that register themselves, standing roles, and how agents read…|WR-4]]
**Builds on:** decisions and asks as recorded, who made each ([[D2-236 Every resolution names who made it|D2-236]]), flags (`thread_flags.md`)

## Summary

A searchable collection of past questions with the outcome, Zach's words and Zach's reason where one was given. An agent that is unsure and cannot ask
looks for the nearest case and takes it as its default, saying so. A passing remark never counts as a rule.

## What exists (27 Dec)

- 575 decisions; 428 are Zach's or come from a conversation; 352 of those quote Zach's words.
- **The reasons are what is missing.** By a rough word search, 36 of the 352 quotes give one. That count misses reasons put other ways.
- 150 asks are closed, 98 with an answer written down.

## A precedent

| Part | |
|---|---|
| The question | as put to Zach, with the choices offered |
| Outcome | what Zach chose |
| Words | quoted, with the date |
| Reason | Zach's; or "not given". A guess is marked as one |
| Covers | what it was about, narrowly |
| Weight | see below |
| Since then | followed, bent or reversed, with links |

## What is shown with every precedent

Zach, 27 Dec: each time a ruling is shown, it should say how old it is and how much has happened since. Tested the same day (docs/review/43_threads/ruling_age.md):

> **[[D2-274 One book of standing rules per household and per person covers both…|D2-274]]** · ruled 22 Nov, 35 days ago · **CHANGED IN PART by [[D2-337 Standing rules are written in a stated grammar the prompt gives in…|D2-337]] (how rules are written)**
> Newer rulings closest to it: three, one line each, with dates
> Why it fits this question: (the agent fills this in)

- **Whether it was changed, and which part,** comes first and is never cut short.
- **The closest newer rulings in words** helped the middle model most. **Age alone** made it doubt sound rulings too, and is shown for context only.
- **Neither mended a ruling used on the wrong question,** so the agent must say why it fits.

## The main risk: an offhand comment treated as law

Raised by Zach. So every entry has a weight, and starts at the lowest its words allow:

| Weight | When | What an agent may do with it |
|---|---|---|
| Rule | Zach said it is a rule | follow it |
| Ruling | Zach decided one case | take it as the default in a like case, say which, mark it provisional |
| Remark | said in passing | use it to ask a better question; never act on it alone |

- **Only Zach raises a weight.** Several rulings the same way are a reason to ask whether it is a rule.
- **An agent's default taken from a precedent is not itself a precedent.** Otherwise one remark, copied, would grow into a rule.
- **Newer beats older,** and a reversed one is shown with its reversal.
- **Not for** spending, publishing, deleting, or starting runs: those are asked each time.

## Triage of open questions

Zach, 27 Dec: "I'm just building fast, and the second is that I haven't got any good triage or grouping or prioritising" (spelling corrected).
For each open question, in this order:

0. **Is it a question at all?** A proposal waiting for a yes is listed apart, and goes to Zach from the session that will do it.
1. **Is it dead?** Answered elsewhere, or overtaken. Suggest closing it, with the evidence.
2. **Does a rule or ruling settle it?** Suggest the default, with the precedent.
3. **Do past rulings clash on it?** Show both, quoted: a clash often marks something worth discussing.
4. **Which others is it really part of?** Pool them into one question.
5. **What is stuck on it?** Order by that; a question on a quiet thread waits with it.

What is left is a short list. The 172 open now are the first trial, and Zach's answers to them the first new precedents.

## Open questions

1. Are the three weights right?
2. When Zach rules without a reason, should the agent ask for one? Recommended: only when the choice is likely to come up again.

## Alternatives considered

- **Reading all decisions each time:** too long, and nothing marks which were firm.
- **A model trained or told to imitate Zach's judgement:** it would hide which case it leaned on.

## Affects

The decision and ask items in `tools/records.py`; `spec/process/how_we_work.md`; [[WR-4 Agents that register themselves, standing roles, and how agents read…|WR-4]].

## History

- **27 Dec 2026:** written from Zach's idea of "a record of how I ruled on past questions", with "the specific outcome and quoting my reasoning".
- **27 Dec 2026:** "do past rulings clash?" added by Zach; the triage approved for the open questions.
- **27 Dec 2026:** the triage run on 173 questions (docs/review/43_threads/triage_27dec.md): 45 are really Zach's, 32 of them live, in 12 groups. One reader leaned on a decision since changed in part.
- **27 Dec 2026:** what is shown with each precedent, after Zach's idea of showing age, and a test of it.

## Sources

Zach's messages of 27 Dec; counts from `docs/cybertron2/items/`.
