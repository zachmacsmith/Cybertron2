# Triage of the open questions (27 Dec 2026)

**Thread:** WR-4. **Asked by Zach** ("try the triage on the current questions"). Suggestions only: no question was closed or changed.

Five readers (a middle model) took the 173 open questions on `main`, with all 575 past decisions beside them. The session that asked them then checked every
"dead" and "ruled" one for its quotes, and read those that looked stretched.

| | Number |
|---|---|
| Dead: answered, built or overtaken | 24 |
| Settled by one of Zach's past rulings | 21 |
| An agent chose already; Zach only says ok or not | 62 |
| An agent can settle it | 18 |
| Really Zach's | 45: 32 live, in 12 groups, and 13 on work Zach has paused or put off |
| Not sure | 3 |

## What the check changed

- **Three "dead" ones were only partly shown** (Q-78, Q-219, Q-246), now "not sure".
- **One "ruled" one leaned on a decision since changed in part,** and about another matter (Q-234), now Zach's. A precedent search must show what replaced what.
- **One "ruled" one was a stretch** (QA-47), now an agent's.
- **No clash between rulings survived.** The one found (QA-99, DA-24 against DA-25) is a later ruling amending the earlier. Each reader looked only around its own
  questions, so this does not show there are none.
- The "ok or not", "agent" and "Zach's" ones were not each checked.
- **Cost:** about 1.2 million tokens of a middle model, four minutes.

## The short list, most stuck first

| | The question | Holds up | Suggested | Asks |
|---|---|---|---|---|
| 1 | Which world-file format, and which of your disagreeing decisions about it hold | the whole generator rebuild | later rulings win; freeze today's format while the engine is rebuilt | QV-29 QV-25 QV-30 QV-12 Q-45 |
| 2 | One engine before testing, and how engine quality is checked | the audit of what models use, the bug sweeps | bring the benchmark's fixes to main first; start with the two free steps | Q4-2 Q4-1 Q4-4 |
| 3 | How far the generator may bend the land to fit what you ask for | sites, pins, the many-worlds tool | yes for a stated fact, never to hit a number | QV-7 QV-20 QV-8 QV-21 |
| 4 | Is the peoples-against-peoples benchmark still wanted | an old thread; close both if not | close, unless wanted after the two-people worlds | Q-42 Q-43 |
| 5 | How crafts are learnt and who knows them | difficulty levels, shorter prompts | specialist crafts to their trades; clusters later | Q-82 Q-230 Q-231 QV-16 |
| 6 | Small rules of life, for new runs only | nothing | no children with close kin; carry about 25 kg; milk to the household store | Q-206 Q-227 Q-243 Q-225 Q-234 |
| 7 | Two short additions to what people are told | people repeat acts that were refused the day before | yes to both | Q-113 Q-249 |
| 8 | Experiments as their own layer, and a cheaper reply format | a late step of the overhaul | yes; test the cheaper format in its own arm | QA-39 QA-28 |
| 9 | Clearing out old things | removing old foraging; the old session's 35 items | keep only worlds you use; an agent sorts the 35 | QA-44 QA-50 |
| 10 | Which new signs people can sense | the signs thread | pick from the recommended list | Q-90 |
| 11 | Two rules against tuning to pass checks | the over-fitting audit | adopt both | QV-11 |
| 12 | Republish older runs in smaller pieces | nothing | try one run and compare | QE-1 |

**Zach, 27 Dec, on 1:** not now; it stays open and comes back with the restructure. What was put to Zach, unanswered: (a) does the format stay fixed until the overhaul is done, though
that has been stopped since 11 Dec (suggested: yes, looked at again if it stays paused); (b) may the generator try several seeds (suggested: adjust first, another
seed only if that fails, logged); (c) when does a specific wish apply (suggested: from the start, with small edits after); (d) do run settings belong to
the world or the run (suggested: the run).

