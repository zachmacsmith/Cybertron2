---
id: docs/cybertron2/proposals/mechanic_trials.md
kind: proposal
updated: "2027-01-01"
---
# Mechanic trials: small worlds that force one mechanic, and place a failure

*proposal · discussion · `docs/cybertron2/proposals/mechanic_trials.md`*

> small worlds that force one mechanic, at four levels, so a failure is placed in the mechanic, the page or the model; other automated tests


**Status:** discussion (1 Jan 2027). Six trials built to try the idea, on branch `claude/blind-rules`, not merged.
**Owner:** 37.4. **Thread:** [[W4-7 Small worlds that test one mechanic at several levels, so a failure…|W4-7]], under [[W4-5 How the engine's checks, their worlds, documents and results are…|W4-5]]. **Builds on:** `test_infrastructure.md` (the trial, "does this mechanic work?"), `capability_driven_development.md` ([[Q4-1 Whether to adopt capability-driven development as the standing process|Q4-1]]).

## Summary

When nobody in a run teaches, trades or builds, we cannot tell whether the mechanic is broken, the page hides it, the situation gives no
reason, or the model does not see one. A trial is the same small world played at four levels, each taking one thing away. The first level
that fails says where to look.

## The proposal

| Level | The person is given | A failure points to |
|---|---|---|
| **script** | nothing to decide: the right acts are played for them | the mechanic |
| **told** | the exact act to write | the act cannot be written as shown, or the page talks them out of it |
| **wants** | the wish, not the act ("You want to be able to smoke fish yourself by tonight") | the page does not show how |
| **need** | nothing: only a situation that makes it worth doing | no real reason, or the model does not see it |

- Success is read from the journal, never from what anyone says they did.
- Only the one or two people tested are played by a model; the rest are bots.
- **Script runs on every code change** and costs no model call. The other three run when a page or a mechanic changes, and for each new model.

## First results: six mechanics, Haiku 5.5, twice each

| Mechanic | script | told | wants | need |
|---|---|---|---|---|
| a craft taught and learnt | works | 2/2 | 2/2 | no reason written |
| a trade by offer | works | 2/2 | 2/2 | no reason written |
| a couple try for a child | works | 2/2 | 2/2 | no reason written |
| a baby cared for | works | 2/2 | 2/2 | 2/2 |
| fish smoked before it spoils | works | 2/2 | 2/2 | 2/2 |
| a guest sleeps in another house | works | 2/2 | 1/2 | no reason written |

- **For these six the mechanics work, and Haiku can find the act when it wants the outcome.** So where runs show little teaching or trade, look
  first at reasons, not at the page. Two tries each is a hint, not a measure.
- The one miss is the model's: Nigel held the wish to sleep at Brook House, was let in, was told so, and wrote that he had already settled to
  sleep at home.
- Left to itself, Haiku never taught, traded or tried for a child. That says nothing yet: the village gave no particular reason to. Writing that
  reason is the hard part of a trial, and it is world design, to be talked over first.
- A by-catch: Peter's page says he works the weir, and tending it was refused on day 1 ([[B4-10 On day 1 the people named as working a weir are refused|B4-10]]). It is in published runs too.

## What to build next

1. **Reasons for the four that have none,** in pairs: the same village with and without the reason. If the act is as common in both, the
   model is acting from habit and the trial shows nothing.
2. **The mechanics no run uses,** found from the acts never taken, before those that already work.
3. **Sonnet and Opus on any level Haiku fails:** the page should carry the weakest model used.
4. **Chains later:** several mechanics that need each other, only once each passes alone.

Forced worlds find what is broken or hidden. They do not show whether a mechanic matters to a society; only full runs do. And a trial passed by
adding hints to the page until Haiku passes would teach us to write prompts to the test, so a page is changed only for a fault that also shows in runs.

## Other automated tests, in the order I would do them

| Test | What it would catch | Cost | View |
|---|---|---|---|
| **Same page, same facts:** each line of a page against the state it came from, for every kind of line | the page says what is not so | none | first: most new bugs are here |
| **Words in, words out:** each thing said, written, given or asked is followed to where it should appear | [[B4-5 A person whose model changes loses the memory they wrote, most often…|B4-5]] to [[B4-9 A person's fourth private message in one reply is dropped without a…|B4-9]] are all this | none | with the first; partly built |
| **Rates by version:** each rule's breaks for each case looked at, before and after a version | a fix that did not work, a fault come back | none | needs the leads table ([[WR-9 Leads from the checks, sorted into the bug register by an agent, and…|WR-9]]) |
| **Twins:** two people alike in everything but name or order | [[B4-4 One member sleeping without a fire makes the whole household's food…|B4-4]] is this: the first by name decides for the house | none | cheap, and finds what nobody thinks to ask |
| **One page put to several models, many times** | a page only strong models can read | small | when a page changes |
| **Acts never taken** in any run, by model | hidden or pointless mechanics | none | feeds the trials |
| **Asking the model** what confused it ([[LR-10 Bugs searched for in runs automatically and regularly, each noted…|LR-10]]) | what we did not think of | small | a hint only, never evidence by itself |

## Alternatives considered

- **Only script trials.** They cannot tell a hidden mechanic from an unwanted one.
- **One large world in which every mechanic is needed.** A failure in it cannot be placed.

## Open questions

1. What counts as a fair reason, without telling people what to do?
2. Which mechanics first, after these six?

## Affects

`test_infrastructure.md` (the trial question gets its levels), `checks/trials/`.

## History

- **1 Jan 2027:** asked for by Zach ("having suites of specific smaller worlds where we force people to use the mechanics or see if they will at
  different levels"); six trials built and tried; written up.

## Sources

`checks/trials/` on `claude/blind-rules`; `docs/review/38_space_engine/83_blind_rules.md`; Zach's message of 1 Jan.
