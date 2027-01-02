# The rulings of 9 and 10 December that agents wrote (a review, 2 Jan)

Six decisions on the engine's restructure were recorded as Zach's from briefs an agent had written and Zach had pasted. Zach, 2 Jan:
"I feel like the da-24 era of decisions was in response to the restructuring having issues and trying to fix it, but ended uo turning
rulings made by agents into desicisomf from me that overstepped what I had actually wanted and undid a lot of my design?"

The rule against this already stood. DV-9 (8 Dec): text Zach pastes from another model is that model's, "never recorded as his
decision". The review session broke it by writing "Record that as my decision" into the brief.

**Until Zach rules on the clauses in section 3, none of the six is to be cited as his ruling.** Nothing built under them is undone by
this note.

## 1. Where each came from

| Decision | Who wrote the text | How sure |
|---|---|---|
| DA-24, the locality queue | the review session, in Zach's voice, 9 Dec 18:25 UTC, at his request for "the instructions ... for the adopt now stuff" | certain: the draft is in that session's transcript |
| DA-25, the second queue | the review session, in Zach's voice, 10 Dec 00:27 UTC; his request was "Write up a new instruction set I will pass on" | certain, the same way |
| DA-19, DA-20, DA-21 | not traced. The quoted text reads as an agent's, and follows the critic's review committed 16 minutes before them (`review_9dec_encapsulation.md` §4, on `claude/arch-overhaul`) | likely, not proven |
| DA-22 | not traced. The quoted text reads as an agent's | likely, not proven |

DA-18 and DA-23 quote Zach's own typing and are not in question. A rough scan by wording of the 228 decisions then credited to Zach
found no other pasted brief; it could miss subtler cases, and it did not cover the 368 with no `by` value.

## 2. What Zach himself said on these days

Typed to the review session, spelling as typed, times UTC. They are statements and questions, not rulings, and are recorded as such.

| When | His words |
|---|---|
| 9 Dec 17:25 | "Surely the itnernals of a feature should be getting privatised, with this enforced like actual private classes, so it is actually only possible for others tointeract with the public facing itnerface each feature exposes, whoich should probably be a single file in thefeature folder." |
| 9 Dec 17:28 | "I imagine wouldn't it be that a feature has a public interface, and then whatever things registers through the core itself only works through the public inteface of hte feature?" |
| 9 Dec 17:40 | "things are built privatised until they become too shared (shareD? in waht way would this actually matter?) and then become promotoed in some way to shared mechaniss (what does this mena?) or the kenrel itself" |
| 9 Dec 17:45 | "My main goalk right for the restructue was to improve encapsulation / localcity bc I'm finding that agnets are getting involved with too much context, alongside extensibility / abstraction." |
| 9 Dec 17:57 | "features own the specifics and data attached to the skeleton, and what to do about it ... and the kernel is about the shared structure that everything interconnects onto? Not just the basic shceduling of how time passes forward, but also the WHAT of the world that things are eacting on. Then promoting to shared is not just hsared mechanism,but shared structure?" |
| 9 Dec 18:14 | "I think one of the main problems is that we don't have types of things, that enforce what they need. And then part of what a "feature" could do is add types of information required for types of things." |
| 9 Dec 18:20 | "Write up the instructions for the agent currently restructuring for the adopt now stuff that I can paste to it" |
| 10 Dec 00:26 | "Write up a new instruction set I will pass on" |
| 10 Dec 06:15 | "What should the line be between shared physical information vsprivatised information? e.g facts abuit the physical wrold like mud, snow, fertility. Why should that not be public? if anything could interact with it? Yes, some things should be private, but I feel like the solution is in design and more clearly defining the required interface / data / interactions of each type of things than JUST privatisaation of evryvhtng?" |
| 10 Dec 06:23 | "part of a featurecanbeabout declarying thr new types or things it requiresfrom types when active, so things canfail at "compile time" so to speak if everything needed by a feature isn't implemented. No? And surely we can put the things themsekves like milking i nthe features in a way that they autaomtically hook onto a centrla table when actualyl loaded, in a way that can also easily be viewed by tests and cli" |

The objection of 10 Dec 06:15 was agreed with in the conversation and never reached DA-24 or DA-25. Its content is in
`docs/cybertron2/proposals/world_skeleton.md`.

## 3. The clauses, to keep, change or drop

"Matches" says whether Zach's own words in section 2 ask for the clause. The last column is the review session's recommendation.