**Zach, 27 Dec, on 2 and 11:** the two rules are adopted (DR-4). The checks and the measuring of what is used (Q4-4, Q4-1) are a proposal, not a question, and are answered with the
session doing them. The triage should have kept proposals apart from questions.

## Ok or not, but worth a look

The six small behaviour changes made during the overhaul are one question (QA-98 with QA-88, QA-89, QA-90, QA-95). In the rest, the suggestion differs from what was
done, or what was done changes how worlds play.

| | Question | Suggested |
|---|---|---|
| QA-98 | Keep or undo the six small behaviour changes made to show features are self-contained? | Currently all kept. Rule once on all six; grazing and rot changes matter most for how worlds run. |
| QA-88 | Should grazing animals clear away a dead crop still standing in a field? | Accept or revert with the other five demonstration changes (currently kept). |
| QA-89 | Should dead wood rot more slowly in winter? | Accept or revert with the other five demonstration changes (currently kept). |
| QA-90 | Should painted lines on wattle walls fade when the building degrades a level? | Accept or revert with the other five demonstration changes (currently kept). |
| QA-95 | Should a lake or river's fish growth be averaged over its parts by size? | Accept or revert with the other five demonstration changes; no current world is affected. |
| QA-79 | Should a grazed field gain soil once a night, or more when more beasts graze it? | Once a night is built (stalled beasts not counted). Say if more beasts should mean more gain. |
| QV-10 | Is everyone meant to know how to set fish traps, forcing a trap maker into nearly every village? | Say no: make trapping a fisher's and trapper's craft. The standing default is every village gets a trap maker. |
| QV-14 | Should a world whose households cannot get what they need be refused when generated, not just warned? | Make it required. Now it only warns and the run refuses later. |
| QV-15 | Should every farming household keep a cow or two, or only herders and the first farmer? | Your food worry favours cows for more households; default keeps one village herd. Note: this rebuild is not yet on main. |
| QV-5 | Should every generated field be one connected piece, instead of some being split and drawn in two places? | Default leaves it. It is a cheap fix worth approving, since the map drawing waits on it. |
| Q-228 | Should the newly written craft descriptions go into everyone's prompt? | Decide whether to switch on; today they are off except in comparison runs. |
| QA-105 | Accept where the agent stopped on tests, building reads and names, and tool queries, or push further? | Accept the stops, or name which to push. Main choice: is a building's location and name a core fact? |

## Waiting with paused work

| | Question | Suggested |
|---|---|---|
| QA-40 | Build goods with identity: individual pieces like letters or keys with their own details, beside plain counts? | Leave parked until encapsulation is done, then decide. |
| QA-42 | Can a wearable item also be unique, like an heirloom sword with a name, history and wear? | Yes, allow it; design no such item yet. |
| QA-22 | Should people react within the day: cheap standing orders first, paid model wake-ups only when stakes are high? | Keep parked; later, standing orders first and capped wake-ups. |
| QA-23 | Should those reactions use one general trigger system, built after timed days, counting would-be wake-ups first? | Decide with the wake-up question when this is unpaused. |
| QA-10 | Should social structure be its own swappable part that physical rules never touch, joined at five points? | Separation is settled; decide the five joins and swappable section with the society design. |
| QA-16 | Should laws only change social records, never physical acts, including barred doors and others' stores? | Never refusing is settled; decide only barred doors and putting goods in another's store. |
| QA-17 | Should institutions later write their own laws by combining basic social actions? | Defer until base actions work in books and agents hand-write the combinations. |
| QA-18 | How much may the engine itself know and remember about a society? | Explore further; this is the central society question. |
| QA-19 | Keep people and objects always in full detail, while behaviour and production may run coarser, calibrated levels? | Take it as the working line; build no coarse region yet. |
| QA-48 | Should going cold stay as needing more food, or become its own harm such as illness or death? | Keep it as extra food need for now, as with shelter. |
| Q-16 | How should disease work: death rates, being sick, immunity, nursing and healers? | Keep deferred until the overhaul is done; you said it needs more thought. |
| Q-47 | Where does the economy stop for now, what comes next, and should missing domains be researched? | Leave open on purpose until you pick the next economy thread. |
| Q-201 | Should the single-model benchmark be a grid of starts and lands, with three pilot worlds first? | Park the grid; the five designed worlds replaced the pilot. |

