# The target checked against the decisions log

10 Dec 2026. Every principle (P1 to P14) and ruling (R1 to R24) of `DESIGN.md` read against all 557 live rows of
`docs/cybertron2/DECISIONS.md` on `main` (the 14 replaced rows left out). Done by reading every row's title and the full
text of the 50 that bear on the target. The first such miss (R21 against DA-16) was caught by Zach, which is why this pass
was made. A decision is Zach's; where the target departs from one, it is a proposal to replace it, and is listed here.

## A. Contradictions corrected in the target

| Ruling | Decision | What was wrong | Now |
|---|---|---|---|
| R21 the day | **DA-16** time within the day on a general scheduler | the scheduler and the time of day were dropped | the kernel holds the schedule; phases are placed on it |
| R4 one level for a weir | **D2-210** the weir in sections, wear per section; **D2-322** fences in sections one can target | a weir had one level for all its sections | a sectioned structure keeps a level for each section, all on the one scale |
| R1 access `may` | **DA-5** people enforce: no institution's rule makes the engine refuse an act; **D4-23** the engine enforces only possession | the slot let any society feature register a refusal | only claims answers `may`, and only for possession (entering, drawing on a store); a rule of a household or institution is never an answerer |

## B. Rulings that would replace a decision (Zach's to decide; nothing to be built on them)

| Ruling | Decisions it would replace | The difference |
|---|---|---|
| **R3** a strip is a parcel | **D2-163** land is held in plot shares within a parcel ("a parcel is the place"); **D2-172** a field carries one crop for each holding, "the field stays one place and one line"; **D4-23** "plots never split"; **D2-323** a cleared plot becomes a field part of its parcel | R3 reverses all four. It was marked as needing Zach but not as overturning decisions |
| **R7** the wild's areas become places | **D2-222** parcels and areas (home, ring, wild) hold the stocks; **D2-229** the fish stock's areas; **D4-2**, **D4-11** what a node is | R7 removes "area" as a second kind of land |
| **R4** a camp wears by level | **D2-68** a camp lasts about 10 nights | mechanism changes; the number can be kept by calibrating the wear |
| **R6** weather writes facts, nothing asks weather | **D4-111** every weather query names its place; **D4-113** renewal rules are handed the weather | the intent (always by place, never region-wide) is kept; the mechanism changes from a query to stored facts |
| **R2** one regrowth rule, others are the owner's step | **D4-104** a stock's own record may name its renewal rule and its response to density | whether a rule is chosen by data on the stock (packs) or by which feature owns it. The target should keep the stock's row naming its rule |
| **P2, P9, P14** callers name no feature; registries and slots for everything | **DA-24** rule D: "no new slot for a feature every world has (the core may call its interface by name)", "these features are not packages: no manifest"; **DA-25** R3 (a caller may name features), R4 (no new general mechanism unless two items need it) | **The largest.** The target is stricter and more general than the two decisions the restructure is running under. It adds general mechanisms (access, marks, webs as floor, forms, reactions, seven slots). Zach's ask for an ideal organisation, and for a compile layer, points this way, but DA-24 and DA-25 stand until he replaces them |
| **R24** spells go; the engine's views leave for c2viz | **DA-21** deleting features is paused (which to delete is an open ask, QA-60); **D2-69** names spells as a layer | retiring spells and the read views are deletions of features |
| Behaviour changes in general | **DA-25** "no new demonstration behaviour changes until Zach has accepted or reverted the six made so far"; **DA-19** | the target's behaviour changes are all in stage 6 of the order; none may start under DA-25 as it stands |

## C. Decided things the target left out

| Decision | What is missing |
|---|---|
| **DA-7** within a day: a plan is an order of acts with optional anchors; open-ended acts take a chosen duration; effort is set per act by intensity class; sleep is a quantity drawn on | not built in the engine, and nowhere in the target. It belongs in acts' verb rows (duration, effort) and in body (sleep, tiredness), on the schedule (R21) |
| **DA-14** needs as a registry the body's conditions and the capacity tool read; **DA-15** shelter is a need in the needs table | the target folds needs into body's own step. Needs should be a registered row type that body declares |
| **DA-22** the person's core record is held for everyone | the target splits it: body (world layer) holds where one is and what one carries; person (society) holds name and kin. Consistent with DA-14's separation, but not what DA-22 lists |

## D. Checked and consistent

- **Leaving goods (R12):** a heap in the open gives its leaver a claim with no right to exclude, so anyone may still take it (D2-87); a heap at a door goes to the house (D4-89).
- **Theft (R18):** seen by witnesses when it happens, never by chance afterwards, and the losers find the loss by signs (D4-81). The target agrees with the decision better than the engine does.
- **Noticing (R17, R18):** still one noticing rule for every sign and event (D4-53, D2-85, D4-75); visibility computed, never stored (D2-103); spread only through defined functions (D2-223).
- **Snow on the place only (R6):** nodes hold the weather and snow (D2-222).
- **One room, one fire (D4-93):** the second fire is the smoke room's own.
- **Graves and cairns as fixtures (R10):** dug by many over days, a cairn after (D4-99).
- **Rules changed at any time by a free act (D2-319):** the reply's field costs nothing and is read at every ask; the separate verb goes.
- **The order of the day:** arrive then decide (D4-8), everyone plans at once (D4-14), teaching settled before the evening and partnerships after (D2-343), memory asked after the night (D4-80), setting off in the morning or at nightfall (D4-67).
- **Society apart from physics (DA-17); the body apart from the person (DA-14); one owner with named operations, no setters (DA-20); one folder a feature (DA-23); locality as the goal (DA-24).**
- **Per-kind behaviour of wild animals (D2-203):** kept in game, by the kind's row.
- **The health of the balance (D2-354):** "a healthy balance, not a strict one". The target's layer rule is strict. Not a contradiction, but the decision warns against rigidity, and section B's first row is where that bites.

## Limits

Titles of all rows were read; full text of about 50. A decision whose title gave no hint of bearing on the architecture
could have been missed. The spec folder and the 138 open asks were not read.