| # | Clause | From | Matches his words? | Recommended |
|---|---|---|---|---|
| 1 | A commit that only moves code changes no output; one that changes behaviour says so and shows the fields; nothing is relabelled without a stated cause | DA-19 | not spoken to | keep |
| 2 | Tests are rewritten in their own commits, and a move changes no expected value | DA-19 | not spoken to | keep |
| 3 | Every record has one owner with named operations; no write from outside | DA-20 | fits privatised internals | keep for single-author records; a fact several features change (fertility, snow, wetness) is written by each through a named operation |
| 4 | Reads from outside the owner are counted and may only fall | DA-20 | against 10 Dec 06:15 | change: count only reads of a feature's bookkeeping |
| 5 | Each record's defaults are declared once, at load | DA-20 | fits 9 Dec 18:14 | keep |
| 6 | No second feature package until the wild's slots are merged and the body and goods are owned | DA-20 | not spoken to | drop: overtaken |
| 7 | Design on goods with identity, society and reacting within the day is paused, and so is deleting features | DA-21 | not spoken to | Zach's to say: it was tied to work that is itself now paused |
| 8 | A feature's records, operations and behaviour live in the feature; the kernel keeps only what every world holds | DA-22 | partly: "features own the specifics and data" | keep for state and bookkeeping; public facts stay on the thing |
| 9 | The goal is locality; being able to switch a feature off matters less | DA-24 | half: he said "alongside extensibility / abstraction" | change: the goal is both |
| 10 | One public interface module per feature, enforced | DA-24 A | yes, 9 Dec 17:25 | keep |
| 11 | A feature's acts, signs, night steps, prompt lines, seeds and tests are in its folder | DA-24 B | fits locality and 10 Dec 06:23 | keep |
| 12 | Fields typed, declared once, checked at load | DA-24 C | yes, 9 Dec 18:14, as far as it goes | keep, and extend to what each type requires |
| 13 | No new slot for a feature every world has; the core calls it by name | DA-24 D | against 9 Dec 17:28 and 10 Dec 06:23 | drop: features register through their interface |
| 14 | Features are not packages: no manifest, no unplug test; only the wild and the woods are removable | DA-24 | not spoken to; a manifest is where a feature would declare what it needs | drop "no manifest"; which features must be removable is Zach's to say |
| 15 | Nothing outside reads a feature's records | DA-24 E | against 10 Dec 06:15 | change, as 4 |
| 16 | Done only when one real change touches only the feature's folder | DA-24 E | fits locality | keep |
| 17 | Farming's fields, fertility among them, move off the parcel | DA-24 item 3 | against 10 Dec 06:15 for fertility | change: the crop is farming's, the soil goes back to the parcel |
| 18 | No new general structure | DA-24, DA-25 R4 | against 9 Dec 17:57 and 18:14 | drop as a ban; keep "promote at the second user" |
| 19 | A public function takes an id, never a record | DA-25 R1 | not spoken to | change: for rules, not for reading a public field |
| 20 | One question, one call | DA-25 R2 | not spoken to | keep |
| 21 | A core file is either floor or caller | DA-25 R3 | not spoken to | keep |
| 22 | An interface name no engine code uses is removed | DA-25 R5 | not spoken to | keep |
| 23 | Building: outside reads under 30, names under 35 | DA-25 item 1 | against 10 Dec 06:15 | drop the numbers |
| 24 | Two-way core files to 0; every module imports first | DA-25 item 2 | fits locality | keep |
| 25 | Narrow farming, life, herding and stores | DA-25 item 3 | fits locality, but not where it only hides public facts | change, as 4 |
| 26 | One projection entry per feature for the tools | DA-25 item 4 | not spoken to | keep |
| 27 | Tests behind the interfaces; each feature's ceilings in its folder | DA-25 items 5, 6 | fits privatised internals | keep |
| 28 | No new demonstration changes until Zach rules on the six made (QA-98) | DA-25 | not spoken to | keep |
| 29 | How the work was run: no stopping to ask, at most three lanes, the full suite before each merge | DA-24, DA-25 | he did ask that it "continue building all day" | lapsed with the pause |

## 4. Questions closed on the strength of these

Reopened 2 Jan: whether each feature declares the state it writes and reads (QA-7); whether a feature's records are reached only
through its interface (QA-12); the lifecycle of a mechanism, built privately and shared at the second user (QA-36); how a feature
answers the rest of the engine (QA-76). Zach did agree to the lists they were on, but the lists told him he had already ruled. QA-36
has more behind it than that: 9 Dec 17:40 is close to it in his own words.

Left closed, for Zach to say: one memory interface for a person's mind (QA-38, which cites DA-20) and where herding's tests sit
(QA-81, which cites DA-25). Neither touches the disagreement over public facts.
