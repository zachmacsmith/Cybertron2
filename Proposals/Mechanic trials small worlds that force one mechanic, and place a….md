---
id: docs/cybertron2/proposals/mechanic_trials.md
kind: proposal
updated: "2027-01-01"
---
# Mechanic trials: small worlds that force one mechanic, and place a failure

*proposal · discussion · `docs/cybertron2/proposals/mechanic_trials.md`*

> small worlds that force one mechanic, at four levels, so a failure is placed in the mechanic, the page or the model; other automated tests


**Status:** partly accepted: [[D4-132 Test worlds (trials, processes, collisions) are small by default, and…|D4-132]], [[D4-134 Salt fish, which one house cannot make without another's goods, is…|D4-134]], [[D4-136 The trials' results are kept|D4-136]] (1 Jan 2027). The trials are on `claude/blind-rules` (pull request 204); the salt fish chain and the results store on `claude/salt-sorter-store` (pull request 206).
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

## Chains: a goal that takes several steps (built 1 Jan, second part)

Zach: "I wonder if we have something like 'your goal is to build a weir' and if they can figure out all the steps and do it in reasonable time". The ladder above did not have it:
"wants" was one act away from done. A chain uses the same levels, and is judged by two more things: **the steps reached, with the day of each**, and **the time against the
shortest way written out**.

| Level | For one act | For a chain |
|---|---|---|
| script | the act | the shortest way, by day: also the measure of reasonable time |
| told | the act | the whole recipe |
| wants | the wish | the goal alone: they must find the steps |
| need | a situation | a situation that only the finished thing would mend |

**The weir** (`checks/trials/chains.py`): Peter knows the craft, Nichola has a rough idea of it; 50 timber, 25 withies, a crew of two, 30 units of work on this river. Twelve days.

| | timber | withies | begun | finished |
|---|---|---|---|---|
| script | day 3 | day 2 | day 4 | **day 6** |
| Haiku, told how, 1 | day 2 | day 3 | never | never |
| Haiku, told how, 2 | day 2 | day 4 | day 9 | never |
| Haiku, goal only, 1 | day 4 | never | never | never |
| Haiku, goal only, 2 | never | never | never | never |
| Sonnet 5.6, goal only, 1 | day 2 | day 6 | day 6 | **day 11** |
| Sonnet 5.6, goal only, 2 | day 3 | day 6 | day 7 | **day 11** |

**Read by hand.** Both models met the same faults in the page. Sonnet treated each refusal as information and tried again the same or the next day; Haiku argued with it, or waited.
So whether the weir is built is down to the model, and how long it takes is largely down to the page.

- **The craft list gives the wrong cost** ([[B4-13 What a builder knows of a weir's cost is a small river's|B4-13]]): 20 timber, 10 withies, 12 units, where this river wants 50, 25 and 30. Haiku held to the list both times. Sonnet took the refusal's number.
- **Nichola is told 85 timber and Peter 50,** and neither why ([[B4-15 Two people are told different amounts for the same weir, and not why|B4-15]]). One Sonnet pair cut for 85 until the third day; the Haiku pairs spent days agreeing to count the timber.
- **The one who knows the craft is not told it wants a crew** ([[B4-14 One who knows how to build a weir is not told that it wants a crew|B4-14]]): refused on the first build in five of the six tries.
- **Going on with a begun weir is refused** with advice on adding sections ([[B4-12 Carrying on a half-built weir by the act that began it is refused…|B4-12]]): it cost both Sonnet tries a day or two.
- **Haiku waited out the flood,** from day 4 or so to day 12. Nothing in the engine stops building in high water, and the page does not say either way.

Two tries each: enough to show that a model of each kind can or cannot, not how often. Four bugs came from this one chain, none of which a rule over runs would find.

**Next chains,** by how many steps and how many people: bread (sow to loaf), a boat or a smokehouse by one house, then one that needs another house's goods (salt fish: nets, salt, tubs). Each must have its shortest way
written first. Not more than one or two before we have talked about which.

### The second chain: salt fish (built and played 1 Jan; [[D4-134 Salt fish, which one house cannot make without another's goods, is…|D4-134]])

Marsh House has the weir, Brook House the brine pan, and there is no salt in the village two days before the eels run. The Marshes want 30 salt fish in the week. Peter and Nichola are told the goal;
Oliver, who boils the salt, is played by the model too and told nothing, so the bargain is a real one.

| Level | Played by | Tries | Finished |
|---|---|---|---|
| script | the plan | 1 | day 4 |
| told | Sonnet 5.6 | 2 of 2 | days 4 and 3 |
| wants | Sonnet 5.6 | 2 of 2 | days 3 and 3 |

- **How they did it:** in every try the Marshes offered firewood, roots or dried meat for salt before there were fish, Oliver boiled it and took the offer, and the eels were salted the day they were caught.
- **What it shows:** boiling, trading, the weir's catch and salting work together, and the page is enough for Sonnet. It does not show that people would do it unasked: there is no `need` level yet. Nor was Haiku tried.
- **Seen on the way:** all four tries had the weir's keepers refused on day 1 ([[B4-10 On day 1 the people named as working a weir are refused|B4-10]], known; in the last, another wording of it came first).
- Two tries a level show what can happen, not how often.

### Where results are kept ([[D4-136 The trials' results are kept|D4-136]])

`python3 -m checks results`: one line a try in `docs/cybertron2/trials/`, by engine, and a page that sets them against the list of mechanics. The runs themselves are in the data set's folder `trials/`, apart
from `runs/`. Each line has a mark of the trial's world; a changed world begins a new series. 47 tries kept so far. 10 of 68 mechanics are in a trial.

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

- 1 Jan 2027: accepted in part: [[D4-134 Salt fish, which one house cannot make without another's goods, is…|D4-134]] (Salt fish, which one house cannot make without another's goods, is the next goal).
- 1 Jan 2027: accepted in part: [[D4-132 Test worlds (trials, processes, collisions) are small by default, and…|D4-132]] (Test worlds (trials, processes, collisions) are small by default, and where a mo).
- **1 Jan 2027:** asked for by Zach ("having suites of specific smaller worlds where we force people to use the mechanics or see if they will at
  different levels"); six trials built and tried; written up.
- **1 Jan 2027, second part:** chains added at Zach's asking, with the weir as the first.
- **1 Jan 2027, third part:** the salt fish chain played; trials small and on Sonnet 5.6 unless told otherwise ([[D4-132 Test worlds (trials, processes, collisions) are small by default, and…|D4-132]]); results kept ([[D4-136 The trials' results are kept|D4-136]]).

## Sources

`checks/trials/` on `claude/blind-rules`; `docs/review/38_space_engine/83_blind_rules.md`; Zach's message of 1 Jan.