## Dead

**Closed 27 Dec with Zach's yes, all but QV-24** (the world file, left open until the restructure).

| | Question | Why |
|---|---|---|
| QA-12 | Should a feature's records be reachable only through its public operations, enforced automatically? | DA-24 (by zach): 'one public interface module (enforced by a syntax-tree ratchet)... outside code imports only its interface, reads none of its records'; DA-20: 'Writes from outside the owner are banned now.' |
| QA-27 | Push the overhaul's documents to main, send the records tool change as a pull request, and pause design? | git: origin/claude/zen-mayer-5so84r is an ancestor of origin/main. QA-27 notes, Zach: 'I think the safety checks are building so we can continue designing tbh'. |
| QA-9 | Should every push run automatic bot replays, prompt checks and load checks? | .github/workflows/ci.yml on push: load check, bot runs and prompts against the merge base, all but slow tests (WB-1). DA-3 left only 'when CI runs them' to this ask. |
| QR-8 | Should moving features into packages replace the original build plan's order? | DA-24: "The work follows the locality queue... These features are not packages"; "This queue replaces DA-20's order". Plan conflict CR-2 is still open. |
| QA-76 | Should features answer the rest of the engine with named questions, or hand out read-only copies of records? | DA-25 R1: "ids in, answers out (a public function takes an id... never a record the caller fetched)"; DA-24: outside code "reads none of its records". Ruled after the ask. |
| QA-81 | Should herding's tests stay outside its folder during the carve? | DA-25 item 5 "tests behind the interfaces"; 33ff68fc moved them; origin/claude/arch-overhaul has cybertron2/engine/features/herding/tests/ (8 files). |
| QA-92 | Should the hourly wake-up with the old overnight instructions be deleted or repointed? | 115e6968 "hourly wake-up disabled"; trigger trig_01AfSpZrjiUkysbpQLFCLq8y reads enabled=false, "Overnight restructure wake-up". |
| QA-93 | Should tests that use features' private names move into the feature or be rewritten? | DA-25 item 5 "underscore uses to 0"; e5f9f09d; every feature ceilings.toml on the branch has [private] tests = 0. |
| Q-101 | Which worlds are experiment worlds, is new content frozen, and are the small water faults fixed now? | items/Q-101.md answer: 'Experiment worlds: World 0b and Eelmouth; freeze as written... fix the lampreys'. World 0b later set aside (5070d6f3) |
| Q-105 | Should World 0b be reworked before it serves as the benchmark world? | 5070d6f3 (25 Nov): 'Fallowmere as the first benchmark world, the Scattering beside it, World 0b set aside (Zach: 'Try that')' |
| Q-202 | Should the single-model worlds use a 64-day lifespan and run about 200 days? | make_mono_worlds.py: LIFESPAN = 64, 'days': 200; W-204 '200-day monoculture runs... (Zach, 25 Nov)' |
| Q-205 | Are children born during a run given the scoring goal when they grow up? | D5-22: 'A child born in a run is given its mother's goal line at birth'; memory.inherit_goal on main |
| Q-214 | Record ids collide between sessions. How should they be numbered? | DV-1: 'Every new record id... carries the code of the session that made it' |
| Q-210 | Keep the slow, costly Haiku 4.5 arm on World 0 running? | W-202 notes: 'stopped by Zach 24 Nov; all five published as they stood... Haiku 4.5 day 6' |
| Q-211 | Keep the hard World 0 only, or also build a gentler version? | O-202 closed; 55c145f7 'World 0b rerun on the fixed engine'; 5070d6f3 later sets it aside |
| Q-217 | No trade happened between World 0's villages. Add a market or carrier, or leave it as the test? | W-202 runs stopped 24 Nov; 5070d6f3 'World 0b set aside (Zach: 'Try that')'. No market was added |
| Q-222 | Should World 0b's fishing village be able to survive winter alone, or stay wholly dependent on trade? | 5070d6f3: 'World 0b set aside (Zach: 'Try that')' |
| Q-238 | Which two models play the second two-people world, and is the cost acceptable? | W-213 'Ashfolk Haiku 5.5 against the Reedfolk Opus 5.5'; W-214, W-224 ran further pairs (bench's branch) |
| Q-242 | Should a rule keeping back grain also hold back beans? | engine_versions.md v0.2.1: 'A keep rule's floor is one total... Zach chose it on 15 Dec'; 2a8e8779. On bench's branch only; main lacks it |
| QV-9 | In what order should the fill-and-repair generator be built, and by whom? | DV-6 'All generator code... is owned by the c2viz session' (Zach: 'Go. And all of the generator code is now assigned to you'), against '37.2 builds steps 1 to 7'; DV-5 'rebuilt now, lean... stages run forward'. |
| QV-24 | Accept the first six-point design for a declared world file format? | Commit 4aea17ba 'world_schema rewritten as one design'; proposals/world_schema.md: 'Asks: QV-25 (take this design), QV-27 (whole records), QV-28'. |
| Q-81 | Should each person know different things, keep memories in their own words, and have to teach children? | D2-266: "Knowledge in their own words (proposals/knowledge_in_their_own_words.md), as answered"; also D2-268, D2-308, DA-10 (core prompt). |
| Q-24a | Have the camp storage, free floor space and bed defaults been written into the spec? | spec/economy/buildings.md lines 42 (D4-86), 96 (D4-84), 144 (D4-85); lodging.md line 33 (D4-84). |
| Q-RR3 | Should a human player first use the terminal or a web page? | D4-63: "A page for playing an agent: `serve`"; run.py has `play` and `serve` commands. |

## Settled by a past ruling

**27 Dec, after Zach went through 19 of them** (QV-28 and QV-19 wait with the world file): 17 closed; Q-112 kept open, as Zach agreed only broadly; QA-60 was not settled, and moved to later (LR-23). What is left of each is LR-14 to LR-22.

| | Question | Suggested | Ruling |
|---|---|---|---|
| QA-36 | Should a feature build its own mechanism first, and share it only once a second feature needs the same shape? | Yes: that is your two-users rule. | DA-25 (by zach): 'R4 no new general mechanism unless two items need it'; DA-22: 'one shared across many features is either an earlier design to untangle or a shared mechanism to promote'. |
| QA-38 | Should a person's mind be written and read only through one memory interface, with world rules never reading it? | Yes for one owner and interface; the agent settles the journaling details. | DA-20 (by zach): 'Every record has one owner with named operations... Writes from outside the owner are banned now.' Partly built: arch-overhaul engine/minds.py 'one owner'. |
| QA-7 | Should each feature declare the pieces of saved world data it owns, writes and reads? | Yes: each feature holds its own records; reads are counted. | DA-22 (by zach): 'A feature's record is owned inside that feature, as its state fragment and its operations'; DA-20: 'Reads from outside are counted and may only fall'. |
| QE-5 | Most private replies never reach the asker; fix now or with the engine rework? | Add it to the bug register; fix after the overhaul. | D4-125 (by zach): 'written into the bug register... and is not fixed until the engine's overhaul (W-112), on the restructured code'. Not yet in bugs.md. |
| QA-41 | If someone gives or uses a unique item without saying which and holds several, refuse and list them? | Yes: take it if only one; otherwise refuse and list them. | D2-304 (by zach): 'Tending traps should tend all of yours. Killing herds shouldn't and should need target.' Its rule: giving away 'needs a named target', else refused listing tags. |
| QA-43 | Should all per-unit wear become explicit pieces, replacing the older separate wear tracking? | Yes, if pieces are built: replace the old wear map, in its own checked step. | DR-1 (by zach): 'When a new mechanism replaces an old one, remove the old path by default instead of bolting the new path beside it.' Depends on QA-40. |
| QA-20 | Should the engine gain time within the day as a shared base that acts and events sit on? | Yes, you already ordered it; the scheduler part is built. | DA-16 (by zach): 'acts and events are placed at times within the day'; scheduler merged (052f0251). But DA-21 later still lists this ask as unanswered. |
| QA-25 | Should timed acts be always on in one engine, not a per-world option keeping two orderings? | Always on; outcome-changing steps go in as declared behaviour commits. | DR-1 (by zach): 'remove the old path by default instead of bolting the new path beside it'; DA-7: 'a plan is an order of acts with optional anchors'. |
| QA-60 | Which unused or little-used engine features and tools should be deleted? | Keep deletion paused; bring the list back when the restructure is finished. | DA-21 (by zach): "PAUSED: Design work on goods with identity, society and within-day reactions. Deleting features (QA-60)." |
| Q-102 | Prompts run about 6,000 words a person, mostly crafts everyone knows. Keep those in full or shorten them? | Keep the everyone-knows set in full. | D2-351: 'decide the set that everyone knows and they should get the full description then!'; D2-352: 'the set everyone knows is shown in full' |
| Q-112 | Many crafts never say what the thing made is for. Should every one carry a short description? | Yes: every craft says what it does; reuse the written craft lines rather than a second generated set. | D5-2: 'every technique of theirs with what it does'; Zach: 'They need the interface and its language.' On main 104 of 161 still lack 'does' |
| Q-203 | Can separated groups learn of each other only by travel and talk, or also by signs like distant smoke? | Signs may carry between places; add smoke as data when the overhaul allows. | D2-74: 'Some signs carry between nodes: a sign's kind says whether and how far it carries'; leftovers.md: 'Q-203... is answered by D2-74' (unbuilt) |
| Q-218 | May ploughing take another household's oxen without naming them? | Only your own unnamed; another's oxen only when named. | D2-305: 'unnamed, an act touches only one's own... another's thing only when named'. D4-114 still allows the named borrowing. Ploughing not yet changed |
| Q-229 | Which of the 33 suspected faults found in crafts are real bugs? | Keep all in the bug register with evidence; confirm and fix after the overhaul. | D4-125: 'written into the bug register... and is not fixed until the engine's overhaul'; bugs.md already lists Q-229 |
| Q-244 | A death notice says 'a infant'. Fix the wording? | Leave in the bug register until the overhaul. | D4-125: faults go to the register 'and is not fixed until the engine's overhaul'; bugs.md mentions 'a infant' |
| QV-28 | Convert the 53 old world files to the new format, or leave them and rebuild any reused? | Don't convert: old runs replay at their commit; rebuild from a statement any world used again. | DR-1: 'Past runs reproduce at their recorded commit, not on HEAD... Do not keep old code paths, shims, or legacy fallbacks alive just so old worlds replay'. DA-10 same for old-prompt files. |
| QV-19 | Which weakness found by generating a hundred worlds should be rebuilt first? | Start with land features as data and pin-shaped land, as you asked; queue the rest behind that design. | WV-10 (from QV-19), Zach 8 Dec: 'design livelihood sites as data and pin-shaped land alongsie other general systems like the pin table. Scope out the new design and writeup before building anything.' |
| Q-29 | Should the weather and visibility spec text be brought in line with the built weather scheduler? | Just rewrite the spec text to your weather decisions. | D4-109 ("diseases and ecology should not be in the same system as weather"), D4-111 ("should have only naturally read local weather"); visibility.md still 23 Oct. |
| Q-30 | Should the livestock spec say wood fences wear by the year, as built? | Edit the one table row. | D4-114: "fences wear by the year" (Zach: "fix the ox lending, fences, lore and Green, then rerun"); livestock.md:97 still says 'each season'. |
| Q-49 | What should be done about the engine bugs found in the code inventory? | Move those still present into the bug register; fix after the overhaul. | D4-125: "written into the bug register (docs/cybertron2/bugs.md) ... and is not fixed until the engine's overhaul (W-112)". |
| Q-56 | Should weather follow each place's land, and in what order should the engine read other land features? | Follow your two rulings: climate from land, then water, cover and fire, soil. Building it is scheduling. | D2-220 ("weather should DEFINITELY NOT be independent from the generator"); D2-225 environment order ("5. sure"); climate.py reads no temp_c. |

## Ok or not: the rest

| | Question | Suggested |
|---|---|---|
| QA-1 | Is the planned engine shape right: one checked registry form, three layers, share mechanisms at second use? | OK as the working shape; its 'move folders only when touched' clause is already replaced. |
| QA-11 | Should the engine's internal contracts be data formats checked at load, only at boundaries, frozen once two users exist? | OK. An agent can adjust this later without you. |
| QA-4 | Should overdue shared mechanisms be built only alongside the content that needs each, not as their own programme? | OK: already how the build plan is written. |
| QA-57 | What clock hour does each daily step carry for now? They only set the order. | OK as placeholders. |
| QA-32 | Rebuild two older worlds' people with skill tables, or leave the people as they are? | OK to wait until next rebuild; note your earlier go mentioned skills. |
| QA-33 | Under the new learning rule beginners at simple crafts do less; raise their floor now or later? | OK: keep ranges until the run worlds are next tuned. |
| QA-58 | Should each part of the night become its own separately saved step, or stay one step? | Built as separate steps, though the agent had recommended keeping one table. OK unless saved step keys matter to you. |
| QA-59 | Should item and craft tables get an explicit row order before being split by feature? | OK the default: each row carries a rank equal to its present place, so play does not change. |
| QA-100 | Are the choices made while separating out smoking and drying acceptable, including two rules not fully met? | OK; unmet rules become later cleanup. Note the lane force-pushed its own branch once. |
| QA-101 | May a feature's view code read the whole world behind the view, or only get named answers? | OK the default; your redirect already says herding still uses the place view to read the world. |
| QA-102 | Are the ways two-way dependencies between core files and features were cut acceptable, with three left? | OK. Glance at moving the test bots into a feature and at where crafting helpers went. |
| QA-103 | Building targets for outside reads and names pull against each other; accept missing them? | Accept fewer, broader queries over hitting both numbers; the two regrouped night and fire moves stand. |
| QA-104 | Are the choices made while narrowing feature interfaces and giving tools one entry each acceptable? | OK; all steps left the test worlds and capacity reports identical. |
| QA-70 | Should bodies and carcasses have a shared owner, or one owner for each thing that makes them? | OK for now: keep them central, carve a burial feature later. This departs from your earlier wording until then. |
| QA-77 | If code starts a run without passing start checks, should it run unchecked or be refused? | OK to run and record "not checked", or ask for refusal; the old visual replay now runs unchecked. |
| QA-78 | Where should the society builder and land format live once the engine stops importing tools? | OK; only old comments still name the old place. |
| QA-82 | Should a distant party show a pack ox only while the ox is alive? | OK; it fixes a sign for a dead ox. |
| QA-83 | May the woods ask herding directly which land is grazed? | OK; herding is in every world. |
| QA-84 | Is the way the big wild-life file was split into modules acceptable? | OK; a file layout choice agents can revisit. |
| QA-85 | Should wild regrowth look at what was grazed, or where herds currently stand? | Keep herd positions (unchanged behaviour) unless you want regrowth to follow actual grazing. |
| QA-86 | Does soil on land that is not a field belong to farming or to the land itself? | OK for now: farming keeps a record for every parcel, as before the move. |
| QA-87 | Should features declare their own nested records in the saved world's shape this way? | OK; the owner of the world format was told on the board. |
| QA-91 | Do house fires belong to building, and should unused world-file settings be refused? | OK the defaults; fire fuel has since moved to weather. Unused settings stay accepted. |
| QA-94 | Which engine parts count as remaining features to separate, and in what order? | OK; most are carved, and you halted more until your second queue is done. |
| QA-96 | Are the choices made while separating out roads acceptable? | OK. Its demonstration change (marsh tracks) is in the list of six, though missing from this ask's text. |
| QA-99 | Are the choices made while separating out gear acceptable, especially a new hook it added? | Keep the hook; the alternative undoes part of the carve and touches paused goods-with-identity work. |
| Q-100 | Old water worlds cannot set traps, yet the engine still runs them. Reseed them and refuse broken worlds? | OK the default: worlds reseeded; refusal at run start (not on every load), with waivers. |
| Q-103 | Accept the small choices made when rebuilding the interface, such as what bare 'sleep' or 'bury' means? | OK as built; write lines for the removed world words later with the founders' lines. |
| Q-106 | Lampreys are sized from only a river's head waters, giving big rivers very few. Change it now? | OK leaving it; recalibrate with the other water sizes. |
| Q-109 | A hunting method and a herding act are both called 'drive', so the wrong one happens. Rename one? | OK the rename to 'hunting drive' and the clash check, already built. |
| Q-110 | The session could not push the version tag for experiment runs. Will you push it? | OK identifying runs by commit and engine version; drop the tag unless you want it. |
| Q-221 | When a short household has no sharing rule, split food evenly instead of feeding by alphabetical order? | OK the even split, already built. |
| Q-208 | Should every designed world have mesh-like roads, with dead ends only where the land explains them? | Make it a rule in the design guide for all worlds. |
| Q-209 | Should there be a cap on how many people one place holds? | OK no cap; watch talk cost at crowded places. |
| Q-213 | Score single-model runs by end population alone, or also the area under the population curve? | OK both: person-days and end count, read with the end state. |
| Q-220 | Start two benchmark worlds with a ripe barley crop, or bare fields, stored food and seed? | OK bare fields, 16 days of food and next year's seed. |
| Q-233 | Is Marchwater's starting food too small, and should it be raised? | OK leaving it; Marchwater was not continued. |
| Q-239 | Is a child of two peoples always the mother's people, or sometimes the father's by chance? | OK always the mother. |
| QV-3 | Should generated roads count the climb along the way, so they follow hillsides rather than cross them? | OK leaving roads as they are; revisit if maps look wrong (recommendation was to change it). |
| QV-13 | Leftover design choices: river sections, fish units, what happens when definitions mismatch, and old worlds? | OK: river sections and fish units unchanged, checks only report, mismatch warns at start and refuses on resume, old worlds rebuilt. |
| QV-27 | Should each person be stored as one whole record, or split across sections by topic? | OK whole records, as the rewritten design already assumes. |
| Q-99 | How much of the generalised rivers and lakes work should be done before the second live run? | Default stands: parts 1 to 5 before live run 2, 6 and 7 later. |
| Q-67 | Are these session rules yours: live runs only on your go, and run logs kept out of the repository? | OK both. The third rule (publish only on your go) has since been replaced by publish every model run. |
| Q-68 | How much food surplus may medieval worlds give, compared with what later technology would allow? | Default: measure before fixing any band. Measure in live runs, since bot runs no longer count as evidence. |
| Q-75 | Does the yearly weir upkeep target win over how much damage one flood should do? | Default taken: the yearly upkeep band. An earlier ruling accepted the measured wear. |
| Q-77 | Should how often the river floods be tuned now, or wait until river level drives it? | Default taken: wait for the river-level build, which is still unbuilt. |
| Q4-3 | Which failed actions should wake a person to change their plan, and how often? | Default: wake when a later step depends on it or the target is ambiguous; at most once a day. |
| Q-19 | How should two emergencies on the same night interact? | Keep the simple rule: one shared round of calls, resolved by start time. |
| Q-RR1 | Should run state be saved at every step, or daily plus changes? | Keep every step, as built; measure size later if it matters. |
| Q-RR2 | On resuming a run, should each agent's conversation be restored exactly or restarted? | Keep exact restore, as built. |

## An agent can settle it

| | Question | Suggested |
|---|---|---|
| QA-2 | Should conditions that other systems read be matched by stable names, with no mini-language unless names prove too few? | Take it: stable names first; add a grammar only if names fall short. Reversible and internal. |
| QA-24 | Should the levels-of-detail thread sit beside the overhaul instead of under it? | Move it beside; it is filing only, and reversible. |
| QA-37 | Should the engine log every skip, default or refusal in one diagnostics record instead of failing silently? | Build it when a step first needs it; keep it out of world state and prompts. |
| QA-5 | Should registries require documentation fields, generate pages from them, and record which decision each thing builds? | Agent settles it; acts and techniques already require descriptions. |
| QA-8 | Should models, bots and people share one view and parser, and viewers read only exported data? | Take it; adopt as each system is next touched. |
| QA-21 | Should new code ask the season and daylight per place, not from one world calendar? | Yes, as a rule for new code only. |
| QA-13 | Which automatic code-checking tools should run, with today's findings only allowed to shrink? | Agent adds them one at a time as they earn their place. |
| QA-45 | Should an automatic check stop code reading the world behind a person's limited view? | Agent does it: falling count now, allowed-reader list later. |
| QA-47 | Should spreading things like weather, disease and senses be separate layers on one map, using a few spread shapes? | Yes as the frame; share each spreading shape at its second user. |
| Q-248 | A design spec still uses the old heading for long-term memories. Update the words? | Update memory.md to 'Your long-term memories', citing the decision. |
| Q-240 | Marchwater's description promises a cart track that the built world lacks. Lay it? | Lay it in any future build; leave past runs as they were. |
| Q-241 | Nothing produces bone, so bone hooks cannot be made. Add it now? | Close as deferred with the butchering build; nothing to fix now. |
| QV-22 | How should the tool that builds thirty worlds and shows the spread be shaped, including one engine speed-up? | Agent takes recommendations 1-5; speed-up lands with an identity test. You only decide when the tool gets built. |
| Q-28 | Should the economy check stop counting crops that winter will destroy? | Fix it: count only crops ripening before winter, and reuse the capacity module. |
| Q-35 | Who looks into elders dying within short runs and weak scripted bots that reap others' crops? | Log elder deaths as a finding to check; close the bot points as test-only limits. |
| Q-62 | Should the spec describe both ways of resuming a run, and which is the default? | Name both in the spec; keep the code's current default. |
| Q-9 | Are any of the early economy, transport, information, building and fuse design questions still open? | Check each note against decisions, close this bundle, re-file any live leftovers by name. |
| Q-RR5 | Should there be a test that model replies arriving in any order change nothing? | Write the test. |

## Not sure

| | Question | Suggested |
|---|---|---|
| Q-219 | Should the next benchmark round be a short, calibrated validation with three seeds before long runs? | Close; ask afresh if you still want scripted-player calibration or planning measures. (Checked: only partly shown.) |
| Q-246 | Should slaughter let a person choose which beast, rather than killing the young first? | Close: cow, ox, bull or calf can already be named; only 'dry cow' cannot. (Checked: only partly shown.) |
| Q-78 | Should the fixes that make fishing readable be built, and the three live runs rerun? | Close: folded into the fishing and hunting rebuild (river signs, fisher memories, tending gear), followed by new live runs. (Checked: only partly shown.) |
